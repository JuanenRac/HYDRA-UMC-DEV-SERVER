# =============================================================================
# HYDRA-UMC-DEV-SERVER - tests/test_host_guard.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""An open service on loopback answers only requests that name this machine (see host_guard.py)."""
from __future__ import annotations

import http.client
import threading
import unittest
from http.server import ThreadingHTTPServer

from hydra_umc_dev_server.host_guard import ENV_ALLOWED_HOSTS, HostGuardMixin, foreign_header
from hydra_umc_dev_server.api import _Handler as ServiceHandler


class _Handler(HostGuardMixin):
    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_POST = do_GET

    def log_message(self, *arguments: object) -> None:
        pass


class HeaderTests(unittest.TestCase):
    def test_the_names_of_this_machine_pass(self) -> None:
        for host in ("localhost", "localhost:8080", "127.0.0.1:8080", "127.1.2.3", "[::1]:8080", "LocalHost.:80"):
            with self.subTest(host=host):
                self.assertIsNone(foreign_header({"Host": host}, {}))
        self.assertIsNone(foreign_header({}, {}))
        self.assertIsNone(foreign_header({"Host": "localhost:1", "Origin": "http://127.0.0.1:3000"}, {}))

    def test_another_name_does_not(self) -> None:
        for host in ("attacker.example", "attacker.example:8080", "127.0.0.1.attacker.example", "localhost.attacker.example", "192.168.0.10", "", "[", "a b"):
            with self.subTest(host=host):
                self.assertEqual(foreign_header({"Host": host}, {}), "Host")
        for origin in ("http://attacker.example", "null", "http://[", ""):
            with self.subTest(origin=origin):
                self.assertEqual(foreign_header({"Host": "localhost", "Origin": origin}, {}), "Origin")

    def test_a_name_the_operator_listed_passes(self) -> None:
        env = {ENV_ALLOWED_HOSTS: "cell.example, other.example:99"}
        self.assertIsNone(foreign_header({"Host": "cell.example:8080", "Origin": "http://other.example"}, env))
        self.assertEqual(foreign_header({"Host": "attacker.example"}, env), "Host")


class ServerTests(unittest.TestCase):
    def serve(self, **attributes: object) -> int:
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        for name, value in attributes.items():
            setattr(server, name, value)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_address[1]

    @staticmethod
    def ask(port: int, method: str = "GET", **headers: str) -> int:
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            connection.request(method, "/", headers=headers)
            return connection.getresponse().status
        finally:
            connection.close()

    def test_without_a_token_a_foreign_name_is_refused_for_every_method(self) -> None:
        port = self.serve()
        self.assertEqual(self.ask(port), 200)
        for method in ("GET", "POST"):
            self.assertEqual(self.ask(port, method, Host="attacker.example"), 421)
            self.assertEqual(self.ask(port, method, Origin="http://attacker.example"), 421)

    def test_with_a_credential_the_names_are_not_looked_at(self) -> None:
        for attributes in ({"token": "t" * 32}, {"identity_key": b"k" * 32}, {"tokens": {"read": "t" * 32}}):
            with self.subTest(attributes=sorted(attributes)):
                self.assertEqual(self.ask(self.serve(**attributes), Host="cell.example"), 200)
        self.assertEqual(self.ask(self.serve(token="", tokens={"read": None}), Host="cell.example"), 421)

    def test_the_handler_of_the_service_is_guarded(self) -> None:
        self.assertTrue(issubclass(ServiceHandler, HostGuardMixin))


if __name__ == "__main__":
    unittest.main()
