# =============================================================================
# HYDRA-UMC-DEV-SERVER - tests/test_node_channel_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Edge cases of the node channel: bad settings values and the paths that answer 503 instead of failing."""
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from hydra_umc_dev_server.incident_transport import CONTRACT_VERSION, IncidentMessage
from hydra_umc_dev_server.node_channel import ChannelSettings, NodeChannel, NodeChannelError, issue_token

NODE_KEY = os.urandom(16).hex()


def signed_message():
    unsigned = IncidentMessage(
        message_id="tech-1-esc-1", from_node="tech-1", to_node="dev-server", kind="incident", contract_version=CONTRACT_VERSION,
        nonce="n1", sent_at=time.time(), payload={"escalationId": "esc-1"},
    )
    return json.dumps(unsigned.signed(NODE_KEY).to_dict()).encode()


class ChannelEdgeTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.tokens = self.root / "tokens.json"
        self.registry = self.root / "registry.json"
        self.registry.write_text(json.dumps({"tech-1": NODE_KEY}), encoding="utf-8")
        self.base = {
            "tokens_file": str(self.tokens), "registry_file": str(self.registry), "state_file": str(self.root / "state.db"),
            "inbox_dir": str(self.root / "inbox"), "to_node": "dev-server",
        }

    def settings(self, **changes):
        path = self.root / "channel.json"
        path.write_text(json.dumps({**self.base, **changes}), encoding="utf-8")
        return ChannelSettings.load(path)

    def token_and_channel(self):
        out = self.root / "tech-1.token"
        issue_token(self.tokens, "tech-1", out)
        return out.read_text(encoding="utf-8").strip(), NodeChannel(self.settings())

    def test_a_to_node_with_bad_characters_is_refused(self):
        with self.assertRaises(NodeChannelError):
            self.settings(to_node="bad node!")

    def test_max_body_bytes_must_be_a_whole_number_in_range(self):
        for bad in (True, 255, 1_048_577, "512", 512.5):
            with self.subTest(value=bad), self.assertRaises(NodeChannelError):
                self.settings(max_body_bytes=bad)
        self.assertEqual(self.settings(max_body_bytes=256).max_body_bytes, 256)

    def test_an_incompatible_policy_is_a_channel_error(self):
        with self.assertRaises(NodeChannelError):
            self.settings(policy={"contract_version": "other/9"})

    def test_a_channel_file_that_is_not_json_is_a_channel_error(self):
        path = self.root / "channel.json"
        path.write_text("{not json", encoding="utf-8")
        with self.assertRaises(NodeChannelError):
            ChannelSettings.load(path)

    def test_an_unreadable_tokens_file_answers_503(self):
        _, channel = self.token_and_channel()
        self.tokens.write_text("{not json", encoding="utf-8")
        status, body = channel.handle("Bearer hnt1_" + "x" * 43, signed_message())
        self.assertEqual((status, body["ok"]), (503, False))

    def test_a_registry_with_a_non_text_secret_answers_503(self):
        token, channel = self.token_and_channel()
        self.registry.write_text(json.dumps({"tech-1": 12345}), encoding="utf-8")
        status, _ = channel.handle(f"Bearer {token}", signed_message())
        self.assertEqual(status, 503)

    def test_a_missing_registry_answers_503(self):
        token, channel = self.token_and_channel()
        self.registry.unlink()
        status, _ = channel.handle(f"Bearer {token}", signed_message())
        self.assertEqual(status, 503)

    def test_an_inbox_that_cannot_be_written_answers_503(self):
        token, channel = self.token_and_channel()
        with mock.patch("hydra_umc_dev_server.node_channel.os.open", side_effect=PermissionError("denied")):
            status, body = channel.handle(f"Bearer {token}", signed_message())
        self.assertEqual((status, body["ok"]), (503, False))


if __name__ == "__main__":
    unittest.main()
