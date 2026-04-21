class CSPController:
    """
    Constraint Satisfaction Problem (CSP) Controller.
    Enforces rules so conflicting devices cannot run simultaneously.
    """

    # Conflict pairs: these devices CANNOT be ON at the same time
    CONFLICT_PAIRS = [
        ("AC", "Heater"),
        ("Fan", "Heater"),
        ("AC", "Fan"),          # Optional: AC + Fan may waste energy
        ("Oven", "AC"),         # Oven heat vs AC cooling
        ("Steam Room", "AC"),
    ]

    # Device power limits (Watts) - total home limit
    POWER_LIMIT = 3000

    DEVICE_POWER = {
        "AC": 1500,
        "Heater": 1200,
        "Fan": 75,
        "Lights": 60,
        "TV": 150,
        "Oven": 800,
        "Security Camera": 15,
        "Washing Machine": 500,
        "Steam Room": 900,
        "Smart Speaker": 20,
    }

    def check_constraints(self, device_id: str, action: str, active_devices: list) -> dict:
        """Check if turning a device on/off violates any constraint."""

        if action == 'off':
            return {"allowed": True, "reason": "Turning off is always safe"}

        # 1. Check conflict pairs
        for pair in self.CONFLICT_PAIRS:
            if device_id in pair:
                other = pair[0] if pair[1] == device_id else pair[1]
                if other in active_devices:
                    return {
                        "allowed": False,
                        "reason": f"⚠️ Conflict: {device_id} and {other} cannot run simultaneously!",
                        "conflict_device": other
                    }

        # 2. Check power budget
        current_load = sum(
            self.DEVICE_POWER.get(d, 100) for d in active_devices
        )
        new_load = self.DEVICE_POWER.get(device_id, 100)

        if current_load + new_load > self.POWER_LIMIT:
            return {
                "allowed": False,
                "reason": f"⚡ Power limit exceeded! Current: {current_load}W + {device_id}: {new_load}W > {self.POWER_LIMIT}W",
                "conflict_device": None
            }

        return {"allowed": True, "reason": "All constraints satisfied"}

    def detect_all_conflicts(self, active_devices: list) -> list:
        """Detect any existing conflicts among currently active devices."""
        conflicts = []
        for pair in self.CONFLICT_PAIRS:
            if pair[0] in active_devices and pair[1] in active_devices:
                conflicts.append({
                    "device1": pair[0],
                    "device2": pair[1],
                    "message": f"{pair[0]} and {pair[1]} are both ON — conflict detected!"
                })
        return conflicts

    def get_power_usage(self, active_devices: list) -> dict:
        total = sum(self.DEVICE_POWER.get(d, 100) for d in active_devices)
        breakdown = {d: self.DEVICE_POWER.get(d, 100) for d in active_devices}
        return {"total": total, "limit": self.POWER_LIMIT, "breakdown": breakdown}
