import json
import math
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import scipy.stats as stats
import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf

st.set_page_config(
    page_title="NiftyQuant Desk | Market Regime & Options Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --bg-main: #0B0E14;
    --bg-card: #111622;
    --bg-elevated: #161C2C;
    --border-subtle: #1F293B;
    --text-primary: #F1F5F9;
    --text-muted: #94A3B8;
    --accent-green: #00D09C;
    --accent-red: #FF4D6A;
    --accent-blue: #38BDF8;
    --accent-amber: #F59E0B;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: var(--bg-main) !important;
    color: var(--text-primary) !important;
}

.stApp {
    background: radial-gradient(circle at top right, #121A2B 0%, #0B0E14 48%);
}

#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0px;
}

.block-container {
    padding-top: 1.1rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1440px;
}

.desk-topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 18px;
    background: linear-gradient(90deg, #111622 0%, #151D2E 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    margin-bottom: 14px;
}

.desk-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    font-weight: 700;
    font-size: 1.08rem;
    letter-spacing: 0.4px;
    color: #F8FAFC;
}

.desk-brand span.mono {
    font-family: 'JetBrains Mono', monospace;
    color: var(--accent-green);
}

.desk-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    padding: 4px 10px;
    border-radius: 999px;
    border: 1px solid rgba(0, 208, 156, 0.35);
    background: rgba(0, 208, 156, 0.1);
    color: var(--accent-green);
}

.desk-pill.amber {
    border-color: rgba(245, 158, 11, 0.35);
    background: rgba(245, 158, 11, 0.1);
    color: var(--accent-amber);
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 16px;
}

@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.kpi-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 14px 16px;
    transition: border-color 0.2s ease;
}

.kpi-card:hover {
    border-color: #2E3C56;
}

.kpi-label {
    font-size: 0.73rem;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    color: var(--text-muted);
    margin-bottom: 6px;
    font-weight: 600;
}

.kpi-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.42rem;
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1.2;
}

.kpi-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    margin-top: 5px;
    color: var(--text-muted);
}

.pos { color: var(--accent-green) !important; }
.neg { color: var(--accent-red) !important; }
.warn { color: var(--accent-amber) !important; }
.info { color: var(--accent-blue) !important; }

.panel-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 14px;
}

.panel-title {
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    color: #CBD5E1;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.slice-pill {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.35);
    color: #7DD3FC;
    padding: 5px 11px;
    border-radius: 8px;
    margin: 4px 6px 4px 0;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #111622;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid #1F293B;
    margin-bottom: 14px;
}

.stTabs [data-baseweb="tab"] {
    height: 40px;
    border-radius: 8px;
    padding: 0 16px;
    color: #94A3B8;
    font-weight: 600;
    font-size: 0.86rem;
    background: transparent;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1E293B 0%, #24334A 100%) !important;
    color: #F8FAFC !important;
    border: 1px solid #334155 !important;
}

div[data-testid="stMetric"] {
    background: #111622;
    border: 1px solid #1F293B;
    border-radius: 10px;
    padding: 12px 14px;
}
</style>
""",
    unsafe_allow_html=True,
)
# === END OF PART 1 ===
INDEX_SPECS = {
    "NIFTY 50": {"lot": 65, "freeze_lots": 27, "freeze_qty": 1755, "step": 50},
    "BANKNIFTY": {"lot": 30, "freeze_lots": 20, "freeze_qty": 600, "step": 100},
    "FINNIFTY": {"lot": 60, "freeze_lots": 25, "freeze_qty": 1500, "step": 50},
    "SENSEX": {"lot": 20, "freeze_lots": 50, "freeze_qty": 1000, "step": 100},
}


def _generate_fallback_market_data():
    rng = np.random.default_rng(42)
    dates = pd.bdate_range(end=datetime.today(), periods=260)
    price = 24650.0
    rows = []
    vix_vals = []
    vix = 13.8
    for dt in dates:
        gap = rng.normal(0, 65)
        op = max(18000, price + gap)
        move = rng.normal(12, 145)
        cl = max(18000, op + move)
        hi = max(op, cl) + abs(rng.normal(55, 40))
        lo = min(op, cl) - abs(rng.normal(55, 40))
        vol = int(rng.integers(180_000, 460_000))
        rows.append((dt, op, hi, lo, cl, vol))
        price = cl
        vix = float(np.clip(vix + rng.normal(0, 0.55) + 0.06 * (14.2 - vix), 10.2, 24.5))
        vix_vals.append(vix)
    df = pd.DataFrame(rows, columns=["Date", "Open", "High", "Low", "Close", "Volume"]).set_index("Date")
    vix_s = pd.Series(vix_vals, index=dates, name="VIX")
    return df, vix_s


@st.cache_data(ttl=900, show_spinner=False)
def load_nse_market_data():
    is_live = True
    try:
        nifty = yf.download("^NSEI", period="1y", interval="1d", progress=False, auto_adjust=False)
        vix = yf.download("^INDIAVIX", period="1y", interval="1d", progress=False, auto_adjust=False)
        if isinstance(nifty.columns, pd.MultiIndex):
            nifty.columns = nifty.columns.get_level_values(0)
        if isinstance(vix.columns, pd.MultiIndex):
            vix.columns = vix.columns.get_level_values(0)
        nifty = nifty[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Open", "High", "Low", "Close"])
        nifty = nifty[~nifty.index.duplicated(keep="last")].sort_index()
        if len(nifty) < 35:
            raise ValueError("Insufficient NIFTY rows")
        vix_close = vix["Close"].dropna() if "Close" in vix.columns else pd.Series(dtype=float)
        if len(vix_close) < 10:
            vix_close = pd.Series(14.2, index=nifty.index)
    except Exception:
        nifty, vix_close = _generate_fallback_market_data()
        is_live = False

    df = nifty.copy()
    df["Volume"] = df["Volume"].fillna(0)
    df["PrevClose"] = df["Close"].shift(1)
    df["EMA20"] = df["Close"].ewm(span=20, adjust=False).mean()
    df["EMA50"] = df["Close"].ewm(span=50, adjust=False).mean()

    tr = pd.concat(
        [
            df["High"] - df["Low"],
            (df["High"] - df["PrevClose"]).abs(),
            (df["Low"] - df["PrevClose"]).abs(),
        ],
        axis=1,
    ).max(axis=1)
    df["ATR14"] = tr.rolling(14).mean()
    df["RangePts"] = df["High"] - df["Low"]
    df["GapPts"] = df["Open"] - df["PrevClose"]
    df["GapPct"] = (df["GapPts"] / df["PrevClose"]) * 100.0
    df["GapType"] = np.where(df["GapPts"] > 15, "Gap Up", np.where(df["GapPts"] < -15, "Gap Down", "Flat"))
    df["GapFilled"] = np.where(
        df["GapType"] == "Gap Up",
        df["Low"] <= df["PrevClose"],
        np.where(df["GapType"] == "Gap Down", df["High"] >= df["PrevClose"], False),
    )
    df["Weekday"] = df.index.day_name()
    latest_vix = float(vix_close.iloc[-1])
    return df, latest_vix, is_live


def calc_indian_option_charges(
    buy_price: float,
    sell_price: float,
    qty: int,
    brokerage_per_order: float = 20.0,
    num_orders: int = 2,
):
    buy_val = max(0.0, buy_price) * qty
    sell_val = max(0.0, sell_price) * qty
    turnover = buy_val + sell_val

    brokerage = brokerage_per_order * num_orders
    stt = 0.0015 * sell_val          # 0.15% Options STT on sell side (effective Apr 2026)
    exch = 0.0003503 * turnover      # NSE Options Transaction Charge
    sebi = 0.000001 * turnover       # ₹10 per Crore
    stamp = 0.00003 * buy_val        # 0.003% on buy side
    gst = 0.18 * (brokerage + exch + sebi)
    total = brokerage + stt + exch + sebi + stamp + gst
    return {
        "brokerage": brokerage,
        "stt": stt,
        "exchange": exch,
        "sebi": sebi,
        "stamp": stamp,
        "gst": gst,
        "total": total,
    }


def bs_price_and_greeks(S, K, T, r, sigma, opt_type="CE"):
    S_arr = np.asarray(S, dtype=float)
    T_eff = max(float(T), 1e-6)
    sig = max(float(sigma), 1e-4)

    if T <= 1e-5:
        if opt_type == "CE":
            price = np.maximum(S_arr - K, 0.0)
            delta = np.where(S_arr > K, 1.0, 0.0)
        else:
            price = np.maximum(K - S_arr, 0.0)
            delta = np.where(S_arr < K, -1.0, 0.0)
        zeros = np.zeros_like(S_arr, dtype=float)
        return price, delta, zeros, zeros, zeros

    sqrt_t = math.sqrt(T_eff)
    d1 = (np.log(S_arr / K) + (r + 0.5 * sig * sig) * T_eff) / (sig * sqrt_t)
    d2 = d1 - sig * sqrt_t
    pdf_d1 = stats.norm.pdf(d1)

    if opt_type == "CE":
        price = S_arr * stats.norm.cdf(d1) - K * math.exp(-r * T_eff) * stats.norm.cdf(d2)
        delta = stats.norm.cdf(d1)
        theta_yr = -(S_arr * pdf_d1 * sig) / (2 * sqrt_t) - r * K * math.exp(-r * T_eff) * stats.norm.cdf(d2)
    else:
        price = K * math.exp(-r * T_eff) * stats.norm.cdf(-d2) - S_arr * stats.norm.cdf(-d1)
        delta = stats.norm.cdf(d1) - 1.0
        theta_yr = -(S_arr * pdf_d1 * sig) / (2 * sqrt_t) + r * K * math.exp(-r * T_eff) * stats.norm.cdf(-d2)

    gamma = pdf_d1 / (S_arr * sig * sqrt_t)
    theta_day = theta_yr / 365.0
    vega_1pct = (S_arr * pdf_d1 * sqrt_t) / 100.0
    return price, delta, gamma, theta_day, vega_1pct
# === END OF PART 2 ===
def render_tv_candlestick(
    candles,
    volumes,
    ema20,
    ema50,
    upper_band=None,
    lower_band=None,
    show_ema20=True,
    show_ema50=True,
    height=465,
):
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <script src="https://unpkg.com/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js"></script>
      <style>
        body {{ margin: 0; background: #0D111A; font-family: 'Inter', sans-serif; overflow: hidden; }}
        #wrap {{
          position: relative;
          width: 100%;
          height: {height}px;
          border: 1px solid #1F293B;
          border-radius: 12px;
          overflow: hidden;
          background: #0D111A;
          box-sizing: border-box;
        }}
        #chart {{ width: 100%; height: 100%; }}
        #legend {{
          position: absolute;
          top: 10px;
          left: 14px;
          z-index: 5;
          font-family: 'JetBrains Mono', monospace;
          font-size: 12px;
          color: #CBD5E1;
          background: rgba(13, 17, 26, 0.78);
          padding: 5px 10px;
          border-radius: 6px;
          border: 1px solid rgba(51, 65, 85, 0.5);
          pointer-events: none;
        }}
        .g {{ color: #00D09C; }}
        .r {{ color: #FF4D6A; }}
        .b {{ color: #38BDF8; }}
        .a {{ color: #F59E0B; }}
      </style>
    </head>
    <body>
      <div id="wrap">
        <div id="legend">NIFTY 50 • 1D</div>
        <div id="chart"></div>
      </div>
      <script>
        const container = document.getElementById('chart');
        const legend = document.getElementById('legend');
        const chart = LightweightCharts.createChart(container, {{
          layout: {{
            background: {{ type: 'solid', color: '#0D111A' }},
            textColor: '#94A3B8',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 11,
          }},
          grid: {{
            vertLines: {{ color: 'rgba(30, 41, 59, 0.45)' }},
            horzLines: {{ color: 'rgba(30, 41, 59, 0.45)' }},
          }},
          crosshair: {{
            mode: LightweightCharts.CrosshairMode.Normal,
            vertLine: {{ color: '#475569', labelBackgroundColor: '#1E293B' }},
            horzLine: {{ color: '#475569', labelBackgroundColor: '#1E293B' }},
          }},
          rightPriceScale: {{
            borderColor: '#1F293B',
            scaleMargins: {{ top: 0.1, bottom: 0.22 }},
          }},
          timeScale: {{
            borderColor: '#1F293B',
            timeVisible: false,
            rightOffset: 6,
          }},
        }});

        const candles = {json.dumps(candles)};
        const volumes = {json.dumps(volumes)};
        const ema20Data = {json.dumps(ema20)};
        const ema50Data = {json.dumps(ema50)};

        const candleSeries = chart.addCandlestickSeries({{
          upColor: '#00D09C',
          downColor: '#FF4D6A',
          borderUpColor: '#00D09C',
          borderDownColor: '#FF4D6A',
          wickUpColor: '#00D09C',
          wickDownColor: '#FF4D6A',
        }});
        candleSeries.setData(candles);

        const volSeries = chart.addHistogramSeries({{
          priceFormat: {{ type: 'volume' }},
          priceScaleId: '',
        }});
        volSeries.priceScale().applyOptions({{
          scaleMargins: {{ top: 0.82, bottom: 0 }},
        }});
        volSeries.setData(volumes);

        if ({str(show_ema20).lower()}) {{
          const s20 = chart.addLineSeries({{ color: '#38BDF8', lineWidth: 1.8, priceLineVisible: false, lastValueVisible: false }});
          s20.setData(ema20Data);
        }}
        if ({str(show_ema50).lower()}) {{
          const s50 = chart.addLineSeries({{ color: '#F59E0B', lineWidth: 1.8, priceLineVisible: false, lastValueVisible: false }});
          s50.setData(ema50Data);
        }}

        const upBand = {json.dumps(upper_band)};
        const loBand = {json.dumps(lower_band)};
        if (upBand !== null) {{
          candleSeries.createPriceLine({{
            price: upBand, color: '#00D09C', lineWidth: 1, lineStyle: 2,
            axisLabelVisible: true, title: 'VIX +1SD Wk'
          }});
        }}
        if (loBand !== null) {{
          candleSeries.createPriceLine({{
            price: loBand, color: '#FF4D6A', lineWidth: 1, lineStyle: 2,
            axisLabelVisible: true, title: 'VIX -1SD Wk'
          }});
        }}

        const setLegend = (bar) => {{
          if (!bar) return;
          const cls = bar.close >= bar.open ? 'g' : 'r';
          const chg = (bar.close - bar.open).toFixed(1);
          legend.innerHTML = `<b>NIFTY 50</b> &nbsp; O:<span class="${{cls}}">${{bar.open.toFixed(1)}}</span> H:<span class="${{cls}}">${{bar.high.toFixed(1)}}</span> L:<span class="${{cls}}">${{bar.low.toFixed(1)}}</span> C:<span class="${{cls}}">${{bar.close.toFixed(1)}} (${{chg >= 0 ? '+' : ''}}${{chg}})</span> &nbsp; <span class="b">EMA20</span> <span class="a">EMA50</span>`;
        }};
        setLegend(candles[candles.length - 1]);

        chart.subscribeCrosshairMove((param) => {{
          if (param.time) {{
            const bar = param.seriesData.get(candleSeries);
            if (bar) setLegend(bar);
          }} else {{
            setLegend(candles[candles.length - 1]);
          }}
        }});

        chart.timeScale().fitContent();
        new ResizeObserver(() => {{
          chart.applyOptions({{ width: container.clientWidth, height: container.clientHeight }});
        }}).observe(container);
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=height + 6)


def render_tv_dual_equity(gross_pts, net_pts, dd_pts, height=420):
    top_h = int(height * 0.66)
    bot_h = height - top_h - 8
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <script src="https://unpkg.com/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js"></script>
      <style>
        body {{ margin: 0; background: #0D111A; font-family: 'JetBrains Mono', monospace; overflow: hidden; }}
        .box {{
          border: 1px solid #1F293B; border-radius: 12px; overflow: hidden;
          background: #0D111A; padding: 6px; box-sizing: border-box;
        }}
        .lbl {{ font-size: 11px; color: #94A3B8; padding: 2px 8px; display:flex; justify-content:space-between; }}
        #eq {{ width: 100%; height: {top_h - 24}px; }}
        #dd {{ width: 100%; height: {bot_h - 24}px; border-top: 1px solid #1F293B; margin-top: 4px; }}
      </style>
    </head>
    <body>
      <div class="box">
        <div class="lbl">
          <span>EQUITY CURVE — <span style="color:#00D09C;">■ Net P&L (After Charges)</span> &nbsp; <span style="color:#38BDF8;">--- Gross P&L</span></span>
          <span>SYNCED TRADINGVIEW ENGINE</span>
        </div>
        <div id="eq"></div>
        <div class="lbl" style="padding-top:4px;"><span>UNDERWATER DRAWDOWN (%)</span></div>
        <div id="dd"></div>
      </div>
      <script>
        const baseOpts = {{
          layout: {{ background: {{ type: 'solid', color: '#0D111A' }}, textColor: '#94A3B8', fontFamily: "'JetBrains Mono', monospace", fontSize: 11 }},
          grid: {{ vertLines: {{ color: 'rgba(30,41,59,0.4)' }}, horzLines: {{ color: 'rgba(30,41,59,0.4)' }} }},
          rightPriceScale: {{ borderColor: '#1F293B' }},
          timeScale: {{ borderColor: '#1F293B', timeVisible: true, secondsVisible: false }},
        }};
        const eqEl = document.getElementById('eq');
        const ddEl = document.getElementById('dd');
        const eqChart = LightweightCharts.createChart(eqEl, baseOpts);
        const ddChart = LightweightCharts.createChart(ddEl, baseOpts);

        const netSeries = eqChart.addAreaSeries({{
          lineColor: '#00D09C', topColor: 'rgba(0, 208, 156, 0.28)', bottomColor: 'rgba(0, 208, 156, 0.01)', lineWidth: 2
        }});
        const grossSeries = eqChart.addLineSeries({{
          color: '#38BDF8', lineWidth: 1.5, lineStyle: 2
        }});
        const ddSeries = ddChart.addAreaSeries({{
          lineColor: '#FF4D6A', topColor: 'rgba(255, 77, 106, 0.02)', bottomColor: 'rgba(255, 77, 106, 0.35)', lineWidth: 1.6
        }});

        netSeries.setData({json.dumps(net_pts)});
        grossSeries.setData({json.dumps(gross_pts)});
        ddSeries.setData({json.dumps(dd_pts)});

        eqChart.timeScale().fitContent();
        ddChart.timeScale().fitContent();

        eqChart.timeScale().subscribeVisibleLogicalRangeChange(r => {{ if (r) ddChart.timeScale().setVisibleLogicalRange(r); }});
        ddChart.timeScale().subscribeVisibleLogicalRangeChange(r => {{ if (r) eqChart.timeScale().setVisibleLogicalRange(r); }});

        new ResizeObserver(() => {{
          eqChart.applyOptions({{ width: eqEl.clientWidth, height: eqEl.clientHeight }});
          ddChart.applyOptions({{ width: ddEl.clientWidth, height: ddEl.clientHeight }});
        }}).observe(eqEl);
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=height + 16)


def render_echarts(option: dict, height: int = 360):
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
      <style>
        body {{ margin: 0; background: #0D111A; overflow: hidden; }}
        #ec {{
          width: 100%; height: {height}px;
          border: 1px solid #1F293B; border-radius: 12px;
          background: #0D111A; box-sizing: border-box;
        }}
      </style>
    </head>
    <body>
      <div id="ec"></div>
      <script>
        const dom = document.getElementById('ec');
        const myChart = echarts.init(dom, 'dark');
        const opt = {json.dumps(option)};
        opt.backgroundColor = '#0D111A';
        myChart.setOption(opt);
        new ResizeObserver(() => myChart.resize()).observe(dom);
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=height + 8)
# === END OF PART 3 ===
# === LOAD MARKET DATA ===
df_mkt, latest_vix, is_live_data = load_nse_market_data()
latest_row = df_mkt.iloc[-1]
prev_row = df_mkt.iloc[-2]
spot_close = float(latest_row["Close"])
spot_chg = spot_close - float(prev_row["Close"])
spot_chg_pct = (spot_chg / float(prev_row["Close"])) * 100.0
atr14 = float(latest_row["ATR14"]) if not pd.isna(latest_row["ATR14"]) else 220.0
atr14_pct = (atr14 / spot_close) * 100.0

# Implied Weekly 1-SD Move from India VIX (sqrt(52) ≈ 7.211)
wk_1sd_pts = spot_close * (latest_vix / 100.0) / math.sqrt(52.0)
wk_upper = round(spot_close + wk_1sd_pts, 1)
wk_lower = round(spot_close - wk_1sd_pts, 1)

if latest_vix < 13.0:
    vix_regime, vix_cls = "LOW VOL • COMPRESSED", "pos"
elif latest_vix < 18.0:
    vix_regime, vix_cls = "NORMAL • BALANCED", "info"
else:
    vix_regime, vix_cls = "ELEVATED • WIDE SWINGS", "neg"

trend_label = "BULLISH STRUCTURE" if float(latest_row["EMA20"]) >= float(latest_row["EMA50"]) else "BEARISH STRUCTURE"
trend_cls = "pos" if float(latest_row["EMA20"]) >= float(latest_row["EMA50"]) else "neg"
feed_badge = '<span class="desk-pill">● NSE FEED LIVE</span>' if is_live_data else '<span class="desk-pill amber">● SIMULATED DESK FEED</span>'

# === TOP BAR ===
st.markdown(
    f"""
<div class="desk-topbar">
  <div class="desk-brand">
    <span>⚡</span>
    <span>NIFTY<span class="mono">QUANT</span> DESK</span>
    <span style="color:#475569;font-weight:400;font-size:0.82rem;">| Personal Derivatives & Risk Analytics</span>
  </div>
  <div style="display:flex;gap:8px;align-items:center;">
    <span class="desk-pill" style="border-color:rgba(56,189,248,0.35);background:rgba(56,189,248,0.1);color:#7DD3FC;">LOT: 65 • FREEZE: 27L</span>
    {feed_badge}
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# === TOP KPI STRIP ===
chg_sign = "+" if spot_chg >= 0 else ""
chg_cls = "pos" if spot_chg >= 0 else "neg"
st.markdown(
    f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-label">NIFTY 50 Spot Close</div>
    <div class="kpi-val">{spot_close:,.1f}</div>
    <div class="kpi-sub {chg_cls}">{chg_sign}{spot_chg:,.1f} pts ({chg_sign}{spot_chg_pct:.2f}%)</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">14-Day ATR (Daily Swing)</div>
    <div class="kpi-val">{atr14:,.1f} <span style="font-size:0.9rem;color:#94A3B8;">pts</span></div>
    <div class="kpi-sub {trend_cls}">{atr14_pct:.2f}% of spot • {trend_label}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">India VIX Regime</div>
    <div class="kpi-val">{latest_vix:.2f}</div>
    <div class="kpi-sub {vix_cls}">{vix_regime}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Implied Weekly ±1σ Range</div>
    <div class="kpi-val">±{wk_1sd_pts:,.0f} <span style="font-size:0.9rem;color:#94A3B8;">pts</span></div>
    <div class="kpi-sub info">{wk_lower:,.0f} — {wk_upper:,.0f}</div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# === MAIN NAVIGATION TABS ===
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📈 Market Regime & Volatility",
        "⚖️ Risk Sizer & R:R Ladder",
        "🎯 Options Payoff & Decay Matrix",
        "🎲 Monte Carlo & Risk-of-Ruin",
        "📒 Tradebook Cost-Drag Analyser",
    ]
)

# ==============================================================================
# TAB 1: MARKET REGIME & VOLATILITY SCANNER
# ==============================================================================
with tab1:
    c_tf, c_e20, c_e50, c_vixb = st.columns([2.2, 1, 1, 1.3])
    with c_tf:
        tf_choice = st.radio(
            "Chart Window",
            ["3M", "6M", "1Y"],
            index=1,
            horizontal=True,
            label_visibility="collapsed",
        )
    with c_e20:
        show_ema20 = st.toggle("EMA 20", value=True)
    with c_e50:
        show_ema50 = st.toggle("EMA 50", value=True)
    with c_vixb:
        show_vix_bands = st.toggle("VIX ±1σ Weekly Bands", value=True)

    lookback_map = {"3M": 65, "6M": 130, "1Y": len(df_mkt)}
    df_view = df_mkt.tail(lookback_map[tf_choice]).copy()

    candles, volumes, ema20_pts, ema50_pts = [], [], [], []
    for dt_idx, row in df_view.iterrows():
        t_str = dt_idx.strftime("%Y-%m-%d")
        op, hi, lo, cl = float(row["Open"]), float(row["High"]), float(row["Low"]), float(row["Close"])
        candles.append({"time": t_str, "open": round(op, 2), "high": round(hi, 2), "low": round(lo, 2), "close": round(cl, 2)})
        v_col = "rgba(0, 208, 156, 0.32)" if cl >= op else "rgba(255, 77, 106, 0.32)"
        volumes.append({"time": t_str, "value": float(row["Volume"]), "color": v_col})
        if not pd.isna(row["EMA20"]):
            ema20_pts.append({"time": t_str, "value": round(float(row["EMA20"]), 2)})
        if not pd.isna(row["EMA50"]):
            ema50_pts.append({"time": t_str, "value": round(float(row["EMA50"]), 2)})

    render_tv_candlestick(
        candles=candles,
        volumes=volumes,
        ema20=ema20_pts,
        ema50=ema50_pts,
        upper_band=wk_upper if show_vix_bands else None,
        lower_band=wk_lower if show_vix_bands else None,
        show_ema20=show_ema20,
        show_ema50=show_ema50,
        height=470,
    )

    col_dow, col_gap = st.columns([1.15, 1], gap="medium")

    with col_dow:
        st.markdown('<div class="panel-title" style="margin-top:8px;"><span>Day-of-Week Intraday Volatility Profile</span><span style="color:#64748B;font-size:0.75rem;">AVG & 90TH PCTL RANGE (PTS)</span></div>', unsafe_allow_html=True)
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        dow_avg, dow_p90 = [], []
        for d in day_order:
            sub = df_view[df_view["Weekday"] == d]["RangePts"].dropna()
            dow_avg.append(round(float(sub.mean()), 1) if len(sub) else 0.0)
            dow_p90.append(round(float(np.percentile(sub, 90)), 1) if len(sub) else 0.0)

        dow_opt = {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {"top": 10, "textStyle": {"color": "#94A3B8", "fontSize": 11}},
            "grid": {"left": "11%", "right": "5%", "top": "18%", "bottom": "13%"},
            "xAxis": {
                "type": "category",
                "data": ["Mon", "Tue", "Wed", "Thu", "Fri"],
                "axisLine": {"lineStyle": {"color": "#334155"}},
                "axisLabel": {"color": "#CBD5E1"},
            },
            "yAxis": {
                "type": "value",
                "name": "Points",
                "nameTextStyle": {"color": "#64748B"},
                "splitLine": {"lineStyle": {"color": "rgba(30,41,59,0.5)"}},
                "axisLabel": {"color": "#94A3B8"},
            },
            "series": [
                {
                    "name": "Avg High-Low Range",
                    "type": "bar",
                    "barWidth": "34%",
                    "itemStyle": {"color": "#38BDF8", "borderRadius": [5, 5, 0, 0]},
                    "data": dow_avg,
                },
                {
                    "name": "90th Pctl Spike Range",
                    "type": "bar",
                    "barWidth": "34%",
                    "itemStyle": {"color": "rgba(245, 158, 11, 0.72)", "borderRadius": [5, 5, 0, 0]},
                    "data": dow_p90,
                },
            ],
        }
        render_echarts(dow_opt, height=325)

    with col_gap:
        st.markdown('<div class="panel-title" style="margin-top:8px;"><span>Opening Gap-Fill Probability (>15 pts)</span><span style="color:#64748B;font-size:0.75rem;">INTRADAY FILL RATE</span></div>', unsafe_allow_html=True)
        gap_ups = df_view[df_view["GapType"] == "Gap Up"]
        gap_dns = df_view[df_view["GapType"] == "Gap Down"]
        gu_fill = round(float(gap_ups["GapFilled"].mean() * 100), 1) if len(gap_ups) else 0.0
        gd_fill = round(float(gap_dns["GapFilled"].mean() * 100), 1) if len(gap_dns) else 0.0
        gu_avg = round(float(gap_ups["GapPts"].mean()), 1) if len(gap_ups) else 0.0
        gd_avg = round(float(gap_dns["GapPts"].abs().mean()), 1) if len(gap_dns) else 0.0

        gap_opt = {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {"top": 10, "textStyle": {"color": "#94A3B8", "fontSize": 11}},
            "grid": {"left": "16%", "right": "8%", "top": "18%", "bottom": "14%"},
            "xAxis": {
                "type": "value",
                "max": 100,
                "axisLabel": {"formatter": "{value}%", "color": "#94A3B8"},
                "splitLine": {"lineStyle": {"color": "rgba(30,41,59,0.5)"}},
            },
            "yAxis": {
                "type": "category",
                "data": [f"Gap Down\n(n={len(gap_dns)})", f"Gap Up\n(n={len(gap_ups)})"],
                "axisLabel": {"color": "#CBD5E1"},
                "axisLine": {"lineStyle": {"color": "#334155"}},
            },
            "series": [
                {
                    "name": "Filled Intraday %",
                    "type": "bar",
                    "stack": "total",
                    "barWidth": 28,
                    "label": {"show": True, "formatter": "{c}%", "color": "#0B0E14", "fontWeight": "bold"},
                    "itemStyle": {"color": "#00D09C", "borderRadius": [4, 0, 0, 4]},
                    "data": [gd_fill, gu_fill],
                },
                {
                    "name": "Held / Trended %",
                    "type": "bar",
                    "stack": "total",
                    "barWidth": 28,
                    "label": {"show": True, "formatter": "{c}%", "color": "#F8FAFC"},
                    "itemStyle": {"color": "#334155", "borderRadius": [0, 4, 4, 0]},
                    "data": [round(100.0 - gd_fill, 1), round(100.0 - gu_fill, 1)],
                },
            ],
        }
        render_echarts(gap_opt, height=225)
        g1, g2 = st.columns(2)
        g1.metric("Avg Gap-Up Size", f"+{gu_avg:.1f} pts", f"{gu_fill:.1f}% filled intraday")
        g2.metric("Avg Gap-Down Size", f"-{gd_avg:.1f} pts", f"{gd_fill:.1f}% filled intraday")
# === END OF PART 4 ===
# ==============================================================================
# TAB 2: RISK-BASED LOT SIZER, FREEZE SPLITTER, R:R LADDER & DELTA/THETA MAPPER
# ==============================================================================
with tab2:
    left_in, right_out = st.columns([1, 1.45], gap="large")

    with left_in:
        st.markdown('<div class="panel-title"><span>Execution & Risk Parameters</span></div>', unsafe_allow_html=True)
        idx_name = st.selectbox("Index Contract", list(INDEX_SPECS.keys()), index=0)
        spec = INDEX_SPECS[idx_name]
        lot_size = spec["lot"]
        freeze_lots = spec["freeze_lots"]

        r1, r2 = st.columns(2)
        capital = r1.number_input("Trading Capital (₹)", min_value=25_000, max_value=100_000_000, value=500_000, step=25_000)
        risk_pct = r2.number_input("Max Risk / Trade (%)", min_value=0.25, max_value=10.0, value=1.5, step=0.25)

        side_mode = st.radio("Execution Side", ["Option Buyer (Long)", "Option Seller (Short)"], horizontal=True)
        p1, p2 = st.columns(2)
        entry_prem = p1.number_input("Entry Premium (₹)", min_value=1.0, max_value=5000.0, value=145.0, step=5.0)
        default_sl = 115.0 if "Buyer" in side_mode else 180.0
        sl_prem = p2.number_input("Stop-Loss Premium (₹)", min_value=0.5, max_value=5000.0, value=default_sl, step=5.0)

        s1, s2 = st.columns(2)
        slippage_pts = s1.number_input("Est. Slippage (pts)", min_value=0.0, max_value=25.0, value=1.5, step=0.5)
        brok_order = s2.number_input("Brokerage / Order (₹)", min_value=0.0, max_value=100.0, value=20.0, step=5.0)

        st.caption(f"Exchange Spec: **1 Lot = {lot_size} qty** • **Freeze Limit = {freeze_lots} lots ({spec['freeze_qty']:,} qty)** • **0.15% Sell-Side Options STT (Apr 2026)**")

    is_buyer = "Buyer" in side_mode
    sl_pts = (entry_prem - sl_prem) if is_buyer else (sl_prem - entry_prem)

    with right_out:
        if sl_pts <= 0:
            st.error("Invalid Stop-Loss: For Option Buyers, SL must be below Entry. For Option Sellers, SL must be above Entry.")
        else:
            max_risk_budget = capital * (risk_pct / 100.0)
            eff_sl_pts = sl_pts + slippage_pts

            # Iterative sizing including exact brokerage/STT/freeze-slice charges
            best_lots = 0
            best_charges = None
            for trial_lots in range(1, 501):
                q = trial_lots * lot_size
                n_slices = math.ceil(trial_lots / freeze_lots)
                b_px = entry_prem if is_buyer else (sl_prem + slippage_pts)
                s_px = max(0.05, sl_prem - slippage_pts) if is_buyer else entry_prem
                ch = calc_indian_option_charges(b_px, s_px, q, brok_order, num_orders=n_slices * 2)
                total_loss = (eff_sl_pts * q) + ch["total"]
                if total_loss <= max_risk_budget:
                    best_lots = trial_lots
                    best_charges = ch
                else:
                    break

            if best_lots == 0:
                best_lots = 1
                q = lot_size
                b_px = entry_prem if is_buyer else (sl_prem + slippage_pts)
                s_px = max(0.05, sl_prem - slippage_pts) if is_buyer else entry_prem
                best_charges = calc_indian_option_charges(b_px, s_px, q, brok_order, num_orders=2)
                st.warning(f"Even 1 lot ({lot_size} qty) exceeds your ₹{max_risk_budget:,.0f} risk cap. Showing minimum 1-lot breakdown.")

            qty = best_lots * lot_size
            num_slices = math.ceil(best_lots / freeze_lots)
            net_sl_risk = (eff_sl_pts * qty) + best_charges["total"]

            # Breakeven calculation (round-trip at entry price)
            be_ch = calc_indian_option_charges(entry_prem, entry_prem, qty, brok_order, num_orders=num_slices * 2)
            be_pts = (be_ch["total"] / qty) + slippage_pts
            be_price = entry_prem + be_pts if is_buyer else entry_prem - be_pts
            capital_outlay = entry_prem * qty if is_buyer else (best_lots * 145_000)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Safe Position Size", f"{best_lots} Lots", f"{qty:,} qty")
            m2.metric("Net SL Risk (All-in)", f"₹{net_sl_risk:,.0f}", f"{(net_sl_risk/capital)*100:.2f}% of cap")
            m3.metric("True Breakeven", f"₹{be_price:,.2f}", f"{be_pts:.2f} pts drag")
            m4.metric("Est. Capital / Margin", f"₹{capital_outlay:,.0f}", f"{(capital_outlay/capital)*100:.1f}% deployed")

            # Auto Freeze-Limit Slicer
            if best_lots > freeze_lots:
                slices_html = ""
                rem = best_lots
                idx_s = 1
                while rem > 0:
                    take = min(rem, freeze_lots)
                    slices_html += f'<span class="slice-pill">Order #{idx_s}: {take} lots ({take*lot_size:,} qty)</span>'
                    rem -= take
                    idx_s += 1
                st.markdown(
                    f"""
                <div class="panel-card" style="margin-top:10px;border-color:rgba(56,189,248,0.4);">
                  <div class="panel-title"><span>⚡ Auto Freeze-Limit Order Slicer ({num_slices} Legs Required)</span></div>
                  {slices_html}
                </div>
                """,
                    unsafe_allow_html=True,
                )

            # R:R Ladder Table
            ladder_rows = []
            for rr in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]:
                tgt_px = entry_prem + (sl_pts * rr) if is_buyer else max(0.5, entry_prem - (sl_pts * rr))
                b_px_t = entry_prem if is_buyer else tgt_px
                s_px_t = tgt_px if is_buyer else entry_prem
                ch_t = calc_indian_option_charges(b_px_t, s_px_t, qty, brok_order, num_orders=num_slices * 2)
                gross_pnl = ((tgt_px - entry_prem) if is_buyer else (entry_prem - tgt_px)) * qty
                slip_cost = slippage_pts * qty
                net_pnl = gross_pnl - ch_t["total"] - slip_cost
                ladder_rows.append(
                    {
                        "R:R Target": f"1 : {rr:.1f}",
                        "Exit Premium (₹)": round(tgt_px, 2),
                        "Gross P&L (₹)": f"₹{gross_pnl:,.0f}",
                        "Charges + Slip (₹)": f"₹{ch_t['total'] + slip_cost:,.0f}",
                        "Net P&L (₹)": f"₹{net_pnl:,.0f}",
                        "Net Capital ROI": f"+{(net_pnl/capital)*100:.2f}%",
                    }
                )
            st.markdown('<div class="panel-title" style="margin-top:10px;"><span>Net Risk-to-Reward Execution Ladder</span><span style="color:#64748B;font-size:0.74rem;">AFTER 2026 STT, GST & SLIPPAGE</span></div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(ladder_rows), use_container_width=True, hide_index=True)

            with st.expander("View Exact 2026 NSE Statutory Charges Breakdown (At Breakeven)"):
                cb1, cb2, cb3, cb4, cb5, cb6 = st.columns(6)
                cb1.metric("Brokerage", f"₹{be_ch['brokerage']:,.1f}")
                cb2.metric("STT (0.15%)", f"₹{be_ch['stt']:,.1f}")
                cb3.metric("NSE Txn", f"₹{be_ch['exchange']:,.1f}")
                cb4.metric("Stamp Duty", f"₹{be_ch['stamp']:,.1f}")
                cb5.metric("GST (18%)", f"₹{be_ch['gst']:,.1f}")
                cb6.metric("Total Tax/Fee", f"₹{be_ch['total']:,.1f}")

    # Spot-to-Option Target & Theta Decay Estimator
    st.markdown("---")
    st.markdown('<div class="panel-title"><span>Spot-to-Option Target & Intraday Theta Decay Mapper</span><span style="color:#64748B;font-size:0.75rem;">TRANSLATES CHART LEVELS INTO OPTION PREMIUMS</span></div>', unsafe_allow_html=True)
    sp1, sp2, sp3, sp4, sp5, sp6 = st.columns(6)
    s_entry = sp1.number_input("Spot Entry", value=round(spot_close, 1), step=10.0)
    s_tgt = sp2.number_input("Spot Target", value=round(spot_close + 120.0, 1), step=10.0)
    s_sl = sp3.number_input("Spot SL", value=round(spot_close - 60.0, 1), step=10.0)
    opt_delta = sp4.slider("Option Delta (|Δ|)", 0.15, 0.90, 0.52, 0.02)
    opt_theta = sp5.number_input("Daily Theta (₹/day)", min_value=0.0, max_value=80.0, value=14.0, step=1.0)
    hold_hrs = sp6.slider("Hold Time (hrs)", 0.5, 18.0, 3.0, 0.5)

    spot_move_tgt = abs(s_tgt - s_entry)
    spot_move_sl = abs(s_entry - s_sl)
    theta_drag = opt_theta * (hold_hrs / 6.25)  # 6.25 NSE trading hours per day
    est_opt_tgt_raw = entry_prem + (spot_move_tgt * opt_delta) if is_buyer else max(0.5, entry_prem - (spot_move_tgt * opt_delta))
    est_opt_tgt_net = max(0.5, est_opt_tgt_raw - theta_drag) if is_buyer else max(0.5, est_opt_tgt_raw - theta_drag)
    est_opt_sl_net = max(0.5, entry_prem - (spot_move_sl * opt_delta) - theta_drag) if is_buyer else (entry_prem + (spot_move_sl * opt_delta) - theta_drag)

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Spot Target Move", f"{spot_move_tgt:.0f} pts", f"Est. Δ Gain: {spot_move_tgt*opt_delta:.1f} pts")
    d2.metric("Intraday Theta Drag", f"-{theta_drag:.1f} pts", f"{hold_hrs:.1f} trading hrs")
    d3.metric("Decay-Adjusted Target", f"₹{est_opt_tgt_net:,.1f}", f"vs ₹{est_opt_tgt_raw:,.1f} instant")
    d4.metric("Decay-Adjusted SL", f"₹{est_opt_sl_net:,.1f}", f"Spot SL move: {spot_move_sl:.0f} pts")


# ==============================================================================
# TAB 3: OPTIONS PAYOFF & TIME-DECAY HEATMAP (BLACK-SCHOLES)
# ==============================================================================
with tab3:
    oc1, oc2, oc3, oc4, oc5 = st.columns([1.6, 1, 1, 1, 1])
    strat_name = oc1.selectbox(
        "Strategy Structure",
        [
            "Long Call (CE)",
            "Long Put (PE)",
            "Bull Call Spread",
            "Bear Put Spread",
            "Short Straddle",
            "Short Strangle",
            "Iron Condor",
        ],
        index=6,
    )
    opt_spot = oc2.number_input("NIFTY Spot", value=round(spot_close / 50) * 50.0, step=50.0)
    opt_dte = oc3.slider("Days to Expiry (DTE)", 1, 30, 6)
    opt_iv = oc4.slider("Implied Vol (IV %)", 8.0, 35.0, round(float(np.clip(latest_vix, 9.0, 30.0)), 1), 0.5)
    opt_lots = oc5.number_input("Lots (65 qty/lot)", min_value=1, max_value=50, value=2, step=1)

    atm = round(opt_spot / 50.0) * 50.0
    step_w = st.slider("Strike Spacing / Wing Width (pts)", 50, 500, 200, 50)
    r_rate = 0.07
    sig = opt_iv / 100.0
    T0 = opt_dte / 365.0
    total_qty = opt_lots * 65

    # Build strategy legs: (type, strike, qty_sign) where +1 = Buy, -1 = Sell
    if strat_name == "Long Call (CE)":
        legs = [("CE", atm, +1)]
    elif strat_name == "Long Put (PE)":
        legs = [("PE", atm, +1)]
    elif strat_name == "Bull Call Spread":
        legs = [("CE", atm, +1), ("CE", atm + step_w, -1)]
    elif strat_name == "Bear Put Spread":
        legs = [("PE", atm, +1), ("PE", atm - step_w, -1)]
    elif strat_name == "Short Straddle":
        legs = [("CE", atm, -1), ("PE", atm, -1)]
    elif strat_name == "Short Strangle":
        legs = [("CE", atm + step_w, -1), ("PE", atm - step_w, -1)]
    else:  # Iron Condor
        legs = [
            ("PE", atm - step_w, -1),
            ("PE", atm - 2 * step_w, +1),
            ("CE", atm + step_w, -1),
            ("CE", atm + 2 * step_w, +1),
        ]

    # Entry prices & Greeks at current Spot
    entry_legs = []
    net_delta = net_gamma = net_theta = net_vega = net_prem = 0.0
    for otype, strike, sign in legs:
        px, dlt, gam, tht, veg = bs_price_and_greeks(opt_spot, strike, T0, r_rate, sig, otype)
        px_f = float(px)
        entry_legs.append((otype, strike, sign, px_f))
        net_delta += sign * float(dlt) * total_qty
        net_gamma += sign * float(gam) * total_qty
        net_theta += sign * float(tht) * total_qty
        net_vega += sign * float(veg) * total_qty
        net_prem += -sign * px_f * total_qty  # +ve = net credit, -ve = net debit

    def eval_strategy_pnl(spot_grid, days_left):
        T_rem = max(days_left, 0.0) / 365.0
        pnl = np.zeros_like(spot_grid, dtype=float)
        for otype, strike, sign, entry_px in entry_legs:
            cur_px, _, _, _, _ = bs_price_and_greeks(spot_grid, strike, T_rem, r_rate, sig, otype)
            pnl += sign * (cur_px - entry_px) * total_qty
        return pnl

    span_pts = max(step_w * 3.0, opt_spot * 0.045)
    spot_grid = np.linspace(opt_spot - span_pts, opt_spot + span_pts, 121)
    pnl_exp = eval_strategy_pnl(spot_grid, 0.0)
    pnl_mid = eval_strategy_pnl(spot_grid, max(opt_dte / 2.0, 0.5))
    pnl_t0 = eval_strategy_pnl(spot_grid, opt_dte)

    # Probability of Profit (Log-Normal at Expiry)
    prof_mask = pnl_exp > 0
    if prof_mask.all():
        pop_pct = 99.9
    elif not prof_mask.any():
        pop_pct = 0.0
    else:
        # Monte Carlo exact lognormal PoP draw
        rng_pop = np.random.default_rng(7)
        z = rng_pop.standard_normal(20_000)
        s_term = opt_spot * np.exp((r_rate - 0.5 * sig * sig) * T0 + sig * math.sqrt(T0) * z)
        pop_pct = float(np.mean(eval_strategy_pnl(s_term, 0.0) > 0) * 100.0)

    max_prof = float(np.max(pnl_exp))
    max_loss = float(np.min(pnl_exp))
    unlim_prof = strat_name in ["Long Call (CE)", "Long Put (PE)"]
    unlim_loss = strat_name in ["Short Straddle", "Short Strangle"]

    g1, g2, g3, g4, g5, g6 = st.columns(6)
    g1.metric("Max Profit", "Unlimited" if unlim_prof else f"₹{max_prof:,.0f}")
    g2.metric("Max Loss", "Unlimited" if unlim_loss else f"₹{max_loss:,.0f}")
    g3.metric("Prob. of Profit", f"{pop_pct:.1f}%", "Log-Normal @ Exp")
    g4.metric("Net Delta", f"{net_delta:+.1f}", "₹ per +1pt Spot")
    g5.metric("Daily Theta", f"₹{net_theta:+,.0f}/day", "Time Decay P&L")
    g6.metric("Net Vega", f"₹{net_vega:+,.0f}", "Per +1% IV")

    # Legs summary pills
    leg_pills = ""
    for otype, strike, sign, px_f in entry_legs:
        action = "BUY" if sign > 0 else "SELL"
        col_b = "#00D09C" if sign > 0 else "#FF4D6A"
        leg_pills += f'<span class="slice-pill" style="border-color:{col_b};color:{col_b};background:rgba(15,23,42,0.8);">{action} {opt_lots}L {int(strike)} {otype} @ ₹{px_f:.1f}</span>'
    st.markdown(f'<div style="margin:6px 0 12px 0;">{leg_pills}</div>', unsafe_allow_html=True)

    # Chart 1: Sensibull-style Payoff Curve
    ch_pay, ch_heat = st.columns([1.15, 1], gap="medium")
    with ch_pay:
        st.markdown('<div class="panel-title"><span>Expiry vs. T+0 / Mid-Expiry Payoff Curve</span><span style="color:#64748B;font-size:0.74rem;">BLACK-SCHOLES ENGINE</span></div>', unsafe_allow_html=True)
        x_spots = [round(float(x), 0) for x in spot_grid]
        exp_pos = [round(float(v), 0) if v >= 0 else 0.0 for v in pnl_exp]
        exp_neg = [round(float(v), 0) if v < 0 else 0.0 for v in pnl_exp]
        mid_vals = [round(float(v), 0) for v in pnl_mid]
        t0_vals = [round(float(v), 0) for v in pnl_t0]

        payoff_opt = {
            "tooltip": {"trigger": "axis"},
            "legend": {"top": 10, "textStyle": {"color": "#94A3B8", "fontSize": 11}},
            "grid": {"left": "13%", "right": "5%", "top": "17%", "bottom": "13%"},
            "xAxis": {
                "type": "category",
                "data": x_spots,
                "axisLabel": {"color": "#94A3B8", "interval": 19},
                "axisLine": {"lineStyle": {"color": "#334155"}},
            },
            "yAxis": {
                "type": "value",
                "axisLabel": {"color": "#94A3B8", "formatter": "₹{value}"},
                "splitLine": {"lineStyle": {"color": "rgba(30,41,59,0.5)"}},
            },
            "series": [
                {
                    "name": "Expiry Profit",
                    "type": "line",
                    "data": exp_pos,
                    "symbol": "none",
                    "lineStyle": {"color": "#00D09C", "width": 2.2},
                    "areaStyle": {"color": "rgba(0, 208, 156, 0.20)"},
                },
                {
                    "name": "Expiry Loss",
                    "type": "line",
                    "data": exp_neg,
                    "symbol": "none",
                    "lineStyle": {"color": "#FF4D6A", "width": 2.2},
                    "areaStyle": {"color": "rgba(255, 77, 106, 0.20)"},
                },
                {
                    "name": f"T+{opt_dte//2} Curve",
                    "type": "line",
                    "data": mid_vals,
                    "symbol": "none",
                    "lineStyle": {"color": "#F59E0B", "width": 1.6, "type": "dashed"},
                },
                {
                    "name": "Today (T+0)",
                    "type": "line",
                    "data": t0_vals,
                    "symbol": "none",
                    "lineStyle": {"color": "#38BDF8", "width": 2.0},
                },
            ],
        }
        render_echarts(payoff_opt, height=370)

    # Chart 2: 2D Spot vs DTE Time-Decay Heatmap
    with ch_heat:
        st.markdown('<div class="panel-title"><span>Spot vs. Time-Decay P&L Heatmap (₹)</span><span style="color:#64748B;font-size:0.74rem;">THETA EROSION MATRIX</span></div>', unsafe_allow_html=True)
        dte_steps = sorted(list(set([opt_dte, max(1, int(opt_dte * 0.75)), max(1, int(opt_dte * 0.5)), max(1, int(opt_dte * 0.25)), 0])), reverse=True)
        y_spots = np.linspace(opt_spot - span_pts * 0.75, opt_spot + span_pts * 0.75, 11)
        y_labels = [f"{int(round(s / 10) * 10)}" for s in y_spots]
        x_labels = [f"{d}d" if d > 0 else "Exp" for d in dte_steps]

        heat_data = []
        abs_max = 1000.0
        for xi, d_rem in enumerate(dte_steps):
            row_pnl = eval_strategy_pnl(y_spots, float(d_rem))
            for yi, val in enumerate(row_pnl):
                v_int = int(round(float(val)))
                abs_max = max(abs_max, abs(v_int))
                heat_data.append([xi, yi, v_int])

        heat_opt = {
            "tooltip": {"position": "top"},
            "grid": {"left": "16%", "right": "6%", "top": "8%", "bottom": "18%"},
            "xAxis": {"type": "category", "data": x_labels, "axisLabel": {"color": "#CBD5E1"}},
            "yAxis": {"type": "category", "data": y_labels, "axisLabel": {"color": "#CBD5E1"}},
            "visualMap": {
                "min": -abs_max,
                "max": abs_max,
                "orient": "horizontal",
                "left": "center",
                "bottom": 4,
                "textStyle": {"color": "#94A3B8", "fontSize": 10},
                "inRange": {"color": ["#B91C1C", "#EF4444", "#1E293B", "#10B981", "#00D09C"]},
            },
            "series": [
                {
                    "name": "Est. P&L (₹)",
                    "type": "heatmap",
                    "data": heat_data,
                    "label": {"show": True, "fontSize": 10, "color": "#F8FAFC"},
                    "itemStyle": {"borderColor": "#0D111A", "borderWidth": 2},
                }
            ],
        }
        render_echarts(heat_opt, height=370)
# === END OF PART 5 ===
# ==============================================================================
# TAB 4: MONTE CARLO EQUITY & RISK-OF-RUIN SIMULATOR
# ==============================================================================
with tab4:
    mc1, mc2, mc3, mc4, mc5, mc6 = st.columns(6)
    mc_cap = mc1.number_input("Start Capital (₹)", min_value=50_000, max_value=50_000_000, value=500_000, step=50_000)
    mc_wr = mc2.slider("Win Rate (%)", 20, 85, 48, 1)
    mc_rr = mc3.number_input("Avg Reward : Risk", min_value=0.5, max_value=6.0, value=1.8, step=0.1)
    mc_risk = mc4.slider("Risk / Trade (%)", 0.25, 5.0, 1.5, 0.25)
    mc_drag = mc5.number_input("Cost Drag (in R)", min_value=0.0, max_value=0.4, value=0.06, step=0.01)
    mc_trades = mc6.slider("Trades / Path", 50, 300, 100, 25)

    n_sims = 500
    rng_mc = np.random.default_rng(108)
    p_win = mc_wr / 100.0
    wins = rng_mc.random((n_sims, mc_trades)) < p_win
    r_outcomes = np.where(wins, mc_rr - mc_drag, -1.0 - mc_drag)

    # Compounding equity paths
    step_mult = 1.0 + (r_outcomes * (mc_risk / 100.0))
    step_mult = np.maximum(step_mult, 0.01)
    eq_paths = np.empty((n_sims, mc_trades + 1), dtype=float)
    eq_paths[:, 0] = mc_cap
    eq_paths[:, 1:] = mc_cap * np.cumprod(step_mult, axis=1)

    running_peaks = np.maximum.accumulate(eq_paths, axis=1)
    dd_paths = ((eq_paths - running_peaks) / running_peaks) * 100.0
    max_dds = np.abs(np.min(dd_paths, axis=1))
    end_caps = eq_paths[:, -1]

    exp_r = (p_win * (mc_rr - mc_drag)) - ((1.0 - p_win) * (1.0 + mc_drag))
    kelly_pct = max(0.0, (p_win - ((1.0 - p_win) / max(mc_rr, 0.1))) * 100.0)
    prob_profit = float(np.mean(end_caps > mc_cap) * 100.0)
    prob_dd20 = float(np.mean(max_dds >= 20.0) * 100.0)
    median_end = float(np.median(end_caps))

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Net Expectancy", f"{exp_r:+.2f} R", f"₹{exp_r * mc_cap * (mc_risk/100):+,.0f} / trade")
    k2.metric("Median Ending Equity", f"₹{median_end:,.0f}", f"{((median_end/mc_cap)-1)*100:+.1f}%")
    k3.metric("Prob. of Net Profit", f"{prob_profit:.1f}%", f"Across {n_sims} paths")
    k4.metric("Prob. of ≥20% DD", f"{prob_dd20:.1f}%", f"Median DD: {np.median(max_dds):.1f}%")
    k5.metric("Half-Kelly Safe Risk", f"{kelly_pct/2:.2f}%", f"Full Kelly: {kelly_pct:.1f}%")

    c_fan, c_hist = st.columns([1.3, 1], gap="medium")

    with c_fan:
        st.markdown('<div class="panel-title"><span>Monte Carlo Equity Fan (500 Simulations)</span><span style="color:#64748B;font-size:0.74rem;">5TH • 25TH • MEDIAN • 75TH • 95TH PCTL</span></div>', unsafe_allow_html=True)
        x_tr = list(range(0, mc_trades + 1))
        p05 = [round(float(v), 0) for v in np.percentile(eq_paths, 5, axis=0)]
        p25 = [round(float(v), 0) for v in np.percentile(eq_paths, 25, axis=0)]
        p50 = [round(float(v), 0) for v in np.percentile(eq_paths, 50, axis=0)]
        p75 = [round(float(v), 0) for v in np.percentile(eq_paths, 75, axis=0)]
        p95 = [round(float(v), 0) for v in np.percentile(eq_paths, 95, axis=0)]

        fan_opt = {
            "tooltip": {"trigger": "axis"},
            "legend": {"top": 10, "textStyle": {"color": "#94A3B8", "fontSize": 11}},
            "grid": {"left": "13%", "right": "5%", "top": "17%", "bottom": "13%"},
            "xAxis": {
                "type": "category",
                "data": x_tr,
                "name": "Trade #",
                "nameLocation": "middle",
                "nameGap": 24,
                "axisLabel": {"color": "#94A3B8"},
                "axisLine": {"lineStyle": {"color": "#334155"}},
            },
            "yAxis": {
                "type": "value",
                "axisLabel": {"color": "#94A3B8", "formatter": "₹{value}"},
                "splitLine": {"lineStyle": {"color": "rgba(30,41,59,0.5)"}},
            },
            "series": [
                {"name": "95th (Best)", "type": "line", "data": p95, "symbol": "none", "lineStyle": {"color": "#00D09C", "width": 1.6, "type": "dashed"}},
                {"name": "75th Pctl", "type": "line", "data": p75, "symbol": "none", "lineStyle": {"color": "#34D399", "width": 1.4}},
                {"name": "Median (50th)", "type": "line", "data": p50, "symbol": "none", "lineStyle": {"color": "#38BDF8", "width": 2.8}},
                {"name": "25th Pctl", "type": "line", "data": p25, "symbol": "none", "lineStyle": {"color": "#F59E0B", "width": 1.4}},
                {"name": "5th (Worst)", "type": "line", "data": p05, "symbol": "none", "lineStyle": {"color": "#FF4D6A", "width": 1.8, "type": "dashed"}},
            ],
        }
        render_echarts(fan_opt, height=365)

    with c_hist:
        st.markdown('<div class="panel-title"><span>Max Drawdown Distribution</span><span style="color:#64748B;font-size:0.74rem;">FREQUENCY ACROSS 500 RUNS</span></div>', unsafe_allow_html=True)
        bins = [0, 5, 10, 15, 20, 25, 30, 40, 100]
        bin_labels = ["0-5%", "5-10%", "10-15%", "15-20%", "20-25%", "25-30%", "30-40%", "40%+"]
        counts, _ = np.histogram(max_dds, bins=bins)
        bar_data = []
        for idx_b, cnt in enumerate(counts):
            col = "#00D09C" if idx_b <= 1 else ("#F59E0B" if idx_b <= 3 else "#FF4D6A")
            bar_data.append({"value": int(cnt), "itemStyle": {"color": col, "borderRadius": [4, 4, 0, 0]}})

        hist_opt = {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "grid": {"left": "12%", "right": "6%", "top": "12%", "bottom": "15%"},
            "xAxis": {"type": "category", "data": bin_labels, "axisLabel": {"color": "#CBD5E1", "fontSize": 10}, "axisLine": {"lineStyle": {"color": "#334155"}}},
            "yAxis": {"type": "value", "name": "Runs", "axisLabel": {"color": "#94A3B8"}, "splitLine": {"lineStyle": {"color": "rgba(30,41,59,0.5)"}}},
            "series": [{"name": "Simulations", "type": "bar", "data": bar_data, "barWidth": "62%"}],
        }
        render_echarts(hist_opt, height=365)


# ==============================================================================
# TAB 5: TRADEBOOK PERFORMANCE & 2026 COST-DRAG ANALYSER
# ==============================================================================
with tab5:
    def make_sample_tradebook():
        rng_tb = np.random.default_rng(2026)
        base_days = pd.bdate_range(end=datetime.today(), periods=35)
        rows = []
        strikes = [24400, 24500, 24600, 24700, 24800, 24900, 25000]
        for day in base_days:
            n_day_trades = int(rng_tb.integers(1, 4))
            for t_i in range(n_day_trades):
                ts = day + timedelta(hours=9, minutes=30 + t_i * 75 + int(rng_tb.integers(0, 35)))
                otype = rng_tb.choice(["CE", "PE"])
                stk = int(rng_tb.choice(strikes))
                lots = int(rng_tb.choice([2, 3, 4, 5]))
                qty = lots * 65
                buy_p = round(float(rng_tb.uniform(85, 220)), 1)
                is_win = rng_tb.random() < 0.52
                if is_win:
                    sell_p = round(buy_p + float(rng_tb.uniform(14, 48)), 1)
                else:
                    sell_p = round(max(10.0, buy_p - float(rng_tb.uniform(10, 28))), 1)
                rows.append(
                    {
                        "DateTime": ts.strftime("%Y-%m-%d %H:%M"),
                        "Instrument": f"NIFTY {stk} {otype}",
                        "Qty": qty,
                        "BuyPrice": buy_p,
                        "SellPrice": sell_p,
                    }
                )
        return pd.DataFrame(rows)

    tb_c1, tb_c2, tb_c3 = st.columns([1.4, 1.8, 1])
    with tb_c1:
        data_src = st.radio("Tradebook Source", ["Demo NIFTY Tradebook (Safe for Screen-Share)", "Upload Broker CSV"], horizontal=False)
    with tb_c2:
        uploaded_csv = None
        if "Upload" in data_src:
            uploaded_csv = st.file_uploader("Upload CSV (Columns: DateTime, Instrument, Qty, BuyPrice, SellPrice)", type=["csv"])
        else:
            st.info("Showing synthetic 65+ trade NIFTY options log — your real broker data stays private.")
    with tb_c3:
        tb_start_cap = st.number_input("Account Base (₹)", min_value=50_000, max_value=50_000_000, value=300_000, step=50_000)

    if "Upload" in data_src and uploaded_csv is not None:
        try:
            tb_df = pd.read_csv(uploaded_csv)
            req_cols = {"DateTime", "Qty", "BuyPrice", "SellPrice"}
            if not req_cols.issubset(set(tb_df.columns)):
                st.warning("CSV missing required columns (`DateTime`, `Qty`, `BuyPrice`, `SellPrice`). Falling back to Demo Tradebook.")
                tb_df = make_sample_tradebook()
        except Exception:
            st.warning("Could not parse uploaded CSV. Falling back to Demo Tradebook.")
            tb_df = make_sample_tradebook()
    else:
        tb_df = make_sample_tradebook()

    tb_df["DT"] = pd.to_datetime(tb_df["DateTime"], errors="coerce")
    tb_df = tb_df.dropna(subset=["DT"]).sort_values("DT").reset_index(drop=True)

    gross_list, chg_list, net_list, stt_list, brok_list = [], [], [], [], []
    for _, r_tb in tb_df.iterrows():
        q_i = int(r_tb["Qty"])
        bp, sp = float(r_tb["BuyPrice"]), float(r_tb["SellPrice"])
        g_pnl = (sp - bp) * q_i
        c_dict = calc_indian_option_charges(bp, sp, q_i, brokerage_per_order=20.0, num_orders=2)
        gross_list.append(g_pnl)
        chg_list.append(c_dict["total"])
        stt_list.append(c_dict["stt"])
        brok_list.append(c_dict["brokerage"])
        net_list.append(g_pnl - c_dict["total"])

    tb_df["GrossPnL"] = gross_list
    tb_df["Charges"] = chg_list
    tb_df["STT"] = stt_list
    tb_df["Brokerage"] = brok_list
    tb_df["NetPnL"] = net_list
    tb_df["CumGross"] = tb_start_cap + tb_df["GrossPnL"].cumsum()
    tb_df["CumNet"] = tb_start_cap + tb_df["NetPnL"].cumsum()
    tb_df["PeakNet"] = tb_df["CumNet"].cummax()
    tb_df["DDPct"] = ((tb_df["CumNet"] - tb_df["PeakNet"]) / tb_df["PeakNet"]) * 100.0
    tb_df["Weekday"] = tb_df["DT"].dt.day_name()

    tot_gross = float(tb_df["GrossPnL"].sum())
    tot_chg = float(tb_df["Charges"].sum())
    tot_net = float(tb_df["NetPnL"].sum())
    win_rate_tb = float((tb_df["NetPnL"] > 0).mean() * 100.0)
    gross_wins = float(tb_df.loc[tb_df["NetPnL"] > 0, "NetPnL"].sum())
    gross_losses = abs(float(tb_df.loc[tb_df["NetPnL"] < 0, "NetPnL"].sum()))
    prof_factor = gross_wins / gross_losses if gross_losses > 0 else 9.99
    max_dd_tb = float(tb_df["DDPct"].min())
    drag_pct = (tot_chg / tot_gross * 100.0) if tot_gross > 0 else 0.0

    t1, t2, t3, t4, t5, t6 = st.columns(6)
    t1.metric("Gross P&L", f"₹{tot_gross:+,.0f}")
    t2.metric("2026 Charges Drag", f"-₹{tot_chg:,.0f}", f"{drag_pct:.1f}% of Gross" if tot_gross > 0 else "Friction Cost")
    t3.metric("Net Realised P&L", f"₹{tot_net:+,.0f}", f"{(tot_net/tb_start_cap)*100:+.1f}% ROI")
    t4.metric("Net Win Rate", f"{win_rate_tb:.1f}%", f"{len(tb_df)} Trades")
    t5.metric("Profit Factor", f"{prof_factor:.2f}", "Net of Fees")
    t6.metric("Max Drawdown", f"{max_dd_tb:.2f}%", "Peak-to-Trough")

    # Build strictly increasing UNIX timestamps for TradingView Dual-Pane Chart
    gross_pts, net_pts, dd_pts = [], [], []
    last_ts = 0
    for _, r_tb in tb_df.iterrows():
        ts_sec = int(r_tb["DT"].timestamp())
        if ts_sec <= last_ts:
            ts_sec = last_ts + 60
        last_ts = ts_sec
        gross_pts.append({"time": ts_sec, "value": round(float(r_tb["CumGross"]), 2)})
        net_pts.append({"time": ts_sec, "value": round(float(r_tb["CumNet"]), 2)})
        dd_pts.append({"time": ts_sec, "value": round(float(r_tb["DDPct"]), 2)})

    render_tv_dual_equity(gross_pts, net_pts, dd_pts, height=430)

    b1, b2 = st.columns([1.3, 1], gap="medium")
    with b1:
        st.markdown('<div class="panel-title" style="margin-top:8px;"><span>Net vs. Gross P&L by Weekday</span></div>', unsafe_allow_html=True)
        wk_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        wk_gross = [round(float(tb_df[tb_df["Weekday"] == d]["GrossPnL"].sum()), 0) for d in wk_days]
        wk_net = [round(float(tb_df[tb_df["Weekday"] == d]["NetPnL"].sum()), 0) for d in wk_days]

        wk_opt = {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {"top": 8, "textStyle": {"color": "#94A3B8", "fontSize": 11}},
            "grid": {"left": "14%", "right": "5%", "top": "18%", "bottom": "13%"},
            "xAxis": {"type": "category", "data": ["Mon", "Tue", "Wed", "Thu", "Fri"], "axisLabel": {"color": "#CBD5E1"}},
            "yAxis": {"type": "value", "axisLabel": {"color": "#94A3B8", "formatter": "₹{value}"}, "splitLine": {"lineStyle": {"color": "rgba(30,41,59,0.5)"}}},
            "series": [
                {"name": "Gross P&L", "type": "bar", "data": wk_gross, "itemStyle": {"color": "#38BDF8", "borderRadius": [4, 4, 0, 0]}},
                {"name": "Net P&L (After Fees)", "type": "bar", "data": wk_net, "itemStyle": {"color": "#00D09C", "borderRadius": [4, 4, 0, 0]}},
            ],
        }
        render_echarts(wk_opt, height=295)

    with b2:
        st.markdown('<div class="panel-title" style="margin-top:8px;"><span>Execution Cost Breakdown</span></div>', unsafe_allow_html=True)
        tot_stt = float(tb_df["STT"].sum())
        tot_brok = float(tb_df["Brokerage"].sum())
        tot_other = max(0.0, tot_chg - tot_stt - tot_brok)
        donut_opt = {
            "tooltip": {"trigger": "item", "formatter": "{b}: ₹{c} ({d}%)"},
            "legend": {"bottom": 8, "textStyle": {"color": "#CBD5E1", "fontSize": 11}},
            "series": [
                {
                    "name": "Cost Drag",
                    "type": "pie",
                    "radius": ["45%", "72%"],
                    "center": ["50%", "44%"],
                    "itemStyle": {"borderRadius": 6, "borderColor": "#0D111A", "borderWidth": 2},
                    "label": {"color": "#F8FAFC", "formatter": "{b}\n{d}%", "fontSize": 11},
                    "data": [
                        {"value": round(tot_brok, 0), "name": "Brokerage", "itemStyle": {"color": "#38BDF8"}},
                        {"value": round(tot_stt, 0), "name": "STT (0.15%)", "itemStyle": {"color": "#FF4D6A"}},
                        {"value": round(tot_other, 0), "name": "GST + NSE + Stamp", "itemStyle": {"color": "#F59E0B"}},
                    ],
                }
            ],
        }
        render_echarts(donut_opt, height=295)

    with st.expander("Inspect Trade Log (Latest 15 Trades)"):
        disp_cols = ["DateTime", "Instrument", "Qty", "BuyPrice", "SellPrice", "GrossPnL", "Charges", "NetPnL"]
        show_df = tb_df[disp_cols].tail(15).copy()
        for col_f in ["GrossPnL", "Charges", "NetPnL"]:
            show_df[col_f] = show_df[col_f].map(lambda x: f"₹{x:,.1f}")
        st.dataframe(show_df, use_container_width=True, hide_index=True)
# === END OF PART 6 ===
