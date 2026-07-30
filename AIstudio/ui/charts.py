"""
Plotly Candlestick Chart Renderer with TradingView Dark Aesthetic
Draws:
- Candlesticks
- HTF Liquidity Lines (PDH, PDL, Asian H/L, London H/L, Session H/L)
- Fair Value Gaps (FVG / iFVG)
- Order Blocks
- Premium / Discount Equilibrium Zones
- Signal Markers (Entry, Stop Loss, Take Profit 1 & 2)
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List, Any

def render_plotly_chart(df: pd.DataFrame, state_data: Dict[str, Any], chart_opts: Dict[str, Any] = None) -> go.Figure:
    """
    Renders an interactive TradingView-style dark Plotly chart with all TJR overlays.
    """
    if chart_opts is None:
        chart_opts = {}

    show_liquidity = chart_opts.get("show_liquidity", True)
    show_fvg = chart_opts.get("show_fvg", True)
    show_order_blocks = chart_opts.get("show_order_blocks", True)
    show_equilibrium = chart_opts.get("show_equilibrium", True)

    if df is None or df.empty:
        fig = go.Figure()
        fig.update_layout(
            template="plotly_dark",
            title="Aguardando dados de mercado do S&P 500...",
            paper_bgcolor="#131722",
            plot_bgcolor="#131722"
        )
        return fig

    # Create Subplot with Volume
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.82, 0.18]
    )

    # 1. Candlestick Chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="S&P 500 (ES)",
            increasing_line_color="#089981",  # TradingView Green
            decreasing_line_color="#F23645",  # TradingView Red
            increasing_fillcolor="#089981",
            decreasing_fillcolor="#F23645"
        ),
        row=1, col=1
    )

    # 2. Volume Bars
    colors = ['#089981' if c >= o else '#F23645' for o, c in zip(df['open'], df['close'])]
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["volume"],
            name="Volume",
            marker_color=colors,
            opacity=0.35
        ),
        row=2, col=1
    )

    x_min, x_max = df.index[0], df.index[-1]

    # 3. Draw HTF Liquidity Levels (with text collision prevention)
    if show_liquidity:
        htf_levels = state_data.get("htf_levels", {})

        level_styles = {
            "PDH": {"color": "#F59E0B", "dash": "dash", "name": "PDH"},
            "PDL": {"color": "#F59E0B", "dash": "dash", "name": "PDL"},
            "Asian_High": {"color": "#06B6D4", "dash": "dot", "name": "Asian H"},
            "Asian_Low": {"color": "#06B6D4", "dash": "dot", "name": "Asian L"},
            "London_High": {"color": "#EC4899", "dash": "dot", "name": "London H"},
            "London_Low": {"color": "#EC4899", "dash": "dot", "name": "London L"},
            "Session_High": {"color": "#8B5CF6", "dash": "solid", "name": "Session H"},
            "Session_Low": {"color": "#8B5CF6", "dash": "solid", "name": "Session L"}
        }

        # Collect active levels sorted by price
        active_levels = []
        for lvl_key, price in htf_levels.items():
            if price and price > 0:
                style = level_styles.get(lvl_key, {"color": "#9CA3AF", "dash": "dot", "name": lvl_key})
                active_levels.append((price, lvl_key, style))

        active_levels.sort(key=lambda item: item[0])

        # Anti-collision algorithm for vertical annotation placement
        yshift_map = {}
        cumulative_shift = 0
        for i, (price, lvl_key, style) in enumerate(active_levels):
            if i > 0:
                prev_price = active_levels[i - 1][0]
                price_diff = price - prev_price
                # If levels are within 3 points of each other, stagger annotation upwards
                if price_diff < 3.0:
                    cumulative_shift += 15
                else:
                    cumulative_shift = 0
            yshift_map[i] = cumulative_shift

        for i, (price, lvl_key, style) in enumerate(active_levels):
            # Draw Horizontal Liquidity Line
            fig.add_shape(
                type="line",
                x0=x_min, x1=x_max,
                y0=price, y1=price,
                line=dict(color=style["color"], width=1.2, dash=style["dash"]),
                layer="below",
                row=1, col=1
            )
            # Add annotation text with anti-collision yshift & dark badge background
            fig.add_annotation(
                x=x_max, y=price,
                text=f" {style['name']}: {price:.2f} ",
                showarrow=False,
                xanchor="left", yanchor="middle",
                yshift=yshift_map[i],
                font=dict(color=style["color"], size=10, family="Inter"),
                bgcolor="rgba(19, 23, 34, 0.85)",
                bordercolor=style["color"],
                borderwidth=0.8,
                borderpad=2,
                row=1, col=1
            )

    # 4. Draw Fair Value Gaps (FVGs) - Minimalist & Low Opacity
    if show_fvg:
        fvgs = state_data.get("fvgs", [])
        for fvg in fvgs[-5:]:  # Draw up to 5 recent FVGs
            fvg_ts = fvg.get("timestamp") or fvg.get("candle_time")
            if not fvg_ts or "top" not in fvg or "bottom" not in fvg:
                continue
            
            is_bullish = "BULLISH" in fvg.get("type", "")
            # Reduced opacity (0.06 fill) so candles remain clearly visible
            fill_color = "rgba(16, 185, 129, 0.07)" if is_bullish else "rgba(239, 68, 68, 0.07)"
            border_color = "rgba(16, 185, 129, 0.4)" if is_bullish else "rgba(239, 68, 68, 0.4)"
            
            fig.add_shape(
                type="rect",
                x0=fvg_ts, x1=x_max,
                y0=fvg["bottom"], y1=fvg["top"],
                fillcolor=fill_color,
                line=dict(color=border_color, width=1, dash="dot"),
                layer="below",
                row=1, col=1
            )

    # 5. Draw Order Blocks (OBs) - Low Opacity & Behind Candlesticks
    if show_order_blocks:
        obs = state_data.get("order_blocks", [])
        for ob in obs[-3:]:
            ob_ts = ob.get("timestamp") or ob.get("candle_time")
            if not ob_ts or "top" not in ob or "bottom" not in ob:
                continue
            border_color = "rgba(59, 130, 246, 0.4)"
            fill_color = "rgba(59, 130, 246, 0.06)"
            fig.add_shape(
                type="rect",
                x0=ob_ts, x1=x_max,
                y0=ob["bottom"], y1=ob["top"],
                fillcolor=fill_color,
                line=dict(color=border_color, width=1),
                layer="below",
                row=1, col=1
            )

    # 6. Premium / Discount Equilibrium Zone (50%)
    if show_equilibrium:
        max_h = float(df["high"].max())
        min_l = float(df["low"].min())
        eq_price = min_l + 0.5 * (max_h - min_l)

        # Draw 50% Equilibrium Line
        fig.add_shape(
            type="line",
            x0=x_min, x1=x_max,
            y0=eq_price, y1=eq_price,
            line=dict(color="#6366F1", width=1, dash="dashdot"),
            layer="below",
            row=1, col=1
        )
        fig.add_annotation(
            x=x_min, y=eq_price,
            text=f"  Equilíbrio (50%): {eq_price:.2f}",
            showarrow=False,
            xanchor="left", yanchor="bottom",
            font=dict(color="#818CF8", size=10),
            bgcolor="rgba(19, 23, 34, 0.75)",
            borderpad=2,
            row=1, col=1
        )

    # 7. Active Signal / Trade Lines (Entry, SL, TP1, TP2)
    signal_result = state_data.get("signal_result", {})
    if signal_result and signal_result.get("signal_generated"):
        entry_p = signal_result["entry_price"]
        sl_p = signal_result["sl_price"]
        tp1_p = signal_result["tp1_price"]
        tp2_p = signal_result["tp2_price"]

        # Entry Line
        fig.add_shape(
            type="line", x0=x_min, x1=x_max, y0=entry_p, y1=entry_p,
            line=dict(color="#FBBF24", width=2.5), row=1, col=1
        )
        fig.add_annotation(
            x=x_min, y=entry_p, text=f"ENTRADA: {entry_p:.2f}",
            showarrow=False, xanchor="left", font=dict(color="#FBBF24", size=11, family="Inter"),
            row=1, col=1
        )

        # Stop Loss Line
        fig.add_shape(
            type="line", x0=x_min, x1=x_max, y0=sl_p, y1=sl_p,
            line=dict(color="#EF4444", width=2.5, dash="dash"), row=1, col=1
        )
        fig.add_annotation(
            x=x_min, y=sl_p, text=f"STOP LOSS (2 Ticks): {sl_p:.2f}",
            showarrow=False, xanchor="left", font=dict(color="#EF4444", size=11),
            row=1, col=1
        )

        # TP1 Line
        fig.add_shape(
            type="line", x0=x_min, x1=x_max, y0=tp1_p, y1=tp1_p,
            line=dict(color="#10B981", width=2, dash="dash"), row=1, col=1
        )
        fig.add_annotation(
            x=x_min, y=tp1_p, text=f"TP1 (1:2 R:R): {tp1_p:.2f}",
            showarrow=False, xanchor="left", font=dict(color="#10B981", size=11),
            row=1, col=1
        )

        # TP2 Line
        fig.add_shape(
            type="line", x0=x_min, x1=x_max, y0=tp2_p, y1=tp2_p,
            line=dict(color="#38BDF8", width=2, dash="dash"), row=1, col=1
        )
        fig.add_annotation(
            x=x_min, y=tp2_p, text=f"TP2 ({signal_result.get('risk_reward_tp2', '1:3.5')} R:R): {tp2_p:.2f}",
            showarrow=False, xanchor="left", font=dict(color="#38BDF8", size=11),
            row=1, col=1
        )

    # Chart Styling
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#131722",
        plot_bgcolor="#131722",
        margin=dict(l=10, r=90, t=30, b=20),
        height=620,
        showlegend=False,
        xaxis_rangeslider_visible=False,
        hovermode="x unified"
    )

    fig.update_xaxes(gridcolor="#1F2937", showgrid=True, zeroline=False)
    fig.update_yaxes(gridcolor="#1F2937", showgrid=True, zeroline=False, side="right")

    return fig
