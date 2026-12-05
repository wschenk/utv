"""All 36 SendCutSend DFM-clean sheet-metal parts for SCHENK Mk 5 (3 gauges, 1 Satin Charcoal, <= 44\"x30\")."""

import math
from pathlib import Path
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals

from lib.sheet import bent_sheet, flat_plate
from lib.spec_mk5 import (
    BED_CROSS_H,
    BED_LEN,
    BED_RAIL_H,
    COLOR_CHASSIS_CHARCOAL,
    CROSS_H,
    GAP_COAT,
    GATE_ARM_H,
    GATE_ARM_LEN,
    HOLE_1_4,
    HOLE_3_8,
    HOLE_7_16,
    HOLE_9_16,
    RAIL_END_LEN,
    RAIL_H,
    SCS_SKUS,
    WALL_FLANGE,
    WALL_HEIGHT,
    WALL_LEN,
    schenk_letter_polygons,
    set_finish,
)


def _steel_charcoal(shape, label):
    return set_finish(
        shape,
        label,
        materials.powder_coat(
            COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
        ),
    )


def _alu_charcoal(shape, label):
    return set_finish(
        shape,
        label,
        materials.powder_coat(
            COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.aluminum()
        ),
    )


# ---------------------------------------------------------------------------
# GROUP A: HRP-188 (0.188" / 3/16" A36 Steel · 13 STEPs)
# ---------------------------------------------------------------------------


@model
def mk5_rail_center():
    """HRP-188 29.9\" uniform 95 mm center C-channel rail (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = RAIL_H, 44.5
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 760.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 40.0)
        for hx in (-235.0, -70.0, 70.0, 235.0)
    ]
    # 2x2 splice bolt groups (global X = +/-380.5 +/-22, +/-66 -> local +/-314.5, +/-358.5)
    for sx in (-358.5, -314.5, 314.5, 358.5):
        for bz in (31.5, 63.5):
            holes.append(bd.Pos(sx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 40.0))
    # Rear outrigger 2x2 bolt grid at X = -181.0, -157.0, Z = 29.7, 69.7 (417.3, 457.3)
    for rx in (-181.0, -157.0):
        for bz in (29.7, 69.7):
            holes.append(bd.Pos(rx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 40.0))
    # Crossmembers at X = +/-276.0 (top & bottom flanges, Y_local = -25.4 -> |Y| = 330.2)
    for fx in (-276.0, 276.0):
        for fz in (t / 2.0, h - t / 2.0):
            holes.append(bd.Pos(fx, -25.4, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    # Top-flange holes for mk5_battery_tray (+/-205) & coaxial mk5_seat_pedestal (-85, +115)
    for fx in (-205.0, -85.0, 115.0, 205.0):
        holes.append(bd.Pos(fx, -25.4, h - t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk5_rail_center")


@model
def mk5_rail_end():
    """HRP-188 37.8\" symmetric 4-corner end C-channel rail w/ coaxial grid (Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = RAIL_H, 44.5
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, RAIL_END_LEN, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    # Local X + 861.0 = global |X| in [381.0, 1341.0]
    cutters = [
        bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 40.0)
        for hx in (-345.0, -120.0, 215.0)
    ]
    # Slotted splice holes (|X| = 402.5, 446.5 -> hx = -458.5, -414.5)
    for sx in (-458.5, -414.5):
        for bz in (31.5, 63.5):
            slot = bd.Plane.XZ * bd.Pos(sx, bz) * bd.SlotOverall(14.0, HOLE_3_8)
            cutters.append(bd.extrude(slot, 24.0, both=True))
    # Front outrigger 2x2 bolt grid at |X| = 594.0, 618.0 -> hx = -267.0, -243.0 (Z = 417.3, 457.3)
    for rx in (-267.0, -243.0):
        for bz in (29.7, 69.7):
            cutters.append(bd.Pos(rx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Shock tower web holes at |X| = 955.0 +/- 50.8 -> hx = 43.2, 94.0, 144.8
    for hx in (43.2, 94.0, 144.8):
        cutters.append(bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Symmetric top/bottom flange holes at Y_local=-25.4 (|Y|=330.2):
    # Crossmembers (|X|=560, 1140, 1320 -> hx=-301.0, +279.0, +459.0)
    # Leaf hangers & dump hinge (|X|=645+/-25.4, 1265+/-25.4 -> hx=-241.4, -190.6, +378.6, +429.4)
    # Pedal tray extra top anchor (|X|=740 -> hx=-121.0)
    for fx in (-301.0, -241.4, -190.6, -121.0, 279.0, 378.6, 429.4, 459.0):
        for fz in (t / 2.0, h - t / 2.0):
            cutters.append(bd.Pos(fx, -25.4, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - cutters, "mk5_rail_end")


@model
def mk5_splice_sleeve():
    """HRP-188 6.06\" nested inner splice sleeve w/ 8 matched bolt bores (Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 80.0, 30.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 154.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(sx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 40.0)
        for sx in (-66.0, -22.0, 22.0, 66.0)
        for bz in (24.0, 56.0)
    ]
    return _steel_charcoal(body - holes, "mk5_splice_sleeve")


@model
def mk5_front_bumper():
    """HRP-188 flush front recovery bumper wrapping X=1341 rail tips & X=1320 crossmember (Qty 1)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-38.0, 100.5), (24.0, 100.5), (24.0, -5.5), (-38.0, -5.5)]
    body, _ = bent_sheet(pts, t, r, 860.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    cutters = [
        bd.extrude(bd.Plane.YZ * bd.Pos(0.0, 47.5) * bd.SlotOverall(160.0, 28.0), 80.0, both=True)
    ]
    for sy in (-330.2, -120.0, 120.0, 330.2):
        for fz in (-5.5, 100.5):
            cutters.append(bd.Pos(-21.0, sy, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    for wy in (-120.0, 120.0):
        for wz in (28.0, 67.0):
            cutters.append(bd.Pos(24.0, wy, wz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _steel_charcoal(body - cutters, "mk5_front_bumper")


@model
def mk5_outrigger_bracket():
    """HRP-188 full-rail-depth 4-bolt outrigger bracket (Z=387.6..565.0, Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    # Placed at ox + 23.0: inner leg fl_in=68 spans ox-45..ox+23 (clears bulkhead -205.4); outer leg fl_out=46 spans ox-23..ox+23 (clears raked A-pillar 642.37!)
    span_y = 198.8
    pts = [(-68.0, t / 2.0), (-t / 2.0, t / 2.0), (-t / 2.0, span_y - t / 2.0), (-46.0, span_y - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 177.4, plane="XY", k_factor=k, min_flange=s["min_flange"])
    holes = []
    # Wide 2x2 bolt pattern on inner leg (global X = ox-24, ox; Z = 417.3, 457.3)
    for hx in (-47.0, -23.0):
        for bz in (-59.0, -19.0):
            holes.append(bd.Pos(hx, t / 2.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Outer leg coaxial bolts at global X = ox (X_local = -23.0): sill (-22.8 -> Z=453.5) + pillar (+33.7, +68.7 -> 510, 545)
    for bz in (-22.8, 33.7, 68.7):
        holes.append(bd.Pos(-23.0, span_y - t / 2.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    return _steel_charcoal(body - holes, "mk5_outrigger_bracket")


@model
def mk5_b_pillar():
    """HRP-188 43.8\" (1112 mm) vertical B-pillar overlapping outrigger tower & cross-cab channels (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-48.0 + t / 2.0, -44.5), (-48.0 + t / 2.0, -t / 2.0), (48.0 - t / 2.0, -t / 2.0), (48.0 - t / 2.0, -44.5)]
    # Extruded along Z: 1112 mm centered at Z=1039.0 -> Z in [483.0, 1595.0]
    body, _ = bent_sheet(pts, t, r, 1112.0, plane="XY", k_factor=k, min_flange=s["min_flange"])
    holes = []
    # Bottom overlap bolts into mk5_outrigger_bracket (Z = 510, 545 -> local -529, -494)
    for bz in (-529.0, -494.0):
        holes.append(bd.Pos(0.0, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Top overlap bolts into mk5_roof_side_rail (Z = 1565 -> local +526.0, X_local = -18, +18)
    for bx in (-18.0, 18.0):
        holes.append(bd.Pos(bx, 0.0, 526.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Rear flange (-48 + t/2) bores for mk5_rear_bulkhead, mk5_harness_bar, mk5_rear_header_schenk (Y_local = -24.0)
    # Z_global = 580, 960 (bulkhead), 1146 (harness bar), 1500, 1575 (header)
    for bz in (-459.0, -79.0, 107.0, 461.0, 536.0):
        holes.append(bd.Pos(-48.0 + t / 2.0, -24.0, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    return _steel_charcoal(body - holes, "mk5_b_pillar")


@model
def mk5_harness_bar():
    """HRP-188 43.5\" (1106 mm) bolted harness & seatbelt portal lapping B-pillars behind X=-205 (Qty 1)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 64.0, 28.0
    pts_fwd = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts_fwd, t, r, 1106.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    cutters = []
    for hy in (-290.0, 290.0):
        cutters.append(bd.Pos(-t / 2.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_7_16 / 2.0, 30.0))
    for hy in (-110.0, 110.0):
        cutters.append(bd.Pos(-t / 2.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(13.0, 30.0))
    for hy in (-536.0, 536.0):
        cutters.append(bd.Pos(-t / 2.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    return _steel_charcoal(body - cutters, "mk5_harness_bar")


@model
def mk5_spring_hanger():
    """HRP-188 U-channel leaf-spring hanger bolted under Z=387.6 rail (4-corner identical, Qty 8)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    yc = 28.0 + t / 2.0
    body, _ = bent_sheet([(-yc, -62.0), (-yc, -t / 2.0), (yc, -t / 2.0), (yc, -62.0)], t, r, 74.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(-25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(0.0, 0.0, -31.7) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_9_16 / 2.0, 90.0),
    ]
    return _steel_charcoal(body - holes, "mk5_spring_hanger")


@model
def mk5_shackle_strap():
    """HRP-188 swinging leaf-spring shackle link (38 mm centers, 4-corner identical, Qty 8)."""
    s = SCS_SKUS["HRP-188"]
    outline = [
        (-9.0, -34.0), (9.0, -34.0), (14.5, -24.0), (14.5, 24.0),
        (9.0, 34.0), (-9.0, 34.0), (-14.5, 24.0), (-14.5, -24.0),
    ]
    holes = [(0.0, -19.0, HOLE_9_16), (0.0, 19.0, HOLE_9_16)]
    return _steel_charcoal(flat_plate(outline, s["t"], holes=holes), "mk5_shackle_strap")


@model
def mk5_shock_tower():
    """HRP-188 flat gusset shock tower bolted to outer main rail web at X=+/-955 (4 corners, Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    outline = [
        (-76.2, 0.0), (76.2, 0.0), (76.2, 50.8),
        (28.0, 175.0), (-28.0, 175.0), (-76.2, 50.8),
    ]
    holes = [
        (-50.8, 25.4, HOLE_3_8),
        (0.0, 25.4, HOLE_3_8),
        (50.8, 25.4, HOLE_3_8),
        (0.0, 143.3, HOLE_3_8),  # Z_local = 409.7 + 143.3 = 553.0 (exact 305 mm shock top!)
    ]
    return _steel_charcoal(flat_plate(outline, s["t"], holes=holes), "mk5_shock_tower")


@model
def mk5_dump_hinge():
    """HRP-188 rear dump bed hinge clevis atop main rail at X=-1265, Z=580 (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    yc = 28.0 + t / 2.0  # 56 mm clear inner width straddling 48 mm mk5_bed_rail!
    body, _ = bent_sheet([(-yc, 122.0), (-yc, t / 2.0), (yc, t / 2.0), (yc, 122.0)], t, r, 74.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(-25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(0.0, 0.0, 97.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_9_16 / 2.0, 86.0),
    ]
    return _steel_charcoal(body - holes, "mk5_dump_hinge")


@model
def mk5_bed_rail():
    """HRP-188 43.86\" (1114 mm) 76 mm formed dump bed main tilt rail w/ integral pivot bore (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = BED_RAIL_H, 46.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, BED_LEN, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(13.0, 40.0)
        for hx in (-340.0, -170.0, 0.0, 170.0, 340.0)
    ]
    # Integrated 9/16" dump pivot bore at X=-1265 -> hx = -1265 - (-799) = -466.0, Z = 568 -> hz = 38.0
    holes.append(bd.Pos(-466.0, 0.0, 38.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_9_16 / 2.0, 40.0))
    for fx in (-436.0, -131.0, 239.0, 531.0):
        for fz in (t / 2.0, h - t / 2.0):
            holes.append(bd.Pos(fx, -24.0, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk5_bed_rail")


@model
def mk5_actuator_clevis():
    """HRP-188 single-piece 12V dump actuator U-clevis straddling eye w/ double-shear pin (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    # 38.0 mm clear inner width (+/-19.0 -> bend tangent +/-15.83 clears Y=0 bolts).
    # Extruded 52.0 mm along X; base bolts at +/-10.1 (spacing 10.0 >= 9.55, edge 10.8 >= 4.78); pin at X=+6.4, Z=40.0.
    yc = 19.0 + t / 2.0
    pts = [(-yc, 58.0), (-yc, t / 2.0), (yc, t / 2.0), (yc, 58.0)]
    body, _ = bent_sheet(pts, t, r, 52.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(-10.1, 0.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0),
        bd.Pos(10.1, 0.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0),
        bd.Pos(6.4, 0.0, 40.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 64.0),
    ]
    return _steel_charcoal(body - holes, "mk5_actuator_clevis")


# ---------------------------------------------------------------------------
# GROUP B: CRS-135 (0.135" / 10 ga Mild Steel · 13 STEPs)
# ---------------------------------------------------------------------------


@model
def mk5_crossmember():
    """CRS-135 27.5\" nested ladder crossmember w/ actuator, pedal & tray bores (Qty 7)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = CROSS_H, 48.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 698.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(0.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(14.0, 40.0)
        for hy in (-210.0, -70.0, 70.0, 210.0)
    ]
    # Coaxial top/bottom rail flange holes (+/-330.2) + tray/pedal holes (+/-120) + centered U-clevis bolts (-38.5, -18.3 -> cx-6.4+/-10.1)
    for hy in (-330.2, -120.0, 120.0, 330.2):
        for fz in (t / 2.0, h - t / 2.0):
            holes.append(bd.Pos(-22.0, hy, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    for bx in (-38.5, -18.3):
        holes.append(bd.Pos(bx, 0.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    # Rear step-hitch receiver 2-bolt web pattern at |Y| = 140
    for hy in (-140.0, 140.0):
        holes.append(bd.Pos(0.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    return _steel_charcoal(body - holes, "mk5_crossmember")


@model
def mk5_cowl_brace():
    """CRS-135 40.6\" (1032 mm) structural cowl brace inside A-pillars (Z=820..880, X=582..640, Qty 1)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 60.0, 58.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1032.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    for hy in (-330.2, -254.0, -152.4, -50.8, 50.8, 152.4, 254.0, 330.2):
        holes.append(bd.Pos(-24.0, hy, h - t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0))
    for hy in (-330.2, 330.2):
        holes.append(bd.Pos(-25.0, hy, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk5_cowl_brace")


@model
def mk5_steering_saddle():
    """CRS-135 55.8-deg 2-bolt flange bearing saddle for straight 3/4\"-DD column (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    ang = math.atan2(405.0, 595.0)
    lx, lz = 68.0 * math.cos(ang), 68.0 * math.sin(ang)
    pts = [(-34.0, t / 2.0), (-t / 2.0, t / 2.0), (lx, lz)]
    body, _ = bent_sheet(pts, t, r, 86.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    bx, bz = 42.0 * math.cos(ang), 42.0 * math.sin(ang)
    b_plane = bd.Plane(origin=(bx, 0.0, bz), x_dir=(0, 1, 0), z_dir=(math.sin(ang), 0, -math.cos(ang)))
    holes = [
        b_plane.location * bd.Cylinder(13.0, 30.0),
        b_plane.location * bd.Pos(-26.0, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        b_plane.location * bd.Pos(26.0, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(-17.0, -24.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0),
        bd.Pos(-17.0, 24.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0),
    ]
    return _steel_charcoal(body - holes, "mk5_steering_saddle")


@model
def mk5_pedal_tray():
    """CRS-135 steel brake/throttle/lower-bearing tray bolted atop left rail & X=560 crossmember (Qty 1)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-22.0, 48.0), (-22.0, t / 2.0), (190.0, t / 2.0), (190.0, 48.0)]
    # 240 -> 216 mm tray (X=540..756) clearing steering shaft by >32 mm
    body, _ = bent_sheet(pts, t, r, 216.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    for hx in (-88.0, 92.0):
        holes.append(bd.Pos(hx, 165.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    for bx, by in ((32.0, 160.0), (62.0, 160.0), (17.0, 43.0), (53.0, 43.0), (74.1, 69.0), (74.1, 117.0)):
        holes.append(bd.Pos(bx, by, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _steel_charcoal(body - holes, "mk5_pedal_tray")


@model
def mk5_seat_pedestal():
    """CRS-135 39.4\"x4.5\" tall steel seat-pedestal cross-channel replacing seat rails & risers (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 115.0, 44.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1000.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    for hy in (-430.0, -150.0, 150.0, 430.0):
        holes.append(bd.Pos(-22.0, hy, h - t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    for hy in (-330.2, 330.2):
        holes.append(bd.Pos(-22.0, hy, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _steel_charcoal(body - holes, "mk5_seat_pedestal")


@model
def mk5_battery_tray():
    """CRS-135 narrowed 286 mm drop-in cradle for 48V 105Ah LiFePO4 battery (zero slop, Qty 1)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    # Inner width 286 mm (Y in [-143, +143]) fits 268 mm battery with 9 mm/side foam pad; wings reach Y=+/-349!
    body, _ = bent_sheet(
        [
            (-349.0, -t / 2.0), (-145.0, -t / 2.0), (-145.0, -214.0),
            (145.0, -214.0), (145.0, -t / 2.0), (349.0, -t / 2.0),
        ],
        t, r, 504.0, plane="YZ", k_factor=k, min_flange=s["min_flange"],
    )
    holes = []
    # Coaxial with mk5_rail_center (+/-205) AND shared w/ mk5_seat_pedestal (-85, +115)!
    for fy in (-330.2, 330.2):
        for fx in (-205.0, -85.0, 115.0, 205.0):
            holes.append(bd.Pos(fx, fy, -t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    for dx in (-180.0, 0.0, 180.0):
        for dy in (-75.0, 75.0):
            holes.append(bd.Pos(dx, dy, -214.0) * bd.Cylinder(12.0, 24.0))
    return _steel_charcoal(body - holes, "mk5_battery_tray")


@model
def mk5_electronics_tray():
    """CRS-135 protective pan holding 5kW controller & HV contactor cleanly between rails & crossmembers (Qty 1)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(0.0, 24.0), (0.0, t / 2.0), (320.0, t / 2.0), (320.0, 24.0)]
    body, _ = bent_sheet(pts, t, r, 580.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    for hx in (18.0, 302.0):
        for hy in (-120.0, -35.0, 35.0, 120.0):
            holes.append(bd.Pos(hx, hy, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _steel_charcoal(body - holes, "mk5_electronics_tray")


@model
def mk5_rocker_sill():
    """CRS-135 34.4\" cab rocker sill w/ outward step lip clearing full-depth outriggers (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 60.6, 38.0
    pts = [(-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 873.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(float(sx), 0.0, 31.5) * bd.Rot(90, 0, 0) * bd.Cylinder(13.0, 40.0)
        for sx in range(-300, 301, 100)
    ]
    # Exact outrigger bolts at X = -157 & +618 (centered at X = 231.5 -> hx = -388.5, +386.5, Z=453.5)
    for hx in (-388.5, 386.5):
        holes.append(bd.Pos(hx, 0.0, 31.5) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    return _steel_charcoal(body - holes, "mk5_rocker_sill")


@model
def mk5_a_pillar():
    """CRS-135 43.6\" (1107.4 mm) 1-pc 10-deg A-pillar overlapping outrigger & roof rail (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-40.0 + t / 2.0, -40.0), (-40.0 + t / 2.0, -t / 2.0), (40.0 - t / 2.0, -t / 2.0), (40.0 - t / 2.0, -40.0)]
    # Bottom end sits at (618, 495), top at (425.7, 1585.5), center=(521.85, 1040.25)
    body, _ = bent_sheet(pts, t, r, 1107.4, plane="XY", k_factor=k, min_flange=s["min_flange"])
    holes = []
    # Bottom overlap bolts coaxial w/ vertical front mk5_outrigger_bracket at X=618.0, Z=510.0, 545.0
    for px, pz in ((2.43, -539.90), (8.51, -505.43)):
        holes.append(bd.Pos(px, 0.0, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Top overlap bolts coaxial w/ mk5_roof_side_rail
    for pz in (513.0, 541.0):
        holes.append(bd.Pos(0.0, 0.0, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    return _steel_charcoal(body - holes, "mk5_a_pillar")


@model
def mk5_roof_side_rail():
    """CRS-135 26.0\" (660 mm) L-channel roof rail overlapping A & B pillar outer webs (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    # L-channel in YZ: web outer at X=t/2 (local Y=563.8) down 119.4 mm (Z=1525..1644.4), top flange inward 44 mm!
    h = 119.4
    fl = 44.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 660.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    # Centered at X = +125.0 (X in [-205, +455], Z_bot=1525, top=1644.4 -> top Z_local=h-t/2)
    # Coaxial B-pillar web bolts at X = -175, -139 -> hx = -300.0, -264.0, Z = 1565 -> hz = 40.0
    for hx in (-300.0, -264.0):
        holes.append(bd.Pos(hx, 0.0, 40.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Coaxial A-pillar web bolts at (432.77, 1546.48) & (427.91, 1574.05) -> hx = +307.77, +302.91, hz = 21.48, 49.05
    for hx, hz in ((307.77, 21.48), (302.91, 49.05)):
        holes.append(bd.Pos(hx, 0.0, hz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Top flange holes for mk5_roof_panel at X = -165, +125, +415 -> hx = -290.0, 0.0, 290.0
    for hx in (-290.0, 0.0, 290.0):
        holes.append(bd.Pos(hx, -24.0, h - t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk5_roof_side_rail")


@model
def mk5_nose_side_panel():
    """CRS-135 26.7\" (678 mm) structural nose side stanchion supporting cowl brace, hood & grille (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    # Spans X = 602..1280 (centered at X=941), Z = 483.0..819.6 cleanly below mk5_cowl_brace (Z=820..880)
    h = 336.6
    fl = 44.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 678.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    cutters = []
    # Slotted lightweight truss openings along web
    for sx in (-140.0, 50.0, 220.0):
        slot = bd.Plane.XZ * bd.Pos(sx, h / 2.0) * bd.SlotOverall(110.0, 58.0)
        cutters.append(bd.extrude(slot, 30.0, both=True))
    # Bottom rail bolts at X = 740 (-201) & X = 1140 (+199), Y_local = -25.4
    for fx in (-201.0, 199.0):
        cutters.append(bd.Pos(fx, -25.4, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    # Top flange bolt into mk5_cowl_brace at X = 615 (hx = -326.0), Y_local = -25.4
    cutters.append(bd.Pos(-326.0, -25.4, h - t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    # Front web bolts into mk5_louvered_grille rear flange at X = 1258.4 (hx = +317.4), Z = 625, 755 (hz = 142, 272)
    for hz in (142.0, 272.0):
        cutters.append(bd.Pos(317.4, 0.0, hz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))
    return _steel_charcoal(body - cutters, "mk5_nose_side_panel")


@model
def mk5_bed_crossmember():
    """CRS-135 43.86\" (1114 mm) dump bed deck crossmember C-channel (ZERO Telespar, Qty 4)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = BED_CROSS_H, 48.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, BED_LEN, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    for hy in (-330.2, 330.2):
        holes.append(bd.Pos(-22.0, hy, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    for hy in (-460.0, -200.0, 200.0, 460.0):
        holes.append(bd.Pos(-22.0, hy, h - t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0))
    # Centered actuator U-clevis bolts on bottom flange at X_local = -38.5, -18.3 (global X = cx - 6.4 +/- 10.1), Y = 0
    for hx in (-38.5, -18.3):
        holes.append(bd.Pos(hx, 0.0, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk5_bed_crossmember")


@model
def mk5_bed_gate_pivot():
    """CRS-135 under-deck U-clevis pivot bracket for swing-out workbench gate arms (Qty 6)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl, w = 46.8, 56.0, 64.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, w, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [bd.Pos(-33.0, 0.0, h / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 60.0)]
    for hy in (-22.5, 22.5):
        holes.append(bd.Pos(-33.0, hy, h - t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 12.0))
    return _steel_charcoal(body - holes, "mk5_bed_gate_pivot")


@model
def mk5_bed_gate_arm():
    """CRS-135 under-deck 205 mm swing-out C-channel workbench support arm (Qty 6)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = GATE_ARM_H, 37.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, GATE_ARM_LEN, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [bd.Pos(-84.5, -18.5, h / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 50.0)]
    return _steel_charcoal(body - holes, "mk5_bed_gate_arm")


# ---------------------------------------------------------------------------
# GROUP C: ALU-125 (0.125" 5052 Aluminum · 9 STEPs)
# ---------------------------------------------------------------------------


@model
def mk5_dash_panel():
    """ALU-125 40.2\" folded dash behind X=582 cowl brace w/ bottom shelf for upper steering saddle (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(72.0, 0.0), (0.0, 0.0), (0.0, -175.0), (44.0, -175.0)]
    body, _ = bent_sheet(pts, t, r, 1020.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    steer_slot = bd.Plane.YZ * bd.Pos(250.0, -38.9) * bd.Rot(0, 0, 90) * bd.SlotOverall(48.0, 28.0)
    holes = [
        bd.Pos(0.0, 0.0, -85.0) * bd.Box(80.0, 136.0, 72.0),
        bd.extrude(steer_slot, 40.0, both=True),
        bd.Pos(0.0, -400.0, -90.0) * bd.Rot(0, 90, 0) * bd.Cylinder(11.0, 80.0),
        bd.Pos(0.0, -340.0, -90.0) * bd.Rot(0, 90, 0) * bd.Cylinder(9.5, 80.0),
    ]
    for sy in (-250.0, -170.0, -110.0, 150.0):
        holes.append(bd.Pos(0.0, sy, -90.0) * bd.Rot(0, 90, 0) * bd.Cylinder(8.0, 80.0))
    for hy in (-460.0, -180.0, 180.0, 460.0):
        holes.append(bd.Pos(66.0, hy, 0.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0))
    # Bottom shelf bolts coaxial with sad_hi at X = 573.5 (X_local = 23.5), Y = 226.0, 274.0
    for hy in (226.0, 274.0):
        holes.append(bd.Pos(23.5, hy, -175.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _alu_charcoal(body - holes, "mk5_dash_panel")


@model
def mk5_bed_headache_wall():
    """ALU-125 43.86\"x13.4\" charcoal front bed headache wall (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    fl_hw = 32.0
    pts = [(fl_hw, t / 2.0), (t / 2.0, t / 2.0), (t / 2.0, WALL_HEIGHT - t / 2.0), (fl_hw, WALL_HEIGHT - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, BED_LEN, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(18.0, hy, t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0)
        for hy in (-460.0, -200.0, 200.0, 460.0)
    ]
    return _alu_charcoal(body - holes, "mk5_bed_headache_wall")


@model
def mk5_bed_side_wall():
    """ALU-125 43.31\" flush closed-corner workbench side wall w/ 2\" hinge pitch (Qty 2)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-WALL_FLANGE, t / 2.0), (t / 2.0, t / 2.0), (t / 2.0, WALL_HEIGHT - t / 2.0), (-WALL_FLANGE, WALL_HEIGHT - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, WALL_LEN, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    for by in (-460.0, -160.0, 160.0, 460.0):
        for bz in (65.0, WALL_HEIGHT - 65.0):
            holes.append(bd.Pos(t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))
    for hy in (-406.4, -304.8, -203.2, -101.6, 0.0, 101.6, 203.2, 304.8, 406.4):
        holes.append(bd.Pos(t / 2.0, hy, 18.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))
    return _alu_charcoal(body - holes, "mk5_bed_side_wall")


@model
def mk5_schenk_tailgate():
    """ALU-125 43.46\" (1104 mm) closed-corner SCHENK tailgate w/ 2\" hinge pitch (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-WALL_FLANGE, t / 2.0), (t / 2.0, t / 2.0), (t / 2.0, WALL_HEIGHT - t / 2.0), (-WALL_FLANGE, WALL_HEIGHT - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1104.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    tg_plane = bd.Plane(origin=(t / 2.0, 0.0, WALL_HEIGHT / 2.0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    cutters = [bd.extrude(tg_plane * f, 12.0, both=True) for f in schenk_letter_polygons(128.0)]
    for hy in (-406.4, -304.8, -203.2, -101.6, 0.0, 101.6, 203.2, 304.8, 406.4):
        cutters.append(bd.Pos(t / 2.0, hy, 18.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))
    return _alu_charcoal(body - cutters, "mk5_schenk_tailgate")


@model
def mk5_rear_bulkhead():
    """ALU-125 43.7\"x23.5\" (1110x598 mm) rear cab bulkhead lapping behind B-pillars (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 598.0, 28.0
    pts = [(-fl, t / 2.0), (-t / 2.0, t / 2.0), (-t / 2.0, h - t / 2.0), (-fl, h - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1110.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(-t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0)
        for by in (-536.0, 536.0)
        for bz in (70.0, 450.0)
    ]
    return _alu_charcoal(body - holes, "mk5_rear_bulkhead")


@model
def mk5_rear_header_schenk():
    """ALU-125 43.7\" (1110 mm) upper SCHENK cab header lapping behind B-pillars (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    h, fl = 154.0, 28.0
    pts = [(-fl, t / 2.0), (-t / 2.0, t / 2.0), (-t / 2.0, h - t / 2.0), (-fl, h - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1110.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    hdr_plane = bd.Plane(origin=(-t / 2.0, 0.0, h / 2.0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    cutters = [bd.extrude(hdr_plane * f, 12.0, both=True) for f in schenk_letter_polygons(70.0)]
    for by in (-536.0, 536.0):
        for bz in (35.0, 110.0):
            cutters.append(bd.Pos(-t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _alu_charcoal(body - cutters, "mk5_rear_header_schenk")


@model
def mk5_roof_panel():
    """ALU-125 43.9\"x26.0\" (1116x660 mm) canopy roof seating flush atop roof side rails (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-334.0, -24.0), (-334.0, -t / 2.0), (334.0, -t / 2.0), (334.0, -24.0)]
    body, _ = bent_sheet(pts, t, r, 1116.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(hx, hy, -t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 24.0)
        for hx in (-290.0, 0.0, 290.0)
        for hy in (-536.0, 536.0)
    ]
    return _alu_charcoal(body - holes, "mk5_roof_panel")


@model
def mk5_sloped_hood():
    """ALU-125 beveled hood lid w/ 2\" rear hinge pitch clearing nose cheeks & cowl (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-388.0, -34.0), (-388.0, -16.0), (-358.0, -t / 2.0), (358.0, -t / 2.0), (388.0, -16.0), (388.0, -34.0)]
    body, _ = bent_sheet(pts, t, r, 624.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(-294.0, hy, -t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0)
        for hy in (-254.0, -152.4, -50.8, 50.8, 152.4, 254.0)
    ]
    return _alu_charcoal(body - holes, "mk5_sloped_hood")


@model
def mk5_louvered_grille():
    """ALU-125 front SCHENK grille nested cleanly between mk5_nose_side_panel inner webs (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    grille_w, grille_h = 696.0, 235.0
    pts = [(-42.0, t / 2.0), (-t / 2.0, t / 2.0), (-t / 2.0, grille_h - t / 2.0), (-42.0, grille_h - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, grille_w, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    gr_plane = bd.Plane(origin=(-t / 2.0, 0.0, grille_h / 2.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    cutters = [bd.extrude(gr_plane * f, 12.0, both=True) for f in schenk_letter_polygons(50.0)]
    for vy in (-195.0, -175.0, -155.0, 155.0, 175.0, 195.0):
        v_slot = bd.Plane.YZ * bd.Pos(vy, grille_h / 2.0) * bd.Rot(0, 0, 90) * bd.SlotOverall(116.0, 9.5)
        cutters.append(bd.extrude(v_slot, 20.0, both=True))
    for hy in (-265.0, 265.0):
        cutters.append(bd.Pos(-t / 2.0, hy, grille_h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(50.5, 30.0))
    for hy in (-325.0, 325.0):
        for fz in (t / 2.0, grille_h - t / 2.0):
            cutters.append(bd.Pos(-22.0, hy, fz) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0))
    return _alu_charcoal(body - cutters, "mk5_louvered_grille")


ALL_MK5_PARTS = [
    mk5_rail_center, mk5_rail_end, mk5_splice_sleeve, mk5_front_bumper,
    mk5_outrigger_bracket, mk5_b_pillar, mk5_harness_bar, mk5_spring_hanger,
    mk5_shackle_strap, mk5_shock_tower, mk5_dump_hinge, mk5_bed_rail, mk5_actuator_clevis,
    mk5_crossmember, mk5_cowl_brace, mk5_steering_saddle, mk5_pedal_tray,
    mk5_seat_pedestal, mk5_battery_tray, mk5_electronics_tray, mk5_rocker_sill,
    mk5_a_pillar, mk5_roof_side_rail, mk5_nose_side_panel, mk5_bed_crossmember,
    mk5_bed_gate_pivot, mk5_bed_gate_arm,
    mk5_dash_panel, mk5_bed_headache_wall, mk5_bed_side_wall, mk5_schenk_tailgate,
    mk5_rear_bulkhead, mk5_rear_header_schenk, mk5_roof_panel, mk5_sloped_hood,
    mk5_louvered_grille,
]


def export_all_mk5_steps():
    """Export all 36 Mk 5 SendCutSend STEPs to STEP/scs_mk5/."""
    out_dir = Path(__file__).resolve().parent.parent / "STEP" / "scs_mk5"
    out_dir.mkdir(parents=True, exist_ok=True)
    for fn in ALL_MK5_PARTS:
        part = fn()
        bd.export_step(part.shape, str(out_dir / f"{part.shape.label}.step"))
    return out_dir


if __name__ == "__main__":
    out = export_all_mk5_steps()
    print(f"Exported {len(ALL_MK5_PARTS)} STEPs -> {out}")
