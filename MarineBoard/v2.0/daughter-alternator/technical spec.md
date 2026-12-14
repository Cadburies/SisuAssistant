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

+12V ── U23.1/8 (bypassed by C33 1uF to GND)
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
| [#238](https://github.com/Cadburies/SisuAssistant/issues/238) | Fail-off enable; `U16` collector behind a fuse; gate-source TVS | **Enable not fitted, by owner decision.** The field stays live so the machine can charge if the ESP hangs; off is the operator's field and power switches (§5). `D21` is the gate-source TVS. `U16.4` is still on `+12V BAT` with no fuse |
| [#245](https://github.com/Cadburies/SisuAssistant/issues/245) | `CN2` connector and `F3` margin at 10 A, derated at 65 °C | **Not verified.** `CN2` is `MKDSN 1,5/2-5,08` and `F3` is 10 A. The terminal's 65 °C derating has not been checked against 10 A |
| [#230](https://github.com/Cadburies/SisuAssistant/issues/230) | `R22` (1 kΩ 0402, ENBL LED series) runs 2–3× its rating on 12 V | **Decided: `R22` → 2.2 kΩ 0805** (owner 2026-12-13). At 14.4 V the LED current drops to (14.4 − 1.2)/2.2 k ≈ 6 mA and `R22` dissipates ≈ 79 mW in an 0805 (125 mW) — inside rating, and the PC817 still switches. **Schematic edit pending** (the sheet is mid-placement; the value/footprint change lands when ERC returns to baseline). The five v1.9 boards keep the external-series-resistor action in [`temp-fix-v1.9.md`](../temp-fix-v1.9.md) |

The same 1 kΩ / 0402 shape on **this** board is `R29`, and it is not the same problem: it sits on a 3.3 V GPIO, not 12 V. At `Vf` ≈ 1.2 V the LED current is (3.3 − 1.2) / 1 kΩ = **2.1 mA**, dissipating **4.4 mW** in `R29` — about 7 % of a 0402's 62.5 mW. `R22` failed because 12 V was across it; `R29` never sees 12 V, so it needs no change.

This is the honest position: **none of the three is closed by this revision.** Writing them up as done would put a safety-critical board in front of a fabricator with known open hazards. They close by adding parts to this sheet, which is the next change on this issue.

## 4. Thermal: Q4 and D8 at rated field current

Not measured. What the parts are, and what the calculation must show before layout:

| Part | Package | Rating to check |
| --- | --- | --- |
| `Q4` BUK762R4-60E | TO-263-2 (D2PAK), on-copper | `Rds(on)` ~4 mΩ at Vgs 10 V; conduction loss is I² × Rds(on) at the field current |
| `D8` VS-43CTQ100S | D2PAK, common cathode | `Vf` ~0.5 V per leg at rated current; the freewheel diode carries the field current during PWM off-time |

Both need the winding current and duty cycle from the alternator being driven, and a copper area on the layout before the junction temperature means anything. **This section is a placeholder, not a thermal sign-off.**

The field current is **not** the 250 A hard ceiling. [`ALTERNATOR_LIMITS.md`](../../../homeassistant/docs/ALTERNATOR_LIMITS.md) gives the machine's *output* current (150 A per alt nominal, 250 A hard cut); the rotor field is a different, much smaller quantity that no document in this repo records. It comes from the alternator's own spec sheet or from measuring `CN2` with the engine running, which is a vessel task. Writing a junction temperature before that exists would be invention.

## 5. `DAUGHTER_EN`

**Not used on this board.** The interface contract still carries the pin, and the other daughters still gate on it. This board does not.

The owner wants the alternator able to charge in an emergency if the ESP hangs. There are already switches on the field line and on the controller power; those are the off path. A watchdog that drops `DAUGHTER_EN` would take the field away at the moment charging is most needed.

So:

- `U23` is powered from `+12V` whenever the board is powered. `C33` (1 µF), `C41` (4.7 µF 25 V X7R 0805) and `C42` (100 nF) sit on that rail at the driver: a 1 µF 0402 keeps only about 0.3 µF at 12 V, too little for the MCP1407's 6 A gate-charge peaks (#285). `C40` (100 nF) bypasses `U22`.
- The field follows PWM. A hung ESP that leaves GPIO38 high leaves the field on until the operator opens a switch.
- `J1.8` is a no-connect. There is no pull-down and no high-side switch on this sheet.
- `D21` (P6SMB16CA, bidirectional, SMB) still sits across `Q4.1`/`Q4.3` on `PWM_GATE`. That is a clamp, not an enable.

```text
+12V ──► U23.1/8 ──► U23 ──► PWM_GATE ──► Q4 ──► field
                         │
            C33 1µF, C41 4.7µF, C42 100nF ──► GND
            D21 TVS ──► GND
            R40 10k ──► GND
```

`+12V` has no source on this sheet yet. Owner 2026-12-13 on #272: a separate filtered +12 V inlet, not drawn.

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

**`SDA` (5) and `SCL` (6) are deliberate no-connects.** This board has no I²C device, so the pair has nothing to serve. The contract's `ID EEPROM` row does not apply to a board that needs no identification.

`+5V` (2) is also a no-connect: nothing here runs from 5 V.

## 9. Hard ceilings

**Unchanged and not this board's business.** 250 A / 14.4 V / 125 °C are enforced in firmware (`homeassistant/esphome/packages/marine_alternator.yaml`). No component here can raise them; the board only fails to deliver field, or delivers what the ESP32 asks for.

## 10. ERC

`kicad-cli sch erc --severity-all` reports **0 errors, 43 warnings**, all three classes baselined in `scripts/verify.sh` for this project only (#285):

| Tag | Count | Why |
| --- | --- | --- |
| `lib_symbol_issues` | 21 | The v1.9 cache symbols carry no `Library:` prefix. Prefixing them makes KiCad 10 refuse the file |
| `pin_to_pin` | 4 | Unspecified vs Passive on the lifted v1.9 pins (`U13`, `D12`) |
| `endpoint_off_grid` | 18 | Pins and wires of the lifted v1.9 symbols sit off the 1.27 mm grid; geometry only, the owner's layout pass re-places them (#272 / #274) |

## 11. Verification

From `kicad-cli sch export netlist` on this schematic:

- 38 components (35 plus the #285 bypass caps `C40`-`C42`), no duplicate references, **no single-pin nets**. `Q5`/`Q6`/`Q7`/`R42`/`R43` are gone, and the v1.9 SCL pullup `R20` is dropped (its SCL side is a no-connect on this sheet).
- Rails: `+12V` = `C33.2`, `C41.1`, `C42.1`, `U23.1`, `U23.8`. `U23` is powered whenever the board is.
- `PWM_DRV_IN` = `R50.1`, `U23.2`. `PWM_GATE` = `D21.2`, `Q4.1`, `R40.1`, `U23.6`, `U23.7`.
- Connector: `J1.1` `+3.3V`, `J1.3`/`4`/`7`/`20` `GND`. `J1.8` is a no-connect. Footprint `Connector_IDC:IDC-Header_2x10_P2.54mm_Latch_Horizontal`, the contract §1 part (#285).
- `U23.3` is a no-connect, as on v1.9.
- ERC: 0 errors, 43 warnings, at the verify.sh baseline (§10).

## 12. Open items

| Item | State |
| --- | --- |
| `DAUGHTER_EN` field-off gate | **Not fitted**, owner decision: emergency charge. Off is the field and power switches |
| `J1.1` `+3V3` and `J1` `GND` wired | **Fitted** |
| ENBL and RPM chains on this sheet (§7) | **Fitted** |
| `R22` rating on the ENBL LED at 12 V (#230) | **Decided: 2.2 kΩ 0805**; schematic value/footprint edit pending (sheet mid-placement). v1.9 keeps the external-resistor action |
| `CN2`/`F3` current margin at 65 °C (§3) | Connector rated (MKDSN 17.5 A) per `Technical Specs.md` *Per-net current ratings*; field-current measurement still on #272 §4 |
| `U16` collector fuse (#238) | Open, #238 |
| Q4/D8 thermal with real field current (§4) | Needs the measured rotor field current |
| EE review and owner sign-off | **required before any OTA to a production board** |
