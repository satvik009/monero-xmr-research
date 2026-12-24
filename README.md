# Monero (XMR) market research

A public, reproducible workspace for exploring Monero's USD market history. The repository maintains a daily dataset and a compact summary of price trends, returns, volatility, drawdowns, and monthly patterns. It is for research and education, not investment advice.

## Data

- **Source:** [CoinGecko API](https://www.coingecko.com/en/api/documentation), asset `monero`, USD.
- **Coverage:** Without an API key, the public API provides a rolling window of up to 365 days. With `COINGECKO_PRO_API_KEY` set to a plan that includes full historical access, the fetcher requests maximum history. Provider plan and rate limits determine actual coverage; confirm the generated summary's date range.
- **Frequency:** One observation per UTC calendar day, selected from the last available observation that day. Market data is provider-reported and may be revised.
- **Files:** `data/monero_daily.csv` contains the normalized series; `data/summary.json` contains computed indicators and the source timestamp.

The scheduled GitHub Actions workflow refreshes the files daily and commits changed outputs. You can also run it from **Actions → Update Monero data → Run workflow**. Add a repository Actions secret named `COINGECKO_PRO_API_KEY` to request longer history (a plan with historical access is required); an optional `COINGECKO_DEMO_API_KEY` may be used for demo-tier authentication. The dataset appears after a successful workflow run; no prices have been fabricated or embedded in this starter commit.

## Run locally

Requires Python 3.10+ and only the standard library.

```bash
python scripts/fetch_data.py
python scripts/analyze.py
```

The fetch command honors `COINGECKO_PRO_API_KEY` and `COINGECKO_DEMO_API_KEY` if set. It writes one row per UTC day to `data/monero_daily.csv`. The analyzer writes trend and seasonality indicators to `data/summary.json` and reports them in the terminal. Both commands fail explicitly on invalid responses or missing input data.

## Indicators and patterns

- Daily simple returns.
- 30- and 90-day annualized rolling volatility (standard deviation of daily returns × √365).
- 30- and 90-day simple moving averages and the latest price's relation to the 30-day average.
- Peak-to-current maximum drawdown over the available dataset.
- 30- and 90-day price returns where sufficient history exists.
- Calendar-month return summaries (sample count, mean, median, and positive-return share) to explore seasonality. Sparse history makes these patterns especially uncertain.

These are descriptive statistics, not predictions. A trend label based on a moving average or historical seasonality is not a forecast or a buy/sell signal. The dataset is a market-price view only; Monero's privacy design means on-chain activity should not be inferred from these market series.

## Reproducibility and limitations

The fetcher stores the provider's daily price, market-cap, and volume observations in a normalized CSV; the analysis is deterministic for a given CSV. API access and historical coverage are controlled by CoinGecko, not this project. Check the source's terms and verify coverage before drawing conclusions. This repository does not provide investment, legal, or tax advice.
