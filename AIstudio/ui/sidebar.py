"""
Sidebar Component for Streamlit Application (20% Width Panel)
Displays TJR Market Metrics, Control Options, and Status Indicators.
"""

import streamlit as st
from typing import Dict, Any

def render_sidebar(state_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Renders the lateral control & metric sidebar panel.
    Returns user selection dictionary (e.g. timeframe, auto_refresh).
    """
    st.sidebar.markdown("""
    <div style="text-align: center; padding-bottom: 12px; border-bottom: 1px solid #2A2E39; margin-bottom: 16px;">
        <h3 style="color: #F0F3FA; margin: 0; font-size: 1.1rem; font-weight: 700;">PAINEL TJR DE ANÁLISE</h3>
        <span style="font-size: 0.72rem; color: #787B86;">S&P 500 (ES) Intraday Engine</span>
    </div>
    """, unsafe_allow_html=True)

    # 1. Timeframe Selection
    timeframe_label = st.sidebar.radio(
        "⏱️ Timeframe de Análise",
        options=["1 Minuto", "5 Minutos", "10 Minutos"],
        index=1,
        key="tf_selector"
    )

    timeframe_map = {
        "1 Minuto": "1m",
        "5 Minutos": "5m",
        "10 Minutos": "10m"
    }
    selected_tf = timeframe_map[timeframe_label]

    st.sidebar.markdown("---")

    # 2. Extract Data from State
    session_info = state_data.get("session_info", {})
    daily_bias = state_data.get("daily_bias", {})
    last_mss = state_data.get("last_mss", {})
    last_bos = state_data.get("last_bos", {})
    latest_fvg = state_data.get("latest_fvg", {})
    htf_levels = state_data.get("htf_levels", {})
    signals_count = state_data.get("today_signals_count", 0)
    signal_result = state_data.get("signal_result", {})
    current_spread = state_data.get("current_spread", 0.25)
    max_spread = state_data.get("max_spread_allowed", 0.50)

    # Cards

    # Daily Bias Card
    bias = daily_bias.get("bias", "BULLISH")
    bias_color = "#10B981" if bias == "BULLISH" else "#EF4444"
    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Daily Bias</span>
            <span style="color: {bias_color};">●</span>
        </div>
        <div class="tv-card-value" style="color: {bias_color};">{bias}</div>
        <div class="tv-card-desc">{daily_bias.get('reason', '')}</div>
    </div>
    """, unsafe_allow_html=True)

    # Silver Bullet Portugal Window Card
    sb_active = session_info.get("is_silver_bullet_active", False)
    sb_color = "#10B981" if sb_active else "#EF4444"
    sb_window_label = session_info.get("silver_bullet_window", "Zona Morta")
    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Janela Silver Bullet (Lisboa)</span>
            <span style="color: {sb_color};">●</span>
        </div>
        <div class="tv-card-value" style="font-size: 0.95rem; color: {sb_color};">{sb_window_label}</div>
        <div class="tv-card-desc">AM: 15:00-16:00 | PM: 19:00-20:00 WEST</div>
    </div>
    """, unsafe_allow_html=True)

    # Spread Security Filter Card
    spread_ok = (current_spread <= max_spread)
    spread_color = "#10B981" if spread_ok else "#EF4444"
    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Filtro de Spread</span>
            <span style="color: {spread_color};">●</span>
        </div>
        <div class="tv-card-value" style="font-size: 1.05rem; color: {spread_color};">{current_spread:.2f} pts</div>
        <div class="tv-card-desc">Máximo Permitido: {max_spread:.2f} pts {'(OK)' if spread_ok else '(ABORTADO)'}</div>
    </div>
    """, unsafe_allow_html=True)

    # Market Structure (MSS / BOS) Card
    mss_text = "Nenhum"
    if last_mss.get("confirmed"):
        mss_text = last_mss.get("type", "MSS Confirmado")

    bos_text = "Nenhum"
    if last_bos.get("confirmed"):
        bos_text = last_bos.get("type", "BOS Confirmado")

    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Estrutura de Mercado</span>
        </div>
        <div style="font-size: 0.85rem; margin-bottom: 4px;">
            <strong style="color: #787B86;">Último MSS:</strong> <span style="color: #F0F3FA;">{mss_text}</span>
        </div>
        <div style="font-size: 0.85rem;">
            <strong style="color: #787B86;">Último BOS:</strong> <span style="color: #F0F3FA;">{bos_text}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Next Liquidity Target
    next_liq_text = "PDH/PDL"
    if bias == "BULLISH":
        next_liq_text = f"PDH ({htf_levels.get('PDH', 0.0):,.2f})"
    else:
        next_liq_text = f"PDL ({htf_levels.get('PDL', 0.0):,.2f})"

    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Próxima Liquidez</span>
        </div>
        <div class="tv-card-value" style="font-size: 1.1rem; color: #F59E0B;">{next_liq_text}</div>
    </div>
    """, unsafe_allow_html=True)

    # Last FVG Card
    fvg_text = "Nenhum FVG Ativo"
    if latest_fvg.get("detected"):
        fvg_text = f"{latest_fvg['type']} [{latest_fvg['bottom']:.2f} - {latest_fvg['top']:.2f}]"

    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Último FVG</span>
        </div>
        <div style="font-size: 0.85rem; color: #38BDF8;">{fvg_text}</div>
    </div>
    """, unsafe_allow_html=True)

    # Signals Count Today Card
    sig_color = "#10B981" if signals_count < 2 else "#EF4444"
    st.sidebar.markdown(f"""
    <div class="tv-card">
        <div class="tv-card-header">
            <span>Sinais Emitidos Hoje</span>
        </div>
        <div class="tv-card-value" style="color: {sig_color};">{signals_count} / 2</div>
        <div class="tv-card-desc">Máximo de 2 sinais de alta qualidade por sessão.</div>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("---")

    # 3. Chart Layer Controls
    st.sidebar.markdown("<h5 style='color: #F0F3FA; margin-bottom: 8px;'>🎛️ Camadas do Gráfico</h5>", unsafe_allow_html=True)
    show_liquidity = st.sidebar.checkbox("Níveis de Liquidez (HTF)", value=True, key="show_liq_toggle")
    show_fvg = st.sidebar.checkbox("Fair Value Gaps (FVG)", value=True, key="show_fvg_toggle")
    show_order_blocks = st.sidebar.checkbox("Order Blocks (OB)", value=True, key="show_ob_toggle")
    show_equilibrium = st.sidebar.checkbox("Zona de Equilíbrio (50%)", value=True, key="show_eq_toggle")

    st.sidebar.markdown("---")

    # 4. Simulation & Testing
    st.sidebar.markdown("<h5 style='color: #F0F3FA; margin-bottom: 8px;'>🧪 Teste de Alerta</h5>", unsafe_allow_html=True)
    sim_clicked = st.sidebar.button("Simular Sinal TJR (TESTE)", key="btn_sim_signal", type="primary", width="stretch")
    if sim_clicked:
        st.session_state["show_simulated_alert"] = True
        st.rerun()

    if st.session_state.get("show_simulated_alert"):
        if st.sidebar.button("❌ Limpar Sinal Simulado", key="btn_clear_sim", width="stretch"):
            st.session_state["show_simulated_alert"] = False
            st.rerun()

    st.sidebar.markdown("---")

    # Refresh & Control
    auto_refresh = st.sidebar.checkbox("⚡ Auto Refresh (10s)", value=True, key="auto_refresh_toggle")
    if st.sidebar.button("🔄 Atualizar Agora"):
        st.rerun()

    return {
        "timeframe": selected_tf,
        "auto_refresh": auto_refresh,
        "show_liquidity": show_liquidity,
        "show_fvg": show_fvg,
        "show_order_blocks": show_order_blocks,
        "show_equilibrium": show_equilibrium,
        "simulate_signal": sim_clicked or st.session_state.get("show_simulated_alert", False)
    }
