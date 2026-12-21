#!/usr/bin/env python3
"""Tests for scripts/emaax_bridge.py. Stdlib only; no AT3 or broker needed.

Run: python3 scripts/test_emaax_bridge.py
"""
from __future__ import annotations

import contextlib
import errno
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import emaax_bridge as bridge  # noqa: E402


def raw_state(stage=3, soc=50, charge_ah=750.0, current=100, bank=1500):
    return {
        "scm": {"status": 0x000E, "charge_stage": stage},
        "bcm": {"bank_size": bank, "soc": soc, "battery_charge_ah": charge_ah, "battery_current": current, "status": 0},
        "fcm1": {"status": 0},
        "fcm2": {"status": 0},
    }


class DerivedValues(unittest.TestCase):
    """Values the emaax app shows beyond raw fields (src/model.rs, src/ui.rs)."""

    def test_time_to_charge_matches_app_outline(self):
        # remaining = (1 - 0.5) * 750 / 0.5 = 750 Ah; 750 / 100 A = 7.5 h; app prints "7:29" (x59)
        self.assertEqual(bridge.normalize_state(raw_state())["bcm_time_to_charge_min"], 7 * 60 + 29)

    def test_time_to_charge_absent_when_app_hides_it(self):
        for kwargs in ({"stage": 0}, {"current": 2}, {"charge_ah": 0.0}, {"soc": 0}, {"soc": 101}):
            with self.subTest(**kwargs):
                self.assertIsNone(bridge.normalize_state(raw_state(**kwargs))["bcm_time_to_charge_min"])

    def test_battery_charge_from_soc_matches_app_bcm_grid(self):
        self.assertEqual(bridge.normalize_state(raw_state(soc=101))["bcm_battery_charge_from_soc_ah"], 1515.0)
        self.assertEqual(bridge.normalize_state(raw_state(soc=0))["bcm_battery_charge_from_soc_ah"], 0.0)


class PublishFailure(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        fake = Path(self.tmp.name) / "mosquitto_pub"
        fake.write_text("#!/bin/sh\necho 'Error: Bad file descriptor' >&2\nexit 1\n")
        fake.chmod(0o755)
        with mock.patch.object(bridge.shutil, "which", return_value=str(fake)):
            self.pub = bridge.MqttPublisher({"mqtt_broker": "192.0.2.1"}, "sisu/emaax")

    def tearDown(self):
        self.pub.close()
        self.tmp.cleanup()

    def test_unreachable_broker_reports_socket_error_and_local_network_hint(self):
        no_route = OSError(errno.EHOSTUNREACH, "No route to host")
        with mock.patch.object(bridge.socket, "create_connection", side_effect=no_route), \
                mock.patch.object(bridge.sys, "platform", "darwin"):
            with self.assertRaises(bridge.BridgeError) as ctx:
                self.pub.publish("state", {"online": True})
        msg = str(ctx.exception)
        self.assertIn("192.0.2.1:1883", msg)
        self.assertIn("No route to host", msg)
        self.assertIn("Local Network", msg)
        self.assertNotIn("Bad file descriptor", msg)

    def test_reachable_broker_keeps_mosquitto_message(self):
        with mock.patch.object(bridge.socket, "create_connection", return_value=mock.MagicMock()):
            with self.assertRaises(bridge.BridgeError) as ctx:
                self.pub.publish("state", {"online": True})
        self.assertIn("Error: Bad file descriptor", str(ctx.exception))


class ServiceLog(unittest.TestCase):
    """A launchd log must not repeat the same failure every poll."""

    def test_repeated_failure_logged_once_then_recovery_once(self):
        pub = bridge.MqttPublisher({}, "sisu/emaax", dry_run=True)
        results = [bridge.BridgeError("no AT3")] * 3 + [raw_state()]

        def fake_run(emaax_bin, flag, timeout):
            r = results.pop(0)
            if isinstance(r, Exception):
                raise r
            return r

        err = io.StringIO()
        with mock.patch.object(bridge, "_run_json", side_effect=fake_run), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            for _ in range(4):
                bridge.poll_state(Path("emaax"), pub, {})
        log = err.getvalue()
        self.assertEqual(log.count("state failed: no AT3"), 1, log)
        self.assertEqual(log.count("state recovered"), 1, log)


class ServiceStop(unittest.TestCase):
    """launchd stops a job with SIGTERM; the bridge must exit like on Ctrl-C."""

    def test_sigterm_publishes_offline_state_and_removes_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            log = t / "published.log"
            (t / "bin").mkdir()
            emaax = t / "bin" / "emaax"
            emaax.write_text(
                "#!/bin/sh\n"
                f"if [ \"$1\" = --at3-read-state ]; then echo '{json.dumps(raw_state())}'; "
                "else echo '{\"scm\": {\"charging_profile\": 0}}'; fi\n"
            )
            pub = t / "bin" / "mosquitto_pub"
            pub.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$XDG_CONFIG_HOME\" \"$@\" '--' >> '{log}'\n")
            for f in (emaax, pub):
                f.chmod(0o755)
            secrets = t / "secrets.yaml"
            secrets.write_text('mqtt_broker: "127.0.0.1"\nmqtt_username: "u"\nmqtt_password: "p"\n')
            env = dict(os.environ, PATH=f"{t / 'bin'}:{os.environ['PATH']}", TMPDIR=str(t))
            proc = subprocess.Popen(
                [sys.executable, str(HERE / "emaax_bridge.py"), "--emaax-bin", str(emaax), "--secrets", str(secrets),
                 "--state-interval", "1"],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            )
            try:
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline and "sisu/emaax/state" not in (log.read_text() if log.exists() else ""):
                    time.sleep(0.1)
                proc.send_signal(signal.SIGTERM)
                out, _ = proc.communicate(timeout=10)
            finally:
                if proc.poll() is None:
                    proc.kill()
            self.assertEqual(proc.returncode, 0, out)
            records = [r.strip("\n").split("\n") for r in log.read_text().split("--\n") if r.strip()]
            state = [r for r in records if r[r.index("-t") + 1] == "sisu/emaax/state"]
            last = json.loads(state[-1][state[-1].index("-m") + 1])
            self.assertFalse(last["online"])
            self.assertEqual(last["error"], "bridge stopped")
            self.assertFalse(Path(state[-1][0]).exists(), "credentials dir left behind")


if __name__ == "__main__":
    unittest.main()
