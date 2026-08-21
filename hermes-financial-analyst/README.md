# Hermes Financial Analyst — v1

A deterministic-calculation / AI-narration pipeline for market analysis, built to sit
alongside the existing `portfolio-monthly-update` skill without overlapping it.

> **Note on where this lives.** These files were authored in the `dreamgame` repo
> because that was the repository attached to the session. The content is unrelated
> to that project — install it into the skills directory (below) and it can be
> deleted from here.

## Install

```bash
cp -r hermes-financial-analyst ~/.claude/skills/hermes-financial-analyst
```

Then edit the two paths at the top of `SKILL.md` (Finance folder, Obsidian vault)
if yours differ from `/mnt/d/Finance` and `/mnt/d/Obsidian Vault/AI Research/`.

## Requirements

- Python 3.9+
- `pandas` — already required by `compute_portfolio.py`, so no new dependency
- The fetcher uses only the standard library (`urllib`); `requests` is not needed

## Layout

```
hermes-financial-analyst/
├── SKILL.md                        stage 3 — narration rules for Hermes
├── config/universe.json            tracked instruments, windows, thresholds
└── scripts/
    ├── fetch_daily_prices.py       stage 1 — Yahoo -> raw/daily_{TICKER}.json
    └── compute_indicators.py       stage 2 — indicators, zero AI
```

Data is written to `{Finance}/analyst_data/`, a sibling of the existing
`portfolio_data/`. The two directories never write to each other's files.
`holdings_base.json` is read-only from here.

## Run

```bash
python scripts/fetch_daily_prices.py   --finance-folder "/mnt/d/Finance"
python scripts/compute_indicators.py   --finance-folder "/mnt/d/Finance"
```

Retrospective mode — reconstruct only what was knowable on a past date:

```bash
python scripts/compute_indicators.py --finance-folder "/mnt/d/Finance" --as-of 2026-05-31
```

## What it reuses from portfolio-monthly-update

| Reused | How |
|---|---|
| `holdings_base.json` | Read as the single source of truth for positions; the fetcher warns when the tracked universe drifts from what is actually held. Never written to. |
| Yahoo chart v8 endpoint | Same URL and response handling as `fetch_yahoo_prices.js`, ported from browser-console JS to headless Python. |
| `load_price_file()` validation pattern | Validate required fields, warn on nulls, return what exists rather than raising. |
| `iso_key` skip logic | Same idempotency idea, applied per-date instead of per-month. |
| `{Finance}/` root + pandas/numpy | Same folder convention, same dependencies. |

## Deliberate divergences

- **Missing data is never zero.** `compute_portfolio.py:211` coerces an absent price
  to `0`, which silently zeroes a holding and contaminates `total` and `MoM`. Here an
  absent value stays `null` and is surfaced in `data_quality_warnings`.
- **Daily, not monthly.** `ev_series.json` holds ~monthly aggregates across five asset
  classes — too few observations, too aggregated, and BRL-only. Volatility and moving
  averages need per-ticker daily series, so those are new files rather than an
  extension of `ev_series.json`.
- **Both currencies.** Every asset is reported in its native currency and in BRL, with
  the volatility gap between them stated explicitly as the currency exposure.

## Verification

The indicator math was checked against an independent pure-stdlib recomputation on
synthetic series (20d and 252d annualised volatility, 21d return, MA50, max drawdown,
BRL conversion) — all agree to six decimal places, and the 252d volatility recovers
the known σ of the generating process.

The fetcher could not be exercised end-to-end in the authoring environment: its egress
proxy returns `403 CONNECT` for `query1.finance.yahoo.com`. Failure handling was
verified (fails cleanly, fabricates nothing); the successful-fetch path needs one run
on a machine with Yahoo reachable.

## Not in v1

The optimist/sceptic debate pair is deferred to v2, so that the numbers can be trusted
before a reasoning layer is built on top of them. `SKILL.md` already requires both
sides of every observation, which covers the confirmation-bias goal in a simpler form.

## Scope limit

Daily-priced instruments only. Tesouro bonds, B3 ETFs, ICATU, Amova and Avenir have no
daily Yahoo series and are listed under `_not_covered` in `config/universe.json`; they
remain the monthly skill's responsibility. This skill must never present itself as a
total-portfolio view.
