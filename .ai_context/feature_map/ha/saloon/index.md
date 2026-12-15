---
title: Saloon › Guest view
id: ha/saloon
kind: dashboard
tags: saloon guest welcome sea sky tide wind sunrise sunset fresh water watermaker battery freezer route dashboard
status: live
script: index.sh
---
Read-only guest view: welcome line with route status, wind and temperatures, then sea and sky (depth, tides, wind max, sun and moon), then on-board status (fresh water, watermaker, battery, freezer). No controls; those stay on Water and Power.

- **Reach:** HA → sidebar **Saloon** (or Sisu › Ship zones › Saloon) · `http://192.168.0.20:8123/lovelace-saloon/main`
- **Action:** display only; tap a tile for its history.
- **Needs:** on the boat's Sisu Wi-Fi/LAN · HA REST with `ha_token`
- **Expect:** Header `Welcome aboard Sisu` with the route status (e.g. `No active route`) and live apparent wind. Fresh water, battery and freezer tiles read `unavailable` while their sources are offline (#2, #172).
- **Source:** `homeassistant/dashboards/saloon.yaml` · `homeassistant/configuration.yaml` (`lovelace-saloon`)
