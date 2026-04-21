from datetime import datetime

class KnowledgeBase:
    """
    Stores user-defined habits, rules, and device action history.
    Rules follow: IF device + condition THEN action
    """

    def __init__(self):
        self.rules = [
            {"device": "AC", "condition": "temperature > 28", "action": "turn_on"},
            {"device": "Heater", "condition": "temperature < 15", "action": "turn_on"},
            {"device": "Lights", "condition": "time == night", "action": "turn_on"},
            {"device": "Fan", "condition": "temperature > 25", "action": "turn_on"},
            {"device": "Security Camera", "condition": "time == night", "action": "turn_on"},
            {"device": "TV", "condition": "user == home", "action": "turn_on"},
        ]
        self.activity_log = []

    def get_rules(self):
        return self.rules

    def add_rule(self, device: str, condition: str, action: str):
        self.rules.append({
            "device": device,
            "condition": condition,
            "action": action
        })

    def delete_rule(self, index: int):
        if 0 <= index < len(self.rules):
            self.rules.pop(index)

    def log_action(self, device: str, action: str):
        self.activity_log.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "device": device,
            "action": action
        })
        # Keep last 50 entries
        if len(self.activity_log) > 50:
            self.activity_log = self.activity_log[-50:]

    def get_log(self):
        return list(reversed(self.activity_log))
