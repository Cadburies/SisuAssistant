# Mode: sisu-nav

Sisu Nav, the chart / AIS / windex / weather-routing cockpit: `sisu-nav/web/` (TypeScript plugins) and `sisu-nav/api/` (Node `.mjs` routes), Docker on the F8 at `http://192.168.0.21:8088`, Follow me on `https://192.168.0.21:8443` (#188). Issue label `sisu-nav`, floor **#76–#80**. Alias `nav`.

## Rules

- **Docs in the same change.** `sisu-nav/README.md`'s plugin table stays a short index (id → one line → issue); the prose lives in three files and points at source (`layers.ts`, `server.mjs`) rather than re-listing it. A changed `web/src/plugins/<id>/` plugin or `api/<feature>/` route updates:
  - user-visible behavior (panel, map layer, control) → `sisu-nav/USER_GUIDE.md`
  - plugin wiring or API route (`NavPlugin` shape, `web/src/plugins/map/layers.ts` registration, `api/server.mjs` route table, a new `api/<feature>/`) → `sisu-nav/DEVELOPER.md`
  - env var, secret, port or compose service → `sisu-nav/INSTALLATION.md`
  - a removed plugin or route → delete its mentions from all three and from the README table.
- **Personal use, not a commercial app.** Tile-provider ToS decisions live only in the header comment of `sisu-nav/api/providers.yaml`. Read it before changing provider policy; never reintroduce a blanket "no Mapbox/Google/Bing/Apple" ban from memory or commercial-app caution. Repo visibility has no bearing on a third-party API's terms.
- **Navionics conversion (#225)** stays: `sisu-nav/api/harvest/navionics.mjs` converts an operator's Navionics folders during USB import. Live Sonar `.lsd` in `lsc/` → zoom-15 PNG tiles in `navionics-live-sonar-<yyyy-mm>`. SonarChart `.nv2` in `T08/`, S-57 `.s57` in `T32/` and nautical `.nv2` in `MBM/` are recorded as `navionics-sonarchart`, `navionics-s57`, `navionics-nautical` for that month and not drawn. A `.nv2` outside `T08` and `MBM` is not guessed. C-MAP, Garmin and UKHO caches are out of scope.
- Deploy: `./scripts/f8-deploy.sh` → `./scripts/stack-drift.sh f8`. `verify.sh` runs `tsc --noEmit` on `web/` and `node --check` on changed `api/*.mjs`.

## Now

- **#187** anchor roses sync as the boat's SisuMate login (no service role; one boat, so no `sisu_boat_id`). `GET /api/roses/anchor-spots` status has `boatId`, `lastSyncAt`, `lastSyncError`. SisuMate reads those tables and writes only `wind_rose_uploads`.
- **#215** radar proof of concept (mayara over the Axiom's Wi‑Fi) is human-gated.

## Open (task → start here)

| Task | Open | Source first |
| --- | --- | --- |
| Panel, layer or control behavior | `sisu-nav/USER_GUIDE.md` (the section) | `web/src/plugins/<id>/` |
| Plugin wiring / API route | `sisu-nav/DEVELOPER.md` (the section) | `web/src/plugins/map/layers.ts`, `api/server.mjs` |
| Charts, tiles, harvest | `sisu-nav/CHARTS.md` | `api/providers.yaml`, `api/harvest/` |
| Architecture | `sisu-nav/DESIGN.md` | — |
| Radar / sonar / Axiom takeover | `MarineBoard/v2.0/Documentation/Axiom-Replacement-Plan.md` | `homeassistant/signalk/package.json`, `web/src/plugins/` |
| HA / tablet display split | `.ai_context/displays.md` | — |
