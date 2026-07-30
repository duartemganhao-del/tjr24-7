"""
AlertEngine: Formats Signal Alerts and Checklist Items for Central Popup Display
"""

from typing import Dict, Any, List

class AlertEngine:
    def __init__(self):
        pass

    def format_alert_payload(self, signal: Dict[str, Any], timeframe: str = "5m") -> Dict[str, Any]:
        """
        Formats signal data into the visual alert structure specified by TJR guidelines.
        """
        if not signal or not signal.get("signal_generated"):
            return {"has_alert": False}

        is_buy = signal["direction"] == "BUY"
        title = "🟢 COMPRAR AGORA" if is_buy else "🔴 VENDER AGORA"
        badge_color = "#10B981" if is_buy else "#EF4444"

        checklist_items = signal.get("checklist", [])
        reasons = []
        for c in checklist_items:
            icon = "✔" if c["passed"] else "✖"
            reasons.append(f"{icon} {c['item']} (+{c['score']}%)")

        return {
            "has_alert": True,
            "title": title,
            "badge_color": badge_color,
            "direction": signal["direction"],
            "entry": f"{signal['entry_price']:.2f}",
            "sl": f"{signal['sl_price']:.2f}",
            "tp1": f"{signal['tp1_price']:.2f}",
            "tp2": f"{signal['tp2_price']:.2f}",
            "rr_tp1": signal["risk_reward_tp1"],
            "rr_tp2": signal["risk_reward_tp2"],
            "confidence": f"{signal['confidence_percentage']}%",
            "timeframe": timeframe.upper(),
            "timestamp": signal.get("timestamp", ""),
            "reasons": reasons,
            "level_swept": signal.get("level_swept", ""),
            "level_price": signal.get("level_price", 0.0),
            "contracts": signal.get("position_contracts", 1),
            "capital_at_risk": f"${signal.get('capital_at_risk', 0.0):,.2f}"
        }
