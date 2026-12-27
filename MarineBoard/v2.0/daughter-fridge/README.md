# Fridge daughter board

A small board that sits beside a [Marine Board](../../README.md) and runs the National Luna Weekender fridge: Danfoss BD35F compressor, 101N0500 electronic unit. It plugs into the Marine Board's CN4 header with one 10-pin JST GH cable.

It adds what the Marine Board cannot do for this fridge on its own:

- four compressor speeds, 2,000 to 3,500 rpm, instead of full speed or stop
- an input for the Danfoss fault lamp output
- a hardware watchdog, so a hung ESP32 cannot hold the compressor stopped
- a second temperature probe bus with a protected supply

A dead ESP32 still leaves the compressor running at 3,500 rpm.

**Status:** schematic draft 0.1, not reviewed (#229). Start with [technical spec.md](technical%20spec.md), then the [schematic PDF](docs/daughter-fridge-schematic.pdf).

## Files

| File | What |
|---|---|
| [technical spec.md](technical%20spec.md) | The plan: gaps, connector, circuit blocks, tools, phases, decisions |
| `daughter-fridge.kicad_pro` | KiCad 10 project |
| `daughter-fridge.kicad_sch` | Schematic, draft 0.1. Hand-edited in KiCad, so it is the source |
| [`draft_nets.py`](draft_nets.py) | Net table of the last generated draft. Stale: never regenerate the sheet from it |
| [`docs/daughter-fridge-schematic.pdf`](docs/daughter-fridge-schematic.pdf) | PDF of the current sheet |
| `daughter-fridge.kicad_pcb` | Board, two layers, parts placed for routing (#318). Routing is the owner's (#271) |
| `daughter-fridge.kicad_dru` | Isolation rule and PCBWay rules |
| `sym-lib-table`, `fp-lib-table` | Point at [`../Lib`](../Lib), shared with the Marine Board |

## Checks

Run from the repo root:

```bash
python3 MarineBoard/v2.0/kicad-skills/scripts/kicad_sym.py project-check MarineBoard/v2.0/daughter-fridge/daughter-fridge.kicad_sch --pcb MarineBoard/v2.0/daughter-fridge/daughter-fridge.kicad_pcb
python3 MarineBoard/v2.0/kicad-skills/scripts/kicad_sym.py pdf MarineBoard/v2.0/daughter-fridge/daughter-fridge.kicad_sch
```

The first runs ERC and DRC. ERC is clean. DRC fails until the layout is finished (#271) and lists more than unrouted connections, but `project-check` prints only the first 20 items. For the full list, use the DRC dialog in KiCad or `kicad-cli pcb drc --severity-all --schematic-parity -o drc.rpt MarineBoard/v2.0/daughter-fridge/daughter-fridge.kicad_pcb`. The second rewrites the PDF after a sheet edit.
