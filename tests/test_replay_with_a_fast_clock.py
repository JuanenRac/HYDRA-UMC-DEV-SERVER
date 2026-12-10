# =============================================================================
# HYDRA-UMC-DEV-SERVER - tests/test_replay_with_a_fast_clock.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A signed message is accepted once, however far ahead the clock of its sender runs within the window."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from hydra_umc_dev_server.incident_transport import IncidentMessage, NodeRegistry, SqliteVerifierState, TransportPolicy, VerifierState, verify_message

KEY = "a-test-only-shared-key"
NOW = 1_000_000.0


def message(name: str, sent_at: float) -> IncidentMessage:
    return IncidentMessage(name, "node-a", "dev", "ack", "incident-transport/1", name, sent_at, {"incident_id": "inc-1"}).signed(KEY)


class ReplayTests(unittest.TestCase):
    def check(self, state: VerifierState) -> None:
        registry, policy = NodeRegistry(secrets={"node-a": KEY}), TransportPolicy()
        window = policy.replay_window_seconds
        early = message("first", NOW + 100)  # the clock of the sender is 100 s ahead

        def verify(m: IncidentMessage, at: float) -> str:
            result = verify_message(m, registry, policy, state, authenticated_as="node-a", now=at)
            return "ok" if result.ok else result.code

        self.assertEqual(verify(early, NOW), "ok")
        # another message after the window makes the state forget what is old
        self.assertEqual(verify(message("second", NOW + window + 1), NOW + window + 1), "ok")
        self.assertEqual(verify(early, NOW + window + 2), "replay")
        self.assertEqual(verify(early, NOW + 100 + window + 1), "stale")

    def test_in_memory(self) -> None:
        self.check(VerifierState())

    def test_in_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as folder, SqliteVerifierState(str(Path(folder, "state.db"))) as state:
            self.check(state)


if __name__ == "__main__":
    unittest.main()
