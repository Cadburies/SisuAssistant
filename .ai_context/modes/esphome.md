# Mode: esphome

ESPHome firmware for the ESP32 devices on SisuIoT: alternator control, tank levels, freezer controller and display, saloon display, anchor tension, bench board. Issue labels `firmware`, `safety-critical`. Board hardware is `marineboard` mode; the HA entities they feed are `homeassistant` mode.

## Rules

- Hard ceilings live only in `packages/marine_alternator.yaml` (rule 2).
- **Shadow (rule 8):** the first vessel flash is shadow; production field YAML only after shadow commission (`INSTALLATION.md` §6.4). Lab work uses `bench_marine_board.yaml` (rule 6).
- A v1.9 board in hand → also `marineboard` mode (temp fixes).
- IDs and names: `.ai_context/naming.md` §8. A new quantity: `.ai_context/sources.md`.

## Now

- Freezer runs manually. Firmware **#221** is full speed or stop (coil off = 3,500 rpm on U12 NC); NC wiring is for a board flashed with #221. Do not OTA.
- Alt shadow **#11** waits for the v1.9 boards; RPM pulse bench check joins #11. Then **#2** tank cal → **#8** Spectra 95% once a levels board exists. No T8 lab board.
- Watermaker phases **#202–#204** (manual flush → Marine Board flush → own sensors in shadow), plan `MarineBoard/v2.0/Documentation/Spectra-Replacement-Plan.md`.
- Saloon display `.45` is live. Parked: **#19** INA226 Alert fast path (v2.0 wires U2 Alert to GPIO16; the code waits for a built v2.0 board, #274), **#34** load cell in transit. Device auth **#208/#222** is human-gated.

## Open (task → start here)

| Task | Open | Source first |
| --- | --- | --- |
| Alternator PID / charge / safety | `.ai_context/safety.md`, `.ai_context/risks.md` | `packages/marine_alternator.yaml` + `homeassistant/docs/ALTERNATOR_LIMITS.md` |
| Shadow / PI tune | `.ai_context/safety.md` | `INSTALLATION.md` §6.4, `homeassistant/docs/ALTERNATOR_TUNING.md` |
| Levels / tanks | `.ai_context/safety.md` | `waterlevels.yaml` |
| Freezer | `MarineBoard/v2.0/Documentation/Freezer-Replacement-Plan.md` | `freezer_marineboard.yaml`, `freezer_display.yaml` |
| Watermaker controller / run monitor | `MarineBoard/v2.0/Documentation/Spectra-Replacement-Plan.md` | `homeassistant/docs/SpectraControl.md`, `homeassistant/packages/spectra_newport.yaml` |
| Saloon display | `.ai_context/displays.md` | `saloon_display.yaml` |
| Device web_server REST | — | `scripts/esphome_web_client.py` |

## Paths (under `homeassistant/esphome/`)

| What | Where |
| --- | --- |
| Alternator control + hard ceilings | `packages/marine_alternator.yaml` |
| Shared Marine Board (Wi‑Fi, API, INA226 bus, buzzer, LED) | `packages/marine_board_base.yaml` |
| Port / Starboard entry (`.41` / `.42`) | `alternatorport.yaml`, `alternatorstarboard.yaml` |
| Levels + `house_v` (`.43`) | `waterlevels.yaml` |
| Freezer controller `.44` / display `.47` | `freezer_marineboard.yaml` / `freezer_display.yaml` |
| Saloon display (Waveshare 4.3B, `.45`) | `saloon_display.yaml` |
| Anchor tension (planned, `.46`) | `anchortension.yaml` |

Compile and first flash over USB-C from the Mac, OTA after that; the Device Builder on HA Green builds from the pushed `/config/esphome`.
