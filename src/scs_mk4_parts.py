"""Sculpted SendCutSend DFM-clean sheet-metal parts for SCHENK Mk 4.1 (3 gauges, 1 finish, <= 44\" x 30\")."""

from pathlib import Path
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals

from lib.sheet import bent_sheet
from lib.spec import (
    COLOR_CHASSIS_CHARCOAL,
    HOLE_1_4,
    HOLE_3_8,
    SCS_SKUS,
    set_finish,
)
from lib.telespar import schenk_letter_polygons

HOLE_7_16 = 11.5  # 7/16"-20 SAE seatbelt anchor bore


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


@model
def mk4_rail_center():
    """HRP-188 (3/16\") 29.9\" uniform 95 mm center C-channel rail w/ matched flange & splice holes (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 95.0
    fl = 44.5
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 760.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(16.0, 40.0)
        for hx in (-240.0, -140.0, -45.0, 45.0, 140.0, 240.0)
    ]
    # 2x2 splice bolt groups at both ends matching mk4_splice_sleeve (44 mm couple arm: X_global=380.5 +/- 22, +/-66)
    for sx in (-358.5, -314.5, 314.5, 358.5):
        for bz in (31.5, 63.5):
            holes.append(bd.Pos(sx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 40.0))
    # Crossmember bolt holes (X=+/-276) on BOTH top & bottom flanges at Y_local=-25.4 (|Y|=330.2)
    for fx in (-276.0, 276.0):
        for fz in (t / 2.0, h - t / 2.0):
            holes.append(bd.Pos(fx, -25.4, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    # Top-flange holes for scs_battery_tray & mk4_seat_rail (wide clear spacing)
    for fx in (-203.2, -110.0, -50.8, 50.8, 135.0, 203.2):
        holes.append(bd.Pos(fx, -25.4, h - t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk4_rail_center")


@model
def mk4_rail_end():
    """HRP-188 (3/16\") 37.0\" symmetric 95 mm end C-channel rail w/ slotted splice & full hole grid (Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 95.0
    fl = 44.5
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 939.8, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    cutters = [
        bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(16.0, 40.0)
        for hx in (-300.0, -75.0, 200.0)
    ]
    # Slotted 10.2 x 14.0 mm splice bolt holes at inboard end (|X| = 850.9 + x_local = 402.5, 446.5)
    for sx in (-448.4, -404.4):
        for bz in (31.5, 63.5):
            slot = bd.Plane.XZ * bd.Pos(sx, bz) * bd.SlotOverall(14.0, HOLE_3_8)
            cutters.append(bd.extrude(slot, 24.0, both=True))
    # Web holes for scs_shock_tower (|X|=890 -> x_local=39.1 +/- 50.8) & flush front bumper
    for hx in (-11.7, 39.1, 89.9):
        cutters.append(bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    # Symmetric top/bottom flange holes at Y_local=-25.4 (|Y|=330.2) for identical 4-corner interchangeability:
    # crossmembers (-365.9, -230.9, 269.1, 449.1 -> |X|=485, 620, 1120, 1300)
    # leaf hangers & dump hinges (-186.3, -135.5, 363.7, 414.5 -> |X|=690+/-25.4, 1240+/-25.4)
    # Precedent front clip (63.5, 165.1 -> |X|=965.2+/-50.8)
    flange_xs = (-365.9, -230.9, -186.3, -135.5, 63.5, 165.1, 269.1, 363.7, 414.5, 449.1)
    for fx in flange_xs:
        for fz in (t / 2.0, h - t / 2.0):
            cutters.append(bd.Pos(fx, -25.4, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - cutters, "mk4_rail_end")


@model
def mk4_splice_sleeve():
    """HRP-188 (3/16\") 6.30\" inner C-channel rail splice sleeve w/ 8 matched bolt holes (44 mm arm, Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 80.0
    fl = 30.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 160.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(sx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 40.0)
        for sx in (-66.0, -22.0, 22.0, 66.0)
        for bz in (24.0, 56.0)
    ]
    return _steel_charcoal(body - holes, "mk4_splice_sleeve")


@model
def mk4_crossmember():
    """CRS-135 27.5\" nested folded chassis crossmember C-channel w/ bumper & rail flange holes (Qty 6)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 82.0
    fl = 44.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 698.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(0.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(15.0, 40.0)
        for hy in (-210.0, -70.0, 70.0, 210.0)
    ]
    for hy in (-330.2, -120.0, -32.0, 32.0, 120.0, 330.2):
        for fz in (t / 2.0, h - t / 2.0):
            holes.append(bd.Pos(-22.0, hy, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk4_crossmember")


@model
def mk4_front_bumper():
    """HRP-188 (3/16\") flush rail + crossmember bolted recovery/winch front bumper (Qty 1)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    # Slips tightly over X=1282.8..1320.8 Z=387.6..482.6 rail tips & crossmember with vertical bolts at X=1300
    pts = [(-48.0, 100.5), (24.0, 100.5), (24.0, -5.5), (-48.0, -5.5)]
    body, _ = bent_sheet(pts, t, r, 860.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    cutters = [
        bd.extrude(bd.Plane.YZ * bd.Pos(0.0, 47.5) * bd.SlotOverall(160.0, 28.0), 80.0, both=True)
    ]
    # Vertical rail-cap & crossmember bolts at Y=+/-330.2 and +/-120.0, X_local=-20.8 (maps to X_global=1300.0!)
    for sy in (-330.2, -120.0, 120.0, 330.2):
        for fz in (-5.5, 100.5):
            cutters.append(bd.Pos(-20.8, sy, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    # Winch-ready / recovery shackle holes on front face (X_local=24.0) aligned directly w/ Y=+/-120 crossmember bolts
    for wy in (-120.0, 120.0):
        for wz in (28.0, 67.0):
            cutters.append(bd.Pos(24.0, wy, wz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _steel_charcoal(body - cutters, "mk4_front_bumper")


@model
def mk4_rocker_sill():
    """CRS-135 33.5\" perforated cab rocker sill w/ 8x CNC lightening holes (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 58.2
    fl = 44.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 850.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(float(sx), 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 40.0)
        for sx in range(-336, 350, 96)
    ]
    return _steel_charcoal(body - holes, "mk4_rocker_sill")


@model
def mk4_a_pillar():
    """CRS-135 43.9\" 1-piece 10-deg raked A-pillar C-channel w/ zero splice gap (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-28.0 + t / 2.0, -40.0), (-28.0 + t / 2.0, -t / 2.0), (28.0 - t / 2.0, -t / 2.0), (28.0 - t / 2.0, -40.0)]
    body, _ = bent_sheet(pts, t, r, 1114.0, plane="XY", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(0.0, 0.0, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0)
        for pz in (-530.0, -495.0, -190.0, 495.0, 530.0)
    ]
    return _steel_charcoal(body - holes, "mk4_a_pillar")


@model
def mk4_b_pillar():
    """HRP-188 (3/16\") 43.8\" 1-piece vertical folded B-pillar C-channel (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-48.0 + t / 2.0, -44.5), (-48.0 + t / 2.0, -t / 2.0), (48.0 - t / 2.0, -t / 2.0), (48.0 - t / 2.0, -44.5)]
    body, _ = bent_sheet(pts, t, r, 1112.0, plane="XY", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(0.0, 0.0, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0)
        for pz in (-520.0, -255.0, 59.0, 290.0, 514.5)
    ]
    return _steel_charcoal(body - holes, "mk4_b_pillar")


@model
def mk4_harness_bar():
    """HRP-188 (3/16\") 40.6\" bolted B-pillar harness & seatbelt anchor bar (Qty 1)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 64.0
    fl = 44.5
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1031.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    cutters = []
    # Dual 7/16"-20 SAE shoulder-belt anchor bores behind driver & passenger seats (Y=+/-290)
    for hy in (-290.0, 290.0):
        cutters.append(bd.Pos(0.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_7_16 / 2.0, 30.0))
    for hy in (-110.0, 110.0):
        cutters.append(bd.Pos(0.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(13.0, 30.0))
    for hy in (-492.0, 492.0):
        for fz in (t / 2.0, h - t / 2.0):
            cutters.append(bd.Pos(-25.4, hy, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - cutters, "mk4_harness_bar")


@model
def mk4_cowl_brace():
    """CRS-135 40.6\" behind-dash steering column & brake-pedal structural steel cross-brace (Qty 1)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 60.0
    fl = 38.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1031.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    # Steering column clamp bores around Y=+290 + brake pedal upper stay bores at Y=+315
    for hy in (255.0, 325.0):
        holes.append(bd.Pos(0.0, hy, h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    for hy in (-492.0, 492.0):
        for fz in (t / 2.0, h - t / 2.0):
            holes.append(bd.Pos(-19.0, hy, fz) * bd.Cylinder(HOLE_3_8 / 2.0, 20.0))
    return _steel_charcoal(body - holes, "mk4_cowl_brace")


@model
def mk4_seat_rail():
    """CRS-135 38.6\" direct chassis-mounted seat slider cross-rail (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 50.8
    fl = 44.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 980.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = []
    # Bottom flange bolts into main rails at Y=+/-330.2; top flange bolts to COTS seat sliders & seatbelt tabs
    for hy in (-430.0, -330.2, -150.0, 150.0, 330.2, 430.0):
        holes.append(bd.Pos(-22.0, hy, h - t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    for hy in (-330.2, 330.2):
        holes.append(bd.Pos(-22.0, hy, t / 2.0) * bd.Cylinder(HOLE_3_8 / 2.0, 24.0))
    return _steel_charcoal(body - holes, "mk4_seat_rail")


@model
def mk4_roof_side_rail():
    """CRS-135 20.5\" upper canopy roof side rail C-channel bolted flush between A & B pillars (Qty 2)."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 42.0
    fl = 44.5
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 520.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(hx, 0.0, h / 2.0) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0)
        for hx in (-225.0, 225.0)
    ]
    return _steel_charcoal(body - holes, "mk4_roof_side_rail")


@model
def mk4_rear_bulkhead():
    """ALU-125 40.6\"x23.5\" widened solid rear cab bulkhead bolting directly to B-pillars (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 598.0
    fl = 32.0
    pts = [(fl, t / 2.0), (t / 2.0, t / 2.0), (t / 2.0, h - t / 2.0), (fl, h - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1031.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 24.0)
        for by in (-485.0, 0.0, 485.0)
        for bz in (32.0, 299.0, 566.0)
    ]
    return _alu_charcoal(body - holes, "mk4_rear_bulkhead")


@model
def mk4_rear_header_schenk():
    """ALU-125 40.6\" upper rear cab header w/ laser-cut SCHENK branding (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 168.0
    fl = 32.0
    pts = [(fl, t / 2.0), (t / 2.0, t / 2.0), (t / 2.0, h - t / 2.0), (fl, h - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 1031.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    hdr_plane = bd.Plane(origin=(t / 2.0, 0.0, h / 2.0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    cutters = [bd.extrude(hdr_plane * f, 12.0, both=True) for f in schenk_letter_polygons(76.0)]
    for by in (-475.0, 475.0):
        for bz in (36.0, h - 36.0):
            cutters.append(bd.Pos(t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 24.0))
    return _alu_charcoal(body - cutters, "mk4_rear_header_schenk")


@model
def mk4_roof_panel():
    """ALU-125 43.9\"x25.5\" 1-piece perimeter-flanged canopy roof w/ zero center seam (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [(-324.0, -24.0), (-324.0, -t / 2.0), (324.0, -t / 2.0), (324.0, -24.0)]
    body, _ = bent_sheet(pts, t, r, 1114.0, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(hx, hy, -t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 24.0)
        for hx in (-280.0, 0.0, 280.0)
        for hy in (-525.0, 525.0)
    ]
    return _alu_charcoal(body - holes, "mk4_roof_panel")


@model
def mk4_sloped_hood():
    """ALU-125 multi-bend beveled hood lid w/ 35-deg shoulders & standard 2\" hinge pitch (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [
        (-406.0, -72.0),
        (-406.0, -48.0),
        (-318.0, -t / 2.0),
        (318.0, -t / 2.0),
        (406.0, -48.0),
        (406.0, -72.0),
    ]
    body, _ = bent_sheet(pts, t, r, 636.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    holes = [
        bd.Pos(-294.0, hy, -t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0)
        for hy in (-254.0, -152.4, -50.8, 50.8, 152.4, 254.0)
    ]
    return _alu_charcoal(body - holes, "mk4_sloped_hood")


@model
def mk4_nose_cheek():
    """ALU-125 24.1\" sculpted nose side cheek panel w/ angled truss slots (Qty 2)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    h = 148.0
    fl = 24.0
    pts = [(-fl, h - t / 2.0), (-t / 2.0, h - t / 2.0), (-t / 2.0, t / 2.0), (-fl, t / 2.0)]
    body, _ = bent_sheet(pts, t, r, 612.0, plane="YZ", k_factor=k, min_flange=s["min_flange"])
    cutters = []
    for sx, ang in ((-165.0, 14.0), (0.0, 0.0), (165.0, -14.0)):
        slot = bd.Plane.XZ * bd.Pos(sx, h / 2.0) * bd.Rot(0, 0, ang) * bd.SlotOverall(96.0, 46.0)
        cutters.append(bd.extrude(slot, 24.0, both=True))
    for bx in (-275.0, -88.0, 88.0, 275.0):
        for bz in (24.0, h - 24.0):
            cutters.append(bd.Pos(bx, 0.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 24.0))
    return _alu_charcoal(body - cutters, "mk4_nose_cheek")


@model
def mk4_louvered_grille():
    """ALU-125 front grille w/ SCHENK logo, vertical laser-cut louvers & headlights (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    grille_w = 860.0
    grille_h = 205.0
    pts = [(-28.0, t / 2.0), (-t / 2.0, t / 2.0), (-t / 2.0, grille_h - t / 2.0), (-28.0, grille_h - t / 2.0)]
    body, _ = bent_sheet(pts, t, r, grille_w, plane="XZ", k_factor=k, min_flange=s["min_flange"])
    gr_plane = bd.Plane(origin=(-t / 2.0, 0.0, grille_h / 2.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    cutters = [bd.extrude(gr_plane * f, 12.0, both=True) for f in schenk_letter_polygons(56.0)]
    for vy in (-398.0, -242.0, -220.0, -198.0, 198.0, 220.0, 242.0, 398.0):
        v_slot = bd.Plane.YZ * bd.Pos(vy, grille_h / 2.0) * bd.Rot(0, 0, 90) * bd.SlotOverall(116.0, 9.5)
        cutters.append(bd.extrude(v_slot, 20.0, both=True))
    for hy in (-320.0, 320.0):
        cutters.append(bd.Pos(-t / 2.0, hy, grille_h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(52.0, 30.0))
    for by in (-180.0, 180.0):
        for bz in (52.0, grille_h - 52.0):
            cutters.append(bd.Pos(-t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))
    return _alu_charcoal(body - cutters, "mk4_louvered_grille")


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent.parent / "STEP" / "scs_mk4"
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = [
        mk4_rail_center(),
        mk4_rail_end(),
        mk4_splice_sleeve(),
        mk4_crossmember(),
        mk4_front_bumper(),
        mk4_rocker_sill(),
        mk4_a_pillar(),
        mk4_b_pillar(),
        mk4_harness_bar(),
        mk4_cowl_brace(),
        mk4_seat_rail(),
        mk4_roof_side_rail(),
        mk4_rear_bulkhead(),
        mk4_rear_header_schenk(),
        mk4_roof_panel(),
        mk4_sloped_hood(),
        mk4_nose_cheek(),
        mk4_louvered_grille(),
    ]
    for p in parts:
        bd.export_step(p.shape, str(out_dir / f"{p.shape.label}.step"))
