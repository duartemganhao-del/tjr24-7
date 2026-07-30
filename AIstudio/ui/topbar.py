"""
Top Bar Component for Streamlit Dashboard
Displays Session Status (ATIVA/INATIVA), Daily Bias, Last Signal, and Confidence.
"""

import streamlit as st
from typing import Dict, Any

def render_topbar(state_data: Dict[str, Any]):
    session_info = state_data.get("session_info", {})
    daily_bias = state_data.get("daily_bias", {})
    signal_result = state_data.get("signal_result", {})
    ny_time_str = state_data.get("ny_time", "")
    lisbon_time_str = state_data.get("lisbon_time", session_info.get("lisbon_time_str", ""))

    active = session_info.get("session_active", False)
    status_class = "status-active" if active else "status-inactive"
    status_label = "SILVER BULLET ATIVA" if active else "ZONA MORTA (STANDBY)"
    sb_window_name = session_info.get("silver_bullet_window", "Zona Morta")

    bias_text = daily_bias.get("bias", "BULLISH")
    bias_color = "#10B981" if bias_text == "BULLISH" else ("#EF4444" if bias_text == "BEARISH" else "#F59E0B")

    last_signal_text = "Nenhum Sinal"
    last_signal_color = "#787B86"

    if signal_result and signal_result.get("signal_generated"):
        last_signal_text = signal_result.get("signal_type", "SINAL DETETADO")
        last_signal_color = "#10B981" if signal_result.get("direction") == "BUY" else "#EF4444"

    confidence_val = signal_result.get("confidence_percentage", 0) if signal_result.get("signal_generated") else 0

    st.markdown(f"""
    <div class="topbar-container">
        <div class="topbar-brand">
            <div style="font-size: 1.8rem;">📈</div>
            <div>
                <p class="topbar-title">TJR TRADING ASSISTANT — S&P 500</p>
                <p class="topbar-subtitle">Lisboa: <b>{lisbon_time_str}</b> | NY: {ny_time_str}</p>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 20px;">
            <div>
                <span class="status-badge {status_class}" title="{sb_window_name}">
                    {status_label}
                </span>
            </div>
            <div style="text-align: right;">
                <span style="font-size: 0.75rem; color: #787B86; text-transform: uppercase;">Daily Bias:</span>
                <span style="font-size: 1rem; font-weight: 800; color: {bias_color}; margin-left: 6px;">{bias_text}</span>
            </div>
            <div style="text-align: right;">
                <span style="font-size: 0.75rem; color: #787B86; text-transform: uppercase;">Último Sinal:</span>
                <span style="font-size: 1rem; font-weight: 800; color: {last_signal_color}; margin-left: 6px;">{last_signal_text}</span>
            </div>
            <div style="text-align: right;">
                <span style="font-size: 0.75rem; color: #787B86; text-transform: uppercase;">Confiança:</span>
                <span style="font-size: 1.1rem; font-weight: 800; color: #3B82F6; margin-left: 6px;">{confidence_val}%</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
