# Sisu alternator daughter board

**Rev 0.1 · 2026-12-12 · issue [#272](https://github.com/Cadburies/SisuAssistant/issues/272)**

The board that drives one alternator's field. It carries the field PWM driver, the RPM input and the ENBL opto that v1.9 had on the shared Marine Board. **Safety-critical**: a fault here can leave an alternator at full field.

The circuit is the reviewed v1.9 one, lifted rather than redesigned. The schematic was generated from `MarineBoard/v1.9/MarineBoard.kicad_sch` and its netlist, so it is not a redrawing by eye.

**Status at Rev 0.1: the circuit is complete and ERC-clean, but it is not signed off for fabrication.** Every net has at least two members and the connector carries power (§8). `DAUGHTER_EN` does **not** cut the field (§5): the owner wants the alternator able to charge if the ESP hangs, and has switches on the field and the controller power. Outstanding is review, not design: the EE sign-off on the rating choices (§3, §4) and the measurements listed on issue 272. The thermal note in §4 stays a placeholder until the rotor field current is measured.

## 1. What it does

| Function | Parts | Role |
| --- | --- | --- |
| Field PWM driver | `U16` opto, `U23` MCP1407, `Q4` BUK762R4-60E, `D8` VS-43CTQ100S, `F3` 10 A, `CN2` terminal | The ESP32's PWM drives `Q4`, which switches the alternator field through `CN2` |
| RPM input | `U21` opto, `U22` SN74LVC1G14 Schmitt | Field-pulse feedback, squared up for the ESP32 |
| ENBL input | `U14` opto | The alternator's own enable line, read back to the ESP32 |
| Interface | `J1` 2×10 ribbon mate | Power, I²C and the four GPIOs (§2 of [`daughter-interface.md`](../daughter-interface.md)) |

The field current enters and leaves on `CN2` and never crosses `J1`.

## 2. Signal path

Every connection below is from `kicad-cli sch export netlist` on this sheet.

```text
PWM1_GPIO (J1.9) ── R29 1K ── U16.1 (LED anode)
                               U16.2 (LED cathode) ── GND

+12V BAT ── U16.4 (collector) ── U16.3 (emitter) ── PWM_OPTO_OUT
                                                      │
                                    R32 10K to GND ───┴── R50 120 ── U23.2 (MCP1407 input)

+12V BAT ── CN2.1 ── F4 0.1A PTC ── VIN_GATE ── U25.3 (LM317L VI)
                                     D22 SMBJ18A ┘  C45 1uF 50V to GND
U25.2 (VO) ── +12V;  R51 240 (VO-ADJ), R52 1.96K (ADJ-GND) on VREG_ADJ
+12V ── U23.1/8 (bypassed by C33 1uF, C41 4.7uF, C42 100nF to GND)
U23.6/7 (output) ── PWM_GATE ── R40 10K to GND ── Q4 gate (BUK762R4-60E)

+12V BAT ── CN2.1 ── D8.2 (freewheel, common cathode)
            F3 10A ── CN2.2 ── PWM ── Q4 drain/source ── PWM_DRIVE to the field
                                    R31 100 + C36 0.1uF snubber to GND
```

The opto's **LED** is driven from `J1.9` through `R29` with its cathode on GND; the **transistor** side sits across `+12V BAT`, so a shorted output pulls `R32`/`R50` high — the #238 failure in §6.

RPM: `C39` 1.2 µF 100 V couples the field pulse into `R16` 10 kΩ 1 W and `R46` 47 kΩ 1 W, `D20` clamps, `R47` 2.2 kΩ feeds `U21`, and `U22` squares the result. `R48` 47 kΩ holds the Schmitt input low when the opto is off.

`C39.1` takes the field pulse from the `RPM` terminal `U13.2`, as on v1.9.

## 3. Field side: #238, #245, #230

Issue 272 asks for these three to be resolved *on this board* and named in the spec. What each actually needs, and where it stands:

| Issue | What it asks for | On this board |
| --- | --- | --- |
| [#238](https://github.com/Cadburies/SisuAssistant/issues/238) | Fail-off enable; `U16` collector behind a fuse; gate-source TVS | **Enable not fitted, by owner decision.** The field stays live so the machine can charge if the ESP hangs; off is the operator's field and power switches (§5). `D21` is the gate-source clamp, a BZT52C15 15 V zener since #304 (§5a). `U16.4` is still on `+12V BAT` with no fuse |
| [#245](https://github.com/Cadburies/SisuAssistant/issues/245) | `CN2` connector and `F3` margin at 10 A, derated at 65 °C | **Verified.** `CN2` `MKDSN 1,5/2-5,08` is rated 13.5 A flat to about 70 °C (Phoenix IEC 60512-5-2 derating curve), above `F3` 10 A. UL/CSA rate it 10 A |
| [#230](https://github.com/Cadburies/SisuAssistant/issues/230) | `R22` (1 kΩ 0402, ENBL LED series) runs 2–3× its rating on 12 V | **Fitted: `R22` 2.2 kΩ 0805** (`0805W8F2201T5E`). At 14.4 V the LED current is (14.4 − 1.2)/2.2 k ≈ 6 mA and `R22` dissipates ≈ 79 mW in an 0805 (125 mW), inside rating; the PC817 still switches. The five v1.9 boards keep the external-series-resistor action in [`temp-fix-v1.9.md`](../temp-fix-v1.9.md) |

The same 1 kΩ / 0402 shape on **this** board is `R29`, and it is not the same problem: it sits on a 3.3 V GPIO, not 12 V. At `Vf` ≈ 1.2 V the LED current is (3.3 − 1.2) / 1 kΩ = **2.1 mA**, dissipating **4.4 mW** in `R29` — about 7 % of a 0402's 62.5 mW. `R22` failed because 12 V was across it; `R29` never sees 12 V, so it needs no change.

Issue 230 is closed on this sheet. Issues 238 and 245 are not: writing those two up as done would put a safety-critical board in front of a fabricator with known open hazards.

## 4. Thermal: Q4 and D8 at rated field current

Not measured. What the parts are, and what the calculation must show before layout:

| Part | Package | Rating to check |
| --- | --- | --- |
| `Q4` BUK762R4-60E | TO-263-2 (D2PAK), on-copper | `Rds(on)` ~4 mΩ at Vgs 10 V; conduction loss is I² × Rds(on) at the field current |
| `D8` VS-43CTQ100S | D2PAK, common cathode | `Vf` ~0.5 V per leg at rated current; the freewheel diode carries the field current during PWM off-time |
| `C36` CL05B104KB5NNNC, snubber | 0402 X7R, **50 V** | With `Q4` off the node sits at `+12V BAT` plus the `D8` drop: about 15 V at 14.4 V in, 16 V at 15.5 V. The 16 V part it replaced had no margin (#306) |
| `R31` ERJ-P06F1000V, snubber | 0805 anti-surge, **0.5 W** at 70 °C, derated to 0 at 155 °C | Loss is C × V² × f per cycle (charge and discharge): 0.1 µF × 16² × 4 kHz (`alt_field_out` in `marine_alternator.yaml`) ≈ **0.10 W** at 15.5 V in, 0.09 W at 14.4 V. Nominal C, so the cap's DC-bias loss only lowers it. Allowed at 85 °C: about 0.41 W. The 0.125 W 0805 it replaced ran at 80 % at 25 °C and over its derated rating above about 85 °C (#306) |

`Q4` and `D8` need the winding current and duty cycle from the alternator being driven, and a copper area on the layout before the junction temperature means anything. **This section is a placeholder, not a thermal sign-off.**

The field current is **not** the 250 A hard ceiling. [`ALTERNATOR_LIMITS.md`](../../../homeassistant/docs/ALTERNATOR_LIMITS.md) gives the machine's *output* current (150 A per alt nominal, 250 A hard cut); the rotor field is a different, much smaller quantity that no document in this repo records. It comes from the alternator's own spec sheet or from measuring `CN2` with the engine running, which is a vessel task. Writing a junction temperature before that exists would be invention.

## 5. `DAUGHTER_EN`

**Not used on this board.** The interface contract still carries the pin, and the other daughters still gate on it. This board does not.

The owner wants the alternator able to charge in an emergency if the ESP hangs. There are already switches on the field line and on the controller power; those are the off path. A watchdog that drops `DAUGHTER_EN` would take the field away at the moment charging is most needed.

So:

- `U23` is powered from `+12V` whenever `CN2.1` has battery (§5a). `C33` (1 µF), `C41` (4.7 µF 25 V X7R 0805) and `C42` (100 nF) sit on that rail at the driver: a 1 µF 0402 keeps only about 0.3 µF at 12 V, too little for the MCP1407's 6 A gate-charge peaks (#285). `C40` (100 nF) bypasses `U22`; `C44` (100 nF 50 V 0402) bypasses `U21`'s `+3.3V` pin 4.
- The field follows PWM. A hung ESP that leaves GPIO38 high leaves the field on until the operator opens a switch.
- `J1.8` is a no-connect. There is no pull-down and no high-side switch on this sheet.
- `D21` (BZT52C15, SOD-123, cathode on `PWM_GATE`) sits across `Q4.1`/`Q4.3`. That is a clamp, not an enable.

```text
+12V BAT ──► F4 ──► U25 ──► +12V ──► U23.1/8 ──► U23 ──► PWM_GATE ──► Q4 ──► field
                                                              │
                         C33 1µF, C41 4.7µF, C42 100nF ──► GND
                         D21 15 V zener ──► GND
                         R40 10k ──► GND
```

### 5a. Gate-drive rail (#304, #298)

Owner 2026-12-16: 12 V stays off the ribbon (#301), so `+12V` is made on this board from `CN2.1` `+12V BAT`, the same feed as the field. If the operator's field switch is in that feed, opening it removes the gate drive too. This replaces the 2026-12-13 plan for a separate filtered inlet.

`F4` (1206L010/60WR, 0.10 A hold, 60 V) feeds `VIN_GATE`. `D22` (SMBJ18A, 18 V standoff, 29.2 V clamp at its rated pulse) clamps `VIN_GATE` to `GND`; `F4` sits in series, so a sustained overvoltage or a reversed battery trips `F4` instead of burning `D22`. `C45` (1 µF 50 V) is `U25`'s input cap. `U25` is an LM317L (`LM317LIPK`, SOT-89) set by `R51` 240 Ω and `R52` 1.96 kΩ, both 1 %.

`VOUT = VREF × (1 + R52/R51) + IADJ × R52`, with `VREF` 1.2-1.3 V and `IADJ` up to 100 µA on the legacy die (TI SLCS144G, §5.6):

| Case | `+12V` |
| --- | --- |
| Nominal (1.25 V, 44 µA) | 11.5 V |
| High (1.3 V, 100 µA, R51 −1 %, R52 +1 %) | 12.33 V |
| Low (1.2 V, R51 +1 %, R52 −1 %) | 10.8 V |

| `+12V BAT` | `+12V` | Why |
| --- | --- | --- |
| 12.0 V (resting, low) | about 9.5-10 V | In dropout: the LM317L needs about 2-2.5 V of headroom. `Q4`'s `Rds(on)` is specified at `VGS` 10 V |
| 14.4 V (absorption) | 11.5 V (12.33 V max) | Regulating: 2.9 V headroom |
| 15.5 V (equalise) | 11.5 V (12.33 V max) | Regulating. `U25` dissipates (15.5 − 11.5) V × about 7 mA ≈ 30 mW |

So `+12V` is at or below 12.33 V in every bank state, inside the MCP1407's 4.5-18 V supply range. `R51` carries 1.25 V / 240 Ω ≈ 5.2 mA (4.95 mA worst case), at or above the LM317L's minimum load (1.72, 2.5 or 5 mA maximum by die, SLCS144G §5.6) once `U23`'s quiescent current is added, so `U25` regulates with `U23` idle. `C41`/`C42` supply the MCP1407's gate-charge peaks; `U25` supplies only the average. Input-to-output differential is the LM317L's limit (35-45 V by die), so behind `D22` it has more than 15 V of margin.

**Gate clamp.** `D21` is a BZT52C15 (Diodes Inc. `BZT52C15-7-F`): `VZ` 13.8-15.6 V at 5 mA, `ZZT` 30 Ω, `IR` 0.1 µA at 10.5 V (datasheet DS18004). Its lowest knee, 13.8 V, is 1.5 V above the highest rail, so it does not conduct in normal drive. For a transient at 50 mA it clamps near 15.6 + 0.045 × 30 ≈ 17 V, below `Q4`'s 20 V `VGS` limit; it is not rated to carry that continuously (500 mW). The P6SMB16CA it replaces had a 13.6 V standoff (below a 14.4 V unregulated rail) and a 23-26 V clamp at `Ipp` (above 20 V), the two faults #298 records.

Not done here: the load-dump energy check for `D22`/`F4` against the vessel's worst case stays with #239, and the EE sign-off with #298.

## 6. Failure table

Required by #272. This table is honest about the owner's always-on choice: several rows now end with the field **on**. Off is the operator's field switch and the controller power switch, not this sheet.

| Failure | Effect | Ends with field… | How |
| --- | --- | --- | --- |
| Opto `U16` output shorted (collector-emitter) | `R32`/`R50` pull `U23`'s input to `+12V BAT` | **ON** | No enable in front of `U23`. Operator switch |
| Opto `U16` LED open | No drive to `U23` | OFF | No PWM |
| ESP32 GPIO38 stuck high | PWM line held high through `R29` | **ON** | Field follows PWM |
| ESP32 dead | No PWM | OFF | `R32` holds `U23`'s input low |
| ESP32 hung, PWM parked high | Line stays high | **ON** | That is the emergency-charge case |
| Daughter unplugged | `J1` carries the only PWM | OFF | No LED drive |
| `U23` stuck high at its output | Driver output held at `+12V` | **ON** | `R40` cannot win against a driven output. Operator switch |
| Gate rail lost (`F4` tripped, `U25` open) | `U23` unpowered | OFF | `R40` pulls `PWM_GATE` low |
| `U25` shorted in to out | `+12V` follows the battery, up to 15.5 V | Follows PWM, then likely OFF | Inside the MCP1407's 18 V supply range, but above `D21`'s 13.8 V knee: with the gate high, `D21` carries about 50 mA × 15 V ≈ 0.8 W against its 500 mW rating and is likely to fail short, which holds `PWM_GATE` at `GND` |

## 7. Net completeness

**No net on this sheet has a single member.** Exported from the committed schematic:

| Net | Members | Notes |
| --- | --- | --- |
| `ENBL` | `R22.1`, `U13.1` | From the ENBL terminal into the LED series resistor |
| `D12_K` | `D12.2`, `R22.2`, `U14.1` | The opto's LED sits behind `R22`, with `D12` clamping the field side |
| `ENBL_OPTO_OUT` | `R23.1`, `R26.1`, `U14.3` | Opto emitter to the GPIO series resistor |
| `ENBL_GPIO` | `J1.11`, `R23.2` | Reaches the ESP32 on GPIO8 |
| `RPM` | `C39.1`, `U13.2` | From the RPM terminal into the coupling capacitor |
| `RPM_GPIO` | `J1.10`, `R49.2` | Reaches the ESP32 on GPIO4 |
| `RPM_SENSE` | `J1.12`, `R49.1`, `U22.4` | Schmitt RPM to GPIO7. Gate monitor not fitted |
| `VIN_GATE` | `C45.1`, `D22.1`, `F4.2`, `U25.3` | Fused, clamped battery into the gate-rail regulator (§5a) |
| `VREG_ADJ` | `R51.2`, `R52.1`, `U25.1` | Sets `+12V` |

`U13` (the 3-way terminal), `R22`, `D12`, `R23` and `R49` are on this sheet, so the ENBL and RPM chains carry the same pin members as `MarineBoard/v1.9/MarineBoard.kicad_sch`. `U13.3`, the third terminal position, is a deliberate no-connect: the ENBL input is opto-isolated, so the 12 V wetting common is not used here.

The board is powered through the connector: `J1.1` on `+3.3V`, `J1.3`/`4`/`7`/`20` on `GND`. `J1.8` is a no-connect (§5).

## 8. Connector (J1)

Per [`daughter-interface.md`](../daughter-interface.md) §2. Pins that reach a net on this sheet:

| J1 pin | Net | Use |
| --- | --- | --- |
| 1 | `+3.3V` | Logic supply |
| 3, 4, 7, 20 | `GND` | Return |
| 8 | (no-connect) | `DAUGHTER_EN` is not used on this board (§5) |
| 9 | `PWM1_GPIO` | Drives `R29`, the PWM opto's LED |
| 10 | `RPM_GPIO` | `R49` to the ESP32 on GPIO4 |
| 11 | `ENBL_GPIO` | `R23` to the ESP32 on GPIO8 |
| 12 | `RPM_SENSE` | `R49`/`U22.4`, Schmitt RPM on GPIO7 |

`GPIO38`, `GPIO4` and `GPIO8` are the pin numbers `marine_alternator.yaml` uses, and the connector preserves those **numbers** on the header, so the firmware's pin assignments stay valid.

`GPIO7` (J1.12) is not the #238 field gate monitor the v1.9 notes proposed; it carries `RPM_SENSE` from the Schmitt output. The field gate monitor is not fitted.

**`SDA` (5) and `SCL` (6)** go to `U24` 24AA02T-I/OT (0x50). `JP1` (bridged) holds WP at `+3.3V`; `C43` 100 nF decouples VCC. No local pull-ups (#282).

`+5V` (2) is also a no-connect: nothing here runs from 5 V.

### Terminal placement (#305, placed #308)

`J1`, `LP1`, `H1`-`H4` and the two terminals below are fixed; the other parts are placed around them (#318, *Component placement*). This board brings the most wires to the box wall, so its terminals set the panel layout. A daughter's THT leads reach about 3.5 mm below it, and it sits 11 mm above the motherboard, so each terminal must sit over motherboard parts lower than about 6.5 mm (`Technical Specs.md` § *Enclosure*, *Daughter terminal zones*):

| Part | Position (PCB file) | Why |
| --- | --- | --- |
| `CN2` field (MKDSN 1,5/2-5,08) | (167.9, 98.4), rotation 0, courtyard x 162.8–173.0 ending 0.2 mm inside the south edge; wire entry south | Between motherboard `U5` (4.0 mm clear) and `U4` (7.8 mm clear); the motherboard models below it are under 4 mm, but `D50` (SM8S18CA, DO-218AB, no model) is there too, so check it against 6.5 mm. The same centre fits a 3-way MKDSN if #278 takes that option. The south-wall LP20 (`GND`/`+12V`/`PWM`, x 160.9) ends about 10 mm short of the board edge, which is the wiring room; its `+12V` also feeds `U5.1` |
| `U13` RPM/ENBL (DB125 3-way) | (145.05, 59.0), rotation 90 like motherboard `U13`; wire entry west | Between motherboard `U13` and `U7` (courtyards 0.7 and 0.6 mm clear), over `J2` USB-C (3 mm). Faces the west-wall `TMP/RPM/ENBL` socket, which also serves motherboard `U13` |

### Component placement (#318)

Every part is placed for routing; the owner routes. Blocks run in signal order from terminal to `J1`:

- **Field stage**, centre column: `U23` driver (with `C33`/`C41`/`C42` at its `+12V` pins) → `Q4` → `D8` → `F3` → `CN2`, so the field-current loop stays short in the south-centre. Snubber `R31`/`C36` beside `Q4` drain. `F3` (XF-506P) is the only through-hole part besides the terminals: its leads (x 173.05, y 80.2–91.9) sit over motherboard `L5` (CDRH104R, 4.0 mm), inside the 6.5 mm rule, about 1 mm west of the `F2` fuse-clip courtyard.
- **Gate rail** (§5a), south-west, fed from `CN2.1`: `F4`, `D22`, `C45`, `U25`, `R51`/`R52`. Its `+12V` output runs north to `U23`, whose `C33`/`C41`/`C42` carry the gate-charge peaks.
- **ENBL**, west beside `U13`: `R22`, `D12`, `U14`, `R26`, `R23`.
- **RPM**, north-west: `C39`, `R16`, `R46`/`D20`, `R47` → `U21` (`C44`) → `R48` → `U22` (`C40`), then `R49` beside `J1`.
- **PWM input**: `U16` opto, `R29`, `R32`, `R50` between `J1` and `U23`.
- **ID EEPROM** `U24` with `C43` at pin 4 and `JP1`, in the north-east corner above `J1`.

Ratsnest of the non-plane nets (minimum spanning tree, mm): 345.2 before, 351.5 after. The PWM and Schmitt runs shrank (`PWM_OPTO_OUT` 37 → 7, `PWM_GATE` 20 → 14, `RPM_SCHM_IN` 17 → 11). The runs toward `J1` grew (`RPM_SENSE` 8 → 32, because `R49` sits by `J1`), and so did the `+12V`/`+12V BAT` feeds, because the field stage now holds the middle of the board.

## 9. Hard ceilings

**Unchanged and not this board's business.** 250 A / 14.4 V / 125 °C are enforced in firmware (`homeassistant/esphome/packages/marine_alternator.yaml`). No component here can raise them; the board only fails to deliver field, or delivers what the ESP32 asks for.

## 10. ERC

`kicad-cli sch erc --severity-all` reports **0 errors, 25 warnings**, both classes baselined in `scripts/verify.sh` for this project only (#285). The off-grid ends went in the owner's 2026-12-15 clean-up (#303):

| Tag | Count | Why |
| --- | --- | --- |
| `lib_symbol_issues` | 21 | The v1.9 cache symbols carry no `Library:` prefix. Prefixing them makes KiCad 10 refuse the file |
| `pin_to_pin` | 4 | Unspecified vs Passive on the lifted v1.9 pins (`U13`, `D12`) |

## 11. Verification

From `kicad-cli sch export netlist` on this schematic:

- 48 components: 42 circuit parts (the #285 bypass caps `C40`-`C42`, `C44` at `U21`, and the #304 gate rail `F4`, `D22`, `C45`, `U25`, `R51`, `R52` among them) plus `H1`-`H4`, `LP1` and `JP1`. No duplicate references, **no single-pin nets**. `Q5`/`Q6`/`Q7`/`R42`/`R43` are gone, and the v1.9 SCL pullup `R20` is dropped (its SCL side is a no-connect on this sheet).
- Rails: `+12V` = `C33.2`, `C41.1`, `C42.1`, `R51.1`, `U23.1`, `U23.8`, `U25.2` (source: `U25` VO). `U23` is powered whenever `CN2.1` has battery.
- `PWM_DRV_IN` = `R50.1`, `U23.2`. `PWM_GATE` = `D21.1` (cathode), `Q4.1`, `R40.1`, `U23.6`, `U23.7`.
- Connector: `J1.1` `+3.3V`, `J1.3`/`4`/`7`/`20` `GND`. `J1.8` is a no-connect. Footprint `Connector_IDC:IDC-Header_2x10_P2.54mm_Horizontal`, the contract §1 part (#285, #303).
- `U23.3` is a no-connect, as on v1.9.
- ERC: 0 errors, 25 warnings, at the verify.sh baseline (§10).

## 12. Open items

| Item | State |
| --- | --- |
| `DAUGHTER_EN` field-off gate | **Not fitted**, owner decision: emergency charge. Off is the field and power switches |
| `J1.1` `+3V3` and `J1` `GND` wired | **Fitted** |
| ENBL and RPM chains on this sheet (§7) | **Fitted** |
| `R22` rating on the ENBL LED at 12 V (#230) | **Fitted: 2.2 kΩ 0805.** v1.9 keeps the external-resistor action |
| `CN2`/`F3` current margin at 65 °C (§3) | Connector 13.5 A at 65 °C, above `F3` 10 A (`Technical Specs.md` *Connector current ratings*); field-current measurement still on #272 §4 |
| `U16` collector fuse (#238) | Open, #238 |
| Q4/D8 thermal with real field current (§4) | Needs the measured rotor field current |
| Gate-drive rail and gate clamp (§5a) | **Drawn (#304).** EE sign-off on #298; `D22`/`F4` load-dump energy on #239 |
| EE review and owner sign-off | **required before any OTA to a production board** |
