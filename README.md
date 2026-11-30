# Global 80/20 Portfolio – Streamlit app

Interactive backtest of the strategy from our 2270 Financial Modeling group assignment:
VTI (US equities), VXUS (international equities) and BND (bonds), with fixed weights and periodic rebalancing.

The user can change the equity weight, the US share of equities, the rebalancing frequency, the transaction costs and the sample period, and see the cumulative performance against the benchmark (ACWI + BND) and the ACWI, together with the performance measures.

With the default settings (80% equities, 60% US, quarterly rebalancing, 10 bps, 2011-04-01 to 2025-12-31) the results are the same as in our notebook.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data

- Prices: Yahoo Finance via `yfinance` (adjusted for dividends and splits)
- Risk-free rate: 3-month T-bill (`DTB3`) from FRED via `pandas_datareader`

## Files

- `app.py` – the app
- `requirements.txt` – Python packages
