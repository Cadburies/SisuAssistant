# Marine Board: motherboard and daughter boards plan

**Status:** plan; owner decisions recorded in §8; work tracked in #267–#274 (§7). No schematic, board, firmware or spec is changed by this file.
**Date:** 2026-12-09
**Scope:** the board after v1.9. The five v1.9 boards are frozen in [`v1.9/`](../v1.9/README.md) (tag `marineboard-v1.9`) and stay in service as they are. Their risks stay in [`temp-fix-v1.9.md`](../temp-fix-v1.9.md).
**Authority:** [`Technical Specs.md`](Technical%20Specs.md) describes the v2.0 seed design as built in the schematic and points here for the decided split. Each phase moves its part of this plan into the specs; once #269 and the daughter specs carry it, this file is deleted.

The question this plan answers: keep one Marine Board that tries to serve every role, or split it into a **motherboard** that every role uses plus a **daughter board** per role. The answer here is the split. Sections 1–7 say how to present it, what goes where, and in what order to build it.

---

## 1. Presenting the schematics and the boards

### 1.1 Today

| Item                             | State                                                                               | Problem                                                                                                   |
| -------------------------------- | ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `MarineBoard.kicad_sch`          | One flat sheet, 1.2 MB, 256 placed symbols                                          | Blocks are drawn as boxes on one page. Hard to review, hard to diff, hard to lift a block into a daughter |
| `Documentation/Schematics/*.png` | 13 hand exports, one per block, plus `chrome.png`                                   | Can lag the schematic (#177). No PDF. Duplicated in `v1.9/Schematics/`                                    |
| Board views                      | `enclosure/MarineBoard-board.step`, copper pictures from `kicad-skills/check-board` | No standard render, no interactive BOM                                                                    |
| `daughter-fridge/`               | Own project, generated schematic PDF in `docs/`                                     | Already the right shape. Use it as the model                                                              |

### 1.2 Target

One physical board is one KiCad project (as [`kicad-skills/README.md`](kicad-skills/README.md) already says). Each project uses **hierarchical sheets**, one sheet per block, under a root sheet that holds the block diagram and the sheet symbols.

**Phase 1 (#267), no electrical change.** The current design becomes 13 sheets named after the existing PNGs, so nothing new has to be learned:

```text
root sheet: block diagram + sheet symbols
├── Power and filtering 12 V / 5 V
├── Power and filtering 3V3 from 5 V
├── IO protection
├── ESP32
├── LEDs, buttons, buzzer
├── CAN interface
├── 12 V battery monitor
├── Levels monitor
├── PWM drivers
├── RPM
├── Output relay
├── Header pins
└── Test points
```

**Phase 3 (#269), the motherboard.** Levels monitor, PWM drivers, RPM and Output relay leave for their daughters (§3.3). Header pins becomes the daughter connector and watchdog sheet. A daughter project has the same root layout: the connector sheet first, then its own blocks.

### 1.3 Generated outputs

One script per project, run with `kicad-cli` 10.0.1 (`/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`). Outputs go to `<project>/docs/`, are generated only, and are never hand-edited:

| Output                                       | Command                                                    | Replaces                            |
| -------------------------------------------- | ---------------------------------------------------------- | ----------------------------------- |
| Schematic PDF, every sheet, bookmarked       | `kicad-cli sch export pdf`                                 | The 13 block PNGs                   |
| One SVG per sheet, for linking from markdown | `kicad-cli sch export svg`                                 | The 13 block PNGs                   |
| Board render, top and bottom                 | `kicad-cli pcb render`                                     | Ad hoc screenshots                  |
| Board PDF per copper layer and silkscreen    | `kicad-cli pcb export pdf`                                 | Copper pictures                     |
| BOM CSV and position file                    | `kicad-cli sch export bom`, `pcb export pos`               | Unchanged; already in `production/` |
| STEP                                         | `kicad-cli pcb export step`                                | `enclosure/MarineBoard-board.step`  |
| Interactive HTML BOM                         | InteractiveHtmlBom plugin [UNVERIFIED: not installed here] | Nothing today. Optional             |

The script name and location follow `kicad-skills/` (a `docs` command in an existing script, not a second toolchain). `Documentation/Schematics/` is deleted once the PDF and SVGs exist; `v1.9/Schematics/` stays because `v1.9/` is a frozen record.

### 1.4 The family index

[`README.md`](../README.md) gets one table and one diagram. It does not repeat any spec:

| Board                 | Role                 | Spec                                | Schematic                        | Render                     |
| --------------------- | -------------------- | ----------------------------------- | -------------------------------- | -------------------------- |
| `motherboard`         | Every role           | `Technical Specs.md`                | `motherboard/docs/…pdf`          | …                          |
| `daughter-fridge`     | Freezer              | `daughter-fridge/technical spec.md` | `daughter-fridge/docs/…pdf`      | …                          |
| `daughter-watermaker` | Spectra replacement  | …                                   | …                                | …                          |
| `daughter-alternator` | Alternator ×2        | …                                   | …                                | …                          |
| `daughter-levels`     | Water and fuel tanks | …                                   | …                                | …                          |

All five projects live in `MarineBoard/v2.0/`, the working folder for version 2.0 (#275). `motherboard/` holds the v1.10 design, moved from the old root `MarineBoard.kicad_*` and renamed; #269 reduces it. `daughter-alternator`, `daughter-watermaker` and `daughter-levels` are empty KiCad 10 scaffolds: flat sheet, library tables, PCBWay rules, and a provisional 60 × 48 mm outline at the motherboard's coordinates, inside its terminal ring, until #268 fixes it.

---

## 2. What the current schematic serves

Each v1.9 board has one role. Five boards, five roles: port alternator, starboard alternator, levels, freezer, and the planned Spectra replacement. The first three columns come from the schematic nets and the ESPHome files that use them; the Watermaker column comes from [`Documentation/Spectra-Replacement-Plan.md`](Documentation/Spectra-Replacement-Plan.md) §3.1:

| Block (refdes)                                         | Alt ×2 (`marine_alternator.yaml`) | Levels (`waterlevels.yaml`) | Freezer (`freezer_marineboard.yaml`)  | Watermaker (Spectra plan §3.1)              | Boards using it        |
| ------------------------------------------------------ | --------------------------------- | --------------------------- | ------------------------------------- | ------------------------------------------- | ---------------------- |
| Power, protection, 5 V, 3V3 (CN1, F1, F2, U1, U3, D6…) | yes                               | yes                         | yes                                   | yes                                         | 5 / 5                  |
| ESP32, USB, buttons, RGB LED, buzzer                   | yes                               | yes                         | yes                                   | yes, alarm and state                        | 5 / 5                  |
| Battery monitor U2 INA226 @ 0x40 + U4 shunt input      | current + voltage                 | house voltage               | voltage, cut-outs                     | feed pump current + supply voltage          | 5 / 5                  |
| 1-Wire TMP1 (U13, GPIO15)                              | alternator temp                   | —                           | cabinet probe                         | water + enclosure temp                      | 4 / 5                  |
| CAN (U11, D10, JP1, U7)                                | not in firmware yet               | not in firmware yet         | —                                     | optional N2K status                         | 0 / 5 today, all later |
| I²C / Qwiic CN3                                        | —                                 | —                           | —                                     | daughter board                              | 1 / 5, all later       |
| Field PWM driver (U16 opto, U23, Q4, D8, F3, CN2)      | yes                               | —                           | — (cannot switch the Danfoss loop)    | spare, deliberately unused                  | 2 / 5                  |
| RPM input (U21 opto, U22 Schmitt, GPIO4)               | yes                               | —                           | —                                     | not for flow                                | 2 / 5                  |
| ENBL opto (U14, GPIO8)                                 | yes                               | —                           | tried, cannot work (#221, G2/G3)      | Tank Full float, local hard stop            | 3 / 5                  |
| Relay (Relay1, U17 opto, Q2, F4, U12, GPIO7)           | —                                 | —                           | yes on v1.9; K4 on the daughter later | second break in the main contactor coil     | 2 / 5                  |
| 4–20 mA loops U18 @ 0x41, U19 @ 0x45 (U5, U6)          | —                                 | yes                         | —                                     | feed + boost pressure                       | 2 / 5                  |
| CN4 unprotected header                                 | —                                 | —                           | fridge daughter                       | daughter: flow pulses, heartbeat, interrupt | 2 / 5                  |

Anything every role uses stays on the motherboard, as do small, generic interfaces that more roles will use later (1-Wire, CAN, Qwiic). Role-specific front ends (field driver, optos, relay, loops) move to the daughter of each role that needs them; a block two roles need appears on both daughters.

---

## 3. The motherboard (2a)

### 3.1 Keeps

- 12 V input, reverse and surge protection, fuses, TPS5430 5 V, SY8089 3V3, USB-C diode-OR. Including the decided next-spin changes that stay on this board: #239, #240, and the watchdog half of #238 (§3.2). #237 (loop protection) goes with the loops to the levels and watermaker daughters; the field half of #238 goes to the alternator daughter.
- ESP32-S3-WROOM-2, USB, Reset, Boot, RGB LED D5, buzzer.
- CAN transceiver, ESD, termination jumper, and its field connector U7.
- Battery monitor U2 + U4 (§5).
- 1-Wire TMP1 with pull-up and ESD (one terminal).
- Qwiic CN3.
- Test points.

### 3.2 Adds

- **Daughter connector** (§6): the only path to a daughter.
- **Hardware watchdog** driving one `DAUGHTER_EN` line on the connector. The ESP must toggle a heartbeat pin; if it stops, `DAUGHTER_EN` goes low. Each daughter defines what low means (§6.3). This moves the fridge daughter's watchdog (`daughter-fridge/technical spec.md` §6.3) to the one place every daughter can use it, and gives the alternator a field fail-off that does not depend on the ESP (the aim of #238).
- An option to sense battery voltage at CN1 without wiring U4 (§5).

### 3.3 Moves off

Field PWM driver, RPM opto, ENBL opto, relay, both 4–20 mA loops, and their field connectors (CN2, U5, U6, U12, and the ENBL and RPM pins of U13; TMP1 stays), and CN4.

### 3.4 GPIO budget

Core use: 0, 1, 2, 5, 6, 15, 19, 20, 40, 41 (and EN). The connector gets the GPIOs the role firmware already uses, so a role package keeps its pin numbers: **4** (RPM), **7** (relay), **8** (ENBL), **38** (PWM), plus 9, 10, 11, 12, 13, 14, 18 (today's CN4 set). One more goes to the watchdog heartbeat. GPIO 16, 17, 21, 39, 42 stay spare. Analog inputs on a daughter use ADC1 pins (GPIO 4, 7, 8, 9, 10): ADC2 does not work with Wi-Fi on.

---

## 4. The daughter boards (2b)

| Daughter                                   | Takes from the v1.9 board                                                                                                                                                                                                       | Adds                                                                                                                                                                                                                                                    | Load power                                                           | `DAUGHTER_EN` low means                                                                 | State                                                                                                                                               |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Fridge**                                 | Relay role (now K4)                                                                                                                                                                                                             | 4 speeds, Danfoss fault input, second probe bus, C–P resistor                                                                                                                                                                                           | Signal loop only, 2 mA                                               | All of K1–K4 released: compressor runs at 3,500 rpm (the dead-ESP rule)                 | Draft 0.1 for v1.9 CN4 (#229)                                                                                                                       |
| **Watermaker**                             | On v1.9 (D5): the board's LVL1/LVL2, ENBL (Tank Full), RLY1, CN3 and CN4, as Spectra plan §3.1 says. On the motherboard those leave, so the daughter also carries 2 loops, a Tank Full opto and the second contactor-coil break | Spectra plan §3.2 in full: boost pump high-side switch ≥ 10 A with current sense, 5 protected high-side outputs, 3 dry-contact relays, 2 buffered pulse inputs, 3 opto inputs, 4 analog inputs, EZO-EC (1–2), watchdog, current-limited 5 V sensor rail | Own fused 12 V terminal                                              | Every output off: the Spectra plan §4.1 safe state                                      | Plan only. Spectra flush relay is failing, so this is the most urgent                                                                               |
| **Alternator**                             | Field PWM driver, RPM opto, ENBL opto, CN2                                                                                                                                                                                      | Nothing new; it is the v1.9 circuit moved, with the #238 enable                                                                                                                                                                                         | Own fused field terminal (field current never crosses the connector) | Field off. This is the safe direction for an alternator, so a loose daughter fails safe | Not started. Safety-critical: hard ceilings stay in `marine_alternator.yaml` and are unaffected; layout needs the extra human review in `AGENTS.md` |
| **Levels**                                 | Both 4–20 mA loops                                                                                                                                                                                                              | Up to 4 loops (INA226 at 0x41, 0x44, 0x45, 0x46…), optional resistive-sender front end for fuel                                                                                                                                                         | Loop supply from 12 V, fused on the daughter                         | Nothing to do (inputs only)                                                             | Not started. Fuel sender type is TBD (survey): 4–20 mA uses the same channel, resistive needs the extra front end                                   |
| **Environment** (temp, humidity, pressure) | —                                                                                                                                                                                                                               | No daughter. A BME280 or SHT4x on a Qwiic cable to CN3, mounted outside the sealed box so it reads the cabin and not the enclosure                                                                                                                      | —                                                                    | —                                                                                       | Firmware only                                                                                                                                       |

Rules for every daughter:

- **Load current never crosses the board-to-board connector.** A daughter that switches a load has its own fused 12 V terminal.
- A daughter carries an **ID EEPROM** (24C02 at 0x50). Firmware reads it at boot and refuses to drive outputs if the fitted daughter is not the one its role expects.
- A daughter is 2-layer unless a current path forces 4. The motherboard stays 4-layer.
- I²C addresses: 0x40 is the motherboard's; 0x50 is the ID EEPROM. Known daughter parts: INA226 (0x41–0x4F), ADS1115 (0x48–0x4B only, watermaker), TCA9535 (0x20–0x27, watermaker), Atlas EZO-EC 0x64, BME280 0x76/0x77, SHT4x 0x44. A levels-daughter INA226 must avoid 0x44 if an SHT4x is fitted and 0x48–0x4B if an ADS1115 is. #268 fixes the full map.

### 4.1 The National Luna: one goal, two steps

The goal (owner, 2026-12-09): the Marine Board replaces the **whole** National Luna controller board, the one that failed. That board read the cabinet temperature and the battery voltage, ran the thermostat, chose the speed and drove the Danfoss 101N0500. The 101N0500 compressor module stays: it is the inverter that runs the BD35F, and the Marine Board drives it through its C–T thermostat loop. The LilyGo is display only. It shows temperature, voltage and state, and sets the setpoint, mode and protection level. The Marine Board stores and applies them, so the fridge keeps running with no display and no HA.

| Step                           | Where                                                                                                | What it adds                                                                                                                                                                                                                                                       | State                                                                                                                                                                                        |
| ------------------------------ | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Marine Board alone**      | [`Documentation/Freezer-Replacement-Plan.md`](Documentation/Freezer-Replacement-Plan.md), #217, #221 | Probe on TMP1, battery voltage on U2 with Low/Med/High cut-outs, thermostat in firmware, relay NC through 1,523 Ω in the C–T loop: full speed or stop. LilyGo linked over encrypted ESP-NOW, with HA as fallback and as a second client. Q4 cannot switch the loop | Firmware done and HA deployed; not flashed; no v1.9 board fitted. The Danfoss fault input cannot work on a bare v1.9 board (#221 comment, G2/G3)                                             |
| **2. Add the fridge daughter** | [`daughter-fridge/technical spec.md`](daughter-fridge/technical%20spec.md), #229 (closed), #271      | 4 speeds via K1–K3, stop via K4, Danfoss fault input, watchdog, second probe bus, C–P resistor                                                                                                                                                                     | Schematic draft 0.1, not reviewed. M1–M3 measured (loop 2 mA, 6.88 V open). Open: battery floor resistor, watchdog timeout, shunt, assembly. Not planned: a backup thermostat for a dead ESP |

Both steps keep the same probe, battery reading and dead-ESP rule (3,500 rpm). The LilyGo settings link is encrypted ESP-NOW, not MQTT, because it must work away from the boat where there is no HA and no broker (Freezer plan § Who is in charge). On the boat, HA reads and sets everything over the ESPHome API. Under this plan, step 2 is the fridge daughter on the motherboard, with the watchdog moved to the motherboard (§3.2) and the connector changed from CN4 (§6).

**Decided (§8, D3): both.** The fridge daughter is built for the v1.9 CN4 now (as drafted) and fits the motherboard through an adapter cable, because the new pinout keeps the CN4 GPIOs (§3.4).

---

## 5. Battery monitor: motherboard (2c)

The question: is the INA226 battery monitor part of the motherboard, or part of each daughter?

**Motherboard.** Reasons:

1. **Every role uses it** (§2, 5 / 5). It is also a standing policy: all Marine Board firmware reports local house voltage for drop diagnostics (`Technical Specifications.md` §3.4).
2. **Every role's safety rule reads it:** alternator voltage ceiling and current limit, freezer cut-out and cut-in, watermaker minimum supply. A daughter that is missing or loose must not take the voltage reading with it.
3. **It is small.** U2 is an MSOP-10 with one shunt terminal (U4) and R11. Putting it on each daughter would repeat it four times and repeat the 0x40 address and calibration in every package. Where it sits is a role and connector question, not a space question.
4. **The firmware is already split this way.** `packages/marine_board_base.yaml` leaves 0x40 to the role package, so the alternator can calibrate it for its 400 A shunt and the freezer for voltage only. That stays.

Change for the motherboard: a solder jumper (or a fitted-option resistor pair) that ties SH+ and SH− to the CN1 input before the reverse diode, so a voltage-only role needs no wire on U4. The alternator leaves it open and wires its shunt. Check the jumper against the v1.9 INA226 VBUS fix before choosing.

Power and protection, the ESP32, buzzer, RGB LED and watchdog pass the same test (used by every role, small). CAN, 1-Wire and Qwiic stay by the other rule under the §2 table: small, generic interfaces that more roles will use later. Everything else in §2 moves to daughters.

---

## 6. The daughter connector and mechanics

### 6.1 Connector

| Item       | Proposal                                                                                       | Why                                                                                                                                  |
| ---------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Type       | 2×10 2.54 mm shrouded, keyed box header on the motherboard; matching socket under the daughter | Boring, cheap, hand-solderable, 2–3 A per contact, cannot be reversed. GH 1.25 mm (today's CN4) is a cable connector rated about 1 A |
| Fixing     | Four M3 standoffs through both boards                                                          | Takes vibration off the contacts                                                                                                     |
| Power pins | 3V3 ×1, 5V ×1, GND ×4                                                                          | Logic only. 12 V for loads comes from the daughter's own terminal (§4)                                                               |
| Bus pins   | SDA, SCL                                                                                       | Daughter INA226s, ID EEPROM, EZO-EC                                                                                                  |
| GPIO pins  | 4, 7, 8, 38, 9, 10, 11, 12, 13, 14, 18                                                         | Same numbers as v1.9 (§3.4)                                                                                                          |
| Control    | `DAUGHTER_EN`                                                                                  | From the watchdog (§3.2)                                                                                                             |
| Protection | Every GPIO: series resistor and ESD clamp on the motherboard                                   | CN4 has none today; a daughter cable or a fault must not kill the ESP32                                                              |

That is 20 pins exactly; the pin order is decided in the interface doc (§7, phase 2).

### 6.2 Space

The 83 × 67.5 mm board is 4-layer and densely placed. Footprint extents in `MarineBoard.kicad_pcb` overlap and some parts have no courtyard, so this plan does not quote a fill percentage or an area saving. Relative sizes are enough to decide:

| Block                                                        | Size on the board     |
| ------------------------------------------------------------ | --------------------- |
| ESP32 module with its antenna keep-out, USB-C                | Largest. Stays        |
| Power, protection, 5 V and 3V3 converters                    | Large. Stays          |
| Relay (SRD, about 19 × 15.5 mm) and its terminal             | Large. Moves off      |
| Field driver: Q4 and D8 (both D²PAK-class), F3, U23, CN2     | Large. Moves off      |
| Field terminal blocks U5, U6, U12, U13 (U7 is CAN and stays) | Medium. Most move off |
| Optos, CAN, INA226s, 1-Wire                                  | Small                 |

The two largest blocks that move off (relay and field driver) should be bigger than everything added: the 2×10 header, the watchdog, the CN1 sense jumper and the #239/#240 parts [INFERENCE: from part sizes, not a placement]. Confirm in phase 3 by placing them. So:

- **Superseded in layout:** the plan was to keep the 83 × 67.5 mm outline so the enclosure carried over. The motherboard layout settled on **52.25 × 67.5 mm** with new hole positions (`daughter-interface.md` §6), so `enclosure/` is still sized for the v1.9 board and has to be re-fitted (`Technical Specs.md` § Enclosure).
- **One daughter outline for every role**: shortened at the ESP32 end so the daughter never covers the antenna, and clear of the motherboard screw terminals that stay (CN1, U4, U7, U13) so their screws can still be reached. The enclosure lid gets one extra height option for the stack. The fridge daughter's box decision (§12.3 in its spec) was revisited against this: it stacks (owner 2026-12-16, #311).
- **Stack height:** CN1 is about 10 mm tall (its 3D model), L5 3.8 mm, the RVT 0605 electrolytics C15 and C20 5.4 mm (the 0605 in the part number is 6.3 mm × 5.4 mm). A daughter over CN1 would clear it by about 1 mm on a standard 11 mm socket stack, so the outline keeps out of the terminal row instead of relying on height. #268 sets the stack and the outline.
- **Daughters are panelised together** at PCBWay to share set-up cost.

---

## 7. Order of work

Each phase is its own GitHub issue with real Touches. The v1.9 folder is never touched.

| Phase | Issue | Work                                                                                                                                                                                   | Acceptance                                                                                                            | Blocks                |
| ----- | ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | --------------------- |
| 0     | —     | Owner decisions D1–D6 (§8)                                                                                                                                                             | Done 2026-12-09. This file is deleted once the specs it fed carry the decisions                                       | —                     |
| 1     | #267  | **Presentation, no electrical change.** Split `MarineBoard.kicad_sch` into the hierarchical sheets of §1.2. Add the docs script (§1.3). Replace `Documentation/Schematics/`            | Netlist before and after identical; copper unchanged; ERC baseline holds; README table in place                       | 3, alternator, levels |
| 2     | #268  | **Interface contract.** `MarineBoard/v2.0/daughter-interface.md`: connector, pin order, protection, power budget, `DAUGHTER_EN` rules, ID EEPROM format, I²C map, outline, v1.9 CN4 adapter | Owner approved                                                                                                        | 3, 4                  |
| 3     | #269  | **Motherboard schematic (2a).** Remove §3.3 blocks, add §3.2, resolve or defer the next-spin issues that stay on it                                                                    | ERC 0; `Technical Specs.md` describes the motherboard and lists daughters by link only                                | 5                     |
| 4     | #270  | **Watermaker daughter**, built for v1.9 first (D5)                                                                                                                                     | ERC 0; spec; owner review before layout                                                                               | —                     |
| 4     | #271  | **Fridge daughter**, v1.9 CN4 and motherboard (D3, D4)                                                                                                                                 | Reviewed schematic and layout; failure table on both boards                                                           | —                     |
| 4     | #272  | **Alternator daughter** (D2), safety-critical                                                                                                                                          | ERC 0; failure table; EE and owner sign-off                                                                           | 5                     |
| 4     | #273  | **Levels daughter**, water and fuel                                                                                                                                                    | ERC 0; fuel sender surveyed                                                                                           | —                     |
| 5     | #274  | Layout, fab package, bring-up, firmware split; split per board when it starts                                                                                                          | `verify.sh` green; bench bring-up on `bench_marine_board.yaml`; alternator shadow commission (`INSTALLATION.md` §6.4) | —                     |

Docs that change with phase 3 and 4: `Technical Specs.md`, `README.md` here, root `README.md`, `Technical Specifications.md`, `INSTALLATION.md`, and the hardware-role table in `AGENTS.md` (governance: owner approval). The board version is set when the motherboard is ordered, not before (AGENTS rule 18).

Phase 1 is worth doing even if the split is never built: it makes the current design readable and makes every later phase a move of a sheet instead of a redraw. The `kicad-skills` scripts refuse to write `MarineBoard.kicad_sch`, so phase 1 is done in the KiCad editor by hand, with the netlist diff as the check.

---

## 8. Owner decisions

Decided by the owner on 2026-12-09, all as recommended.

| #   | Decision                                                                       | Decided                                                                                                                                                   |
| --- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1  | Motherboard + daughters, or one board for all                                  | Motherboard + daughters (§2)                                                                                                                              |
| D2  | Alternator driver on a daughter, or kept on the motherboard as a fitted option | Daughter: it fails safe when unplugged, its heat leaves the ESP32, and 3 of 5 boards do not need it                                                       |
| D3  | Fridge daughter for v1.9 CN4 now, the new connector later, or both             | Both: build for v1.9 CN4 now (the fridge is manual today); the new connector keeps the CN4 GPIO numbers so the same daughter fits through an adapter      |
| D4  | Watchdog on the motherboard                                                    | Yes (§3.2). A daughter built for v1.9 (D3, D5) keeps its own watchdog, because a v1.9 board has none; on the motherboard that watchdog is a fitted option |
| D5  | Watermaker daughter first, on v1.9 (CN4 + Qwiic) before any motherboard exists | Yes. It needs more GPIO than CN4 has, so slow outputs go through an I²C expander gated by the daughter's own watchdog                                     |
| D6  | Battery voltage-only jumper at CN1 (§5)                                        | Yes                                                                                                                                                       |
