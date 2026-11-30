# Global 80/20 portfolio - interactive backtest
# Same calculations as the group notebook

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import yfinance as yf
from pandas_datareader.data import DataReader
from datetime import date
import statsmodels.formula.api as smf
import streamlit as st

trading_days = 252

st.set_page_config(page_title='Global 80/20 Portfolio', layout='wide')
st.title('Global 80/20 Portfolio – Backtest')
st.write('Strategy: US equities (VTI), international equities (VXUS) and bonds (BND), '
         'with fixed weights and periodic rebalancing. '
         'Change the assumptions in the sidebar and see how performance changes.')

# ---------------------------------------------------------------
# User inputs (default values = the strategy in the prospectus)
# ---------------------------------------------------------------
st.sidebar.header('Assumptions')
equity_pct = st.sidebar.slider('Equity weight (%)', 0, 100, 80, step=5)
us_pct = st.sidebar.slider('US share of equities (%)', 0, 100, 60, step=5)
frequency = st.sidebar.selectbox('Rebalancing frequency', ['Quarterly', 'Monthly', 'Annual'])
cost_bps = st.sidebar.slider('Transaction costs (bps)', 0, 50, 10, step=5)
start = st.sidebar.date_input('Start date', date(2011, 4, 1),
                              min_value=date(2011, 4, 1), max_value=date(2025, 1, 1))
end = st.sidebar.date_input('End date', date(2025, 12, 31),
                            min_value=date(2012, 1, 1), max_value=date(2025, 12, 31))

equity = equity_pct / 100
us = us_pct / 100
tickers = ['VTI', 'VXUS', 'BND']
portfolio_weights = np.array([equity * us, equity * (1 - us), 1 - equity])

bench_tickers = ['ACWI', 'BND']
bench_weights = np.array([equity, 1 - equity])

period_code = {'Monthly': 'M', 'Quarterly': 'Q', 'Annual': 'Y'}[frequency]

st.sidebar.write('**Portfolio weights**')
st.sidebar.write(f'VTI {portfolio_weights[0]:.0%} · VXUS {portfolio_weights[1]:.0%} · BND {portfolio_weights[2]:.0%}')
st.sidebar.write(f'**Benchmark:** {equity:.0%} ACWI + {1 - equity:.0%} BND')


# ---------------------------------------------------------------
# Data (downloaded once and cached)
# ---------------------------------------------------------------
@st.cache_data
def load_data():
    data_start = date(2011, 4, 1)
    data_end = date(2025, 12, 31)
    all_tickers = ['VTI', 'VXUS', 'BND', 'ACWI']
    # yfinance does not include the end date, so we ask for data until 1 January 2026
    prices = yf.download(all_tickers, start=data_start, end=date(2026, 1, 1),
                         auto_adjust=True)['Close']
    prices = prices[all_tickers]
    # Risk-free rate as a column of prices, then drop days with any missing value
    rf = DataReader('DTB3', 'fred', data_start, data_end)
    prices['RF'] = rf['DTB3']
    prices = prices.dropna()
    rf_daily = prices['RF'] / 100 / trading_days
    return prices[all_tickers], rf_daily


if start >= end:
    st.error('The start date must be before the end date.')
    st.stop()

all_prices, all_rf = load_data()
prices = all_prices.loc[str(start):str(end)]
returns = prices.pct_change().dropna()
rf_daily = all_rf.loc[returns.index]

# Last trading day of each rebalancing period
rebalance_days = returns.groupby(returns.index.to_period(period_code)).tail(1).index


# ---------------------------------------------------------------
# Backtest and performance (same as the notebook)
# ---------------------------------------------------------------
def backtest(asset_returns, weights, cost_bps):
    holdings = weights * 1.0
    values = []
    turnovers = []
    for day in asset_returns.index:
        holdings = holdings * (1 + asset_returns.loc[day].values)
        total = holdings.sum()
        if day in rebalance_days:
            turnover = np.abs(total * weights - holdings).sum() / total
            total = total * (1 - turnover * cost_bps / 10000)
            holdings = total * weights
            turnovers.append(turnover)
        values.append(total)
    values = pd.Series(values, index=asset_returns.index)
    daily_returns = values.pct_change()
    daily_returns.iloc[0] = values.iloc[0] - 1
    return daily_returns, np.mean(turnovers)


years = len(returns) / trading_days
rf_annual = (1 + rf_daily.mean()) ** trading_days - 1


def performance(port, bench):
    mean_return_annualized = (1 + port.mean()) ** trading_days - 1
    # Total return: (final value - initial value) / initial value, starting from 1
    cumulative = (1 + port).cumprod()
    initial_value = 1
    total_return = (cumulative.iloc[-1] - initial_value) / initial_value
    annualized_return = (1 + total_return) ** (1 / years) - 1
    volatility = port.std() * np.sqrt(trading_days)
    sharpe_ratio = (mean_return_annualized - rf_annual) / volatility
    data = pd.DataFrame({'Portfolio_Excess': port - rf_daily,
                         'Market_Excess': bench - rf_daily})
    CAPM_fit = smf.ols(formula='Portfolio_Excess ~ Market_Excess', data=data).fit()
    beta = CAPM_fit.params['Market_Excess']
    alpha_annualized = (1 + CAPM_fit.params['Intercept']) ** trading_days - 1
    alpha_pvalue = CAPM_fit.pvalues['Intercept']
    r_squared_adj = CAPM_fit.rsquared_adj
    active_return = port - bench
    tracking_error = active_return.std() * np.sqrt(trading_days)
    information_ratio = active_return.mean() * trading_days / tracking_error if tracking_error > 0 else np.nan
    return pd.Series({'Average annualized return': mean_return_annualized,
                      'Annualized return (CAGR)': annualized_return,
                      'Volatility': volatility,
                      'Sharpe ratio': sharpe_ratio,
                      'Alpha (annualized)': alpha_annualized,
                      'Alpha p-value': alpha_pvalue,
                      'Beta': beta,
                      'R-squared (adj.)': r_squared_adj,
                      'Tracking error': tracking_error,
                      'Information ratio': information_ratio})


returns['Portfolio'], avg_turnover = backtest(returns[tickers], portfolio_weights, cost_bps)
returns['Benchmark'], _ = backtest(returns[bench_tickers], bench_weights, 0)
returns['ACWI_only'] = returns['ACWI']

# ---------------------------------------------------------------
# Output
# ---------------------------------------------------------------
series = ['Portfolio', 'Benchmark', 'ACWI_only']
CumulativeReturns = (1 + returns[series]).cumprod()
CumulativeReturns.loc[prices.index[0]] = 1
CumulativeReturns = CumulativeReturns.sort_index()
CumulativeReturns.columns = ['Portfolio', f'Benchmark ({equity:.0%} ACWI / {1 - equity:.0%} BND)', 'ACWI']

drawdown = CumulativeReturns / CumulativeReturns.cummax() - 1

col1, col2, col3, col4 = st.columns(4)
stats = performance(returns['Portfolio'], returns['Benchmark'])
col1.metric('Final value of 1 USD', f'{CumulativeReturns.iloc[-1, 0]:.2f}',
            f'{CumulativeReturns.iloc[-1, 0] - CumulativeReturns.iloc[-1, 1]:+.2f} vs benchmark')
col2.metric('Annualized return (CAGR)', f"{stats['Annualized return (CAGR)']:.2%}")
col3.metric('Volatility', f"{stats['Volatility']:.2%}")
col4.metric('Maximum drawdown', f'{drawdown.iloc[:, 0].min():.2%}')

st.subheader('Cumulative performance (start = 1)')
fig, ax = plt.subplots(figsize=(10, 4.5))
CumulativeReturns.plot(ax=ax)
ax.set_ylabel('Value')
st.pyplot(fig)

st.subheader('Performance measures')
# Table 1: measures of each series on its own (same as the notebook)
standalone = ['Average annualized return', 'Annualized return (CAGR)', 'Volatility', 'Sharpe ratio']
table = pd.DataFrame({
    'Portfolio': stats,
    'Benchmark': performance(returns['Benchmark'], returns['ACWI_only']),
    'ACWI': performance(returns['ACWI_only'], returns['Benchmark'])})
table = table.loc[standalone]
st.dataframe(table.round(4), width='stretch')

fig3, axes = plt.subplots(1, 2, figsize=(12, 4))
(table.loc[['Average annualized return', 'Volatility']] * 100).T.plot(kind='bar', ax=axes[0], rot=0)
axes[0].set_title('Average annualized return and volatility')
axes[0].set_ylabel('%')
table.loc['Sharpe ratio'].plot(kind='bar', ax=axes[1], rot=0)
axes[1].set_title('Sharpe ratio')
st.pyplot(fig3)

# Table 2: portfolio measured against each benchmark (same as the notebook)
st.write('Portfolio measured against each benchmark:')
relative = ['Alpha (annualized)', 'Alpha p-value', 'Beta', 'R-squared (adj.)',
            'Tracking error', 'Information ratio']
vs_bench = pd.DataFrame({
    f'vs Benchmark ({equity:.0%} ACWI / {1 - equity:.0%} BND)': stats,
    'vs ACWI': performance(returns['Portfolio'], returns['ACWI_only'])})
st.dataframe(vs_bench.loc[relative].round(4), width='stretch')

st.subheader('Drawdown')
fig2, ax2 = plt.subplots(figsize=(10, 3.5))
drawdown.plot(ax=ax2)
ax2.set_ylabel('Drawdown')
st.pyplot(fig2)

st.caption(f'Sample: {prices.index[0].date()} to {prices.index[-1].date()} · '
           f'Average risk-free rate (3-month T-bill): {rf_annual:.2%} · '
           f'Average turnover per rebalance: {avg_turnover:.2%} · '
           'Data: Yahoo Finance (adjusted prices) and FRED (DTB3). '
           'Benchmarks have no transaction costs. Past performance does not guarantee future results.')
