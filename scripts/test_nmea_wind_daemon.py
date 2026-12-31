#!/usr/bin/env python3
"""Tests for homeassistant/nmea_wind_daemon/nmea_wind_daemon.py restart rules (#341, #345).

Runs the real daemon against fake TCP gateways on localhost. A stub paho
module records publishes to a file, so no broker is needed. Stdlib only.

Run: python3 scripts/test_nmea_wind_daemon.py
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from functools import reduce
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DAEMON = REPO / "homeassistant" / "nmea_wind_daemon" / "nmea_wind_daemon.py"
PARSER_DIR = REPO / "homeassistant" / "python_scripts"
STALE = 2  # STREAM_STALE_SECONDS for every test
READER_STALL = 3  # READER_STALL_SECONDS for every test

FAKE_PAHO = '''
import json, os

class CallbackAPIVersion:
    VERSION2 = 2

class Client:
    def __init__(self, callback_api_version=None):
        self.on_connect = None
        self.on_disconnect = None
    def username_pw_set(self, user, password=None):
        pass
    def reconnect_delay_set(self, min_delay=1, max_delay=30):
        pass
    def connect(self, host, port, keepalive=60):
        pass
    def loop_start(self):
        pass
    def publish(self, topic, payload=None, qos=0, retain=False):
        with open(os.environ["FAKE_MQTT_LOG"], "a", encoding="utf-8") as f:
            f.write(json.dumps([topic, payload]) + "\\n")
'''


def nmea(body: str) -> bytes:
    checksum = reduce(lambda acc, ch: acc ^ ord(ch), body, 0)
    return f"${body}*{checksum:02X}\r\n".encode()


WIND = nmea("WIMWV,045.0,R,10.5,N,A")


def free_port() -> int:
    """A localhost port with nothing listening: connect() gets ECONNREFUSED."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class FakeGateway:
    """Accepts TCP on `port`; streams WIND every 0.1 s, or stays mute."""

    def __init__(self, port: int, talk: bool) -> None:
        self.talk = talk
        self.stop = threading.Event()
        self.srv = socket.socket()
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", port))
        self.srv.listen(8)
        self.srv.settimeout(0.2)
        self.thread = threading.Thread(target=self._serve, daemon=True)
        self.thread.start()

    def _serve(self) -> None:
        conns: list[socket.socket] = []
        while not self.stop.is_set():
            try:
                conn, _ = self.srv.accept()
                conns.append(conn)
            except TimeoutError:
                pass
            if self.talk:
                for conn in list(conns):
                    try:
                        conn.sendall(WIND)
                    except OSError:
                        conns.remove(conn)
                        conn.close()
                time.sleep(0.1)
        for conn in conns:
            conn.close()
        self.srv.close()

    def close(self) -> None:
        self.stop.set()
        self.thread.join(timeout=2)


class DaemonRun:
    def __init__(self, tmp: Path, ydwg_port: int, datahub_port: int, parser_dir: Path = PARSER_DIR) -> None:
        self.mqtt_log = tmp / "mqtt.log"
        self.stderr = tmp / "daemon.log"
        self.watchdog_port = free_port()
        stub = tmp / "stub"
        (stub / "paho" / "mqtt").mkdir(parents=True, exist_ok=True)
        (stub / "paho" / "__init__.py").write_text("")
        (stub / "paho" / "mqtt" / "__init__.py").write_text("")
        (stub / "paho" / "mqtt" / "client.py").write_text(FAKE_PAHO)
        env = dict(
            os.environ,
            PYTHONPATH=f"{stub}{os.pathsep}{parser_dir}",
            YDWG_HOST="127.0.0.1",
            YDWG_PORT=str(ydwg_port),
            DATAHUB_HOST="127.0.0.1",
            DATAHUB_PORT=str(datahub_port),
            STREAM_STALE_SECONDS=str(STALE),
            CONNECTION_STALE_SECONDS="1",
            READER_STALL_SECONDS=str(READER_STALL),
            PUBLISH_HZ="5",
            SUPERVISOR_WATCHDOG_PORT=str(self.watchdog_port),
            HEARTBEAT_FILE=str(tmp / "heartbeat"),
            FAKE_MQTT_LOG=str(self.mqtt_log),
        )
        self.err = open(self.stderr, "w", encoding="utf-8")  # noqa: SIM115 -- the daemon writes to it until close()
        self.proc = subprocess.Popen([sys.executable, "-u", str(DAEMON)], env=env, stdout=self.err, stderr=self.err)

    def log(self) -> str:
        return self.stderr.read_text(encoding="utf-8")

    def published(self, topic: str) -> list[dict]:
        if not self.mqtt_log.exists():
            return []
        out = []
        for line in self.mqtt_log.read_text(encoding="utf-8").splitlines():
            t, payload = json.loads(line)
            if t == topic:
                out.append(json.loads(payload))
        return out

    def watchdog_accepts(self) -> bool:
        try:
            with socket.create_connection(("127.0.0.1", self.watchdog_port), timeout=1):
                return True
        except OSError:
            return False

    def close(self) -> None:
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait(timeout=5)
        self.err.close()


def wait_until(pred, timeout: float) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if pred():
            return True
        time.sleep(0.1)
    return pred()


class RestartRules(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.cleanup: list = []

    def tearDown(self) -> None:
        for item in reversed(self.cleanup):
            item.close()
        self._tmp.cleanup()

    def start(self, *args, **kwargs) -> DaemonRun:
        run = DaemonRun(self.tmp, *args, **kwargs)
        self.cleanup.append(run)
        return run

    def gateway(self, port: int, talk: bool) -> FakeGateway:
        gw = FakeGateway(port, talk)
        self.cleanup.append(gw)
        return gw

    def test_unreachable_gateways_keep_running_and_resume(self) -> None:
        ydwg_port = free_port()
        run = self.start(ydwg_port, free_port())
        time.sleep(3 * STALE)
        self.assertIsNone(run.proc.poll(), f"daemon exited during a gateway outage:\n{run.log()}")
        self.assertTrue(run.watchdog_accepts(), "Supervisor watchdog port is down during the outage")

        self.gateway(ydwg_port, talk=True)
        self.assertTrue(
            wait_until(lambda: any(p.get("source") == "ydwg" for p in run.published("sisu/v1/wind/aws")), 20),
            f"no sisu/v1/wind/aws from ydwg after the gateway came back:\n{run.log()}",
        )
        self.assertIsNone(run.proc.poll())

    def test_total_outage_stops_publishing_last_values(self) -> None:
        # Signal K maps value/value_si and ignores stale_s, so a last value
        # republished through an outage would show as live there.
        ydwg_port = free_port()
        gw = self.gateway(ydwg_port, talk=True)
        run = self.start(ydwg_port, free_port())
        self.assertTrue(wait_until(lambda: run.published("sisu/v1/wind/aws"), 10), f"no wind before the outage:\n{run.log()}")
        gw.close()
        time.sleep(STALE + 2)
        before = len(run.published("sisu/v1/wind/aws"))
        time.sleep(2)
        self.assertEqual(len(run.published("sisu/v1/wind/aws")), before, "last wind value is still published during the outage")
        self.assertIsNone(run.proc.poll(), f"daemon exited during the outage:\n{run.log()}")

    def test_connected_but_silent_gateway_keeps_running_and_resumes(self) -> None:
        # #345: a gateway that accepts TCP but sends nothing is a gateway fault a
        # restart cannot fix, and every exit spends Supervisor's restart budget.
        # The reader keeps reconnecting that socket instead. 15 stale windows is
        # 15 minutes at the default 60 s.
        ydwg_port = free_port()
        gw = self.gateway(ydwg_port, talk=False)
        run = self.start(ydwg_port, free_port())
        time.sleep(15 * STALE)
        self.assertIsNone(run.proc.poll(), f"daemon exited for a mute gateway:\n{run.log()}")
        self.assertTrue(run.watchdog_accepts(), "Supervisor watchdog port is down while the gateway is mute")
        self.assertGreaterEqual(run.log().count("produced no data"), 5, f"the mute socket was not reconnected:\n{run.log()}")

        gw.talk = True
        self.assertTrue(
            wait_until(lambda: any(p.get("source") == "ydwg" for p in run.published("sisu/v1/wind/aws")), 20),
            f"no sisu/v1/wind/aws from ydwg after the mute gateway started talking:\n{run.log()}",
        )
        self.assertIsNone(run.proc.poll())

    def test_stuck_reader_exits_for_restart(self) -> None:
        # The process itself is wedged: a reader stops looping (here the parser
        # hangs). That is the one stall a Supervisor restart can clear (#49).
        hung = self.tmp / "hung_parser"
        hung.mkdir()
        (hung / "nmea_gateways.py").write_text("import time\n\ndef parse_nmea(lines):\n    time.sleep(3600)\n")
        ydwg_port = free_port()
        self.gateway(ydwg_port, talk=True)
        run = self.start(ydwg_port, free_port(), parser_dir=hung)
        self.assertTrue(wait_until(lambda: run.proc.poll() is not None, READER_STALL + 8), f"a stuck reader did not trigger the restart path:\n{run.log()}")
        self.assertEqual(run.proc.returncode, 1)
        self.assertIn("reader ydwg stuck", run.log())

    def test_mute_gateway_does_not_exit_while_other_streams(self) -> None:
        ydwg_port, datahub_port = free_port(), free_port()
        self.gateway(ydwg_port, talk=False)
        self.gateway(datahub_port, talk=True)
        run = self.start(ydwg_port, datahub_port)
        time.sleep(3 * STALE)
        self.assertIsNone(run.proc.poll(), f"daemon exited while DataHub was streaming:\n{run.log()}")

    def test_dead_reader_thread_exits_for_restart(self) -> None:
        broken = self.tmp / "broken_parser"
        broken.mkdir()
        (broken / "nmea_gateways.py").write_text("def parse_nmea(lines):\n    raise RuntimeError('parser bug')\n")
        ydwg_port = free_port()
        self.gateway(ydwg_port, talk=True)
        run = self.start(ydwg_port, free_port(), parser_dir=broken)
        self.assertTrue(wait_until(lambda: run.proc.poll() is not None, STALE + 6), f"a dead reader thread did not trigger the restart path:\n{run.log()}")
        self.assertEqual(run.proc.returncode, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
