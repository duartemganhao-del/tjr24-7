"""
TJR Algorithmic Day Trading System - S&P 500 (ES)
Main Streamlit Entrypoint
"""

import streamlit as st
import time
from streamlit_autorefresh import st_autorefresh

from config import AUTO_REFRESH_INTERVAL_SEC, SYMBOL
from ui.theme import inject_custom_css
from ui.topbar import render_topbar
from ui.sidebar import render_sidebar
from ui.charts import render_plotly_chart
from ui.alert_modal import render_alert_modal
from ui.history import render_history_table
from core.engine import TJREngineOrchestrator
from utils.logger import logger

# Streamlit Page Configuration
st.set_page_config(
    page_title="TJR Day Trading Assistant - S&P 500",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom TradingView Dark Theme CSS
inject_custom_css()

# Initialize TJREngineOrchestrator in Session State
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = TJREngineOrchestrator(symbol=SYMBOL)

orchestrator = st.session_state.orchestrator

# Pre-render dummy/cache state for sidebar initial pass
if "state_data" not in st.session_state:
    st.session_state.state_data = {
        "session_info": {"session_active": False, "session_status_label": "INATIVA", "kill_zone": "Fora de Kill Zone"},
        "daily_bias": {"bias": "BULLISH", "reason": "A carregar dados..."},
        "today_signals_count": 0
    }

# Render Sidebar first to get timeframe selection and auto-refresh toggle
sidebar_opts = render_sidebar(st.session_state.state_data)
selected_tf = sidebar_opts["timeframe"]
auto_refresh = sidebar_opts["auto_refresh"]

# Auto-refresh mechanism (no F5 required)
if auto_refresh:
    st_autorefresh(interval=AUTO_REFRESH_INTERVAL_SEC * 1000, key="tjr_data_refresh")

# Execute Analysis Cycle across all Engines
try:
    state_data = orchestrator.update_cycle(timeframe=selected_tf)
    st.session_state.state_data = state_data
except Exception as e:
    logger.error(f"Error during orchestrator update cycle: {e}")
    state_data = st.session_state.state_data

# Inject Simulated Signal (TESTE) if activated by sidebar
if st.session_state.get("show_simulated_alert"):
    df_intraday = state_data.get("df_intraday")
    if df_intraday is not None and not df_intraday.empty:
        last_close = float(df_intraday["close"].iloc[-1])
        sim_entry = round(last_close, 2)
        sim_sl = round(last_close - 2.50, 2)
        sim_tp1 = round(last_close + 5.00, 2)
        sim_tp2 = round(last_close + 8.75, 2)
    else:
        sim_entry, sim_sl, sim_tp1, sim_tp2 = 5450.25, 5447.75, 5455.25, 5459.00

    state_data["active_alert"] = {
        "has_alert": True,
        "is_simulation": True,
        "title": "🟢 COMPRAR AGORA (SIMULAÇÃO)",
        "badge_color": "#10B981",
        "direction": "BUY",
        "entry": f"{sim_entry:.2f}",
        "sl": f"{sim_sl:.2f}",
        "tp1": f"{sim_tp1:.2f}",
        "tp2": f"{sim_tp2:.2f}",
        "rr_tp1": "1:2.0",
        "rr_tp2": "1:3.5",
        "confidence": "94%",
        "timeframe": selected_tf.upper(),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S EST"),
        "reasons": [
            "✔ Daily Bias BULLISH Confirmado (+20%)",
            "✔ Horário da NY Kill Zone Ativa [08:30 - 11:30 EST] (+15%)",
            "✔ Swept Asian Low (Varredura de Pavio >= 35%) (+25%)",
            "✔ Market Structure Shift (MSS Bullish) Confirmado (+20%)",
            "✔ Fair Value Gap (FVG Bullish M5) Ativo e Retestado (+14%)"
        ],
        "level_swept": "Asian Low",
        "level_price": round(sim_sl + 0.50, 2),
        "contracts": 2,
        "capital_at_risk": "$250.00"
    }
    state_data["signal_result"] = {
        "signal_generated": True,
        "direction": "BUY",
        "entry_price": sim_entry,
        "sl_price": sim_sl,
        "tp1_price": sim_tp1,
        "tp2_price": sim_tp2,
        "risk_reward_tp1": "1:2.0",
        "risk_reward_tp2": "1:3.5"
    }

# Render Topbar
render_topbar(state_data)

# Render Giant Central Alert Modal (if signal is active)
active_alert = state_data.get("active_alert")
if active_alert and active_alert.get("has_alert"):
    render_alert_modal(active_alert)

# Main Dashboard Layout
# 80% width Chart Container
st.markdown("### 📊 S&P 500 (ES) — Gráfico de Velas Intraday & Sobreposições TJR")

df_intraday = state_data.get("df_intraday")
fig = render_plotly_chart(df_intraday, state_data, sidebar_opts)
st.plotly_chart(fig, width="stretch", config={"displayModeBar": True, "scrollZoom": True})

# Lower Section: Signal Audit Log & Historical Execution Table
st.markdown("---")
render_history_table()
