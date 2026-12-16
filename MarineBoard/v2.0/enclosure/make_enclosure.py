# Marine Board enclosure — FreeCAD 1.0
#
# Two printed parts, same split as the PCBWay box in
# MarineBoard/v1.00/PCBWay delivery 2026-08-15/
# Enclosure Design File (superseded)/:
#   bottom — the board screws to bosses in the floor
#   lid    — drops on, four corner screws
#
# FreeCAD +Y is north, the top of the KiCad 3D view (ESP32 antenna).
# The v2.0 motherboard (52.25 x 67.5 mm) carries one role daughter stacked
# DAUGHTER_GAP above it on four M3 standoffs (daughter-interface.md §6).
# Connectors are on the west and south walls only: the antenna overhangs the
# north edge and the J1 ribbon loops in the east gutter.
# KiCad's file +Y points south. Board features are stored after fy().
# Do not mirror the STEP: that puts the ESP32 at the south end.
# There is no USB-C cutout: the first flash is done with the board out,
# and later updates are OTA.
#
# Rebuild:
#   /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd MarineBoard/v2.0/enclosure/make_enclosure.py
#
# Assumptions, change the constants and rebuild if a real connector differs:
#   EW-LP20 panel front-mount: double-D hole 22.5 mm +0.2, flats 20.0 +0.2, datasheet EW-LP20L
#   M12 5-pin and 12G 4-pin sockets: 12 mm panel hole, modelled at 12.4 mm
#   Panel holes: one LP20-3 (double-D), one M12-5, three 12G-4.
#   EW-LP20 body behind the panel: LP20_DEPTH, not on the listing; checked
#   against the south gutter so it stops short of the board stack.
#   Female plugs ship inserted (no wires) but are not modelled.
#   Legends are laser-marked from MarineBoard-enclosure-{west,south,east}.ai;
#   ENGRAVE_LEGENDS stays False so the walls are flat. Those files were drawn
#   for the v1.9 holes; redraw them to the CONNECTORS below before an order.
#   M12 flange screws are not modelled (the bolt pattern is not on the listing)
#   2.0 mm round silicone cord in the lid groove
#   M3 self-tapping screws, blind holes, so nothing pierces the floor

import math
import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
# Heavy face: PCBWay needs printed text strokes and depth of 0.7 mm or more.
# Arial Black at a 3.5 mm cap height clears that except at corners and stroke ends.
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"

# Board, from v2.0/motherboard/motherboard.kicad_pcb Edge.Cuts. Origin is the
# min corner, (142.90, 35.17) in the PCB file; positions below are relative.
# fy() flips the file's Y so FreeCAD +Y matches the KiCad 3D view.
BOARD_X = 52.25
BOARD_Y = 67.5
BOARD_T = 1.6


def fy(file_y):
    return BOARD_Y - file_y


H1 = (3.50, fy(3.58))
H2 = (48.70, fy(3.55))
H3 = (48.70, fy(63.95))
H4 = (3.55, fy(63.98))
# Motherboard WS2812 D5 at (178.25, 43.85); every daughter's LP1 hole is on
# the same centre, so the lid rod passes through the daughter to the LED.
D5 = (35.35, fy(8.68))
HOLES = (H1, H2, H3, H4)

# Clearance from the inner wall to the board edge.
LEFT = 20.0     # west: motherboard U13 1-Wire, U7 CAN; daughter terminals
RIGHT = 18.0    # east: J1 ribbon, mated IDC sockets plus the fold between the boards
FRONT = 34.0    # south: battery U5, shunt U4, alternator field; LP20 body + wiring room
BACK = 14.0     # north: the ESP32 module's antenna overhangs the edge by 6.3 mm

WALL = 3.2
FLOOR = 2.8
INNER_H = 41.0
SHELL_R = 6.5
# The v2.0 underside has only THT leads (1.9 mm) and small SMD parts. 8 mm
# leaves 6 mm under the leads and keeps plastic under the 5 mm pilot.
STANDOFF_H = 8.0
STANDOFF_OD = 8.0
BOARD_PILOT_D = 2.7    # M3 thread-forming
BOARD_PILOT_DEPTH = 5.0

# Cord sits in a ledge just inside the wall, inboard of the corner screws.
LEDGE_W = 13.5
LEDGE_H = 4.0
GROOVE_INSET = 13.5    # from the outside face to the outer edge of the groove
GROOVE_W = 2.0
GROOVE_D = 1.3         # 2.0 mm cord stands proud by about 0.7 mm

LID_T = 3.2
LIP_GAP = 0.45
LIP_T = 1.5
LIP_H = 2.6

# Corner screws, in the solid corner, outside the cord.
SCREW_XY_INSET = 7.0
POST_R = 4.5
LID_CLEAR_D = 3.4
LID_BORE_D = 6.2
LID_BORE_H = 1.8
POST_PILOT_D = 2.6
POST_PILOT_DEPTH = 9.0

# Stack above the motherboard, from the v2.0 board models. A daughter's
# THT leads reach DAUGHTER_LEADS below it, so its terminals must sit over
# motherboard parts lower than DAUGHTER_GAP - DAUGHTER_LEADS - 1 mm.
MB_PARTS_H = 9.2        # J1 header; terminals and F1/F2 fuse clips reach 8.5-8.6
DAUGHTER_GAP = 11.0     # motherboard top to daughter bottom (daughter-interface.md §6)
DAUGHTER_PARTS_H = 10.0  # alternator CN2 (Phoenix MKDSN 1,5/2-5,08)
DAUGHTER_LEADS = 3.5
J1_H = 9.2              # J1 header above a daughter, under the light-pipe boss

# (legend lines, wall, position, diameter, legend side, body diameter)
# south position is board X. west position is board Y (north +).
# Body diameter is the widest nut or flange on either side of the wall:
# 12G nut about 18, M12 rear flange 20, LP20 front flange up to about 30.
# Neighbours on a wall keep 1 mm between bodies (v1.9 kept a 20 mm pitch).
# One pin name per line, first pin on top. The legend sits above the hole,
# or beside it (facing the wall) where the wall above is too short.
# Each hole faces the terminal it serves (PCB file coordinates, board-relative):
#   TMP/RPM/ENBL  motherboard U13 1-Wire (y 12.53) and alternator daughter U13
#                 RPM/ENBL, suggested at y 23.85 on the daughter's west edge;
#                 20 mm north of CAN, so it sits nearer U13
#   CAN           motherboard U7 (y 35.08)
#   LVL2/+12V/LVL1 levels daughter loop terminals, suggested at y 50-60 west
#   GND/+12V/PWM  motherboard U5 battery (x 12.41) and alternator daughter CN2
#                 field, suggested at x 25 on the daughter's south edge
#   SH-/SH+       motherboard U4 shunt (x 41.35), 25 mm east of the LP20
CONNECTORS = (
    (("TMP", "RPM", "ENBL"), "west", fy(15.10), 12.4, "above", 18.0),
    (("CAN",), "west", fy(35.10), 12.4, "above", 20.0),             # M12
    (("LVL2", "+12V", "LVL1"), "west", fy(55.50), 12.4, "above", 18.0),
    (("GND", "+12V", "PWM"), "south", 18.00, 22.7, "left", 30.0),   # LP20
    (("SH-", "SH+"), "south", 43.00, 12.4, "above", 18.0),
)
CONN_Z = 20.0
LABEL_SIZE = 3.5       # cap height
LABEL_PITCH = 4.4      # baseline to baseline
LABEL_DEPTH = 0.8
LABEL_GAP = 1.0        # hole edge to legend, above
LABEL_SIDE_GAP = 4.0   # hole edge to legend, right; clears a front flange up to ~30 mm (LP20 flange not modelled)
# PCBWay (C-1P20W831004A, 16 Nov 2026) laser-marks the legends from the
# MarineBoard-enclosure-{west,south,east}.ai files, so the walls stay flat.
# Set True only to cut the legends into the plastic again.
ENGRAVE_LEGENDS = False
# EW-LP20L panel cutout (datasheet): Ø22.5 +0.2 with two flats 20.0 +0.2
# apart, so the socket cannot turn. The datasheet draws the flats top and
# bottom with the socket logo up, so here they are horizontal (parallel to
# the floor and lid). Both are modelled at the top of the tolerance.
LP20_MIN_DIA = 20.0    # any hole this big or bigger is the LP20
LP20_FLATS = 20.2
LP20_DEPTH = 24.0      # body behind the wall; assumption, not on the listing
# U5 and U4 overhang the board's south edge by 1.8 mm; the LP20's wires need
# room to bend between its rear and those terminals.
SOUTH_TERMINAL_OVERHANG = 1.8
WIRE_BEND = 8.0

LIGHT_D = 5.2
LIGHT_BOSS_OD = 9.0
LIGHT_BOSS_H = 8.0
LIGHT_CB_D = 10.0
LIGHT_CB_H = 1.4
LED_ABOVE_BOARD = 0.9

# Lid ribs: a 2 x 2 grid under the lid, inside the locating lip, so the flat
# lid stays flat on the cord seal after printing and shipping.
LID_RIB_T = 2.0
LID_RIB_H = 5.0
# Tallest part in the stack: the daughter's terminals. The connector bodies
# reach CONN_Z plus half the largest hole.
MB_TOP_Z = FLOOR + STANDOFF_H + BOARD_T
DAUGHTER_Z = MB_TOP_Z + DAUGHTER_GAP
DAUGHTER_TOP_Z = DAUGHTER_Z + BOARD_T
BOARD_PARTS_TOP_Z = DAUGHTER_TOP_Z + DAUGHTER_PARTS_H
if DAUGHTER_GAP < MB_PARTS_H + 1.0:
    raise RuntimeError("daughter sits within 1 mm of the motherboard's tallest parts")

# Mounting flanges along the outside of the north and south (long) walls, at
# floor level. Holes sit near the ends, clear of the south-wall plugs.
FLANGE_T = 4.0
FLANGE_W = 14.0        # out from the wall face
FLANGE_R = 4.0
MOUNT_D = 4.5          # M4 or #8 clearance
MOUNT_FROM_END = 15.0  # hole centre from the box's east/west face

INNER_X = LEFT + BOARD_X + RIGHT
INNER_Y = FRONT + BOARD_Y + BACK
OUTER_X = INNER_X + 2 * WALL
OUTER_Y = INNER_Y + 2 * WALL
BODY_Z = FLOOR + INNER_H
BOARD_X0 = WALL + LEFT
BOARD_Y0 = WALL + FRONT


def v(x, y, z=0.0):
    return App.Vector(x, y, z)


def rounded_rect_face(x, y, w, h, r, z=0.0):
    r = min(r, w / 2.0 - 0.05, h / 2.0 - 0.05)
    if r < 0.2:
        wire = Part.makePolygon([
            v(x, y, z), v(x + w, y, z), v(x + w, y + h, z), v(x, y + h, z), v(x, y, z)
        ])
        return Part.Face(wire)

    def arc(cx, cy, a0, a1):
        mid = (a0 + a1) / 2.0

        def pt(a):
            return v(cx + r * math.cos(a), cy + r * math.sin(a), z)

        return Part.Arc(pt(a0), pt(mid), pt(a1)).toShape()

    shapes = [
        Part.makeLine(v(x + r, y, z), v(x + w - r, y, z)),
        arc(x + w - r, y + r, -math.pi / 2, 0),
        Part.makeLine(v(x + w, y + r, z), v(x + w, y + h - r, z)),
        arc(x + w - r, y + h - r, 0, math.pi / 2),
        Part.makeLine(v(x + w - r, y + h, z), v(x + r, y + h, z)),
        arc(x + r, y + h - r, math.pi / 2, math.pi),
        Part.makeLine(v(x, y + h - r, z), v(x, y + r, z)),
        arc(x + r, y + r, math.pi, 3 * math.pi / 2),
    ]
    wire = Part.Wire(shapes)
    if not wire.isClosed():
        raise RuntimeError("rounded rect did not close")
    return Part.Face(wire)


def prism(x, y, w, h, z0, z1, r):
    face = rounded_rect_face(x, y, w, h, r, z0)
    return face.extrude(v(0, 0, z1 - z0))


def ring(x, y, w, h, z0, height, outer_r, inset_a, inset_b):
    outer = prism(
        x + inset_a, y + inset_a, w - 2 * inset_a, h - 2 * inset_a,
        z0, z0 + height, max(0.4, outer_r - inset_a),
    )
    inner = prism(
        x + inset_b, y + inset_b, w - 2 * inset_b, h - 2 * inset_b,
        z0 - 0.2, z0 + height + 0.2, max(0.4, outer_r - inset_b),
    )
    return outer.cut(inner)


def add(doc, name, shape):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    return obj


def shapestring(doc, text, size):
    import Draft
    obj = Draft.make_shapestring(String=text, FontFile=FONT, Size=size, Tracking=0)
    doc.recompute()
    shape = obj.Shape.copy()
    doc.removeObject(obj.Name)
    if shape.isNull() or len(shape.Faces) == 0:
        raise RuntimeError("label failed: %s" % text)
    return shape


def legend_stack(doc, lines):
    """Lines centered on x = 0, first line on top, bottom of the stack at y = 0."""
    faces = []
    for i, text in enumerate(lines):
        line = shapestring(doc, text, LABEL_SIZE)
        bb = line.BoundBox
        line.translate(v(-(bb.XMin + bb.XMax) / 2.0, -i * LABEL_PITCH, -bb.ZMin))
        faces.extend(line.Faces)
    shape = Part.makeCompound(faces)
    shape.translate(v(0, -shape.BoundBox.YMin, 0))
    return shape


def outside_label(doc, lines, wall, cx, cy, hole_d, side):
    """Legend on the outer face, upright with the lid up, reading left to right."""
    shape = legend_stack(doc, lines)
    width = shape.BoundBox.XLength
    height = shape.BoundBox.YLength
    if side == "above":
        z0 = CONN_Z + hole_d / 2.0 + LABEL_GAP
    elif side in ("right", "left"):
        sign = 1.0 if side == "right" else -1.0
        shape.translate(v(sign * (hole_d / 2.0 + LABEL_SIDE_GAP + width / 2.0), 0, 0))
        z0 = CONN_Z - height / 2.0
    else:
        raise RuntimeError("unknown legend side %s" % side)
    shape.rotate(v(0, 0, 0), v(1, 0, 0), 90)
    depth = LABEL_DEPTH
    if wall == "south":
        shape.translate(v(cx, -0.2, z0))
        solid = shape.extrude(v(0, depth + 0.2, 0))
    elif wall == "east":
        shape.rotate(v(0, 0, 0), v(0, 0, 1), 90)
        shape.translate(v(OUTER_X + 0.2, cy, z0))
        solid = shape.extrude(v(-(depth + 0.2), 0, 0))
    elif wall == "west":
        shape.rotate(v(0, 0, 0), v(0, 0, 1), -90)
        shape.translate(v(-0.2, cy, z0))
        solid = shape.extrude(v(depth + 0.2, 0, 0))
    else:
        raise RuntimeError("no outside face for %s" % wall)
    if z0 + height > BODY_Z - 1.0:
        raise RuntimeError("label %s hits the lid rim" % "/".join(lines))
    return solid


def screw_points():
    return (
        (SCREW_XY_INSET, SCREW_XY_INSET),
        (OUTER_X - SCREW_XY_INSET, SCREW_XY_INSET),
        (OUTER_X - SCREW_XY_INSET, OUTER_Y - SCREW_XY_INSET),
        (SCREW_XY_INSET, OUTER_Y - SCREW_XY_INSET),
    )


def mount_points():
    mid = -FLANGE_W / 2.0
    return (
        (MOUNT_FROM_END, mid),
        (OUTER_X - MOUNT_FROM_END, mid),
        (MOUNT_FROM_END, OUTER_Y - mid),
        (OUTER_X - MOUNT_FROM_END, OUTER_Y - mid),
    )


def require_inside(shape, point, expect, label):
    hit = shape.isInside(v(*point), 0.08, True)
    if hit != expect:
        raise RuntimeError("%s: inside=%s, wanted %s at %s" % (label, hit, expect, point))


def build():
    doc = App.newDocument("MarineBoardEnclosure")

    body = prism(0, 0, OUTER_X, OUTER_Y, 0, BODY_Z, SHELL_R)
    # The flange strips run into the wall footprint; the cavity cut below
    # clears whatever lands inside. They reach 20 mm under the box so their
    # inner corners sit inside the floor and leave no notch at the box corner.
    for y0 in (-FLANGE_W, OUTER_Y - 20.0):
        body = body.fuse(prism(0, y0, OUTER_X, FLANGE_W + 20.0, 0, FLANGE_T, FLANGE_R))
    cavity = prism(WALL, WALL, INNER_X, INNER_Y, FLOOR, BODY_Z + 1, 3.0)
    body = body.cut(cavity)

    for cx, cy in screw_points():
        body = body.fuse(Part.makeCylinder(POST_R, BODY_Z - FLOOR, v(cx, cy, FLOOR)))

    ledge_outer = prism(WALL, WALL, INNER_X, INNER_Y, BODY_Z - LEDGE_H, BODY_Z, 2.5)
    ledge_inner = prism(
        WALL + LEDGE_W, WALL + LEDGE_W,
        INNER_X - 2 * LEDGE_W, INNER_Y - 2 * LEDGE_W,
        BODY_Z - LEDGE_H - 0.2, BODY_Z + 0.2, 1.5,
    )
    body = body.fuse(ledge_outer.cut(ledge_inner))

    groove = ring(
        0, 0, OUTER_X, OUTER_Y, BODY_Z - GROOVE_D, GROOVE_D + 0.4,
        SHELL_R, GROOVE_INSET, GROOVE_INSET + GROOVE_W,
    )
    body = body.cut(groove)

    for mx, my in mount_points():
        body = body.cut(Part.makeCylinder(MOUNT_D / 2.0, FLANGE_T + 2.0, v(mx, my, -1.0)))

    for cx, cy in screw_points():
        pilot = Part.makeCylinder(POST_PILOT_D / 2.0, POST_PILOT_DEPTH + 0.2, v(cx, cy, BODY_Z - POST_PILOT_DEPTH))
        body = body.cut(pilot)

    for hx, hy in HOLES:
        cx = BOARD_X0 + hx
        cy = BOARD_Y0 + hy
        stand = Part.makeCylinder(STANDOFF_OD / 2.0, STANDOFF_H, v(cx, cy, FLOOR))
        pilot = Part.makeCylinder(
            BOARD_PILOT_D / 2.0, BOARD_PILOT_DEPTH + 0.2,
            v(cx, cy, FLOOR + STANDOFF_H - BOARD_PILOT_DEPTH),
        )
        body = body.fuse(stand).cut(pilot)

    placed = []
    for lines, wall, pos, dia, side, body_d in CONNECTORS:
        name = "/".join(lines)
        if wall == "south":
            cx, cy = BOARD_X0 + pos, 0.0
            hole = Part.makeCylinder(dia / 2.0, WALL + 2.0, v(cx, -1.0, CONN_Z), v(0, 1, 0))
            if dia >= LP20_MIN_DIA:
                if LP20_DEPTH + WIRE_BEND > FRONT - SOUTH_TERMINAL_OVERHANG:
                    raise RuntimeError("LP20 body leaves no wiring room before the south terminals")
                hole = hole.common(Part.makeBox(
                    dia + 2.0, WALL + 4.0, LP20_FLATS,
                    v(cx - dia / 2.0 - 1.0, -2.0, CONN_Z - LP20_FLATS / 2.0),
                ))
        elif wall == "east":
            cx, cy = OUTER_X, BOARD_Y0 + pos
            hole = Part.makeCylinder(dia / 2.0, WALL + 2.0, v(OUTER_X - WALL - 1.0, cy, CONN_Z), v(1, 0, 0))
        elif wall == "west":
            cx, cy = 0.0, BOARD_Y0 + pos
            hole = Part.makeCylinder(dia / 2.0, WALL + 2.0, v(-1.0, cy, CONN_Z), v(1, 0, 0))
        else:
            raise RuntimeError("unknown wall %s" % wall)
        body = body.cut(hole)
        label = outside_label(doc, lines, wall, cx, cy, dia, side)
        if ENGRAVE_LEGENDS:
            body = body.cut(label)
        # Hole and legend as rectangles on the wall: (along-wall min, max, z min, max).
        lb = label.BoundBox
        along = cx if wall == "south" else cy
        hole_box = (along - dia / 2.0, along + dia / 2.0, CONN_Z - dia / 2.0, CONN_Z + dia / 2.0)
        if wall == "south":
            label_box = (lb.XMin, lb.XMax, lb.ZMin, lb.ZMax)
        else:
            label_box = (lb.YMin, lb.YMax, lb.ZMin, lb.ZMax)
        placed.append((name, wall, cx, cy, dia, hole_box, label_box, body_d))
        print("HOLE %-16s %-5s at %.1f, %.1f   dia %.1f   legend %.1f x %.1f mm, %s" % (
            name, wall, cx, cy, dia, label_box[1] - label_box[0], label_box[3] - label_box[2], side))

    def box_gap(a, b):
        dx = max(a[0] - b[1], b[0] - a[1], 0.0)
        dz = max(a[2] - b[3], b[2] - a[3], 0.0)
        return math.hypot(dx, dz)

    for i, (n1, w1, x1, y1, d1, h1, l1, b1) in enumerate(placed):
        for n2, w2, x2, y2, d2, h2, l2, b2 in placed[i + 1:]:
            if w1 != w2:
                continue
            gap = math.hypot(x1 - x2, y1 - y2) - b1 / 2.0 - b2 / 2.0
            if gap < 1.0:
                raise RuntimeError("%s and %s nuts or flanges leave only %.1f mm" % (n1, n2, gap))
            if box_gap(l1, l2) < 1.0:
                raise RuntimeError("labels %s and %s overlap" % (n1, n2))
            if box_gap(l1, h2) < 1.0 or box_gap(l2, h1) < 1.0:
                raise RuntimeError("label of %s or %s runs into the other hole" % (n1, n2))

    lid = prism(0, 0, OUTER_X, OUTER_Y, BODY_Z, BODY_Z + LID_T, SHELL_R)
    lip_x = WALL + LEDGE_W + LIP_GAP
    lip_y = WALL + LEDGE_W + LIP_GAP
    lip_w = INNER_X - 2 * (LEDGE_W + LIP_GAP)
    lip_h = INNER_Y - 2 * (LEDGE_W + LIP_GAP)
    lip_outer = prism(lip_x, lip_y, lip_w, lip_h, BODY_Z - LIP_H, BODY_Z, 1.2)
    lip_inner = prism(
        lip_x + LIP_T, lip_y + LIP_T, lip_w - 2 * LIP_T, lip_h - 2 * LIP_T,
        BODY_Z - LIP_H - 0.2, BODY_Z + 0.2, 0.8,
    )
    lid = lid.fuse(lip_outer.cut(lip_inner))

    rib_x0 = lip_x + LIP_T - 0.5
    rib_y0 = lip_y + LIP_T - 0.5
    rib_w = lip_w - 2 * LIP_T + 1.0
    rib_h = lip_h - 2 * LIP_T + 1.0
    rib_z = BODY_Z - LID_RIB_H
    if rib_z < max(BOARD_PARTS_TOP_Z, CONN_Z + max(c[5] for c in CONNECTORS) / 2.0) + 3.0:
        raise RuntimeError("lid ribs come within 3 mm of the board parts or connector bodies")
    for i in (1, 2):
        ry = rib_y0 + rib_h * i / 3.0
        lid = lid.fuse(Part.makeBox(rib_w, LID_RIB_T, LID_RIB_H + 0.1, v(rib_x0, ry - LID_RIB_T / 2.0, rib_z)))
        rx = rib_x0 + rib_w * i / 3.0
        lid = lid.fuse(Part.makeBox(LID_RIB_T, rib_h, LID_RIB_H + 0.1, v(rx - LID_RIB_T / 2.0, rib_y0, rib_z)))

    for cx, cy in screw_points():
        lid = lid.cut(Part.makeCylinder(LID_CLEAR_D / 2.0, LID_T + 2.0, v(cx, cy, BODY_Z - 1.0)))
        lid = lid.cut(Part.makeCylinder(LID_BORE_D / 2.0, LID_BORE_H + 0.2, v(cx, cy, BODY_Z + LID_T - LID_BORE_H)))

    lx = BOARD_X0 + D5[0]
    ly = BOARD_Y0 + D5[1]
    led_z = MB_TOP_Z + LED_ABOVE_BOARD
    boss_bottom = BODY_Z - LIGHT_BOSS_H
    if boss_bottom < led_z + 8.0:
        raise RuntimeError("light-pipe boss reaches the LED")
    if boss_bottom < DAUGHTER_TOP_Z + J1_H + 1.0:
        raise RuntimeError("light-pipe boss comes within 1 mm of the daughter J1 header")
    boss = Part.makeCylinder(LIGHT_BOSS_OD / 2.0, LIGHT_BOSS_H, v(lx, ly, boss_bottom))
    bore = Part.makeCylinder(LIGHT_D / 2.0, LIGHT_BOSS_H + LID_T + 2.0, v(lx, ly, boss_bottom - 1.0))
    counter = Part.makeCylinder(LIGHT_CB_D / 2.0, LIGHT_CB_H + 1.0, v(lx, ly, BODY_Z + LID_T - LIGHT_CB_H))
    lid = lid.fuse(boss).cut(bore).cut(counter)

    board = Part.makeBox(BOARD_X, BOARD_Y, BOARD_T, v(BOARD_X0, BOARD_Y0, FLOOR + STANDOFF_H))
    daughter = Part.makeBox(BOARD_X, BOARD_Y, BOARD_T, v(BOARD_X0, BOARD_Y0, DAUGHTER_Z))
    for hx, hy in HOLES:
        board = board.cut(Part.makeCylinder(
            1.6, BOARD_T + 1.0, v(BOARD_X0 + hx, BOARD_Y0 + hy, FLOOR + STANDOFF_H - 0.5)
        ))
        daughter = daughter.cut(Part.makeCylinder(
            1.6, BOARD_T + 1.0, v(BOARD_X0 + hx, BOARD_Y0 + hy, DAUGHTER_Z - 0.5)
        ))
    daughter = daughter.cut(Part.makeCylinder(2.6, BOARD_T + 1.0, v(lx, ly, DAUGHTER_Z - 0.5)))

    body_obj = add(doc, "Bottom", body)
    lid_obj = add(doc, "Lid", lid)
    board_obj = add(doc, "Board_outline_not_printed", board)
    daughter_obj = add(doc, "Daughter_outline_not_printed", daughter)
    for obj, color in (
        (body_obj, (0.55, 0.32, 0.12)),
        (lid_obj, (0.95, 0.82, 0.15)),
        (board_obj, (0.15, 0.55, 0.30)),
        (daughter_obj, (0.15, 0.35, 0.60)),
    ):
        try:
            obj.ViewObject.ShapeColor = color
        except Exception:
            pass
    try:
        board_obj.ViewObject.Transparency = 35
        daughter_obj.ViewObject.Transparency = 35
    except Exception:
        pass

    doc.recompute()
    for obj in (body_obj, lid_obj, board_obj, daughter_obj):
        if not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
            raise RuntimeError("%s is not one valid solid (%d)" % (obj.Name, len(obj.Shape.Solids)))

    # Fit checks. A shared face (board on a boss, lid on the rim) has no volume.
    if body.common(board).Volume > 1.0:
        raise RuntimeError("board intersects the bottom")
    if body.common(lid).Volume > 1.0:
        raise RuntimeError("lid intersects the bottom")
    if body.common(daughter).Volume > 1.0 or lid.common(daughter).Volume > 1.0:
        raise RuntimeError("daughter intersects the box")
    require_inside(lid, (lx, ly, DAUGHTER_Z + BOARD_T / 2.0), False, "light rod path through the daughter")

    for name, wall, cx, cy, dia, _hole, _label, _body in placed:
        if wall == "south":
            center = (cx, WALL / 2.0, CONN_Z)
            beside = (cx, WALL / 2.0, CONN_Z + dia / 2.0 + 2.0)
        elif wall == "east":
            center = (OUTER_X - WALL / 2.0, cy, CONN_Z)
            beside = (OUTER_X - WALL / 2.0, cy, CONN_Z + dia / 2.0 + 2.0)
        else:
            center = (WALL / 2.0, cy, CONN_Z)
            beside = (WALL / 2.0, cy, CONN_Z + dia / 2.0 + 2.0)
        require_inside(body, center, False, name + " hole")
        require_inside(body, beside, True, name + " wall")

    hx, hy = H1
    require_inside(body, (BOARD_X0 + hx, BOARD_Y0 + hy, FLOOR + STANDOFF_H - 1.0), False, "board pilot")
    require_inside(body, (BOARD_X0 + hx, BOARD_Y0 + hy, FLOOR + 2.0), True, "plastic under board pilot")
    require_inside(body, (OUTER_X / 2.0, OUTER_Y / 2.0, 1.0), True, "floor")
    require_inside(body, (OUTER_X / 2.0, (GROOVE_INSET + GROOVE_W / 2.0), BODY_Z - 0.4), False, "gasket groove")
    require_inside(body, (OUTER_X / 2.0, (GROOVE_INSET + GROOVE_W / 2.0), BODY_Z - 2.4), True, "ledge under groove")
    sx, sy = screw_points()[0]
    require_inside(body, (sx, sy, BODY_Z - 1.0), False, "lid-screw pilot")
    require_inside(body, (sx, sy, BODY_Z - POST_PILOT_DEPTH - 1.0), True, "plastic under lid-screw pilot")
    require_inside(lid, (lx, ly, BODY_Z + LID_T / 2.0), False, "light bore")
    require_inside(lid, (lx, ly, BODY_Z - LIGHT_BOSS_H / 2.0), False, "light bore in the boss")
    require_inside(lid, (lx - 2.0, ly, rib_z + 1.0), False, "light bore where a rib crosses it")
    for i in (1, 2):
        require_inside(lid, (rib_x0 + 5.0, rib_y0 + rib_h * i / 3.0, rib_z + 1.0), True, "lid rib along X %d" % i)
        require_inside(lid, (rib_x0 + rib_w * i / 3.0, rib_y0 + 5.0, rib_z + 1.0), True, "lid rib along Y %d" % i)
    for mx, my in mount_points():
        require_inside(body, (mx, my, FLANGE_T / 2.0), False, "mounting hole")
        require_inside(body, (mx + MOUNT_D / 2.0 + 1.0, my, FLANGE_T / 2.0), True, "flange beside mounting hole")
        if FLANGE_W / 2.0 - MOUNT_D / 2.0 < 2.5:
            raise RuntimeError("mounting hole leaves under 2.5 mm of flange")
    require_inside(lid, (lx + 8.0, ly, BODY_Z + LID_T / 2.0), True, "lid beside light bore")
    # Wire channels stay open at board height.
    channel_z = FLOOR + STANDOFF_H + 4.0
    require_inside(body, (BOARD_X0 + BOARD_X + RIGHT / 2.0, BOARD_Y0 + 30.0, channel_z), False, "east gutter")
    require_inside(body, (WALL + LEFT / 2.0, BOARD_Y0 + 30.0, channel_z), False, "west gutter")
    require_inside(body, (BOARD_X0 + BOARD_X / 2.0, WALL + FRONT / 2.0, channel_z), False, "power gutter")

    lid_print = lid.copy()
    lid_print.rotate(v(0, 0, 0), v(1, 0, 0), 180)
    lid_print.translate(v(0, 0, -lid_print.BoundBox.ZMin))

    fcstd = os.path.join(HERE, "MarineBoard-enclosure.FCStd")
    doc.saveAs(fcstd)

    import Import
    import MeshPart

    Import.export([body_obj, lid_obj], os.path.join(HERE, "MarineBoard-enclosure.step"))
    Import.export([body_obj], os.path.join(HERE, "MarineBoard-enclosure-bottom.step"))
    Import.export([lid_obj], os.path.join(HERE, "MarineBoard-enclosure-top.step"))

    MeshPart.meshFromShape(Shape=body, LinearDeflection=0.08, AngularDeflection=0.3).write(
        os.path.join(HERE, "MarineBoard-enclosure-body.stl")
    )
    MeshPart.meshFromShape(Shape=lid_print, LinearDeflection=0.08, AngularDeflection=0.3).write(
        os.path.join(HERE, "MarineBoard-enclosure-lid.stl")
    )

    bb = body.BoundBox
    print("BOTTOM  %.1f x %.1f x %.1f mm   volume %.1f cm3" % (bb.XLength, bb.YLength, bb.ZLength, body.Volume / 1000.0))
    print("LID     %.1f mm thick   volume %.1f cm3" % (LID_T, lid.Volume / 1000.0))
    print("CAVITY  %.1f x %.1f x %.1f" % (INNER_X, INNER_Y, INNER_H))
    print("FLANGES N/S %.0f mm out, %.0f mm thick, holes dia %.1f at %s" % (
        FLANGE_W, FLANGE_T, MOUNT_D, ", ".join("(%.1f, %.1f)" % p for p in mount_points())))
    print("LID RIBS %.0f mm deep, bottom z %.1f" % (LID_RIB_H, rib_z))
    print("GUTTERS south %.0f mm   west %.0f mm   east %.0f mm   north %.0f mm" % (FRONT, LEFT, RIGHT, BACK))
    print("STACK motherboard top z %.1f   daughter z %.1f-%.1f   parts top z %.1f" % (
        MB_TOP_Z, DAUGHTER_Z, DAUGHTER_TOP_Z, BOARD_PARTS_TOP_Z))
    print("LED top z %.1f   light boss bottom z %.1f   light rod %.1f mm (lid top to LED)" % (
        led_z, boss_bottom, BODY_Z + LID_T - led_z))
    print("saved", fcstd)


build()
