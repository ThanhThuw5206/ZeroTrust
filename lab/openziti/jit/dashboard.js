"use strict";

const grant = document.querySelector("#grant");
const revoke = document.querySelector("#revoke");
const error = document.querySelector("#error");
const status = document.querySelector("#status");
let token;
let busy = false;
let state = null;
let polling = false;

const labels = {
  active: "Controller đã cấp Dial",
  inactive: "Không có policy JIT",
  revoking: "Đang chờ Controller xác nhận thu hồi"
};

function list(id, rows, empty) {
  const root = document.querySelector(id);
  root.replaceChildren();
  if (rows.length === 0) {
    const item = document.createElement("li");
    item.textContent = empty;
    root.append(item);
  }
  for (const [timestamp, description] of rows) {
    const item = document.createElement("li");
    const time = document.createElement("time");
    time.dateTime = timestamp;
    time.textContent = new Date(timestamp).toLocaleTimeString("vi-VN");
    item.append(time, document.createTextNode(description));
    root.append(item);
  }
}

function render(data) {
  token = data.token;
  state = data.state;
  const opsReady = state === "active" && data.grantId && data.probes.some(x =>
    x.identity === "Alice" && x.service === "ops" && x.grantId === data.grantId &&
    x.code === 200 && x.exitCode === 0
  );
  const value = state === "active"
    ? (opsReady ? "Ops sẵn sàng · HTTP 200" : "Đã cấp Dial · Đang chờ Ops sẵn sàng")
    : labels[state];
  if (status.textContent !== value) status.textContent = value;
  document.querySelector("#clock").textContent = state === "inactive"
    ? "—" : `00:${String(data.remaining).padStart(2, "0")}`.replace("00:60", "01:00");
  document.querySelector("#alice-ops").textContent = {
    active: "Có Dial tạm thời", inactive: "Không có Dial", revoking: "Chưa xác nhận thu hồi"
  }[state];
  list("#events", data.events.map(x => [x.time, x.message]), "Chưa nhận sự kiện.");
  list("#probes", data.probes.map(x => [
    x.time,
    `${x.identity} · ${x.service === "ops" ? "Ops" : "Portal"} · ` +
    (x.code ? `HTTP ${x.code}` : `Không có HTTP (curl ${x.exitCode})`)
  ]), "Chưa nhận phép thử.");
  buttons();
}

function buttons() {
  grant.disabled = busy || state !== "inactive";
  revoke.disabled = busy || !["active", "revoking"].includes(state);
}

function showError(message) {
  error.textContent = message;
  error.hidden = !message;
}

async function refresh() {
  if (polling) return;
  polling = true;
  try {
    const response = await fetch("/api/state", { cache: "no-store" });
    if (!response.ok) throw new Error("Không đọc được trạng thái dashboard.");
    render(await response.json());
  } catch {
    state = null;
    status.textContent = "Mất kết nối dashboard";
    document.querySelector("#clock").textContent = "—";
    document.querySelector("#alice-ops").textContent = "Chưa rõ";
    buttons();
  } finally {
    polling = false;
  }
}

async function change(action) {
  busy = true;
  buttons();
  showError("");
  try {
    const response = await fetch(`/api/${action}`, {
      method: "POST", headers: { "X-Demo-Token": token }
    });
    const result = await response.json();
    if (!response.ok) showError(result.error);
  } catch {
    showError("Không gửi được yêu cầu. Kiểm tra SSH tunnel và dashboard.");
  } finally {
    busy = false;
    await refresh();
    buttons();
  }
}

grant.onclick = () => change("grant");
revoke.onclick = () => change("revoke");
refresh();
setInterval(refresh, 1000);
