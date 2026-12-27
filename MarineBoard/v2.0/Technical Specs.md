# Sisu Marine Board — Technical Specification

**Board Name:** Sisu Marine Board — ESP32-S3 IoT Control Board  
**Version:** 2.0  
**Date:** Dec 2026  
**Status:** **v2.0 design — no board in production yet.** Working folder: `MarineBoard/v2.0/`. The five production boards are **v1.9** (PCBWay `W831004AS1P18`, silk v1.9); their design and fab package are archived in [`v1.9/`](../v1.9), with the [frozen release identity](../v1.9/README.md). The root `production/` package remains the v1.9 order package; do not rebuild it for v2.0; `fab_package.py` writes the v2.0 package into `motherboard/production/`. `Documentation/*.png` can lag — the schematic wins

**Prototype:** v1.00, retired 2026-10-20 (U3 failed) — see *v1.00 prototype (retired)*  
**Audience:** Firmware (Sisu Mate / ESPHome / ESP-IDF), bring-up, and AI agents

A marine-grade ESP32-S3 motherboard for 12 V vessel applications: Wi-Fi/BLE, CAN (NMEA 2000 / SeaTalkNG class), battery-shunt monitoring, 1-Wire, Qwiic, and a 2×10 daughter connector with a hardware watchdog enable. Role I/O — field PWM, relay, opto inputs, level loops, fridge and watermaker outputs — is on per-role daughter boards. Not a display board: the UI stays on HA / Signal K.

## Version state

This document describes the **current v2.0 motherboard**, whose working folder is `MarineBoard/v2.0/`. There is no v2.0 production board. The five physical boards are **v1.9**. The `motherboard/` project started as a copy of the v1.10 design (same copper as v1.9) and was reduced to the motherboard in #269; v1.9 circuits that moved to a daughter are described in that daughter's spec, not here.

| Version       | Physical state                      | Authority                                                                                                                         |
| ------------- | ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| **v1.9**      | five boards, PCBWay `W831004AS1P18` | [`v1.9/README.md`](../v1.9/README.md) for identity; [`temp-fix-v1.9.md`](../temp-fix-v1.9.md) for test actions and accepted risks |
| **v1.10**     | label retired, no board             | became v2.0 on 2026-12-09; its files seeded `motherboard/`                                                                        |
| **v2.0**      | source only, no board               | this document and `MarineBoard/v2.0/`; fixes to v1.9 faults in [§ Design decisions](#design-decisions-since-v19) (**not fitted on v1.9**) |

A v1.9 question is answered from the v1.9 archive plus `temp-fix-v1.9.md`, not from the current design alone. The version-routing index is in [`README.md`](../README.md#version-routing).

## Main board and daughter boards

The motherboard carries power and protection, the ESP32-S3, CAN, the battery monitor, 1-Wire, Qwiic, the watchdog and the daughter connector `J1`. Each role's I/O is on its own daughter board, with its own folder and spec. The connector, power budget and `DAUGHTER_EN` contract are [`daughter-interface.md`](daughter-interface.md). If a daughter function moves onto the motherboard, record it here and in that daughter's spec in the same change; do not fork or copy a spec.

| Daughter   | Role                                                         | Spec                                                                          |
| ---------- | ------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| Alternator | Field PWM driver, RPM and ENBL optos (#272)                  | [`daughter-alternator/technical spec.md`](daughter-alternator/technical%20spec.md) |
| Levels     | 4–20 mA tank loops with per-loop protection (#273)           | [`daughter-levels/technical spec.md`](daughter-levels/technical%20spec.md)         |
| Fridge     | Compressor speed and relays (#271)                           | [`daughter-fridge/technical spec.md`](daughter-fridge/technical%20spec.md)         |
| Watermaker | Spectra pump/valve outputs, pressure and flow inputs (#270)  | [`daughter-watermaker/technical spec.md`](daughter-watermaker/technical%20spec.md) |

**Decided 2026-12-09 (#269):** the plan, owner decisions and phase issues (#267–#274) are in [`mother-daughter-plan.md`](mother-daughter-plan.md). The schematic is [`motherboard/motherboard.kicad_sch`](motherboard/motherboard.kicad_sch) with one sub-sheet per block in `motherboard/sheets/`; the PDF is `motherboard/docs/motherboard-schematic.pdf`. The sheets were first generated from `motherboard/draft_nets.py` and have since been edited in KiCad, so that file is stale: do not regenerate. Layout is with the owner: parts are placed on the 52.25 × 67.5 mm outline, tracks are not routed, and the right-angle `J1` header and the daughters' `LP1` follow the placement in `daughter-interface.md` §6.

| Sheet             | Contents                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `power`           | U5 battery inlet (CN1 on v1.9), inlet TVS D50 (#239), D14, F1, D6, 12 V filter damped by C15/R11 (#314), TPS5430 5 V buck with ENA floating and TP7 on it (#299), F2 2 A. The unused `+12V` rail (L4, C13, C14, TP2) is deleted (#281). USB-C PD 15 V input (#324): J3, D73 SMBJ20A, U55 CH224A (R80 56 kΩ asks for 15 V), U56 TPS26600 eFuse held off by Q4 until U55 reports power good and then on only inside its UVLO/OVP window (10.9 V / 17.4 V typical), D74 SS34 from `VIN_PD` into `VIN_RP` |
| `rail_3v3`        | SY8089 3.3 V buck with L1 XGL4020-102MEC, C4/C8 CL31A226KAHNNNE 1206, R8 22.1 k, C6 22 pF (#243); outlet PPTCs F5 (`+3V3_OUT`), F6 (`+3V3_DTR`), F7 (`+5V_DTR`) (#246)                                                                                                                                                                                                                                                                                                                             |
| `esp32`           | ESP32-S3, USB-C `J2` with VBUS TVS D22 and eFuse U54 (#242), Reset/Flash, WS2812 D5, buzzer with Q3 MMBT5551 (#239), UART0 pads TP8/TP9 (#247). **No separate power LED:** `D16`/`R33` were deleted in Dec 2026 and the WS2812 `D5` carries both the status and the power indication                                                                                                                                                                                                                                                                                                                                                                   |
| `can`             | SN65HVD230, choke, PESD1CAN, JP4 termination, U7                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `battery_monitor` | INA226 U2 with its Alert on GPIO16 (`INA_ALERT`, R75 10 kΩ pull-up, #19), shunt terminal U4, solder jumpers JP2 (`+12V BAT` to `SH+`) and JP3 (`SH+` to `SH-`): close both to read the U5 battery-inlet voltage with no shunt wired (D6); open both when U4 is wired                                                                                                                                                                                                                         |
| `io`              | I²C series resistors, pull-ups and ESD, Qwiic CN3, 1-Wire U13 (now +3V3_OUT / TMP1 / GND). The aux power port U9 and its F8 PPTC are removed (#301)                                                                                                                                                                                                                                                                                                                                                                         |
| `daughter`        | J1 2×10 daughter connector per [`daughter-interface.md`](daughter-interface.md), 220 Ω series resistors and ESD on every signal, TPS3813K33-Q1 window watchdog U50 on GPIO21 (D4; WDT to VDD gives the 2.5 s typical timeout, WDR to GND). U51 (74LVC1G175) latches `DAUGHTER_EN`: TPS3813 `RESET` is only a 25 ms pulse, so it clears the latch; the next heartbeat rising edge sets it. Power-up and a missed window therefore hold `DAUGHTER_EN` low until firmware is beating again. U51 drives `DAUGHTER_EN` through a rise delay: R72 33 kΩ / C54 10 µF into U52 (74LVC1G17 Schmitt), with D72 and R73 100 Ω discharging C54 when U51 clears, so a latch set shorter than 120 ms (counting the charge C54 keeps between resets) never reaches a daughter (#285) |

Settled since the first draft: the D50 footprint is assigned (`LCSC:DO-218AB`) and every part on every sheet has a resolving footprint. #244 CAN isolation is decided below: non-isolated, with a documented single-point ground. The #243 3.3 V buck passives are all fitted (*3.3 V buck passives*). Still open: the #242 plug-in inrush and ESD bench checks (the VBUS TVS D22 and the U54 eFuse are fitted, *USB VBUS protection*), and the #324 bench check of the USB-C PD input (fitted, *USB-C PD 15 V input*). ESD diodes (D9/D11/D13 and the daughter clamps) have the anode on GND and the cathode on the signal.

| Fault                                              | `DAUGHTER_EN`         | Why                                                                                        |
| -------------------------------------------------- | --------------------- | ------------------------------------------------------------------------------------------ |
| Power-on, firmware not beating                     | Low                   | U51 `/CLR` is low through the TPS3813 POR, then stays low until the first WDI edge         |
| Hung or dead ESP (no WDI edges)                    | Low within 3.0 s      | Window timeout pulses `RESET` for 25 ms, which clears U51; no further edge, so Q stays low |
| ESP reset or OTA reboot                            | Low within 3.0 s      | Heartbeat stops; same timeout; stays low until the new image beats                         |
| Heartbeat too fast (inside the ≤ 94 ms lower edge, edges ≥ 500 µs apart) | Low | After each `RESET` the first window has no lower edge (SPRS288H §7.3.2.1), so one fast edge sets U51 again and the next one resets it: U51 is high for at most one period, under 94 ms. The R72/C54 delay needs 120 ms or more before U52 switches, so `DAUGHTER_EN` stays low (#285). Edges closer than 500 µs may not count as a violation (§7.3.2), so a stuck kHz toggle is not covered here; the firmware rule under *Watchdog heartbeat* closes that case |

---

## Overview

Built around **ESP32-S3-WROOM-2-N32R16V**, optimised for:

- Marine monitoring (NMEA 2000 / SeaTalkNG-compatible CAN, battery shunt, 1-Wire temperature)
- One role per board, set by the daughter fitted to `J1`
- A watchdog-gated enable (`DAUGHTER_EN`) that daughters with outputs use to fail off

ESD and series protection on every off-board signal, three power inputs (12 V battery, USB-C PD 15 V on `J3`, USB-C 5 V on `J2`).

---

## Key Features

- **Wireless:** Wi-Fi 802.11b/g/n + Bluetooth 5 (LE)
- **Core:** Dual-core Xtensa LX7 @ up to 240 MHz
- **Power:** 12 V battery or USB-C PD 15 V (`J3`, #324), diode-OR'd into the LC filter and 5 V buck, **or** USB-C 5 V (`J2`) diode-OR'd into the 5 V rail; one 3.3 V rail
- **Interfaces:**
  - CAN bus (ISO 11898, 250 kbps, NMEA 2000 / SeaTalkNG compatible)
  - INA226 battery monitor (U2) on an external shunt
  - 1-Wire `TMP1` (DS18B20) on U13
  - Qwiic I²C (CN3)
  - Daughter connector **J1** (2×10 IDC): eleven ESP32 GPIOs, I²C, 3.3 V and 5 V, `DAUGHTER_EN` — [`daughter-interface.md`](daughter-interface.md)
- **Watchdog:** TPS3813K33-Q1 window watchdog (U50) + 74LVC1G175 latch (U51), through the R72/C54 delay and U52, drive `DAUGHTER_EN` from a GPIO21 heartbeat
- **User:** Reset & Boot (Flash) buttons, **RGB status LED** (WS2812B-2020, D5), magnetic buzzer (KLJ-4020). **One indicator only:** the RGB `D5` carries both status and power; `D16` and its 470 Ω `R33` were removed, so there is no always-on red LED and no extra standby current
- **Programming:** USB-C `J2` (native USB)

---

## Microcontroller Module

| Parameter  | Specification                          |
| ---------- | -------------------------------------- |
| Module     | **ESP32-S3-WROOM-2-N32R16V** (U8)      |
| SoC        | ESP32-S3 (dual-core Xtensa LX7)        |
| Clock      | Up to 240 MHz                          |
| Flash      | 32 MB (Octal SPI)                      |
| PSRAM      | 16 MB (Octal)                          |
| Antenna    | On-board PCB antenna                   |
| Do not use | GPIO33–37 (octal flash/PSRAM internal) |

---

## GPIO map (firmware authority)

**Source of truth (in order):** (1) `motherboard/motherboard.kicad_sch` nets, (2) `motherboard/motherboard.kicad_pcb` for connector pin positions.  
Use **GPIO numbers** in firmware, not module pin numbers, unless debugging hardware.

### Motherboard functions

| GPIO   | Module pin | Net name       | Direction / role      | Notes                                                                                                                                      |
| ------ | ---------- | -------------- | --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **EN** | 3          | `RESET`        | Input (module enable) | Reset button to GND; R27 10 kΩ to 3.3 V and C34 1 µF to GND (τ 10 ms, the WROOM-2 datasheet RC). C35 on IO0 is only 1 nF, so the strap settles long before EN rises (#295) |
| **0**  | 27         | `BOOT`         | Input                 | Boot button to GND; hold + reset → download mode                                                                                           |
| **1**  | 39         | `LED`          | Output                | RGB status LED **D5** WS2812B-2020: GPIO1 → R34 100 Ω → U53 74AHCT1G125 (TTL input, VIH 2.0 V) → DIN; R74 10 kΩ holds U53's input low while GPIO1 floats through reset and boot. D5 and U53 both run from `+5V_VCC` (about 4.8-4.95 V from the buck, above the LED's 3.7 V minimum), so DIN swings to D5's own VDD and 3.3 V data has margin at every load. D21, which dropped D5's VDD to meet VIH, is removed (#285). On USB power alone `+5V_VCC` is about 4.3-4.55 V, under U53's 4.5 V rating; the LED is cosmetic. Not a plain GPIO LED — drive with `esp32_rmt_led_strip`, GRB |
| **2**  | 38         | `BUZZ`         | Output                | Magnetic buzzer through Q3 MMBT5551 with R44 330 Ω base (about 8 mA, saturated at 100 mA). Use firmware helpers (not a static GPIO) — see **Buzzer** below |
| **5**  | 5          | `CAN_TX`       | Output                | To CAN transceiver TXD (moved off GPIO43/U0TXD in 1.9: ROM boot log would hit the bus)                                                     |
| **6**  | 6          | `CAN_RX`       | Input                 | From CAN transceiver RXD (moved off GPIO44/U0RXD in 1.9)                                                                                   |
| **15** | 8          | `TMP1_GPIO`    | Input / 1-Wire        | `TMP1` on U13 — intended **DS18B20**; 4.7 kΩ pull-up (R15) + 12 pF ESD (D9)                                                                |
| **16** | 9          | `INA_ALERT`    | Input (open drain)    | U2 INA226 `~Alert` (pin 3), active low; R75 10 kΩ to 3.3 V. Fast path for one alternator limit, firmware with #274. NC on v1.9 (#19)       |
| **19** | 13         | `USB_D−`       | USB                   | Native USB; programming / CDC                                                                                                              |
| **20** | 14         | `USB_D+`       | USB                   | Native USB                                                                                                                                 |
| **21** | 23         | `WD_HEARTBEAT` | Output                | Watchdog heartbeat: U50 WDI and U51 CLK; R50 100 kΩ pull-down, so a dead ESP reads as no heartbeat (§ *Main board and daughter boards*)   |
| **40** | 33         | `SDA_MCU`      | I²C SDA               | U2 on this side; R24 120 Ω to the off-board `SDA` (CN3 Qwiic, `J1`) with ESD D13                                                          |
| **41** | 34         | `SCL_MCU`      | I²C SCL               | U2 on this side; R19 120 Ω to the off-board `SCL` (CN3 Qwiic, `J1`) with ESD D11                                                          |
| **43** | 37         | `U0TXD`        | UART0 TX              | Pad TP8 only (#247). ROM boot log at every reset                                                                                           |
| **44** | 36         | `U0RXD`        | UART0 RX              | Pad TP9 only (#247)                                                                                                                        |

### Daughter GPIOs (`J1`)

GPIO 4, 7, 8, 9, 10, 11, 12, 13, 14, 18 and 38 leave the motherboard on `J1` pins 9–19, each through a 220 Ω series resistor (R60–R70) with an ESD5Z3.3 clamp to GND (D60–D70) on the connector side; `DAUGHTER_EN` takes R71 and D71. The motherboard drives none of them. What each pin does depends on the daughter fitted: the pin table is [`daughter-interface.md`](daughter-interface.md) §2, and each daughter's use is §9 there. The v1.9 role names (`PWM1_GPIO` 38, `RPM_GPIO` 4, `ENBL_GPIO` 8, `RLY1_GPIO` 7) are kept as the alternator/watermaker assignments, so their firmware keeps its pins; the v1.9 **CN4** header is gone and its seven GPIOs (9–14, 18) are these `J1` pins.

### I²C device addresses (same bus as GPIO40/41)

| Device         | Ref | Address  | Measures                                     |
| -------------- | --- | -------- | -------------------------------------------- |
| INA226 battery | U2  | **0x40** | External 400 A / 75 mV shunt (`SH+` / `SH−`) |

Every other address on the bus belongs to a daughter or a Qwiic sensor; the reserved map is [`daughter-interface.md`](daughter-interface.md) §8. The v1.9 level INA226s (0x41 / 0x45) are on the levels daughter.

Pull-ups: 4.7 kΩ on SDA/SCL (R25, R20), the only pull-ups on the bus (daughters carry none). The clamps D11/D13 are TPD1E10B06 (12 pF typ); the ESD5Z3.3 they replaced were 105 pF each, which with 10 kΩ broke the 1 µs Standard-mode rise time once the ribbon and a daughter were added (#285). External devices may hang off **CN3**.

### INA226 calibration (firmware)

Battery (400 A / 75 mV shunt):

```text
Current_LSB = 400 / 32768 ≈ 12.2 mA/bit
Cal = 0x08BD
```

The loop INA226s and their calibration are in the levels daughter spec and `homeassistant/esphome/waterlevels.yaml`.

### Pins not routed on U8

| Pins             | Reason                                                                                                                   |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------ |
| GPIO33–37        | Octal flash + PSRAM (module internal)                                                                                    |
| GPIO3            | **NC.** JTAG-source strap with no internal pull (ESP32-S3-WROOM-2 datasheet §4.4); a future use needs an external ~10 kΩ pull |
| GPIO17           | **NC.** Spare module pad                                                                                                 |
| GPIO39, 42       | **NC.** JTAG-shared; usable, no JTAG needed                                                                              |
| GPIO45, 46       | **NC.** Strapping pins (VDD_SPI select, boot mode / ROM log); leave unconnected                                          |
| GPIO47, 48       | **NC.** 1.8 V domain on N32R16V (octal PSRAM); needs a level shifter for any 3.3 V use                                   |

---

## Power supply

### Architecture

```text
+12V Battery (U5, D50) → D14 ─────────────────────┐
                                                  ├── VIN_RP → F1 → filter → TPS5430 (12V→5V) → D4 ───┐
USB-C PD J3 → U55 (asks 15 V) → U56 eFuse → D74 ──┘                                                   ├── VCC5V → SY8089 (5V→3.3V) → +3.3V
USB-C J2 VBUS → U54 eFuse (inrush, 5.7 V clamp, 1 A) → D1 ────────────────────────────────────────────┘
```

| Rail      | Source             | Max (IC)       | Used by                                               |
| --------- | ------------------ | -------------- | ----------------------------------------------------- |
| +12 V BAT | Battery (filtered) | Fuse-limited (F1 2 A) | TPS5430 buck input + sensor/signal (heavy loads on daughters) |
| VIN_RP    | U5 via D14, or `J3` PD 15 V via U56 and D74 (#324) | F1 2 A; PD branch 1.46 A (U56) | F1, input filter, TPS5430 buck input                  |
| VCC5V     | TPS5430 or VBUS via U54 | F2 2 A (TPS5430 can give 3 A); USB path 1 A (U54) | SY8089 input, F7 daughter 5 V, status LED   |
| +3.3 V    | SY8089             | ~2 A           | ESP32, CAN, INA226, logic; outlets F5 `+3V3_OUT` (U13, CN3) and F6 `+3V3_DTR` (`J1`) |

### Protection (12 V input)

| Item             | Function                                                                                                                                                                           |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Reverse diode    | Reverse polarity                                                                                                                                                                   |
| Blade fuse F1    | Input overcurrent — **2 A** (buck and 12 V signal feed only; each daughter's load has its own fused terminal)                                                                      |
| SMBJ18A TVS (D6) | Local transient clamp on `VIN_FUSED`, after F1/D14. **Not** a load-dump part: 600 W, 10/1000 µs class. The load-dump clamp is **D50** (SM8S18CAHE3) on `+12V BAT` at the U5 inlet (#239) — see *Inlet clamp* under § Design decisions. |
| LC + damping     | Differential filter before buck                                                                                                                                                    |

### Protection (outputs)

Every connector output pin is behind its own PPTC (#281).

| Outlet | Net | PPTC | Hold / trip |
| --- | --- | --- | --- |
| `U13.1`, `CN3.2` | `+3V3_OUT` | F5 | 0.35 A / 0.75 A |
| `J1.1` | `+3V3_DTR` | F6 | 0.35 A / 0.75 A |
| `J1.2` | `+5V_DTR` | F7 | 0.5 A / 1.0 A |

### 12 V line current

Heavy switched loads (alternator field PWM, relay contacts, watermaker outputs, level pump) have their own fused 12 V terminal on the daughter; 12 V does not cross `J1`. The motherboard's 12 V rail supplies the TPS5430 buck input (for the 5 V and 3.3 V logic rails) and the motherboard's own sensor/signal current.

**Motherboard 12 V line current (logic only — heavy loads on daughters):**

The 5 V rail is fused by **F2 = 2 A**, which caps the buck's 5 V output at 2 A (10 W). At 12 V in and ~85 % efficiency the TPS5430 input is therefore ≈ **1 A**, not its 3 A output capability. F2 must hold every downstream fuse at once (#281): F7 0.5 A + the SY8089 feed behind F5/F6 (0.7 A of 3.3 V loads is ≈ 0.54 A at 5 V) + the status LED 0.04 A ≈ **1.1 A**. That was ≈ 1.6 A while the aux port's F8 0.5 A was fitted (removed, #301); 2 A stays, with margin. Both OR-ing diodes into `+5V_VCC` are **SS34** (3 A, 40 V, SMA): D4 from the buck and D1 from VBUS. Since #242 the USB path runs through the U54 eFuse, which limits it to 0.95–1.05 A. The 12 V line draws:

- TPS5430 input ≈ 1 A (F2-capped)
- Sensor/signal on the motherboard (1-Wire pull-up, no loops — they moved to the levels daughter) < 0.1 A
- **Total ≈ 1.1 A worst case**

From `J3` the same F2-capped load is ≈ 0.82 A at 15 V (#324), because `VIN_RP` then sits near 14.5 V.

**Current components on the 12 V line:**

- U5 battery-in: **DB125-3.5-2P**, 10 A / 300 V (the v1.9 CN1 was an MKDSN).
- L2: Sumida **CDRH104RNP-220NC**, 22 µH shielded, 10.2 × 10.0 mm (the footprint is this series' land): 73 mΩ max, Isat 2.85 A, 40 K rise at 2.8 A. It carries the TPS5430 input (≈ 1.1 A) behind F1 2 A, which holds steady-state current under Isat and the 2.8 A heating limit. An overload saturates L2 only until F1 clears, which is harmless in an input filter. The v1.9 part (12.5 mm FC-DR1207) does not fit this land.
- F1: **2 A** blade.
- D14: SS56, 5 A Schottky.
- D74: SS34, the OR diode from the USB-C PD branch into `VIN_RP` (#324).
- D50: SM8S18CAHE3 load-dump TVS.
- **Vessel feeder fuse: 5 A at the battery end** (#285). It must sit above F1 2 A with room for the two to coordinate (2.5×, so a downstream short blows F1 first), above the ≈ 1.1 A worst-case draw, and at or below the inlet copper (`BAT_15V_5A`, 5 A floor) and U5 (10 A). 5 A meets all of these; 3 A sits too close to F1 to coordinate. It also clears a shorted D50, which nothing on the board can. Wire the feeder for at least 5 A.
- Net classes: `BAT_15V_5A` / `VIN_15V_2A` (see *Net classes* below).

**TPS5430 buck (U3):** ENA (pin 5) floats on its internal pull-up, with **TP7** on it for a bench pull-down. The #240 divider is removed: SLVS632K wants ENA floating or open-drain, and current date codes fail to start with a load on ENA (*TPS5430 ENA and test point*, #299). Output filter L5 15 µH + C20 220 µF **OS-CON polymer (ESR ≤ 40 mΩ)**, which is TI's internal-compensation reference design (datasheet SLVS632 §7.2.1). The ceramic-cap add-on network (TI Fig 7-11, a 3.3 V / 100 µF ceramic design) has been **removed** (was C21/C22/R13/C23). Only add one back if C20 becomes ceramic, recalculated for 5 V per datasheet eq 17–23. Feedback node net is `VSENSE` (TP6). The divider R10 10 kΩ / R12 2.94 kΩ sets `5V_BUCK` to 5.37 V, so `+5V_VCC` after D4 (SS34, about 0.45 V at 1.6 A) is about 4.9 V; the SY8089 on that rail is rated 6 V absolute maximum (#285).

USB-C `J2`: CC 5.1 kΩ sink, ESD on D±, VBUS TVS D22 ESDA7P120-1U1M, eFuse U54 TPS259621 (inrush slew, 5.7 V clamp, 1 A limit; #242), then Schottky D1 (no back-feed).  
USB-C PD `J3` (power only, no data): U55 CH224A asks the source for 15 V, and U56 TPS26600 switches it onto `VIN_RP` through D74 only after the contract (*USB-C PD 15 V input*, #324).  
**Note:** neither USB-C port powers a daughter load. Every daughter load (field, relay, loops, pumps) runs from that daughter's own 12 V terminal.

---

## Interfaces

### CAN (NMEA 2000 / SeaTalkNG class)

| Item        | Spec                                              |
| ----------- | ------------------------------------------------- |
| Transceiver | **SN65HVD230DR** (U11) — 3.3 V                    |
| MCU pins    | **GPIO5 TX**, **GPIO6 RX** (not UART0 — boot log) |
| Speed       | 250 kbps                                          |
| Protection  | PESD1CAN + DLW21SN900SQ2L CMC + 100 pF C0G line-to-ground caps (C26/C29, #294) |
| Termination | **JP4** + 120 Ω (only if this board is a bus end) |
| Connector   | **U7** DB125-3.5-3P: pin 1 CANH, 2 CANL, 3 GND    |

SeaTalkNG: use a commercial spur adapter; only **two** 120 Ω terminations per backbone.

#### CAN isolation and shield (decided, #244)

**Chosen: non-isolated transceiver, with a single-point ground and the cable shield bonded at one end only.**

`U11` is the ground-referenced SN65HVD230 and `U7` is a 3-pin CANH/CANL/GND terminal, so the drop cable has no shield pin on the board. The alternative — an isolated transceiver plus an isolated DC-DC and a fourth connector pin — buys a galvanic barrier this boat does not need: the Marine Board and the backbone already share the battery return, and there is no second CAN node to separate from.

The rule that goes with it, and that the install docs repeat:

| Item | Rule |
| --- | --- |
| Drop-cable shield | Bond it to vessel ground at the **backbone** end only. Do not land it on `U7` pin 3 at the board |
| `U7` pin 3 | Signal ground and the single reference for CANH/CANL. It is board `GND` |
| Other grounds | No USB, 12 V return or sensor screen may be tied to the CAN drop |
| Termination | 120 Ω (`JP4` + `R21`) only when this board is a backbone end |

Revisit if a second CAN node is added, or if engine-room-to-helm offsets are measured on the bus.

### 1-Wire temperature

| Item      | Spec                                                                          |
| --------- | ----------------------------------------------------------------------------- |
| MCU       | **GPIO15** (`TMP1_GPIO`)                                                      |
| Path      | 120 Ω series + 4.7 kΩ pull-up (R15) + TPD1E10B06 (D9, 12 pF) on `TMP1`        |
| Connector | **U13** DB125-3.5-3P: 1 `+3V3_OUT`, 2 `TMP1`, 3 GND. Intended **DS18B20**     |

On v1.9, U13 also carried ENBL and RPM; those inputs are on the alternator daughter.

### Daughter connector (`J1`)

| Item       | Spec                                                                                                                       |
| ---------- | -------------------------------------------------------------------------------------------------------------------------- |
| Part       | 2×10 IDC box header, right-angle, keyed, no latch (`Connector_IDC:IDC-Header_2x10_P2.54mm_Horizontal`, #303), ribbon to the daughter's `J1` |
| Pins       | [`daughter-interface.md`](daughter-interface.md) §2: `+3V3_DTR`, `+5V_DTR`, GND ×4, SDA/SCL, `DAUGHTER_EN`, eleven GPIOs   |
| Power      | F6 0.35 A hold on `+3V3_DTR`, F7 0.5 A hold on `+5V_DTR`; budget 300 mA / 400 mA (interface §4). No 12 V                  |
| Protection | 220 Ω series + ESD5Z3.3 on each GPIO and `DAUGHTER_EN`; SDA/SCL share the 120 Ω + ESD of the Qwiic side (interface §5)    |
| Enable     | `DAUGHTER_EN` (pin 8) from the U50/U51 watchdog; failure table in § *Main board and daughter boards*                      |
| Refdes     | `J1` on the motherboard and on every daughter, so both ends of the ribbon carry one name (#301). The USB-C ports are `J2` (programming) and `J3` (PD power in, #324) |

### 4–20 mA levels (on the levels daughter)

The two tank loops are on [`daughter-levels/`](daughter-levels/technical%20spec.md) (#273). That board keeps the v1.9 `U18`/`U19` INA226 addresses (0x41 / 0x45, so `waterlevels.yaml` is unchanged) and adds the per-loop protection #237 found missing on v1.9, with its fault table in `daughter-levels/technical spec.md` §2–§3.

### Battery shunt

| Item      | Spec                                         |
| --------- | -------------------------------------------- |
| Connector | **U4**: SH−, SH+ (sense only)                |
| Monitor   | U2 INA226 @ 0x40                             |
| External  | 400 A / 75 mV shunt, **Kelvin** twisted pair |
| VBUS      | U2.8 on `SH+` ahead of R7, with C12 0.1 µF; IN+ (`INA_VINP`) behind R7. VBUS draws about 15 µA, and through R7 that would read as about 0.82 A of shunt current; v2.0 avoids it in copper. v1.9 firmware adds `Vbus × 10 / 830e3 / 187.5e-6` on the current sensors (#296). |

### I²C user connector

| Item    | Spec                                                                   |
| ------- | ---------------------------------------------------------------------- |
| **CN3** | SM04B-SRSS-TB (Qwiic / STEMMA QT style)                                |
| Pins    | 1 GND, 2 +3.3 V, 3 **SDA**, 4 **SCL** (also pads 5/6 GND on footprint) |

### Connectors

| Ref     | Function        | Signals                                                     |
| ------- | --------------- | ----------------------------------------------------------- |
| **U5**  | Battery in      | 1 `+12V BAT`, 2 GND (DB125-3.5-2P; CN1 on v1.9)             |
| **U4**  | Shunt sense     | 1 `SH−`, 2 `SH+`                                            |
| **U7**  | CAN             | 1 CANH, 2 CANL, 3 GND                                       |
| **U13** | 1-Wire          | 1 `+3V3_OUT`, 2 `TMP1`, 3 GND                               |
| **CN3** | Qwiic           | 1 GND, 2 `+3V3_OUT`, 3 SDA, 4 SCL                           |
| **J1**  | Daughter        | 2×10 IDC — see *Daughter connector* above                   |
| **J2**  | USB-C           | Program / serial / optional 5 V in                          |
| **J3**  | USB-C PD        | 15 V power in only (PD sink, no data); U55 asks for 15 V    |

The v1.9 field, relay, level-loop and display connectors (v1.9 refs CN2, U12, U5/U6, CN4) are on the daughters or gone; U5 is now the battery inlet. The v1.9 aux power port U9 is removed (#301).

---

### Net classes (current / voltage ratings)

Every power net is a **named** net (no auto `Net-(…)` names) and belongs to a net class named `<ROLE>_<Vmax>_<Amps>` — e.g. `RAIL_3V3_2A`. Amps are the **fuse / source limit** for that copper, not typical draw. Patterns use the full hierarchical name (`/power/VIN_FUSED`), not the bare label. Heavy switched loads live on the daughters.

Motherboard classes, IPC-2221 1 oz external 10 °C for `track_width`, 30 °C outer/inner for the `.kicad_dru` floor (GND has no track floor: it is a pour). Fitted (#280):

| Class | Nets | Limit | Width |
| --- | --- | --- | --- |
| `BAT_15V_5A` | `+12V BAT` | unfused inlet to F1 (vessel feeder) | 2.8 mm |
| `GND_12A` | `GND` | board return; pour | 9.3 mm |
| `VIN_15V_2A` | `/power/VIN_*`, `/power/VBUS_PD` | F1 2 A; PD branch U56 1.46 A | 0.8 mm |
| `SW_15V_3A` | `/power/SW_5V` | TPS5430 3 A, no pour | 1.4 mm |
| `RAIL_5V_3A` | `/power/5V_BUCK`, `/power/5V_FILT` | U3 before F2 | 1.4 mm |
| `RAIL_5V_2A` | `+5V_VCC`, `/esp32/VBUS`, `/esp32/VBUS_FUSED`, `/power/5V_FUSED` | F2 2 A OR USB (U54 1 A) | 0.8 mm |
| `SW_5V_2A` | `/rail_3v3/SW_3V3` | SY8089 2 A, no pour | 0.8 mm |
| `RAIL_3V3_2A` | `+3.3V`, `/esp32/ESP_3V3` | SY8089 2 A | 0.8 mm |
| `OUT_5V_1A` | `+3V3_OUT`, `+3V3_DTR`, `+5V_DTR` | F5/F6/F7 PPTC | 0.35 mm |

Dead v1.9 `FIELD_15V_10A`, `RELAY_15V_10A` and `GATE_15V_1A5` are gone from the motherboard. Field/gate classes live on [`daughter-alternator/`](daughter-alternator/technical%20spec.md); 15 A inlet/load classes on [`daughter-watermaker/`](daughter-watermaker/technical%20spec.md); 1 A inlet on [`daughter-levels/`](daughter-levels/technical%20spec.md); fridge `LOOP_30V_0A1` patterns are `/DANFOSS_*`, `/LOOP_*` and `/FLT_A`.

| What                                             | Where                                                                                                                              |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| Classes + net patterns (authoritative)           | `motherboard/motherboard.kicad_pro` → Board/Schematic Setup → Net Classes                                                          |
| Min-width / thermal-spoke rules (IPC-2221, 1 oz) | [`motherboard.kicad_dru`](motherboard/motherboard.kicad_dru)                                                                       |
| Quilter high-current CSV                         | `python3 MarineBoard/quilter_nets.py` → `motherboard/production/quilter_high_current_nets.csv` (regenerate after any class change) |

On the motherboard `+12V BAT` and `GND` are pours on 1 oz copper. Field pours (`PWM`, `PWM_DRIVE`, 10 A) are on the alternator daughter. Switch nodes stay short — no pour.

### Per-net current ratings (all boards)

Actual vs safety for every power net, as-built. "Safety" is the fuse or connector rating that limits the net; "actual" is the worst-case operating draw. Unmeasured figures are marked and stay open on their issue.

| Board | Net | Class | Actual | Safety | Margin | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Motherboard | `+12V BAT` (U5) | `BAT_15V_5A` | ≈ 1.1 A | vessel feeder 5 A (#285); F1 2 A downstream; U5 10 A | class is the unfused inlet | power sheet |
| Motherboard | `VIN_*` | `VIN_15V_2A` | ≈ 1 A | F1 2 A | ~2× | power sheet |
| Motherboard | `VBUS_PD`, `VIN_PD` | `VIN_15V_2A` | ≈ 0.82 A at 15 V | U56 circuit breaker 1.46 A (about 1.32–1.58 A); PD source limit; F1 2 A after `VIN_RP` | ~1.8× | power sheet (#324) |
| Motherboard | `SW_5V` | `SW_15V_3A` | inductor peak | U3 3 A | — | power sheet |
| Motherboard | `5V_BUCK`, `5V_FILT` | `RAIL_5V_3A` | ≈ 1.1 A worst case | U3 3 A before F2 | ~2.7× | power sheet |
| Motherboard | `5V_FUSED` | `RAIL_5V_2A` | ≈ 1.1 A worst case (all downstream holds) | F2 2 A | ~1.8× (#281, #301) | power sheet |
| Motherboard | `+5V_VCC` | `RAIL_5V_2A` | ≈ 1.1 A worst case | F2 2 A via D4; USB via U54 (1 A) and D1 | ~1.8× (#281, #301) | power sheet, interface §4 |
| Motherboard | `VBUS`, `VBUS_FUSED` | `RAIL_5V_2A` | USB host, not a board load | U54 eFuse 0.95–1.05 A; D22 TVS; USB-C does not power daughters | — | esp32 sheet |
| Motherboard | `SW_3V3` | `SW_5V_2A` | inductor peak | U1 2 A | — | rail_3v3 |
| Motherboard | `+3.3V`, `ESP_3V3` | `RAIL_3V3_2A` | ≈ 0.6 A | SY8089 2 A | ~3× | rail_3v3, interface §4 |
| Motherboard | `+3V3_OUT` / `_DTR` / `+5V_DTR` | `OUT_5V_1A` | 300 / 400 mA budget | F5 0.35 / F6 0.35 / F7 0.5 A hold | PPTC | interface §4 |
| Alternator | `+12V BAT`, `PWM`, `PWM_DRIVE` | `FIELD_15V_10A` | **unmeasured** (rotor field) | F3 10 A; CN2 13.5 A at 65 °C | unknown until measured | #272 §4 |
| Alternator | `GND` | `GND_10A` | field return | F3 10 A; **return is through J1 today** (#278) | — | #278 |
| Alternator | `PWM_GATE`, `+12V`, `VIN_GATE` | `GATE_15V_1A5` | < 50 mA | F4 0.1 A PTC ahead of the U25 regulator (#304) | — | #304 |
| Levels | `VIN_12`, `VIN_F`, `+12V` | `VIN_15V_1A` | 40 mA | F7 1 A, then D27 reverse block | ~25× | #273 §4, #293 |
| Levels | `LVL1` / `LVL2`, `_PROT`, `_FILT`, `_SENSE` | `LOOP_15V_1A` | 4–20 mA per loop | F5/F6 100 mA PPTC; F7 1 A until they trip | ~5× | #273 §2, #293 |
| Fridge | `/DANFOSS_*`, `/LOOP_*`, `/FLT_A` | `LOOP_30V_0A1` | 2–5 mA | relay contacts; R16 1 kΩ holds `/FLT_A` to 15 mA; 1.5 mm isolation | signal only | #271 §1, §6.9, #326 |
| Fridge | `/+3.3V`, `/WDOG_OK` | `RAIL_3V3_1A` | < 30 mA | motherboard F6 0.35 A (not fridge F1) | — | #271 §4 |
| Watermaker | `/VIN_12`, `/VIN_F`, `/VIN_PROT` | `VIN_15V_15A` | **unmeasured** | F1 15 A | unknown until measured | #270 §7 |
| Watermaker | `/BP_OUT`, `/OUT1`–`/OUT5` | `LOAD_15V_15A` | **unmeasured** | F1 15 A shared, no per-output fuse; CN3/CN4–CN8 MKDS 3, 24 A (≈ 23 A at 65 °C, #313) | pour | #270 §7 |
| Watermaker | sensor ports `/+5V`, `/+3V3` | `OUT_5V_1A` / `OUT_3V3_1A` | < 100 mA per port | F2 500 mA on the bus; F3/F5/F7 100 mA per port (#285) | — | #270 §1 |
| Watermaker | `/LOAD_RTN` | `LOAD_15V_15A` | **unmeasured** | F1 15 A (sum of the loads); CN17 2 × 13.5 A, both poles (#285) | pour | #270 §7 |

### Connector current ratings and 65 °C derating

| Connector | Part | Rating | 65 °C derating |
| --- | --- | --- | --- |
| U5 battery-in, U4/U7/U13 terminals | **DB125-3.5** (2P/3P) | 10 A / 300 V | DORABO publishes no 65 °C curve; actual load (≤ 1.1 A) is far below 10 A |
| Alternator daughter `CN2` | **MKDSN 1,5/2-5,08** (Phoenix 1729128) | IEC 13.5 A / 400 V at 1.5 mm² (temperature rise 30 K at 13.5 A); cULus and CSA 10 A / 300 V | **13.5 A at 65 °C.** Phoenix's IEC 60512-5-2 derating curve (datasheet §12, reduction factor 1) stays flat at 13.5 A up to about 70 °C and reaches 0 at 100 °C, so `F3` 10 A sits under the derated rating. The field current itself is unmeasured (#272 §4) and sizes `F3`, not the terminal |
| Watermaker daughter `CN1`, `CN3`, `CN4`–`CN8` | **MKDS 3/2-5,08** (Phoenix 1711725) | IEC 24 A / 400 V at 2.5 mm²; VDE 32 A; cULus 15 A (use group B) / 10 A (D); CSA 10 A | **≈ 23 A at 65 °C.** Phoenix's IEC 60512-5-2 curve (2.5 mm², reduction factor 1) is flat at 24 A to about 62 °C, falls to 15 A near 85 °C and 0 at 100 °C, so `F1` 15 A sits under it (#313) |
| Daughter board-to-board `J1` | 2×10 IDC box header, Würth **61202021721** (WR-BHD angled, no lever, DIN 41651; mates with 61202023021) | 3 A per contact at 25 °C, −40 to +105 °C | Logic only (300 mA 3.3 V, 400 mA 5 V); 12 V never crosses the connector |

The v1.9 `CN1` was an `MKDSN 1,5/2-5,08` carrying the field through `CN2` plus F1, the #245 premise. That overlap no longer exists: the motherboard inlet is now a 10 A DB125 carrying logic only, and the field lives on the alternator daughter's own terminal, rated 13.5 A at 65 °C against `F3` 10 A. The "17.5 A" in the LCSC part description (and the v1.9 BOM) is not a Phoenix rating; the datasheet gives 13.5 A (IEC) and 10 A (UL/CSA). The watermaker's 15 A terminals moved to the 24 A MKDS 3/2-5,08 for that reason (#313); its `CN17` stays an MKDSN 1,5 with both poles on `LOAD_RTN`.

## Electrical ratings

| Parameter     | Value                                                |
| ------------- | ---------------------------------------------------- |
| Battery input | 9–15 V DC nominal 12 V                               |
| USB-C PD in   | 15 V contract on `J3`; window in *USB-C PD 15 V input* |
| Logic         | 3.3 V only on ESP32 GPIOs — never 5 V                |
| CAN           | 250 kbps                                             |
| I²C           | 100 kHz recommended (400 kHz with stronger pull-ups) |
| Ambient       | −40 °C to +65 °C (module-limited)                    |

---

## Mechanical & fabrication

| Item          | Value                                                                                                                                                                                                                                                                                                                                                                  |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Board outline | **52.25 × 67.5 mm** rectangle (Edge.Cuts (142.9, 35.17) → (195.15, 102.67)); every daughter uses the same rectangle (`daughter-interface.md` §6). The v1.9 board was 83.0 × 67.5 mm                                                                                                                                                                                    |
| Mounting      | 4 × 3.2 mm NPTH (M3): H1 (146.4, 38.75), H2 (191.6, 38.72), H3 (191.6, 99.12), H4 (146.45, 99.15). The motherboard has no light-pipe hole: `LP1` is on the daughter, over **D5** (178.25, 43.85)                                                                                                                                                                      |
| Stackup       | 4 layers, 1.6 mm FR4: **F.Cu** signal + pours · **In1 GND** plane · **In2 power** (split: +12V BAT, +3.3V) · **B.Cu** signal + pours                                                                                                                                                                                                                             |
| Copper        | **1 oz** all layers (current ratings in the net classes assume it)                                                                                                                                                                                                                                                                                                     |
| Finish        | **ENIG** (0.5 mm-pitch INA226 / USB-C; flat pads; marine corrosion)                                                                                                                                                                                                                                                                                                    |
| Vias          | 0.6/0.3 mm default, 0.8/0.4 mm high-current, 0.554/0.254 mm tight spots; **all vias resin-filled + copper-capped (POFV / VIPPO)** — the v1.9 order (PCBWay Sep 2026) needed it for thermal via arrays in pads (Q4 / D8 / U23, now on the alternator daughter; U3 / U8 here); capping keeps those pads flat and stops solder wicking                                    |
| Design rules  | Board Setup = stricter of project vs PCBWay; PCBWay-only limits in [`motherboard.kicad_dru`](motherboard/motherboard.kicad_dru)                                                                                                                                                                                                                                        |
| Fab package   | **`python3 fab_package.py`** (KiCad closed) rebuilds all of `production/`: refills zones, gates on DRC errors + schematic parity, then writes `MarineBoard-PCBWay-Gerbers.zip` (4 copper, mask, paste, silk, outline, PTH/NPTH drill + maps, IPC-D-356 netlist), `MarineBoard-BOM.csv/.xlsx`, `MarineBoard-positions.csv/.xlsx` (xlsx = PCBWay assembly upload format) |
| Silkscreen    | Sisu sails + wordmark logo, "MARINE BOARD" + board version (footprint **LOGO1**, `LCSC:Sisu_Logo`; version = its Value field — bump per spin) left of U8; **RESET** / **FLASH** labels above the buttons. All connectors and fuse holders are on the top side                                                                                                          |
| Order sheet   | `PCB Manufacturing Process Specification.xlsx`                                                                                                                                                                                                                                                                                                                         |

F1 and F2 BOM lines are the **XF-506P holder** (C492610). It takes a MINI blade fuse (10.9 mm), inserted into the soldered holder: Eaton Bussmann **ATM-2 (2 A) in both F1 and F2** (#281). Littelfuse MINI series 297 starts at 2 A, so both blades are one Eaton series; 0297001.WXNV is not a real 1 A part. F5–F7 are 1206 PPTCs, soldered. `JP2`, `JP3` and `JP4` are 1.3 mm open solder jumpers on the PCB, not bought parts; there is no `JP1` and no shunt header on v2.0, so `fab_package.py` appends only the F1/F2 blades to the BOM (#315).

### BOM part numbers

`python3 MarineBoard/v2.0/mpn_coverage.py` counts the parts that carry both `MPN` and `Manufacturer`, one row per reference. **413 of 414** in-BOM parts are filled (#283, #324). An MPN is copied from the v1.9 order BOM only when the value *and* the footprint match: the v1.9 board put several parts in other packages, and a value-only match ordered an 0402 resistor onto an 0805 pad. The rest come from `Documentation/datasheets/` or from the part this spec names. A part with no datasheet, no order record, or no MPN in the footprint's package stays empty rather than guessed.

Holes, bare test pads, solder jumpers and the light-pipe holes carry `in_bom no`: they are not bought parts, and they were polluting the fab BOM.

Still open: the fridge `R16` 1 kΩ 1206, whose value waits on M4. The watermaker optocouplers `U12`–`U14`, `U27` moved from `SOP-4_3.8x4.1mm` (a CPC1017N land no PC817 fits) to the `SOP-4_L6.5-W4.6-P2.54-LS10.3-TL` land and `PC817C-S` the other daughters use; Update PCB from Schematic picks up the new footprint.

## Enclosure

A printed, sealed two-part box (bottom + lid) with IP67 panel connectors. Source of truth is the parametric FreeCAD script; everything below comes from its constants, so change the script and rebuild rather than editing exports.

**Status: fitted to the v2.0 stack (#305, #316), not yet printed.** `make_enclosure.py` builds two sizes: the standard box for the 52.25 × 67.5 mm stack (alternator / levels / fridge) and a larger watermaker box for the 64.25 × 125.5 mm daughter. Both model the motherboard on H1–H4 and the daughter on M3 standoffs 11 mm above it (`daughter-interface.md` §6). Each panel hole faces the terminal it serves. The v1.9 boards keep their own box in `v1.9/enclosure/`.

| Item           | Value                                                                                                                                                                                                                                                         |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Closed size    | **96.7 × 121.9 × 47.0 mm** (bottom 96.7 × 121.9 × 43.8, lid 3.2); **96.7 × 149.9 mm** footprint over the mounting flanges. Inside 90.25 × 115.5 × 41 mm                                                                                                       |
| Mounting       | 4 mm flange along the outside of the north and south walls at floor level, 14 mm out; **4 × Ø4.5 mm** holes (M4 or #8), 15 mm from the east/west faces, clear of the south-wall plugs (#198)                                                                  |
| Material       | Nylon **PA12**, SLS or MJF, then a waterproof seal (impregnation or vapor smoothing; unsealed SLS is porous)                                                                                                                                                  |
| Walls          | 3.2 mm walls, 2.8 mm floor, 6.5 mm outside corner radius                                                                                                                                                                                                      |
| Board mount    | 4 × 8 mm bosses on the floor at H1–H4 (the underside has only THT leads and small SMD parts; `fit_board.py` finds 5.7 mm under the lowest). Motherboard: **4 × M3 × 11 mm** male-female standoffs, studs into the Ø2.7 mm, 5 mm blind pilots, so nothing pierces the floor. Daughter: **4 × M3×6** pan head into the standoffs. With no daughter, M3×6 self-tapping screws go straight into the pilots |
| Board position | Gutters: 20 mm west (terminals and the west panel connectors), 18 mm east (the `J1` ribbon fold between two mated IDC sockets), 34 mm south (the LP20 body, 24 mm assumed, plus 8 mm to bend its wires before the `U5`/`U4` terminals, which overhang the edge by 1.8 mm), 14 mm north (the ESP32 antenna overhangs the edge by 6.3 mm). FreeCAD +Y = north = top of the KiCad 3D view |
| Stack          | Motherboard top 9.6 mm above the inside floor; daughter 11 mm above that; daughter parts up to 10 mm (alternator `CN2`). The lid ribs clear them by 3.8 mm and the light-pipe boss clears the daughter's `J1` header by 1.6 mm                     |
| Lid            | Drops on with a 1.5 mm locating lip; 2 × 2 grid of 2 mm ribs, 5 mm deep, on the underside inside the lip, so the lid stays flat on the seal (#198); **4 × M3×10** stainless self-tapping pan head in the corners (Ø2.6 mm pilot, 9 mm deep), outside the seal |
| Seal           | **Ø2.0 mm round silicone cord** pressed into a 2.0 × 1.3 mm groove on the bottom's top rim (stands ~0.7 mm proud); the groove is about 321 mm, so cut about 345 mm per box                                                                                    |
| Status light   | Ø5.2 mm hole + boss in the lid over **D5**: Ø5.0 mm clear acrylic/PC rod, about 32 mm long (lid top to LED is 33.7 mm), through the daughter's `LP1` hole, sealed in the glue well with neutral-cure silicone                                                |
| USB            | **No USB-C opening**: first flash with the board out, then OTA. The north wall has no connectors. The standard box has none on the east wall either; the watermaker box has a signal gland there |

**Panel connectors.** Male halves fit in the walls with the matching female plugs inserted (no wires). Legends read one pin name per line with the first pin on top, above each hole, except the LP20's, which goes to its left because `SH−/SH+` sits to its right. The walls are flat; legends are laser-marked from `enclosure/MarineBoard-enclosure-{west,south,east}.ai`, which were drawn for the v1.9 hole layout and must be redrawn to these positions before an order (#197).

| Wall  | Legend (pin order) | Faces (PCB file y or x)                                                         | Connector                                         | Hole                                                          |
| ----- | ------------------ | ------------------------------------------------------------------------------- | ------------------------------------------------- | ------------------------------------------------------------- |
| West  | TMP / RPM / ENBL   | y 50.3: between motherboard `U13` 1-Wire (y 47.7) and alternator daughter `U13` (placed, y 59.0) | 12G IP67, 4-pin (one spare)                       | Ø12.4                                                         |
| West  | CAN                | y 70.3: motherboard `U7` (y 70.25)                                               | **M12 5-pin** rear-mount flange (male socket)     | Ø12.4                                                         |
| West  | LVL2 / +12V / LVL1 | y 90.7: levels daughter loop terminals `U6`/`U5`, placed at y 83.5 and 91.5      | 12G IP67, 4-pin (one spare)                       | Ø12.4                                                         |
| South | GND / +12V / PWM   | x 160.9: between motherboard `U5` battery (x 155.3) and alternator daughter `CN2` (placed, x 167.9) | **EW-LP20** (M22) 3-pin front-mount, wire-locking | Double-D: Ø22.5 +0.2, flats 20.0 +0.2 (modelled Ø22.7 / 20.2) |
| South | SH− / SH+          | x 185.9: motherboard `U4` shunt (x 184.25)                                       | 12G IP67, 4-pin (two spare)                       | Ø12.4                                                         |

Holes on a wall are spaced so their nuts and flanges keep 1 mm apart (12G nut about 18 mm, M12 rear flange 20 mm, LP20 front flange up to about 30 mm, M16 / M20 / M25 gland nuts about 24 / 30 / 36 mm); the script checks it. The v1.9 relay hole (`NO/CO/NC`) is gone: the v2.0 motherboard has no relay, and the fridge daughter still needs its own panel plan. The LP20's `+12V` feeds both `U5.1` and the alternator daughter's `CN2.1`. Connector holes are modelled from listing panel sizes; if a delivered part differs, change the constant and rebuild. Wiring from each panel connector to its board terminal is done at assembly.

**Watermaker box (#316).** Same walls, floor, lid, seal and H1–H4 bosses, grown for the #312 outline (12 mm west and 58 mm south of the motherboard) with 22 mm of wire-bend room in front of every terminal edge, plus the LP20 body in the south gutter. Outputs live in [`daughter-watermaker/enclosure/`](daughter-watermaker/enclosure/). Rebuild is the same `make_enclosure.py` run. In the fit file, the watermaker daughter is a separate object; in the standard fit file each of the other three daughters is too — select it in the tree and press Space to compare panel holes with PCB terminals.

| Item         | Value |
| ------------- | ----- |
| Closed size  | **112.7 × 183.9 × 56.0 mm** (bottom 112.7 × 183.9 × 52.8, lid 3.2); **112.7 × 211.9 mm** footprint over the mounting flanges. Inside 106.2 × 177.5 × 50.0 mm |
| Gutters      | 34 mm west (12 mm of board + 22 mm in front of the MKDS 3), 20 mm east (`J1` ribbon and the east signal glands), 96 mm south (58 mm of board + LP20 body 24 mm + 8 mm bend + 6 mm in front of the south DB125), 14 mm north (antenna) |
| Board mount  | H1–H4 as the standard box, plus **2 × 20.6 mm** floor posts at `H5` (134.55, 142.75) and `H6` (191.6, 157.15) up to the daughter underside. Daughter: **M3×6** into the Ø2.7 mm, 5 mm blind pilots. There is no motherboard under those holes |
| Stack        | Same Z as the standard box; daughter parts up to 18 mm (MKDS 3). Inner height is 50 mm so the lid ribs clear them by 4.8 mm. Light-pipe rod about 41 mm (lid top to LED is 42.7 mm) |
| Field wiring | Cable glands, not one IP67 plug per circuit: 16 terminal blocks and a 15 A pump do not fit the standard 12G/LP20 set. Motherboard **TMP**, **CAN** and battery **GND/+12V** stay as panel connectors; the shunt `SH−/SH+` is omitted |

| Wall  | Legend (pin order) | Faces                                              | Connector                                  | Hole                          |
| ----- | ------------------ | -------------------------------------------------- | ------------------------------------------ | ----------------------------- |
| West  | TMP                | motherboard `U13` 1-Wire                           | 12G IP67, 4-pin                            | Ø12.4                         |
| West  | CAN                | motherboard `U7`                                   | **M12 5-pin** rear-mount flange            | Ø12.4                         |
| West  | PWR-N              | west power `CN8`–`CN4` (north of `H4`)             | **M25** gland                              | Ø25.5                         |
| West  | PWR-S              | west power `CN3`, `CN17`, `CN1` (south overhang)   | **M25** gland                              | Ø25.5                         |
| South | QWIIC              | `CN2` Qwiic; the cable turns the south-west corner | **M16** gland                              | Ø16.5                         |
| South | GND / +12V         | motherboard `U5` battery                           | **EW-LP20** (M22) 3-pin (PWM pin unused)   | Double-D Ø22.7 / flats 20.2   |
| South | SIG-S              | `CN13` analog, `CN12` opto, `CN16` tank low        | **M20** gland                              | Ø20.5                         |
| East  | SIG-E              | `CN9`/`CN14`/`CN15` speed, `CN10`/`CN11` flow      | **M20** gland                              | Ø20.5                         |

**Daughter terminal zones.** A daughter's THT leads reach about 3.5 mm below it, so its terminals must sit over motherboard parts lower than about 6.5 mm. The tall motherboard parts are the west and south terminals, the `J1` header (east), `C20` and the `F1`/`F2` fuse clips. That leaves the west edge between `U13` and `U7`, the west edge south of `U7` (y 76–95), and the south edge between `U5` and `U4`. The alternator daughter's `U13` and `CN2` are placed in the first and third (its spec, *Terminal placement*); the levels daughter's loop terminals are placed in the second and its `CN5` in the third, and the fridge daughter uses all three (each spec, #311). The watermaker daughter does not fit the shared outline, so it keeps the hole pattern, `LP1` and `J1` but grows 12 mm west and 58 mm south, and its terminals sit on the grown strips with no motherboard under them (its spec §11, #312). Its box is the watermaker variant above (#316). `D50` (DO-218AB, no 3D model) sits under the south zone; check its height against the 6.5 mm limit when placing.

**Files** (`enclosure/`):

| File                                                                                 | What                                                                                        |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| [`make_enclosure.py`](enclosure/make_enclosure.py)                                   | Builds both sizes (FreeCAD 26.3): `freecadcmd MarineBoard/v2.0/enclosure/make_enclosure.py` |
| [`fit_board.py`](enclosure/fit_board.py)                                             | Drops the KiCad motherboard and daughter STEPs into each box (export steps in its header). Daughters are separate objects so their visibility toggles |
| `MarineBoard-enclosure-bottom.step` / `-body.stl`                                    | Standard bottom: geometry reference / print mesh (opening up) |
| `MarineBoard-enclosure-top.step` / `-lid.stl`                                        | Standard lid: geometry reference / print mesh (already rotated for printing) |
| `MarineBoard-enclosure.step`, `MarineBoard-board.step`, `*.FCStd`, `MarineBoard.png` | Standard assembly, board model, FreeCAD documents; the PNG renders still show the v1.9 box |
| [`daughter-watermaker/enclosure/`](daughter-watermaker/enclosure/)                   | Watermaker box: `Watermaker-enclosure-{bottom,top,body,lid,fit}` plus `daughter-watermaker.step` |

**Ordering:** [`Documentation/MarineBoard-enclosure-PCBWay-BOM.xlsx`](Documentation/MarineBoard-enclosure-PCBWay-BOM.xlsx) is the v1.9 box's print + parts order sheet (printed parts, connectors with links, screws, cord, light pipe, sealant, fit rules); its sizes, hole count and screws are not the v2.0 box above. The connector shopping list is `Documentation/Enclosure Connector model and purchase link—10.9.xlsx`.

**v1.9 box.** The five v1.9 boards use the earlier build from `v1.9/enclosure/` (same script family): 129.4 × 107.9 × 44.0 mm closed, 12 mm bosses, 4 × M3×6 self-tapping board screws, six panel holes (TMP/RPM/ENBL west; GND/+12V/PWM LP20 and NO/CO/NC south; CAN, SH−/SH+ and LVL2/+12V/LVL1 east) with the legends in its own `.ai` files. The PCBWay order sheet above describes that box.

**Superseded:** `v1.00/PCBWay delivery 2026-08-15/Enclosure Design File (superseded)/` is PCBWay's earlier box (STEP/DXF, 4 × M3×5 board screws, 3 × M3×10 lid screws, no connector holes). Do not reuse it.

---

## Firmware notes (Sisu Mate)

### Board identity

- Target module: `esp32-s3-devkitc-1` / variant `esp32s3` with **octal PSRAM** if PSRAM used.
- Product role: **I/O + CAN + monitoring node** publishing to Home Assistant / MQTT / Signal K.
- **Do not** implement large RGB UI on this MCU; use network displays.
- Schematic title block: Title `Sisu Marine Board`, Company `Sisu`; `scripts/marineboard-version-bump.py` sets Rev and Date with each version bump.

### Suggested ESPHome / IDF pin constants

```text
CAN_TX       = GPIO5
CAN_RX       = GPIO6
I2C_SDA      = GPIO40
I2C_SCL      = GPIO41
TMP1         = GPIO15
INA_ALERT    = GPIO16  # U2 INA226 Alert: open drain, active low, R75 10 k pull-up (#19)
WD_HEARTBEAT = GPIO21  # U50 WDI + U51 CLK; DAUGHTER_EN
LED          = GPIO1   # v1.9+: WS2812B-2020 data (esp32_rmt_led_strip, GRB); v1.8: plain LED
BUZZER       = GPIO2
BOOT         = GPIO0   # button; usually leave as boot strap
# J1 daughter GPIOs 4, 7, 8, 9-14, 18, 38: role set by the daughter (daughter-interface.md §9)
```

**Watchdog heartbeat.** A daughter with outputs runs only while `DAUGHTER_EN` is high, and that needs GPIO21 edges inside the U50 window: faster than the timeout's **2.0 s minimum** (WDT = VDD: 2.0 / 2.5 / 3.0 s min/typ/max, TPS3813-Q1 SPRS288H §6.7) and slower than the lower window edge's **≈ 94 ms maximum** (WDR = GND, ratio 1:32, so 3.0 s / 32), with margin to both — e.g. a 0.5–1 s period. Start beating only once the role's control loop is healthy, and stop on any hard fault. Toggle GPIO21 in software from the control loop itself, never from LEDC, RMT or a hardware timer: those keep running when the CPU hangs, and a toggle faster than 500 µs may not register as a window violation (SPRS288H §7.3.2) (#285). The firmware is not written yet: `marine_board_base.yaml` has no GPIO21 heartbeat. The watermaker role also needs a **GPIO18** heartbeat for its on-board TPS3431, faster than its 1.51 s minimum timeout (`daughter-watermaker/technical spec.md` §1, #288).

### Buzzer

GPIO2 is a magnetic buzzer (KLJ-4020). **Do not drive it as a digital on/off** — a static high is silent.

**How to use** (`homeassistant/esphome/packages/marine_board_base.yaml`):

| From               | Action                                                                                                  |
| ------------------ | ------------------------------------------------------------------------------------------------------- |
| Device web UI / HA | Switch **Buzzer** on/off. Number **Buzzer tone Hz** sets the pitch first if you want a different alert. |
| YAML script        | `id(buzz_on).execute(2000);` then `id(buzz_off).execute();`                                             |
| C++ lambda         | `id(sys_buzz_out).update_frequency(2000.0f);` then `id(sys_buzz).turn_on();` / `turn_off();`            |

Use **different pitches (and/or on/off cadence) for different errors** so the sound itself says what is wrong. Alternator firmware today: warning (RPM gate) vs hard/latched fault. Add more tones the same way — pick a pitch, turn the helper on, pulse if you want a pattern.

Smoke test: turn **Buzzer** on from the device page; you should hear a tone.

### CAN

- Controller: ESP32-S3 TWAI/CAN @ **250 kbit/s**
- TX **GPIO5**, RX **GPIO6** (off UART0 since v1.9; the console is native USB, UART0 is on TP8/TP9)

### Bring-up order

On the first built board, run the power checks before step 1: the hot plug in *Input filter damping (#314)* and the load step in *3.3 V buck passives (#243)*.

1. USB-C flash (Boot + Reset)
2. Status LED (RGB on v1.9+) / buzzer smoke test (turn **Buzzer** on from the device web UI — see **Buzzer** above)
3. I²C scan → 0x40 (U2) plus the fitted daughter's addresses (`daughter-interface.md` §8)
4. CAN silent monitor on NMEA backbone (termination JP4 only if end node)
5. Heartbeat on GPIO21 → `DAUGHTER_EN` high at `J1` pin 8; stop it → low within 3.0 s (2.5 s typical)
6. Daughter outputs only with 12 V on the daughter's own terminal and a safe load — that daughter's spec

### Status LED firmware (v1.9)

- [`marine_board_base.yaml`](../../homeassistant/esphome/packages/marine_board_base.yaml) drives **D5** as an internal `esp32_rmt_led_strip` light with explicit bit timings for D5's tighter window (T0H 300 ns, T0L 950 ns, T1H 750 ns, T1L 700 ns, reset 300 µs). HA still sees the **Status LED** switch (plus a **Status LED brightness** number, default 35 %)
- Roles set `id(sys_led_color)` (0xRRGGBB) + `id(sys_led_owner) = true` and blink the switch; unowned boards (levels) get the base heartbeat: green flash = running, blue flash = HA API down, red blink = component error
- Alternator colours: blue idle/float, green charging, amber warning, red fault, purple shadow (blink patterns + buzzer unchanged). Freezer colours (v1.9+ only; v1.00 has a plain LED): see [`freezer_marineboard.yaml`](../../homeassistant/esphome/freezer_marineboard.yaml)
- v1.00 and v1.8 boards (plain LED on GPIO1) only show a dim flicker with this firmware — harmless
- **v2.0 has no separate power LED**, so `D5` is the board's only indicator. A configuration that drives it to zero brightness leaves no power indication at all; keep the base heartbeat or an explicit power colour on every role

---

## Programming

1. Connect USB-C
2. Hold **Boot** (Flash1), tap **Reset** → download mode
3. Flash (ESP-IDF / Arduino / ESPHome)
4. Release Boot, tap Reset to run

---

## v1.00 prototype (retired)

The first board built is **v1.00**, from the PCBWay delivery of 2026-08-15. **Retired 2026-10-20:** U3 (TPS5430 5 V buck) burnt during freezer bring-up aboard. The failure matches the U3 EN erratum below; the root cause is not confirmed. The board was not repaired. KiCad files: [`v1.00/`](../v1.00), byte-identical to `v1.00/PCBWay delivery 2026-08-15/Design Files/`. Everything else in this document describes the v2.0 motherboard; production boards are v1.9. The errata stay here as the record of why v1.9 changed.

These are the same on v1.00: Relay1 GPIO7, TMP1 GPIO15, I²C GPIO40/41, U2 INA226 @ 0x40, RPM GPIO4, PWM1 GPIO38, ENBL GPIO8, BUZZ GPIO2, Flash GPIO0, USB GPIO19/20.

Errata against v1.9:

| v1.00                                                            | Effect                                                       | Fixed in                                       | Prototype action (history)                                |
| ---------------------------------------------------------------- | ------------------------------------------------------------ | ---------------------------------------------- | --------------------------------------------------------- |
| U2 INA226 **VBUS reaches Vin+ only through series cap C10**      | Bus (house) voltage reads nothing                            | 1.9: VBUS tied to Vin+, C10 removed            | **Rework: bridge C10 with 0 Ω** (solder link or 0 Ω part) |
| U3 TPS5430 **EN tied to 12 V VIN**                               | Over its 7 V absolute maximum; the 5 V buck may fail early   | 1.9: EN floating (internal pull-up enables it) | Optional rework: lift U3 pin 5. Watch for a dead 5 V rail |
| GPIO1 status LED is a **plain LED (D17)**                        | The firmware's RGB status colours show only as a dim flicker | 1.9: WS2812B-2020 (D5)                         | None: status is shown elsewhere                           |
| CAN on **GPIO43 TX / GPIO44 RX** (UART0)                         | CAN firmware for v1.9 (GPIO5/6) does not match               | 1.9: GPIO5/6                                   | Do not use CAN on v1.00                                   |
| U15 TC4427 gate driver VDD on raw `+12V BAT`                     | Gate driver unprotected by the input fuse/diode              | 1.9: U23 MCP1407 on protected `+12V`           | Not used on the freezer (no field drive)                  |
| No CN4 header, no test pads TP1–TP6; spare GPIOs on **JPx** pads | Different spare-I/O access                                   | 1.9 / 1.10                                     | None                                                      |

---

## Design decisions since v1.9

Each decision fixes a fault found on v1.9 and goes straight into the v2.0 schematics; each subsection says what is fitted and what is still open. The v1.9 boards (PCBWay `W831004AS1P18`) are **not** reworked: their solderless mitigations are in [`temp-fix-v1.9.md`](../temp-fix-v1.9.md). CN1 on v1.9 is U5 on the v2.0 motherboard.

### Inlet clamp (#239)

**On v1.9.** `+12V BAT` reaches CN1 (battery in), CN2 (field supply), D8 (field freewheel), C42 and U16 (field opto) directly. D14 (SS56) and F1 (2 A) sit between the inlet and `VIN_FUSED`, where D6 (SMBJ18A, 600 W) is the only TVS. A load dump or surge on the battery lug therefore reaches CN1/CN2/D8/U16 before any clamp.

**Decision.** Fit a load-dump-rated TVS across `+12V BAT` at the battery inlet, and keep D6 on `VIN_FUSED` as the local clamp after D14/F1. **Fitted on the motherboard:** D50 SM8S18CAHE3 (`LCSC:DO-218AB`) across U5.

| Item          | Choice                                                                                                                                                                                                                                                                                      |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Inlet TVS     | **MCC SM8S18CAHE3** (AEC-Q101, **bidirectional/CA**), DO-218AB, 6.6 kW class, 18 V standoff, 29.2 V clamp at 226 A. Liown `SM8S18CA` (LCSC C2990546) is the same 18 V / 29.2 V / 6.6 kW class. Bidirectional because CN1 is ahead of D14: a reverse battery must not forward-bias the clamp |
| Location      | At CN1, across `+12V BAT` and GND, short wide path to the connector pin and the ground pour                                                                                                                                                                                                 |
| Local clamp   | D6 SMBJ18A stays on `VIN_FUSED`                                                                                                                                                                                                                                                             |
| Series device | None in the TVS branch. The vessel feeder fuse clears a failed-short TVS; the board fuse F1 is downstream and does not protect it                                                                                                                                                           |
| 24 V inlet    | **Not allowed.** 18 V standoff is a 12 V-system part                                                                                                                                                                                                                                        |

**Load-dump basis.** The fitted Leece-Neville ~320 A machine is externally regulated and has no internal rectifier or central suppression (INSTALLATION §6.2/§6.3.7). ISO 16750-2 Test A therefore applies: 12 V system, Us 79–101 V, Ri 0.5–4 Ω, td 40–400 ms, tr 10 ms. Test B (35 V, central suppression) is the fallback only if a suppressor is added at the alternator.

Worst case (Us = 101 V, Ri = 0.5 Ω, td = 400 ms), with the TVS clamping at 29.2 V:

```text
I_TVS = (101 - 29.2) / 0.5 = 143.6 A
P_TVS = 29.2 x 143.6      = 4.19 kW
E_TVS = 4.19 kW x 0.4 s   = 1.68 kJ
```

The SM8S18CAHE3 is in the 6.6 kW DO-218AB load-dump family, 18 V standoff / 29.2 V clamp at 226 A. The MCC datasheet states the series meets ISO 7637-2 5a/5b and the ISO 16750 load-dump test, varied by test condition. The 6.6 kW / 226 A figures are **10/1000 µs peaks**: the worst-case Test A current at 29.2 V is 143.6 A (inside 226 A), but the 400 ms energy is the open check. The 1.68 kJ above is a rectangular upper bound; the standard's decaying waveform gives less, and either must be compared with the datasheet's pulse-width derating curve (Fig. 1), not with the 10/1000 µs peak. If that check does not close, a board-level TVS is not sufficient for an unsuppressed alternator: the installation must fit a central suppressor at the alternator (Test B) or guarantee field de-excite before the battery disconnects. At Ri = 4 Ω the 10/1000 µs pulse is 17.8 A / 520 W. Test B (35 V): 11.6 A / 339 W.

**Downstream absolute maxima at 29.2 V (v1.9 topology).** The clamp is only useful if nothing behind it is over its limit:

| Part                         | Net                      | Limit            | 29.2 V                                                    |
| ---------------------------- | ------------------------ | ---------------- | --------------------------------------------------------- |
| TPS5430 (U3)                 | `VIN_FUSED` → `VIN_BUCK` | 40 V abs max     | OK                                                        |
| LMBR340 catch diode          | `SW_5V`                  | 40 V             | OK                                                        |
| SS56 (D14, cathode `VIN_RP`) | `VIN_RP` / `+12V BAT`    | 60 V             | OK; also blocks a reverse battery from the protected side |
| VS-43CTQ100S (D8)            | `+12V BAT` / `PWM_DRIVE` | 100 V            | OK                                                        |
| PC817 (U16, U17)             | `+12V BAT` / `+12V`      | 35 V VCEO        | OK                                                        |
| INA226 (U18, U19)            | `+12V`                   | 36 V VBUS        | OK                                                        |
| C19, C42                     | `VIN_FUSED` / `+12V BAT` | 50 V             | OK                                                        |
| BUK762R4-60E (Q4)            | `PWM_DRIVE`              | 60 V             | OK                                                        |
| **S8050 (Q2, Q3)**           | `+12V` / buzzer          | **25 V VCEO**    | **FAIL** on v1.9. **v2.0:** Q2 gone; Q3 is MMBT5551 (160 V) on 3.3 V, **PASS** |
| **MCP1407 (U23)**            | `+12V`                   | **20 V abs max** | **FAIL**                                                  |

The two failures were part of this decision: replace Q2/Q3 with a 40 V+ NPN and U23 with a 35 V+ gate driver (e.g. IXDN609, 4.5–35 V). A local clamp/regulator on U23's feed is the fallback, not preferred. Do not run a v1.9 board into a load dump; the inlet TVS temp fix in `temp-fix-v1.9.md` limits the exposure but does not change the U23/Q2 ratings.

**Where those parts are on v2.0.**

| Part | Now | State |
| --- | --- | --- |
| Q3 buzzer driver | Motherboard `esp32` sheet | **Fitted:** MMBT5551 (160 V VCEO) |
| Q2 relay driver, U17 | Left with the relay for the daughters | Rated on the daughter that carries the relay |
| U18, U19 INA226 | Levels daughter | 36 V VBUS; that board's own 12 V inlet |
| U16, D8, Q4, U23 | Alternator daughter | **U23 is still MCP1407 (20 V abs max): open, #239.** The fallback is now drawn: U23 runs from the U25 LM317L rail (12.33 V max) behind F4 and the D22 SMBJ18A clamp (#304). The 35 V candidate (IXDN609) is in no project library yet; the load-dump energy check stays on #239 |

**Daughter 12 V is not behind D50.** A daughter's load terminal is wired to the battery on its own, and 12 V never crosses `J1`, so the motherboard clamp protects only the motherboard. The alternator daughter's `+12V BAT` (`CN2.1`, `D8`, `U16.4`) has no inlet TVS today; that daughter needs its own load-dump clamp sized as above (#239 / #272). Its `D22` SMBJ18A clamps only the gate-rail branch behind the `F4` PTC (#304), not the field feed.

**Machine data still open.** The fitted machine's own datasheet (Us, Ri, duration) is not in this repo, and the installation only fixes the topology: external field regulator, no internal rectifier or central suppression. ISO 16750-2 Test A (79–101 V, 0.5–4 Ω, 40–400 ms) is therefore the bounding class, not a machine-specific measurement. The acceptance box *Calculation against the fitted alternator's Us, Ri and duration* stays open until the owner supplies that datasheet or a bench capture.

**Reverse battery.** On v1.9, CN1 is ahead of D14, so a reversed battery puts −12 V on CN2, D8, C42 and U16. The bidirectional clamp does not conduct there (18 V standoff), and D14 protects the rest. On v2.0 the motherboard side is D14-protected the same way; U16's phototransistor is on the alternator daughter's unfused `+12V BAT` and stays the exposed part until #238's collector fuse is fitted.

**Status.** Motherboard: clamp and Q3 fitted. Open on #239: U23's 35 V replacement, the alternator daughter's own inlet clamp, and the fitted alternator's Us/Ri data (*Machine data* above).

**Sustained overvoltage (12 V board only).** The TVS is a pulse clamp, not a regulator. A stuck charger, a 24 V battery, or any sustained voltage above the 18 V standoff holds the TVS in breakdown and destroys it. v1.9 has no overvoltage disconnect. The only protection is the vessel feeder fuse, the ENBL/BMS charge-permit interlock, and the rule that this board is 12 V only. A sustained-overvoltage disconnect is a separate decision, not taken; do not fit this board on a 24 V system.

### Field fail-off enable (#238)

**On v1.9.** GPIO38 → R29 1 kΩ → U16 PC817 LED. U16's phototransistor has its collector on raw `+12V BAT` and its emitter on the U23 MCP1407 input (R32 10 kΩ to GND, R50 120 Ω series). U23 drives Q4's gate; R40 10 kΩ holds the gate low. A shorted U16 output therefore pulls the driver input high and turns Q4 on with no GPIO involvement. U16's collector is also ahead of F1.

**Decision, as fitted on v2.0.** The first design (a 74LVC1G08 ENBL AND, a BSS84 switch in U23's supply, a gate-monitor divider and a 0.25 s watchdog, all on one board) was split by the move to daughters:

| Part of #238 | Where | State |
| --- | --- | --- |
| Hardware watchdog → enable | Motherboard U50 TPS3813K33-Q1 + U51 latch → R72/C54 delay → U52 → `DAUGHTER_EN` | **Fitted.** 2.5 s typical timeout (2.0–3.0 s); failure table in § *Main board and daughter boards* |
| Field gated on `DAUGHTER_EN` | Alternator daughter | **Not fitted, owner decision:** the field stays live so the machine can still charge if the ESP hangs; off is the operator's field and controller-power switches (`daughter-alternator/technical spec.md` §5, failure table §6) |
| Gate-source clamp on Q4 | Alternator daughter | **Drawn, EE sign-off open (#298):** D21 is a BZT52C15 15 V zener (13.8-15.6 V knee, about 17 V at 50 mA) on a gate rail regulated to 12.33 V max (#304). It replaces the P6SMB16CA, whose 23-26 V clamp sat above Q4's 20 V Vgs limit. See the alternator spec §5a |
| U16 collector behind a fuse | Alternator daughter | **Open, #238:** `U16.4` is still on unfused `+12V BAT` |
| Q4 drain-source short | Alternator daughter | **Residual:** field on regardless of the gate; needs a series field disconnect or a field-current monitor. F3 protects the wiring, not the alternator |

The watermaker daughter gates its outputs on `DAUGHTER_EN` **and** its own GPIO18 watchdog (`U15` + `U26` latch, #288); the fridge daughter keeps its own GPIO18 watchdog (`daughter-interface.md` §9). Hard ceilings (`ALT_I_CEIL`, `HOUSE_V_CEIL`, `ALT_T_CEIL`) are unchanged. Heartbeat firmware: § *Firmware notes*.

### 4–20 mA loop protection (#237)

**As built on v1.9.** `+12V` → U5/U6 pin 1 → sensor → `LVL1`/`LVL2` → R35/R36 10 Ω → R38/R39 3.9 Ω shunt → GND. On that board there was no series fuse, no reverse blocking and no TVS at the connector. A loop short left 13.9 Ω and drew 0.86 A; a shunt short left 10 Ω and drew 1.2 A. R35/R36 dissipated 7.4 W and R38/R39 2.9 W in 0805 bodies; F1 (2 A) never cleared. D18/D19 (ESD5Z3.3) conducted on the shunt node under that fault.

**Decision.** Add the same protection to each loop:

| Item                                                                                     | Part                                | Rating / effect                                                                                                                                                                |
| ---------------------------------------------------------------------------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Series PPTC between `+12V` and U5/U6 pin 1                                               | Littelfuse **1206L010/60WR**        | 0.10 A hold, 0.25 A trip, 60 V; 0.86 A fault trips it; ≈1.5–6 Ω initial, so ≈0.03–0.12 V at 20 mA                                                                              |
| Reverse-blocking diode in the return, **anode at `LVL1`/`LVL2`, cathode toward R35/R36** | **SS14** (already in the BOM)       | 40 V, 1 A; ≈0.25 V at 20 mA. A reverse-wired loop reverse-biases it: the loop is open, no current, no board damage; the sensor itself sees reverse polarity, so label the loop |
| Connector TVS                                                                            | **SMBJ15A** at `LVL1`/`LVL2` to GND | 15 V standoff (off at 12 V), 24.4 V clamp; inside the INA226 36 V input                                                                                                        |
| Existing ESD                                                                             | D18/D19 stay                        | Clamp the shunt node after R35/R36                                                                                                                                             |

**Normal operation.** At 20 mA the added drop is ≈0.28–0.37 V (PPTC + diode); adding the existing 0.278 V in R35/R36 + R38/R39 gives ≈0.56–0.65 V total, so the sensor sees ≈11.35–11.44 V at a 12 V feed. The shunt still sees 78 mV (inside ±81.92 mV) and the INA226 calibration is unchanged: the PPTC and diode are outside the shunt. Check the sensor's minimum operating voltage before release; the SW-LT100 data sheet gives 12 V nominal with no tolerance, so a sensor that needs 12 V minimum needs a lower-drop feed (P-MOSFET current limit) instead of the PPTC.

**Fault.** A short or reverse loop draws 0.86 A. The 1206L010 holds 0.10 A and trips at 0.25 A, so 0.86 A is over trip — but the **time to trip at 0.86 A is not specified in this record**. Read the datasheet's time-to-trip curve and gate the design on the 1-minute short/reverse test; until that test, R35's 7.4 W pulse energy is unverified. If the trip is too slow, use the 50 mA-hold `1206L005/60WR` or a current-limited feed.

**Fitted.** The loops moved to the levels daughter ([`daughter-levels/technical spec.md`](daughter-levels/technical%20spec.md), #273), which carries this protection per loop: a 100 mA PPTC (F5/F6), the SS14 reverse block (D23/D24) and the connector TVS (D25/D26, SMBJ18A — the daughter settled on 18 V standoff, not the 15 V in the table above). The v1.9 unprotected-loop fault cannot recur on the daughter. The short/reverse 1-minute bench test and the production rebuild/DRC remain phase-5 (#274) work, and stay open until a board is in hand.

### TPS5430 ENA and test point (#240, #299)

**On v1.9.** U3 ENA (pin 5) floats. The buck starts at the chip's own UVLO, 5.3 V typical and 5.5 V maximum, and there is no ENA test point.

**Decision (#299): ENA floats on v2.0 too, with TP7 on it.** The #240 divider (R56 61.9 kΩ / R57 10 kΩ from `VIN_FUSED`) is removed. The net `/BUCK_ENA` holds only `U3.5` and **TP7**. On the bench, pull TP7 to GND to hold the buck off.

Why the divider went:

- **The datasheet wants ENA floating or open-drain.** SLVS632K Table 4-1 pin 5: "Float the pin to enable." §6.3.3: the pin has an internal pull-up; "If an application requires controlling the ENA pin, use open drain or open collector output logic to interface with the pin." A resistor divider to ground is neither.
- **It fails on current silicon.** TI E2E thread 1605872 (2025): after a PCN, TPS5430 date codes 2530, 2533 and 2535 failed to start with a resistor on ENA, at a 100 % rate on one production line. TI's answer was to leave ENA floating. This board cannot choose its date code.
- **It never set a defined threshold.** The datasheet gives ENA a rising threshold of 1.3 V maximum with no minimum, and a falling threshold of 0.5 V minimum with no maximum. The divider therefore gave "start at or below 9.0 V" and no defined stop.
- **This board should not stop on a low battery.** Cranking pulls the bank down to 9-10 V, and lower on a weak battery. An alternator controller that resets on every engine start is worse than one that runs down to the chip UVLO. Deep-discharge protection is the BMS's and the battery switch's job.

A datasheet-legal battery UVLO would be an open-drain supervisor on ENA, for example TPS3760A012DYYR: 65 V, 0.8 V ±1 % adjustable sense, open-drain active-low output, 300 nA leakage against the 5 µA ENA pull-up. It is not fitted, for the cranking reason above. If a stop threshold is ever wanted, that part is the route, not a divider.

**Clamp tolerance.** Nothing on ENA sees `VIN_FUSED`, so the 29.2 V inlet clamp cannot reach the 7 V ENA absolute maximum.

### Input filter damping (#314)

**Circuit.** `VIN_FUSED` → L2 22 µH (±30 %, 54 mΩ typical / 73 mΩ maximum DCR) → `VIN_FILT` → L3 bead → `VIN_BUCK`, where C16 (4.7 µF 50 V X7R) and C17 (10 µF 50 V X5R) sit at the TPS5430 input. C15 in series with R11 runs from `VIN_FILT` to GND. That is the parallel Rd–Cd damping leg from the input-filter chapter of Erickson & Maksimović, *Fundamentals of Power Electronics*: with n = Cd/C and R0 = √(L/C), the optimum Rd is R0·√((2+n)(4+3n)/(2n²(4+n))), and the peak output impedance at that optimum is ‖Zo‖ = R0·√(2(2+n))/n.

**Why the drawn part failed twice.** 47 µF 35 V does not exist in 1206; TDK and Samsung stop at 25 V. The 25 V part v1.9 carries keeps about 5.9 µF at 12 V (TDK's data for its own 1206 47 µF 25 V, standing in for the Murata part), so n ≈ 0.84 and the optimum Rd is about 2.9 Ω. R11 = 0.2 Ω is 15 times too small. The filter then peaks at 9.0 Ω at 7 V and 12.1 Ω at 9 V (with the losses of the nominal column below), above the converter's input impedance at the 1.1 A budget (7.1 Ω and 11.7 Ω), so Middlebrook's condition fails at low line even with nominal parts.

**Decision.** C15 = **TDK C3225X7R1H226M250AC**, 22 µF ±20 % 50 V X7R **1210**. R11 = **Vishay RCS12061R80FKEA**, 1.8 Ω ±1 % anti-surge thick film, **1206**. Both footprints change (C15 1206 → 1210, R11 0201 → 1206), so the layout needs Update PCB from Schematic.

Capacitance after DC bias, from the makers' numeric data the way *C4/C8 DC bias* reads it (Samsung for C16/C17, TDK for C15), with L at 22 µH. The last two columns are the lossless formulas above:

| Vin    | C16 + C17 | C15     | n = C15/C | R0 = √(L/C) | f0       | Optimum Rd | Peak ‖Zo‖ at optimum |
| ------ | --------- | ------- | --------- | ----------- | -------- | ---------- | -------------------- |
| 7.0 V  | 10.0 µF   | 18.5 µF | 1.85      | 1.48 Ω      | 10.7 kHz | 1.42 Ω     | 2.22 Ω               |
| 9.0 V  | 8.55 µF   | 16.8 µF | 1.97      | 1.60 Ω      | 11.6 kHz | 1.48 Ω     | 2.30 Ω               |
| 12.0 V | 7.11 µF   | 14.2 µF | 2.00      | 1.76 Ω      | 12.7 kHz | 1.61 Ω     | 2.49 Ω               |
| 14.4 V | 6.10 µF   | 12.3 µF | 2.01      | 1.90 Ω      | 13.7 kHz | 1.73 Ω     | 2.67 Ω               |
| 15.5 V | 5.72 µF   | 11.5 µF | 2.00      | 1.96 Ω      | 14.2 kHz | 1.79 Ω     | 2.77 Ω               |

The optimum Rd moves from 1.42 Ω to 1.79 Ω across the battery range, and up to 2.04 Ω with L at +30 %. 1.8 Ω sits inside that spread.

**Against the converter.** Inside its loop (about 18 kHz crossover in TI's design example for this L5/C20) the TPS5430 draws constant power, which looks like a negative resistance of ‖Zin‖ = Vin²/Pin, with Pin = 5.37 V × I / 0.85. I is 1.1 A, the F2 budget (*12 V line current*), and 2 A, the F2 rating, as a stress case. Peak ‖Zo‖ with R11 = 1.8 Ω, at nominal parts and at the worst corner found (L +30 %, C16/C17 +10 %, C15 −20 %, L2 resistance set to zero; C16/C17 at −20 % was also run and is milder). The nominal column keeps L2's 54 mΩ typical resistance, 10 mΩ ESR on C16/C17, 7.5 mΩ on C15, and L3 as 0.3 µH:

| Vin    | Peak ‖Zo‖, nominal | Peak ‖Zo‖, worst corner | ‖Zin‖ at 1.1 A | Margin  | ‖Zin‖ at 2 A | Margin  |
| ------ | ------------------ | ----------------------- | -------------- | ------- | ------------ | ------- |
| 7.0 V  | 2.17 Ω             | 3.12 Ω                  | 7.05 Ω         | 7.1 dB  | 3.88 Ω       | 1.9 dB  |
| 9.0 V  | 2.23 Ω             | 3.24 Ω                  | 11.7 Ω         | 11.1 dB | 6.41 Ω       | 5.9 dB  |
| 12.0 V | 2.37 Ω             | 3.56 Ω                  | 20.7 Ω         | 15.3 dB | 11.4 Ω       | 10.1 dB |
| 14.4 V | 2.53 Ω             | 3.91 Ω                  | 29.8 Ω         | 17.7 dB | 16.4 Ω       | 12.5 dB |
| 15.5 V | 2.62 Ω             | 4.10 Ω                  | 34.6 Ω         | 18.5 dB | 19.0 Ω       | 13.3 dB |

7 V is the lowest point that matters. Below about 6.5 V the TPS5430 sits at its 87 % maximum duty, stops regulating 5.37 V and stops drawing constant power. At the 1.1 A budget the margin is 7 dB or more everywhere; only the 2 A stress case at 7 V falls to 1.9 dB.

**Hot plug.** Closing the battery switch steps `VIN_FUSED`, and L2 rings into ceramics that lose capacitance as they charge. A time-step model of the input gives the `VIN_BUCK` peaks below. It uses 1 µH and 50 mΩ of wiring, 40 mΩ for F1 and its holder, D14 as 0.35 V plus 30 mΩ that blocks reverse current, C19 0.1 µF, D6 as a 20 V knee with 0.5 Ω, L2's 54 mΩ, L3 as 0.3 µH, the ESRs and bias curves of the *Against the converter* model, and the TPS5430 still off. Above 25 V, where TDK's data for the drawn 25 V part stops, its curve continues on the log slope of its last segment. L2's datasheet curve stops at 4 A (12 µH, from 21.5 µH at zero current), while a hot plug drives 10 A to 40 A through it, so the model runs twice: once with L2 linear at 22 µH, once with L2 saturating as L = 21.5 µH / (1 + (I / 4.29 A)^3.33), fitted to the datasheet points. The real part lies between the two.

| Bus at hot plug | As drawn, linear L2 | As drawn, saturating L2 | Fitted, linear L2 | Fitted, saturating L2 | R11 energy (fitted) |
| --------------- | ------------------- | ----------------------- | ----------------- | --------------------- | ------------------- |
| 12.8 V          | 36.1 V              | 21.4 V                  | 18.1 V            | 17.5 V                | 1.8–2.0 mJ          |
| 14.4 V          | 43.9 V              | 24.2 V                  | 20.4 V            | 20.3 V                | 2.2–2.5 mJ          |
| 15.5 V          | 49.8 V              | 26.3 V                  | 22.0 V            | 22.3 V                | 2.5–2.9 mJ          |

With a linear L2 the drawn filter would pass the TPS5430's 40 V VIN absolute maximum on a hot plug at charging voltage; with L2 saturating it stays near 26 V. The fitted filter peaks at 22 V to 23 V in both models. Setting L2's resistance and D14's drop to zero and moving D6's knee to its 22.1 V maximum raises that to about 28 V, and 31 V at the worst corner below, still clear of 40 V.

The worst R11 pulse found (C15 +20 %, C16/C17 +10 %, 0.5 µH and 20 mΩ of wiring, 15.5 V) is 3.5 mJ at 124 W peak, about 28 µs wide, with a linear L2, or 2.9 mJ at 213 W, about 14 µs wide, with L2 saturating. Vishay's single-pulse curve for RCS1206 e3 allows about 238 W at 28 µs and 277 W at 14 µs (read from the vector plot in the datasheet), a margin of 1.3× to 1.9×. With L2's resistance and D14's drop set to zero as well, the saturating case reaches 368 W at about 10 µs, above the curve's 298 W there. That bound stacks a lossless L2, an ideal diode and an L2 that keeps collapsing past 4 A without the floor a real core has. The curve holds for fewer than 1000 pulses (a hot plug a day for almost three years), and it is a drift limit (the resistance change of 8000 h at rated power), not the failure point. The same plot gives Vishay's anti-surge 0402 only about 13 W at 28 µs, so the 0201 had to go. Steady ripple in R11 is a few milliwatts; the hot plug sizes it. **Bring-up:** on the first built board, scope `VIN_BUCK` and the voltage across R11 through a hot plug at 14.4 V. If R11 sees more than about 250 W, Vishay's CRCW12101R80FKEAHP (1210, pulse proof) allows about 490 W at 14 µs and 570 W at 10 µs on its single-pulse curve.

**Rejected.** A 22 µF 35 V 1206 (TDK C3216X5R1V226M160AC) keeps the footprint but holds only 5.2 µF at 12 V (n ≈ 0.74). At its best Rd, 2.7 Ω, the worst-corner margin is 2.3 dB at 7 V and 1.1 A, and negative at 2 A. A 47 µF aluminium electrolytic with its ESR as Rd would give n of 5 to 7, but its ESR rises several-fold when cold, its electrolyte dries out in a box that reaches 65 °C, and the can takes several times the board area.

### 3.3 V buck passives (#243)

**On v1.9.** L1 is a Murata DFE252012F-1R0M (1008), 40 mΩ maximum DCR against the SY8089 app note's under-30 mΩ. C4/C8 are 22 µF X5R **0402** with no published DC-bias curve. R8/C6 were 22 k / 6.8 pF in the first findings report.

**Decision.** **Fitted on the motherboard** (`rail_3v3` sheet):

| Item  | Choice                                                                                                                                                                                                 |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| L1    | **Coilcraft XGL4020-102MEC**, 1.0 µH ±20 %, DCR **8.2 mΩ typ / 9.0 mΩ max**, Isat 3.8 A (10 % drop) / 6.3 A (20 %), Irms 8.8 A (20 °C rise). Footprint `Inductor_SMD:L_Coilcraft_XxL4020` (4.0 × 4.0 mm) |
| R8/C6 | 22.1 kΩ 1 % / 22 pF, the app-note values                                                                                                                                                               |
| C4/C8 | **Samsung CL31A226KAHNNNE**, 22 µF ±10 % 25 V X5R **1206**, both: 17.5 µF left at 3.3 V (C4) and 13.6 µF at 5 V (C8). Neither 0805 checked keeps 10 µF at 5 V once tolerance counts (*C4/C8 DC bias*)       |

The 0.75 A ripple and 2.4 A peak at a 2 A load ([`findings-report.md`](Documentation/findings-report.md), L1) sit well inside the new part's 3.8 A Isat. The 4 × 4 mm body replaces the 2.5 × 2.0 mm 1008 one and C4/C8 grow from 0805 to 1206, so U1/L1/C4/C8 need re-placing in the layout. **Bring-up:** a load step on `+3.3V` on the first built board confirms the loop; with R8/C6 at the app-note values it is a check, not an open item.

**C4/C8 DC bias.** The SY8089 app note wants more than 10 µF at the pin ([`findings-report.md`](Documentation/findings-report.md), *The 22 µF ceramics*). The numbers below are points from each maker's own data series behind its DC-bias chart, not values read off a plot: Samsung's product pages (25 °C, 120 Hz, 0.5 Vrms) and TDK's product center. C8 sits at about 5 V: the 5.37 V buck output less the D4 drop, or VBUS less the D1 drop.

| Part                                                       | Case | 3.3 V (C4) | 5.0 V (C8) | 5.0 V at −tolerance |
| ---------------------------------------------------------- | ---- | ---------- | ---------- | ------------------- |
| **Samsung CL31A226KAHNNNE**, 22 µF ±10 % 25 V X5R (fitted) | 1206 | 17.5 µF    | 13.6 µF    | 12.3 µF             |
| TDK C3216X5R1E226M160AB, 22 µF ±20 % 25 V X5R              | 1206 | 16.7 µF    | 12.9 µF    | 10.3 µF             |
| Samsung CL21A226MAQNNNE, 22 µF ±20 % 25 V X5R              | 0805 | 14.9 µF    | 10.7 µF    | 8.6 µF              |
| TDK C2012X5R1E226M125AC, 22 µF ±20 % 25 V X5R              | 0805 | 14.7 µF    | 10.3 µF    | 8.2 µF              |

Only the 1206 parts stay above 10 µF at 5 V with tolerance counted; the two 0805s pass at nominal and fail once it is counted. The Samsung part is fitted for its ±10 % tolerance. TDK's 1206 confirms the numbers but is not an alternate: ±20 % plus TDK's −40 °C curve leave it about 9.2 µF. Cold costs the fitted part more under bias than without it: Samsung's 12.5 V bias-temperature series falls 10.4 % from 25 °C to −40 °C, against 7.9 % unbiased. Taking the steeper figure, the fitted part keeps 14.1 µF at 3.3 V and 11.0 µF at 5 V at −40 °C after tolerance. At the 5.37 V buck setpoint with no D4 drop it holds 12.9 µF at 25 °C.

### USB VBUS protection (#242)

**On v1.9.** D+/D− have H5VL10B clamps; VBUS has none. VBUS carries C1 10 µF + C7 0.1 µF and feeds `+5V_VCC` through D1 (SS14 on v1.9, **SS34** on v2.0 per #281), where C8 22 µF sits at the SY8089 input (6 V absolute maximum, 5.5 V operating).

**Decisions.** Owner 2026-12-13 (option a): a power-line TVS at the receptacle and no load switch. Owner 2026-12-24: add the inrush limiter after all. Both are fitted on the motherboard (`esp32` sheet). The path is now J2 VBUS → D22, C1, C7 → **U54 eFuse** → `VBUS_FUSED` → D1 → `+5V_VCC`.

**TVS.** **D22 ST ESDA7P120-1U1M**, cathode (pin 1) on `VBUS`, anode on GND, footprint `Diode_SMD:ST_QFN-2L_1.6x1.0mm`. ST AN4871 §3 names the ESDA7P60/ESDA7P120 for a 5 V VBUS; the P120 is the one with a 5.5 V standoff.

| Parameter (DS14419 Table 4) | ESDA7P120-1U1M                       | Requirement                                   |
| --------------------------- | ------------------------------------ | --------------------------------------------- |
| Standoff `VRM`              | 5.5 V, ≤1.5 µA                       | A 5.25 V host must not make it conduct        |
| Breakdown `VBR` at 1 mA     | 6.4–7.2 V                            | —                                             |
| IEC 61000-4-2 +8 kV contact | 7.7 V typ at 30 ns                   | Level 4 at a touchable connector              |
| 8/20 µs surge               | 10.0 V max at 80 A, 11.5 V at 120 A  | EOS from a faulty charger or cable            |
| Capacitance                 | 800 pF typ                           | Adds 0.0008 µF to VBUS                        |

**Inrush limiter.** **U54 TI TPS259621DDAR**, a 2.7–19 V, 2 A eFuse (21 V absolute maximum, 89 mΩ typical) in SO-8 PowerPAD (`Package_SO:TI_SO-PowerPAD-8_ThermalVias`), sits between `VBUS` and D1. The 1 suffix is the auto-retry variant. Its parts, with values from TI SLVSET8A:

| Part (SLVSET8A) | Value                      | Sets                                                                                                                                  |
| --------------- | -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| R76 / R77       | 220 kΩ / 100 kΩ on EN/UVLO | On at 3.73–3.96 V, off at 3.41–3.67 V. EN stays at 6.65 V or less up to U54's 21 V absolute maximum (EN maximum 7 V)                  |
| R78             | 402 kΩ on OVCSEL           | 5.7 V clamp: above 5.54–5.83 V in, OUT holds 5.28–5.61 V within 5 µs. TI names 400 kΩ; its E2E answer (thread 1295534) accepts 402 kΩ |
| C57             | 47 nF X7R on dVdt          | Output slew 0.74–1.18 V/ms, 0.89 V/ms typical (Equation 4): 0 to 5 V in 4.2–6.7 ms                                                    |
| R79             | 909 Ω on ILM               | Current limit 0.95–1.05 A (table row), then thermal shutdown at 157 °C and a retry every 95 ms                                        |
| FLT             | Not connected              | Open drain; nothing reads it                                                                                                          |

R79 sets about 1 A rather than U54's 2 A maximum. USB powers logic and flashing only, a USB 2.0 port supplies 0.5 A, and the lower limit halves U54's heat in a short.

**The 10 µF rule.** At plug-in the host charges only C1, C7 and D22, because U54 starts off and then ramps. Murata's DC-bias data for C1 (GRM21BR61H106KE43 in SimSurfing, 25 °C) gives 6.4 µF at 5 V. The charge from 0 to 5.25 V is 44.4 µC, or 48.8 µC at +10 % tolerance. With C7 that is at most 49.4 µC, below the 52.5 µC that 10 µF takes to 5.25 V, so the host side counts as 9.4 µF. The nominal sum is 10.1 µF.

**The ramp.** U54 then charges what sits behind D1 at its set slew: C8, the three 0.1 µF parts and C53 on `+5V_DTR`. That is 23.3 µF nominal, or 25.6 µF with no bias loss and +10 %. At the fastest slew it draws 30 mA, against the 114 mA that the rule's 44 Ω load draws at 5 V. Each 10 µF a daughter adds on `+5V_DTR` costs 12 mA more. About 3 ms in, the SY8089 passes its 2.5 V UVLO and runs its own 1 ms soft start (`tSS`), charging the ≈52 µF on the 3.3 V side (`+3.3V`, `ESP_3V3`, `+3V3_DTR` and daughter decoupling). That draws roughly 0.1–0.2 A for about 1 ms, with or without U54, because the soft start is the SY8089's own limiter. U54 dissipates about 0.5 W at most during it, and TI's thermal-shutdown plot (Figure 55) shows no trip at 1.14 W and 85 °C.

**Overvoltage.** The clamp closes the DC gap that option a left open. For any VBUS up to 19 V (21 V absolute maximum), U54 holds OUT at 5.28–5.61 V, so the SY8089 sees at most 5.61 V less the D1 drop, inside its 6 V absolute maximum. D22 still conducts from 6.4–7.2 V and is not a DC clamp. A high-current broken charger heats it and may destroy it, but the fault no longer reaches the SY8089. While clamping, U54 dissipates (VIN − 5.45 V) × the load current and cycles on thermal shutdown if the fault stays. Above 21 V U54 is out of its own rating; a USB source only goes above 5 V after a PD or QC handshake, which `J2` never makes (5.1 kΩ Rd only; PD is on `J3`, #324).

**ESD strike.** No TVS can stay off at 5.5 V and also clamp below 6 V, so D22 limits the receptacle and C1 holds the node. An IEC 61000-4-2 8 kV contact discharge is 150 pF × 8 kV = **1.2 µC**. All of it on C1 at its 5 V value (6.4 µF, 5.8 µF at −10 %) is **0.21 V** at most, so a 5.25 V host gives 5.46 V, under U54's 5.54 V clamp threshold. The receptacle itself peaks far higher for the first few nanoseconds (AN4871 shows the sibling ESDA7P60 at 18.5 V before it settles to 7.5 V); 7.7 V is D22's value at 30 ns, and U54's IN pin is rated 21 V. The SY8089 now sits behind U54, D1 and C8. Place D22 within a few millimetres of J2, ahead of C1, with its own ground via.

**Layout.** C7 doubles as U54's input capacitor; TI asks for 0.01 µF or more close to IN and GND. Keep R76–R79 and C57 next to their pins with short returns to U54's GND pin, and solder the exposed pad to the GND pour; the footprint carries the thermal vias (SLVSET8A §11.1). `VBUS_FUSED` is in `RAIL_5V_2A` with `VBUS`. U54 and its five parts are new, so the layout needs Update PCB from Schematic.

**Rejected limiters.** A 5.5 V load switch with a slew pin (TPS22917 class) is rated 6 V absolute maximum at the receptacle and has no clamp. TPS22810 (20 V absolute maximum, slew pin) survives a fault but passes it on to the SY8089. A discrete P-FET with an RC gate has no clamp, its ramp follows the FET's threshold spread, and it needs more parts to stay off at the plug-in edge. A series PPTC (the 2026-12-12 suggestion) has too little cold resistance to slow a capacitor charge; it only stops a sustained overcurrent. Shrinking C8 is out, because #243 needs C8 at 10 µF or more at 5 V.

**Bench (open on #242).** Scope the VBUS current at plug-in. Expect a short C1 spike at contact, then a 4–7 ms ramp at 10–30 mA with the 0.1–0.2 A, 1 ms SY8089 bump in it. Then run an ESD strike or accept the calculation above.

### INA226 Alert to GPIO16 (#19)

**Wiring.** U2 pin 3 (`~Alert`, open drain) drives `INA_ALERT` to ESP32 GPIO16, with R75 10 kΩ to `+3.3V` on the `battery_monitor` sheet. The pin is active low by default (APOL = 0). The INA226 pulls it to 0.4 V or less at 3 mA (SBOS547C, VOL), and R75 draws 0.33 mA. On v1.9, U2 pin 3 is not connected.

**Why GPIO16.** It was a spare pad that is neither a strap nor a JTAG pin, and it works at 3.3 V. *Pins not routed on U8* gives the reasons the other spares were passed over; GPIO47 and GPIO48, for example, run at 1.8 V on the N32R16V (ESP32-S3-WROOM-2 datasheet v1.7, pin table note 2). GPIO17 is still free.

**For the firmware.** The INA226 has one Alert Limit Register and watches one function at a time: shunt over- or under-limit, bus over- or under-limit, or power over-limit. If several are enabled, the highest bit wins (SBOS547C §6.3.1.2). The fast path therefore covers one quantity, such as a shunt over-limit for alternator current, and the 250 ms loop keeps the other ceilings. The chip compares after every conversion of that quantity, not after averaging, so the conversion time sets the delay. With Alert Latch Enable (LEN) set, the pin stays asserted until firmware reads Mask/Enable or writes the Configuration register, so a component setup or an I²C re-init also clears it. The path stays off by default and is turned on only in a v2.0 board's config, because GPIO16 floats on v1.9. The flag, the fast path and the latch handling come with the v2.0 bring-up firmware (#274); they are the open boxes on #19.

**Levels daughter.** U18 and U19 leave Alert unconnected. The tank loops need no fast path, and TI allows the pin to float when unused (SBOS547C §6.3.1.2).

### USB-C PD 15 V input (#324)

**Why.** A USB PD charger or power bank on `J3` runs the whole board through the 12 V chain (F1, the input filter, the TPS5430 and the full 2 A 5 V budget) on the bench, with no 12 V supply. `J2` stays the 5 V programming port (#242). Not on v1.9.

**Why 15 V.** Every PD source above 27 W must offer a fixed 15 V in both PD R3.1 and R3.2, and R3.2 allows extra fixed voltages only below 9 V, so fixed 12 V is going away (TI SLYPA55). After U56 and D74, `VIN_RP` sits near 14.5 V, inside the 9–15 V battery range the 12 V chain is built for.

**Path.** `J3` VBUS → D73, C58, C59 (`VBUS_PD`) → **U56** → `VIN_PD` → **D74** → `/power/VIN_RP` → F1 and the rest of the 12 V chain. D74 joins after D14 and before F1, the way D1 and D4 share `+5V_VCC`. With a battery on U5 as well, the higher source carries the load: D14 keeps USB out of the bank, and D74 plus U56's reverse-current blocking keep the battery out of `VBUS_PD`.

**Not on `+12V BAT`.** That net is the house bank: U5, D50 and, through JP2, the INA226 bus input. USB there would back-feed the bank, and a 15 V reading there would trip the 14.4 V `HOUSE_V_CEIL` ceiling, which latches the alternator field off (`marine_alternator.yaml`). After D14 the bank and its reading are untouched, so this change does not touch the hard ceilings.

| Part            | Value                      | Sets                                                                                                                                                                                                                                |
| --------------- | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| U55             | WCH CH224A, ESSOP-10       | PD sink. VHV, VBUS, CC and PG are rated 32 V (WCH CH224 V2.1 §8.1.1); it runs from VHV 3.3–30 V at 1.8 mA typical. CC1/CC2 go straight to the chip, as in WCH's §6.1.1 reference schematic                                          |
| R80             | 56 kΩ on CFG1              | Asks for 15 V (Table 5-1: 6.8 k 9 V, 24 k 12 V, 56 k 15 V, 120 k 20 V). CFG2/CFG3 float on their pull-ups, so I²C stays unused. DP/DM are open, so only PD can raise VBUS                                                           |
| U56             | TI TPS26600PWPR, HTSSOP-16 | eFuse, 4.2–60 V, back-to-back FETs with reverse-current blocking, 150 mΩ typical (SLVSDG2G)                                                                                                                                         |
| Q4, R81         | MMBT5551, 1 MΩ             | Hold `SHDN` low until U55's PG (open drain, active low) pulls the base down. The base gets 4.35 µA at 5 V against the 10 µA that `SHDN` sources (I(SHDN)), so Q4 saturates. PG sinks 15 µA at most and never sees more than one VBE |
| R82, R83, R84   | 887 k, 41.2 k, 68.1 k      | UVLO and OVP taps from `VBUS_PD` to GND (window below)                                                                                                                                                                              |
| R85             | 8.06 kΩ on ILIM            | I(OL) = 12/R = 1.49 A (Equation 3); circuit-breaker threshold I(CB) = 12/R − 0.03 = 1.46 A (Equation 4)                                                                                                                             |
| C60             | 47 nF on dVdT              | 2.46 V/ms typical, 1.84–3.32 V/ms over I(dVdT), gain and ±10 % (Equation 1): 0 to 15 V in 6.1 ms (4.5–8.2 ms)                                                                                                                       |
| MODE, FLT, IMON | open                       | MODE open is the circuit breaker with auto-retry; nothing reads FLT or IMON                                                                                                                                                         |
| C58             | Murata GRM21BR71H105KA12L  | 1 µF 50 V X7R 0805 on VHV: 0.99 µF at 5 V and 0.82 µF at 15 V on Murata's DC-bias data. GRM155R61H105KE05 (0.16 µF at 15 V) and GRM188R61H105KAAL (0.31 µF) lose too much                                                           |
| C59, C61        | 0.1 µF 50 V X7R 0402       | U56 IN and OUT bypass (SLVSDG2G §9.3.5.5)                                                                                                                                                                                           |
| D73             | SMBJ20A                    | TVS at `J3` (below)                                                                                                                                                                                                                 |
| D74             | SS34                       | OR diode into `VIN_RP`                                                                                                                                                                                                              |

**Off until the contract.** U56 conducts only when two independent conditions hold. First, Q4 holds `SHDN` low until U55 pulls PG low to report power good. WCH defines PG only as a "PowerGood indication, active low" (V2.1 Table 4-1), so the second condition does not depend on it: U56 conducts only inside its UVLO/OVP window, set by R82–R84 with 1 % parts and TI's threshold limits:

| Threshold          | Typical | Worst case    |
| ------------------ | ------- | ------------- |
| UVLO rising (on)   | 10.85 V | 10.52–11.37 V |
| UVLO falling (off) | 10.03 V | 9.67–10.44 V  |
| OVP rising (off)   | 17.41 V | 16.80–18.26 V |
| OVP falling (on)   | 16.09 V | 15.58–16.77 V |

5 V and 9 V sit under 10.52 V, so neither reaches `VIN_RP` even with PG low. A 20 V fault trips OVP by 18.26 V, which keeps it off D6 (SMBJ18A, 18 V standoff) and the 12 V chain. A 15 V contract (14.25–15.75 V at ±5 %) clears both edges by 1 V or more. Both taps stay above TI's 0.24 V select threshold (V(SEL_UVLO), V(SEL_OVP)) once `VBUS_PD` passes 3.5 V, so U56 uses these external thresholds and never its factory 14.9 V UVLO. With D73 clamping at 32.4 V, the OVP pin sees 2.2 V, inside its 5 V rating.

**Current limit.** The 1.46 A breaker threshold (TI's table gives about ±9 % at 5.36 kΩ, so about 1.32–1.58 A) sits above the ≈ 0.82 A load and below the 1.8 A that a 27 W source's 15 V PDO must supply. An overload above I(CB) runs for tCB = 4 ms, then U56 opens and retries every 540 ms (§9.3.5.1.2). A load past the fast-trip level, 1.87 × I(OL) + 0.015 = 2.8 A, is cut within 250 ns and then held at I(OL) until the timer ends (§9.3.5.2), so the source sees more than 1.8 A for 4 ms at most. F1 still fuses everything after `VIN_RP`; ahead of it, U56 and the source's own current limit protect the branch, so `VBUS_PD` has no fuse. U56 dissipates about 0.1 W at 0.82 A.

**Capacitance and inrush.** Before the contract `VBUS_PD` carries C58, C59 and D73: 1.2 µF with +10 % on both caps, inside the 10 µF a USB sink may show at attach (cSnkBulk). After the contract U56 connects the 36.8 µF on `VIN_RP` (C15, C17, C16, C19), inside the 100 µF cSnkBulkPd limit (TI E2E 1339647), and charges it at 91 mA typical, 122 mA at the fastest slew. The 6 ms ramp also means `J3` cannot hot-plug a step into the L2/C15 filter, unlike a battery (*Input filter damping*).

**TVS D73.** SMBJ20A: VR 20 V, VBR 22.2–24.5 V at 1 mA, VC 32.4 V at its 18.6 A IPP (the SMBJ table in `Documentation/datasheets/Born-Semiconductor-SMBJ.pdf`). The 20 V standoff lets a faulty source's 20 V sit on `VBUS_PD` without D73 conducting it as DC, while U56's OVP keeps it off `VIN_RP`. VC is given at the full 18.6 A of a 10/1000 µs pulse; at lower current the clamp sits between VBR and VC. D73 clamps transients, not a DC fault.

**ESD strike.** Use the pulse of the `J2` check: an IEC 61000-4-2 8 kV contact discharge, 150 pF × 8 kV = 1.2 µC. On C58 alone at 15 V (0.82 µF, 0.74 µF at −10 %) that is 1.6 V at most, so a 15 V bus settles near 16.6 V and a 15.75 V bus near 17.4 V. Both stay under D73's 22.2 V minimum breakdown and the CH224A's 32 V rating once C58 holds the charge; the first nanoseconds at the receptacle are D73's job, as they are D22's at `J2`. From a bus above about 15.2 V the bump can cross U56's 16.80 V minimum OVP trip. U56 then opens, and it turns back on with its 6 ms ramp once `VBUS_PD` falls below the OVP falling threshold (15.58–16.77 V); near the top of the contract range it can stay off until a replug. At worst the board browns out, and nothing is damaged.

**Rejected.**

- *PD on `J2`.* D22 breaks down at 6.4–7.2 V and U54 clamps at 5.7 V, so 15 V there would destroy D22 and leave U54 cycling on thermal shutdown while the ESP32 browns out.
- *CH224K.* Its VBUS pin is rated 13.5 V and its pin 1 is a 3.6 V VDD (WCH V2.1 §7.1, §8.1.3), so a 15 V contract exceeds it; WCH recommends the CH224A in its place.
- *An ungated diode from `J3` VBUS into `VIN_RP`.* 5 V at attach would reach `VIN_RP` under the TPS5430's 5.5 V minimum input, and a 20 V fault would reach D6 as DC.
- *A switch with only an overvoltage cutoff.* It would pass 5 V before the contract and any fallback below 15 V. The switch has to stay off until a contract exists, so U56 adds the PG gate and the UVLO floor.
- *Joining at `+12V BAT`.* Back-feeds the house bank and its INA226 reading (above).
- *U56's RTN on its own island.* TI's reverse-polarity block sits between RTN and GND and works only while RTN stays off GND (SLVSDG2G §9.3.5.5). A USB-C source cannot reverse VBUS, and U55 on `VBUS_PD` is rated only down to −0.5 V (WCH V2.1 §8.1.1), so the block would protect U56 alone. RTN (pins 8 and 17) is tied to GND (pin 9) instead, as TI allows for designs without reverse-polarity protection (§12.1). A reversed source on `J3`, possible only through a miswired cable, would now damage U56 as well as U55.

**Layout (owner, with Update PCB from Schematic).** Put J3, D73 and C58 at the board edge, D73 first after J3 with its own ground via, and U55 next to J3 with C58 at VHV. U56's RTN is tied to GND (*Rejected*), so its PowerPAD goes straight onto the GND pour through the footprint's thermal vias. Put R82–R85 and C60 next to their U56 pins with short returns to ground, and C59 at IN. `VBUS_PD` and `VIN_PD` are `VIN_15V_2A` (0.8 mm). The 16 parts are new, so the layout needs Update PCB from Schematic.

**Bench (open on #324).** On a built v2.0 board with no battery, a 45 W PD charger on `J3` gives 15 V on `VBUS_PD`, and `VIN_PD` ramps over about 6 ms only after the contract (scope `VBUS_PD`, `U56_SHDN` and `VIN_PD`). A 5 V-only USB-C source leaves `VIN_PD` at 0 V. With a battery on U5 as well, the INA226 still reads the bank.

## Known limitations

- USB-C does **not** power any daughter load; each daughter load has its own 12 V terminal
- `J3` needs a USB PD source with a fixed 15 V PDO (every source above 27 W has one). WCH does not document the CH224A's fallback when 15 V is missing; U56's window keeps 5 V and 9 V off `VIN_RP` either way (*USB-C PD 15 V input*)
- CAN termination (**JP4**) only at backbone ends
- All ESP32 GPIOs are **3.3 V**; a daughter must level-shift or isolate anything higher (`daughter-interface.md` §5)
- Shunt sense is mV-level — twisted Kelvin pair required
- A daughter's 3.3 V and 5 V are limited to 300 mA / 400 mA (F6/F7, `daughter-interface.md` §4); 5 V shares F2 (2 A) with the 3.3 V buck and the status LED
- The motherboard inlet clamp D50 does not protect a daughter's own 12 V terminal (§ *Inlet clamp*)
- `Documentation/*.png` are v1.9 exports; the v2.0 schematic record is `motherboard/docs/motherboard-schematic.pdf`
- v1.9 board faults, solderless temp fixes, and risks: [temp-fix-v1.9.md](../temp-fix-v1.9.md)

---

## Schematic symbols

KiCad 10. Draw a new symbol with the skills in [kicad-skills/README.md](kicad-skills/README.md). Search the libraries on disk, write the datasheet pinout to a JSON pin table, and let `kicad-skills/scripts/kicad_sym.py` write the symbol. `kicad-cli` exports an SVG and runs ERC. That script is the only writer of symbol text.

| What                           | Nickname                                           | Path                                                                   |
| ------------------------------ | -------------------------------------------------- | ---------------------------------------------------------------------- |
| Official symbols               | the file name, such as `Device` or `Sensor_Energy` | KiCad `SharedSupport/symbols`                                          |
| LCSC import                    | `LCSC`                                             | `Lib/EasyEDA.kicad_sym`, footprints in `Lib/EasyEDA.pretty`            |
| Espressif footprints           | `PCM_Espressif`                                    | `Lib/footprints/com_github_espressif_kicad-libraries/Espressif.pretty` |
| Symbols drawn for these boards | `Sisu`                                             | `Lib/Sisu.kicad_sym`                                                   |

Every project's `sym-lib-table` in `MarineBoard/v2.0/` nicknames that file `Sisu`, with URI `${KIPRJMOD}/../Lib/Sisu.kicad_sym` (each project sits one folder below `Lib/`). The library starts empty. Add a library-table row with KiCad closed. A `~` lock file next to a project file means KiCad has that project open.

A resistor, capacitor, inductor, diode, or LED stays `Device:R`, `Device:C`, `Device:L`, `Device:D`, or `Device:LED`. The Value field holds `10k` or `100n`.

`fab_package.py` reads the properties `MPN` and `Manufacturer`. The LCSC importer writes order-code fields on an EasyEDA symbol. Check the pins with `show` and `match` before placing that part. The importer spec is [LCSC Importer Technical Spec.md](../LCSC%20Importer%20Technical%20Spec.md).

The script refuses the motherboard board file, a motherboard schematic that `draft_sch.py` did not write, `v1.9/`, `v1.00/`, quilter copies, and `EasyEDA.kicad_sym`. The quilter copies are a KiCad 8 upload set. Saving one in KiCad 10 upgrades the file, and the upload then rejects it.

---

## ERC gate

`./scripts/verify.sh` runs `kicad-cli sch erc` on every `MarineBoard/**/*.kicad_sch` in the change set. A changed sub-sheet (`<project>/sheets/*.kicad_sch`) is checked through its project's root schematic. Every project must have 0 errors. The motherboard and the fridge daughter must also have 0 warnings; the alternator, levels and watermaker daughters carry a library-hygiene warning baseline (`ERC_EXPECT` in `scripts/verify.sh`, explained in each board's spec), and any warning tag outside it fails. A machine without `kicad-cli` skips the check and says so; the Mac run is the gate, and CI does not install KiCad.

The same run checks each changed board's schematic PDF against its sheets and fails on a stale one. The procedure is in [verify-schematic](kicad-skills/verify-schematic/SKILL.md).

The v2.0 motherboard draft reaches zero warnings because every part uses a symbol with typed pins: bundled KiCad symbols, or `Sisu` symbols built from the pin tables in [`motherboard/symbols/`](motherboard/symbols/). The LCSC import symbols with `Unspecified` pins are not used on it.

`PWR_FLAG` on GND drives the ground net for ERC. It is schematic-only and adds no copper.

---

## Footprint placement

The skills in [kicad-skills/README.md](kicad-skills/README.md) move a footprint that is already on the board. The table gives the reference, x, y, rotation, and side. x and y are the millimetres the PCB editor shows. Tracks, vias, and zones stay as they are. Quilter routes the copper. `fab_package.py` checks the finished board. The script refuses the production board, `v1.00/`, and quilter copies.

---

## Resources

- Schematic: `motherboard/motherboard.kicad_sch`
- Connector pin numbers: this document and `daughter-interface.md` §2
- Schematic PDF: `motherboard/docs/motherboard-schematic.pdf` (`Documentation/*.png` subcircuit renders are v1.9)
- Daughter interface: [`daughter-interface.md`](daughter-interface.md)
- Schematic symbols and footprint placement: the sections above, and [kicad-skills/README.md](kicad-skills/README.md)
- [ESP32-S3-WROOM-2 Datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-2_datasheet_en.pdf)
- INA226, SN65HVD230, TPS5430 vendor datasheets

---

## Revision history

| Ver  | Date     | Notes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ---- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.1  | Apr 2026 | Schematic review complete (prior draft)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 1.2  | Jul 2026 | Corrected GPIO/connector map from schematic; J3 as future FSPI expansion; Sisu Mate pin table                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 1.3  | Jul 2026 | Re-synced to updated Documentation PNGs; **fixed J3 pin 1–18 order** from HEADER PINS; TMP1 = DS18B20 1-Wire                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 1.4  | Aug 2026 | Documented **J3 has no hardware I/O protection**; clarified GPIO3 strap has no internal pull (datasheet §4.4) and is only strapping-active if `EFUSE_STRAP_JTAG_SEL` is burnt; added J3 pull-up guidance. `RPM (new).png` (SH+ ripple-derived RPM input, not yet adopted) and `ESP32 (new).png` / `FSPI (new).png` (re-exports, no map change) noted — not yet merged into canonical GPIO map pending bench validation                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| 1.5  | Sep 2026 | Project libraries consolidated into `Lib/EasyEDA` (`0623` / `easyeda2kicad` / root `EasyEDA.pretty` retired). Imported FH12-18S QSPI symbol+footprint into EasyEDA; J3 footprint unchanged                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 1.6  | Sep 2026 | Buzzer usage: PWM helpers in `marine_board_base.yaml` (`buzz_on` / `sys_buzz`); do not drive GPIO2 as a static high. Distinct pitches for distinct alerts. Bench-confirmed.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 1.7  | Sep 2026 | Fuses resized to the copper: **F1 2 A**, **F3 10 A**, new **F4 10 A** on relay common. CN2 net fixed (`PWM1` label on CN2 did not join F3 `PWM` — field was open). Power nets named (`VIN_*`, `SW_*`, `5V_*`, `VBUS`, `PWM_GATE`, `RLY1_COM`), net classes rebuilt as `<ROLE>_<V>_<A>`, `MarineBoard.kicad_dru` rules + `quilter_nets.py` added                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 1.8  | Sep 2026 | **Routed board / PCBWay release.** Board grew to **83.0 × 67.5 mm** (was 66.5 × 70) to fit the added protection (F4 relay fuse, fuse resize). **J3, J2 (QSPI FPC), H6, H7 removed**; **U10** is now a 10-pin JST-GH SPI display header (GPIO 9–14, 18). 4-layer stackup (In1 GND, In2 split power), 1 oz, ENIG; Mechanical & fabrication section added; GPIO3/5/6/16/17/21/39/42 now unrouted \                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 1.9  | Sep 2026 | U10 usage clarified: board is not a display host, but U10 takes a small SPI display or serves as spare GPIO — **unprotected, 3.3 V max** (#177). `POWER AND FILTERING 12V_5V.png` re-exported (D14 SS56, F2 after L6); `changed components.png` WIP screenshot removed. **Board spin v1.9:** status LED → **WS2812B-2020 RGB (D5, C52917434)** on GPIO1 via R34 100 Ω, VDD +5V_VCC, C40 decoupling (D17 removed); **U10 → CN4** vertical JST-GH BM10B-GHS-TBT moved to the **top** side (pinout unchanged); all fuses/connectors on top; Sisu logo + version on silk, RESET/FLASH labels; GND stitching reworked; project libraries consolidated back into `Lib/` (root `EasyEDA.*` retired again), CN4 courtyard now covers its leads, L2 footprint attr THT → SMD; fab package rebuilt by new `fab_package.py`; U7/U5/U6 pin order in the tables corrected to the schematic (#179; firmware follow-up #180) |
| 1.9  | Oct 2026 | **Pre-fab corrections (#183), before the first PCBWay order (W831004AS1P18); silk still reads v1.9.** U3 ENA floating (was tied to VIN, over its 7 V abs max). U2 INA226 VBUS tied to Vin+ (high-side shunt; was floating behind series C10, C10 removed). Cap ratings by MPN: C11/C12/C14/C19/C42 → `CL05B104KB5NNNC` 50 V, C33 → 1 µF 50 V. C20 → Panasonic `10SVPE220M` 20 mΩ polymer; buck add-on network C21/C22/R13/C23 removed. U23 MCP1407 VDD (pins 1+8) + C33 moved from raw `+12V BAT` to protected `+12V`. D5 VDD fed through **D21** 1N4148W (≈4.35 V, so 3.3 V data meets VIH). **D17** SS14 flyback across BUZZER1. **CAN moved to GPIO5 TX / GPIO6 RX** (off UART0 GPIO43/44). Test pads **TP1–TP6**: GND, +12V, +5V_VCC, +3.3V, PWM_GATE, VSENSE. C15 stays 25 V (accepted: 50 V 1206 would lose input-filter damping). Vias resin-filled + capped                                           |
| 1.9  | Oct 2026 | **Enclosure** (#194): printed PA12 box 129.4 × 107.9 × 44 mm, IP67 panel connectors (EW-LP20, M12-5, 12G), silicone-cord seal, D5 light pipe — see *Enclosure*. BOM part numbers for generic parts (L7/L9/L10 BLM21PG331SN1D, D16 KT-0603R, U23 MCP1407-E/MF) ahead of the 5-unit assembly order (`Documentation/MarineBoard-BOM-5units-2026-10-09.xls`); no copper change, silk still v1.9                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 1.9  | Oct 2026 | **PCBWay T-1P19W831004A replies (#199).** No copper change. Descriptions corrected: R5/R6 are 1%, R47 is 2 W, D5 is WS2812B-2020-V6, D21 is diode 1N4148W-7-F, D2/D3 package name is DFN1006-2L. Fuses and the JP1 shunt are fitted, not supplied loose. F2 is Eaton Bussmann ATM-1 because Littelfuse 0297001.WXNV does not exist.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 1.9  | Oct 2026 | **One fuse brand (#200).** F1 ATM-2, F2 ATM-1, F3 and F4 ATM-10, all Eaton Bussmann. Ratings stay 2 A, 1 A, and 10 A. Littelfuse MINI has no 1 A part. No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 1.9  | Oct 2026 | **v1.00 prototype recorded (#216).** The first build (PCBWay delivery 2026-08-15) is aboard as the freezer controller; files in `v1.00/`. New section *v1.00 prototype (aboard)* lists its errata against v1.9 and the C10 bridge rework for INA226 bus voltage. No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 1.9  | Oct 2026 | **v1.00 prototype retired (#218).** U3 burnt 2026-10-20 during freezer bring-up, matching the EN-over-abs-max erratum (root cause not confirmed). No Marine Board aboard until the v1.9 boards arrive. No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 1.9  | Nov 2026 | KiCad agent skills for new schematic symbols: [kicad-skills/README.md](kicad-skills/README.md). No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| 1.9  | Nov 2026 | Schematic symbol rules in this spec: library nicknames, `Lib/Sisu.kicad_sym`, and the LCSC importer pin check (#232). No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 1.9  | Nov 2026 | `sym-lib-table` names `Lib/Sisu.kicad_sym` as `Sisu` (#233). The library file is empty. No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| 1.9  | Nov 2026 | Footprint placement skills (#234). A table moves a footprint that is already on the board. Quilter still routes the copper. No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 1.9  | Nov 2026 | **v1.9 design and fab package archived in [`v1.9/`](../v1.9)**: KiCad project, `production/` (gerbers, BOM, positions, 5-unit and enclosure order BOMs), `PCBWay/` order files, `Schematics/` renders, and `enclosure/`. The v1.00 PCBWay delivery moved to `v1.00/`; `MarineBoard.csv` and `sch_data.json` removed as stale. Board silk (LOGO1 value) and schematic title text set to **v1.9**. No copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 1.10 | Nov 2026 | **Version reset to v1.10.** The current design has no board in production; the five v1.9 boards, PCBWay order, root `production/` and `v1.9/` archive stay at **v1.9**. No copper, BOM or production-gerber change in this row; v1.9→v1.10 differences are a separate change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Next | —        | **Next-spin decision (#239):** inlet load-dump TVS `SM8S18CAHE3` at CN1, with the U23/Q2 derating that the 29.2 V clamp forces. Not fitted on v1.9; no copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Next | —        | **Next-spin decision (#238):** watchdog + ENBL hardware enable on the U23 supply, gate monitor, U16 collector moved to +12 V; failure table recorded. Not fitted on v1.9; no copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| Next | —        | **Next-spin decision (#237):** 100 mA PPTC + series Schottky + SMBJ15A on each 4–20 mA loop. Not fitted on v1.9; no copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| Next | —        | **Next-spin decision (#240):** TPS5430 ENA divider 61.9 kΩ / 10 kΩ for a ~9 V start, TP7 on ENA. Not fitted on v1.9; no copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Next | —        | **Next-spin decision (2026-12-09):** motherboard + per-role daughter boards; field driver, optos, relay and level loops move to daughters ([`mother-daughter-plan.md`](mother-daughter-plan.md), #267–#274). Not fitted on v1.9; no copper change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 2.0  | Dec 2026 | **Per-net current ratings (#245).** Corrected the motherboard 12 V line from a wrong "5 A class / F1 5 A" to the as-built F1 2 A (≈ 0.6 A actual), recorded every board's net actual-vs-safety current and the connector 65 °C ratings, and fixed the `motherboard.kicad_pro` `+12V BAT` class reference from the nonexistent `BAT_15V_12A` to `BAT_15V_5A`. No copper change. |
| 2.0  | Dec 2026 | **Spec describes the motherboard (#269).** GPIO map, interfaces, connectors, outline (52.25 × 67.5 mm), stackup, fuses, firmware notes and bring-up rewritten from the v2.0 netlist; CN4, PWM, relay, RPM/ENBL and loop sections replaced by `J2` and daughter links. *Next spin* became *Design decisions since v1.9* with fitted/open state per item; the superseded single-board #238 design is replaced by its as-fitted split. Open items recorded: U23 rating and the alternator daughter's inlet clamp (#239), D21 clamp part and U16 fuse (#238), stale netclasses and `fab_package.py` plug-in rows, the v1.9-sized enclosure. No copper change. |
| 2.0  | Dec 2026 | **Power LED removed; `D5` covers both roles.** The owner deleted `D16` (KT-0603R, red) and its series `R33` 470 Ω from `motherboard/sheets/esp32.kicad_sch`. The WS2812 `D5` is now the only indicator, carrying status and power together, which also removes the always-on LED current. No other sheet content changed |
| 2.0  | Dec 2026 | **BOM part numbers (#283).** 294 of 318 in-BOM parts carry MPN + Manufacturer, copied from the v1.9 order BOM only where value **and** footprint match, else from the datasheets on file or the part this spec names. Holes, test pads, solder jumpers and light-pipe holes set `in_bom no`. `mpn_coverage.py` reports the count per reference; 24 parts stay open, each named in *BOM part numbers*. |
| 2.0  | Dec 2026 | **BOM part numbers, second pass (#283).** 387 of 391: `J1` Würth 61202021721 on all five boards, L2 CDRH104RNP-220NC, C30, the watermaker 2.2 kΩ 1206s; every solder jumper `in_bom no`; watermaker optos `U12`–`U14`, `U27` moved to the PC817C-S land the other daughters use. Open: C4/C8 (#243), C15 (#314), fridge R16 (M4). No copper change on the routed boards; the watermaker needs Update PCB from Schematic. |
| 2.0  | Dec 2026 | **5 V fuse coordination (#281).** F2 1 A → **2 A** (ATM-2), because F7 0.5 A + F8 0.5 A + the SY8089 feed ≈ 1.6 A exceeded it. The OR-ing diodes **D4 and D1 went SS14 → SS34** (3 A) because both now carry that budget. New **F8** PPTC on `U9.2` (`+5V_OUT`, 0.5 A hold 1206L050/15). Deleted the unloaded **`+12V`** rail (L4, C13, C14, TP2) and its net class pattern, and dropped `+12V` from the In2 split. `RAIL_5V_1A` folded into `RAIL_5V_2A`. No copper routed yet. |
| 2.0  | Dec 2026 | **CAN line caps (#294).** C26/C29 47 nF X7R → **100 pF C0G** (GCM1555C1H101JA16D); 47 nF per line loaded the backbone with 23.5 nF across the pair. v1.9 rework row in `temp-fix-v1.9.md`. No copper change. |
| 2.0  | Dec 2026 | **Net classes reach the hierarchical nets (#280).** Patterns use `/power/VIN_*` and `/esp32/VBUS`; dead field/relay/gate classes left the motherboard; each daughter has classes for its source limits. IPC-2221 1 oz 10 °C widths and 30 °C DRU floors. No copper routed yet. |
| 2.0  | Dec 2026 | **TPS5430 ENA floats (#299).** R56/R57 divider removed; `/BUCK_ENA` is U3.5 + TP7 only. SLVS632K wants ENA floating or open-drain; TI E2E 1605872 reports post-PCN date codes failing to start with a load on ENA. No copper routed yet. |
| 2.0  | Dec 2026 | **Aux power port removed; daughter header is `J1` (#301).** U9, its F8 PPTC and the `+5V_OUT` net are gone, so F2's worst case drops to ≈ 1.1 A. The daughter header is renamed `J2` → `J1` to match the daughters, and the USB-C moves `J1` → `J2`. Filtered 12 V on the ribbon was considered and rejected (`daughter-interface.md` §4); the pinout is unchanged. No copper routed yet. |
| 2.0  | Dec 2026 | **Alternator gate-drive rail (#304).** `+12V` for U23 now comes from CN2.1 through F4 0.1 A PTC, D22 SMBJ18A and U25 LM317L (12.33 V max); D21 is a BZT52C15 15 V zener instead of the P6SMB16CA. EE sign-off stays on #298. |
| 2.0  | Dec 2026 | **Enclosure fitted to the v2.0 stack (#305).** Box 96.7 × 121.9 × 47.0 mm for the 52.25 × 67.5 mm motherboard plus one daughter 11 mm above; bosses on H1–H4, light pipe over the new D5 through the daughter's LP1; connectors moved to the west and south walls opposite U13/U7/U5/U4, relay hole dropped; alternator daughter terminal positions suggested. |
| 2.0  | Dec 2026 | **3.3 V buck capacitors (#243).** C4/C8 → Samsung **CL31A226KAHNNNE**, 22 µF ±10 % 25 V X5R 1206: 17.5 µF at 3.3 V and 13.6 µF at 5 V in Samsung's numeric DC-bias data, with TDK's 1206 data agreeing; neither 0805 checked keeps 10 µF at 5 V after tolerance. Footprint 0805 → 1206, so the layout needs Update PCB from Schematic. |
| 2.0  | Dec 2026 | **Input filter damping (#314).** C15 → TDK **C3225X7R1H226M250AC**, 22 µF 50 V X7R 1210 (14.2 µF at 12 V, n ≈ 2), and R11 0.2 Ω 0201 → **1.8 Ω** Vishay **RCS12061R80FKEA** 1206 anti-surge. The drawn 47 µF 35 V 1206 does not exist, and the 25 V part with 0.2 Ω failed Middlebrook's condition at low line. Worst-corner margin is now 7 dB or more at the 1.1 A budget, and a hot plug at 15.5 V peaks near 22 V on `VIN_BUCK` (26 V to 50 V as drawn, depending on how far L2 saturates). Both footprints change, so the layout needs Update PCB from Schematic. |
| 2.0  | Dec 2026 | **INA226 Alert wired (#19).** U2 Alert → GPIO16 (`INA_ALERT`) with R75 10 kΩ to `+3.3V` (UNI-ROYAL 0402WGF1002TCE). GPIO47/48 were ruled out because they run at 1.8 V on the N32R16V. The firmware fast path comes with the v2.0 bring-up (#274). R75 is a new part, so the layout needs Update PCB from Schematic. |
| 2.0  | Dec 2026 | **USB inrush limiter (#242).** U54 TI **TPS259621DDAR** eFuse between VBUS and D1 (new net `VBUS_FUSED`, class `RAIL_5V_2A`): C57 47 nF dV/dt for a 4–7 ms ramp, R78 402 kΩ OVCSEL for the 5.7 V clamp, R79 909 Ω for a 1 A limit, R76/R77 220 k/100 k on EN. The host now charges only C1/C7/D22, 9.4 µF-equivalent at 5.25 V on Murata's DC-bias data, and DC overvoltage no longer reaches the SY8089. Six new parts, so the layout needs Update PCB from Schematic. |
| 2.0  | Dec 2026 | **USB-C PD 15 V input (#324).** New power-only USB-C `J3`: U55 WCH **CH224A** asks for 15 V (R80 56 kΩ), U56 TI **TPS26600PWPR** switches `VBUS_PD` to `VIN_PD` only after U55's PG (Q4 MMBT5551 holds `SHDN` low until then) and only inside a 10.9 V UVLO / 17.4 V OVP window (R82–R84), with a 1.46 A circuit breaker (R85 8.06 kΩ) and a 6 ms ramp (C60 47 nF); D74 SS34 joins `/power/VIN_RP` after D14, so `+12V BAT` and the 14.4 V ceiling reading are untouched. D73 SMBJ20A TVS, C58 1 µF, C59/C61 0.1 µF. `/power/VBUS_PD` joins `VIN_15V_2A`. U56's RTN and PowerPAD are tied to GND (SLVSDG2G §12.1), so the PowerPAD sits on the ground pour. CH224A symbol added to `Lib/Sisu.kicad_sym`. 16 new parts, so the layout needs Update PCB from Schematic. |

---

**Made for the open-source marine community — Sisu.**
