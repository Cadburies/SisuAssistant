---
title: EMAAX › Settings
id: ha/emaax/settings
kind: view
tags: emaax at3 settings scm bcm fcm profiles charging profile bank size limits
status: live
script: settings.sh
order: 30
---
AT3 settings view: SCM, charging profiles, BCM, and FCM #1/#2 settings side by side.

- **Reach:** HA → **EMAAX** → tab **Settings** · `http://192.168.0.20:8123/lovelace-emaax/settings`
- **Action:** display only; AT3 settings are written with the `emaax` CLI, never from HA.
- **Needs:** on the boat's Sisu Wi-Fi/LAN; AT3 on the Mac's USB and the bridge LaunchAgent running (`scripts/emaax-bridge-service.sh status`) · HA Green MQTT `sisu/emaax/#`
- **Expect:** Updated timestamp and all SCM/BCM/FCM setting fields; the Wi-Fi password stays redacted.
- **Source:** `homeassistant/dashboards/emaax.yaml` (`path: settings`) · `homeassistant/packages/emaax.yaml` · `scripts/emaax_bridge.py`
