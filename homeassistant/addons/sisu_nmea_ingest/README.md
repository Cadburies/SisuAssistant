# Sisu NMEA ingest (local add-on)

Dual-listen YDWG + DataHub → MQTT `sisu/v1`. Replaces the ad-hoc `sisu-nmea-ingest` container so Supervisor stays supported (#57).

**Source of the daemon:** `homeassistant/nmea_wind_daemon/nmea_wind_daemon.py` — `./scripts/ha-kernel-mqtt.sh` copies it here on Green before build. Parser is `/config/python_scripts/nmea_gateways.py` via `homeassistant_config` map.

**Test before deploying a daemon change:** `python3 scripts/test_nmea_wind_daemon.py` runs the daemon against fake gateways (unreachable, mute, streaming); no broker needed.

**Bring-up:** `./scripts/ha-kernel-mqtt.sh` (also sets `core_mosquitto` `logins:`). It rebuilds the add-on in place (`ha addons rebuild`), which picks up Dockerfile, `requirements.txt`, `run.py` and daemon changes. Leave `version` in `config.yaml` alone: after a bump, Supervisor refuses the rebuild ("use Update instead") and the script stops before it sets the options and starts the add-on.
