#!/usr/bin/env bash
# Run scripts/emaax_bridge.py as a macOS LaunchAgent: starts at login, restarts
# after an exit (30 s throttle), logs to ~/Library/Logs/sisu-emaax-bridge.log.
#
# Usage: scripts/emaax-bridge-service.sh install | uninstall | status
#
# macOS attributes the agent to Python, not to the terminal that installed it,
# so the first run needs Python allowed under System Settings > Privacy &
# Security > Local Network (a Python upgrade can ask again). Input Monitoring
# only if the log reports the AT3 as not found while it is on USB. Do not run
# the bridge as an agent-harness service instead: that process tree has no
# Local Network grant (#321).
set -euo pipefail

LABEL=com.sisu.emaax-bridge
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$HOME/Library/Logs/sisu-emaax-bridge.log"
TARGET="gui/$(id -u)"

case "${1:-}" in
  install)
    py="$(command -v python3)" || { echo "python3 not found" >&2; exit 1; }
    pub="$(command -v mosquitto_pub)" || { echo "mosquitto_pub not found (brew install mosquitto)" >&2; exit 1; }
    mkdir -p "$(dirname "$PLIST")" "$(dirname "$LOG")"
    "$py" - "$PLIST" "$LABEL" "$py" "$REPO_ROOT" "$LOG" "$(dirname "$py"):$(dirname "$pub"):/usr/bin:/bin" <<'PY'
import plistlib, sys
plist, label, py, root, log, path = sys.argv[1:]
with open(plist, "wb") as f:
    plistlib.dump({
        "Label": label,
        "ProgramArguments": [py, "-u", f"{root}/scripts/emaax_bridge.py"],
        "WorkingDirectory": root,
        "EnvironmentVariables": {"PATH": path},
        "RunAtLoad": True,
        "KeepAlive": True,
        "ThrottleInterval": 30,
        "StandardOutPath": log,
        "StandardErrorPath": log,
    }, f)
PY
    launchctl bootout "$TARGET/$LABEL" 2>/dev/null || true
    launchctl bootstrap "$TARGET" "$PLIST"
    echo "installed $LABEL (log: $LOG)"
    ;;
  uninstall)
    launchctl bootout "$TARGET/$LABEL" 2>/dev/null || true
    rm -f "$PLIST"
    echo "removed $LABEL"
    ;;
  status)
    launchctl print "$TARGET/$LABEL" 2>/dev/null \
      | grep -E $'^\t(state|pid|runs|last exit code) = ' || echo "$LABEL not loaded"
    if [[ -f "$LOG" ]]; then tail -n 5 "$LOG"; fi
    ;;
  *)
    echo "usage: $0 install | uninstall | status" >&2
    exit 2
    ;;
esac
