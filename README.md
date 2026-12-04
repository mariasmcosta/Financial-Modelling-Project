# Orbit Global – Global 80/20 portfolio backtest

Group assignment for **2270 Financial Modelling** (Nova SBE), Group BN.

This repository contains the Jupyter notebook with the backtest of our strategy and the source code of the interactive Streamlit app built around the same strategy.

- **Interactive app:** https://financial-modelling-project.streamlit.app
- **Notebook:** [`BN_final.ipynb`](BN_final.ipynb)

## The strategy

A global portfolio of three low-cost ETFs, rebalanced to fixed target weights on the last trading day of each quarter:

| ETF | What it holds | Weight |
|---|---|---|
| VTI | US stock market | 48% |
| VXUS | Stocks outside the US (developed and emerging markets) | 32% |
| BND | Investment-grade US bonds | 20% |

Benchmarks: an 80/20 benchmark (80% ACWI + 20% BND, rebalanced quarterly, no costs) and ACWI alone (100% global equities).
Backtest period: 1 April 2011 to 31 December 2025, daily data, in USD, with 10 bps transaction costs on rebalancing.

## Repository contents

| File | Description |
|---|---|
| `BN_final.ipynb` | Notebook: data, backtest, performance measures, cost sensitivity, robustness analysis and consistency checks |
| `app.py` | Source code of the Streamlit app |
| `requirements.txt` | Python packages needed to run the app |
| `.streamlit/config.toml` | Visual theme of the app |

## How to run the notebook

1. Open `BN_final.ipynb` in Google Colab (colab.research.google.com) with a Python 3 runtime.
2. Select **Runtime → Run all**. The first cell installs the required packages.
3. All data are downloaded from public APIs when the notebook runs, so no data files are needed (an internet connection is required).

## How to run the app

The app is deployed at https://financial-modelling-project.streamlit.app. To run it locally (Python 3.10 or later):

```bash
pip install -r requirements.txt
streamlit run app.py
```

## What the app does

The user can change a meaningful assumption of the strategy and see the resulting performance against both benchmarks:

- equity weight and US share of equities
- rebalancing frequency (monthly, quarterly or annual)
- transaction costs
- sample start and end dates
- investor currency (USD or EUR; in EUR mode returns are converted with the EUR/USD rate from FRED)

It shows cumulative performance, performance measures (average annualised return, CAGR, volatility, Sharpe ratio, alpha, beta, tracking error, information ratio), drawdown, calendar-year returns and cost sensitivity. It also includes a short suitability questionnaire.

**Consistency with the notebook:** the app uses the same data sources and the same calculations as the notebook. With the default settings (80% equities, 60% US, quarterly rebalancing, 10 bps, 1 April 2011 to 31 December 2025, USD), it shows the same results as the notebook and as Tables 1 to 3 of the prospectus.

## Data sources

- Daily ETF prices adjusted for dividends and splits: Yahoo Finance, via `yfinance`
- Risk-free rate: 3-month US Treasury bill rate (series `DTB3`), FRED, via `pandas_datareader`
- EUR mode of the app only: EUR/USD exchange rate (`DEXUSEU`) and 3-month euro interbank rate (`IR3TIB01EZM156N`), FRED

## Disclaimer

This is a historical simulation prepared for a university assignment. It is not investment advice. Past performance does not guarantee future results.

## Use of generative AI

ChatGPT and Claude (Anthropic) were used to clarify concepts, help write and review the code of the notebook and of the app, and improve the documentation. The group reviewed all suggestions and checked the results against the notebook output.
