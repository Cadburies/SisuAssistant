# INDEX — Sisu AI context

> Router. Read in full once per session, then the primary mode file; more on demand. Rules and gates: **`AGENTS.md`**.

## Modes

The first user message picks the primary mode: read its file up front and open the first reply with `Mode: <name>`. Everything else loads on demand.

| Mode (aliases) | First message names | File |
| --- | --- | --- |
| `marineboard` (`board`, `kicad`) | Marine Board hardware, KiCad, schematic, PCB, footprint, BOM, PCBWay, LCSC, enclosure, daughter board, connector, fuse, v1.9 temp fix | [`modes/marineboard.md`](modes/marineboard.md) |
| `esphome` (`esp32`, `firmware`) | ESPHome, ESP32, firmware, flash, OTA, alternator control, shadow, tank levels, freezer or fridge controller, LilyGo, saloon display, GPIO | [`modes/esphome.md`](modes/esphome.md) |
| `homeassistant` (`ha`) | Home Assistant, dashboard, Lovelace, card, automation, package, template, Spectra, watermaker, Victron, cameras, tides, weather | [`modes/homeassistant.md`](modes/homeassistant.md) |
| `data` (`signalk`, `mqtt`, `nmea`, `influx`, `grafana`) | Signal K, MQTT, `sisu/v1`, NMEA, YDWG, DataHub, InfluxDB, Grafana, trending, source priority | [`modes/data.md`](modes/data.md) |
| `sisu-nav` (`nav`) | Sisu Nav, chart, tiles, Navionics, map layer, plugin, weather routing, AIS, windex, radar, sonar, Follow me | [`modes/sisu-nav.md`](modes/sisu-nav.md) |
| `ops` (`network`, `security`, `f8`, `deploy`) | network, router, IP, F8, TNAS, Docker, deploy, drift, SSH, secrets, cyber-check, CI | [`modes/ops.md`](modes/ops.md) |
| `general` | backlog, "next issue", agent docs and skills, none of the above | § General below |

1. **Explicit prefix wins:** `mode: nav …`, `[nav] …` or `nav: …`, with a mode name or alias.
2. **"Do issue #N"** → the mode of most of N's Touches paths (table below).
3. **Otherwise** the row with the most matches; a cross-mode topic starts from the mode the message stresses.
4. **Expand on demand.** When the task needs another subproject's facts (hardware I/O, sensors, firmware timing, HA entities, data paths) for a complete answer, read that mode's file and the docs it points to, and say `Mode: +<name>`. Gather what the task and its likely next steps need. Read each file once.

Cross-mode topics:

| Topic | Modes |
| --- | --- |
| Watermaker (run monitor, flush, Spectra replacement) | `marineboard` I/O + sensors · `esphome` firmware + timing · `homeassistant` Spectra bridge + dashboards |
| Freezer / fridge | `marineboard` · `esphome` · `homeassistant` |
| Alternators, tanks / levels | `esphome` · `marineboard` · `homeassistant` · `data` (MQTT → SK) |
| Radar / sonar / Axiom | `sisu-nav` · `marineboard` · `data` |
| A new quantity end to end | its source mode · `homeassistant` · `data` |

Path → mode, first match wins (Touches, diffs, the reviewer):

| Path | Mode |
| --- | --- |
| `MarineBoard/**`, `scripts/marineboard-version-bump.py` | `marineboard` |
| `homeassistant/esphome/**`, `scripts/esphome_web_client.py` | `esphome` |
| `homeassistant/{signalk,grafana*,influx*,mosquitto,nmea_wind_daemon,addons}/**`; `homeassistant/{automations.yaml,packages/source_health.yaml,packages/trending_influxdb.yaml,python_scripts/nmea_gateways.py}`; `scripts/{signalk-inject-mqtt-creds,ha-kernel-mqtt}.sh` | `data` |
| `homeassistant/docker-compose*.yml`, `NETWORK.md`, `OPS.md`, `SECURITY.md`, `scripts/**`, `.github/**`, `.githooks/**`, `.claude/**` | `ops` |
| other `homeassistant/**` | `homeassistant` |
| `sisu-nav/**` | `sisu-nav` |
| `AGENTS.md`, `skills/**`, `.ai_context/**`, root docs | `general` |

## NEXT

1. **Backlog:** `gh issue list --state open`. Domain state: each mode file's `## Now`.
2. **P1 #175:** rotate the shared password + Azure key (human). **P1 #278:** alternator field return through the ribbon (`needs-human`). **P1 #344:** YDWG, DataHub and the saloon display have been off SisuIoT since 15 Dec, so no NMEA data reaches HA, Signal K or Grafana (router admin, `needs-human`).
3. **Marine Board v2.0 layout:** all four daughters placed (#318); watermaker enclosure closed (#316). Owner routing; the motherboard needs Update PCB from Schematic first (parts and footprints from #19, #242, #243, #314, #324).
4. **No Marine Board aboard**; v1.9 pending. **#265** 100% email re-arms at 90% / 13.2 V, not at 14 V. F8 live (**#6**): `OPS.md` §7.

Before ending a session, update the touched mode's `## Now` and this NEXT (≤6 lines each).

## General

| Task type | Open | Source first |
| --- | --- | --- |
| Physical install / wiring | — | **`INSTALLATION.md`** (the section) |
| Find / reach / exercise a feature | `grep -ril <word> .ai_context/feature_map` → read that one file | its `<feature>.sh` |
| Bug from backlog | matching issue + `risks.md` | paths in **Touches** → their mode |

## Load

Up front: this file + the primary mode file. On demand: other mode files, the warm-file sections and docs a mode names. **Never session-load:** `.ai_context/archive/*`, `.ai_context/feature_map/` (grep only), full long specs, `node_modules`. Open backlog = **GitHub Issues only**.
