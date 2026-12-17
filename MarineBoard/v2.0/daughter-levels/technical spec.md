# Sisu levels daughter board

**Rev 0.2 · 2026-12-12 · issue [#273](https://github.com/Cadburies/SisuAssistant/issues/273)**

The board that carries Sisu's 4–20 mA tank loops. It replaces the loop circuitry on v1.9 `U18`/`U19` and adds the per-loop protection that [#237](https://github.com/Cadburies/SisuAssistant/issues/237) found missing.

Project: [`daughter-levels.kicad_sch`](daughter-levels.kicad_sch). Interface: [`../daughter-interface.md`](../daughter-interface.md).

## 1. What it does

Two 4–20 mA loops, each measured by an INA226 across a 3.9 Ω shunt. The same two addresses as v1.9, so `homeassistant/esphome/waterlevels.yaml` keeps its sensors unchanged.

| Channel | Monitor | I²C | v1.9 part |
| --- | --- | --- | --- |
| LVL1 | U18 | **0x41** (A1 = GND, A0 = 3V3) | U18 |
| LVL2 | U19 | **0x45** (A1 = 3V3, A0 = 3V3) | U19 |

Addresses are set by `A1`/`A0` straps, not by a config file. They sit inside the contract's `0x41`–`0x4F` daughter range ([`../daughter-interface.md`](../daughter-interface.md) §8).

## 2. Channel circuit

One channel, left to right:

The chain below is the netlist, not an intention: `LVL1` → `LVL1_PROT` → `LVL1_FILT` → `LVL1_SENSE`. `L9`/`L10` are **not** in the loop; they feed `VS` from `+3V3` as the sense amplifier's supply filter.

```text
LVL1 terminal (U5.2)
  │
  ├─ F5   100 mA PPTC, 1206                        #237 short protection   → LVL1_PROT
  ├─ D25  SMBJ18A TVS, cathode on LVL1_PROT,       #237 transient clamp
  │       anode on GND
  ├─ D23  SS14 Schottky, anode on LVL1_PROT,       #237 reverse protection → LVL1_FILT
  │       cathode on LVL1_FILT (pin 1 = K)
  ├─ R35  10 Ω 0805                                inrush limit
  │
  └─ R38  3.9 Ω 0805 shunt                         → LVL1_SENSE
          ├─ U18 Vin+ (10)                          the INA226 measures across it
          ├─ U18 Vin- (9)
          ├─ R35.2                                  one end of the loop
          ├─ D18  ESD5Z3.3 to GND                   clamps the shunt node
          └─ C38  0.1 µF to GND                     loop filter

+3V3 ── L9 BLM21PG331 ── C31 0.1 µF ── U18 VS (6)   sense-amplifier supply filter
+3V3 ── L10 BLM21PG331 ── C32 0.1 µF ── U19 VS (6)  same for LVL2
```

Loop current flows from `LVLx_PROT` to `LVLx_FILT`, so the SS14 conducts in normal use and blocks a reversed loop. The TVS is reverse-biased in normal use (18 V standoff) and only conducts near its 20 V breakdown (#293). The loop nets `LVLx`, `LVLx_PROT`, `LVLx_FILT` and `LVLx_SENSE` are in net class `LOOP_15V_1A`, sized for the fault current that flows until `F5`/`F6` trip behind `F7`.

`D18`/`D19` keep their v1.9 position on the shunt node, as the v1.9 netlist has them.

## 3. Why the protection exists (#237)

The v1.9 loops had no current limit and no reverse protection. A shorted or reverse-wired loop drew about **0.86 A** through `R35`'s 10 Ω 0805 — roughly **7.4 W** in a part rated far below that — and `F1` at 2 A never cleared. `D18`/`D19` conducted under the same fault.

At 20 mA the loop current is 200 mA²·10 Ω = **40 mW** in R35 and 780 µW in the shunt, so normal operation is well inside every part's rating.

| Fault | Before | Now |
| --- | --- | --- |
| Loop shorted to GND | 0.86 A, 7.4 W in R35, F1 never clears | F5 trips at ~100 mA; R35 sees ≤ 0.1 W |
| Loop wired in reverse | D18 conducts, 0.86 A | D23 blocks; F5 never trips |
| Transient on the field wiring | D18 clamps at 3.3 V only | D25 (18 V standoff) breaks down near 20 V before D18 or U18 see it |

**The PPTC is the fitted part.** `Device:Polyfuse` with a 1206 land, 100 mA hold. A 250 mA MINI blade was considered and rejected: the `XF-506P` holder already on the board is a blade fuse holder, not a resettable device, and a one-time fuse that must be physically replaced is the wrong choice inside an enclosure for a sensor loop.

## 4. INA226 range

The part's full scale is ±81.92 mV across the shunt.

- 4 mA → 15.6 mV, 20 mA → 78 mV. Both inside range, with 20 mA at 95 % of full scale.
- Resolution at the default 1.25 mV LSB: about 0.32 mA, roughly 0.02 mA of loop current per count after the 3.9 Ω.
- Sensor compliance: the loop loses 3.9 Ω × 20 mA = 78 mV in the shunt, 0.2 V in `R35`, and about 0.7 V across `D27` and `D23` together. A transmitter that needs 12 V at its terminals has no headroom on a resting 12.4 V battery. **Confirm per transmitter before layout.**
- **The 12 V feed is the daughter's own inlet, not the connector.** [`daughter-interface.md`](../daughter-interface.md) §4 puts 12 V *off* the ribbon, so a board that runs a load brings its own fused terminal: `CN5` (2-way 3.5 mm) → `F7` (1 A) → `VIN_F` → `D27` SS14 reverse block → `+12V`, clamped by `D28` SMBJ18A to `GND`; `+12V` feeds `U5.1`, `U6.2`, `U18.8` and `U19.8`. A reversed `CN5` leaves `D27` blocking, so the INA226 `VBUS` pins never see a negative voltage (#293). Without it `+12V` had four pins and no source. `CN5.2` returns on `GND`, which meets the motherboard only at the connector's GND pins.

## 5. Safe state

The daughter has **inputs only**. `DAUGHTER_EN` low changes nothing: no output, no relay, no pump. A tripped watchdog on the motherboard therefore cannot move water.

The one consequence to state plainly: with `DAUGHTER_EN` low the tank reading stops updating. Firmware must treat a stale level as *unknown*, never as *full* or *empty* — a stale-full reading would stop a fill that should continue.

## 6. Failure table

| Failure | Result | Why it is safe |
| --- | --- | --- |
| Dead ESP | No I²C traffic; the INA226 keep their last conversion | Inputs only; no output is gated by this board |
| Hung ESP | Same | Same |
| Daughter unplugged | The motherboard loses 0x41 and 0x45 | Firmware sees the sensors vanish and must alarm, not assume a level |
| I²C stuck (SDA held low) | No readings from either channel; the shared bus also loses the motherboard INA226 at 0x40 | The bus is one wire; pulling it low takes the whole bus down. The motherboard's pull-ups and ESD are per [`../daughter-interface.md`](../daughter-interface.md) §5 |
| Loop shorted | F5 trips | §3 |
| Loop reversed | D23 blocks | §3 |
| Sensor open circuit | 0 mA, INA226 reads ~0 | Reads as an empty/absent loop, not full |

## 7. Fitted options and open items

| Item | State |
| --- | --- |
| Up to four channels | The project carries two, matching v1.9. Two more INA226 at 0x42/0x43 would need their own shunts and terminals, and [daughter-interface.md](../daughter-interface.md) §8 leaves the range reserved for them |
| Resistive-sender front end (240–33 Ω, 0–190 Ω) | **Not fitted.** Which senders Sisu has is a vessel survey item; a resistive sender needs a different front end, not a jumper |
| Fuel sender type and range | **Survey item, open** |

## 8. The connector (J1)

J1 is the ribbon mate to the motherboard header ([`daughter-interface.md`](../daughter-interface.md) §1-2). The pins this board connects:

| J1 pin | Net | Why |
| --- | --- | --- |
| 1 | `+3V3` | Logic supply for the INA226s |
| 3, 4, 7, 20 | `GND` | Return, including between the I²C pair and the control lines |
| 5 | `SDA` | The bus the two INA226s and `U20` 24AA02T-I/OT (0x50) answer on |
| 6 | `SCL` | Same bus. `JP1` holds EEPROM WP at `+3V3`; `C39` 100 nF on VCC. No local pull-ups (#282) |

Everything else on J1 is a deliberate no-connect: this board has no outputs, no 5 V load and no GPIO use. Pin 8 (`DAUGHTER_EN`) is left open because an inputs-only board has nothing for the watchdog to gate. It still must **not** be driven low at the daughter: the pin is unused, so the gate is dormant rather than disabled.

### Terminal placement (#311)

The board stacks 11 mm over the motherboard and its THT leads reach about 3.5 mm below it, so the terminals sit only over motherboard parts lower than about 6.5 mm (`Technical Specs.md` § *Enclosure*, *Daughter terminal zones*). Positions are PCB-file coordinates:

| Part | Position | Why |
| --- | --- | --- |
| `U6` LVL2 (`LVL2`, `+12V`) | (144.65, 83.5), rotation −90; wire entry west (#317) | West edge below motherboard `U7` (4.4 mm clear), facing the west-wall `LVL2/+12V/LVL1` socket (y 90.7) |
| `U5` LVL1 (`+12V`, `LVL1`) | (144.65, 91.5), rotation −90; wire entry west (#317) | Same zone, 1 mm south of `U6`, clear of the `H4` standoff. Same socket |
| `CN5` 12 V inlet | (163.6, 100.9), rotation 0; wire entry south (#317) | South edge east of motherboard `U5` (1.3 mm clear), over `D50` (DO-218AB, typical outlines about 5.2 mm, so check it against the 6.5 mm limit). Short run to the south-wall LP20 `+12V`/`GND` |

### Component placement (#318)

Each loop channel runs west to east from its terminal, LVL1 in the south row and LVL2 in the north row: `F5`/`F6` PTC → `D25`/`D26` TVS → `D23`/`D24` → `R35`/`R36` → shunt `R38`/`R39` with `D18`/`D19` and `C38`/`C37` → `U18`/`U19` (INA226) `IN+`. Each INA226's `VS` is fed through its ferrite (`L9`/`L10`) with `C31`/`C32` at the pin. The 12 V inlet (`F7`, `D27`, `D28`) sits between the two rows, on the way from `CN5` to the INA226 `VBUS` pins. The ID EEPROM `U20`, `C39` and `JP1` sit by `J1`. Ratsnest of the non-plane nets (minimum spanning tree, mm): 512.2 before, 224.3 after.

`SDA`/`SCL` are the contract names. v1.9 called the same nets `S_GPIO+`/`S_GPIO-`, and the INA226s were lifted with those names, which left the connector and the sensors on two separate buses. The board uses the contract names throughout.

## 9. ERC

`kicad-cli sch erc --severity-all` reports **0 errors, 15 warnings**:

| Tag | Count | Why |
| --- | --- | --- |
| `lib_symbol_issues` | 13 | The v1.9 cache symbols carry no `Library:` prefix. Prefixing them makes KiCad 10 refuse the file |
| `lib_symbol_mismatch` | 2 | `INA226` differs from the copy in the `Sensor_Energy` library |

Both are library hygiene, not connectivity. `scripts/verify.sh` baselines exactly these two tags for this project and leaves every other board at 0 errors / 0 warnings.

## 10. Verification

- The loop chain matches the v1.9 netlist part for part; `R35`/`R36` now sit behind the protection, so `U5.2`/`U6.1` reach the shunt through `F5`/`D23` rather than directly.
- J1 shares `SDA`/`SCL` with both INA226s and carries `+3V3` and `GND` in the exported netlist.
- `+12V` reaches the loops only through the board's own inlet (`CN5.1` -> `F7` -> `VIN_F` -> `D27` -> `+12V`, clamped by `D28`), so the net has a source and no connector pin.
- Both INA226 addresses checked against `homeassistant/esphome/waterlevels.yaml` lines 85 and 120.
