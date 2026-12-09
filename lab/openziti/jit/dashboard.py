"""Local operator dashboard for one fixed OpenZiti lab grant."""

import argparse
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import secrets
import signal
import subprocess
import threading
import time


PORT = 8787
HOST = f"127.0.0.1:{PORT}"
POLICY = "ops-jit-demo-alice"
IDENTITY = "alice-lab"
SERVICE = "ops-zt"
LEASE_SECONDS = 60
ASSETS = Path(__file__).resolve().parent
LAB = ASSETS.parent
LOCK = LAB.parents[1] / ".runtime" / "jit.lock"


class ControllerError(RuntimeError):
    pass


class Controller:
    def cli(self, *args):
        command = [
            "docker", "compose", "--project-directory", str(LAB),
            "--env-file", str(LAB / ".env"), "-f", str(LAB / "compose.yml"),
            "exec", "-T", os.environ.get("ZITI_COMPOSE_SERVICE", "quickstart"),
            "ziti", "edge", *args,
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=12)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise ControllerError("Không kết nối được OpenZiti CLI.") from exc
        if result.returncode:
            raise ControllerError(f"OpenZiti CLI trả lỗi khi thực hiện {args[0]} {args[1]}.")
        return result.stdout

    def policy_id(self):
        output = self.cli("list", "service-policies", f'name = "{POLICY}"', "--output-json")
        try:
            rows = json.loads(output)["data"]
            if not isinstance(rows, list) or len(rows) > 1:
                raise ValueError
            if not rows:
                return None
            row = rows[0]
            if row["name"] != POLICY or not isinstance(row["id"], str) or not row["id"]:
                raise ValueError
            return row["id"]
        except (ValueError, KeyError, TypeError) as exc:
            raise ControllerError("Không đọc được kết quả tìm chính sách JIT.") from exc

    def grant(self):
        self.cli(
            "create", "service-policy", POLICY, "Dial",
            "--identity-roles", f"@{IDENTITY}", "--service-roles", f"@{SERVICE}",
        )
        policy_id = self.policy_id()
        if policy_id is None:
            raise ControllerError("Controller chưa xác nhận chính sách JIT.")
        return policy_id

    def revoke(self):
        policy_id = self.policy_id()
        if policy_id is not None:
            self.cli("delete", "service-policy", policy_id)
            if self.policy_id() is not None:
                raise ControllerError("Controller chưa xác nhận thu hồi.")


class Lease:
    def __init__(self, controller, clock=time.monotonic):
        self.controller = controller
        self.clock = clock
        self.lock = threading.Lock()
        self.token = secrets.token_urlsafe(32)
        self.events = deque(maxlen=30)
        self.probes = {}
        self.state = "inactive"
        self.grant_id = None
        self.ops_confirmed = False
        self.closing = False
        self.deadline = 0
        self.next_retry = 0
        self.reason = ""
        self.controller.revoke()
        self.record("ready", "Controller xác nhận không còn policy JIT cũ.")

    def record(self, kind, message):
        event = {
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "kind": kind,
            "message": message,
        }
        self.events.appendleft(event)
        print(json.dumps(event, ensure_ascii=False), flush=True)

    def grant(self):
        with self.lock:
            if self.closing or self.state != "inactive":
                return False
            self.record("approved", "Người vận hành duyệt quyền Ops cho Alice.")
            try:
                self.grant_id = self.controller.grant()
            except ControllerError:
                self.begin_revoke("Dọn policy sau khi cấp quyền chưa được xác nhận.")
                self.expire_if_due()
                raise
            self.deadline = self.clock() + LEASE_SECONDS
            self.ops_confirmed = False
            self.state = "active"
            self.record("granted", "Controller xác nhận policy Dial của Alice trong 60 giây.")
            return True

    def begin_revoke(self, reason):
        self.state = "revoking"
        self.reason = reason
        self.next_retry = self.clock()
        self.record("revoking", reason)

    def expire_if_due(self):
        """Called under the lease lock."""
        now = self.clock()
        if self.state == "active" and now >= self.deadline:
            self.begin_revoke("Đã hết 60 giây. Đang gỡ policy trên Controller.")
        if self.state != "revoking" or now < self.next_retry:
            return
        try:
            self.controller.revoke()
        except ControllerError as exc:
            self.record("retry", f"{exc} Sẽ thử thu hồi lại.")
            self.next_retry = self.clock() + 3
        else:
            self.state = "inactive"
            self.grant_id = None
            self.deadline = 0
            self.record("revoked", "Controller xác nhận policy JIT đã bị gỡ.")

    def revoke_now(self, reason, closing=False):
        with self.lock:
            self.closing |= closing
            if self.state == "inactive":
                return True
            self.begin_revoke(reason)
            self.expire_if_due()
            return self.state == "inactive"

    def tick(self, stop):
        while not stop.wait(0.25):
            with self.lock:
                self.expire_if_due()

    def snapshot(self):
        with self.lock:
            remaining = max(0, math.ceil(self.deadline - self.clock()))
            return {
                "token": self.token, "state": self.state, "grantId": self.grant_id,
                "leaseSeconds": LEASE_SECONDS,
                "remaining": remaining,
                "opsConfirmed": self.state == "active" and remaining > 0 and self.ops_confirmed,
                "events": list(self.events), "probes": list(self.probes.values()),
            }

    def observe(self, data):
        identity, service = data.get("identity"), data.get("service")
        code, exit_code = data.get("code"), data.get("exitCode")
        grant_id = data.get("grantId")
        if identity not in ("Alice", "Bob") or service not in ("portal", "ops"):
            raise ValueError
        if type(code) is not int or (code != 0 and not 100 <= code <= 599):
            raise ValueError
        if type(exit_code) is not int or not 0 <= exit_code <= 255:
            raise ValueError
        if grant_id is not None and (not isinstance(grant_id, str) or not 0 < len(grant_id) <= 128):
            raise ValueError
        with self.lock:
            if (self.state == "active" and self.clock() < self.deadline
                    and grant_id == self.grant_id and identity == "Alice"
                    and service == "ops" and code == 200 and exit_code == 0):
                self.ops_confirmed = True
            self.probes[(identity, service)] = {
                "identity": identity, "service": service, "code": code, "exitCode": exit_code,
                "grantId": grant_id,
                "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }


def handler_for(lease):
    class Handler(BaseHTTPRequestHandler):
        timeout = 10

        def reply(self, status, content, media_type="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", media_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(content)

        def json_reply(self, status, value):
            self.reply(status, json.dumps(value, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def valid_host(self):
            if self.headers.get("Host") == HOST:
                return True
            self.json_reply(403, {"error": f"Mở dashboard tại http://{HOST}."})
            return False

        def do_GET(self):
            if not self.valid_host():
                return
            if self.path == "/api/state":
                self.json_reply(200, lease.snapshot())
                return
            assets = {
                "/": ("index.html", "text/html; charset=utf-8"),
                "/dashboard.js": ("dashboard.js", "text/javascript; charset=utf-8"),
                "/dashboard.css": ("dashboard.css", "text/css; charset=utf-8"),
            }
            if self.path not in assets:
                self.json_reply(404, {"error": "Không tìm thấy."})
                return
            name, media_type = assets[self.path]
            self.reply(200, (ASSETS / name).read_bytes(), media_type)

        def do_POST(self):
            if not self.valid_host():
                return
            origin = self.headers.get("Origin")
            supplied = self.headers.get("X-Demo-Token", "")
            if origin not in (None, f"http://{HOST}") or not secrets.compare_digest(supplied.encode(), lease.token.encode()):
                self.json_reply(403, {"error": "Yêu cầu không đến từ dashboard cục bộ."})
                return
            try:
                if self.path == "/api/grant":
                    success = lease.grant()
                elif self.path == "/api/revoke":
                    success = lease.revoke_now("Người vận hành yêu cầu thu hồi.")
                elif self.path == "/api/observe":
                    length = int(self.headers.get("Content-Length", 0))
                    if not 0 < length <= 512:
                        raise ValueError
                    data = json.loads(self.rfile.read(length))
                    if not isinstance(data, dict):
                        raise ValueError
                    lease.observe(data)
                    success = True
                else:
                    self.json_reply(404, {"error": "Không tìm thấy."})
                    return
            except ValueError:
                self.json_reply(400, {"error": "Dữ liệu quan sát không hợp lệ."})
                return
            except ControllerError as exc:
                self.json_reply(503, {"error": str(exc)})
                return
            status = 200 if success else 409
            self.json_reply(status, {"ok": success, "error": None if success else "Policy đang hoạt động hoặc đang chờ thu hồi."})

        def log_message(self, format, *args):
            pass  # Keep operator output focused on policy events.

    return Handler


def main():
    import fcntl  # The operator process runs on the Linux VM.

    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("serve", "revoke"))
    args = parser.parse_args()
    LOCK.parent.mkdir(mode=0o700, exist_ok=True)
    with LOCK.open("a") as lock_file:
        try:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            controller = Controller()
            if args.action == "revoke":
                controller.revoke()
                print("Đã xác nhận không còn policy JIT.", flush=True)
                return
            lease = Lease(controller)
            stop = threading.Event()
            worker = threading.Thread(target=lease.tick, args=(stop,), daemon=True)
            signal.signal(signal.SIGTERM, signal.default_int_handler)
            with ThreadingHTTPServer(("127.0.0.1", PORT), handler_for(lease)) as server:
                print(f"Dashboard: http://{HOST}", flush=True)
                worker.start()
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    pass
                finally:
                    stop.set()
                    worker.join()
                    if not lease.revoke_now("Dashboard đang dừng.", closing=True):
                        raise ControllerError("Chưa xác nhận thu hồi. Chạy jit.sh revoke khi Controller hoạt động.")
        except BlockingIOError as exc:
            raise SystemExit("Dashboard đang chạy. Dùng nút thu hồi tại dashboard.") from exc
        except ControllerError as exc:
            raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
