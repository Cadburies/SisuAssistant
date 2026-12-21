---
title: Sisu › Ship zones
id: ha/sisu/ship-zones
kind: control
tags: ship zones navigation engine alternators emaax power water helm weather sources saloon
status: live
script: ship-zones.sh
---
Button grid that jumps to every other dashboard (F8 web UIs incl. Sisu Nav are under Shortcuts).

- **Reach:** HA → **Sisu** → section **Ship zones** · `http://192.168.0.20:8123/lovelace/default_view`
- **Action:** tap **Engine / Alternators / EMAAX / Power / Water / Helm / Weather TWD / Sources** → opens that dashboard (**EMAAX** → the E-MAAX AT3 dashboard `/lovelace-emaax`, #323); **Saloon** → opens the Saloon guest view (`/lovelace-saloon`, #166).
- **Needs:** on the boat's Sisu Wi-Fi/LAN · HA REST with `ha_token`
- **Expect:** Each tap lands on the named dashboard.
- **Source:** `homeassistant/ui-lovelace.yaml` (`title: Ship zones`)
