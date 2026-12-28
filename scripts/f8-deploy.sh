#!/usr/bin/env bash
# Push the F8-target stack (homeassistant/docker-compose.yml + its config
# trees + the sisu-nav source it builds from) from this Mac checkout to the
# TerraMaster F8 over rsync/scp. F8's App Center Docker has no compiler/git
# story of its own (TOS blocks direct apt/dpkg use — an appliance OS, not a
# general Debian box) so this Mac stays the build/push side, matching
# ha-deploy-config.sh's own "push from Mac" model (#6).
#
# Usage: ./scripts/f8-deploy.sh [--secrets]
#   --secrets   also (re)copy homeassistant/secrets.yaml and a freshly
#               generated homeassistant/.env — omit on routine code-only
#               redeploys so a stale local .env can't clobber F8's.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SECRETS="${REPO_ROOT}/homeassistant/secrets.yaml"
HOST="${F8_SSH_HOST:-192.168.0.21}"
PORT="${F8_SSH_PORT:-22}"
USER="${F8_SSH_USER:-Sisu}"
REMOTE_ROOT="/Volume1/docker/SisuAssistant"

read_secret() {
  local key="$1"
  # shellcheck disable=SC2016
  awk -F': *' -v k="$key" '$1==k {gsub(/["'\'']/, "", $2); print $2; exit}' "$SECRETS" 2>/dev/null || true
}
if [[ -f "$SECRETS" ]]; then
  HOST="$(read_secret f8_ssh_host || true)"; HOST="${HOST:-192.168.0.21}"
  PORT="$(read_secret f8_ssh_port || true)"; PORT="${PORT:-22}"
  USER="$(read_secret f8_ssh_user || true)"; USER="${USER:-Sisu}"
  PASS="$(read_secret f8_ssh_password || true)"
fi

SSH_OPTS=(-o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -p "$PORT")
RSYNC_SSH="ssh ${SSH_OPTS[*]}"
if [[ -f "$HOME/.ssh/id_devman" ]] && ssh -i "$HOME/.ssh/id_devman" -o IdentitiesOnly=yes \
    -o PreferredAuthentications=publickey -o PasswordAuthentication=no -o BatchMode=yes \
    -o ConnectTimeout=5 -p "$PORT" "${USER}@${HOST}" true </dev/null 2>/dev/null; then
  RSYNC_SSH="ssh -i $HOME/.ssh/id_devman -o IdentitiesOnly=yes -o PreferredAuthentications=publickey ${SSH_OPTS[*]}"
  SSH_RUN=(ssh -i "$HOME/.ssh/id_devman" -o IdentitiesOnly=yes -o PreferredAuthentications=publickey "${SSH_OPTS[@]}" "${USER}@${HOST}")
elif command -v sshpass >/dev/null 2>&1 && [[ -n "${PASS:-}" ]]; then
  RSYNC_SSH="sshpass -p $PASS ssh ${SSH_OPTS[*]}"
  SSH_RUN=(sshpass -p "$PASS" ssh "${SSH_OPTS[@]}" "${USER}@${HOST}")
else
  echo "Cannot reach ${USER}@${HOST}:${PORT}. Install key or set f8_ssh_password in secrets.yaml." >&2
  exit 1
fi

echo "==> ensuring remote dirs"
"${SSH_RUN[@]}" "mkdir -p ${REMOTE_ROOT}/homeassistant/mqtt-explorer/{config,data,log} ${REMOTE_ROOT}/homeassistant/grafana ${REMOTE_ROOT}/homeassistant/influxdb ${REMOTE_ROOT}/sisu-nav/tiles/{manual,inbox,bathymetry,satellite,nautical} ${REMOTE_ROOT}/sisu-nav/api/data ${REMOTE_ROOT}/sisu-nav/state && chmod -R a+rwX ${REMOTE_ROOT}/sisu-nav/tiles ${REMOTE_ROOT}/sisu-nav/api/data ${REMOTE_ROOT}/sisu-nav/state"

# Mac = source of truth (#181). Box runtime state stays as the F8 wrote it and
# is never pushed over; the list is .ai_context/modes/ops.md § Rules (#332).
# Keep excludes in sync with scripts/stack-drift.sh.
# The two MQTT plugin configs hold the box's live broker credentials
# (scripts/signalk-inject-mqtt-creds.sh); never overwrite them from the
# credential-free Mac baseline.
echo "==> syncing homeassistant/ config (excluding runtime/gitignored dirs)"
rsync -az --delete -e "$RSYNC_SSH" \
  --exclude 'secrets.yaml' --exclude '.env' \
  --exclude 'grafana/' --exclude 'influxdb/' --exclude 'mqtt-explorer/' \
  --exclude 'esphome/.esphome/' --exclude '.DS_Store' \
  --exclude 'signalk/serverState/' --exclude 'signalk/applicationData/' --exclude 'signalk/appstore-cache/' \
  --exclude 'signalk/security.json' \
  --exclude 'signalk/plugin-config-data/kip/' --exclude 'signalk/plugin-config-data/resources-provider/' \
  --exclude 'signalk/plugin-config-data/freeboard-sk/' \
  --exclude 'signalk/plugin-config-data/signalk-mqtt-bridge.json' \
  --exclude 'signalk/plugin-config-data/signalk-mqtt-sensors.json' \
  "${REPO_ROOT}/homeassistant/" "${USER}@${HOST}:${REMOTE_ROOT}/homeassistant/"

# Signal K runs as `node` (uid 1000). It saves its key, settings, plugin
# configs, webapp data and unit preferences through a temp file in the same
# directory, so every directory it writes must be node-owned. rsync preserves
# the Mac uid (501), and the 2026-09 migration left the runtime dirs that
# rsync now excludes as 501 too: Freeboard's POST /signalk/v1/applicationData
# returned 500 with EACCES. So give back everything except node_modules,
# which Signal K only reads (plugins come from this checkout, rule 12).
SK="${REMOTE_ROOT}/homeassistant/signalk"
if ! "${SSH_RUN[@]}" "chown 1000:1000 '$SK' && find '$SK' -mindepth 1 -maxdepth 1 ! -name node_modules -exec chown -R 1000:1000 {} +"; then
  echo "WARN: could not restore signalk ownership; Signal K may fail to write its keys, settings and webapp data" >&2
fi

# Fresh box / new Signal K volume: the two MQTT plugin configs above are
# deliberately not synced (they hold live credentials). Signal K creates its
# plugin config files on first boot; run scripts/signalk-inject-mqtt-creds.sh
# and copy the two files once, or set the broker credentials in the Signal K
# admin UI.

echo "==> syncing sisu-nav/ source (excluding node_modules/dist/tiles/state)"
# state/ = sisu-nav-api runtime store (anchor-spot roses, #187) — box-owned.
rsync -az --delete -e "$RSYNC_SSH" \
  --exclude 'node_modules/' --exclude 'dist/' --exclude 'tiles/' --exclude 'state/' --exclude '.DS_Store' \
  "${REPO_ROOT}/sisu-nav/" "${USER}@${HOST}:${REMOTE_ROOT}/sisu-nav/"

if [[ "${1:-}" == "--secrets" ]]; then
  echo "==> pushing secrets.yaml + fresh .env"
  # scp/sftp against this TOS sshd closes the connection (custom sshd build,
  # sftp-server subsystem quirk) - rsync-over-ssh works fine, use that instead.
  "${REPO_ROOT}/scripts/gen-docker-env.sh" >/dev/null
  rsync -az -e "$RSYNC_SSH" "$SECRETS" "${USER}@${HOST}:${REMOTE_ROOT}/homeassistant/secrets.yaml"
  rsync -az -e "$RSYNC_SSH" "${REPO_ROOT}/homeassistant/.env" "${USER}@${HOST}:${REMOTE_ROOT}/homeassistant/.env"
  # rsync -a keeps the Mac's uid 501 + mode 600; sisu-nav-api reads (and the
  # harvest SecretField writes) secrets.yaml as container user node (uid
  # 1000) and crash-loops on EACCES otherwise (#187). Stay 600, owned by node.
  "${SSH_RUN[@]}" "chown 1000:1000 ${REMOTE_ROOT}/homeassistant/secrets.yaml ${REMOTE_ROOT}/homeassistant/.env && chmod 600 ${REMOTE_ROOT}/homeassistant/secrets.yaml ${REMOTE_ROOT}/homeassistant/.env"
fi

echo "==> done. Deployed to ${USER}@${HOST}:${REMOTE_ROOT}"
