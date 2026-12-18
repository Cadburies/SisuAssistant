# Sisu watermaker daughter board

**Rev 0.1 draft · 2026-12-12 · issue [#270](https://github.com/Cadburies/SisuAssistant/issues/270)**

The board that runs the Spectra Newport 400c: boost pump, feed pump, flush and diversion valves, the main contactor, the speed relays, the sensor inputs and the Atlas EZO-EC carrier (on the `CN2` Qwiic port).

**Every current and rating on this board is an assumption until #270's measurement list is closed.** It is drawn so the topology and the gating can be reviewed; it is not a fabrication release.

## 1. What it does

| Function | Parts | Notes |
| --- | --- | --- |
| Inlet and protection | `CN1`, `F1` **ATM-15 blade in the `XF-506P` holder**, `Q1` **IPB180P04P4L-02** reverse P-FET (gate `R47` 10 kΩ to GND, `D15` BZX84C12 gate-source clamp), `D1` TVS, `C1` | 12 V battery in, fused at the source (#279) |
| 5 V sensor supply | `U1` TPS5430 buck, `L1` = Bourns **SRN6045TA-150M** 15 µH, `D2` catch diode, `C2` **220 µF 10 V OS-CON (10SVPE220M)** + `C15` 100 nF, `R2` 10 kΩ / `R1` 3.24 kΩ divider, `C9` 10 nF boot, `F2` 500 mA PTC (`1206L050/15WR`) on the output; ENA (`U1.5`) not connected | 12 V to 5 V, 1 A; `F2` is sized to the bus: three 100 mA ports plus the dividers (#285); `F2` sits between the buck output and the port PTCs (#279). The output stage copies the motherboard's `U3` (internal compensation: LC 2.8 kHz, polymer ESR 20 mΩ), and the divider and BOOT follow SLVS632 §7.2.1.2.5-6. ENA floats on its internal 1.5 MΩ pull-up: SLVS632 §6.3.3 forbids a resistor from ENA to ground, and nothing upstream needs a delayed start (VIN UVLO and soft-start are internal). The old `R25` 100 kΩ from `VIN_PROT` put ENA over its 7 V maximum and is removed (#290) |
| Sensor ports | `F3`, `F5`, `F7` PTC 100 mA; `CN10`, `CN11` (flow), `CN13` (analog) | Three ports, per-port PTC (plan §3.3) |
| Flow pulse front end | `R8`/`R9` 4.7 kΩ pull-ups to the port's own 5 V, `R10`/`R11` 10 kΩ in series into `U10`/`U11` | Plan §3.3: the Schmitt input is 5 V tolerant and the series resistor limits its current. `R10`/`R11` used to be second pull-ups fed by their own PTCs (`F4`/`F6`, now deleted) (#285) |
| Boost pump | `U4` BTS50015-1TAD, `R4` 1 kΩ `R_IS`, `R3` 10 kΩ / `R46` 6.8 kΩ divider, `C16`, `D14` clamp, `CN3` | IS sense into ADS1115 A3. AIN3 = `IIS` × (1 kΩ ∥ 16.8 kΩ) × 6.8/16.8 = `IIS` × 382 Ω. `IIS` = `IL`/`dkILIS` ± `IIS0` (45,300-57,700; `IIS0` −165 to +190 µA, P_6.1.42), so 15 A gives 0.10-0.52 mA and AIN3 reads 0.04-0.20 V. Use the ±0.512 V range: full scale is 52 A or more on any part (±0.256 V would clip at 22 A worst case). Calibrate the offset and gain per board at two known pump currents. A fault drives `IIS(FAULT)` 3.5-8 mA, so AIN3 reads 1.34-3.06 V, past full scale and below 3.3 V (#292) |
| Flush / divert / contactor / spares | `U5`-`U9` BTS7004-1EPP, `CN4`-`CN8` | 2-3 A each. `IN` is gated by the watchdog (§2); `DEN` is the expander bit `WDOG_DEN` and only enables the `IS` diagnostics, which are not connected (#285) |
| Load return | `CN3`-`CN8` pin 2 on `LOAD_RTN`, out through `CN17` (MKDSN 1,5, 13.5 A per pole, both poles) to the negative bus bar; the boost-pump clamp `D3` (the pump's turn-off freewheel path) and the contactor freewheel `D13` return to `LOAD_RTN` too | Every load is high-side switched, so its return never needs board `GND`. Board `GND` (`CN1.2`, ribbon `J1.3/4/7/20`) carries only logic, buck and relay-coil current, under 1 A. A loose `CN1.2` therefore cannot send load current through the ribbon, and a loose `CN17` only stops the loads. Wiring rule in §7 (#285) |
| Contactor-coil break | `K4` Omron G6K-2F DC12 (both poles in parallel) between `U7` `OUT3` and `CN6.1` (`CONT_COIL`); `Q5` MMBT5551, `R31` 1 kΩ, `D12` 1N4148W flyback; `R32` 100 kΩ holds GPIO7 low; `D13` SS14 freewheels the contactor coil | GPIO7 high closes `K4`. Firmware (GPIO7) and the watchdog (`U7` through `WDOG_OUT_EN`) each drop the contactor on their own (plan §3.3). Contactor coil current must stay at or below 1 A, the G6K contact rating. A low-side FET in the `CN6` return was rejected: the 60 V SOT-23 parts in the KiCad library (for example DMN6140L, Vgs(th) up to 3 V) are not specified at a 3.3 V gate (#289) |
| Speed relays | `K1`-`K3` Omron **G6K-2F DC12** (9.1 mA coil), both poles in parallel as one dry contact; `CN9`, `CN14`, `CN15` one 2-pin terminal (COM, NO) per relay | 2,000 / 2,500 / 3,000 rpm selection. Coil + (pin 1) on `VIN_PROT`, coil - (pin 8) on the `Q2`-`Q4` collector, `D4`-`D6` 1N4148W flyback with the cathode on `VIN_PROT`. Nothing on the contacts touches a board rail. Which pair goes to which Spectra terminal waits for the truth table (#204) (#287) |
| I/O expansion | `U2` TCA9535 (0x20) | Every output bit, plus the OPT2, OPT3 and Tank Low opto inputs |
| Analog | `U3` ADS1115 (0x48); per sensor channel a 10 kΩ / 10 kΩ divider (`R37`/`R38`, `R40`/`R41`, `R43`/`R44`) ahead of `R18`-`R20`, and a solder jumper (`JP2`-`JP4`, open) onto a 100 Ω 0.1 % 1206 shunt (`R39`, `R42`, `R45`); `JP5` (1-2 bridged) feeds `5V_P5` instead of `AN2_IN` into the AIN2 divider | A0-A1 sensors, A2 the ratiometric reference `5V_P5`/2 (about 2.5 V) or a third sensor, A3 boost current sense. A 0.5-4.5 V sensor reads 0.25-2.25 V; at the 5.25 V worst-case supply a pinned output reads 2.63 V, inside the 3.6 V input limit (TI SBAS444). With the jumper closed, 4-20 mA reads 0.2-1.0 V (the divider in parallel trims the shunt by 0.5 %; calibrate). A 5.25 V short across the shunt is 52 mA, 0.28 W, about 10 % over the 1206 rating; only the port's 100 mA `F7` limits it, so treat that as a fault to clear, not a state to run in. The 4-20 mA option suits 3-wire or externally powered sensors: a 2-wire transmitter needs more loop voltage than 5 V minus 2 V across the shunt (#292) |
| Input clamps | `D7`-`D9` BAV99 on AIN0-AIN2, `D14` on AIN3, `D10`/`D11` BAV99 on SDA/SCL | Pin 3 (common) on the signal, pin 1 (anode) on `GND`, pin 2 (cathode) on `+3V3`. The symbol's hidden pin names (`K`, `A`, `K`) are wrong; the Nexperia pin table is the reference (#286) |
| Opto inputs | `U12`-`U14`, `U27` PC817, `R12`-`R14`, `R36` 2.2 kΩ, `CN12` (OPT1-3 + wetting), `CN16` (Tank Low + wetting); `F8` 100 mA PTC (`1206L010/60WR`) from `VIN_PROT` feeds the wetting common `OPT_WET` | 12 V wetted dry contacts, open collector, **active low** (contact closed = LED lit = input reads 0): emitter to GND, collector to the input with a 10 kΩ pull-up. Tank Full: `U12` to GPIO8 (`R34`). OPT2: `U13` to `P11` (`IN_MANSEL`, `R16`). OPT3: `U14` to `P12` (`IN_SPARE`, `R17`). Tank Low: `U27` to `P10` (`IN_TANKLOW`, `R15`). `R35` 10 kΩ pulls up the open-drain `EXP_INT` (#291) |
| Flow pulses | `U10`, `U11` 74LVC1G17, `R8`/`R9` | Schmitt buffers to GPIO9 and GPIO11 |
| Watchdog | `U15` TPS3431 (`SET1` high), `C6` 22 nF C0G, `R22` pull-up, `U26` 74LVC1G175 latch, `J2` test point | Fed by GPIO18 (falling edge). Timeout 1.76 s typ, 1.51-2.02 s with the TI 0.905/1.095 limits and the 5 % C0G (SNVSB66A Equations 1, 3, 4): firmware beats faster than 1.5 s. `WDO` only pulses low for 200 ms, so `U26` (CLR = `WDOG_OK`, CLK = GPIO18 rising edge, D = 3V3) holds `WDOG_LATCH` low until a new heartbeat edge. `R30` 100 kΩ holds GPIO18 low while the ESP is in reset, as the motherboard's `R50` does, so a floating line cannot re-arm the latch (#288) |
| `DAUGHTER_EN` | `R29` 10 kΩ to `GND`, `JP1` solder jumper to `+3V3` (default open) | The contract §3 pull-down. `JP1` is closed only for the v1.9 build, which has no `DAUGHTER_EN` source; there the board relies on `U15`/`U26` alone (#288) |
| Output gating | `U16`-`U25` 74LVC1G08 | Each driver's `IN` and each relay base drive ANDed with the watchdog. `R26`-`R28` 100 kΩ hold `K1_IN`-`K3_IN` low while the expander powers up with its ports as inputs; `R5`-`R7` 1 kΩ base resistors |
| I²C | `CN2` Qwiic to the EZO-EC carrier | 4.7 kΩ pull-ups on the motherboard only (contract §2); this board has none (#285) |

## 2. The gating chain

Every output that moves water is gated in hardware, never only in firmware. This is the plan's §4.1 safe state.

```text
DAUGHTER_EN (J1.8) ----------------------+
                                         +--> U16 74LVC1G08 --> WDOG_OUT_EN
WDOG_OK (U15.7) --> U26 CLR, GPIO18 CLK -+
                    (WDOG_LATCH)

WDOG_OUT_EN --+
              +--> U17..U25 --> each BTS7004 IN / U4 IN / K1-K3 base drive
expander bit -+
```

| Condition | `DAUGHTER_EN` | `WDOG_LATCH` | `WDOG_OUT_EN` | Outputs |
| --- | --- | --- | --- | --- |
| Normal | high | high | high | follow the expander |
| ESP32 hung, watchdog trips | high | low, and stays low after `WDO` releases | low | all off until the ESP beats again |
| ESP32 dead or rebooting | low | low | low | all off |
| Daughter unplugged | low (`R29` pull-down) | low | low | all off |
| v1.9 build (`JP1` closed) | high | follows the heartbeat | follows the heartbeat | gated by the on-board watchdog only |

## 3. Connector (J1)

Per [`daughter-interface.md`](../daughter-interface.md) §2.

| J1 pin | Net | Why |
| --- | --- | --- |
| 1 | `+3V3` | Logic and I²C pull-up reference |
| 2 | **no-connect** | Nothing. The sensor ports run from the on-board TPS5430 through `F2`, never from the motherboard's 5 V (#279) |
| 3, 4, 7, 20 | `GND` | Return |
| 5 | `SDA` | Expander, ADC, EZO-EC |
| 6 | `SCL` | Same bus |
| 8 | `DAUGHTER_EN` | Watchdog enable from the motherboard |
| 11 | `GPIO8` | Tank Full opto input, active low (#291) |
| 12 | `GPIO7` | Contactor-coil break: drives `K4` through `Q5`. No field terminal carries it (#289) |
| 13 | `GPIO9` | Flow pulse 1, through `U10` |
| 14 | `GPIO10` | Expander interrupt |
| 15 | `GPIO11` | Flow pulse 2, through `U11` |
| 19 | `GPIO18` | Watchdog heartbeat |

**v1.9 build:** `J1` reaches the v1.9 board's CN4 and Qwiic port through a reverse of the contract §10 adapter, and `JP1` is closed because CN4 has no `DAUGHTER_EN` (#288).

`GPIO4`, `GPIO12`, `GPIO13`, `GPIO14` and `GPIO38` (J1 pins 10, 16, 17, 18 and 9) are deliberately no-connects on this board: §9 of the contract lists them as free for the watermaker. **`+5V` (pin 2) is a no-connect too (#279):** this board makes its own 5 V, and tying the two supplies together also broke the 400 mA connector budget.

## 4. Addresses

| Device | Address | Straps |
| --- | --- | --- |
| TCA9535 | 0x20 | `A0`-`A2` to GND |
| ADS1115 | 0x48 | `ADDR` to GND |
| EZO-EC | 0x64 | Carrier default |
| ID EEPROM | 0x50 | `U28` 24AA02T-I/OT, `JP6` WP bridged to `+3V3`, `C26` 100 nF. No local pull-ups (#282) |

## 5. Safe state

`DAUGHTER_EN` low, or `WDOG_LATCH` low, turns **everything** off: boost pump, feed pump through the contactor, flush valve closed, diversion de-energised (product to reject), speed relays open, spares off. The plan's §4.1 list is met by construction because every driver's `IN` passes through an AND gate fed by `WDOG_OUT_EN`.

## 6. Failure table

| Fault | Effect | Field |
| --- | --- | --- |
| ESP32 hung, heartbeat held | `U15` times out, `U26` latches `WDOG_LATCH` low | **OFF** until a new heartbeat edge |
| ESP32 dead | `DAUGHTER_EN` low | **OFF** |
| Daughter unplugged | `DAUGHTER_EN` pull-down reads low | **OFF** |
| I²C bus stuck | Expander holds its last state; the watchdog still gates it | **OFF** on timeout |
| One AND gate fails open | That one output follows its expander bit only | That output, not the rest |
| `U4` IN shorted high | Boost pump runs while `WDOG_OUT_EN` is high | Gated, not fail-safe alone |
| GPIO7 stuck high or `K4` contact welded | The contactor is still fed only through `U7`, gated by `WDOG_OUT_EN` | **OFF** on watchdog timeout or `DAUGHTER_EN` low |

## 7. Inlet particulars (#279)

| Item | Choice | Why |
| --- | --- | --- |
| `F1` | **`XF-506P` holder + Eaton Bussmann `ATM-15`** (MINI blade, 15 A / 32 V) | A 1206 pad cannot hold a blade or carry 15 A. Same holder family as the motherboard's F1/F2 |
| `CN1` (12 V in), `CN3` (boost pump) | Phoenix Contact **MKDS 3/2-5,08** (`1711725`): 24 A IEC at 2.5 mm² (VDE 32 A; cULus 15 A use group B, 10 A group D), takes 2.5 mm² stranded wire, footprint `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal` (1.3 mm drill, 10.2 × 11.2 mm, 18 mm installed height) | Both carry the full 15 A pump path. The MKDSN 1,5 they replaced is 13.5 A IEC (#245), below `F1`; the DB125 before it was 10 A. At 65 °C it carries about **23 A** (Phoenix IEC 60512-5-2 curve, 2.5 mm², reduction factor 1: flat 24 A to about 62 °C, 15 A near 85 °C, 0 at 100 °C; catalog extract 2020-09-11, p. 7), above `F1` 15 A (#313) |
| Grounding (wiring rule) | `CN1.2` and `CN17` each on their own heavy lead to the same negative bus bar as the motherboard's battery negative | With load current on `LOAD_RTN`, the only current that can share the ribbon `GND` is the board's own logic. A diode or fuse in the ribbon `GND` was rejected: it would shift the logic reference of I²C and every GPIO by the drop (#285) |
| `CN4`-`CN8` (BTS7004 outputs) | The same MKDS 3/2-5,08 (`1711725`) | Each output is a 15 A BTS7004 behind the one 15 A `F1`, so its copper (`LOAD_15V_15A`) and its terminal are sized for 15 A, not for the 2-3 A load. The DB125 they replaced is 10 A (#297); the MKDSN 1,5 after it was 13.5 A (#313) |
| `Q1` | **Infineon IPB180P04P4L-02** (LCSC C536578): −40 V P-channel, 2.4 mΩ max at Vgs −10 V (3.9 mΩ at −4.5 V), Vgs +5/−16 V, AEC-Q101, D2PAK-7 `TO-263-7_TabPin4` (pin 1 G, pins 2/3/5/6/7 S, tab 4 D; symbol `Sisu:IPB180P04P4L-02`). Drain on `VIN_F` (fuse side), source on `VIN_PROT` (load side), gate `Q1_G` to GND through `R47` 10 kΩ, `D15` BZX84C12 from gate (anode) to source (cathode). In normal polarity the channel is on with Vgs clamped to −12 V, inside the −16 V rating (`R47` carries about 0.24 mA at 14.4 V, 1.7 mA at the 29 V `D1` clamp). Reversed, the body diode (anode on `VIN_F`) blocks and Vgs is about 0, so the load side stays off. Loss at 15 A: 15² × 2.4 mΩ = 0.54 W at 25 °C, about 0.9 W hot (typical Rds(on) rises about 1.6× from 25 °C to 175 °C, datasheet fig. 8). RthJC is 1 K/W, so the junction rise is set by the board: give the drain tab a `VIN_F` copper pour of at least 6 cm², 2 oz (the datasheet's 40 K/W RthJA case, under 40 K rise at 0.9 W) | Chosen because 2.4 mΩ is well under the 5 mΩ target, so the inlet loss stays under 1 W, and it is logic-level (still fully on at a 9 V battery), automotive-rated and stocked at LCSC. An ideal-diode controller (LM74700-Q1 + N-FET) would cut the loss further but adds a charge pump and an IC for under 1 W saved (#279) |
| `D2` | SS34, **cathode on `5V_SW`, anode on `GND`** | It was reversed: cathode on `GND` conducts every time `U1` PH goes high and shorts the switch node |
| `F2` | 1206L050/15WR (500 mA, #285), `F2.1` on **`5V_SENS`**, `F2.2` on `+5V` | It sat on the switch node, so the buck output fed nothing and the port bus was fed only from the motherboard |
| `J1.2` | **No-connect** | It tied the motherboard `+5V` to this board's 5 V bus. Two supplies on one net, and six 100 mA ports exceed the 400 mA `+5V` budget in `daughter-interface.md` §4 |

## 8. What must be measured before fabrication

These are #270's open items. No value below is a design decision yet.

| Item | Why it is open |
| --- | --- |
| Boost pump running current | Sizes `U4`'s heat sinking and `F1`; the BTS50015 is 1.5 mΩ, so dissipation is I² × 1.5 mΩ. It also sets the AIN3 range: ±0.512 V covers 52 A worst case (§1) |
| Valve and flush solenoid currents | Sizes the BTS7004 choice (2-3 A) and the PTC ratings |
| Flow-pulse pull-up | `R8`/`R9` are 4.7 kΩ per the plan; a slow Hall sender may need less |
| Optical input wetting current | `R12`-`R14` and `R36` are 2.2 kΩ on 12 V (about 5 mA per closed contact); confirm against the dry contact's rating |
| `F1` rating | 15 A is the plan's figure, not a measurement |
| Watchdog timeout capacitor | `C6` 22 nF C0G sets 1.51-2.02 s; measure the actual window on the built board |
| EZO-EC isolation | The carrier's isolated supply is a module choice, not drawn here |
| Contactor coil | `CN6` drives it through the BTS7004 and `K4`; coil current not yet measured, and must be 1 A or less for `K4` |
| Sensor-port PTC hold current | 100 mA per port is the plan's figure |

## 9. ERC

`kicad-cli sch erc --severity-all` reports **0 errors, 6 warnings**:

| Tag | Count | Why |
| --- | --- | --- |
| `pin_to_pin` | 6 | The `U1` TPS5430 symbol carries `Unspecified` pins; one warning per net on them |

Only library hygiene, not connectivity. `scripts/verify.sh` baselines that one tag for this project and leaves every other board strict.

The five `footprint_link_issues` this sheet used to carry are gone. Each part pointed at a footprint that does not exist, so none of them could have been laid out:

| Ref | Was | Now |
| --- | --- | --- |
| `J1` | `Connector_Generic:Conn_02x10_Odd_Even` — a symbol name, not a footprint | `Connector_IDC:IDC-Header_2x10_P2.54mm_Horizontal`, the contract part |
| `CN2` | `Connector_Wire:SolderWire-0.5sqmm_1x04_P4.0mm_D1.8mm_OD3.0mm_Relief` — solder pads, wrong for a Qwiic port | `LCSC:CONN-SMD_4P-P1.00_SM04B-SRSS-TB-LF-SN`, the JST-SH Qwiic receptacle the motherboard uses for CN3 |
| `L1` | `Inductor_SMD:L_Bourns-SRN6045` — name mismatch, and the part was unnamed (`Value 15uH`) | `Inductor_SMD:L_Bourns_SRN6045TA`, the land pattern Bourns prints for this series. Part now named: **SRN6045TA-150M**, 15 µH, 71 mΩ DCR, 2.8 A Irms, 6.0 × 6.0 mm |
| `CN12` | `LCSC:CONN-TH_4P-P3.50_L7.4-W14.0` — not in `Lib/` | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-4_1x04_P5.00mm_Horizontal` |
| `CN13` | `LCSC:CONN-TH_5P-P3.50_L7.4-W17.5` — not in `Lib/` | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-5_1x05_P5.00mm_Horizontal` |

The two field terminals move from 3.50 mm to 5.00 mm pitch, because `Lib/EasyEDA.pretty` has no 4- or 5-pin 3.50 mm footprint and nothing on this board is laid out yet.

## 10. Open items

| Item | Issue |
| --- | --- |
| Every current and rating in §8 | #270 |
| Boost pump and valve currents | #204 |
| Layout, DRC, fab package | #274 |
| Owner review of the circuit | #270 |

## 11. Outline and terminal placement (#312)

The board stacks on the motherboard's hole pattern with `H1`–`H4`, `LP1` and `J1` where `daughter-interface.md` §6 puts them (owner, 2026-12-17), but it has its own outline: **`(130.9, 35.17)`–`(195.15, 160.67)`, 64.25 × 125.5 mm**, the shared rectangle grown 12 mm west and 58 mm south. North is the ESP32 antenna and east is the `J1` ribbon loop, so it does not grow there.

**Extra mounting holes (owner, 2026-12-18).** `H5` at **(134.55, 142.75)** and `H6` at **(191.6, 157.15)**, both `MountingHole_3.2mm_M3`, on the grown strips where there is no motherboard. Nearest courtyards stay ≥ 3.9 mm. The watermaker enclosure floor carries 20.6 mm posts to the daughter underside at those holes.

**How the size was chosen.** The footprint courtyards total about 4,800 mm² with the MKDS 3 terminals (#313), against 3,527 mm² for the shared outline. The sixteen terminals were grouped first: the eight power blocks (`CN1`, `CN3`–`CN8`, `CN17`) in one row, 8 × 11.2 mm; the analog and opto inputs (`CN13`, `CN12`, `CN16`) together; the speed relays (`CN9`, `CN14`, `CN15`) together; the flow inputs (`CN10`, `CN11`) together. A sweep over the west and south growth in 1 mm steps kept the outlines where every group fits on an edge strip with no motherboard under it, and the courtyards fill no more than 65 % of the board. The smallest is 9 mm west × 58 mm south (7,687 mm², 62 %). West went up to 12 mm so the 11.2 mm deep MKDS 3 bodies clear the `H1` and `H4` screw heads: the body back sits 1.6 mm from a 5.5 mm head, enough for a screwdriver but not a nut driver. Final: 8,063 mm², 59 %.

| Rejected | Why |
| --- | --- |
| Shared 52.25 × 67.5 mm outline | 4,800 mm² of courtyards on 3,527 mm², and about 185 mm of terminal edge against the stack's three low zones (#311) |
| Side-mounted board with its own hole pattern | The issue's first plan; the owner kept `H1`–`H4`, `LP1` and `J1` fixed instead |
| Growing north or east | North puts terminals over the ESP32 antenna; east puts them in the `J1` ribbon loop |
| Power row on the south edge | The 89.6 mm row needs at least 38 mm of west growth to fit there, and the signals then need the west edge as well |
| 16 mm west × 41 mm south (7,405 mm²) | Fits only with `CN9`/`CN14` on the east edge just under `J1` (y 77–92), where their wires leave beside the ribbon loop. About 8 % smaller, rejected to keep signals away from `J1` |
| An L-shaped outline | Every corner of the rectangle carries terminals (north-west power, south-west `CN2`/`CN13`, south-east signals), so no notch saves area |

| Edge | Order | Refs | Rotation | Wire entry |
| --- | --- | --- | --- | --- |
| West | north to south | `CN8` SPARE2, `CN7` SPARE1, `CN6` CONTACTOR, `CN5` DIVERT, `CN4` FLUSH, `CN3` BOOST PUMP, `CN17` LOAD RTN, `CN1` 12V IN, then `CN2` Qwiic | −90 | West |
| East, south of `H3` | north to south | `CN9` SPEED 1, `CN14` SPEED 2, `CN15` SPEED 3, `CN10` FLOW PRODUCT, `CN11` FLOW BRINE | 90 (`CN10`, `CN11` −90) | East |
| South | west to east | `CN13` ANALOG IN, `CN12` OPTO IN, `CN16` TANK LOW | 0 | South |

The two DB125 footprints are mirror images: the 2-way `CONN-TH_2P-P3.50_L7.4-W7.0` has its wire entry on local +y (the pins sit 3.5 mm from that face), the 3-way `CONN-TH_3P-P3.50_L7.4-W10.5` on local −y. So the 2-way and 3-way parts on one edge take rotations 180° apart. The MKDS 3, MKDS 1,5 and `CN17` footprints all enter on local +y.

- `F1` (XF-506P) sits beside `CN1` at (145.15, 119.65), rotation 90, fuse removable from above.
- Power blocks are spaced 11.2 mm (1 mm between bodies) so their courtyards do not overlap. The blocks end at x 142.1, west of the motherboard edge (142.9); only the motherboard's `U13`/`U7` terminals overhang under their backs, and the pins (x 136.2, `CN17` 134.95) stay 4.9 mm clear of those bodies. Every signal terminal and `F1` sit south of y 102.67, where there is no motherboard, so the stack's 6.5 mm terminal-zone rule does not apply to any of them.
- Terminal fronts are flush with the board edge, so DRC reports their silkscreen at the edge (`silk_edge_clearance`); the fab clips it.
- Every other footprint is placed (#318, below).
- **Enclosure (#316).** Own box in [`enclosure/`](enclosure/), built by `v2.0/enclosure/make_enclosure.py`: inside 106.2 × 177.5 × 50 mm, gutters 34 mm west / 20 mm east / 96 mm south / 14 mm north, so 22 mm of wire-bend room sits in front of every terminal edge (the south gutter is deeper still, for the LP20 body). Panel plan in `Technical Specs.md` § Enclosure: two M25 power glands west, M16 Qwiic and M20 signals south, M20 signals east, plus motherboard TMP, CAN and battery LP20. `H5`/`H6` posts as above.

### Component placement (#318)

Placed for routing; the owner routes. Each block sits beside the terminal it serves:

- **Load drivers**, a column east of the power terminals: `U9`, `U8`, `U7`, `U6`, `U5` each face their `CN8`…`CN4` output with `OUT` pins west, and each has its `WDOG_OUT_EN` AND gate (`U21`…`U17`, with `C12`, `C11`, `C10`, `C8`, `C7` at pin 5) just east. `K4` with `Q5`, `R31`, `R32`, `D12` sits beside `CN6`, `U7` east of it; `D13` (coil freewheel) just north of `K4`.
- **Inlet and boost pump**: `F1` → `Q1` (`D15`, `R47` at the gate) → `VIN_PROT`, then `U4` facing `CN3` with `U22`/`C13` on its input and `R_IS` (`R4`) east of it; the `BP_IS` voltage runs to `U3`, where its divider `R3`/`R46`, filter `C16` and clamp `D14` sit at the `AIN3` pin like the other three channels; `D1` by `Q1`, `D3` between `U4` and `CN3`.
- **5 V buck** in the centre: `U1` with `C1` at `VIN`, `D2` and `L1` at `PH`, `C9` boot, `R1`/`R2` at `FB`, `C2`/`C15` and `F2` on the output.
- **Speed relays** `K1`-`K3` beside `CN9`/`CN14`/`CN15`, each with its `Q2`-`Q4`, flyback `D4`-`D6`, base resistor, pull-down and AND gate (`U23`-`U25`, `C17`-`C19`) west of it.
- **Analog** along `CN13`: per channel the `JP2`-`JP4` jumper, `R39`/`R42`/`R45` shunt, divider and `D7`-`D9` clamp in a column up to `U3` (`C20`); `F7` and `JP5` beside `CN13`.
- **Opto inputs** `U12`-`U14`, `U27` above `CN12`/`CN16` with their 2.2 kΩ LED resistors and the pull-ups; `F8` (`OPT_WET`) beside `CN16`.
- **Flow inputs** `U10`/`U11` (`C22`/`C23`) with `R8`-`R11`, `F3`/`F5` beside `CN10`/`CN11`.
- **Expander** `U2` (`C14`) beside `J1` with `D10`/`D11` on `SDA`/`SCL`; the watchdog (`U15`, `C6` at `CWD`, `C24`, `R22`, `R30`, `J2`), latch `U26` (`C25`), enable gate `U16` (`C21`, `R29`, `JP1`) and the ID EEPROM `U28` (`C26`, `JP6`) along the north edge by `J1`.

Ratsnest of the non-plane nets (minimum spanning tree, mm): 7611.2 before (parts parked off the board), 2553.7 after.
