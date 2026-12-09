# Marine Board v2.0: daughter board interface

**Status:** draft for owner approval (#268). Nothing here is in a schematic yet. The motherboard side lands in #269. Each daughter's side lands in #270–#273.
**Scope:** the one contract between the v2.0 motherboard and every daughter board. The plan and the owner decisions are in [`mother-daughter-plan.md`](mother-daughter-plan.md). The current motherboard source is described in [`Technical Specs.md`](Technical%20Specs.md).

Every daughter designs to this file. If a daughter needs something this file does not offer, change this file first, in its own reviewed change. Do not add a private wire.

---

## 1. Connector

| Item       | Motherboard                                                                | Daughter                                                                                                                    |
| ---------- | -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Part class | **2×10, 2.54 mm pitch, shrouded and keyed box header**, vertical, top side | **2×10, 2.54 mm keyed board-mount receptacle** (IDC-style body with a key rib), bottom side, mating the header              |
| Keying     | Shroud notch toward the board edge nearest CN1                             | The receptacle's key rib engages the shroud notch; pin 1 marked on both silks. A plain unkeyed female socket is not allowed |
| Rating     | 2–3 A per contact class                                                    | Same                                                                                                                        |
| Fixing     | Four M3 standoffs carry the daughter (§6); the connector carries no load   | Same                                                                                                                        |

The part numbers are chosen in #269 (motherboard) and in each daughter issue, from parts already in [`Lib/`](Lib/) where one fits. A GH 1.25 mm cable connector (v1.9 CN4) is not used on the motherboard: it is rated about 1 A and has no keying against an off-by-one plug.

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
| 12  | `GPIO7`       | 7                | either                 | v1.9 `RLY1_GPIO`. ADC1. Alternator: field gate monitor input (§9)            |
| 13  | `GPIO9`       | 9                | either                 | v1.9 CN4 pin 7. ADC1                                                         |
| 14  | `GPIO10`      | 10               | either                 | v1.9 CN4 pin 6. ADC1                                                         |
| 15  | `GPIO11`      | 11               | either                 | v1.9 CN4 pin 4                                                               |
| 16  | `GPIO12`      | 12               | either                 | v1.9 CN4 pin 3                                                               |
| 17  | `GPIO13`      | 13               | either                 | v1.9 CN4 pin 5                                                               |
| 18  | `GPIO14`      | 14               | either                 | v1.9 CN4 pin 8                                                               |
| 19  | `GPIO18`      | 18               | either                 | v1.9 CN4 pin 9                                                               |
| 20  | `GND`         | —                | —                      |                                                                              |

Every GPIO keeps its v1.9 number, so a role's ESPHome package keeps its pins. Analog inputs on a daughter use ADC1 pins only (4, 7, 8, 9, 10): ADC2 does not work while Wi-Fi is on.

The motherboard's watchdog heartbeat uses a GPIO that is **not** on the connector (one of 16, 17, 21, 39, 42; chosen in #269). The #238 field gate monitor that the next-spin notes put on GPIO21 moves to the alternator daughter on GPIO7 (§9), so GPIO21 is free for this.

## 3. `DAUGHTER_EN`

| Item          | Rule                                                                                                                               |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Source        | Motherboard hardware watchdog output. It is high only while the ESP32 toggles the heartbeat inside the timeout                     |
| Drive         | Push-pull 3.3 V from the motherboard, through a series resistor and the same ESD clamp as a GPIO                                   |
| Daughter side | 10 kΩ pull-down, so an unplugged, unpowered or broken line reads low                                                               |
| Timeout       | Set in #269 (about 2 s, the fridge spec's figure). Long enough for an OTA reboot to be visible, not for a hung ESP to hold outputs |
| Use           | Every daughter output that can do harm is gated by `DAUGHTER_EN` in hardware, never only in firmware                               |

What low means is each daughter's decision, written in its spec:

| Daughter   | `DAUGHTER_EN` low                                                    |
| ---------- | -------------------------------------------------------------------- |
| Fridge     | K1–K4 released: the compressor runs at 3,500 rpm (the dead-ESP rule) |
| Alternator | Field gate held off: field off                                       |
| Watermaker | Every output off: the Spectra plan §4.1 safe state                   |
| Levels     | Nothing (inputs only)                                                |

## 4. Power

| Rail   | From                     | Budget for the daughter | Why                                                                                                       |
| ------ | ------------------------ | ----------------------- | --------------------------------------------------------------------------------------------------------- |
| `+3V3` | SY8089, about 2 A total  | **300 mA**              | ESP32 peaks, CAN, INA226s and logic share the rest                                                        |
| `+5V`  | TPS5430 through F2 (1 A) | **400 mA**              | F2 also feeds the 3.3 V buck and the RGB LED                                                              |
| 12 V   | **Not on the connector** | —                       | Load current never crosses the connector. A daughter that switches a load has its own fused 12 V terminal |

A daughter that needs more than this budget carries its own regulator from its own 12 V terminal. Its ground then still meets the motherboard at the connector GND pins only, unless the daughter spec says otherwise (the fridge daughter's loop side is isolated, its spec §6.9).

## 5. Protection on the motherboard side

| Line                        | Protection                                                                                                        |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Each GPIO and `DAUGHTER_EN` | Series resistor (100–330 Ω, chosen in #269) plus a low-capacitance ESD clamp to GND                               |
| SDA, SCL                    | ESD clamp; existing 10 kΩ pull-ups; no series resistor beyond the existing ones                                   |
| `+3V3`, `+5V`               | Each through its own resettable fuse or current limit sized to §4, so a daughter short cannot drop the ESP32 rail |

A daughter must not pull any connector pin above 3.3 V. A 5 V or 12 V signal is level-shifted or opto-isolated on the daughter.

## 6. Mechanics

| Item                | Value                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Motherboard outline | 83 × 67.5 mm, four corner M3 holes (unchanged from v1.9)                                                                                                                                                                                                                                                                                                                                                              |
| Daughter outline    | Provisional **60 × 48 mm** at motherboard coordinates (205.5, 46) to (265.5, 94), as drawn in every `daughter-*.kicad_pcb`                                                                                                                                                                                                                                                                                            |
| Keep-outs           | The ESP32 antenna end (ends at y 44.2) and the screw terminals that stay on the motherboard (CN1, U4, U7, U13)                                                                                                                                                                                                                                                                                                        |
| Daughter holes      | Four M3 at 4 mm in from the daughter corners: (209.5, 50), (261.5, 50), (261.5, 90), (209.5, 90). The motherboard keeps these four spots free for standoffs                                                                                                                                                                                                                                                           |
| Stack height        | About 11 mm board to board. CN1 is about 10 mm tall, which is why the outline avoids it                                                                                                                                                                                                                                                                                                                               |
| Connector position  | Chosen in #269 inside the daughter outline, clear of the standoffs                                                                                                                                                                                                                                                                                                                                                    |
| Open, for #269      | Three motherboard parts sit under the provisional outline and must move out of it, or the outline changes: CN3 Qwiic at (258.25, 62.0); fuse holder F2 at (229.1, 75.2), whose XF-506P holder plus a MINI blade stands above the 11 mm stack and must stay replaceable (fridge spec §8 makes the same point); and RGB LED D5 at (252.3, 70.7), which sits under the lid's light pipe. The result is written back here |

Side-mounted daughters (the fridge spec's east bay option) use the same pins through a short 2×10 ribbon instead of stacking. That choice is per daughter.

## 7. ID EEPROM

Every daughter designed to this file carries a 24C02 (256 bytes) at **0x50**, A0–A2 to GND, write-protect tied high through a solder jumper.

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
| Outputs        | K1–K3 on 11, 12, 13; K4 stop on 10                      | Field PWM on 38                                           | Through the TCA9535 (I²C), gated by its watchdog and, on v2.0, `DAUGHTER_EN`                                                                                   | —                    |
| Inputs         | Fault on 14; second 1-Wire on 9                         | RPM on 4; ENBL on 8; field gate monitor on 7 (#238, ADC1) | Flow pulses on 9 and 11; interrupt on 10; contactor-coil break (RLY1) on 7, outside the watchdog path; Tank Full on 8 (v2.0 build); opto inputs on the TCA9535 | —                    |
| Analog         | —                                                       | Gate monitor on 7                                         | ADS1115 and INA226 loops (I²C)                                                                                                                                 | INA226 loops (I²C)   |
| I²C            | None                                                    | ID EEPROM                                                 | ID EEPROM, TCA9535, ADS1115, INA226, EZO-EC                                                                                                                    | ID EEPROM, INA226 ×4 |
| Watchdog       | Own, on GPIO18, always fitted (no `DAUGHTER_EN` on CN4) | `DAUGHTER_EN`                                             | Own on 18 for the v1.9 build; `DAUGHTER_EN` on v2.0                                                                                                            | Not needed           |
| Free pins left | 4, 7, 8, 38 (not on CN4 anyway)                         | 9–14, 18                                                  | 4, 12–14, 38; 18 on v2.0                                                                                                                                       | all                  |

Every daughter fits. The fridge's pin use is exactly its v1.9 CN4 table (fridge spec §4), so the same board runs on a v1.9 board directly and on the motherboard through the adapter in §10.

The watermaker's flow pulses, interrupt and heartbeat sit on CN4 GPIOs in both builds, so its firmware keeps its pins. The v1.9 watermaker build also uses the v1.9 board's own LVL1/LVL2, ENBL (Tank Full) and RLY1 (Spectra plan §3.1). The motherboard has none of those, so on v2.0 the watermaker needs its revised daughter with the loops, a Tank Full opto on GPIO8 and the contactor-coil break on board (#270). The v1.9 watermaker build does not move to the motherboard unchanged.

## 10. Adapter: a v1.9-built daughter on the motherboard

Decision D3: the fridge daughter built for v1.9 CN4 also fits the motherboard. The adapter is a small board that plugs **onto the motherboard's 2×10 header** with the same keyed receptacle a daughter uses. It carries a JST GH 10 receptacle wired like v1.9 CN4, and a JST SH 4 (Qwiic) receptacle, so the daughter's existing cables plug in unchanged.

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

The pin order of the GH receptacle is the v1.9 CN4 order ([`Technical Specs.md` § CN4](Technical%20Specs.md#cn4--spi-display--peripheral-header-not-base-firmware)); the SH order is Qwiic (GND, 3V3, SDA, SCL). Keep the cable inside the enclosure, 150 mm or shorter, as the fridge spec says.
