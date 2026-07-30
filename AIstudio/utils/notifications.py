"""
Mobile Notification System (Telegram Bot API Webhook Integrator)
Sends real-time execution & risk management push alerts to Telegram mobile client.
"""

import os
import json
import urllib.request
import urllib.parse
from typing import Dict, Any, Optional
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ENABLE_TELEGRAM_NOTIFICATIONS
from utils.logger import logger

def send_telegram_alert(message: str) -> bool:
    """
    Sends a formatted push notification to Telegram mobile app via Bot API.
    Does not crash the application if token/chat_id are missing.
    """
    if not ENABLE_TELEGRAM_NOTIFICATIONS:
        logger.info("[Telegram] Notificações mobile desativadas via configuração.")
        return False

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", TELEGRAM_BOT_TOKEN)
    chat_id = os.getenv("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID)

    if not bot_token or not chat_id or bot_token == "your_telegram_bot_token":
        logger.warning("[Telegram] Credentials (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID) não configurados em .env. Alerta registrado apenas em log.")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                logger.info(f"[Telegram Alert Sent Successfully] -> Chat ID: {chat_id}")
                return True
            else:
                logger.error(f"[Telegram Alert Failed] HTTP Status: {response.status}")
                return False
    except Exception as e:
        logger.error(f"[Telegram Alert Error] Falha ao enviar notificação para o Telegram: {e}")
        return False

def notify_order_execution(direction: str, entry: float, sl: float, tp1: float, tp2: float, confidence: int = 90, asset: str = "ES") -> bool:
    """
    a) Execução de Ordem Formatted Alert:
    '🟢 [COMPRA/VENDA] Executada | Preço: X | SL: Y | TP: Z'
    """
    emoji = "🟢 [COMPRA]" if direction == "BUY" else "🔴 [VENDA]"
    msg = (
        f"{emoji} <b>Executada</b>\n"
        f"<b>Ativo:</b> S&P 500 ({asset})\n"
        f"<b>Preço de Entrada:</b> {entry:.2f}\n"
        f"<b>Stop Loss (SL):</b> {sl:.2f}\n"
        f"<b>Take Profit 1 (TP1):</b> {tp1:.2f}\n"
        f"<b>Take Profit 2 (TP2):</b> {tp2:.2f}\n"
        f"<b>Grau de Confiança:</b> {confidence}%\n"
        f"<b>Status:</b> Ordem Legítima Executada em Janela Permitida"
    )
    return send_telegram_alert(msg)

def notify_spread_aborted(current_spread: float, max_allowed: float, direction: str, entry: float, asset: str = "ES") -> bool:
    """
    b) Alerta de Spread Abusivo:
    '⚠️ Setup SMC detetado, mas entrada abortada por spread excessivo (Spread atual: X)'
    """
    msg = (
        f"⚠️ <b>Setup SMC detetado, mas entrada abortada por spread excessivo</b>\n\n"
        f"<b>Direção:</b> {direction} em {entry:.2f} ({asset})\n"
        f"<b>Spread Atual:</b> {current_spread:.2f} pts\n"
        f"<b>Limite Máximo Permitido:</b> {max_allowed:.2f} pts\n"
        f"<b>Ação:</b> Ordem ABORTADA para proteger o rácio Risco/Retorno."
    )
    return send_telegram_alert(msg)

def notify_trade_closed(ticket_id: str, direction: str, exit_price: float, pnl: float, reason: str) -> bool:
    """
    Notifies when an open trade reaches TP, SL or Hard Close.
    """
    icon = "🎯 [TP ATINGIDO]" if pnl > 0 else "🛑 [SL ATINGIDO]"
    msg = (
        f"{icon}\n"
        f"<b>Ticket:</b> {ticket_id} ({direction})\n"
        f"<b>Preço de Saída:</b> {exit_price:.2f}\n"
        f"<b>Resultado Financeiro:</b> ${pnl:+,.2f}\n"
        f"<b>Motivo:</b> {reason}"
    )
    return send_telegram_alert(msg)
