#!/usr/bin/env python3
"""
compute_indicators.py — STAGE 2 of the Hermes financial analyst pipeline: NUMERIC ANALYSIS.

Reads the daily series written by fetch_daily_prices.py and computes return,
volatility, moving averages and drawdown for every instrument, in BOTH the asset's
native currency and in BRL.

THERE IS NO AI IN THIS FILE, AND THERE MUST NEVER BE.
Every number the Hermes analyst ever states about your portfolio is produced here,
by arithmetic, from data on disk. The language model's job starts only after this
script has finished — it reads this output and narrates it. It does not compute.
That separation is the whole point of the architecture (FinRobot / TradingAgents).

Currency handling
    Every asset is reported twice:
      - native: the asset's own currency (USD for QQQ, BRL for a B3 instrument)
      - brl:    converted at the same-day FX close from raw/daily_FX_USD.json etc.
    Native volatility is the asset's own risk. BRL volatility is the asset's risk
    plus USD/BRL risk, which is what you actually experience as a BRL investor.
    Reporting only one of the two hides a real exposure; the gap between them IS
    the currency exposure, and the narration stage is expected to say so.

Usage:
    python compute_indicators.py --finance-folder "/mnt/d/Finance"
    python compute_indicators.py --finance-folder "..." --as-of 2026-06-30
"""

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

SCHEMA_VERSION = 1


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 1: LOAD
# ═════════════════════════════════════════════════════════════════════════════

def load_universe(config_path):
    with open(config_path) as f:
        return json.load(f)


def load_series(path):
    """
    Load one ticker file into a DataFrame indexed by date.

    Mirrors load_price_file() in compute_portfolio.py: validate the shape, warn
    loudly about anything suspect, but return what is there instead of exploding.
    """
    with open(path) as f:
        doc = json.load(f)

    for key in ("ticker", "currency", "series"):
        if key not in doc:
            raise ValueError(f"{path.name} is missing field '{key}'")

    rows = doc["series"]
    if not rows:
        return doc, pd.DataFrame(columns=["close"])

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").sort_index()
    df = df[~df.index.duplicated(keep="last")]
    return doc, df[["close"]]


def load_all(raw_dir):
    """Load every daily_*.json, splitting FX series from asset series."""
    assets, fx = {}, {}

    for path in sorted(raw_dir.glob("daily_*.json")):
        try:
            doc, df = load_series(path)
        except (ValueError, json.JSONDecodeError) as e:
            print(f"WARNING: skipping {path.name} — {e}")
            continue

        ticker = doc["ticker"]
        if ticker.startswith("FX_"):
            fx[ticker[3:]] = (doc, df)   # "FX_USD" -> "USD"
        else:
            assets[ticker] = (doc, df)

    return assets, fx


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 2: INDICATORS
# ═════════════════════════════════════════════════════════════════════════════

def total_return(closes, periods):
    """Simple total return over the last `periods` observations. None if too short."""
    if len(closes) <= periods:
        return None
    start, end = closes.iloc[-periods - 1], closes.iloc[-1]
    if start is None or start == 0 or pd.isna(start) or pd.isna(end):
        return None
    return float(end / start - 1)


def annualised_vol(closes, window, trading_days):
    """
    Annualised volatility of daily log returns over the trailing `window` days.

    Log returns so that the compounding is additive; sqrt-of-time scaling to
    annualise. Uses the sample stdev (ddof=1).
    """
    if len(closes) <= window:
        return None
    log_ret = (closes / closes.shift(1)).apply(
        lambda x: math.log(x) if x and x > 0 and not pd.isna(x) else None
    ).dropna()
    if len(log_ret) < window:
        return None
    sd = log_ret.iloc[-window:].std(ddof=1)
    if pd.isna(sd):
        return None
    return float(sd * math.sqrt(trading_days))


def moving_average(closes, window):
    if len(closes) < window:
        return None
    ma = closes.rolling(window).mean().iloc[-1]
    return None if pd.isna(ma) else float(ma)


def max_drawdown(closes):
    """Worst peak-to-trough decline across the whole loaded series."""
    if len(closes) < 2:
        return None
    running_max = closes.cummax()
    dd = (closes / running_max) - 1
    return float(dd.min())


def compute_block(closes, w):
    """
    Compute the full indicator block for one price series.

    Returns a dict of pure numbers. Anything that cannot be computed from the
    available history is None — never 0, never estimated, never carried forward.
    A None here means 'not enough data', and the narration stage must say so
    rather than treat it as a reading of zero.
    """
    if len(closes) == 0:
        return None

    last = float(closes.iloc[-1])
    ma_short = moving_average(closes, w["ma_short"])
    ma_long = moving_average(closes, w["ma_long"])

    high_252 = float(closes.iloc[-252:].max()) if len(closes) >= 2 else None
    low_252 = float(closes.iloc[-252:].min()) if len(closes) >= 2 else None

    return {
        "last_close": last,
        "returns": {
            f"{p}d": total_return(closes, p) for p in w["return_periods_days"]
        },
        "volatility_annualised": {
            f"{w['vol_window']}d": annualised_vol(closes, w["vol_window"], w["trading_days_per_year"]),
            "252d": annualised_vol(closes, 252, w["trading_days_per_year"]),
        },
        "moving_averages": {
            f"ma{w['ma_short']}": ma_short,
            f"ma{w['ma_long']}": ma_long,
            f"pct_vs_ma{w['ma_short']}": (last / ma_short - 1) if ma_short else None,
            f"pct_vs_ma{w['ma_long']}": (last / ma_long - 1) if ma_long else None,
            # Stated as a fact, not a recommendation. "Above the 50d" is an
            # observation; whether that is bullish is the reader's call.
            "short_above_long": (ma_short > ma_long) if (ma_short and ma_long) else None,
        },
        "range": {
            "high_252d": high_252,
            "low_252d": low_252,
            "pct_from_high_252d": (last / high_252 - 1) if high_252 else None,
            "pct_from_low_252d": (last / low_252 - 1) if low_252 else None,
        },
        "max_drawdown_full_series": max_drawdown(closes),
    }


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 3: CURRENCY CONVERSION
# ═════════════════════════════════════════════════════════════════════════════

def to_brl(asset_df, fx_df):
    """
    Convert a native-currency close series to BRL using same-day FX closes.

    FX is forward-filled onto the asset's calendar: an asset can trade on a day
    the FX series is missing (different holiday calendars), and the last known
    rate is the honest stand-in. Days before the FX series begins are dropped —
    we do not back-fill a rate we never observed.
    """
    if fx_df.empty or asset_df.empty:
        return pd.Series(dtype="float64")

    joined = asset_df.join(fx_df.rename(columns={"close": "fx"}), how="left")
    joined["fx"] = joined["fx"].ffill()
    joined = joined.dropna(subset=["fx"])
    return joined["close"] * joined["fx"]


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 4: MAIN
# ═════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Hermes analyst — deterministic indicators (no AI)")
    parser.add_argument("--finance-folder", required=True)
    parser.add_argument("--config", default=None)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--as-of", default=None,
                        help="Truncate every series at this date (YYYY-MM-DD) for backtests/retrospectives")
    args = parser.parse_args()

    config_path = Path(args.config) if args.config else Path(__file__).parent.parent / "config" / "universe.json"
    universe = load_universe(config_path)
    w = universe["windows"]
    dq = universe.get("data_quality", {})

    finance_folder = Path(args.finance_folder)
    data_dir = Path(args.data_dir) if args.data_dir else finance_folder / "analyst_data"
    raw_dir = data_dir / "raw"
    out_dir = data_dir / "computed"

    if not raw_dir.exists():
        print(f"ERROR: {raw_dir} not found. Run fetch_daily_prices.py first.")
        sys.exit(1)

    assets, fx = load_all(raw_dir)
    if not assets:
        print(f"ERROR: no asset series found in {raw_dir}. Run fetch_daily_prices.py first.")
        sys.exit(1)

    cutoff = pd.to_datetime(args.as_of) if args.as_of else None
    if cutoff is not None:
        print(f"Truncating all series at {args.as_of} (retrospective mode)\n")

    results, warnings = {}, []

    for ticker, (doc, df) in sorted(assets.items()):
        if cutoff is not None:
            df = df[df.index <= cutoff]

        closes = df["close"].dropna()
        currency = doc["currency"]

        if len(closes) < dq.get("min_history_days", 60):
            warnings.append(
                f"{ticker}: only {len(closes)} observations "
                f"(min {dq.get('min_history_days', 60)}) — long-window indicators unavailable"
            )

        entry = {
            "currency_native": currency,
            "class": doc.get("class", ""),
            "observations": len(closes),
            "first_date": closes.index[0].strftime("%Y-%m-%d") if len(closes) else None,
            "last_date": closes.index[-1].strftime("%Y-%m-%d") if len(closes) else None,
            "native": compute_block(closes, w),
            "brl": None,
        }

        # BRL view: already-BRL assets are their own conversion.
        if currency == "BRL":
            entry["brl"] = entry["native"]
        elif currency in fx:
            brl_closes = to_brl(df[["close"]], fx[currency][1]).dropna()
            if len(brl_closes):
                entry["brl"] = compute_block(brl_closes, w)
            else:
                warnings.append(f"{ticker}: no overlapping FX dates — BRL view unavailable")
        else:
            warnings.append(f"{ticker}: no FX series for {currency} — BRL view unavailable")

        # The currency-exposure gap, stated numerically so nobody has to eyeball it.
        nat_vol = (entry["native"] or {}).get("volatility_annualised", {}).get(f"{w['vol_window']}d")
        brl_vol = (entry["brl"] or {}).get("volatility_annualised", {}).get(f"{w['vol_window']}d")
        entry["fx_effect"] = {
            "vol_gap_brl_minus_native": (brl_vol - nat_vol) if (nat_vol is not None and brl_vol is not None) else None,
        }

        results[ticker] = entry

    # FX series get the same indicator treatment — the currency is an exposure.
    fx_results = {}
    for cur, (doc, df) in sorted(fx.items()):
        if cutoff is not None:
            df = df[df.index <= cutoff]
        closes = df["close"].dropna()
        fx_results[f"{cur}BRL"] = {
            "observations": len(closes),
            "last_date": closes.index[-1].strftime("%Y-%m-%d") if len(closes) else None,
            "native": compute_block(closes, w),
        }

    as_of_date = args.as_of or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    doc_out = {
        "schema_version": SCHEMA_VERSION,
        "as_of": as_of_date,
        "computed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "computed_by": "compute_indicators.py (deterministic, no AI)",
        "windows": w,
        "data_quality_warnings": warnings,
        "assets": results,
        "fx": fx_results,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"indicators_{as_of_date}.json"
    with open(out_path, "w") as f:
        json.dump(doc_out, f, indent=2)

    # ── Console verification table (same spirit as compute_portfolio.py) ──────
    def pct(x):
        return f"{x:+.1%}" if x is not None else "n/a"

    vol_key = "{}d".format(w["vol_window"])
    ma_key = "pct_vs_ma{}".format(w["ma_long"])
    ma_header = "vs MA{}".format(w["ma_long"])

    print("{:<8} {:<4} {:>10} {:>9} {:>9} {:>8} {:>8} {:>8}".format(
        "Ticker", "Cur", "Last", "21d nat", "21d BRL", "Vol nat", "Vol BRL", ma_header))
    print("-" * 72)

    for ticker, e in results.items():
        nat = e["native"] or {}
        brl = e["brl"] or {}
        last = nat.get("last_close")
        print("{:<8} {:<4} {:>10} {:>9} {:>9} {:>8} {:>8} {:>8}".format(
            ticker,
            e["currency_native"],
            "{:,.2f}".format(last) if last is not None else "n/a",
            pct(nat.get("returns", {}).get("21d")),
            pct(brl.get("returns", {}).get("21d")),
            pct(nat.get("volatility_annualised", {}).get(vol_key)),
            pct(brl.get("volatility_annualised", {}).get(vol_key)),
            pct(nat.get("moving_averages", {}).get(ma_key)),
        ))

    if warnings:
        print(f"\nDATA QUALITY WARNINGS ({len(warnings)}):")
        for msg in warnings:
            print(f"  - {msg}")

    print(f"\nSaved {out_path}")
    print("These numbers are final. The narration stage must quote them, not recompute them.")


if __name__ == "__main__":
    main()
