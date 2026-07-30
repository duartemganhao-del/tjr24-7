"""
AlertModal Component for Streamlit Dashboard
Displays the Giant Central Signal Banner when a valid TJR Setup is confirmed.
"""

import streamlit as st
from typing import Dict, Any

def render_alert_modal(alert_data: Dict[str, Any]):
    """
    Renders a prominent central alert popup banner with complete setup metrics and checklist.
    """
    if not alert_data or not alert_data.get("has_alert"):
        return

    is_buy = alert_data.get("direction") == "BUY"
    modal_class = "alert-modal-backdrop" if is_buy else "alert-modal-backdrop alert-modal-bearish"
    title_class = "alert-title-bullish" if is_buy else "alert-title-bearish"

    reasons = alert_data.get("reasons", [])
    reasons_html = "".join([
        f'<div class="checklist-item"><span class="checklist-pass">{reason}</span></div>'
        for reason in reasons
    ])

    full_html = f"""<div class="{modal_class}">
<div class="{title_class}">{alert_data['title']}</div>
<p style="text-align: center; color: #9CA3AF; font-size: 0.9rem; margin-top: -10px; margin-bottom: 20px;">
    S&P 500 (ES) — Timeframe: {alert_data['timeframe']} | {alert_data['timestamp']}
</p>
<div class="alert-grid">
    <div class="alert-metric-box">
        <div class="alert-metric-label">Preço de Entrada</div>
        <div class="alert-metric-value" style="color: #FBBF24;">{alert_data['entry']}</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Stop Loss</div>
        <div class="alert-metric-value" style="color: #EF4444;">{alert_data['sl']}</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Take Profit 1</div>
        <div class="alert-metric-value" style="color: #10B981;">{alert_data['tp1']}</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Take Profit 2</div>
        <div class="alert-metric-value" style="color: #38BDF8;">{alert_data['tp2']}</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Risk Reward (TP1)</div>
        <div class="alert-metric-value" style="color: #A855F7;">{alert_data['rr_tp1']}</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Grau de Confiança</div>
        <div class="alert-metric-value" style="color: #3B82F6;">{alert_data['confidence']}</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Contratos Sugeridos</div>
        <div class="alert-metric-value" style="color: #60A5FA;">{alert_data['contracts']} Lotes</div>
    </div>
    <div class="alert-metric-box">
        <div class="alert-metric-label">Risco Financeiro</div>
        <div class="alert-metric-value" style="color: #F87171;">{alert_data['capital_at_risk']}</div>
    </div>
</div>
<div class="checklist-container">
    <div style="font-weight: 700; color: #F0F3FA; margin-bottom: 10px; font-size: 0.95rem;">
        📋 CHECKLIST DE VALIDAÇÃO TJR & CONFLUÊNCIAS:
    </div>
    {reasons_html}
</div>
</div>"""

    st.markdown(full_html, unsafe_allow_html=True)

    if alert_data.get("is_simulation"):
        if st.button("❌ Fechar Simulação de Alerta", key="btn_close_sim_modal", width="stretch"):
            st.session_state["show_simulated_alert"] = False
            st.rerun()

