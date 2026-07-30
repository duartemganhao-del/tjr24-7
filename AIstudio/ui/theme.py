"""
Custom TradingView Dark Theme CSS Injector for Streamlit
"""

import streamlit as st

def inject_custom_css():
    st.markdown("""
    <style>
    /* Global Page Styling - TradingView Dark Atmosphere */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        background-color: #0E1117 !important;
        color: #D1D4DC !important;
    }

    .stApp {
        background-color: #0E1117;
    }

    /* Hide standard Streamlit header/footer padding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
        max-width: 98% !important;
    }

    /* TopBar Banner Styling */
    .topbar-container {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: linear-gradient(135deg, #1E222D 0%, #181C27 100%);
        border: 1px solid #2A2E39;
        border-radius: 10px;
        padding: 12px 24px;
        margin-bottom: 18px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }

    .topbar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .topbar-title {
        font-size: 1.25rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: #FFFFFF;
        margin: 0;
    }

    .topbar-subtitle {
        font-size: 0.78rem;
        color: #787B86;
        margin: 0;
    }

    .status-badge {
        padding: 6px 14px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        letter-spacing: 0.5px;
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }

    .status-active {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10B981;
        border: 1px solid rgba(16, 185, 129, 0.4);
        box-shadow: 0 0 12px rgba(16, 185, 129, 0.3);
    }

    .status-inactive {
        background-color: rgba(239, 68, 68, 0.15);
        color: #EF4444;
        border: 1px solid rgba(239, 68, 68, 0.4);
    }

    /* Sidebar TradingView Style */
    [data-testid="stSidebar"] {
        background-color: #131722 !important;
        border-right: 1px solid #2A2E39 !important;
    }

    /* Modern Card Component */
    .tv-card {
        background-color: #1E222D;
        border: 1px solid #2A2E39;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 14px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    }

    .tv-card-header {
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: #787B86;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .tv-card-value {
        font-size: 1.4rem;
        font-weight: 700;
        color: #F0F3FA;
    }

    .tv-card-desc {
        font-size: 0.75rem;
        color: #787B86;
        margin-top: 4px;
    }

    /* Giant Central Signal Alert Overlay Modal */
    .alert-modal-backdrop {
        background: rgba(10, 12, 18, 0.92);
        border: 2px solid #10B981;
        border-radius: 16px;
        padding: 28px;
        margin-bottom: 24px;
        box-shadow: 0 0 40px rgba(16, 185, 129, 0.35);
        animation: pulseAlert 2s infinite alternate;
    }

    .alert-modal-bearish {
        border-color: #EF4444 !important;
        box-shadow: 0 0 40px rgba(239, 68, 68, 0.35) !important;
    }

    @keyframes pulseAlert {
        0% { box-shadow: 0 0 20px rgba(16, 185, 129, 0.2); }
        100% { box-shadow: 0 0 45px rgba(16, 185, 129, 0.5); }
    }

    .alert-title-bullish {
        font-size: 2.2rem;
        font-weight: 900;
        color: #10B981;
        text-align: center;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 16px;
    }

    .alert-title-bearish {
        font-size: 2.2rem;
        font-weight: 900;
        color: #EF4444;
        text-align: center;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 16px;
    }

    .alert-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
        gap: 12px;
        margin-bottom: 20px;
    }

    .alert-metric-box {
        background: #131722;
        border: 1px solid #2A2E39;
        border-radius: 8px;
        padding: 12px;
        text-align: center;
    }

    .alert-metric-label {
        font-size: 0.75rem;
        color: #787B86;
        text-transform: uppercase;
        font-weight: 600;
    }

    .alert-metric-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-top: 4px;
    }

    .checklist-container {
        background: #131722;
        border: 1px solid #2A2E39;
        border-radius: 8px;
        padding: 16px;
        margin-top: 14px;
    }

    .checklist-item {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 0.88rem;
        color: #D1D4DC;
        margin-bottom: 6px;
    }

    .checklist-pass {
        color: #10B981;
        font-weight: bold;
    }

    .checklist-fail {
        color: #EF4444;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)
