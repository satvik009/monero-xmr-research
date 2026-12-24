#!/usr/bin/env python3
"""Calculate descriptive trend and pattern indicators from the daily CSV."""

import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "monero_daily.csv"
SUMMARY = ROOT / "data" / "summary.json"


def mean(values):
    return statistics.fmean(values) if values else None


def pct_change(prices, days):
    if len(prices) <= days or prices[-days - 1] == 0:
        return None
    return prices[-1] / prices[-days - 1] - 1


def annualized_volatility(returns, days):
    sample = returns[-days:]
    if len(sample) < days:
        return None
    return statistics.stdev(sample) * math.sqrt(365)


def analyze():
    if not DATA.exists():
        raise RuntimeError("No dataset found. Run `python scripts/fetch_data.py` first.")
    with DATA.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    rows = [row for row in rows if row.get("price_usd")]
    if not rows:
        raise RuntimeError(f"No usable prices found in {DATA.relative_to(ROOT)}")
    rows.sort(key=lambda row: row["date"])
    prices = [float(row["price_usd"]) for row in rows]
    if any(not math.isfinite(price) or price <= 0 for price in prices):
        raise RuntimeError("Price values must be finite and greater than zero")
    returns = [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]
    running_peak = prices[0]
    max_drawdown = 0.0
    for price in prices:
        running_peak = max(running_peak, price)
        max_drawdown = min(max_drawdown, price / running_peak - 1)
    last = prices[-1]
    sma30 = mean(prices[-30:]) if len(prices) >= 30 else None
    sma90 = mean(prices[-90:]) if len(prices) >= 90 else None

    month_prices = {}
    for row in rows:
        month_prices[row["date"][:7]] = float(row["price_usd"])
    monthly_returns = defaultdict(list)
    ordered_months = sorted(month_prices)
    for previous_month, current_month in zip(ordered_months, ordered_months[1:]):
        if month_prices[previous_month] > 0:
            month_number = int(current_month[5:7])
            monthly_returns[month_number].append(month_prices[current_month] / month_prices[previous_month] - 1)
    monthly_seasonality = {}
    for month in range(1, 13):
        samples = monthly_returns[month]
        monthly_seasonality[f"{month:02d}"] = {
            "observations": len(samples),
            "mean_return": mean(samples),
            "median_return": statistics.median(samples) if samples else None,
            "positive_return_share": mean([1.0 if value > 0 else 0.0 for value in samples]),
        }

    summary = {
        "asset": "Monero",
        "symbol": "XMR",
        "quote_currency": "USD",
        "source": "CoinGecko API (coins/monero/market_chart)",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "data_start": rows[0]["date"],
        "data_end": rows[-1]["date"],
        "observations": len(rows),
        "latest_price_usd": last,
        "return_30d": pct_change(prices, 30),
        "return_90d": pct_change(prices, 90),
        "sma_30d_usd": sma30,
        "sma_90d_usd": sma90,
        "price_vs_sma_30d": ("above" if last > sma30 else "below_or_equal") if sma30 is not None else None,
        "annualized_volatility_30d": annualized_volatility(returns, 30),
        "annualized_volatility_90d": annualized_volatility(returns, 90),
        "max_drawdown_available_history": max_drawdown,
        "monthly_seasonality": monthly_seasonality,
        "methodology": "Simple returns; sample standard deviation annualized by sqrt(365); drawdown measured against prior running peak; monthly returns compare each observed month's last price with the preceding observed month. Descriptive only.",
    }
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        analyze()
    except (RuntimeError, OSError, ValueError, csv.Error) as exc:
        print(f"Analysis failed: {exc}", file=sys.stderr)
        sys.exit(1)
