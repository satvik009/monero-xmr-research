# Monero (XMR) market research

A public, reproducible workspace for exploring Monero's USD market history. The repository maintains a daily dataset and a compact summary of price trends, returns, volatility, and drawdowns. It is for research and education, not investment advice.

## Data

- **Source:** [CoinGecko API](https://www.coingecko.com/en/api/documentation), asset `monero`, USD.
- **Coverage:** The API's maximum history available to the configured access tier (`days=max`). Coverage may be limited by provider plan, API availability, or rate limits; see `data/README.md` and the generated summary for actual dates.
- **Frequency:** One observation per UTC calendar day, selected from the last available observation that day. Market data is provider-reported and may be revised.
- **Files:** `data/monero_daily.csv` contains the normalized series; `data/summary.json` contains computed indicators and the source timestamp.

The scheduled GitHub Actions workflow refreshes the files daily and commits changed outputs. You can also run it from **Actions → Update Monero data → Run workflow**. The first successful workflow run creates the dataset; no prices have been fabricated or embedded in this starter commit. For CoinGecko access requiring a key, add a repository Actions secret named `COINGECKO_API_KEY`.

## Run locally

Requires Python 3.10+ and only the standard library.

```bash
python scripts/fetch_data.py
python scripts/analyze.py
```

The fetch command honors `COINGECKO_API_KEY` if set. It writes one row per UTC day to `data/monero_daily.csv`. The analyzer writes summary indicators to `data/summary.json` and reports them in the terminal. Both commands fail explicitly on invalid responses or missing input data.

## Indicators

- Daily simple returns.
- 30- and 90-day annualized rolling volatility (standard deviation of daily returns × √365).
- 30- and 90-day simple moving averages and the latest price's relation to the 30-day average.
- Peak-to-current maximum drawdown over the available dataset.
- 30- and 90-day price returns where sufficient history exists.

These are descriptive statistics, not predictions. A trend label based on a moving average is not a forecast or a buy/sell signal. The dataset is a market-price view only; Monero's privacy design means on-chain activity should not be inferred from these market series.

## Reproducibility and limitations

The fetcher stores the raw provider's daily price, market-cap, and volume observations in a normalized CSV; the analysis is deterministic for a given CSV. API access and historical coverage are controlled by CoinGecko, not this project. Check the source's terms and verify coverage before drawing conclusions. This repository does not provide investment, legal, or tax advice.
