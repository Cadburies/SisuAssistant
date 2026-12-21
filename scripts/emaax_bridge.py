#!/usr/bin/env python3
"""Mac-side bridge: Electromaax E-MAAX AT3 (USB HID) -> HA Green MQTT.

The AT3 is connected to the Mac over USB (VID 0x04D8 / PID 0xEB28); HA Green
cannot reach that USB device. This script calls the local emaax CLI
(`/Users/frikolivier/vs/emaax/target/release/emaax`) and publishes retained
JSON on the HA Green MQTT broker:

  sisu/emaax/state     full live state, flat keys prefixed scm_/bcm_/fcm1_/fcm2_
  sisu/emaax/settings  full settings, flat keys + scm_profiles

Credentials come from homeassistant/secrets.yaml (mqtt_broker, mqtt_username,
mqtt_password); they are written to a 0600 temp mosquitto_pub options file and
never appear on a command line or in output.

macOS privacy: the app responsible for the bridge process (the terminal/IDE
that started it, or Python itself under the LaunchAgent) needs Local Network in
System Settings -> Privacy & Security (without it every connection to the
broker fails with EHOSTUNREACH). If the emaax CLI reports the AT3 as not found
while it is on USB, IOHIDManager was denied: allow Input Monitoring too.

Usage:
  scripts/emaax_bridge.py                 # daemon: 5 s state, 60 s settings
  scripts/emaax_bridge.py --once          # one state + settings read and publish
  scripts/emaax_bridge.py --once --print  # print payloads, no MQTT (test)
  scripts/emaax-bridge-service.sh install # run as a LaunchAgent (service)

Environment overrides: EMAAX_BIN, EMAAX_TOPIC_PREFIX, EMAAX_STATE_INTERVAL,
EMAAX_SETTINGS_INTERVAL, SISU_SECRETS.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import errno
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SECRETS = ROOT / "homeassistant" / "secrets.yaml"
DEFAULT_EMAAX = Path(__file__).resolve().parent.parent.parent / "emaax" / "target" / "release" / "emaax"
DEFAULT_PREFIX = os.environ.get("EMAAX_TOPIC_PREFIX", "sisu/emaax")
MQTT_PORT = 1883

PROFILE_NAMES = ["FLA", "AGM", "GEL", "FireFly", "LiFePO4", "Custom #1", "Custom #2", "Custom #3"]
TEMP_SENTINEL_KEYS = (
    "bcm_battery1_temp",
    "bcm_battery2_temp",
    "bcm_battery3_temp",
    "fcm1_alternator_temp",
    "fcm2_alternator_temp",
)


class BridgeError(RuntimeError):
    """Expected device/MQTT failure; logged as a warning, never a traceback."""


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_secrets(path: Path) -> dict[str, str]:
    """Read mqtt_* keys from secrets.yaml without ever printing the values."""
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for key in ("mqtt_broker", "mqtt_username", "mqtt_password"):
        m = re.search(rf'^{re.escape(key)}:\s*["\']?([^"\'#\n]*?)["\']?\s*(?:#.*)?$', text, re.M)
        if m and m.group(1).strip():
            out[key] = m.group(1).strip()
    if "mqtt_broker" not in out:
        raise BridgeError(f"mqtt_broker missing in {path}")
    return out


def _run_json(emaax_bin: Path, flag: str, timeout: float) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            [str(emaax_bin), flag],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise BridgeError(f"emaax binary not found: {emaax_bin}") from exc
    except subprocess.TimeoutExpired as exc:
        raise BridgeError(f"{flag} timed out after {timeout:.0f}s") from exc
    if proc.returncode != 0:
        lines = (proc.stderr or proc.stdout or "").strip().splitlines()
        detail = lines[-1][:220] if lines else "no output"
        if "USB HID device not found" in detail:
            detail += " — check USB and macOS Input Monitoring for the bridge process"
        raise BridgeError(f"{flag} failed (exit {proc.returncode}): {detail}")
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise BridgeError(f"{flag} returned invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise BridgeError(f"{flag} returned JSON {type(data).__name__}, expected object")
    return data


def _flatten_module(name: str, data: Any, out: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        return
    for key, value in data.items():
        if name == "scm" and key == "profiles":
            out["scm_profiles"] = value
        else:
            out[f"{name}_{key}"] = value


def _pct(raw: Any, denominator: float) -> int | None:
    if raw is None:
        return None
    return int(round(float(raw) * 100.0 / denominator))


def _time_to_charge_min(out: dict[str, Any]) -> int | None:
    """System Outline "Time to charge H:M" (emaax src/ui.rs draw_outline_tab), in minutes.

    The app shows it only while charging (stage != 0) with more than 2 A into the
    battery, a charge figure and SOC 1..100. Its minutes are the fraction of an
    hour x 59, as EM3U.exe prints them.
    """
    stage = out.get("scm_charge_stage")
    current = out.get("bcm_battery_current")
    charge = out.get("bcm_battery_charge_ah")
    soc = out.get("bcm_soc")
    if None in (stage, current, charge, soc) or stage == 0 or current <= 2 or charge <= 0 or not 1 <= soc <= 100:
        return None
    frac = soc / 100.0
    hours = (1.0 - frac) * charge / frac / current
    return int(hours) * 60 + int((hours - int(hours)) * 59)


def normalize_state(raw: dict[str, Any]) -> dict[str, Any]:
    """Flatten emaax --at3-read-state JSON and add UI-derived fields."""
    out: dict[str, Any] = {}
    for module in ("scm", "bcm", "fcm1", "fcm2"):
        _flatten_module(module, raw.get(module), out)

    for key in TEMP_SENTINEL_KEYS:
        if out.get(key) == -128:
            out[key] = None

    scm_status = int(out.get("scm_status") or 0)
    out["scm_status_hex"] = f"0x{scm_status:04X}"
    out["scm_alt1_mode"] = "Slave" if scm_status & 0x0080 else "Stand-alone"
    out["scm_alt2_mode"] = "Slave" if scm_status & 0x0100 else "Stand-alone"
    out["scm_field_reduction_pct"] = (
        int(out["scm_field_reduction_switch"]) * 10 if out.get("scm_field_reduction_switch") is not None else None
    )
    out["scm_field_control_limit_pct"] = _pct(out.get("scm_field_control_limit"), 2500.0)
    out["scm_alt1_field_pct"] = _pct(out.get("scm_alt1_field_raw"), 2500.0)
    out["scm_alt2_field_pct"] = _pct(out.get("scm_alt2_field_raw"), 2500.0)
    out["scm_warning"] = bool(scm_status & 0x0200)
    out["scm_fault"] = bool(scm_status & 0x0001) or bool(scm_status & 0x0400)
    out["scm_settings_fault"] = bool(scm_status & 0x0800)
    out["scm_overvoltage"] = bool(scm_status & 0x1000)
    out["scm_wiring_drop_fault"] = bool(scm_status & 0x2000)

    bcm_status = int(out.get("bcm_status") or 0)
    out["bcm_status_hex"] = f"0x{bcm_status:04X}"
    out["bcm_warning"] = bool(bcm_status & 0x0AAA)
    out["bcm_fault"] = bool(bcm_status & 0x0555)
    # The app's BCM tab shows battery charge as SOC x bank size, not the packet's
    # charge field (emaax src/model.rs BcmState::user_grid_values).
    soc, bank = out.get("bcm_soc"), out.get("bcm_bank_size")
    out["bcm_battery_charge_from_soc_ah"] = round(soc * bank / 100.0, 2) if soc is not None and bank is not None else None
    out["bcm_time_to_charge_min"] = _time_to_charge_min(out)

    for module in ("fcm1", "fcm2"):
        status = int(out.get(f"{module}_status") or 0)
        out[f"{module}_status_hex"] = f"0x{status:02X}"
        out[f"{module}_warning"] = bool(status & 0x12)
        out[f"{module}_fault"] = bool(status & 0x0D)

    out["online"] = True
    out["updated"] = _now()
    out["source"] = "emaax-usb"
    return out


def normalize_settings(raw: dict[str, Any]) -> dict[str, Any]:
    """Flatten emaax --at3-read-settings JSON; password stays redacted."""
    out: dict[str, Any] = {}
    for module in ("scm", "bcm", "fcm1", "fcm2"):
        _flatten_module(module, raw.get(module), out)

    idx = int(out.get("scm_charging_profile") or 0)
    profiles = out.get("scm_profiles")
    if isinstance(profiles, list) and 0 <= idx < len(profiles) and isinstance(profiles[idx], dict):
        out["scm_charging_profile_name"] = profiles[idx].get("name") or PROFILE_NAMES[idx]
    else:
        out["scm_charging_profile_name"] = PROFILE_NAMES[idx] if 0 <= idx < len(PROFILE_NAMES) else str(idx)

    out["online"] = True
    out["updated"] = _now()
    out["source"] = "emaax-usb"
    return out


class MqttPublisher:
    """Publish one retained JSON message per call via mosquitto_pub."""

    def __init__(self, secrets: dict[str, str], prefix: str, dry_run: bool = False) -> None:
        self.broker = secrets.get("mqtt_broker", "192.168.0.20")
        self.prefix = prefix.rstrip("/")
        self.dry_run = dry_run
        self.bin = shutil.which("mosquitto_pub") or "/opt/homebrew/bin/mosquitto_pub"
        self.tmp_dir: str | None = None
        if not dry_run:
            if not os.path.exists(self.bin):
                raise BridgeError("mosquitto_pub not found (install mosquitto or put it on PATH)")
            self.tmp_dir = tempfile.mkdtemp(prefix="emaax-bridge-")
            os.chmod(self.tmp_dir, 0o700)
            cfg = Path(self.tmp_dir) / "mosquitto_pub"
            lines = []
            if secrets.get("mqtt_username"):
                lines.append(f"-u {secrets['mqtt_username']}")
            if secrets.get("mqtt_password"):
                lines.append(f"-P {secrets['mqtt_password']}")
            cfg.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            os.chmod(cfg, 0o600)

    def publish(self, topic: str, payload: str | dict[str, Any], retain: bool = True) -> None:
        full_topic = f"{self.prefix}/{topic}"
        text = payload if isinstance(payload, str) else json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        if self.dry_run:
            print(json.dumps({"topic": full_topic, "payload": payload}, indent=2, ensure_ascii=False))
            return
        env = os.environ.copy()
        env["XDG_CONFIG_HOME"] = self.tmp_dir or ""
        cmd = [self.bin, "-h", self.broker, "-p", str(MQTT_PORT), "-q", "1", "-t", full_topic, "-m", text]
        if retain:
            cmd.append("-r")
        try:
            proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=10, check=False)
        except subprocess.TimeoutExpired as exc:
            raise BridgeError(f"MQTT publish {full_topic} timed out") from exc
        if proc.returncode != 0:
            lines = (proc.stderr or proc.stdout or "").strip().splitlines()
            reason = self._broker_unreachable() or (lines[-1][:180] if lines else f"exit {proc.returncode}")
            raise BridgeError(f"MQTT publish {full_topic} failed: {reason}")

    def _broker_unreachable(self) -> str | None:
        """mosquitto_pub 2.x prints "Bad file descriptor" for every connect failure,
        so probe the broker once to report the real socket error."""
        try:
            socket.create_connection((self.broker, MQTT_PORT), timeout=3).close()
        except OSError as exc:
            reason = f"broker {self.broker}:{MQTT_PORT} unreachable: {exc.strerror or exc}"
            if exc.errno == errno.EHOSTUNREACH and sys.platform == "darwin":
                reason += (" (on the boat LAN this is macOS Local Network privacy: allow the app that runs"
                           " the bridge in System Settings > Privacy & Security > Local Network)")
            return reason
        return None

    def close(self) -> None:
        if self.tmp_dir:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
            self.tmp_dir = None


_warned: dict[str, str] = {}


def _warn(key: str, msg: str | None) -> None:
    """Log a failure once per change and once on recovery (msg None), so the
    service log does not repeat the same line every poll."""
    if _warned.get(key) == msg:
        return
    if msg is None:
        print(f"{_now()} emaax-bridge: {key} recovered", file=sys.stderr)
        del _warned[key]
    else:
        print(f"{_now()} emaax-bridge: {key} failed: {msg}", file=sys.stderr)
        _warned[key] = msg


def _publish_offline(publisher: MqttPublisher, topic: str, last: dict[str, Any], exc: BridgeError) -> str:
    """Publish the last values marked offline; return the message to log."""
    offline = dict(last)
    offline["online"] = False
    offline["updated"] = _now()
    offline["error"] = str(exc)
    try:
        publisher.publish(topic, offline)
    except BridgeError as pub_exc:
        if str(pub_exc) != str(exc):
            return f"{exc}; offline publish: {pub_exc}"
    return str(exc)


def poll_state(emaax_bin: Path, publisher: MqttPublisher, last: dict[str, Any]) -> bool:
    try:
        raw = _run_json(emaax_bin, "--at3-read-state", 10.0)
        state = normalize_state(raw)
        last.clear()
        last.update(state)
        publisher.publish("state", state)
        _warn("state", None)
        return True
    except BridgeError as exc:
        _warn("state", _publish_offline(publisher, "state", last, exc))
        return False


def poll_settings(emaax_bin: Path, publisher: MqttPublisher, last: dict[str, Any]) -> bool:
    try:
        raw = _run_json(emaax_bin, "--at3-read-settings", 15.0)
        settings = normalize_settings(raw)
        last.clear()
        last.update(settings)
        publisher.publish("settings", settings)
        _warn("settings", None)
        return True
    except BridgeError as exc:
        _warn("settings", _publish_offline(publisher, "settings", last, exc))
        return False


def _stop(signum: int, frame: Any) -> None:
    raise KeyboardInterrupt


def main(argv: list[str] | None = None) -> int:
    # launchd stops the service with SIGTERM: exit as on Ctrl-C, so the offline
    # state is published and the credentials dir is removed.
    signal.signal(signal.SIGTERM, _stop)
    parser = argparse.ArgumentParser(description="Bridge E-MAAX AT3 USB state/settings to HA MQTT")
    parser.add_argument("--once", action="store_true", help="read state + settings once, then exit")
    parser.add_argument("--print", dest="dry_run", action="store_true", help="print payloads instead of publishing")
    parser.add_argument("--emaax-bin", default=os.environ.get("EMAAX_BIN") or str(DEFAULT_EMAAX))
    parser.add_argument("--secrets", default=os.environ.get("SISU_SECRETS") or str(DEFAULT_SECRETS))
    parser.add_argument("--topic-prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--state-interval", type=float, default=float(os.environ.get("EMAAX_STATE_INTERVAL", "5")))
    parser.add_argument("--settings-interval", type=float, default=float(os.environ.get("EMAAX_SETTINGS_INTERVAL", "60")))
    args = parser.parse_args(argv)

    emaax_bin = Path(args.emaax_bin)
    secrets = {} if args.dry_run else load_secrets(Path(args.secrets))
    publisher = MqttPublisher(secrets, args.topic_prefix, dry_run=args.dry_run)
    state: dict[str, Any] = {}
    settings: dict[str, Any] = {}
    ok = True

    try:
        if args.once:
            ok = poll_state(emaax_bin, publisher, state) & poll_settings(emaax_bin, publisher, settings)
            return 0 if ok else 1

        next_state = 0.0
        next_settings = 0.0
        while True:
            now = time.monotonic()
            if now >= next_state:
                poll_state(emaax_bin, publisher, state)
                next_state = time.monotonic() + max(1.0, args.state_interval)
            if now >= next_settings:
                poll_settings(emaax_bin, publisher, settings)
                next_settings = time.monotonic() + max(5.0, args.settings_interval)
            wake = min(next_state, next_settings)
            time.sleep(max(0.05, wake - time.monotonic()))
    except KeyboardInterrupt:
        return 0
    finally:
        if not args.once and state:
            offline = dict(state)
            offline["online"] = False
            offline["updated"] = _now()
            offline["error"] = "bridge stopped"
            try:
                publisher.publish("state", offline)
            except BridgeError:
                pass
        publisher.close()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BridgeError as exc:
        print(f"emaax-bridge: {exc}", file=sys.stderr)
        sys.exit(1)
