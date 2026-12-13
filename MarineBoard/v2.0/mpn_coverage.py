#!/usr/bin/env python3
"""Count BOM part-number coverage on the v2.0 Marine Board projects.

Reads every schematic in MarineBoard/v2.0/ (motherboard sheets and the four
daughters) and reports, per board, how many in-BOM parts carry both MPN and
Manufacturer. A part with in_bom = no is not counted: mounting holes, bare test
pads, solder jumpers and light-pipe holes are not bought parts.

Usage: python3 MarineBoard/v2.0/mpn_coverage.py [--list-missing]
Exit 0 when every in-BOM part is covered, 1 when some are missing.
"""

from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse(path: Path):
    """Minimal s-expression reader: returns the tree as nested lists."""
    text = path.read_text()
    n = len(text)

    def skip(i: int) -> int:
        while i < n and text[i] in " \t\r\n":
            i += 1
        return i

    def node(i):
        i = skip(i)
        if text[i] == '"':
            j, buf = i + 1, []
            while j < n:
                if text[j] == "\\":
                    buf.append(text[j + 1])
                    j += 2
                    continue
                if text[j] == '"':
                    return "".join(buf), j + 1
                buf.append(text[j])
                j += 1
            raise ValueError(f"{path}: unterminated string")
        if text[i] == "(":
            i += 1
            items = []
            while True:
                i = skip(i)
                if text[i] == ")":
                    return items, i + 1
                value, i = node(i)
                items.append(value)
        j = i
        while j < n and text[j] not in " \t\r\n()":
            j += 1
        return text[i:j], j

    return node(0)[0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def parts(path: Path):
    """Yield (ref, value, footprint, mpn, manufacturer, in_bom) once per reference.

    A multi-unit symbol (for example the 74LVC1G123 drawn as two units) appears
    once per unit in the file but is one part on the BOM, so it is yielded once.
    """
    seen = set()
    for sym in kids(parse(path), "symbol"):
        if not kids(sym, "lib_id"):
            continue  # a lib_symbols definition, not a placed part
        props = {c[1]: c[2] for c in kids(sym, "property") if len(c) >= 3}
        ref = props.get("Reference", "")
        if not ref or ref.startswith("#") or ref in seen:
            continue
        seen.add(ref)
        in_bom = kids(sym, "in_bom")
        yield (ref, props.get("Value", ""), props.get("Footprint", ""),
               props.get("MPN", ""),
               props.get("Manufacturer") or props.get("MANUFACTURER", ""),
               in_bom[0][1] if in_bom else "yes")


def boards():
    found = sorted(glob.glob(str(ROOT / "motherboard" / "sheets" / "*.kicad_sch")))
    found += sorted(glob.glob(str(ROOT / "daughter-*" / "*.kicad_sch")))
    grouped = {}
    for f in found:
        path = Path(f)
        board = "motherboard" if path.parent.name == "sheets" else path.parent.name
        grouped.setdefault(board, []).append(path)
    return grouped


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-missing", action="store_true", help="print each uncovered part")
    args = ap.parse_args()

    total = covered = 0
    missing_rows = []
    for board, files in sorted(boards().items()):
        rows = [r for f in files for r in parts(f) if r[5] == "yes"]
        ok = [r for r in rows if r[3] and r[4]]
        total += len(rows)
        covered += len(ok)
        print(f"{board:26} {len(ok):4d} / {len(rows):4d} in-BOM parts have MPN + Manufacturer")
        missing_rows += [(board, r) for r in rows if not (r[3] and r[4])]

    pct = 100.0 * covered / total if total else 100.0
    print(f"{'TOTAL':26} {covered:4d} / {total:4d} ({pct:.1f}%)")
    if args.list_missing:
        for board, (ref, value, fp, _mpn, _mfr, _ib) in missing_rows:
            print(f"  {board:24} {ref:5} {value:26} {fp}")
    return 0 if covered == total else 1


if __name__ == "__main__":
    sys.exit(main())
