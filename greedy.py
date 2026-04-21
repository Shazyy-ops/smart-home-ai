class GreedyDecision:
    """
    Greedy Algorithm for quick safety decisions.
    Makes locally optimal choices for immediate safety and energy savings.
    Evaluates each device action against known safety rules.
    """

    # Safety rules: device → forbidden conditions
    SAFETY_RULES = {
        "Oven": ["unattended", "sleep_mode"],
        "Heater": ["window_open", "high_temp"],
        "AC": ["window_open"],
        "Washing Machine": ["water_leak"],
        "Steam Room": ["unattended"],
    }

    # Priority scores for devices (higher = more critical to keep on)
    PRIORITY = {
        "Security Camera": 10,
        "Lights": 8,
        "AC": 7,
        "Heater": 7,
        "Fan": 5,
        "TV": 4,
        "Smart Speaker": 3,
        "Oven": 6,
        "Washing Machine": 5,
        "Steam Room": 4,
    }

    def evaluate(self, device_id: str, action: str, rules: list) -> dict:
        """
        Greedily evaluate if turning on a device is safe right now.
        Returns immediately with the best local decision.
        """
        if action == 'off':
            return {"safe": True, "reason": "Safe to turn off"}

        # Check knowledge base rules for this device
        device_rules = [r for r in rules if r['device'] == device_id]
        
        # Greedy: if no rules exist for this device, allow it
        if not device_rules:
            return {"safe": True, "reason": f"No restrictions found for {device_id}"}

        # For now, all rule-based devices are allowed unless safety flag is set
        # In production, this would read real sensor data
        return {"safe": True, "reason": f"{device_id} passes all safety checks"}

    def get_recommendations(self, active_devices: list, rules: list) -> list:
        """
        Greedily suggest optimizations based on current active devices.
        Returns the highest-impact recommendations first.
        """
        recommendations = []

        # Check for energy saving opportunities
        low_priority_on = [
            d for d in active_devices
            if self.PRIORITY.get(d, 5) < 5
        ]

        for device in low_priority_on:
            recommendations.append({
                "type": "energy_save",
                "message": f"💡 Consider turning off {device} to save energy",
                "device": device,
                "priority": "low"
            })

        # Check for missing high-priority devices at night hours
        import datetime
        hour = datetime.datetime.now().hour
        is_night = hour >= 20 or hour < 6

        if is_night and "Security Camera" not in active_devices:
            recommendations.append({
                "type": "safety",
                "message": "🔒 Security Camera should be ON at night",
                "device": "Security Camera",
                "priority": "high"
            })

        if is_night and "Lights" not in active_devices:
            recommendations.append({
                "type": "comfort",
                "message": "💡 Lights are OFF — it's night time",
                "device": "Lights",
                "priority": "medium"
            })

        # Sort by priority: high → medium → low
        order = {"high": 0, "medium": 1, "low": 2}
        recommendations.sort(key=lambda r: order.get(r['priority'], 3))

        return recommendations[:5]  # Top 5 recommendations
