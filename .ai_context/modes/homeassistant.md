# Mode: homeassistant

Home Assistant on HA Green (`192.168.0.20`): config entry, packages, dashboards, python_scripts, Spectra and Victron GX bridges, cameras, tides and weather. Issue label `ha`. The MQTT kernel, NMEA ingest, republish map and Signal K are `data` mode.

## Rules

- Entity renames cascade HA → MQTT → Signal K (`AGENTS.md` rule 3). A new quantity or source follows `.ai_context/sources.md`; a new entity name follows `.ai_context/naming.md` §9.
- A UI edit on the box to a YAML-backed file is pulled into the Mac first (rule 12). The built-in **Map** dashboard is the only UI-storage exception.
- Deploy: `skills/do-issue/SKILL.md` §6 HA Green. A scoped `*.reload` first; a Core restart (new package file, `homeassistant:` block, new integration) is safe without asking.

## Now

- Vessel-gated: **#172** devices offline. Waiting on other issues: **#163** (ids confirm when #11/#2/#172 devices register), **#9** Spectra soak (after #300), **#300** autorun from the Autostore screen (agent work; live box read from history).
- **#265** 100% email: SoC ≥ 99.9% or house V ≥ 14.0 V; re-arm at SoC ≤ 90% or V ≤ 13.2 V for 15 min. **#68/#69** wait on #11. **#196** time to 20/10 %.

## Open (task → start here)

| Task | Open | Source first |
| --- | --- | --- |
| Dashboards / Overview | `.ai_context/displays.md` | `configuration.yaml`, `ui-lovelace.yaml` |
| Alternator gauges / setpoints | `.ai_context/safety.md` | `dashboards/alternators.yaml` |
| Spectra / water | `.ai_context/sources.md`, `.ai_context/data_flow.md` § Spectra pipeline | `python_scripts/spectra_ws.py`, `packages/spectra_newport.yaml`, `docs/SpectraControl.md` |
| Tides / weather / air+water temp | `.ai_context/data_flow.md` § Tides | `packages/marine_environment.yaml`, `python_scripts/tides_noaa.py` |
| Helm route ETA | — | `packages/signalk_course.yaml`, `python_scripts/signalk_course.py` |
| Cameras | — | `packages/sv3c_aft_camera.yaml`, `sv3c_forward_camera.yaml` |

## Paths (under `homeassistant/`)

| What | Where |
| --- | --- |
| HA entry; Lovelace dashboards + `resource_mode: yaml` | `configuration.yaml` |
| Vessel **Sisu** board (zones + live tiles) | `ui-lovelace.yaml` |
| Engine, Alternators, Power, Water, Helm, Weather TWD | `dashboards/*.yaml` |
| E-MAAX AT3 legacy regulator (Mac USB → MQTT) | `packages/emaax.yaml`, `dashboards/emaax.yaml` · Mac: `scripts/emaax_bridge.py` |
| Combined I/P, board-online, charge summary | `packages/alternator_helpers.yaml` |
| Victron GX bridge | `packages/victron_gx.yaml`, `python_scripts/victron_gx.py` |
| Spectra bridge (entities, autorun, auto-stop) | `packages/spectra_newport.yaml`, `python_scripts/spectra_ws.py` |
| SV3C ONVIF cameras (Off/On/Sentry, motion → photo burst) | `packages/sv3c_*_camera.yaml` |
| Alternator limits (3 layers, authoritative) | `docs/ALTERNATOR_LIMITS.md` |
