from collections import deque

class BFSNetwork:
    """
    BFS-based device network.
    Models devices as nodes and connections as edges (e.g., same room or same circuit).
    BFS is used to find shortest communication/dependency path between devices.
    """

    def __init__(self):
        # Define all smart home devices
        self.devices = {
            "Hub":              {"room": "Central",  "type": "hub",      "state": True,  "icon": "🏠"},
            "AC":               {"room": "Living",   "type": "climate",  "state": False, "icon": "❄️"},
            "Heater":           {"room": "Bedroom",  "type": "climate",  "state": False, "icon": "🔥"},
            "Fan":              {"room": "Living",   "type": "climate",  "state": False, "icon": "🌀"},
            "Lights":           {"room": "Living",   "type": "light",    "state": True,  "icon": "💡"},
            "TV":               {"room": "Living",   "type": "media",    "state": False, "icon": "📺"},
            "Security Camera":  {"room": "Entry",    "type": "security", "state": True,  "icon": "📷"},
            "Smart Speaker":    {"room": "Kitchen",  "type": "media",    "state": False, "icon": "🔊"},
            "Oven":             {"room": "Kitchen",  "type": "appliance","state": False, "icon": "🍳"},
            "Washing Machine":  {"room": "Laundry",  "type": "appliance","state": False, "icon": "🌊"},
        }

        # Adjacency list — which devices are connected/networked together
        self.graph = {
            "Hub":             ["AC", "Heater", "Fan", "Lights", "TV", "Security Camera", "Smart Speaker", "Oven", "Washing Machine"],
            "AC":              ["Hub", "Fan", "Lights"],
            "Heater":          ["Hub", "Lights"],
            "Fan":             ["Hub", "AC"],
            "Lights":          ["Hub", "TV", "Security Camera"],
            "TV":              ["Hub", "Lights", "Smart Speaker"],
            "Security Camera": ["Hub", "Lights"],
            "Smart Speaker":   ["Hub", "TV", "Oven"],
            "Oven":            ["Hub", "Smart Speaker"],
            "Washing Machine": ["Hub"],
        }

    def get_all_devices(self):
        result = []
        for name, info in self.devices.items():
            result.append({
                "id": name,
                "room": info["room"],
                "type": info["type"],
                "state": info["state"],
                "icon": info["icon"]
            })
        return result

    def get_active_devices(self) -> list:
        return [name for name, info in self.devices.items() if info["state"]]

    def set_device_state(self, device_id: str, state: bool):
        if device_id in self.devices:
            self.devices[device_id]["state"] = state

    def get_graph(self):
        """Return graph as nodes + edges for D3.js visualization."""
        nodes = []
        edges = []
        seen_edges = set()

        for name, info in self.devices.items():
            nodes.append({
                "id": name,
                "room": info["room"],
                "type": info["type"],
                "state": info["state"],
                "icon": info["icon"]
            })

        for node, neighbors in self.graph.items():
            for neighbor in neighbors:
                edge_key = tuple(sorted([node, neighbor]))
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    edges.append({"source": node, "target": neighbor})

        return {"nodes": nodes, "edges": edges}

    def find_path(self, start: str, end: str) -> list:
        """BFS to find shortest path between two devices."""
        if start not in self.graph or end not in self.graph:
            return []

        visited = set()
        queue = deque([[start]])

        while queue:
            path = queue.popleft()
            node = path[-1]

            if node == end:
                return path

            if node not in visited:
                visited.add(node)
                for neighbor in self.graph.get(node, []):
                    if neighbor not in visited:
                        queue.append(path + [neighbor])

        return []  # No path found
