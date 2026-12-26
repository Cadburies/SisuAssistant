# Marine Board v2.0: daughter board interface

**Status:** pinout approved. Board-to-board is a 2×10 ribbon; both ends use the same footprint. Outline, holes and connector taken from the current `motherboard.kicad_pcb` layout.
**Scope:** the one contract between the v2.0 motherboard and every daughter board. The plan and the owner decisions are in [`mother-daughter-plan.md`](mother-daughter-plan.md). The current motherboard source is described in [`Technical Specs.md`](Technical%20Specs.md).

Every daughter designs to this file. If a daughter needs something this file does not offer, change this file first, in its own reviewed change. Do not add a private wire.

---

## 1. Connector (ribbon cable)

The board-to-board connection is a **2×10 polarized IDC ribbon cable** between keyed box headers. It replaces the stacked header because the fuse holders (F1/F2) sit inside the stack rectangle and would collide with a daughter board.

| Item       | Motherboard                                                                                          | Daughter                                                                                                                             |
| ---------- | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Part class | **2×10, 2.54 mm IDC box header, right-angle, no latch** (DIN 41651; ribbon exits in-plane, no tight bend), `Connector_IDC:IDC-Header_2x10_P2.54mm_Horizontal` | The same right-angle header, so both ends of the ribbon share one pad grid and one orientation |
| Keying     | The shroud's centre key slot (DIN 41651) takes the IDC socket's key; silk marks pin 1                                 | Same. The ribbon IDC socket keys to match, so it cannot be reversed without force |
| Retention  | Friction of the IDC socket in the shroud, plus the zip-tie strain relief (row *Fixing*)                              | Same                                                                                                                                  |
| Footprint  | Pad 1 at the origin, **pad 2 at +2.54 mm** on the same row, odd pins down one column. Do not use KiCad `PinSocket_2x10`, which mirrors pad 2 to −2.54 mm | Same footprint and pad grid. The schematic symbol alone assigns the pins |
| Rating     | 2–3 A per contact                                                                                    | Same                                                                                                                                  |
| Fixing     | Four M3 standoffs carry the daughter (§6); the connector carries no load; zip-tie strain relief       | Same                                                                                                                                  |
| Refdes     | `J1` (USB-C ports are `J2` and `J3`)                                                                 | `J1`                                                                                                                                  |

The cable stays inside the enclosure and 150 mm or shorter. Current budget is in §4.

**No latch (owner decision 2026-12-15, #303).** The plain keyed box header replaced the latched one (`IDC-Header_2x10_P2.54mm_Latch_Horizontal`, rejected) on the motherboard and every daughter. The header stays polarized, so a reversed socket cannot be mated. Nothing locks the socket in, so the zip-tie strain relief must hold the ribbon against vibration. `Documentation/Design-Rules/MarineBoard-Rules.md` §6.5 asks for locking only on connectors mated in service; this is an internal board-to-board link.

## 2. Pins

Pin 1 is top left with the key up. Odd pins are one row, even pins the other.

Directions are the **ESP32's view**, so a daughter reads "out" as a signal it receives.

| Pin | Net           | Motherboard GPIO | Direction (ESP32 view) | Notes                                                                        |
| --- | ------------- | ---------------- | ---------------------- | ---------------------------------------------------------------------------- |
| 1   | `+3V3`        | —                | supply to daughter     | Logic only. Budget §4                                                        |
| 2   | `+5V`         | —                | supply to daughter     | Sensor supplies and relay coils. Budget §4                                   |
| 3   | `GND`         | —                | —                      |                                                                              |
| 4   | `GND`         | —                | —                      |                                                                              |
| 5   | `SDA`         | 40               | bidirectional          | Shared with the motherboard INA226 at 0x40. Pull-ups on the motherboard only |
| 6   | `SCL`         | 41               | out                    | Same bus                                                                     |
| 7   | `GND`         | —                | —                      | Return between the I²C pair and the control lines                            |
| 8   | `DAUGHTER_EN` | — (watchdog)     | watchdog to daughter   | §3. High = outputs may run                                                   |
| 9   | `GPIO38`      | 38               | out                    | v1.9 `PWM1_GPIO`. LEDC PWM. Alternator field drive                           |
| 10  | `GPIO4`       | 4                | in                     | v1.9 `RPM_GPIO`. Pulse counter capable. ADC1                                 |
| 11  | `GPIO8`       | 8                | in                     | v1.9 `ENBL_GPIO`. ADC1                                                       |
| 12  | `GPIO7`       | 7                | either                 | v1.9 `RLY1_GPIO`. ADC1. Alternator: `RPM_SENSE` (Schmitt RPM)                |
| 13  | `GPIO9`       | 9                | either                 | v1.9 CN4 pin 7. ADC1                                                         |
| 14  | `GPIO10`      | 10               | either                 | v1.9 CN4 pin 6. ADC1                                                         |
| 15  | `GPIO11`      | 11               | either                 | v1.9 CN4 pin 4                                                               |
| 16  | `GPIO12`      | 12               | either                 | v1.9 CN4 pin 3                                                               |
| 17  | `GPIO13`      | 13               | either                 | v1.9 CN4 pin 5                                                               |
| 18  | `GPIO14`      | 14               | either                 | v1.9 CN4 pin 8                                                               |
| 19  | `GPIO18`      | 18               | either                 | v1.9 CN4 pin 9                                                               |
| 20  | `GND`         | —                | —                      |                                                                              |

Every GPIO keeps its v1.9 number, so a role's ESPHome package keeps its pins. Analog inputs on a daughter use ADC1 pins only (4, 7, 8, 9, 10): ADC2 does not work while Wi-Fi is on.

The motherboard's watchdog heartbeat is **GPIO21** (`WD_HEARTBEAT`), which is not on the connector (#269). The field gate monitor from the first #238 design is not fitted; GPIO7 on the alternator daughter is `RPM_SENSE`.

## 3. `DAUGHTER_EN`

| Item          | Rule                                                                                                                               |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Source        | Motherboard hardware watchdog output. It is high only while the ESP32 toggles the heartbeat inside the timeout                     |
| Drive         | Push-pull 3.3 V from the motherboard (U52 Schmitt buffer after a 120 ms minimum rise delay, so a latch set shorter than that never reaches a daughter), through a series resistor and the same ESD clamp as a GPIO (#285) |
| Daughter side | **Standard on every daughter that gates an output:** 10 kΩ pull-down, so an unplugged, unpowered or broken line reads low (fail-safe off), and a `v1.9 EN` solder jumper (`Jumper:SolderJumper_2_Open`) from `DAUGHTER_EN` to `+3V3`, open by default. Close it only on a v1.9 build, which has no `DAUGHTER_EN` source; that board then relies on its own on-board watchdog. Never a pull-up: a pull-up turns a broken ribbon into "enabled" (#285) |
| Timeout       | Motherboard U50 TPS3813 (WDT = VDD): 2.0–3.0 s (2.5 s typ). See Technical Specs *Watchdog heartbeat*. Long enough for an OTA reboot to be visible, not for a hung ESP to hold outputs |
| Use           | Harmful outputs are gated by `DAUGHTER_EN` in hardware, never only in firmware. **Exception: the alternator field is not gated.** The operator has switches on the field and the controller power, and wants the machine able to charge if the ESP hangs |

What low means is each daughter's decision, written in its spec:

| Daughter   | `DAUGHTER_EN` low                                                    |
| ---------- | -------------------------------------------------------------------- |
| Fridge     | K1–K4 released: the compressor runs at 3,500 rpm (the dead-ESP rule) |
| Alternator | **Not used.** Field follows PWM. Off is the operator's field and power switches |
| Watermaker | Every output off: the Spectra plan §4.1 safe state                   |
| Levels     | Nothing (inputs only)                                                |

## 4. Power

| Rail   | From                     | Budget for the daughter | Why                                                                                                       |
| ------ | ------------------------ | ----------------------- | --------------------------------------------------------------------------------------------------------- |
| `+3V3` | SY8089, about 2 A total  | **300 mA**              | ESP32 peaks, CAN, INA226s and logic share the rest                                                        |
| `+5V`  | TPS5430 through F2 (2 A) | **400 mA**              | F2 also feeds the 3.3 V buck and the RGB LED                                                              |
| 12 V   | **Not on the connector** | —                       | Load current never crosses the connector. A daughter that switches a load has its own fused 12 V terminal |

**Filtered 12 V on the ribbon: considered and rejected (#301, 2026-12-15).** The option was the motherboard's filtered 12 V rail (`/power/VIN_FILT`, after F1, D14, D50 and the LC filter) through a PPTC onto pin 4 or pin 20. No daughter needs it: the levels loops draw about 40 mA from their own `CN5` inlet, and the alternator `U23` gate-drive rail is made on that daughter from its own `CN2.1` field feed (F4 PTC, D22 TVS, U25 LM317L; #304). Rejected because a battery-voltage wire next to `SDA` (pin 4) can destroy the ESP32 and every I²C device on a crushed ribbon or a bridged pin. The I²C lines carry only the 120 Ω series resistors (R24/R19) and TPD1E10B06 clamps (§5), and neither is rated for 12 V. A wire on pin 20 would also take a ground pin away, and its return current would flow in the ribbon `GND`.

A daughter that needs more than this budget carries its own regulator from its own 12 V terminal. Its ground meets the motherboard at the connector GND pins, and the bus bar through the daughter's own negative lead (watermaker `CN1.2`), unless the daughter spec says otherwise (the fridge daughter's loop side is isolated, its spec §6.9).

**Load current never uses the connector GND.** A daughter that switches a load does it high-side and brings the load's negative back on its own return terminal (`LOAD_RTN`), wired straight to the negative bus bar; freewheel and clamp diodes across the load return there too. Board `GND` then carries only logic, regulator and relay-coil current, so a loose battery negative on the daughter cannot push load current through the ribbon. The daughter's own `GND` lead and the motherboard's battery negative go to the same bus bar. A diode or fuse in the ribbon `GND` is not allowed: it would shift every logic level and the I²C reference by its drop (#285). **Open exception:** the alternator switches its field low-side (`Q4` source on `GND`), so its field current still returns through board `GND`; #278 must bring it to this rule.

## 5. Protection on the motherboard side

| Line                        | Protection                                                                                                        |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Each GPIO and `DAUGHTER_EN` | 220 Ω series resistor (R60–R71, #269) plus an ESD5Z3.3 clamp to GND (D60–D71, about 105 pF)                       |
| SDA, SCL                    | TPD1E10B06 clamps (D11/D13, 12 pF typ); 4.7 kΩ pull-ups (R20/R25), the only ones on the bus; no series resistor beyond the existing ones (#285) |
| `+3V3`, `+5V`               | Each through its own resettable fuse or current limit sized to §4, so a daughter short cannot drop the ESP32 rail |

A daughter must not pull any connector pin above 3.3 V. A 5 V or 12 V signal is level-shifted or opto-isolated on the daughter.

## 6. Mechanics

| Item                | Value                                                                                                                                                                                                                          |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Motherboard outline | `(gr_rect 142.9, 35.17)–(195.15, 102.67)` → **52.25 × 67.5 mm**. Copied from the current `motherboard.kicad_pcb` layout (the 83 × 67.5 mm v1.9 outline is retired)                                                                     |
| Daughter outline    | **Same rectangle, same coordinates** on every `daughter-*.kicad_pcb`, except the watermaker, which keeps the holes, `LP1` and `J1` but grows 12 mm west and 58 mm south (its spec §11, #312). Stacked boards share one XY frame so screws and the `J1` headers line up |
| Keep-outs           | Whatever the motherboard keeps on this outline (CN1, USB, antenna). A daughter may not place a part that fouls a motherboard connector or the ESP32 antenna                                                                    |
| Daughter holes      | Same four M3 as the motherboard: H1 (146.4, 38.75), H2 (191.6, 38.72), H3 (191.6, 99.12), H4 (146.45, 99.15). The watermaker adds `H5` (134.55, 142.75) and `H6` (191.6, 157.15) on the grown strips; its enclosure floor posts reach the daughter there (#316) |
| Stack height        | About 11 mm board to board. Standoffs carry the load                                                                                                                                                                           |
| Connector position  | `J1` on both boards, footprint `Connector_IDC:IDC-Header_2x10_P2.54mm_Horizontal`. Pad 1 at **(181.81, 47.95)**, rotation 0, on the motherboard (owner placement) and on every daughter, so the headers line up. The shroud sits at x 186.1–195.1 mm, y 42.8–76.0 mm, flush with the east edge. The footprint courtyard is one rectangle from x 180.4 mm, so on a daughter it overlaps the `LP1` courtyard corner although no plastic is there: the LP1 hole edge is 2.0 mm from pad 1 |
| Light pipe          | Daughter `LP1`: NPTH Ø5.2 mm at **(178.25, 43.85)**, the centre of motherboard WS2812 D5. Lid rod is Ø5.0 mm (Technical Specs enclosure). Motherboard has the LED, not a hole. When D5 moves, move every daughter `LP1` to its centre |

Side-mounted daughters use the same pins through a short 2×10 ribbon instead of stacking (the fridge stacks, #311). That choice is per daughter.

## 7. ID EEPROM

Every daughter designed to this file carries a Microchip **24AA02T-I/OT** (256 bytes, SOT-23-5) at **0x50**. That package has no A0–A2 pins; the address is fixed. Write-protect (pin 5) is tied to `+3V3` through a closed solder jumper (`JP_WP` / `JPn`): closed = writes protected. Open the jumper to program. 100 nF on VCC. No pull-ups on the daughter (#282).

| Bytes  | Content                                                                                 |
| ------ | --------------------------------------------------------------------------------------- |
| 0–3    | ASCII `SISU`                                                                            |
| 4      | Format version, `1`                                                                     |
| 5      | Board type: `1` fridge, `2` alternator, `3` watermaker, `4` levels                      |
| 6–7    | Hardware revision, major and minor                                                      |
| 8–15   | Serial number, ASCII, space padded                                                      |
| 16–254 | Reserved, `0xFF`                                                                        |
| 255    | CRC-8/SMBUS over bytes 0–254: polynomial 0x07, init 0x00, no reflection, final XOR 0x00 |

At boot the role firmware reads it before driving any connector pin. A missing EEPROM, a bad CRC or the wrong board type leaves every daughter output off and raises a fault.

**Exception, daughters built for v1.9 CN4 (§10).** The v1.9 fridge daughter has no I²C (fridge spec §4), so it has no ID EEPROM. Its role firmware identifies it by configuration instead, and its own watchdog on GPIO18 stays fitted, because CN4 carries no `DAUGHTER_EN`. "Outputs off" would release K1–K4 and run the compressor anyway, so for the fridge the missing-EEPROM rule cannot apply. A daughter built new for v2.0 carries the EEPROM and reads `DAUGHTER_EN`.

## 8. I²C map

| Address    | Device          | Where                                                                 |
| ---------- | --------------- | --------------------------------------------------------------------- |
| 0x40       | INA226, battery | Motherboard. Reserved                                                 |
| 0x41–0x4F  | INA226          | Daughters (levels loops, watermaker pressure loops)                   |
| 0x48–0x4B  | ADS1115         | Watermaker. An INA226 must avoid these when an ADS1115 is fitted      |
| 0x20–0x27  | TCA9535         | Watermaker outputs                                                    |
| 0x44       | SHT4x           | Qwiic sensor. A levels INA226 must avoid 0x44 when an SHT4x is fitted |
| 0x50       | 24C02 ID EEPROM | Every daughter built for v2.0                                         |
| 0x64       | Atlas EZO-EC    | Watermaker, product water                                             |
| 0x65       | Atlas EZO-EC    | Watermaker, feed water (optional, Spectra plan §3.3)                  |
| 0x76, 0x77 | BME280          | Qwiic sensor                                                          |

Each daughter spec lists the addresses it uses and checks them against this table.

## 9. Each daughter against the pins

| Signal need    | Fridge (v1.9 CN4 build)                                 | Alternator                                                | Watermaker                                                                                                                                                     | Levels               |
| -------------- | ------------------------------------------------------- | --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| Outputs        | K1–K3 on 11, 12, 13; K4 stop on 10                      | Field PWM on 38                                           | Through the TCA9535 (I²C), gated by its watchdog and, on v2.0, `DAUGHTER_EN`; contactor-coil break (`K4` on the daughter, RLY1 on the v1.9 board) on 7, outside the watchdog path | —                    |
| Inputs         | Fault on 14; second 1-Wire on 9                         | RPM on 4; ENBL on 8; `RPM_SENSE` on 7                     | Flow pulses on 9 and 11; interrupt on 10; Tank Full on 8 (v2.0 build); opto inputs on the TCA9535                                                              | —                    |
| Analog         | —                                                       | — (gate monitor not fitted)                               | ADS1115 and INA226 loops (I²C)                                                                                                                                 | INA226 loops (I²C)   |
| I²C            | None                                                    | ID EEPROM                                                 | ID EEPROM, TCA9535, ADS1115, INA226, EZO-EC                                                                                                                    | ID EEPROM, INA226 ×4 |
| Watchdog       | Own, on GPIO18, always fitted (no `DAUGHTER_EN` on CN4) | Pin is on the connector; this board does not gate the field on it | Own on 18 (`U15` + `U26` latch) in both builds, ANDed with `DAUGHTER_EN` on v2.0; the v1.9 build closes `JP1` to hold `DAUGHTER_EN` high                    | Not needed           |
| Free pins left | 4, 7, 8, 38 (not on CN4 anyway)                         | 9–14, 18                                                  | 4, 12–14, 38 (18 is the on-board watchdog heartbeat in both builds)                                                                                           | all                  |

Every daughter fits. The fridge's pin use is exactly its v1.9 CN4 table (fridge spec §4), so the same board runs on a v1.9 board directly and on the motherboard through the adapter in §10.

The watermaker's flow pulses, interrupt and heartbeat sit on CN4 GPIOs in both builds, so its firmware keeps its pins. The v1.9 watermaker build also uses the v1.9 board's own LVL1/LVL2, ENBL (Tank Full) and RLY1 (Spectra plan §3.1). The motherboard has none of those, so on v2.0 the watermaker needs its revised daughter with the loops, a Tank Full opto on GPIO8 and the contactor-coil break on board (#270). The v1.9 watermaker build does not move to the motherboard unchanged. The revised daughter can still run on a v1.9 board: it plugs its `J1` ribbon into a reverse of the §10 adapter (2×10 header on one side, GH 10 to CN4 and SH 4 to Qwiic on the other, same pin map) and closes `JP1` (#288).

## 10. Adapter: a v1.9-built daughter on the motherboard

Decision D3: the fridge daughter built for v1.9 CN4 also fits the motherboard. The adapter is a small board that plugs **into the motherboard's ribbon connector** with the same 2×10 ribbon a daughter uses. It carries a JST GH 10 receptacle wired like v1.9 CN4, and a JST SH 4 (Qwiic) receptacle, so the daughter's existing cables plug in unchanged.

| Motherboard pin         | Adapter side                                                                                          |
| ----------------------- | ----------------------------------------------------------------------------------------------------- |
| 1 `+3V3`                | GH pin 1, SH pin 2                                                                                    |
| 2 `+5V`                 | GH pin 10                                                                                             |
| 3, 4, 7, 20 `GND`       | GH pin 2, SH pin 1                                                                                    |
| 5 `SDA`                 | SH pin 3                                                                                              |
| 6 `SCL`                 | SH pin 4                                                                                              |
| 8 `DAUGHTER_EN`         | Ends on the adapter. CN4 has no such pin, so the v1.9-built daughter's own watchdog gates its outputs |
| 9–12 (GPIO 38, 4, 8, 7) | Not connected: CN4 has no such pins                                                                   |
| 13–19 (GPIO 9–14, 18)   | GH pins 7, 6, 4, 3, 5, 8, 9 in that order                                                             |

The pin order of the GH receptacle is the v1.9 CN4 order (`MarineBoard/v1.9/MarineBoard.kicad_sch`); the SH order is Qwiic (GND, 3V3, SDA, SCL). Keep the cable inside the enclosure, 150 mm or shorter, as the fridge spec says.
