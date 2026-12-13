# Mode: data

The data pipeline: MQTT kernel `sisu/v1` (Mosquitto on HA Green), NMEA ingest (YDWG + DataHub), the HA → MQTT republish map, Signal K on the F8, and InfluxDB + Grafana trending. Aliases `signalk`, `mqtt`, `nmea`, `influx`, `grafana`.

Stack: ESP (Sisu-IoT) → HA Green (ESPHome API + Mosquitto `sisu/v1`) → Signal K on the F8; HA writes Influx on the F8, Grafana reads it. Spectra is LAN-side (`.25`), not an IoT ESP.

## Rules

- **Renames (rule 3):** plan the cascade before coding, `.ai_context/data_flow.md` § When changing the pipeline. `automations.yaml` and `signalk-mqtt-sensors.json` are single-owner hotspots and a bad pair: one claim at a time.
- **Sources (rule 11):** `.ai_context/sources.md` (kernel contract, instrument rate, `Sisu_1m` view).
- **SK plugin-config credentials** have no `!secret`: `scripts/signalk-inject-mqtt-creds.sh` writes them locally (#74). Never commit after running it; `git checkout -- <path>` restores the safe baseline (`.ai_context/secrets.md` § Signal K plugin-config credentials).
- Names: `.ai_context/naming.md` §10 MQTT, §11 Signal K, §12 NMEA 2000.
- Deploy and live check: `skills/do-issue/SKILL.md` §6 (a changed topic gets one test publish; a `signalk/**` change is confirmed in the F8's SK REST API).

## Open (task → start here)

| Task | Open | Source first |
| --- | --- | --- |
| MQTT / Signal K | `.ai_context/data_flow.md`, `.ai_context/risks.md` | `homeassistant/automations.yaml` |
| NMEA / YDWG / DataHub | `.ai_context/sources.md`, `.ai_context/data_flow.md` § Kernel ingest | `nmea_wind_daemon.py`, `nmea_gateways.py`, `packages/source_health.yaml` |
| New quantity / source / ingest | `.ai_context/sources.md` | — |
| Trending / InfluxDB / Grafana dashboards | `.ai_context/data_flow.md` § Trending pipeline | `packages/trending_influxdb.yaml`, `grafana-provisioning/` |

## Paths (under `homeassistant/`)

| What | Where |
| --- | --- |
| MQTT republish of alternator metrics | `automations.yaml` |
| Kernel ingest (YDWG + DataHub → `sisu/v1`) | `nmea_wind_daemon/nmea_wind_daemon.py` |
| Local Supervisor add-on (#57), slug `local_sisu_nmea_ingest` | `addons/sisu_nmea_ingest/` |
| Shared NMEA 0183 parse (bind-mounted into ingest) | `python_scripts/nmea_gateways.py` |
| Source chips + canonical `sensor.nmea_*` from `sisu/v1` | `packages/source_health.yaml` |
| Recreate `core_mosquitto` `logins:` + the ingest add-on | `../scripts/ha-kernel-mqtt.sh` |
| SK providers incl. YDWG + DataHub TCP | `signalk/settings.json` |
| SK MQTT path map | `signalk/plugin-config-data/signalk-mqtt-sensors.json` |
| HA → InfluxDB wiring | `packages/trending_influxdb.yaml` |
| Influx Flux tasks `sisu_raw_mirror`, `sisu_1m` (#47) | `influx-tasks/` |
| Grafana datasource + dashboards (file-provisioned) | `grafana-provisioning/` |
