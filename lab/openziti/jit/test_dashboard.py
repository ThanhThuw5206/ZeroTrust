import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from unittest.mock import Mock, patch

from dashboard import Controller, ControllerError, HOST, Lease, handler_for


class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.now = 1000
        self.controller = Mock(spec=Controller)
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
            Controller().grant()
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


class HttpTests(unittest.TestCase):
    def test_dashboard_http_separates_policy_and_probe_and_rejects_foreign_origin(self):
        lease = Lease(Mock(spec=Controller))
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
