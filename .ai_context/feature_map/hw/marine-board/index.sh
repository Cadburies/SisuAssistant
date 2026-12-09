#!/usr/bin/env bash
# hw/marine-board — Marine Board › Overview. Documentation only (no live endpoint). Mode: read.
set -uo pipefail
FM_ID=hw/marine-board
FM_MODE=read
source "$(dirname "$0")/../../_lib.sh"
for f in 'MarineBoard/v2.0/Technical Specs.md' 'MarineBoard/v2.0/motherboard/motherboard.kicad_sch' 'MarineBoard/v1.00/MarineBoard.kicad_sch'; do [[ -e "$FM_ROOT/$f" ]] || { fm_result "$FM_ID" unexpected "missing $f"; exit 1; }; echo "  $f"; done
fm_result "$FM_ID" ok "source docs present"; exit 0
