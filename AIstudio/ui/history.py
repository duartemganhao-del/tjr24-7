"""
History Table Component for Streamlit Dashboard
Displays Signal Audit Logs & Executed Trade History
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any
from utils.db import get_all_trade_history

def render_history_table():
    """
    Renders the trade log and signal audit table.
    """
    st.markdown("### 📋 Histórico de Sinais e Execuções")
    
    trades = get_all_trade_history()
    if not trades:
        st.info("Nenhum sinal registado até ao momento na sessão atual.")
        return

    df = pd.DataFrame(trades)

    # Format table for presentation
    display_cols = ["trade_id", "entry_time", "direction", "entry_price", "initial_sl", "initial_tp1", "initial_tp2", "risk_reward", "confidence", "status"]
    df_display = df[[c for c in display_cols if c in df.columns]].copy()

    df_display.columns = [
        "ID Trade", "Data/Hora", "Direção", "Entrada", "Stop Loss", "TP1 (1:2)", "TP2 (1:3.5)", "R:R", "Confiança (%)", "Estado"
    ]

    st.dataframe(
        df_display,
        width="stretch",
        hide_index=True
    )
