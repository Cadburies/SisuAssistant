---
name: verify-schematic
description: Check a KiCad 10 symbol, schematic, or board with kicad-cli after a Sisu schematic change, and re-export the schematic PDF. Use when a .kicad_sym, .kicad_sch, or .kicad_pcb was edited.
---

# Check a KiCad schematic

Use this after [create-symbol](../create-symbol/SKILL.md) or any edit to a sheet. The binary, the library nicknames, and the files the script refuses to write are in the [folder README](../README.md).

## A new symbol

```bash
python3 MarineBoard/v2.0/kicad-skills/scripts/kicad_sym.py check MarineBoard/v2.0/Lib/Sisu.kicad_sym PART
```

Read the lines it prints. `pin_not_connected` and `power_pin_not_driven` on that lone copy mean KiCad loaded the pins. `lib_symbol_issues` on that copy means the throwaway sheet has no symbol library table. The main project table already has `Sisu`. Any other ERC error means the symbol is wrong. Fix the pin table and `build` again. A pin connection point off the 2.54 mm grid makes `check` exit 1.

Open the SVG path it prints. A pin on the wrong side is fixed in the pin table, then built again.

## A sheet

```bash
python3 MarineBoard/v2.0/kicad-skills/scripts/kicad_sym.py project-check path/to/sheet.kicad_sch --pcb path/to/board.kicad_pcb
```

Exit 0 means ERC and DRC reported nothing at error or warning level, and every reference is annotated. The same unit of a reference twice is a duplicate. Two units of one reference are one part. Exit 1 means KiCad ran and found violations, or a reference is duplicated or still ends in `?`. Read them. The command writes its reports under a temp directory and does not save the board.

An ERC warning is a question. `pin_to_pin` on a pin tied to ground on purpose is not a reason to delete that tie.

Close KiCad first when the script exits 2 because of a `~` lock file. A save from the open session writes the file it has in memory back over a script edit.

## The PDF

Every board keeps `docs/<board>-schematic.pdf`. After a sheet edit passes, write it again from the root sheet:

```bash
python3 MarineBoard/v2.0/kicad-skills/scripts/kicad_sym.py pdf path/to/board.kicad_sch
```

Commit it with the sheet and list it in the issue's Touches; it is binary, so stage it by path. `verify.sh` exports a fresh PDF whenever a v2.0 schematic or schematic PDF changes and compares it with the committed file byte for byte, apart from the export timestamp, so a moved wire counts too. A stale or missing PDF fails, and the message gives this command. `pdf --check` runs the same comparison by hand.
