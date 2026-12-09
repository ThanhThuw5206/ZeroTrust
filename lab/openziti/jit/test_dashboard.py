import json
import signal
import sys
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from unittest.mock import Mock, patch

from dashboard import Controller, ControllerError, HOST, Lease, handler_for, main


class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.now = 1000
        self.controller = Mock(spec=Controller)
        self.controller.grant.return_value = "p1"
        self.lease = Lease(self.controller, lambda: self.now)
        self.controller.revoke.assert_called_once()
        self.controller.reset_mock()

    def test_expiry_retries_until_controller_confirms(self):
        self.assertTrue(self.lease.grant())
        self.now += 59
        self.lease.expire_if_due()
        self.assertEqual(self.lease.snapshot()["remaining"], 1)
        self.controller.revoke.assert_not_called()
        self.assertFalse(self.lease.grant())
        self.controller.revoke.side_effect = [ControllerError("unavailable"), None]
        self.now += 1
        self.lease.expire_if_due()
        self.assertEqual(self.lease.snapshot()["state"], "revoking")
        self.assertFalse(self.lease.grant())
        self.now += 3
        self.lease.expire_if_due()
        self.assertEqual(self.lease.snapshot()["state"], "inactive")

    def test_ambiguous_creation_results_in_cleanup(self):
        self.controller.grant.side_effect = ControllerError("timed out")
        with self.assertRaises(ControllerError):
            self.lease.grant()
        self.controller.revoke.assert_called_once()
        self.assertEqual(self.lease.snapshot()["state"], "inactive")

    def test_shutdown_refuses_new_grants(self):
        self.assertTrue(self.lease.grant())
        self.assertTrue(self.lease.revoke_now("shutdown", closing=True))
        self.assertFalse(self.lease.grant())

    def test_grant_id_changes_after_regrant(self):
        self.assertTrue(self.lease.grant())
        self.assertEqual(self.lease.snapshot().get("grantId"), "p1")
        self.assertTrue(self.lease.revoke_now("manual"))
        self.assertIsNone(self.lease.snapshot()["grantId"])
        self.controller.grant.return_value = "p2"
        self.assertTrue(self.lease.grant())
        self.assertEqual(self.lease.snapshot()["grantId"], "p2")

    def test_successful_probe_does_not_extend_sixty_second_deadline(self):
        self.assertTrue(self.lease.grant())
        self.now += 27
        self.lease.observe({"identity": "Alice", "service": "ops", "code": 200,
                            "exitCode": 0, "grantId": "p1"})
        snapshot = self.lease.snapshot()
        self.assertEqual(snapshot["remaining"], 33)
        self.assertEqual(snapshot["probes"][0].get("grantId"), "p1")
        self.assertTrue(snapshot["opsConfirmed"])
        self.now += 33
        self.lease.expire_if_due()
        self.assertEqual(self.lease.snapshot()["state"], "inactive")

    def test_old_probe_keeps_its_original_grant_id(self):
        self.assertTrue(self.lease.grant())
        self.lease.observe({"identity": "Alice", "service": "ops", "code": 200,
                            "exitCode": 0, "grantId": "old-grant"})
        snapshot = self.lease.snapshot()
        self.assertEqual(snapshot.get("grantId"), "p1")
        self.assertEqual(snapshot["probes"][0].get("grantId"), "old-grant")
        self.assertFalse(snapshot["opsConfirmed"])

    def test_first_success_is_preserved_only_for_the_current_grant(self):
        self.assertTrue(self.lease.grant())
        success = {"identity": "Alice", "service": "ops", "code": 200,
                   "exitCode": 0, "grantId": "p1"}
        self.lease.observe({**success, "identity": "Bob"})
        self.lease.observe({**success, "service": "portal"})
        self.lease.observe({**success, "exitCode": 56})
        self.assertFalse(self.lease.snapshot()["opsConfirmed"])
        self.lease.observe(success)
        self.lease.observe({**success, "grantId": "old-grant"})
        self.lease.observe({**success, "code": 0, "exitCode": 6})
        self.assertTrue(self.lease.snapshot()["opsConfirmed"])
        self.assertEqual(self.lease.snapshot()["probes"][-1]["code"], 0)
        self.now += 60
        self.assertFalse(self.lease.snapshot()["opsConfirmed"])
        self.lease.expire_if_due()
        self.controller.grant.return_value = "p2"
        self.assertTrue(self.lease.grant())
        self.lease.observe(success)
        self.assertFalse(self.lease.snapshot()["opsConfirmed"])

    def test_probe_received_at_deadline_cannot_confirm_readiness(self):
        self.assertTrue(self.lease.grant())
        self.now += 60
        self.lease.observe({"identity": "Alice", "service": "ops", "code": 200,
                            "exitCode": 0, "grantId": "p1"})
        self.assertFalse(self.lease.ops_confirmed)

    def test_invalid_probe_grant_id_is_rejected(self):
        with self.assertRaises(ValueError):
            self.lease.observe({"identity": "Alice", "service": "ops", "code": 200,
                                "exitCode": 0, "grantId": {"unexpected": "value"}})

    def test_expiry_worker_runs_without_http_requests(self):
        self.assertTrue(self.lease.grant())
        self.now += 60
        revoked = threading.Event()
        self.controller.revoke.side_effect = revoked.set
        stop = threading.Event()
        worker = threading.Thread(target=self.lease.tick, args=(stop,))
        worker.start()
        try:
            self.assertTrue(revoked.wait(timeout=2))
            self.assertEqual(self.lease.snapshot()["state"], "inactive")
        finally:
            stop.set()
            worker.join(timeout=2)


class ControllerTests(unittest.TestCase):
    def test_grant_is_scoped_and_confirmed(self):
        with patch.object(Controller, "cli", side_effect=["", '{"data":[{"name":"ops-jit-demo-alice","id":"p1"}]}']) as cli:
            policy_id = Controller().grant()
        self.assertEqual(policy_id, "p1")
        self.assertEqual(cli.call_args_list[0].args, (
            "create", "service-policy", "ops-jit-demo-alice", "Dial",
            "--identity-roles", "@alice-lab", "--service-roles", "@ops-zt",
        ))

    def test_revoke_deletes_id_and_rechecks_controller(self):
        with patch.object(Controller, "cli", side_effect=[
            '{"data":[{"name":"ops-jit-demo-alice","id":"p1"}]}', "", '{"data":[]}',
        ]) as cli:
            Controller().revoke()
        self.assertEqual(cli.call_args_list[1].args, ("delete", "service-policy", "p1"))
        self.assertEqual(cli.call_count, 3)

    def test_invalid_lookup_cannot_be_treated_as_already_revoked(self):
        with patch.object(Controller, "cli", return_value="unexpected"):
            with self.assertRaises(ControllerError):
                Controller().revoke()


class ShutdownTests(unittest.TestCase):
    def test_sigterm_revokes_when_sigint_is_inherited_ignored(self):
        controller = Mock(spec=Controller)
        controller.grant.return_value = "p1"
        leases = []
        server = Mock()

        def terminate():
            self.assertTrue(leases[0].grant())
            signal.getsignal(signal.SIGTERM)(signal.SIGTERM, None)
            self.fail("SIGTERM handler returned while SIGINT was ignored")

        server.serve_forever.side_effect = terminate
        original_int = signal.getsignal(signal.SIGINT)
        original_term = signal.getsignal(signal.SIGTERM)
        try:
            signal.signal(signal.SIGINT, signal.SIG_IGN)
            with patch.dict(sys.modules, {"fcntl": Mock(LOCK_EX=2, LOCK_NB=4)}), \
                 patch.object(sys, "argv", ["dashboard.py", "serve"]), \
                 patch("dashboard.LOCK"), \
                 patch("dashboard.Controller", return_value=controller), \
                 patch("dashboard.handler_for", side_effect=leases.append), \
                 patch("dashboard.ThreadingHTTPServer") as server_factory:
                server_factory.return_value.__enter__.return_value = server
                main()
            self.assertEqual(controller.revoke.call_count, 2)
            self.assertEqual(leases[0].snapshot()["state"], "inactive")
            self.assertTrue(leases[0].closing)
        finally:
            signal.signal(signal.SIGINT, original_int)
            signal.signal(signal.SIGTERM, original_term)


class HttpTests(unittest.TestCase):
    def test_dashboard_http_separates_policy_and_probe_and_rejects_foreign_origin(self):
        controller = Mock(spec=Controller)
        controller.grant.return_value = "p1"
        lease = Lease(controller)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler_for(lease)) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                def request(method, path, body=None, **headers):
                    with_connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
                    try:
                        with_connection.request(method, path, body=body, headers={"Host": HOST, **headers})
                        response = with_connection.getresponse()
                        return response.status, response.read()
                    finally:
                        with_connection.close()

                self.assertEqual(request("GET", "/", Host="unexpected.test")[0], 403)
                self.assertEqual(request("GET", "/")[0], 200)
                status, body = request("GET", "/api/state")
                self.assertEqual(status, 200)
                token = {"X-Demo-Token": json.loads(body)["token"]}
                self.assertEqual(request("POST", "/api/grant")[0], 403)
                self.assertEqual(request("POST", "/api/grant", Origin="http://unexpected.test", **token)[0], 403)
                self.assertEqual(request("POST", "/api/grant", **token)[0], 200)
                probe = json.dumps({"identity": "Bob", "service": "ops", "code": 0, "exitCode": 6})
                self.assertEqual(request("POST", "/api/observe", probe, **token)[0], 200)
                state = json.loads(request("GET", "/api/state")[1])
                self.assertEqual(state["state"], "active")
                self.assertEqual(state["probes"][0]["identity"], "Bob")
                self.assertEqual(request("POST", "/api/revoke", **token)[0], 200)
            finally:
                server.shutdown()
                thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
