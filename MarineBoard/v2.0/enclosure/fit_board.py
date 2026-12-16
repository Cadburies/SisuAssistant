# Place the KiCad board STEP into the enclosure and report clearances.
#
# Export the board first (from the repo root):
#   /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb export step \
#     -o MarineBoard/v2.0/enclosure/MarineBoard-board.step --force --subst-models \
#     --user-origin 142.90x35.17mm \
#     -D KICAD10_3DMODEL_DIR=/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels \
#     -D KICAD9_3DMODEL_DIR=/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels \
#     -D KICAD_3RD_PARTY="$HOME/Documents/KiCad/10.0/3rdparty" \
#     MarineBoard/v2.0/motherboard/motherboard.kicad_pcb
#
# Then:
#   /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd MarineBoard/v2.0/enclosure/fit_board.py

import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
# Must match make_enclosure.py
WALL = 3.2
FLOOR = 2.8
LEFT = 20.0
FRONT = 34.0
BOARD_Y = 67.5
STANDOFF_H = 8.0
BOARD_X0 = WALL + LEFT
BOARD_Y0 = WALL + FRONT
BOARD_Z = FLOOR + STANDOFF_H
D5 = (35.35, 8.68)  # PCB-file offset from the board's min corner

# Two library WRL models are not seated on the board: the 3-way DB125
# (U7, U13) sits wholly below z 0, so KiCad draws it 9.4 mm under the
# board, and the XF-506P fuse clips (F1, F2) are centred on z 0, reaching
# 6.8 mm under it. Both parts are on the top side; leave them out of the
# underside clearance.
# STEP labels drop the ".5" (copies read "...W10.019"), so match the stem.
MISPLACED_MODELS = ("CONN-TH_3P-P3.50_L7.4-W10", "FUSE-TH_XF-506P")


def main():
    import Import

    enc = App.openDocument(os.path.join(HERE, "MarineBoard-enclosure.FCStd"))
    bottom = enc.getObject("Bottom").Shape.copy()
    lid = enc.getObject("Lid").Shape.copy()
    App.closeDocument(enc.Name)

    board_doc = App.newDocument("kicad")
    Import.insert(os.path.join(HERE, "MarineBoard-board.step"), "kicad")
    root = None
    parts = []
    for obj in board_doc.Objects:
        shape = getattr(obj, "Shape", None)
        if shape is None or shape.isNull():
            continue
        bb = shape.BoundBox
        if bb.XLength > 45 and bb.YLength > 60 and bb.ZLength > 8:
            root = obj
        elif shape.Solids and bb.XLength < 45:
            parts.append(obj)
    if root is None:
        raise RuntimeError("board assembly not found in the STEP")

    # STEP +Y is the KiCad 3D view's up (antenna). Translate only.
    # Mirroring Y lands the holes but puts the ESP32 at the wrong end.
    move = App.Vector(BOARD_X0, BOARD_Y0 + BOARD_Y, BOARD_Z)
    board = root.Shape.copy()
    board.translate(move)

    lowest = None
    for obj in parts:
        if obj.Label.startswith(MISPLACED_MODELS):
            continue
        bb = obj.Shape.BoundBox
        z = bb.ZMin + BOARD_Z
        if lowest is None or z < lowest[0]:
            lowest = (z, obj.Label, bb.Center.x + BOARD_X0, bb.Center.y + BOARD_Y0 + BOARD_Y)
    if lowest is None:
        raise RuntimeError("no board parts found in the STEP")
    gap = lowest[0] - FLOOR
    print("lowest underside part %s at z %.2f   floor z %.2f   clearance %.2f mm" % (
        lowest[1], lowest[0], FLOOR, gap))
    if gap < 1.0:
        raise RuntimeError("underside clearance is only %.2f mm" % gap)

    # Point just under the lowest part, and one in the floor skin. A full
    # boolean of the KiCad assembly is too heavy for this check.
    under = App.Vector(lowest[2], lowest[3], FLOOR + gap / 2.0)
    skin = App.Vector(lowest[2], lowest[3], FLOOR / 2.0)
    if bottom.isInside(under, 0.05, True):
        raise RuntimeError("the lowest part occupies solid plastic at %s" % under)
    if not bottom.isInside(skin, 0.05, True):
        raise RuntimeError("floor missing under the lowest part")
    print("underside parts are above the floor")

    # The WS2812B-2020 body, 2.0 x 2.0 x 0.84 mm, on the D5 footprint centre,
    # so the fit file shows where the lid light pipe lands.
    d5x = BOARD_X0 + D5[0]
    d5y = BOARD_Y0 + (BOARD_Y - D5[1])
    d5 = Part.makeBox(2.0, 2.0, 0.84, App.Vector(d5x - 1.0, d5y - 1.0, BOARD_Z + 1.51))

    fit = App.newDocument("EnclosureFit")
    b = fit.addObject("Part::Feature", "Bottom")
    b.Shape = bottom
    l = fit.addObject("Part::Feature", "Lid")
    l.Shape = lid
    k = fit.addObject("Part::Feature", "KiCad_board")
    k.Shape = board
    led = fit.addObject("Part::Feature", "D5_status_LED")
    led.Shape = d5
    for obj, color in (
        (b, (0.55, 0.32, 0.12)),
        (l, (0.95, 0.82, 0.15)),
        (k, (0.15, 0.55, 0.30)),
        (led, (0.95, 0.95, 0.95)),
    ):
        try:
            obj.ViewObject.ShapeColor = color
        except Exception:
            pass
    try:
        l.ViewObject.Transparency = 60
    except Exception:
        pass
    fit_path = os.path.join(HERE, "MarineBoard-enclosure-fit.FCStd")
    fit.saveAs(fit_path)
    print("saved", fit_path)


main()
