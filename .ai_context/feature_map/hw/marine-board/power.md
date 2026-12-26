---
title: Marine Board › Power input (CN1)
id: hw/marine-board/power
kind: hardware
tags: power input 12v battery cn1 u5 fuse f1 tvs reverse polarity usb-c usb-pd j3 15v
status: live
script: power.sh
image: MarineBoard/Documentation/Schematics/POWER AND FILTERING 3V3 from 5V merge.png
order: 10
---
12 V battery in on **CN1** (**U5** on v2.0) (GND, +12V BAT) through reverse diode, fuse F1 (2 A), SMBJ18A TVS and filter; v2.0 adds **J3**, a power-only USB-C PD input that asks for 15 V and joins after the reverse diode, so it never back-feeds the battery (#324); no USB-C port powers relay, field or loop loads.

- **Reach:** Connector **CN1** on the board edge (**U5** on v2.0); on v2.0 also USB-C **J3**
- **Action:** wire battery + and GND; 9–15 V DC. On v2.0 (design, not built yet) you can instead plug a USB PD charger with a 15 V output (every one above 27 W has it) into **J3**; a 5 V-only charger leaves the board off.
- **Needs:** physical access to the board; power off before wiring
- **Expect:** 3.3 V logic up; relay/PWM/4–20 mA only work with 12 V (not USB). Schematic shown: the 5 V → 3.3 V stage (SY8089).
- **Source:** MarineBoard/v2.0/Technical Specs.md (§Power supply) · `MarineBoard/v2.0/motherboard/motherboard.kicad_sch`
