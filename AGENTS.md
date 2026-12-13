# AGENTS.md — Sisu Marine Automation

Yacht **Sisu**: Marine Board (alts + levels + freezer) + HA + MQTT + Signal K + Sisu Nav. Process and safety: the omp system prompt. This file: product facts, gates, and rules every mode needs. Router: `.ai_context/INDEX.md`; each subproject's rules, paths and state: one file in `.ai_context/modes/`. `CLAUDE.md` = `@AGENTS.md`; `.omp/AGENTS.md` links here. Harness wiring is only a symlink or hook (`.claude/skills → skills/`, `.claude/agents/sisu-reviewer.md`, `.claude/settings.json`), never a second copy.

## Hardware roles (do not reverse, rule 5)

|Function|Platform|
|---|---|
|Alternators (Port / Starboard), tank / water levels|**Sisu Marine Board** — ESP32-S3-WROOM-2-N32R16V; production boards are v1.9, the unbuilt design is v2.0|
|Freezer / fridge|Control: **Marine Board v1.9** (`freezer_marineboard.yaml`, `.44`), pending; manual until fitted. Display: **LilyGo S3 AMOLED** (`freezer_display.yaml`, `.47`, display only over ESP-NOW; HA is a client)|
|Saloon guest display|**Waveshare ESP32-S3-Touch-LCD-4.3B** `.45`|
|Watermaker|**Spectra Newport 400c** `192.168.0.25` (WebSocket bridge)|
|HA + MQTT kernel (`sisu/v1`) + NMEA ingest|**HA Green** (Ethernet, `192.168.0.20`)|
|Signal K / Grafana / Influx|**TerraMaster F8** (Ethernet, `192.168.0.21`)|
|Helm gauges (planned)|**Veratron OL43** via NMEA 2000|
|Chart / weather routing|**Sisu Nav** Docker on F8 — `sisu-nav/` `:8088`, Follow me `:8443`|

Network: **`NETWORK.md`** (GL-BE9300; ESPs `192.168.10.41–47`). Ops: **`OPS.md`**. Install / wiring / commission: **`INSTALLATION.md`**. Naming: `.ai_context/naming.md`. TZ `America/Tortola`.

## Session start

- **Mode:** read `.ai_context/INDEX.md` § Modes, pick the primary mode from the first user message, read that mode file. Everything else loads on demand; a task that spans subprojects reads each mode file it reaches (an explicit exception to the two-topical-file cap), so the answer has the complete picture.
- **Backlog:** GitHub Issues only — `gh issue list --state open`. There is no markdown backlog file.
- **Cyber-check:** `./scripts/cyber-check.sh --stale`; exit 1 → run [`skills/cyber-check/SKILL.md`](skills/cyber-check/SKILL.md) first.
- Derive entity IDs, MQTT topics and Signal K paths from source; never invent them.
- Every task follows [`skills/do-issue/SKILL.md`](skills/do-issue/SKILL.md); [`skills/README.md`](skills/README.md) indexes the rest.

## Task loop: gates (the checks)

Run them, read the output, never re-derive by hand. `do-issue` is the full loop; these are the gates:

|Gate|Enforces|
|---|---|
|`scripts/next-issue.sh`|Pick order P1 > P2 > P3, lowest # first; skips `agent:*`, `needs-human`, open `Depends on #N`, no Touches, and a non-owner issue without the **owner's** `owner-approved` (or edited by someone else since)|
|`scripts/claim.sh N --as <you>`|Claim **before code**; refuses a non-owner issue without `owner-approved`, Touches overlap, an owned hotspot, a bad pair (tables: `scripts/_issue_lib.py`)|
|`scripts/verify.sh [--issue N] [--live] [--summary F] <files>`|The checks the changed paths need, Touches drift, live probes. Exit 0 green · 1 red · **3 green but a box deploy is pending**|
|`.githooks/commit-msg`|Hard-ceiling line changed → needs a `Human-Approved: <who/why>` trailer (rule 2)|
|Reviewer (`skills/review-diff/reviewer.md`)|Builder ≠ judge: a fresh agent's APPROVED/BLOCK on the issue + diff only|
|`scripts/release.sh N --as <you> [--close] [--summary F]`|Posts the verify summary, always drops the claim label|
|`.github/workflows/verify.yml`|CI backstop on push (vessel-independent subset; red X ≠ blocked push)|
|`scripts/cyber-check.sh [--quick \|--stale]`|Cyber-attack sweep; report in `~/.sisu-cyber-check/` (never published). Exit 0 · 1 HIGH · 2 MED · 3 a check could not run|

`.claude/settings.json` pre-approves no blanket interpreter, `git push`, `./scripts/*`, deploy or OTA; the permission prompt is the ask. Box scripts: `ops` mode § Scripts.

**Done means:** verify green (or exit 3 **and** the printed deploy done), reviewer APPROVED, Acceptance boxes ticked with evidence, issue commented + released, scoped commit pushed. A git push does **not** make a HAOS/F8 change live; an undeployed file is an unfinished task. **A HAOS/Core restart is safe to trigger yourself** (alternator control and cutoffs run on the ESP32, `safety.md`); prefer a scoped `*.reload` first. Vessel unreachable → say so in the issue and leave live-only boxes open.

**Docs:** `NETWORK.md`, `OPS.md`, `SECURITY.md`, `MarineBoard/` docs, `homeassistant/docs/ALTERNATOR_LIMITS.md`, `sisu-nav/*.md`, and those in §Self-heal; which change updates which: §Self-heal and the mode's Rules.

Safety-critical (`marine_alternator.yaml`, hard ceilings): extra human review before OTA to **production** boards.

## Self-heal (project items)

- **Feature Map** (`.ai_context/feature_map/`, grep-only): a dashboard card, Sisu Nav plugin/route or ESPHome control added, moved or removed updates its `<feature>.md` + `<feature>.sh` pair in the same change; `who-uses.sh <path>` finds it, and it goes in **Touches**. The wiki is generated from it on push; never edit wiki pages.
- **Mode files** (`.ai_context/modes/`): a change that moves a path, adds a domain rule, or changes a subproject's state updates that mode's file in the same change. A rule lives in exactly one place: here when every mode needs it, else in its one mode file.
- **Onboarding docs** (`README.md`, `Technical Specifications.md`, `INSTALLATION.md`): a change to something they claim (hardware role, network fact, install step, doc path, host move) updates them in the **same change**; they link or point at source rather than copy. A significant change bumps the version/date line and adds one Revision History row. Link the board spec as `[MarineBoard/v2.0/Technical Specs.md](MarineBoard/v2.0/Technical%20Specs.md)` (folder `MarineBoard/`, never `MarineBoardSpecs/`); LilyGo-T7 / MDDS60 / ADS1115 alternator paths are obsolete, never the current design.

### Markdown (every doc in the repo)

Gate: `scripts/markdown-lint.sh` (fences name a language, `text` for diagrams). One paragraph per line, never hard-wrapped. Tables stay padded; an edit touches only that table, and a whole-file tidy-up is its own commit.

## Mandatory rules

1. *(Global: context is non-derivable only — system prompt.)*
2. **Alternator hard cutoffs sacred** (250 A / 14.4 V / 125 °C). Change only with human approval + update `ALTERNATOR_LIMITS.md`. Enforced: `.githooks/commit-msg` refuses a ceiling-line change without a `Human-Approved:` trailer.
3. **Entity/topic renames cascade** HA → MQTT → Signal K in the same change when possible (ESPHome device YAML + packages → HA automations/packages/dashboards/templates → `automations.yaml` publish map → `homeassistant/signalk/plugin-config-data/signalk-mqtt-sensors.json`; limits text → `docs/ALTERNATOR_LIMITS.md`; Sisu Nav plugin/route → its docs, `sisu-nav` mode).
4. **Never commit real secrets.** Live: `homeassistant/secrets.yaml` (gitignored); template `secrets.yaml.example`. A key added, removed or renamed in one is mirrored into the other in the same change (placeholder + one-line comment on where to get it); `scan_secrets.sh` enforces parity. **The repo, issues/PRs/comments (incl. edit history), wiki and Actions logs are public** (#175). Name a secret by its **key**, never its value; check text with `python3 scripts/secret_values.py text <file>` before posting it. Guards and scanners: `.ai_context/secrets.md`, `ops` mode § Scripts.
5. **Hardware roles** are the table above. Never flash the retired combined `archive/freezer.yaml`. Do not reverse a role without explicit request.
6. **Lab GPIO mapping** is `bench_marine_board.yaml` on a Marine Board, not a vessel role.
7. Every GitHub issue must carry accurate **Touches** (parallel-safety signal; `claim.sh` and `verify.sh --issue` read it).
8. **Shadow** defaults ON (field forced 0) until I/V/T are checked; then OFF before the board drives field.
9. Authoritative Signal K config for deploy: **`homeassistant/signalk/`**, not the root `signalk/` sample tree.
10. *(Global: self-heal — system prompt; project items in Self-heal above.)*
11. **One name, instrument-first, per-signal priority.** The order is `.ai_context/sources.md` § Rules (YDWG → DataHub → other boat box → internet → derive). Never add `_live`/`_slow`/`_fast` twins; a rate limit is a consumer view. Before deriving, check the instrument already transmits it (`$YDMWD` TWD, XDR/MDA air+baro). Seed statistics from the most complete rooted source.
12. **The Mac is the single source of truth for the HA Green + F8 stack** (#181). Every file those boxes run from is changed **in this checkout**, committed, then pushed (`./scripts/ha-deploy-config.sh <files>`, `./scripts/f8-deploy.sh`). **Never edit on a box.** A box-side change (HA UI edit to a YAML-backed file, Device Builder edit, Signal K admin-UI config) is pulled into the Mac first, then pushed back out. Box **runtime state** is never pushed over (list: `ops` mode § Rules). `./scripts/stack-drift.sh` before and after any deploy; drift you did not cause is flagged, never blanket-pushed.
13. **Closing rule:** commit to `main` with `#N` and push once the gates are green, without waiting for a separate ask (unless the user asked to hold off).
14. **Cyber-check regularly, report privately** (#205): the `cyber-check` skill per its §1 triggers. Never weaken a guard (hooks, secret scans, verify, hard ceilings, cyber-check) as a side effect. Never publish an unfixed vulnerability.
15. *(Global: open risks only, delete resolved rows — system prompt. Open work = GitHub Issues.)*
16. *(Global: history is git + closed issues; `archive/` never session-loaded — system prompt.)*
17. *(Global: no Tier C mirrors — system prompt.)*
18. **v1.9 boards:** a v1.9 question is answered from `MarineBoard/v1.9/README.md` + `MarineBoard/temp-fix-v1.9.md`, never from the v2.0 design alone. Temp-fix rows and revision bumps: `marineboard` mode.

## Parallel agents

Several agents share this clone or worktrees (`git worktree add ../SisuAssistant-<N> -b issue-<N>`); coordination is labels + **Touches**, not chat. Hotspots and bad pairs: `scripts/_issue_lib.py`, enforced by `claim.sh`. Take another agent's label only when it has been idle >1 session **and** the user reassigns. Labels: `gh label list` (domain labels map to modes in `INDEX.md`); picking them: `skills/file-issue/SKILL.md`. `historical` issues are never reopened as work.
