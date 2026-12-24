# v1.9 board — test-rig actions and accepted risks

Rule: [`AGENTS.md`](../AGENTS.md) rule 18. Read this before powering or wiring a v1.9 board.

**Authority:** this is the active v1.9 document. Board identity and manufacturing record: [`v1.9/README.md`](v1.9/README.md). Current design (v2.0, no board): [`v2.0/Technical Specs.md`](v2.0/Technical%20Specs.md). Corrections in the current spec's [§ Design decisions since v1.9](v2.0/Technical%20Specs.md#design-decisions-since-v19) are **not fitted on v1.9**.

## Which boards this covers

The five boards from PCBWay order **`W831004AS1P18`** are the **post-#183 v1.9 build**; the silk reads **v1.9**. The archived v1.9 production gerbers are byte-identical in copper to the v1.10 design that seeded `v2.0/motherboard/` (`dfd3adb8…`); no v1.10 or v2.0 board exists. The v1.9 archive BOM already has the 50 V caps, polymer C20, D17/D21, and no C10/C21/C22/C23/R13.

Therefore **do not perform the old v1.00/#183 reworks**:

- Do **not** lift U3 pin 5 (ENA is already floating).
- Do **not** bridge C10; it is already removed and INA226 VBUS is tied to Vin+.
- Do **not** replace C11/C12/C14/C19/C42/C33; they are 50 V parts.
- Do **not** change the C20/buck network; the add-on network is already absent.
- Do **not** move U23 VDD; it is already on protected `+12V`.
- Do **not** add D17/D21, move CAN, or add TP1–TP6; they are fitted.

These boards are alternator-controller test units. The field-fail-on risk (#238) is **accepted** because the operator has a hard controller-power breaker and a hard field switch. No watchdog or fail-off rework is required or present.

## Do before the first 12 V / field connection

| Action | Why / limit |
| --- | --- |
| **Fuse the 12 V feed externally; fit a load-dump TVS across +12 V at CN1** — SM8S18CAHE3 / SM8S18CA class, bidirectional, short leads to battery negative. | D6 (SMBJ18A) is after F1/D14; CN1, CN2, D8, C42 and U16 see the surge first (#239). The TVS is a pulse clamp, not a regulator; it does not fix U23's 20 V or Q2/Q3's 25 V ratings. |
| **No reverse polarity.** Use a keyed connector and check polarity before every connection. | CN1 is upstream of D14; a reversed battery puts −12 V on CN2, D8, C42 and U16. The bidirectional TVS does not conduct at −12 V. |
| **Keep total CN1 + CN2 load below 10 A**, and thermal-check the connector after a loaded run. Add an external load-side fuse sized to the field coil and cable. | CN1/CN2 and F3 are at their thermal margin (#245). The field path is ~10 A continuous; if the alternator field is near that, the board is the wrong switch. |
| **ENBL: drive it from 3.3 V, or add an external 1.5–2.2 kΩ series resistor** in the field-side ENBL line. Never apply raw 12 V through the on-board 1 kΩ R22. | R22 is a 0402 running at 2–3× its power rating at 12 V (#230). A 2.2 kΩ external resistor drops it to ~3.4 mA / ~12 mW in R22; the PC817 still switches. |
| **Do not disconnect the battery/charge path while the field is energized.** If the hard field switch or controller breaker can open under field current, fit a freewheel diode across the field coil (cathode to +12 V) and use a DC-rated switch. | The on-board D8 only clamps while it remains connected. Opening the field path or the battery under excitation is a load-dump event and can take out the switch, D8, U23 or Q4. |
| **First power from a current-limited bench supply, no field, no loops, no relay load.** Verify 3.3 V and 5 V rails under a light load, then connect sensors. | The TPS5430 has no battery UVLO (#240); its own UVLO is only 5.3–5.5 V. Keep the bank above 9 V and set the BMS cutoff. The buck compensation is the correct internal-comp design, but still validate the rail (#243). |
| **Use a protected/current-limited USB source and avoid hot-plugging. Never feed USB from a supply set above 5.5 V.** | No VBUS ESD clamp, inrush limit or overvoltage protection (#242; v2.0 adds D22 and the U54 eFuse). Above about 6.3 V on VBUS the SY8089 (6 V absolute maximum) fails. USB is data/flash only; 12 V is required for field, relay and loops. |
| **No 12 V hot plug from a battery or a live supply, at any voltage, until a capture at that bus voltage shows `+12V` at or below 20 V.** Bring 12 V up on a current-limited bench supply already wired to CN1, turning its voltage up from zero. Capture on one board only: field, relay and loops off, switch a charged 12 V battery onto CN1 and scope `+12V` at TP2. That capture may itself put more than 20 V on that board's U23. A pass covers hot plugs at that bus voltage only, because the peak rises with it: close the feed with no charger or alternator running, or repeat the capture with the battery on charge. If it fails, every battery connection needs a pre-charge: with the field switch open, the relay off and the loops disconnected, bridge the open breaker with a 10 Ω 5 W resistor for a second, then close the breaker and remove the resistor. | The 12 V input filter is barely damped: C15 (47 µF 25 V) keeps about 6 µF at 12 V, and R11 is 0.2 Ω against an optimum near 2.9 Ω (#314). A model of the hot plug puts 21–36 V on `VIN_BUCK` and `+12V` at a 12.8 V bus and 24–44 V at 14.4 V, so even a bank at rest exceeds 20 V. The spread is how far L2 saturates; the low figure borrows the v2.0 L2's curve, since the repo has none for the FC-DR1207-220MT. `+12V` feeds U23 MCP1407 VDD (20 V absolute maximum), the relay coil and the loop terminals U5/U6; the TPS5430's VIN maximum is 40 V. With 10 Ω in the feed the same model shows no overshoot, and closing the breaker afterwards at a 0.3 A board load peaks below 18 V at a 15.5 V bus. Model only: no v1.9 board has been measured. |

## Only if you wire these in the test

| Circuit | Action |
| --- | --- |
| **4–20 mA level loops (LVL1/LVL2)** | Per loop: **50–100 mA PPTC/fuse**, series Schottky, and **SMBJ15A** at the connector. Verify polarity every time. Reverse 12 V destroys the INA226; a short puts ~7.4 W in R35 and F1 never clears (#237/#250). For alternator-only tests, leave both loops disconnected. |
| **Relay output** | External **5 A fuse** and an RC snubber at the load; keep the load under 5 A (#241). |
| **CN3 / CN4 / U9 3.3 V outlets** | Inline **100–500 mA fuse/PPTC** per used run (#246). CN4 has no series resistor, ESD clamp or pull; 3.3 V logic only, short in-enclosure cable, never off-board. |
| **Battery shunt (U2 INA226)** | VBUS is tied to IN+ behind R7, so the VBUS input current (about 15 µA) drops across R7 and the raw current reads about 0.82 A low. Firmware now adds `Vbus × 10 / 830e3 / 187.5e-6` on `alt_i`, `house_i` (levels) and bench `u2_i` (#296). v2.0 ties VBUS to SH+ so that term is zero there. |
| **CAN / NMEA 2000** | Shield bonded at one end only; JP1 termination only if this node is a bus end (#244). **C26/C29 are 47 nF from CANH/CANL to GND** (about 500 times the usual 100 pF; 23.5 nF across the pair rounds the recessive edge, τ ≈ 1.4 µs on a 60 Ω bus). Before the board joins the boat backbone, remove C26 and C29 (two 0402 parts), or keep it off the backbone; scope the CANH/CANL edges on the bench first. Never make it a backbone end until checked (#294). |
| **RPM input** | Use only a **phase-lead tap** through the on-board C39/R16 front end; do not improvise a tap on a raw winding outside that design basis. Bench-verify clean pulses idle→max RPM (#26). |
| **Qwiic / I²C (CN3)** | D11/D13 are ESD5Z3.3T1G (105 pF each) with 10 kΩ pull-ups R20/R25, so the bus already sits near the 1 µs Standard-mode rise-time limit before any cable. Keep Qwiic runs short, at most one or two devices. If reads fail, add 4.7 kΩ pull-ups at the CN3 end (or use a Qwiic module that carries its own) or drop the bus to 50 kHz in firmware (#285). |
| **Recovery** | There are no UART0 test pads (#247). Keep USB-C recovery and a known-good image. |
| **Cold start (EN / IO0)** | C34 is 0.1 µF on EN (τ 1 ms; Espressif asks for 1 µF with R27 10 kΩ) and C35 0.1 µF on IO0 rises on a similar RC, so a slow 3.3 V ramp can land in download mode or boot-loop. Symptom: no Wi-Fi after a cold power-up, USB shows the ROM bootloader. Rework: stack 1 µF on C34 and lift C35. Mitigation: check the board is running after every cold start; a second reset recovers it (#295). |

## Exposures vs v2.0 corrections

A v2.0 correction is not present on v1.9. Use this matrix to separate what the physical board has from what v2.0 fixes.

| Exposure | v1.9 action | v2.0 correction |
|---|---|---|
| **#238 field drive can fail on** | Accepted by the operator: hard controller-power breaker + hard field switch | #238 watchdog/ENBL **not fitted on v1.9** |
| **#239 load dump reaches CN1/CN2/U16** | External TVS at CN1; no battery disconnect under field; no deliberate load dump | #239 inlet clamp **not fitted on v1.9** |
| **#230 ENBL R22 dissipation** | External 1.5–2.2 kΩ series resistor; never raw 12 V through R22 | v2.0 daughter has `R22` 2.2 kΩ 0805 (#230). v1.9 boards still need the external resistor |
| **#237 4–20 mA loops** | Leave disconnected for alternator-only tests; if wired, external PPTC + Schottky + SMBJ15A per loop | #237 loop protection **not fitted on v1.9** |
| **#240 no battery UVLO** | BMS/battery cutoff; keep the bank above 9 V | Same on v2.0: ENA floats there too (#299); no change needed on v1.9 |
| **#306 field snubber C36/R31** | C36 is a 16 V 0402 (`CL05B104KO5NNNC`) on a node at about 15 V; R31 is 0.125 W 0805 (`0805W8F1000T5E`) dissipating about 0.09 W at 14.4 V and 4 kHz, inside its rating up to about 85 °C. Keep the board inside its 65 °C ambient. Optional rework when a board is on the bench: C36 → `CL05B104KB5NNNC` (50 V), R31 → `ERJ-P06F1000V` (0.5 W), same pads | v2.0 alternator daughter has both (#306) |
| **#245 CN1/CN2 thermal margin** | Total CN1 + CN2 load below 10 A; external load-side fuse; thermal-check after a loaded run | Connectors rated (DB125 10 A, MKDSN 13.5 A at 65 °C; UL/CSA 10 A) per `Technical Specs.md`; field-current measurement on #272 §4 |
| **#314 12 V input filter rings on a hot plug** | No battery or live-supply hot plug until one board's capture at that bus voltage shows `+12V` ≤ 20 V; until then turn a current-limited supply on CN1 up from zero, and pre-charge through 10 Ω if the capture fails | v2.0 C15 22 µF 50 V 1210 with R11 1.8 Ω (#314) **not fitted on v1.9** |

The detailed rows below are the operative v1.9 instructions. v2.0 changes and their rationale are in the current spec's [§ Design decisions since v1.9](v2.0/Technical%20Specs.md#design-decisions-since-v19).

## Accepted residual risks

| Risk | Mitigation |
| --- | --- |
| **#238 field drive can fail on** (shorted U16/U23/Q4 or hung firmware) | Accepted by the operator: hard controller-power breaker plus hard field switch. The board itself has no watchdog, gate monitor or hardware fail-off. Do not rely on firmware to clear it. |
| **#239 U23 MCP1407 (20 V abs max) and Q2/Q3 (25 V VCEO)** | External TVS limits exposure; it does not change the ratings. No 24 V systems, no battery disconnect under field, no deliberate load-dump test. |
| **#240 no TPS5430 battery UVLO** | BMS/battery cutoff; keep the bank above 9 V. The buck runs down to its own 5.3-5.5 V UVLO, which keeps the board alive through cranking (#299). |
| **#243 3.3 V buck passives** | Correct v1.9 network is fitted; validate the rail under load and temperature before each board enters service. |
| **#247 no UART0 pads** | USB-C recovery; do not change the bootloader in the field. |

Source: `Documentation/findings-report.md`, the 2026-11-20 netlist review, issues #230, #237–#250, and the v1.9 production package.
