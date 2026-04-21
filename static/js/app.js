// ── NEXUS Smart Home AI — Frontend Controller ──

let devices = [];
let networkData = { nodes: [], edges: [] };
let bfsPathHighlight = [];

// ── CLOCK ────────────────────────────────────────────────────────────────────
function updateClock() {
  document.getElementById("clock").textContent = new Date().toLocaleTimeString(
    "en-US",
    { hour12: false },
  );
}
setInterval(updateClock, 1000);
updateClock();

// ── API HELPERS ───────────────────────────────────────────────────────────────
async function api(endpoint, method = "GET", body = null) {
  const opts = {
    method,
    headers: { "Content-Type": "application/json" },
  };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(endpoint, opts);
  return res.json();
}

// ── TOAST NOTIFICATIONS ───────────────────────────────────────────────────────
function showToast(message, type = "info") {
  const container = document.getElementById("toast-container");
  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

// ── DEVICES ───────────────────────────────────────────────────────────────────
async function loadDevices() {
  devices = await api("/api/devices");
  renderDevices();
  updateHeader();
  populateBFSSelects();
}

function renderDevices() {
  const container = document.getElementById("devices-container");
  container.innerHTML = "";

  devices.forEach((d) => {
    const card = document.createElement("div");
    card.className = `device-card ${d.state ? "on" : "off"}`;
    card.onclick = () => toggleDevice(d.id, d.state);
    card.innerHTML = `
      <div class="device-status">${d.state ? "ON" : "OFF"}</div>
      <div class="device-icon">${d.icon}</div>
      <div class="device-name">${d.id}</div>
      <div class="device-room">${d.room}</div>
    `;
    container.appendChild(card);
  });

  document.getElementById("device-count-badge").textContent = devices.length;
}

async function toggleDevice(deviceId, currentState) {
  const action = currentState ? "off" : "on";
  const result = await api("/api/toggle_device", "POST", {
    device_id: deviceId,
    action: action,
  });

  if (result.success) {
    devices = result.devices;
    renderDevices();
    updateHeader();
    showToast(result.message, "success");
    loadLog();
    loadCSP();
    loadRecommendations();
    renderNetwork(); // refresh D3
  } else {
    showToast(result.message, "error");
  }
}

// ── HEADER STATS ─────────────────────────────────────────────────────────────
function updateHeader() {
  const active = devices.filter((d) => d.state).length;
  document.getElementById("active-count").textContent = active;

  // Rough power calc (matches Python values)
  const POWER = {
    AC: 1500,
    Heater: 1200,
    Fan: 75,
    Lights: 60,
    TV: 150,
    Oven: 800,
    "Security Camera": 15,
    "Washing Machine": 500,
    "Steam Room": 900,
    "Smart Speaker": 20,
    Hub: 10,
  };
  const totalW = devices
    .filter((d) => d.state)
    .reduce((s, d) => s + (POWER[d.id] || 100), 0);
  document.getElementById("power-usage").textContent = totalW + "W";
}

// ── CSP STATUS ────────────────────────────────────────────────────────────────
async function loadCSP() {
  const data = await api("/api/csp_status");
  const container = document.getElementById("csp-content");
  document.getElementById("conflict-count").textContent = data.conflicts.length;

  if (data.conflicts.length === 0) {
    container.innerHTML =
      '<div class="csp-ok">✓ All constraints satisfied</div>';
  } else {
    container.innerHTML = data.conflicts
      .map(
        (c) => `
      <div class="csp-conflict">⚠ ${c.device1} ↔ ${c.device2}<br>
      <small>${c.message}</small></div>
    `,
      )
      .join("");
  }
}

// ── RECOMMENDATIONS ───────────────────────────────────────────────────────────
async function loadRecommendations() {
  const data = await api("/api/recommendations");
  const container = document.getElementById("recommendations-content");

  if (data.recommendations.length === 0) {
    container.innerHTML =
      '<div class="loading-text">✓ System running optimally</div>';
    return;
  }

  container.innerHTML = data.recommendations
    .map(
      (r) => `
    <div class="rec-item rec-${r.priority}">${r.message}</div>
  `,
    )
    .join("");
}

// ── ACTIVITY LOG ──────────────────────────────────────────────────────────────
async function loadLog() {
  const logs = await api("/api/activity_log");
  const container = document.getElementById("log-content");

  if (logs.length === 0) {
    container.innerHTML = '<div class="log-empty">No activity yet</div>';
    return;
  }

  container.innerHTML = logs
    .slice(0, 20)
    .map(
      (entry) => `
    <div class="log-entry">
      <span class="log-time">${entry.timestamp}</span>
      <span class="log-device">${entry.device}</span>
      <span class="log-action-${entry.action}">${entry.action.toUpperCase()}</span>
    </div>
  `,
    )
    .join("");
}

function clearLog() {
  document.getElementById("log-content").innerHTML =
    '<div class="log-empty">Log cleared</div>';
  showToast("Activity log cleared", "info");
}

// ── KNOWLEDGE BASE MODAL ──────────────────────────────────────────────────────
function openKBModal() {
  document.getElementById("kb-overlay").classList.add("open");
  document.getElementById("kb-modal").classList.add("open");
  loadRules();
}
function closeKBModal() {
  document.getElementById("kb-overlay").classList.remove("open");
  document.getElementById("kb-modal").classList.remove("open");
}

async function loadRules() {
  const rules = await api("/api/rules");
  const container = document.getElementById("kb-rules-list");
  container.innerHTML = rules
    .map(
      (r, i) => `
    <div class="kb-rule-row">
      <span class="kb-rule-device">IF ${r.device}</span>
      <span class="kb-rule-cond">${r.condition}</span>
      <span class="kb-rule-action">→ ${r.action}</span>
      <button class="kb-del-btn" onclick="deleteRule(${i})">✕</button>
    </div>
  `,
    )
    .join("");
}

async function addRule() {
  const device = document.getElementById("kb-device").value.trim();
  const condition = document.getElementById("kb-condition").value.trim();
  const action = document.getElementById("kb-action").value.trim();

  if (!device || !condition || !action) {
    showToast("Fill all rule fields!", "error");
    return;
  }
  await api("/api/add_rule", "POST", { device, condition, action });
  document.getElementById("kb-device").value = "";
  document.getElementById("kb-condition").value = "";
  document.getElementById("kb-action").value = "";
  loadRules();
  showToast(`Rule added for ${device}`, "success");
}

async function deleteRule(index) {
  await api("/api/delete_rule", "POST", { index });
  loadRules();
  showToast("Rule deleted", "info");
}

// ── BFS PATH ─────────────────────────────────────────────────────────────────
function populateBFSSelects() {
  const startSel = document.getElementById("bfs-start");
  const endSel = document.getElementById("bfs-end");
  const names = devices.map((d) => d.id);

  [startSel, endSel].forEach((sel, idx) => {
    sel.innerHTML = names
      .map((n) => `<option value="${n}">${n}</option>`)
      .join("");
    sel.value = names[idx]; // default different values
  });
  if (names.length > 1) endSel.value = names[names.length - 1];
}

async function findBFSPath() {
  const start = document.getElementById("bfs-start").value;
  const end = document.getElementById("bfs-end").value;

  if (start === end) {
    showToast("Select different source & target!", "error");
    return;
  }
  const data = await api("/api/bfs_path", "POST", { start, end });
  bfsPathHighlight = data.path;

  const display = document.getElementById("bfs-path-display");
  if (data.path.length === 0) {
    display.innerHTML =
      '<div class="bfs-path-box" style="color:var(--red)">No path found</div>';
  } else {
    display.innerHTML = `<div class="bfs-path-box">PATH: ${data.path.join(" → ")}</div>`;
  }
  renderNetwork(); // re-render with highlighted path
}

// ── D3 NETWORK GRAPH ─────────────────────────────────────────────────────────
async function loadNetwork() {
  networkData = await api("/api/network");
  renderNetwork();
}

function renderNetwork() {
  const svgEl = document.getElementById("network-svg");
  if (!svgEl || !networkData.nodes) return;

  const W = svgEl.clientWidth || svgEl.parentElement.clientWidth || 600;
  const H = svgEl.clientHeight || svgEl.parentElement.clientHeight || 400;

  // Clear previous
  d3.select("#network-svg").selectAll("*").remove();

  const svg = d3.select("#network-svg").attr("width", W).attr("height", H);

  // Merge live device states into network nodes
  const nodeMap = {};
  devices.forEach((d) => (nodeMap[d.id] = d));

  const nodes = networkData.nodes.map((n) => ({
    ...n,
    state: nodeMap[n.id] ? nodeMap[n.id].state : false,
    icon: nodeMap[n.id] ? nodeMap[n.id].icon : "◦",
  }));

  const links = networkData.edges.map((e) => ({ ...e }));

  // Build path edge set for highlighting
  const pathEdges = new Set();
  if (bfsPathHighlight.length > 1) {
    for (let i = 0; i < bfsPathHighlight.length - 1; i++) {
      pathEdges.add(`${bfsPathHighlight[i]}-${bfsPathHighlight[i + 1]}`);
      pathEdges.add(`${bfsPathHighlight[i + 1]}-${bfsPathHighlight[i]}`);
    }
  }

  // Force simulation
  const simulation = d3
    .forceSimulation(nodes)
    .force(
      "link",
      d3
        .forceLink(links)
        .id((d) => d.id)
        .distance(80)
        .strength(0.5),
    )
    .force("charge", d3.forceManyBody().strength(-180))
    .force("center", d3.forceCenter(W / 2, H / 2))
    .force("collision", d3.forceCollide(35));

  // Defs: glow filter
  const defs = svg.append("defs");
  ["green", "cyan", "red"].forEach((c) => {
    const f = defs.append("filter").attr("id", `glow-${c}`);
    f.append("feGaussianBlur")
      .attr("stdDeviation", "4")
      .attr("result", "coloredBlur");
    const m = f.append("feMerge");
    m.append("feMergeNode").attr("in", "coloredBlur");
    m.append("feMergeNode").attr("in", "SourceGraphic");
  });

  // Edges
  const link = svg
    .append("g")
    .selectAll("line")
    .data(links)
    .enter()
    .append("line")
    .attr("class", (d) => {
      const key1 = `${d.source.id || d.source}-${d.target.id || d.target}`;
      return "link-line" + (pathEdges.has(key1) ? " path" : "");
    });

  // Nodes group
  const node = svg
    .append("g")
    .selectAll("g")
    .data(nodes)
    .enter()
    .append("g")
    .call(
      d3
        .drag()
        .on("start", (event, d) => {
          if (!event.active) simulation.alphaTarget(0.3).restart();
          d.fx = d.x;
          d.fy = d.y;
        })
        .on("drag", (event, d) => {
          d.fx = event.x;
          d.fy = event.y;
        })
        .on("end", (event, d) => {
          if (!event.active) simulation.alphaTarget(0);
          d.fx = null;
          d.fy = null;
        }),
    );

  // Node circles
  node
    .append("circle")
    .attr("class", "node-circle")
    .attr("r", (d) => (d.id === "Hub" ? 20 : 16))
    .attr("fill", (d) =>
      d.state ? "rgba(0,255,159,0.15)" : "rgba(5,20,35,0.9)",
    )
    .attr("stroke", (d) => (d.state ? "#00ff9f" : "#0e3a5a"))
    .attr("filter", (d) => (d.state ? "url(#glow-green)" : null))
    .on("click", (event, d) => toggleDevice(d.id, d.state));

  // Node icons (emoji as text)
  node
    .append("text")
    .attr("text-anchor", "middle")
    .attr("dy", "0.35em")
    .attr("font-size", (d) => (d.id === "Hub" ? "14px" : "12px"))
    .text((d) => d.icon);

  // Node labels
  node
    .append("text")
    .attr("class", "node-label")
    .attr("text-anchor", "middle")
    .attr("dy", "2.4em")
    .text((d) => d.id);

  // Tick
  simulation.on("tick", () => {
    link
      .attr("x1", (d) => d.source.x)
      .attr("y1", (d) => d.source.y)
      .attr("x2", (d) => d.target.x)
      .attr("y2", (d) => d.target.y)
      .attr("class", (d) => {
        const key = `${d.source.id}-${d.target.id}`;
        return "link-line" + (pathEdges.has(key) ? " path" : "");
      });

    node.attr("transform", (d) => `translate(${d.x},${d.y})`);
  });
}

// ── INIT ──────────────────────────────────────────────────────────────────────
async function init() {
  await loadDevices();
  await loadNetwork();
  await loadCSP();
  await loadRecommendations();
  await loadLog();
}

// Auto-refresh every 10 seconds
setInterval(async () => {
  await loadCSP();
  await loadRecommendations();
}, 10000);

window.addEventListener("resize", () => renderNetwork());
window.addEventListener("load", init);
