from flask import Flask, render_template, jsonify, request
from knowledge_base import KnowledgeBase
from csp import CSPController
from greedy import GreedyDecision
from bfs_network import BFSNetwork
import json

app = Flask(__name__)

# Initialize all AI modules
kb = KnowledgeBase()
csp = CSPController()
greedy = GreedyDecision()
bfs = BFSNetwork()

@app.route('/')
def index():
    return render_template('index.html')

# ─── Device Control ───────────────────────────────────────────────────────────

@app.route('/api/devices', methods=['GET'])
def get_devices():
    return jsonify(bfs.get_all_devices())

@app.route('/api/toggle_device', methods=['POST'])
def toggle_device():
    data = request.json
    device_id = data.get('device_id')
    action = data.get('action')  # 'on' or 'off'

    # Step 1: Run CSP check
    csp_result = csp.check_constraints(device_id, action, bfs.get_active_devices())
    if not csp_result['allowed']:
        return jsonify({
            'success': False,
            'message': csp_result['reason'],
            'conflict': csp_result.get('conflict_device')
        })

    # Step 2: Greedy safety check
    greedy_result = greedy.evaluate(device_id, action, kb.get_rules())
    if not greedy_result['safe']:
        return jsonify({
            'success': False,
            'message': greedy_result['reason']
        })

    # Step 3: Apply action
    bfs.set_device_state(device_id, action == 'on')
    kb.log_action(device_id, action)

    return jsonify({
        'success': True,
        'message': f"{device_id} turned {action} successfully",
        'devices': bfs.get_all_devices()
    })

# ─── BFS Network ──────────────────────────────────────────────────────────────

@app.route('/api/network', methods=['GET'])
def get_network():
    graph = bfs.get_graph()
    return jsonify(graph)

@app.route('/api/bfs_path', methods=['POST'])
def bfs_path():
    data = request.json
    start = data.get('start')
    end = data.get('end')
    path = bfs.find_path(start, end)
    return jsonify({'path': path})

# ─── Knowledge Base ───────────────────────────────────────────────────────────

@app.route('/api/rules', methods=['GET'])
def get_rules():
    return jsonify(kb.get_rules())

@app.route('/api/add_rule', methods=['POST'])
def add_rule():
    data = request.json
    kb.add_rule(data['device'], data['condition'], data['action'])
    return jsonify({'success': True, 'rules': kb.get_rules()})

@app.route('/api/delete_rule', methods=['POST'])
def delete_rule():
    data = request.json
    kb.delete_rule(data['index'])
    return jsonify({'success': True, 'rules': kb.get_rules()})

@app.route('/api/activity_log', methods=['GET'])
def activity_log():
    return jsonify(kb.get_log())

# ─── CSP Status ───────────────────────────────────────────────────────────────

@app.route('/api/csp_status', methods=['GET'])
def csp_status():
    active = bfs.get_active_devices()
    conflicts = csp.detect_all_conflicts(active)
    return jsonify({'conflicts': conflicts, 'active_devices': active})

# ─── Greedy Recommendations ───────────────────────────────────────────────────

@app.route('/api/recommendations', methods=['GET'])
def recommendations():
    active = bfs.get_active_devices()
    recs = greedy.get_recommendations(active, kb.get_rules())
    return jsonify({'recommendations': recs})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
