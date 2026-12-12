# Sisu alternator daughter board

**Rev 0.1 · 2026-12-12 · issue [#272](https://github.com/Cadburies/SisuAssistant/issues/272)**

The board that drives one alternator's field. It carries the field PWM driver, the RPM input and the ENBL opto that v1.9 had on the shared Marine Board. **Safety-critical**: a fault here can leave an alternator at full field.

The circuit is the reviewed v1.9 one, lifted rather than redesigned. The schematic was generated from `MarineBoard/v1.9/MarineBoard.kicad_sch` and its netlist, so it is not a redrawing by eye.

**Status at Rev 0.1: the circuit is placed and ERC-clean, but it is not ready to fabricate.** Three pins are unconnected (§7) and `DAUGHTER_EN` is not fitted (§5). Both are open work under this issue, not settled design.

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

**But `C39.1` (`RPM`) reaches nothing** (§7), so as drawn no field pulse ever arrives: the whole chain after `C39` is idle. The input tap that fed this on v1.9 is not on this sheet.

## 3. Field side: #238, #245, #230

Issue 272 asks for these three to be resolved *on this board* and named in the spec. What each actually needs, and where it stands:

| Issue | What it asks for | On this board |
| --- | --- | --- |
| [#238](https://github.com/Cadburies/SisuAssistant/issues/238) | Fail-off enable; `U16` collector behind a fuse; gate-source TVS | **Not fitted.** `U16.4` is on `+12V BAT` with no fuse, and there is no gate-source TVS across `Q4.1`/`Q4.3`. The enable does not exist (§5) |
| [#245](https://github.com/Cadburies/SisuAssistant/issues/245) | `CN2` connector and `F3` margin at 10 A, derated at 65 °C | **Not verified.** `CN2` is `MKDSN 1,5/2-5,08` and `F3` is 10 A. The terminal's 65 °C derating has not been checked against 10 A |
| [#230](https://github.com/Cadburies/SisuAssistant/issues/230) | `R22` (1 kΩ 0402, ENBL LED series) runs 2–3× its rating on 12 V | **Not resolved.** `R22` is not on this board; the ENBL LED input had `R22` and `D12` on the motherboard. `U14.1` currently reaches nothing (§7) |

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

**Not fitted on this revision.** The interface contract (§3 of [`daughter-interface.md`](../daughter-interface.md)) makes every harmful daughter output gated by `DAUGHTER_EN` in hardware. On an alternator board that gate is the difference between a hung ESP leaving the field at its last duty and the field going off.

Today the only path from the ESP32 to the field is `PWM1_GPIO` → `R29` → `U16` → `U23` → `Q4`. If the ESP hangs with the PWM line high, the field stays on. That is the #238 failure mode and it is still present.

Closing it needs, on this sheet:

1. `DAUGHTER_EN` (J1 pin 8) in series with the gate path, such that low forces `Q4` off regardless of `U23`'s output.
2. A pull-down on that node so an unplugged ribbon reads low.
3. A gate-source TVS across `Q4.1`/`Q4.3`.

## 6. Failure table

Required by #272. The "ends" column is what the circuit does **today**; the parenthetical is the intended behaviour once §5 lands.

| Failure | Effect | Ends with field… |
| --- | --- | --- |
| Opto `U16` output shorted (collector-emitter) | `R32`/`R50` pulled to `+12V BAT`, `U23` input high | **ON** — this is the #238 failure. Must be OFF after §5 |
| Opto `U16` LED open | No drive to `U23` | OFF |
| ESP32 GPIO38 stuck high | PWM line held high through `R29` | **ON** — same fault as above. Must be OFF after §5 |
| ESP32 dead | No PWM; `R32` holds `U23` input low | OFF |
| ESP32 hung, PWM parked high | Line stays high | **ON.** Must be OFF after §5 |
| Daughter unplugged | `J1` carries the only drive | OFF |

Three of six end with the field **on**. That table is the argument for §5, and #272's acceptance box "each ends with the field off" is deliberately left unticked.

## 7. Unconnected pins on this revision

Four nets have a single member, so these pins reach nothing:

| Pin | Net | Consequence |
| --- | --- | --- |
| `U14.1` | `D12_K` | The ENBL opto's LED has no supply. ENBL reads false always |
| `J1.11` | `ENBL_GPIO` | The ESP32 cannot see ENBL |
| `C39.1` | `RPM` | The RPM coupling capacitor has no field-side connection |
| `J1.10` | `RPM_GPIO` | The ESP32 cannot count RPM |

So **ENBL and RPM are not usable on this revision**. The field driver is. Fixing these means bringing `D12`/`R22` (ENBL) and the RPM tap onto this sheet — the parts that lived on the motherboard in v1.9 and were not moved with the rest.

Nor is the board powered: `J1.1` (`+3V3`) and the connector's `GND` pins reach nothing (§8).

## 8. Connector (J1)

Per [`daughter-interface.md`](../daughter-interface.md) §2. Pins that reach a net on this sheet: `GPIO38` (J1.9, to `R29`), `GPIO4` (J1.10), `GPIO8` (J1.11), `GPIO7` (J1.12, to `U22.4`).

**Only two of those go anywhere useful.** `J1.9` drives the opto LED. `J1.12` reaches `U22.4` (`RPM_SENSE`), the Schmitt output side. `J1.10` (`RPM_GPIO`) and `J1.11` (`ENBL_GPIO`) each touch nothing else — they are single-member nets (§7), so the ESP32 sees no RPM and no ENBL.

`GPIO38`, `GPIO4` and `GPIO8` are the pin numbers `marine_alternator.yaml` uses, and the connector preserves those **numbers** on the header. That keeps the firmware's pin assignments syntactically valid; it does not make the inputs work, which §7 covers. `GPIO7` (J1.12) is not the #238 field gate monitor as the v1.9 notes proposed — it carries `RPM_SENSE` into `U22.4` instead, and the gate monitor is not fitted at all.

**The contract's power and I²C pins are not connected on this board.** `J1.1` (`+3V3`), the `GND` pins (3, 4, 7, 20), `SDA` (5), `SCL` (6) and `DAUGHTER_EN` (8) reach nothing. The sheet's `+3.3V` and `GND` nets exist internally but do not touch the connector.

This board has no I²C device — no INA226, no EEPROM — so `SDA`/`SCL` genuinely have nothing to serve, and they can stay open. **`+3V3` and `GND` cannot**: the board has a live 3.3 V net and a 16-pin ground with no path back to the motherboard. As drawn, the ribbon would power nothing and the grounds would reference only each other. Wiring them is part of the same change as §5 and §7.

## 9. Hard ceilings

**Unchanged and not this board's business.** 250 A / 14.4 V / 125 °C are enforced in firmware (`homeassistant/esphome/packages/marine_alternator.yaml`). No component here can raise them; the board only fails to deliver field, or delivers what the ESP32 asks for.

## 10. ERC

`kicad-cli sch erc --severity-all` reports **0 errors, 21 warnings**, both classes baselined in `scripts/verify.sh` for this project only:

| Tag | Count | Why |
| --- | --- | --- |
| `lib_symbol_issues` | 17 | The v1.9 cache symbols carry no `Library:` prefix. Prefixing them makes KiCad 10 refuse the file |
| `isolated_pin_label` | 4 | Off-sheet ports: `RPM`, `D12_K`, `RPM_SENSE`, `PWM1_GPIO` |

`isolated_pin_label` is the ERC view of §7 — it is counting the same defect, so the baseline must not be read as "these are fine".

## 11. Verification

- The 16 alternator net groups match `MarineBoard/v1.9/MarineBoard.kicad_sch` part for part. **That is a comparison of grouped pins, not a claim that the board is complete**: four of those groups are single-pin nets here (§7) because `D12`/`R22` and the RPM field tap stayed on the motherboard.
- Rails separate: `+12V BAT` = `CN2.1`, `D8.2`, `U16.4`; `PWM` = `CN2.2`, `F3.1`; `GND` = 16 pins.
- `U23.3` is a no-connect, as on v1.9.

## 12. Open items

| Item | Owner |
| --- | --- |
| `DAUGHTER_EN` gate, pull-down and TVS (§5) | this issue, #238 |
| ENBL chain `D12`/`R22` onto this sheet (§7) | this issue, #230 |
| RPM field tap (§7) | this issue |
| `J1.1` `+3V3` and `J1` `GND` wired (§8) | this issue |
| `CN2`/`F3` current margin at 65 °C (§3) | #245 |
| Q4/D8 thermal with real field current (§4) | bring-up |
| EE review and owner sign-off | **required before any OTA to a production board** |
