#!/usr/bin/env python3
"""
fetch_daily_prices.py — STAGE 1 of the Hermes financial analyst pipeline: DATA COLLECTION.

Fetches daily OHLC history from the Yahoo Finance chart API for every instrument in
config/universe.json and writes one structured JSON file per ticker.

This is a headless Python port of scripts/fetch_yahoo_prices.js from the
portfolio-monthly-update skill: same endpoint (query1.finance.yahoo.com/v8/finance/chart),
same JSON shape on the wire. The difference is that the JS version grabs a single
month-end close from a browser console, while this one keeps a rolling daily series
on disk so that volatility and moving averages have enough observations to mean anything.

NO AI, NO INTERPRETATION. This script only moves numbers from Yahoo to disk.

Design rules inherited from compute_portfolio.py:
  - Idempotent: a date already stored is never re-fetched or overwritten.
  - Missing data is NEVER silently coerced to 0 (compute_portfolio.py does this at
    line 211 and it quietly zeroes a holding). Here a gap stays absent from the
    series and is reported as a warning.
  - holdings_base.json stays the single source of truth for positions; this script
    reads it to warn when the universe has drifted from what you actually own.

Usage:
    python fetch_daily_prices.py --finance-folder "/mnt/d/Finance"
    python fetch_daily_prices.py --finance-folder "..." --tickers QQQ GLD
    python fetch_daily_prices.py --finance-folder "..." --lookback-days 800 --force
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"

# Yahoo returns 403/429 to clients without a browser-like User-Agent.
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36",
    "Accept": "application/json",
}

SCHEMA_VERSION = 1
SOURCE = "yahoo-chart-v8"


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 1: CONFIG AND PATHS
# ═════════════════════════════════════════════════════════════════════════════

def load_universe(config_path):
    """Load and validate the universe config."""
    with open(config_path) as f:
        u = json.load(f)

    required = ["base_currency", "lookback_days", "windows", "fx_tickers", "assets"]
    missing = [k for k in required if k not in u]
    if missing:
        raise ValueError(f"{config_path} is missing fields: {missing}")

    if not u["assets"]:
        raise ValueError(f"{config_path} declares no assets")

    return u


def cross_check_holdings(universe, holdings_base_path):
    """
    Warn when the tracked universe has drifted from the real portfolio.

    holdings_base.json (written by the portfolio-monthly-update skill) is the single
    source of truth for positions. We never edit it here — we only report divergence
    so the two systems cannot silently disagree about what you own.
    """
    if not holdings_base_path.exists():
        print(f"NOTE: {holdings_base_path} not found — skipping holdings cross-check.")
        return

    with open(holdings_base_path) as f:
        base = json.load(f)

    owned = set(base.get("quantities", {}))
    not_covered = set(universe.get("_not_covered", {}).get("tickers", []))
    tracked = {a["holdings_key"] for a in universe["assets"] if a.get("holdings_key")}

    untracked = owned - tracked - not_covered
    if untracked:
        print(f"WARNING: held but not tracked daily: {', '.join(sorted(untracked))}")
        print("         Add them to universe.json or to _not_covered.tickers.")

    watchlist = tracked - owned
    if watchlist:
        print(f"NOTE: tracked without a position (watchlist): {', '.join(sorted(watchlist))}")


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 2: FETCH
# ═════════════════════════════════════════════════════════════════════════════

def fetch_series(yahoo_ticker, lookback_days, retries=3):
    """
    Fetch daily closes for one ticker.

    Returns (rows, error). rows is a list of {date, close, volume} sorted ascending,
    with days that have a null close dropped rather than zero-filled. On failure
    returns ([], "reason") — the caller decides what to do, nothing is invented here.
    """
    now = datetime.now(timezone.utc)
    period2 = int(now.timestamp()) + 86400
    period1 = int((now - timedelta(days=lookback_days)).timestamp())

    url = (f"{CHART_URL.format(ticker=urllib.parse.quote(yahoo_ticker))}"
           f"?interval=1d&period1={period1}&period2={period2}")

    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = json.load(resp)
            break
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
            last_err = str(e)
            if attempt < retries - 1:
                time.sleep(2 ** attempt)  # 1s, 2s
    else:
        return [], f"network: {last_err}"

    result = (payload.get("chart") or {}).get("result")
    if not result:
        err = (payload.get("chart") or {}).get("error")
        return [], f"no data returned ({err})"

    result = result[0]
    timestamps = result.get("timestamp") or []
    quote = (result.get("indicators", {}).get("quote") or [{}])[0]
    closes = quote.get("close") or []
    volumes = quote.get("volume") or []

    if not timestamps:
        return [], "empty timestamp array"

    rows, gaps = [], 0
    for i, ts in enumerate(timestamps):
        close = closes[i] if i < len(closes) else None
        if close is None:
            gaps += 1          # a real market gap — leave it out, never write 0
            continue
        vol = volumes[i] if i < len(volumes) else None
        rows.append({
            "date": datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d"),
            "close": round(float(close), 6),
            "volume": int(vol) if vol is not None else None,
        })

    rows.sort(key=lambda r: r["date"])
    if gaps:
        print(f"    ({gaps} day(s) with no close were skipped, not zero-filled)")

    return rows, None


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 3: MERGE AND PERSIST
# ═════════════════════════════════════════════════════════════════════════════

def merge_series(existing_rows, new_rows, force=False):
    """
    Merge freshly fetched rows into the stored series.

    Idempotent by date, mirroring the iso_key skip in compute_portfolio.py (line 486):
    a date already on disk wins unless --force is passed. Yahoo restates recent closes
    (splits, dividends, late settlement), so --force is the way to pick those up.
    """
    by_date = {r["date"]: r for r in existing_rows}
    added = updated = 0

    for r in new_rows:
        if r["date"] not in by_date:
            by_date[r["date"]] = r
            added += 1
        elif force and by_date[r["date"]] != r:
            by_date[r["date"]] = r
            updated += 1

    merged = sorted(by_date.values(), key=lambda r: r["date"])
    return merged, added, updated


def write_series(path, ticker, currency, asset_class, rows):
    """Write one ticker's series to disk."""
    doc = {
        "schema_version": SCHEMA_VERSION,
        "ticker": ticker,
        "currency": currency,
        "class": asset_class,
        "source": SOURCE,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "first_date": rows[0]["date"] if rows else None,
        "last_date": rows[-1]["date"] if rows else None,
        "observations": len(rows),
        "series": rows,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(doc, f, indent=2)
    return doc


def read_existing(path):
    if not path.exists():
        return []
    try:
        with open(path) as f:
            return json.load(f).get("series", [])
    except (json.JSONDecodeError, OSError) as e:
        print(f"    WARNING: could not read existing {path.name} ({e}) — starting fresh")
        return []


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 4: MAIN
# ═════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Hermes analyst — daily price collector")
    parser.add_argument("--finance-folder", required=True,
                        help="Path to the Finance folder (same one used by compute_portfolio.py)")
    parser.add_argument("--config", default=None,
                        help="Path to universe.json (default: ../config/universe.json)")
    parser.add_argument("--data-dir", default=None,
                        help="Override for analyst_data/ directory")
    parser.add_argument("--tickers", nargs="+", default=None,
                        help="Fetch only these tickers (default: all in universe.json)")
    parser.add_argument("--lookback-days", type=int, default=None,
                        help="Override lookback window from universe.json")
    parser.add_argument("--force", action="store_true",
                        help="Overwrite dates already on disk (picks up Yahoo restatements)")
    args = parser.parse_args()

    config_path = Path(args.config) if args.config else Path(__file__).parent.parent / "config" / "universe.json"
    universe = load_universe(config_path)

    finance_folder = Path(args.finance_folder)
    data_dir = Path(args.data_dir) if args.data_dir else finance_folder / "analyst_data"
    raw_dir = data_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    cross_check_holdings(universe, finance_folder / "portfolio_data" / "holdings_base.json")

    lookback = args.lookback_days or universe["lookback_days"]

    # FX series are instruments too — needed to express every asset in BRL alongside
    # its native currency. They get the same treatment as any other ticker.
    targets = [
        {"ticker": a["ticker"], "yahoo": a["yahoo"],
         "currency": a["currency"], "class": a.get("class", "")}
        for a in universe["assets"]
    ]
    targets += [
        {"ticker": f"FX_{cur}", "yahoo": yt, "currency": "BRL", "class": "FX"}
        for cur, yt in universe["fx_tickers"].items()
    ]

    if args.tickers:
        wanted = set(args.tickers)
        targets = [t for t in targets if t["ticker"] in wanted]
        unknown = wanted - {t["ticker"] for t in targets}
        if unknown:
            print(f"ERROR: unknown ticker(s): {', '.join(sorted(unknown))}")
            sys.exit(1)

    print(f"\nFetching {len(targets)} instrument(s), {lookback}d lookback -> {raw_dir}\n")

    failures, summary = [], []

    for t in targets:
        print(f"  {t['ticker']:<8} ({t['yahoo']})")
        rows, err = fetch_series(t["yahoo"], lookback)

        if err:
            print(f"    FAILED: {err}")
            failures.append((t["ticker"], err))
            continue

        path = raw_dir / f"daily_{t['ticker']}.json"
        existing = read_existing(path)
        merged, added, updated = merge_series(existing, rows, force=args.force)
        doc = write_series(path, t["ticker"], t["currency"], t["class"], merged)

        note = f"+{added} new"
        if updated:
            note += f", {updated} restated"
        print(f"    {doc['observations']} obs [{doc['first_date']} -> {doc['last_date']}] ({note})")
        summary.append(doc)

        time.sleep(0.3)  # be polite to the endpoint

    # ── Report ────────────────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print(f"Collected {len(summary)}/{len(targets)} instruments")

    if failures:
        print(f"\nFAILED ({len(failures)}):")
        for ticker, err in failures:
            print(f"  {ticker:<8} {err}")
        print("\nNothing was estimated or zero-filled for these — they are simply absent.")
        print("compute_indicators.py will flag them as missing rather than analyse a gap.")

    # Staleness is a data-quality fact, not a judgement call — report it here so the
    # narration stage never has to guess whether the numbers are current.
    max_stale = universe.get("data_quality", {}).get("max_staleness_days", 5)
    today = datetime.now(timezone.utc).date()
    stale = [
        (d["ticker"], d["last_date"], (today - datetime.strptime(d["last_date"], "%Y-%m-%d").date()).days)
        for d in summary if d["last_date"]
    ]
    stale = [s for s in stale if s[2] > max_stale]
    if stale:
        print(f"\nSTALE (last close older than {max_stale} days):")
        for ticker, last, age in stale:
            print(f"  {ticker:<8} {last} ({age}d old)")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
