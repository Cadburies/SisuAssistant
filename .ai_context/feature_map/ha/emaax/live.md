---
title: EMAAX › Live
id: ha/emaax/live
kind: view
tags: emaax at3 live battery bcm regulator scm engine fcm rpm temperature alternator
status: live
script: live.sh
order: 20
---
Live AT3 view: battery/regulator top values, engines #1 and #2 side by side, and raw diagnostics.

- **Reach:** HA → **EMAAX** → top tab **Live** · `http://192.168.0.20:8123/lovelace-emaax/main`
- **Action:** display only, plus 24 h history graphs for battery and engine RPM.
- **Needs:** on the boat's Sisu Wi-Fi/LAN; AT3 on the Mac's USB and the bridge LaunchAgent running (`scripts/emaax-bridge-service.sh status`) · HA Green MQTT `sisu/emaax/#`
- **Expect:** Heading `E-MAAX AT3` with the app's critical/warning banner and, while charging, time to charge; top values and warnings, Engine #1 / Engine #2 side by side, BCM/SCM values and raw diagnostics below.
- **Source:** `homeassistant/dashboards/emaax.yaml` (`title: Live`) · `homeassistant/packages/emaax.yaml`
