# Orbit Global - interactive backtest of our group strategy
# Same calculations as the group notebook (with the default settings and USD)

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import yfinance as yf
from pandas_datareader.data import DataReader
from datetime import date
import statsmodels.formula.api as smf
import streamlit as st

trading_days = 252
FUND_NAME = 'Orbit Global'

st.set_page_config(page_title=FUND_NAME, layout='wide')

# ---------------------------------------------------------------
# Look and feel (dark background, gradient cards, pill tabs)
# ---------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');
.stApp, .stMarkdown, .stButton button, .stDownloadButton button, input, label { font-family: 'DM Sans', sans-serif; }
.block-container { padding-top: 2rem; max-width: 1250px; }
h2, h3 { letter-spacing: -0.01em; font-weight: 500 !important; }

.logo { position: relative; display: inline-block; width: 30px; height: 30px; border-radius: 50%; flex: none;
        background: radial-gradient(circle at 35% 30%, #ffd2ad 0%, #ff8a5b 40%, #6f6cff 95%); }
.logo:after { content: ""; position: absolute; left: -9px; top: 9px; width: 46px; height: 12px; border-radius: 50%;
        border: 1.6px solid rgba(255,255,255,0.75); transform: rotate(-18deg); }
.brand { position: relative; display: flex; align-items: center; gap: 14px; }
.brand .name { font-size: 0.95rem; letter-spacing: 0.16em; text-transform: uppercase; color: #e9e9ee; font-weight: 500; }
.side-brand { display: flex; align-items: center; gap: 12px; margin: 4px 0 14px; }
.side-brand .name { font-size: 1.05rem; font-weight: 500; color: #f1f1f4; letter-spacing: 0.02em; }

.hero { position: relative; overflow: hidden; border-radius: 32px; padding: 34px 40px 36px;
        background: #121216; border: 1px solid #23232a; margin-bottom: 18px; }
.hero:before { content: ""; position: absolute; width: 460px; height: 460px; right: -90px; top: -170px;
        background: radial-gradient(circle, #ffb07a 0%, #ff7a45 28%, #6f6cff 55%, rgba(0,0,0,0) 72%);
        filter: blur(34px); opacity: 0.9; }
.hero:after { content: ""; position: absolute; width: 700px; height: 700px; right: -260px; top: -300px;
        border: 1px solid rgba(255,255,255,0.18); border-radius: 50%; }
.hero .title { position: relative; font-size: 2.6rem; font-weight: 500; line-height: 1.1; margin: 22px 0 12px; color: #fff; letter-spacing: -0.02em; }
.hero .text { position: relative; max-width: 640px; color: #c9c9d1; font-size: 1.02rem; }
.hero .pills { position: relative; margin-top: 18px; display: flex; gap: 8px; flex-wrap: wrap; }
.hero .pill { border: 1px solid #3a3a44; border-radius: 999px; padding: 5px 14px; font-size: 0.85rem; color: #e6e6ea; background: rgba(18,18,22,0.6); }

.kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin: 6px 0 22px; }
@media (max-width: 900px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.kpi { position: relative; overflow: hidden; border-radius: 28px; padding: 20px 22px; min-height: 160px; color: #fff; cursor: help; }
.kpi .label { font-size: 0.95rem; opacity: 0.92; }
.kpi .value { font-size: 2.35rem; font-weight: 500; margin-top: 30px; letter-spacing: -0.02em; line-height: 1; }
.kpi .value small { font-size: 1rem; opacity: 0.85; margin-left: 4px; }
.kpi .sub { font-size: 0.85rem; opacity: 0.88; margin-top: 8px; }
.kpi.coral { background: linear-gradient(165deg, #4d4660 0%, #b9737a 65%, #e39184 100%); }
.kpi.sage  { background: radial-gradient(circle at 62% 62%, #0b0d0c 0%, #26322d 42%, #8aa596 100%); }
.kpi.pink  { background: radial-gradient(circle at 62% 55%, #7d1149 0%, #c4549a 42%, #e7a9d2 100%); }
.kpi.blue  { background: radial-gradient(circle at 38% 72%, #05060f 0%, #2a3cab 55%, #4359dd 100%); }

.insight { border-radius: 24px; padding: 18px 22px; background: #15151a; border: 1px solid #26262e; margin: 4px 0 18px; }
.insight b { color: #ffb07a; }
.insight ul { margin: 6px 0 0 0; padding-left: 18px; }
.insight li { margin: 4px 0; color: #d6d6dc; }

.verdict { border-radius: 28px; padding: 24px 26px; margin: 10px 0 16px; color: #fff;
           background: radial-gradient(circle at 85% 20%, rgba(255,138,91,0.55) 0%, rgba(111,108,255,0.35) 35%, #121216 70%);
           border: 1px solid #26262e; }
.verdict .tag { font-size: 0.8rem; letter-spacing: 0.14em; text-transform: uppercase; color: #c9c9d1; }
.verdict .big { font-size: 2rem; font-weight: 500; margin: 8px 0 6px; letter-spacing: -0.02em; }
.verdict .text { color: #d6d6dc; max-width: 720px; }

.stTabs [role="tablist"] { gap: 8px; }
.stTabs [role="tab"] { border: 1px solid #34343d; border-radius: 999px; padding: 6px 18px; height: auto; background: transparent; }
.stTabs [role="tab"][aria-selected="true"] { background: #f1f1f4; }
.stTabs [role="tab"][aria-selected="true"] p { color: #0b0b0d; }
.stTabs .react-aria-SelectionIndicator { display: none; }
div[data-testid="stExpander"] details { border-radius: 18px; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# User inputs (default values = the strategy in the prospectus)
# ---------------------------------------------------------------
DEFAULTS = {'equity_pct': 80, 'us_pct': 60, 'frequency': 'Quarterly', 'cost_bps': 10,
            'start': date(2011, 4, 1), 'end': date(2025, 12, 31), 'currency': 'USD'}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_settings():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value
    st.session_state['just_reset'] = True


st.sidebar.markdown(f'<div class="side-brand"><span class="logo"></span><span class="name">{FUND_NAME}</span></div>',
                    unsafe_allow_html=True)
st.sidebar.markdown('### Assumptions')
st.sidebar.caption('Change any assumption and the whole app updates.')
equity_pct = st.sidebar.slider('Equity weight (%)', 0, 100, step=5, key='equity_pct',
                               help='Share of the portfolio in equities (VTI + VXUS). The rest goes to bonds (BND).')
us_pct = st.sidebar.slider('US share of equities (%)', 0, 100, step=5, key='us_pct',
                           help='How the equity part is split between the US (VTI) and the rest of the world (VXUS).')
frequency = st.sidebar.selectbox('Rebalancing frequency', ['Quarterly', 'Monthly', 'Annual'], key='frequency',
                                 help='How often the portfolio is brought back to the target weights.')
cost_bps = st.sidebar.slider('Transaction costs (bps)', 0, 50, step=5, key='cost_bps',
                             help='Cost paid on the amount traded at each rebalancing. 1 bp = 0.01%.')
currency = st.sidebar.radio('Investor currency', ['USD', 'EUR'], key='currency', horizontal=True,
                            help='EUR shows the results as seen by a euro investor: every return is converted '
                                 'with the EUR/USD exchange rate, so currency moves are included.')
start = st.sidebar.date_input('Start date', value=None, min_value=date(2011, 4, 1), max_value=date(2025, 1, 1), key='start')
end = st.sidebar.date_input('End date', value=None, min_value=date(2012, 1, 1), max_value=date(2025, 12, 31), key='end')
st.sidebar.button('Reset to prospectus strategy', on_click=reset_settings, width='stretch')

equity = equity_pct / 100
us = us_pct / 100
tickers = ['VTI', 'VXUS', 'BND']
portfolio_weights = np.array([equity * us, equity * (1 - us), 1 - equity])

bench_tickers = ['ACWI', 'BND']
bench_weights = np.array([equity, 1 - equity])

period_code = {'Monthly': 'M', 'Quarterly': 'Q', 'Annual': 'Y'}[frequency]

st.sidebar.markdown('---')
st.sidebar.markdown('**Portfolio weights**')
st.sidebar.write(f'VTI {portfolio_weights[0]:.0%} · VXUS {portfolio_weights[1]:.0%} · BND {portfolio_weights[2]:.0%}')
st.sidebar.markdown(f'**Benchmark:** {equity:.0%} ACWI + {1 - equity:.0%} BND')

# Notifications when the settings change
current = {key: st.session_state[key] for key in DEFAULTS}
is_default = current == DEFAULTS
previous = st.session_state.get('previous_settings')
if st.session_state.pop('just_reset', False):
    st.toast('Back to the prospectus strategy: 80/20, 60% US, quarterly, 10 bps, USD.')
elif st.session_state.pop('quiz_loaded', None) is not None:
    st.toast(f'Loaded the suggested mix: {equity_pct}% equities / {100 - equity_pct}% bonds.')
elif previous is not None and previous != current:
    st.toast(f'Updated: {equity_pct}% equities · {us_pct}% US · {frequency} · {cost_bps} bps · {currency}')
st.session_state['previous_settings'] = current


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



@st.cache_data
def load_euro_data(_price_index):
    # EUR/USD exchange rate (USD per 1 EUR) and 3-month euro interbank rate (annual %, monthly data), from FRED
    data_start = date(2011, 1, 1)
    data_end = date(2025, 12, 31)
    fx = DataReader('DEXUSEU', 'fred', data_start, data_end)['DEXUSEU']
    eur_rate = DataReader('IR3TIB01EZM156N', 'fred', data_start, data_end)['IR3TIB01EZM156N']
    # Use the last value known on each trading day (forward fill only uses past information)
    fx = fx.reindex(fx.index.union(_price_index)).ffill().reindex(_price_index)
    eur_rate = eur_rate.reindex(eur_rate.index.union(_price_index)).ffill().reindex(_price_index)
    return fx, eur_rate / 100 / trading_days

if start is None or end is None:
    st.warning('Please choose a start and an end date in the sidebar.')
    st.stop()
if start >= end:
    st.error('The start date must be before the end date. Please change the dates in the sidebar.')
    st.stop()

with st.spinner('Downloading market data from Yahoo Finance and FRED...'):
    all_prices, all_rf = load_data()
prices = all_prices.loc[str(start):str(end)]
returns = prices.pct_change().dropna()
rf_daily = all_rf.loc[returns.index]

# Euro investor: convert every USD return into EUR with the exchange rate
fx_effect = None
if currency == 'EUR':
    try:
        with st.spinner('Downloading EUR/USD exchange rates from FRED...'):
            fx_all, eur_rf_all = load_euro_data(all_prices.index)
        fx = fx_all.loc[prices.index]
        # A USD asset earns (1 + r_usd) in dollars; in euros it also gains or loses the change in EUR/USD
        fx_factor = (fx.shift(1) / fx).loc[returns.index]
        usd_returns = returns.copy()
        returns = (1 + returns).mul(fx_factor, axis=0) - 1
        rf_daily = eur_rf_all.loc[returns.index].fillna(rf_daily)
        fx_effect = {'usd_per_eur_start': fx.iloc[0], 'usd_per_eur_end': fx.iloc[-1], 'usd_returns': usd_returns}
    except Exception:
        st.warning('The exchange-rate data could not be downloaded right now, so the results are shown in USD. Error: ' + repr(__import__('sys').exc_info()[1])[:400])
        currency = 'USD'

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
    mean_return_annualised = (1 + port.mean()) ** trading_days - 1
    # Total return: (final value - initial value) / initial value, starting from 1
    cumulative = (1 + port).cumprod()
    initial_value = 1
    total_return = (cumulative.iloc[-1] - initial_value) / initial_value
    annualised_return = (1 + total_return) ** (1 / years) - 1
    volatility = port.std() * np.sqrt(trading_days)
    sharpe_ratio = (mean_return_annualised - rf_annual) / volatility
    data = pd.DataFrame({'Portfolio_Excess': port - rf_daily,
                         'Market_Excess': bench - rf_daily})
    CAPM_fit = smf.ols(formula='Portfolio_Excess ~ Market_Excess', data=data).fit()
    beta = CAPM_fit.params['Market_Excess']
    alpha_annualised = (1 + CAPM_fit.params['Intercept']) ** trading_days - 1
    alpha_pvalue = CAPM_fit.pvalues['Intercept']
    # Same regression with Newey-West (HAC) standard errors, five lags (notebook Section 8.2)
    CAPM_hac = smf.ols(formula='Portfolio_Excess ~ Market_Excess', data=data).fit(
        cov_type='HAC', cov_kwds={'maxlags': 5}, use_t=True)
    alpha_pvalue_hac = CAPM_hac.pvalues['Intercept']
    r_squared_adj = CAPM_fit.rsquared_adj
    active_return = port - bench
    tracking_error = active_return.std() * np.sqrt(trading_days)
    information_ratio = active_return.mean() * trading_days / tracking_error if tracking_error > 0 else np.nan
    return pd.Series({'Average annualised return': mean_return_annualised,
                      'Annualised return (CAGR)': annualised_return,
                      'Volatility': volatility,
                      'Sharpe ratio': sharpe_ratio,
                      'Alpha (annualised)': alpha_annualised,
                      'Alpha p-value (OLS)': alpha_pvalue,
                      'Alpha p-value (HAC)': alpha_pvalue_hac,
                      'Beta': beta,
                      'R-squared (adj.)': r_squared_adj,
                      'Tracking error': tracking_error,
                      'Information ratio': information_ratio})


returns['Strategy'], avg_turnover = backtest(returns[tickers], portfolio_weights, cost_bps)
returns['Benchmark'], _ = backtest(returns[bench_tickers], bench_weights, 0)
returns['ACWI_only'] = returns['ACWI']


# ---------------------------------------------------------------
# Output
# ---------------------------------------------------------------
bench_label = f'{equity_pct}/{100 - equity_pct} benchmark'
series = ['Strategy', 'Benchmark', 'ACWI_only']
CumulativeReturns = (1 + returns[series]).cumprod()
CumulativeReturns.loc[prices.index[0]] = 1
cur = currency
CumulativeReturns = CumulativeReturns.sort_index()
CumulativeReturns.columns = ['Strategy', bench_label, 'ACWI']

drawdown = CumulativeReturns / CumulativeReturns.cummax() - 1

# Same colour for each series in every chart
colors = {'Strategy': '#2b8fd6', bench_label: '#e0662a', 'ACWI': '#9a9a9a'}
short_names = ['Strategy', bench_label, 'ACWI']
short_colors = [colors['Strategy'], colors[bench_label], colors['ACWI']]


def format_table(df, pct_rows, decimals=None):
    # Percent rows shown as 9.00%, the others as plain numbers
    decimals = decimals or {}
    styler = df.style
    for row in df.index:
        if row in pct_rows:
            fmt = '{:.2%}'
        else:
            fmt = '{:.' + str(decimals.get(row, 2)) + 'f}'
        styler = styler.format(fmt, subset=pd.IndexSlice[[row], :])
    return styler


def style_fig(fig, height=420, y_title=None, y_format=None, title=None):
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(family='DM Sans, sans-serif', color='#d8d8de', size=13),
                      title=dict(text=title, font=dict(size=15, color='#f1f1f4')) if title else None,
                      height=height, margin=dict(l=10, r=10, t=50 if title else 10, b=10),
                      legend=dict(orientation='h', yanchor='bottom', y=1.02, x=0, bgcolor='rgba(0,0,0,0)'),
                      hoverlabel=dict(bgcolor='#1c1c22', bordercolor='#3a3a44', font=dict(color='#ffffff')))
    fig.update_xaxes(showgrid=False, linecolor='#2c2c33')
    fig.update_yaxes(gridcolor='rgba(255,255,255,0.07)', zeroline=False, title=y_title, tickformat=y_format)
    return fig


def line_chart(df, y_title, y_format, dashed=(), fill_portfolio=False):
    fig = go.Figure()
    for name in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df[name], name=name, mode='lines',
            line=dict(color=colors[name], width=2.4 if name == 'Strategy' else 1.6,
                      dash='dot' if name in dashed else 'solid'),
            fill='tozeroy' if (fill_portfolio and name == 'Strategy') else None,
            fillcolor='rgba(43,143,214,0.14)',
            hovertemplate='%{y:' + y_format + '}'))
    style_fig(fig, y_title=y_title, y_format=y_format)
    fig.update_layout(hovermode='x unified')
    return fig


def bar_chart(values, title, y_format, text_format):
    fig = go.Figure(go.Bar(x=short_names, y=values, marker_color=short_colors, marker_line_width=0,
                           texttemplate='%{y:' + text_format + '}', textposition='outside', cliponaxis=False,
                           hovertemplate='%{y:' + text_format + '}<extra></extra>'))
    style_fig(fig, height=330, y_format=y_format, title=title)
    fig.update_layout(showlegend=False, bargap=0.45)
    return fig


rf_name = '3-month euro interbank rate' if cur == 'EUR' else '3-month US T-bill'
stats = performance(returns['Strategy'], returns['Benchmark'])
bench_stats = performance(returns['Benchmark'], returns['ACWI_only'])
acwi_stats = performance(returns['ACWI_only'], returns['Benchmark'])
stats_acwi = performance(returns['Strategy'], returns['ACWI_only'])

final_value = CumulativeReturns.iloc[-1, 0]
final_bench = CumulativeReturns.iloc[-1, 1]
max_dd = drawdown['Strategy'].min()
max_dd_bench = drawdown[bench_label].min()

# Worst fall of the portfolio: when it happened and how long it took to recover
trough_day = drawdown['Strategy'].idxmin()
peak_day = CumulativeReturns['Strategy'].loc[:trough_day].idxmax()
after_trough = CumulativeReturns['Strategy'].loc[trough_day:]
recovered = after_trough[after_trough >= CumulativeReturns['Strategy'].loc[peak_day]]
if len(recovered) > 0:
    recovery_text = f'it took {(recovered.index[0] - trough_day).days} days to get back to the previous high'
else:
    recovery_text = 'it had not yet recovered its previous high by the end of the sample'

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
st.markdown(f"""
<div class="hero">
<div class="brand"><span class="logo"></span><span class="name">{FUND_NAME}</span></div>
<div class="title">The whole world,<br>in one portfolio.</div>
<div class="text">A simple, low-cost way to own the world: US and international equities for long-term growth,
with bonds to soften the falls. Change the assumptions in the sidebar and see how the strategy would have performed.</div>
<div class="pills">
<span class="pill">VTI {portfolio_weights[0]:.0%}</span>
<span class="pill">VXUS {portfolio_weights[1]:.0%}</span>
<span class="pill">BND {portfolio_weights[2]:.0%}</span>
<span class="pill">{frequency} rebalancing</span>
<span class="pill">{cost_bps} bps costs</span>
<span class="pill">{prices.index[0]:%b %Y} – {prices.index[-1]:%b %Y}</span>
<span class="pill">{cur} investor</span>
</div>
</div>
""", unsafe_allow_html=True)

# Messages about the current settings
years_in_sample = len(returns) / trading_days
if is_default:
    st.success('You are viewing the strategy described in the prospectus. '
               'These are the same numbers as in our notebook.')
else:
    st.info('You are exploring a variation of the prospectus strategy. '
            'Use "Reset to prospectus strategy" in the sidebar to go back.')
if years_in_sample < 3:
    st.warning(f'The sample covers only {years_in_sample:.1f} years. With such a short period the measures '
               'are very sensitive to a few events, so read them with care.')
if equity_pct in (0, 100):
    st.warning('With 0% or 100% in equities, the portfolio holds only one asset class, '
               'so it is no longer a balanced portfolio like the one in the prospectus.')

tab_overview, tab_bench, tab_risk, tab_costs, tab_fit, tab_about = st.tabs(
    ['Overview', 'vs Benchmarks', 'Risk', 'Costs', 'Is this for you?', 'About the strategy'])

# ---------------------------------------------------------------
# Tab 1: Overview
# ---------------------------------------------------------------
with tab_overview:
    st.markdown(f"""
<div class="kpi-grid">
<div class="kpi coral" title="What {cur} 1 invested at the start would be worth at the end, after costs.">
<div class="label">Final value of {cur} 1</div>
<div class="value">{final_value:.2f}<small>{cur}</small></div>
<div class="sub">{final_value - final_bench:+.2f} vs benchmark</div>
</div>
<div class="kpi sage" title="Average yearly growth rate over the whole period (compound annual growth rate).">
<div class="label">Annualised return (CAGR)</div>
<div class="value">{stats['Annualised return (CAGR)'] * 100:.2f}<small>%</small></div>
<div class="sub">Benchmark {bench_stats['Annualised return (CAGR)']:.2%}</div>
</div>
<div class="kpi pink" title="How much returns move up and down in a typical year. Higher means a bumpier ride.">
<div class="label">Volatility</div>
<div class="value">{stats['Volatility'] * 100:.2f}<small>%</small></div>
<div class="sub">ACWI {acwi_stats['Volatility']:.2%}</div>
</div>
<div class="kpi blue" title="The largest fall from a previous high. It shows the worst loss an investor would have lived through.">
<div class="label">Maximum drawdown</div>
<div class="value">{max_dd * 100:.2f}<small>%</small></div>
<div class="sub">Benchmark {max_dd_bench:.2%}</div>
</div>
</div>
""", unsafe_allow_html=True)

    better = 'above' if final_value >= final_bench else 'below'
    st.markdown(f"""
<div class="insight">
<b>Key insights</b>
<ul>
<li>{cur} 1 invested on {prices.index[0]:%d %b %Y} would have grown to <b>{final_value:.2f} {cur}</b>, {better} the benchmark ({final_bench:.2f} {cur}).</li>
<li>The worst fall was <b>{max_dd:.1%}</b>, from {peak_day:%b %Y} to {trough_day:%b %Y}; {recovery_text}.</li>
<li>The portfolio was {'less' if stats['Volatility'] < acwi_stats['Volatility'] else 'more'} volatile than an all-equity investment in the ACWI
({stats['Volatility']:.1%} vs {acwi_stats['Volatility']:.1%} a year), mainly because of the {1 - equity:.0%} in bonds.</li>
</ul>
</div>
""", unsafe_allow_html=True)

    if fx_effect is not None:
        usd_port, _ = backtest(fx_effect['usd_returns'][tickers], portfolio_weights, cost_bps)
        usd_cagr = (1 + usd_port).prod() ** (1 / years) - 1
        fx_change = fx_effect['usd_per_eur_start'] / fx_effect['usd_per_eur_end'] - 1
        direction = 'rose' if fx_change > 0 else 'fell'
        st.info(f'Euro investor view. Over this period the dollar {direction} {abs(fx_change):.1%} against the euro '
                f'(EUR/USD went from {fx_effect["usd_per_eur_start"]:.2f} to {fx_effect["usd_per_eur_end"]:.2f}). '
                f'For a euro investor the CAGR is {stats["Annualised return (CAGR)"]:.2%}, against {usd_cagr:.2%} in dollars: '
                f'the currency {"added" if stats["Annualised return (CAGR)"] > usd_cagr else "removed"} '
                f'{abs(stats["Annualised return (CAGR)"] - usd_cagr):.2%} a year. The benchmarks are converted in the same way, '
                'so the comparison stays fair. The risk-free rate is the 3-month euro interbank rate.')

    st.subheader(f'Growth of {cur} 1')
    st.caption('Hover to see the values on each date. Drag to zoom in on a period, double-click to reset.')
    st.plotly_chart(line_chart(CumulativeReturns, f'Portfolio value ({cur})', '.2f', dashed=('ACWI',)), width='stretch')

    st.subheader('Performance measures')
    standalone = ['Average annualised return', 'Annualised return (CAGR)', 'Volatility', 'Sharpe ratio']
    table = pd.DataFrame({'Strategy': stats, bench_label: bench_stats, 'ACWI': acwi_stats}).loc[standalone]
    st.dataframe(format_table(table, pct_rows=standalone[:3], decimals={'Sharpe ratio': 3}), width='stretch')

    left, middle, right = st.columns(3)
    left.plotly_chart(bar_chart(table.loc['Average annualised return'], 'Average annualised return', '.0%', '.1%'),
                      width='stretch')
    middle.plotly_chart(bar_chart(table.loc['Volatility'], 'Volatility', '.0%', '.1%'), width='stretch')
    right.plotly_chart(bar_chart(table.loc['Sharpe ratio'], 'Sharpe ratio', '.1f', '.3f'), width='stretch')

    with st.expander('How to read these measures'):
        st.markdown(f"""
- **Average annualised return**: the average daily return, compounded over a year (252 trading days).
- **Annualised return (CAGR)**: the yearly growth rate that turns {cur} 1 into the final value. It is what an investor actually earned per year.
- **Volatility**: how much returns move around in a typical year. Higher volatility means a bumpier ride.
- **Sharpe ratio**: return above the risk-free rate ({rf_annual:.2%} a year on average, {rf_name}) per unit of volatility. Higher is better: more return for each unit of risk.
""")

# ---------------------------------------------------------------
# Tab 2: vs Benchmarks
# ---------------------------------------------------------------
with tab_bench:
    st.subheader('Strategy measured against each benchmark')
    relative = ['Alpha (annualised)', 'Alpha p-value (OLS)', 'Alpha p-value (HAC)', 'Beta', 'R-squared (adj.)',
                'Tracking error', 'Information ratio']
    vs_bench = pd.DataFrame({f'vs {bench_label}': stats, 'vs ACWI': stats_acwi}).loc[relative]
    st.dataframe(format_table(vs_bench, pct_rows=['Alpha (annualised)', 'Tracking error'],
                              decimals={'Alpha p-value (OLS)': 3, 'Alpha p-value (HAC)': 3, 'Beta': 3,
                                        'R-squared (adj.)': 3, 'Information ratio': 3}), width='stretch')

    p_ols, p_hac = stats['Alpha p-value (OLS)'], stats['Alpha p-value (HAC)']
    if max(p_ols, p_hac) < 0.05:
        st.success(f'Against the {bench_label}, alpha is {stats["Alpha (annualised)"]:.2%} a year and statistically '
                   f'significant at the 5% level (p-value {p_ols:.3f} with OLS, {p_hac:.3f} with HAC standard errors).')
    else:
        st.info(f'Against the {bench_label}, alpha is {stats["Alpha (annualised)"]:.2%} a year, but it is not statistically '
                f'significant at the 5% level (p-value {p_ols:.3f} with OLS, {p_hac:.3f} with HAC standard errors): '
                'we cannot rule out that the difference is due to chance.')

    with st.expander('How to read these measures'):
        st.markdown("""
- **Alpha (annualised)**: the return the strategy earned above what its exposure to the benchmark explains (CAPM regression on daily excess returns, annualised).
- **Alpha p-value**: below 0.05 means the alpha is statistically different from zero. The OLS p-value uses ordinary standard errors; the HAC p-value uses Newey-West standard errors with five lags, which allow for heteroskedasticity and autocorrelation in daily returns.
- **Beta**: how much the strategy moves when the benchmark moves 1%. Not annualised.
- **R-squared (adj.)**: share of the strategy's daily moves explained by the benchmark. Close to 1 means it behaves very much like the benchmark.
- **Tracking error**: yearly volatility of the difference between strategy and benchmark returns.
- **Information ratio**: average yearly return above the benchmark divided by the tracking error. It shows how consistent the outperformance is.
""")

# ---------------------------------------------------------------
# Tab 3: Risk
# ---------------------------------------------------------------
with tab_risk:
    st.subheader('Drawdown')
    st.caption('Fall from the highest value reached so far. Choose which series to show: one, two or all three.')
    dd_options = {'Strategy': 'Strategy', bench_label: bench_label, 'ACWI': 'ACWI'}
    dd_choice = st.pills('Series', list(dd_options), selection_mode='multi', default=['Strategy', bench_label],
                         key=f'dd_series_{equity_pct}', label_visibility='collapsed')
    if not dd_choice:
        st.info('Select at least one series to show the drawdown chart.')
    else:
        dd_cols = [dd_options[name] for name in dd_options if name in dd_choice]
        st.plotly_chart(line_chart(drawdown[dd_cols], 'Drawdown', '.1%', dashed=('ACWI',), fill_portfolio=True),
                        width='stretch')

    st.subheader('Returns by calendar year')
    annual = (1 + returns[series]).groupby(returns.index.year).prod() - 1
    annual.columns = short_names
    first_year = annual.index[0]
    fig_year = go.Figure()
    for name, color in zip(short_names, short_colors):
        fig_year.add_trace(go.Bar(x=annual.index.astype(str), y=annual[name], name=name, marker_color=color,
                                  marker_line_width=0, hovertemplate='%{y:.1%}'))
    style_fig(fig_year, height=400, y_format='.0%')
    fig_year.update_layout(barmode='group', hovermode='x unified', bargap=0.25)
    st.plotly_chart(fig_year, width='stretch')
    if prices.index[0].month > 1:
        st.caption(f'{first_year} is a partial year (from {prices.index[0]:%d %b}).')
    worst_year = annual['Strategy'].idxmin()
    st.info(f'The worst calendar year for the strategy was {worst_year} ({annual.loc[worst_year, "Strategy"]:.1%}), '
            f'and the best was {annual["Strategy"].idxmax()} ({annual["Strategy"].max():.1%}).')

# ---------------------------------------------------------------
# Tab 4: Costs
# ---------------------------------------------------------------
with tab_costs:
    st.subheader('Sensitivity to transaction costs')
    st.caption('The same portfolio backtested with different cost assumptions. '
               'Alpha is measured against the benchmark, which has no costs.')
    cost_levels = sorted(set([0, 10, 25, cost_bps]))
    results = {}
    for bps in cost_levels:
        port_returns, turnover = backtest(returns[tickers], portfolio_weights, bps)
        cost_stats = performance(port_returns, returns['Benchmark'])
        results[str(bps) + ' bps'] = [cost_stats['Annualised return (CAGR)'], cost_stats['Sharpe ratio'],
                                      cost_stats['Alpha (annualised)'], (1 + port_returns).cumprod().iloc[-1],
                                      turnover]
    sensitivity = pd.DataFrame(results, index=['Annualised return (CAGR)', 'Sharpe ratio', 'Alpha (annualised)',
                                               f'Final value of {cur} 1', 'Average turnover per rebalance'])
    st.dataframe(format_table(sensitivity, pct_rows=['Annualised return (CAGR)', 'Alpha (annualised)',
                                                    'Average turnover per rebalance'],
                              decimals={'Sharpe ratio': 3, f'Final value of {cur} 1': 3}), width='stretch')

    cagr_gap = sensitivity.iloc[0, 0] - sensitivity.iloc[0, -1]
    st.info(f'Going from {cost_levels[0]} to {cost_levels[-1]} bps lowers the CAGR by only {cagr_gap:.2%} a year. '
            f'With fixed weights, about {avg_turnover:.1%} of the portfolio is traded at each rebalancing, '
            'so costs have a small effect.')

# ---------------------------------------------------------------
# Tab 5: Is this for you? (suitability quiz)
# ---------------------------------------------------------------
QUESTIONS = {
    'q_horizon': ('How long do you plan to keep this money invested?',
                  ['Less than 5 years', '5 to 10 years', '10 to 20 years', 'More than 20 years']),
    'q_fall': ('Your portfolio falls 20% in a few months. What do you do?',
               ['Sell everything', 'Sell part of it', 'Hold and wait', 'Invest more']),
    'q_goal': ('What is your main goal?',
               ['Protect what I have', 'Steady, balanced growth', 'Long-term growth', 'Maximum growth']),
    'q_experience': ('How much investing experience do you have?',
                     ['None', 'Some (savings products, funds)', 'I invest regularly', 'A lot']),
}
PROFILES = [(3, 'Conservative', 40), (6, 'Moderate', 60), (9, 'Growth', 80), (12, 'Adventurous', 90)]


def load_suggestion(weight):
    st.session_state['equity_pct'] = weight
    st.session_state['quiz_loaded'] = weight


with tab_fit:
    st.subheader('Is this portfolio for you?')
    st.caption('Four quick questions to see which mix of equities and bonds fits your profile. '
               'This is an educational tool, not investment advice.')
    answers = {}
    for key, (question, options) in QUESTIONS.items():
        answers[key] = st.radio(question, options, index=None, key=key, horizontal=True)

    if None in answers.values():
        st.caption('Answer all four questions to see the result.')
    else:
        score = sum(QUESTIONS[key][1].index(answer) for key, answer in answers.items())
        profile, suggested = next((name, weight) for limit, name, weight in PROFILES if score <= limit)
        short_horizon = answers['q_horizon'] == QUESTIONS['q_horizon'][1][0]
        if short_horizon:
            profile, suggested = 'Short horizon', 40

        # How the suggested mix would have behaved in the same period (same rules, same costs)
        fit_weights = np.array([suggested / 100 * us, suggested / 100 * (1 - us), 1 - suggested / 100])
        fit_returns, _ = backtest(returns[tickers], fit_weights, cost_bps)
        fit_value = (1 + fit_returns).cumprod()
        fit_dd = (fit_value / fit_value.cummax() - 1).min()
        fit_cagr = fit_value.iloc[-1] ** (1 / years) - 1

        if short_horizon:
            verdict = ('With less than 5 years, a large fall may not have time to recover before you need the money. '
                       f'{FUND_NAME} is built for long horizons, so it is probably not the right product for this money.')
        elif suggested == 80:
            verdict = (f'Your answers match the investor {FUND_NAME} was designed for: a long horizon and the ability '
                       'to stay invested through falls. The 80/20 prospectus mix fits your profile.')
        elif suggested < 80:
            verdict = (f'The 80/20 prospectus mix takes more risk than your answers suggest. '
                       f'A mix with {suggested}% in equities would have given a smoother ride.')
        else:
            verdict = ('You are comfortable with more risk than the prospectus mix. The 80/20 still fits, '
                       f'but you could hold up to {suggested}% in equities.')

        st.markdown(f"""
<div class="verdict">
<div class="tag">Your profile · {profile}</div>
<div class="big">{suggested}% equities · {100 - suggested}% bonds</div>
<div class="text">{verdict}<br><br>In this period, that mix would have grown at <b>{fit_cagr:.1%}</b> a year,
with a worst fall of <b>{fit_dd:.1%}</b>. Could you have lived through that fall without selling?</div>
</div>
""", unsafe_allow_html=True)
        if suggested != equity_pct:
            st.button(f'Load the {suggested}/{100 - suggested} mix into the app', on_click=load_suggestion,
                      args=(suggested,), type='primary')
        else:
            st.caption('This is the mix currently shown in the app.')

# ---------------------------------------------------------------
# Tab 6: About
# ---------------------------------------------------------------
with tab_about:
    st.subheader(f'About {FUND_NAME}')
    st.markdown("""
**Target client.** A young retail investor with a long horizon (20+ years) and a high tolerance for risk,
who wants a simple, diversified and low-cost portfolio.

**Holdings.** VTI (US stocks), VXUS (stocks from the rest of the world, developed and emerging) and BND (US bonds).

**Allocation rule.** 80% equities and 20% bonds. Within equities, 60% US and 40% rest of the world.
The weights are fixed and the portfolio is rebalanced to them on the last trading day of each quarter.

**Benchmarks.** 80% ACWI + 20% BND (same risk level, rebalanced quarterly, no costs) and the ACWI (100% global equities).

**Data.** Daily prices adjusted for dividends and splits from Yahoo Finance (`yfinance`);
3-month US T-bill rate (`DTB3`) from FRED as the risk-free rate.

**Euro investor view.** With EUR selected, every return is converted with the EUR/USD rate (`DEXUSEU`, FRED)
and the risk-free rate is the 3-month euro interbank rate (`IR3TIB01EZM156N`, FRED, monthly).

**Main limitations.** Past performance does not guarantee future results. The portfolio is in USD, so a euro investor
also bears currency risk. US-listed ETFs are generally not available to EU retail investors, who would use UCITS equivalents.
Transaction costs are an assumption.
""")

    download = pd.concat([CumulativeReturns.add_prefix('Value: '), drawdown.add_prefix('Drawdown: ')], axis=1)
    st.download_button('⬇ Download the results (CSV)', download.to_csv().encode('utf-8'),
                       file_name='portfolio_backtest.csv', mime='text/csv')

st.caption(f'Sample: {prices.index[0].date()} to {prices.index[-1].date()} · '
           f'Average risk-free rate ({rf_name}): {rf_annual:.2%} · '
           f'Average turnover per rebalance: {avg_turnover:.2%} · '
           'Data: Yahoo Finance (adjusted prices) and FRED (DTB3; DEXUSEU and IR3TIB01EZM156N in EUR mode). '
           'Benchmarks have no transaction costs. Past performance does not guarantee future results.')
