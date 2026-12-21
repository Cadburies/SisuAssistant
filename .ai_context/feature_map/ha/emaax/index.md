---
title: EMAAX › Dashboard
id: ha/emaax
kind: dashboard
tags: emaax at3 electromaax regulator alternator battery engine legacy dashboard
status: live
script: index.sh
order: 15
---
Legacy E-MAAX AT3 regulator dashboard: live AT3 state and settings read over USB on the Mac.

- **Reach:** HA → sidebar **EMAAX** (or Sisu › Ship zones › EMAAX) · `http://192.168.0.20:8123/lovelace-emaax/main`
- **Action:** display only; AT3 settings are written with the `emaax` CLI, never from HA.
- **Needs:** on the boat's Sisu Wi-Fi/LAN; AT3 on the Mac's USB and the bridge running as a LaunchAgent (`scripts/emaax-bridge-service.sh status`; Python allowed Local Network, plus Input Monitoring if the log reports the AT3 not found) · HA Green MQTT `sisu/emaax/#`
- **Expect:** `EMAAX Online` and live values; offline when the Mac bridge is stopped or AT3 USB is unplugged.
- **Source:** `homeassistant/dashboards/emaax.yaml` · `homeassistant/packages/emaax.yaml` · `homeassistant/configuration.yaml` (`lovelace-emaax`) · `scripts/emaax_bridge.py` · `scripts/emaax-bridge-service.sh`
