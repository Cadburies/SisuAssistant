# Place the KiCad board STEPs into each enclosure and report clearances.
#
# Export the boards first (from the repo root), same user origin as the
# motherboard min corner so every STEP shares one XY frame:
#   /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb export step \
#     -o <out>.step --force --subst-models \
#     --user-origin 142.90x35.17mm \
#     -D KICAD10_3DMODEL_DIR=/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels \
#     -D KICAD9_3DMODEL_DIR=/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels \
#     -D KICAD_3RD_PARTY="$HOME/Documents/KiCad/10.0/3rdparty" \
#     <board>.kicad_pcb
#
# Then:
#   /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd MarineBoard/v2.0/enclosure/fit_board.py
#
# Each fit document has the enclosure, the motherboard, and the role
# daughters as separate objects. In FreeCAD, select a daughter in the tree
# and press Space to toggle visibility so panel holes line up against the
# PCB terminals. The three standard daughters occupy the same XY — leave
# only one visible. The watermaker daughter is only in the watermaker fit.

import math
import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
WM_DIR = os.path.normpath(os.path.join(HERE, "..", "daughter-watermaker", "enclosure"))
# Must match make_enclosure.py
WALL = 3.2
FLOOR = 2.8
BOARD_Y = 67.5
STANDOFF_H = 8.0
DAUGHTER_GAP = 11.0
BOARD_T = 1.6
D5 = (35.35, 8.68)  # PCB-file offset from the board's min corner
MB_STEP = os.path.join(HERE, "MarineBoard-board.step")


def board_origin(left, front):
    board_x0 = WALL + left
    board_y0 = WALL + front
    board_z = FLOOR + STANDOFF_H
    daughter_z = board_z + BOARD_T + DAUGHTER_GAP
    return board_x0, board_y0, board_z, daughter_z


def pick_root(doc):
    root = None
    best = -1
    parts = []
    for obj in doc.Objects:
        shape = getattr(obj, "Shape", None)
        if shape is None or shape.isNull():
            continue
        bb = shape.BoundBox
        if not math.isfinite(bb.XLength) or bb.XLength > 400 or bb.YLength > 400:
            continue
        nsol = len(shape.Solids) if shape.Solids else 0
        if nsol > best and bb.XLength > 40 and bb.YLength > 40:
            root = obj
            best = nsol
        elif nsol and bb.XLength < 45:
            parts.append(obj)
    if root is None:
        raise RuntimeError("board assembly not found in the STEP")
    return root, parts


def load_board(path):
    import Import
    if "kicad" in App.listDocuments():
        App.closeDocument("kicad")
    doc = App.newDocument("kicad")
    Import.insert(path, "kicad")
    root, parts = pick_root(doc)
    shape = root.Shape.copy()
    part_shapes = [(obj.Label, obj.Shape.copy()) for obj in parts]
    App.closeDocument(doc.Name)
    return shape, part_shapes


def check_underside(bottom, parts, board_x0, board_y0, board_z):
    lowest = None
    for label, shape in parts:
        bb = shape.BoundBox
        z = bb.ZMin + board_z
        if lowest is None or z < lowest[0]:
            lowest = (z, label, bb.Center.x + board_x0, bb.Center.y + board_y0 + BOARD_Y)
    if lowest is None:
        raise RuntimeError("no board parts found in the STEP")
    gap = lowest[0] - FLOOR
    print("lowest underside part %s at z %.2f   floor z %.2f   clearance %.2f mm" % (
        lowest[1], lowest[0], FLOOR, gap))
    if gap < 1.0:
        raise RuntimeError("underside clearance is only %.2f mm" % gap)
    under = App.Vector(lowest[2], lowest[3], FLOOR + gap / 2.0)
    skin = App.Vector(lowest[2], lowest[3], FLOOR / 2.0)
    if bottom.isInside(under, 0.05, True):
        raise RuntimeError("the lowest part occupies solid plastic at %s" % under)
    if not bottom.isInside(skin, 0.05, True):
        raise RuntimeError("floor missing under the lowest part")
    print("underside parts are above the floor")


def add_colored(doc, name, shape, color, transparency=0, visible=True):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    try:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
        obj.ViewObject.Visibility = visible
    except Exception:
        pass
    return obj


def place_step(shape, board_x0, board_y0, z):
    moved = shape.copy()
    moved.translate(App.Vector(board_x0, board_y0 + BOARD_Y, z))
    return moved


def make_fit(enc_path, out_path, left, front, daughters, check_mb_underside=True):
    import Import

    board_x0, board_y0, board_z, daughter_z = board_origin(left, front)
    enc = App.openDocument(enc_path)
    bottom = enc.getObject("Bottom").Shape.copy()
    lid = enc.getObject("Lid").Shape.copy()
    App.closeDocument(enc.Name)

    mb_shape, mb_parts = load_board(MB_STEP)
    board = place_step(mb_shape, board_x0, board_y0, board_z)
    if check_mb_underside:
        check_underside(bottom, mb_parts, board_x0, board_y0, board_z)

    d5x = board_x0 + D5[0]
    d5y = board_y0 + (BOARD_Y - D5[1])
    d5 = Part.makeBox(2.0, 2.0, 0.84, App.Vector(d5x - 1.0, d5y - 1.0, board_z + 1.51))

    fit = App.newDocument(os.path.splitext(os.path.basename(out_path))[0])
    add_colored(fit, "Bottom", bottom, (0.55, 0.32, 0.12))
    add_colored(fit, "Lid", lid, (0.95, 0.82, 0.15), transparency=60)
    add_colored(fit, "Motherboard", board, (0.15, 0.55, 0.30), transparency=20)
    add_colored(fit, "D5_status_LED", d5, (0.95, 0.95, 0.95))
    for name, path, visible in daughters:
        if not os.path.isfile(path):
            raise RuntimeError("missing board STEP %s" % path)
        shape, _parts = load_board(path)
        placed = place_step(shape, board_x0, board_y0, daughter_z)
        add_colored(fit, name, placed, (0.15, 0.35, 0.60), transparency=35, visible=visible)
        print("placed %s  visible=%s" % (name, visible))
    fit.saveAs(out_path)
    print("saved", out_path)
    App.closeDocument(fit.Name)


def main():
    make_fit(
        os.path.join(HERE, "MarineBoard-enclosure.FCStd"),
        os.path.join(HERE, "MarineBoard-enclosure-fit.FCStd"),
        left=20.0,
        front=34.0,
        daughters=(
            ("Daughter_alternator", os.path.join(HERE, "daughter-alternator.step"), False),
            ("Daughter_levels", os.path.join(HERE, "daughter-levels.step"), False),
            ("Daughter_fridge", os.path.join(HERE, "daughter-fridge.step"), False),
        ),
    )
    make_fit(
        os.path.join(WM_DIR, "Watermaker-enclosure.FCStd"),
        os.path.join(WM_DIR, "Watermaker-enclosure-fit.FCStd"),
        left=34.0,
        front=96.0,
        daughters=(
            ("Daughter_watermaker", os.path.join(WM_DIR, "daughter-watermaker.step"), True),
        ),
    )


main()
