#!/usr/bin/env python3
"""Fetch and normalize CoinGecko's available Monero market history."""

import csv
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "monero_daily.csv"
FIELDS = ("prices", "market_caps", "total_volumes")


def fetch():
    headers = {"accept": "application/json", "user-agent": "monero-xmr-research/1.0"}
    pro_key = os.environ.get("COINGECKO_PRO_API_KEY")
    demo_key = os.environ.get("COINGECKO_DEMO_API_KEY")
    if pro_key:
        headers["x-cg-pro-api-key"] = pro_key
    elif demo_key:
        headers["x-cg-demo-api-key"] = demo_key
    days = "max" if pro_key else "365"
    url = f"https://api.coingecko.com/api/v3/coins/monero/market_chart?vs_currency=usd&days={days}"
    request = Request(url, headers=headers)
    for attempt in range(4):
        try:
            with urlopen(request, timeout=30) as response:
                payload = json.load(response)
            break
        except HTTPError as exc:
            if exc.code == 429 and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"CoinGecko returned HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            if attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"Could not reach CoinGecko: {exc.reason}") from exc
    else:
        raise RuntimeError("CoinGecko request failed after retries")

    if not isinstance(payload, dict) or not any(isinstance(payload.get(key), list) for key in FIELDS):
        raise RuntimeError(f"Unexpected CoinGecko response: {json.dumps(payload)[:500]}")

    days_by_date = {}
    for key in FIELDS:
        series = payload.get(key, [])
        if not isinstance(series, list):
            continue
        for point in series:
            if not isinstance(point, list) or len(point) != 2:
                continue
            timestamp, value = point
            try:
                date = datetime.fromtimestamp(float(timestamp) / 1000, tz=timezone.utc).date().isoformat()
                number = float(value)
            except (TypeError, ValueError, OverflowError, OSError):
                continue
            if number < 0:
                continue
            days_by_date.setdefault(date, {})[key] = number

    if not days_by_date:
        raise RuntimeError("CoinGecko returned no usable daily observations")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=("date", "price_usd", "market_cap_usd", "volume_usd"))
        writer.writeheader()
        for date, values in sorted(days_by_date.items()):
            writer.writerow({
                "date": date,
                "price_usd": values.get("prices", ""),
                "market_cap_usd": values.get("market_caps", ""),
                "volume_usd": values.get("total_volumes", ""),
            })
    print(f"Wrote {len(days_by_date)} daily rows ({min(days_by_date)} to {max(days_by_date)}) to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        fetch()
    except (RuntimeError, OSError) as exc:
        print(f"Data refresh failed: {exc}", file=sys.stderr)
        sys.exit(1)
