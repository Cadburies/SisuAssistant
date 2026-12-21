#!/usr/bin/env bash
# ha/emaax — reach + read EMAAX › Dashboard. Mode: read.   Usage: index.sh [--open]
set -uo pipefail
FM_ID=ha/emaax
FM_MODE=read
source "$(dirname "$0")/../../_lib.sh"
URL="http://192.168.0.20:8123/lovelace-emaax/main"

need_tcp 192.168.0.20 8123 "HA Green"
[[ "${1:-}" == "--open" ]] && fm_open "$URL"

state=$(ha_state sensor.emaax_state)
echo "  sensor.emaax_state: $state"
case "$state" in
  "<missing>"|"<error>") fm_result "$FM_ID" unexpected "$state"; exit 1 ;;
  *) fm_result "$FM_ID" ok "$state"; exit 0 ;;
esac
