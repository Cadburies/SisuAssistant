# Sisu Marine Board

[![License: CERN-OHL-P](https://img.shields.io/badge/License-CERN--OHL--P--2.0-blue.svg)](https://ohwr.org/cern_ohl_p_v2.txt)
![ESP32-S3](https://img.shields.io/badge/ESP32--S3-WROOM--2-blue)

A robust, battery-powered ESP32-S3 board designed for real-world 12 V applications — featuring CAN bus, high-current PWM, relay output, power monitoring, and protected I/O.

Perfect for motor control, sensor hubs, marine/RV systems, automotive projects, and industrial IoT.

<img src="images/board-top.png" alt="ESP32-S3 Control Board" width="600"/>

## ✨ Features

- **ESP32-S3-WROOM-2** module with Wi-Fi + Bluetooth 5
- 12 V battery input with robust power filtering and protection
- **CAN bus** interface (ISO 11898-1 compliant)
- **High-current PWM** driver with MOSFET output
- **12 V SPDT Relay** with opto-isolation
- **3× INA226** precision voltage & current monitors (I²C)
- Opto-isolated and ESD-protected digital/sensor inputs
- USB-C for easy programming and serial console
- Reset & Boot buttons, RGB status LED (WS2812B-2020 on GPIO1, v1.9) + power LED on v1.9; **v2.0 drops the power LED** and the RGB LED carries both status and power. Magnetic buzzer (GPIO2 — use firmware helpers, not a static pin)
- Clearly labeled headers for quick wiring

## 📋 Technical Specifications

**Revisions:** the working folder for the current design is [`v2.0/`](v2.0/): **v2.0**, with **no board in production yet**. It holds the motherboard project (`v2.0/motherboard/`, seeded from the v1.10 design and being reduced per [`v2.0/mother-daughter-plan.md`](v2.0/mother-daughter-plan.md)), one project per daughter board, the shared `Lib/`, the KiCad skills, the enclosure and the plans. v1.10 was the label of the unbuilt design before the motherboard split; it is now v2.0, and no v1.10 board was ever made. The five boards ordered from PCBWay (`W831004AS1P18`) are **v1.9**, as silkscreened; that design and its fab package are archived in [`v1.9/`](v1.9/), with the frozen release identity in [`v1.9/README.md`](v1.9/README.md). The root `production/` package remains the v1.9 order package — do not rebuild it for v2.0; v2.0 writes its own package into `v2.0/motherboard/production/`. The first build, **v1.00**, was the prototype; it was retired on 2026-10-20 after U3 failed. Its files are in [`v1.00/`](v1.00/) and its errata in [Technical Specs.md](v2.0/Technical%20Specs.md#v100-prototype-retired).

### Version routing

| Question | Read |
|---|---|
| “What is the current design?” | [`v2.0/Technical Specs.md`](v2.0/Technical%20Specs.md) — **v2.0 source**, no board |
| “What board do I have / install / test?” | [`v1.9/README.md`](v1.9/README.md) for identity; [`temp-fix-v1.9.md`](temp-fix-v1.9.md) for v1.9 actions and accepted risks |
| “What changed since v1.9, and is it fitted?” | [Technical Specs.md § Design decisions since v1.9](v2.0/Technical%20Specs.md#design-decisions-since-v19) — **not fitted on v1.9** |

A v1.9 answer must separate **fitted v1.9 hardware + its mitigations** from **v2.0 corrections**. Do not answer a v1.9 install question from the current v2.0 design alone.

### Main board and daughter boards

v2.0 is a motherboard plus one daughter board per role, each its own KiCad project under [`v2.0/`](v2.0/): `motherboard/`, `daughter-fridge/`, `daughter-alternator/`, `daughter-watermaker/`, `daughter-levels/`. The plan, owner decisions and phase issues are in [`v2.0/mother-daughter-plan.md`](v2.0/mother-daughter-plan.md); each daughter's spec lives in its own folder, e.g. [`daughter-fridge/technical spec.md`](v2.0/daughter-fridge/technical%20spec.md).

Key highlights:

- Dual-core Xtensa LX7 @ up to 240 MHz
- Up to 32 MB Flash + 16 MB PSRAM
- Operating voltage: 9–15 V (12 V nominal)
- Free GPIO breakout headers: JP13 (GPIO13), JP16 (GPIO16), JP18 (GPIO18), JP39 (GPIO39), JP42 (GPIO42)
- Extensive ESD, TVS, and opto-isolation protection

## 📁 Repository Contents

- `hardware/` – Schematics, PCB layout, and Gerber files
- `enclosure/` – Printed PA12 enclosure: FreeCAD script, STEP/STL, board fit check (see *Enclosure* in [Technical Specs.md](v2.0/Technical%20Specs.md))
- `firmware/` – Example code (Arduino / ESP-IDF)
- `docs/` – Additional documentation
- `images/` – High-resolution board photos and diagrams
- `technical-spec.md` – Detailed technical specification
- `pinout.png` – Visual GPIO and connector reference

## 🚀 Quick Start

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/esp32-s3-control-board.git
   cd esp32-s3-control-board

   ```

2. **Power the board**
   Connect a 12 V battery to the +12V BAT header, or
   Plug in USB-C (for programming and 3.3 V power)

3. **Flash firmware**
   Hold Boot button → Press and release Reset button
   Use ESP-IDF, Arduino IDE, or ESPTool to flash

4. **Explore examples**
   Basic blink + Wi-Fi
   CAN bus communication
   PWM motor control
   Relay switching
   Battery & voltage monitoring via INA226

5. **📊 Pinout & Connectors**
   <img src="images/safe-gpio-pins.png" alt="Safe GPIO Pins" width="500"/>
   Main Connectors:

Power: +12 V BAT, PWM, GND
Sensors: SH± (current shunt), LVL1, LVL2
I²C: S_GPIO± (SDA/SCL for INA226 monitors)
CAN: CANH, CANL, GND
Control: ENBL, RPM, TMP1
Relay: NO1, NC1, CO1

Full pin mapping and GPIO usage available in Technical Specs.md. 5. **🛠️ Hardware Protection**

ESD protection on all external I/O
Optocouplers on RPM, Enable, and Relay signals
TVS diodes and common-mode chokes on CAN
Fuse and reverse-polarity protection on 12 V input
Ferrite beads and extensive decoupling

6. **📄 Documentation**

Technical Specs.md – Complete technical reference
[kicad-skills/README.md](v2.0/kicad-skills/README.md). Find a part, draw a KiCad 10 symbol, place footprints, and check the sheet and the board. Library nicknames are in [Technical Specs.md](v2.0/Technical%20Specs.md#schematic-symbols).
Getting Started (coming soon)
Schematic section pictures in `Documentation/Schematics/`

7. **🧩 Supported Frameworks**

ESP-IDF (recommended for maximum performance)
Arduino-ESP32
MicroPython / CircuitPython
PlatformIO

8. **📬 Contributing**
   Contributions, issues, and feature requests are welcome!
   Feel free to open an issue or submit a pull request.

9. **📜 License**

   The Marine Board design files (KiCad schematic/PCB, enclosure, BOM, and the design docs under `MarineBoard/`) are licensed under the **CERN Open Hardware Licence Version 2 - Permissive** (**CERN-OHL-P v2**). Full text: [`LICENSE`](LICENSE).

   Licensed under CERN-OHL-P v2 or later.

   This source describes Open Hardware and is licensed under the CERN-OHL-P v2. You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-P v2 (<https://ohwr.org/cern_ohl_p_v2.txt>). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-P v2 for applicable conditions.

   Software, firmware YAML, configuration and the rest of this repository are Apache-2.0 (see the repo root `LICENSE`).

10. **❤️ Acknowledgments**

Espressif Systems for the excellent ESP32-S3-WROOM-2 module
Open-source hardware and firmware community

Made for makers who need reliability in the real world.
Questions? Open an issue or reach out on X @SailingSisu.
Happy hacking! ⚡
