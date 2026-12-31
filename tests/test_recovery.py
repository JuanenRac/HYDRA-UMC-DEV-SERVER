# =============================================================================
# HYDRA-UMC-DEV-SERVER - tests/test_recovery.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""What must survive a death, a full disk and an unusual name."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import test_node_channel
import test_worker

from hydra_umc_dev_server.config import ConfigValidationError
from hydra_umc_dev_server.migration import SystemSourceInspector
from hydra_umc_dev_server.remote_station import RemoteAccess
from hydra_umc_dev_server.runner import run_task
from hydra_umc_dev_server.worker import work_loop
from hydra_umc_dev_server.workspace import Workspace
from test_worker import FakeFs, FakeLauncher, _policy, _recipe, fake_git


class RetryTests(unittest.TestCase):
    def setUp(self):
        test_worker.WorkerTests.setUp(self)

    def _loop(self, fs):
        return work_loop(self.queue, "worker-1", _policy(), "/ws", FakeLauncher(), fs=fs, git=fake_git(), clock=self.clock,
                         gate=self.gate, max_tasks=1)

    def test_the_folder_of_a_dead_worker_does_not_fail_the_retry(self):
        self.queue.enqueue(_recipe(task_id="w-0001"), "base-1", now=1.0)
        self.queue.lease("dead-worker", 1.0, now=1.0)
        self.fs.make_dir("/ws/w-0001")  # what the dead worker left
        results = self._loop(self.fs)
        self.assertEqual(results[0].outcome, "succeeded", results[0].detail)
        self.assertIn("/ws/w-0001", self.fs.dirs)

    def test_a_full_disk_does_not_leave_the_task_leased(self):
        class FullFs(FakeFs):
            def make_dir(self, path):
                raise OSError(28, "No space left on device")

        self.queue.enqueue(_recipe(task_id="w-0001"), "base-1", now=1.0)
        results = self._loop(FullFs())
        self.assertIn("No space left", results[0].detail)
        self.assertNotEqual(self.queue.entry("w-0001").state, "leased")


class InterruptTests(unittest.TestCase):
    def test_an_interruption_kills_the_command(self):
        killed = []

        class Handle:
            def poll(self):
                raise KeyboardInterrupt

            def kill_tree(self):
                killed.append(True)

        class Launcher:
            def spawn(self, argv, cwd, env):
                return Handle()

        with self.assertRaises(KeyboardInterrupt):
            run_task(_recipe(), _policy(), Workspace("w-0001", "/ws/w-0001"), Launcher(), fs=FakeFs())
        self.assertEqual(killed, [True])


class NameTests(unittest.TestCase):
    def test_files_with_names_outside_ascii_are_listed(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True, capture_output=True)
            names = ["informe a\u00f1adido.txt", "\u65e5\u672c.txt", "\u00df.txt"]
            for name in names:
                (Path(tmp) / name).write_text("x", encoding="utf-8")
            self.assertEqual(sorted(SystemSourceInspector().iter_files(tmp)), sorted(names))


class InboxTests(test_node_channel.Base):
    def test_a_failed_write_is_not_reported_as_delivered(self):
        token = self.issue()
        body = test_node_channel.message()
        with mock.patch("hydra_umc_dev_server.node_channel.json.dump", side_effect=OSError(28, "No space left on device")):
            status, _ = self.channel.handle(f"Bearer {token}", body)
        self.assertEqual(status, 503)
        self.assertEqual(list((self.root / "inbox").iterdir()), [])


class BindTests(unittest.TestCase):
    def test_every_interface_needs_the_public_switch(self):
        for address in ("0.0.0.0", "::", "169.254.1.1"):
            with self.assertRaises(ConfigValidationError, msg=address):
                RemoteAccess.from_dict({"kind": "code-server", "bind_address": address, "port": 8722})


if __name__ == "__main__":
    unittest.main()
