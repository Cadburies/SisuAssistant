---
title: Marine Board › Isolated inputs (U13)
id: hw/marine-board/inputs
kind: hardware
tags: inputs enbl rpm tmp1 temperature ds18b20 opto isolated u13
status: live
script: inputs.sh
image: MarineBoard/Documentation/Schematics/RPM.png
order: 30
---
Opto-isolated **ENBL** and **RPM** inputs and the **TMP1** 1-Wire temperature probe on connector **U13**.

- **Reach:** Connector **U13** (ENBL, RPM, TMP1)
- **Action:** ENBL = enable signal (off→on also clears a latched fault); RPM from an alternator phase (stator) lead, before the bridge rectifier; TMP1 = DS18B20 probe.
- **Needs:** physical access to the board; power off before wiring
- **Expect:** ENBL/RPM show in HA/web page; temperature reads within a second of boot. Schematic shown: the RPM input (C39 coupling, divider, PC817, Schmitt buffer).
- **Source:** v1.9: `MarineBoard/v1.9/MarineBoard.kicad_sch` · v2.0: ENBL/RPM in `MarineBoard/v2.0/daughter-alternator/technical spec.md`, TMP1 in `MarineBoard/v2.0/Technical Specs.md` (§1-Wire temperature)
