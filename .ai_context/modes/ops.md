# Mode: ops

Network, box access and deploy: GL-BE9300 router and SSIDs, HA Green and F8 access, Docker compose, stack drift, secrets, cyber-check, CI and git hooks. Issue label `network`. Aliases `network`, `security`, `f8`, `deploy`.

## Rules

- The Mac is the source of truth (rule 12). Box **runtime state** stays the box's and is never pushed over: HA `.storage`/databases/logs, camera snapshots, ESPHome build dirs + Device Builder state, Signal K `serverState/`/`applicationData/`/`appstore-cache/`/`security.json` and plugin data (`plugin-config-data/kip/` KIP history, `plugin-config-data/resources-provider/` routes and waypoints, `plugin-config-data/freeboard-sk/` Freeboard saved layouts), Influx/Grafana data, MQTT Explorer's saved connections (`mqtt-explorer/`). `stack-drift.sh` ignores it.
- Secret guards: `.githooks/` (pre-commit `scan_secrets.sh`, commit-msg, pre-push over every outgoing commit; `git config core.hooksPath .githooks`, which `scan_secrets.sh` insists on), the PreToolUse hook, GitHub secret scanning + push protection.
- An unfixed vulnerability goes to a private advisory plus a neutral fix issue (`skills/cyber-check/SKILL.md` §5).
- Prefer a `scripts/` script for a multi-step op; a new operator-heavy pattern becomes a new script plus a row below. Use absolute paths for captures when agents share a machine.
- A Mac-side bridge that talks to the LAN runs from a terminal or as a LaunchAgent, never as an agent-harness service: macOS Local Network privacy gives that detached process tree `EHOSTUNREACH` for every non-Apple binary (Apple's `nc` still connects), and `mosquitto_pub` 2.x reports any connect failure as "Bad file descriptor" (#321).

## Now

- **#206** cache purge is optional, accepted risk. `docker-compose.mac.yml` is rollback only.

## Scripts

| Script | Purpose |
| --- | --- |
| `scripts/ha-deploy-config.sh <files>` | Push files to Green. **Always pass the files**: the no-arg form pushes only a small legacy `DEFAULT_FILES` list. Self-verifies byte-for-byte (`ERROR: size mismatch`); read its output |
| `scripts/ha-cli.sh core check` | HAOS full-config validation. Needs Supervisor protection mode off (`OPS.md` §4.2) or it silently no-ops; a bare "Command completed successfully" with no config summary is suspicious |
| `scripts/f8-ssh.sh` | SSH to the F8/TNAS (port **9222**, `f8_ssh_*` in `secrets.yaml`). Works from the Sisu LAN (`192.168.0.0/24`); TOS refuses SSH from SisuIoT |
| `scripts/f8-deploy.sh` | rsync `homeassistant/` + `sisu-nav/` (with `--secrets`, also `secrets.yaml`/`.env`) to the F8. TOS blocks `apt`/`git`, so the Mac builds and pushes |
| `scripts/stack-drift.sh` | Mac vs HA Green / F8 drift (`green`/`f8`/`all`; exit 0 in sync, 1 drift, 2 unreachable). Ignores box runtime state; excludes must match `f8-deploy.sh` |
| `scripts/secret_values.py` | Real secret values from the gitignored stores (main checkout, so worktrees are covered); `index` / `msg` / `range` / `text` print key names only |
| `scripts/emaax_bridge.py` | Mac-side E-MAAX AT3 USB → MQTT `sisu/emaax/state` + `sisu/emaax/settings` (5 s state / 60 s settings; `--once --print` tests without publishing). Tests: `python3 scripts/test_emaax_bridge.py` |
| `scripts/emaax-bridge-service.sh` | `install` / `uninstall` / `status` of the bridge as LaunchAgent `com.sisu.emaax-bridge` (log `~/Library/Logs/sisu-emaax-bridge.log`). First run: allow Python under Local Network (Input Monitoring too if the log reports the AT3 not found) |
| `scripts/scan_public.py` | Audit everything GitHub publishes for real secret values; `--quick` skips the clone |

## Open (task → start here)

| Task | Open | Source first |
| --- | --- | --- |
| Network / IPs / router rules | `NETWORK.md` (the section) | — |
| Agent access / deploy / one-time human steps | `OPS.md` (the section) | `scripts/ha-*.sh`, `scripts/f8-*.sh` |
| F8 stack | `OPS.md` §7 | `homeassistant/docker-compose.yml` |
| Secrets / git hygiene | `.ai_context/secrets.md` | `homeassistant/secrets.yaml.example`, `scripts/scan_secrets.sh` |
| Security / cyber audit | `skills/cyber-check/SKILL.md` | `scripts/cyber-check.sh` |
| CI | — | `.github/workflows/verify.yml`, `feature-map-wiki.yml` |
