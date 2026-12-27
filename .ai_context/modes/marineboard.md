# Mode: marineboard

Marine Board hardware: KiCad schematic and PCB, BOM, fab package, enclosure, daughter boards, v1.9 temp fixes. Issue labels `marineboard`, `safety-critical`. Firmware for the board is `esphome` mode.

## Rules

- **Revisions.** Five **v1.9** boards are in production, not yet aboard. The current design is **v2.0** (working folder `MarineBoard/v2.0/`: motherboard + daughters, no board yet); v1.9 design archived (`MarineBoard/v1.9/`); v1.00 prototype retired (`MarineBoard/v1.00/`, U3 burnt, #218). Its spec's Next spin is not fitted. The version bumps only after a board spin (`scripts/marineboard-version-bump.py`), never for a docs, issue or firmware change.
- **Temp fixes (rule 18).** Every fault that can break or damage a v1.9 board gets a row in `MarineBoard/temp-fix-v1.9.md`: a solderless patch or temp fix (inline fuse/PTC, external clamp, wiring change, firmware/config). No solderless fix → record the risk and the operating mitigation. Same change as the issue or the fix.
- **Decisions** that are expensive to reverse (pinout, fuse values, hardware role) record the why and the rejected option in `Technical Specs.md` § Design decisions since v1.9 or `MarineBoard/v2.0/Documentation/`.
- **KiCad procedures:** `MarineBoard/v2.0/kicad-skills/README.md`. ERC baseline: `scripts/verify.sh` §7; schematic PDF check: §7b.

## Now

- Decisions for **#237/#238/#239/#240** are in `Technical Specs.md` § Design decisions since v1.9, with fitted/open state per item; v1.9 is not reworked. #238 decided (no fail-off enable; fit the opto collector fuse on #272). #239 inlet TVS (D50) chosen; the load-dump energy check stays open (needs the alternator's Us/Ri/td).
- Fridge daughter **#229** (`MarineBoard/v2.0/daughter-fridge/`): decisions 5–8 settled 2026-12-13 (battery floor Low · ≈2 s watchdog · 20 A/75 mV shunt on U4 · PCBWay assembles). The ENBL opto cannot read Danfoss D (cathode on GND).
- Mother/daughter phases **#267–#274** (`MarineBoard/v2.0/mother-daughter-plan.md`): schematics + spec landed; owner KiCad layout in progress. Still `needs-human`: **#274** (phase 5), **#239** (inlet clamp energy check), **#230** (R22 board confirm).
- Net classes **#280** fitted: hierarchical patterns (`/power/VIN_*`) and IPC-2221 widths on all five boards. **#281** closed (F2 2 A, D1/D4 SS34, unloaded `+12V` rail deleted). **#301:** aux port U9/F8 removed; motherboard daughter header is `J1`, USB-C `J2`; 12 V stays off the ribbon. **#304:** alternator `+12V` gate rail drawn from `CN2.1` (F4, D22, U25 LM317L) and D21 now a 15 V zener; EE sign-off on #298. **#284** closed. Open: **#278** (field return through J1, P1 `needs-human`), **#279** watermaker inlet (rows 1, 3–6 fixed; `Q1` FET choice is the owner's), **#282** file issues, **#283** BOM MPNs at 413/414 across all five boards (open: fridge R16) (`v2.0/mpn_coverage.py`). **#19:** U2 Alert wired to GPIO16 (`INA_ALERT`, R75); the firmware fast path waits for v2.0 bring-up (#274). **#242:** U54 TPS259621 eFuse between VBUS and D1 (inrush slew, 5.7 V clamp, 1 A); bench inrush and ESD stay open. **#324:** power-only USB-C PD `J3` (U55 CH224A asks 15 V, U56 TPS26600 on only after PG and inside 10.9–17.4 V, D74 into `VIN_RP` after D14); the bench check stays open.
- ERC baseline in `scripts/verify.sh` for `daughter-alternator.kicad_sch` is `lib_symbol_issues=21 pin_to_pin=4` (v1.9-lifted symbols); the owner's 2026-12-15 clean-up cleared the off-grid ends (#303).
- Daughter terminals placed in the stack's low zones (#308, #311): alternator `CN2`/`U13`, levels `U5`/`U6`/`CN5`, fridge `J2`–`J6` (fridge stacks, owner 2026-12-16). The watermaker keeps the stack holes, `LP1` and `J1` on its own 64.25 × 125.5 mm outline with its terminals placed (#312, spec §11); its enclosure is the larger box in `daughter-watermaker/enclosure/` (#316). All four daughters are fully placed for routing (#318, each spec's *Component placement*); routing is the owner's.

## Open (task → start here)

| Task | Open | Source first |
| --- | --- | --- |
| Board I/O, GPIO, connectors, errata | [`Technical Specs.md`](../../MarineBoard/v2.0/Technical%20Specs.md) | `MarineBoard/v2.0/motherboard/motherboard.kicad_sch` |
| Mother/daughter split, daughter connector | `MarineBoard/v2.0/mother-daughter-plan.md` | `MarineBoard/v2.0/daughter-interface.md` |
| Fridge daughter (speeds, fault input, watchdog) | `MarineBoard/v2.0/daughter-fridge/technical spec.md` | nets via `kicad-cli sch export netlist` |
| Watermaker controller (Spectra board failing) | `MarineBoard/v2.0/Documentation/Spectra-Replacement-Plan.md` | `Technical Specs.md` (board I/O) |
| Weekender freezer panel | `MarineBoard/v2.0/Documentation/Freezer-Replacement-Plan.md` | `Technical Specs.md` (relay, ENBL, TMP1) |
| Radar / sonar / Axiom takeover | `MarineBoard/v2.0/Documentation/Axiom-Replacement-Plan.md` | software side → `sisu-nav` mode |
| Dinghy tracker (research, no build) | `MarineBoard/v2.0/Documentation/Dinghy-Tracker-Investigation.md` | #319 comments |
| ENBL, field drive, limits | `.ai_context/safety.md` § Hard fail-safes | `homeassistant/docs/ALTERNATOR_LIMITS.md` |
| Layout rules | `MarineBoard/v2.0/best-practices.md` | — |
| Fab package, BOM, order | — | `MarineBoard/v2.0/fab_package.py`; `MarineBoard/production/` is the v1.9 order package |
| Enclosure | `Technical Specs.md` § Enclosure | `MarineBoard/v2.0/enclosure/` |
