---
name: file-issue
description: Use when new work needs a GitHub issue — a one-off non-trivial ask, a bug found mid-task, a follow-up, or a review finding you are not fixing now. Produces a template-shaped issue (Task / Touches / Acceptance / Notes) whose Touches are real paths.
---

# File an issue

Open backlog = GitHub Issues only. Never log work in markdown.

1. **Search first:** `gh issue list --state all --search "<keywords>"`. If a match exists, comment on it instead of filing a duplicate.
2. **Touches before anything else.** Use real repo paths:
   - `.ai_context/feature_map/who-uses.sh <path>` → add the feature-map `<feature>.md` + `.sh` pair if a card, plugin, route or control moves.
   - Add the cascade layers the change will need (HA package / dashboard → `automations.yaml` → `signalk-mqtt-sensors.json`) and the docs the self-heal rules will touch (README / `Technical Specifications.md` / `INSTALLATION.md`, `sisu-nav/{USER_GUIDE,DEVELOPER,INSTALLATION}.md`).
   - Over-listing beats under-listing. A missing path breaks parallel safety. An extra path only costs a little concurrency.
3. **Labels:** one type (`bug` · `enhancement` · `chore` · `documentation`), one priority (`P1`–`P3`), and the domain label(s) — one per subproject the change touches. Add `safety-critical` for alternator-control / hard-ceiling work. `needs-human` (`next-issue.sh` then skips it) is the last resort, see 3a.

   **3a. `needs-human` only when no agent can do the step.** The owner hands design questions back to an agent, so a choice between technical options is not a human step. Make it yourself: research the datasheets, standards and the repo, pick the option, record the reason in the spec and on the issue, then do the work. The owner can overrule it later. Valid reasons, named on the issue:
   - hands on the boat or a board: wiring, measuring, flashing a board that is offline, calibrating, testing on the water;
   - an account, order or message only the owner can send (PCBWay, GitHub Support, a supplier);
   - a credential, signing key or production release that is human-gated (system prompt; `AGENTS.md` rule 2 ceilings);
   - a sign-off the owner wrote into Acceptance, such as an EE review of a `safety-critical` change.

   A step blocked by another issue gets `Depends on #N`, not `needs-human`. Before labelling, do every box an agent can do. Then reduce the issue to the human-only boxes, or split them into their own issue.

   | Mode | Label | Covers |
   | --- | --- | --- |
   | `marineboard` | `marineboard` | KiCad, PCB, enclosure, BOM, daughter boards, v1.9 temp fixes |
   | `esphome` | `firmware` | ESPHome firmware (`homeassistant/esphome/**`) |
   | `homeassistant` | `ha` | HA packages, dashboards, python_scripts, bridges |
   | `data` | `data` | Signal K, MQTT, NMEA ingest, InfluxDB, Grafana |
   | `sisu-nav` | `sisu-nav` | Sisu Nav web / api |
   | `ops` | `network` | network, deploy, F8, Docker, secrets, CI |
   | `general` | `general` | agent docs, skills, `.ai_context/`, root docs |
   | — | `vessel-ops` | physical/on-water work: commission, calibrate, soak-test, survey |

   The domain(s) follow the Touches paths (`INDEX.md` path→mode, first match wins). A change that spans subprojects gets one label per subproject, never a single merged label. When editing an existing issue, verify its domain labels against its Touches and fix a missing or wrong one in the same pass.
4. **Notes:** `Depends on #N` (exact phrase, so `next-issue.sh`/`claim.sh` parse it), bad pairs, safety or approval needs.
5. Check the body with `python3 scripts/secret_values.py text <file>`. Issues are public. Name secrets by key only.

```bash
gh issue create --title "…" --label "bug,P2,ha" --body-file - <<'EOF'
## Task
What and why, enough to start without asking.

## Touches
- `homeassistant/packages/…`

## Acceptance
- [ ] …
- [ ] `./scripts/verify.sh` green (exit 0, or 3 with the deploy done)

## Notes
Depends on #N
EOF
```

`unslop` the title and Task paragraph.
