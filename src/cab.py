"""All-90-deg straight-cut Telespar cab, drop-in waterproof tote frunk, hood & fenders."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import glass, metals, plastics, textile

from lib.spec import (
    COLOR_HDPE_WORKTOP,
    COLOR_PANEL_BLACK,
    COLOR_PLYWOOD_LINED,
    COLOR_RUBBER_SEAL,
    COLOR_SCHENK_ORANGE,
    COLOR_SEAT_DARK,
    COLOR_TELESPAR_GALV,
    HDPE_T,
    HOOD_HINGE_POS,
    PLYWOOD_T,
    ROOF_Z_BOT,
    ROOF_Z_TOP,
    T_175,
    T_200,
    X_FRONT_AXLE,
    X_REAR_AXLE,
    Y_FRAME_RAIL,
    Y_WHEEL_CENTER,
    Z_AXLE,
    Z_FRAME_BOT,
    Z_FRAME_TOP,
    fuse_all,
    set_finish,
)
from lib.telespar import telespar_tube
from scs_parts import (
    scs_dash_panel,
    scs_frunk_hood,
    scs_grille_backer,
    scs_schenk_grille,
    scs_telespar_l_gusset,
)


def _galv():
    return materials.zinc_plated("clear")


def _make_tractor_seat(y_center, label):
    """Universal Tractor Supply / UTV vinyl bucket seat."""
    cushion = bd.Pos(95.0, y_center, 665.0) * bd.Box(
        360.0, 410.0, 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    back = (
        bd.Pos(-30.0, y_center, 720.0)
        * bd.Rot(0, -10, 0)
        * bd.Box(65.0, 390.0, 410.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    return set_finish(fuse_all([cushion, back]), label, textile.leather(), COLOR_SEAT_DARK)


def _make_trailer_fender(x_c, y_c, r_in, width, half_deg, label):
    """Build an arched stamped-steel trailer fender shell centered at (x_c, y_c, Z_AXLE)."""
    n_seg = 12
    r_out = r_in + 3.0
    pts_outer = []
    pts_inner = []
    for i in range(n_seg + 1):
        a = math.radians(-half_deg + (2.0 * half_deg) * i / n_seg)
        pts_outer.append((x_c + r_out * math.sin(a), Z_AXLE + r_out * math.cos(a)))
        pts_inner.append((x_c + r_in * math.sin(a), Z_AXLE + r_in * math.cos(a)))
    poly = bd.Polygon(pts_outer + list(reversed(pts_inner)))
    face = bd.Plane.XZ * bd.Face(poly.wire())
    fender = bd.Pos(0.0, y_c, 0.0) * bd.extrude(face, width / 2.0, both=True)
    return set_finish(
        fender,
        label,
        materials.powder_coat(COLOR_PANEL_BLACK, finish="satin", substrate=metals.mild_steel()),
    )


@model
def front_hood_asm():
    """Flat hinged aluminum frunk cover over drop-in waterproof Husky/Plano tote."""
    hood = bd.Pos(*HOOD_HINGE_POS) * scs_frunk_hood().shape
    hood.label = "frunk_hood_lid"
    handle = (
        bd.Pos(*HOOD_HINGE_POS)
        * bd.Pos(590.0, 0.0, 0.5)
        * bd.Box(22.0, 140.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    set_finish(handle, "frunk_hood_handle", plastics.abs_(), COLOR_SCHENK_ORANGE)
    return bd.Compound(children=[hood, handle], label="front_hood_asm")


@model
def cab():
    """90-deg vertical Telespar cab (0 miter cuts), drop-in tote frunk, grille & seats."""
    children = []

    # 1. Box-store 3/4" bedlined plywood cab floor (Z = 491..510.05) & angled toe-board
    floor_flat = bd.Pos(215.0, 0.0, 491.0) * bd.Box(
        720.0, 1066.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    toe_pts = [(565.0, 491.0), (584.0, 491.0), (618.0, 760.0), (599.0, 760.0)]
    toe_board = bd.extrude(bd.Plane.XZ * bd.Polygon(toe_pts), 530.0, both=True)
    cab_floor = fuse_all([floor_flat, toe_board])
    set_finish(cab_floor, "cab_floor", plastics.abs_(), COLOR_PLYWOOD_LINED)
    children.append(cab_floor)

    # 2. Front SCHENK grille (Z=575..780) + orange contrast backer + twin LED headlights
    grille = bd.Pos(1278.0, 0.0, 575.0) * scs_schenk_grille().shape
    grille.label = "schenk_grille"
    children.append(grille)

    gr_backer = (
        bd.Pos(1273.0, 0.0, 677.5)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * scs_grille_backer().shape
    )
    gr_backer.label = "schenk_grille_backer"
    children.append(gr_backer)

    hl_parts = [
        bd.Pos(1275.0, side * 320.0, 677.5) * bd.Rot(0, 90, 0) * bd.Cylinder(49.0, 26.0)
        for side in (-1, 1)
    ]
    headlights = fuse_all(hl_parts)
    set_finish(headlights, "headlights", materials.led_lens("white"))
    children.append(headlights)

    # 3. Drop-In Waterproof Tote Frunk: flat plywood shelf + Husky 20-gal O-ring gasketed tote
    tote_shelf = bd.Pos(955.0, 0.0, 483.5) * bd.Box(
        545.0, 680.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    set_finish(tote_shelf, "frunk_plywood_shelf", plastics.abs_(), COLOR_PLYWOOD_LINED)
    children.append(tote_shelf)

    # Hollow Husky/Plano gasketed tote sitting cleanly on shelf (X in [715..1195], |Y|<=285, Z=[503.5..782])
    tote_outer = bd.Pos(955.0, 0.0, 503.5) * bd.Box(
        480.0, 570.0, 278.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tote_inner = bd.Pos(955.0, 0.0, 511.0) * bd.Box(
        460.0, 550.0, 275.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tote_lip = (
        bd.Pos(955.0, 0.0, 766.0)
        * bd.Box(505.0, 595.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(955.0, 0.0, 762.0)
        * bd.Box(460.0, 550.0, 25.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    tote = (tote_outer - tote_inner) + tote_lip
    set_finish(tote, "frunk_waterproof_tote", plastics.abs_(), "#16191E")
    children.append(tote)

    # Orange snap latches on waterproof tote rim + front hood draw-latches
    tote_snaps = fuse_all(
        [
            bd.Pos(955.0 + sx, sy, 750.0) * bd.Box(48.0, 12.0, 32.0)
            for sx in (-120.0, 120.0)
            for sy in (-304.0, 304.0)
        ]
    )
    set_finish(tote_snaps, "frunk_tote_latches", plastics.tpu(), COLOR_SCHENK_ORANGE)
    children.append(tote_snaps)

    latches = fuse_all(
        [
            bd.Pos(1279.0, sy, 720.0)
            * bd.Box(10.0, 26.0, 28.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
            for sy in (-405.0, 405.0)
        ]
    )
    set_finish(latches, "frunk_draw_latches", plastics.tpu(), COLOR_RUBBER_SEAL)
    children.append(latches)

    # 4. 4x Arched stamped-steel trailer fenders over widened 52" track wheels
    children.append(_make_trailer_fender(X_REAR_AXLE, Y_WHEEL_CENTER, 320.0, 230.0, 48.0, "fender_rl"))
    children.append(_make_trailer_fender(X_REAR_AXLE, -Y_WHEEL_CENTER, 320.0, 230.0, 48.0, "fender_rr"))
    children.append(_make_trailer_fender(X_FRONT_AXLE, Y_WHEEL_CENTER, 368.0, 260.0, 42.0, "fender_fl"))
    children.append(_make_trailer_fender(X_FRONT_AXLE, -Y_WHEEL_CENTER, 368.0, 260.0, 42.0, "fender_fr"))

    # 5. Folded ALU-080 dash, SOC display, steering wheel & pedals
    dash = bd.Pos(485.0, 0.0, 880.0) * scs_dash_panel().shape
    dash.label = "dash_panel"
    children.append(dash)

    dash_screen = bd.Pos(485.0, 0.0, 792.0) * bd.Box(8.0, 132.0, 72.0)
    set_finish(dash_screen, "dash_screen", glass.soda_lime(), "#11151C")
    children.append(dash_screen)

    col_p1 = (469.0, 290.0, 810.0)
    col_p2 = (355.0, 290.0, 940.0)
    sw_dx = col_p2[0] - col_p1[0]
    sw_dz = col_p2[2] - col_p1[2]
    col_len = math.hypot(sw_dx, sw_dz)
    sw_plane = bd.Plane(origin=col_p2, z_dir=(sw_dx, 0.0, sw_dz))
    sw_rim = bd.Torus(major_radius=165.0, minor_radius=13.0)
    sw_hub = bd.Cylinder(36.0, 34.0)
    sw_col = bd.Pos(0.0, 0.0, -(col_len + 10.0) / 2.0) * bd.Cylinder(17.0, col_len - 10.0)
    sw_spokes = [
        bd.Rot(0, 0, a) * bd.Pos(92.0, 0.0, 0.0) * bd.Box(146.0, 20.0, 12.0)
        for a in (0.0, 120.0, 240.0)
    ]
    steering_wheel = sw_plane.location * fuse_all([sw_rim, sw_hub, sw_col] + sw_spokes)
    assert steering_wheel.volume > 0, f"Inverted steering wheel: {steering_wheel.volume}"
    set_finish(steering_wheel, "steering_wheel", plastics.tpu(), "#1A1C20")
    children.append(steering_wheel)

    pedals = fuse_all(
        [
            bd.Pos(520.0, 220.0, 560.0) * bd.Rot(0, -30, 0) * bd.Box(14.0, 50.0, 80.0),
            bd.Pos(510.0, 330.0, 570.0) * bd.Rot(0, -30, 0) * bd.Box(16.0, 90.0, 68.0),
        ]
    )
    set_finish(pedals, "pedals", metals.aluminum())
    children.append(pedals)

    # 6. Telespar 1-3/4" seat base (Z=511..664) + 2x universal vinyl tractor seats
    seat_ped = bd.Pos(85.0, 0.0, 511.0 + 153.0 / 2.0) * bd.Box(260.0, 980.0, 153.0)
    set_finish(seat_ped, "seat_pedestal", _galv(), COLOR_TELESPAR_GALV)
    children.append(seat_ped)
    children.append(_make_tractor_seat(290.0, "driver_seat"))
    children.append(_make_tractor_seat(-290.0, "passenger_seat"))

    # 7. ALL-90-DEG Straight-Cut Vertical 2" Telespar Cab Cage (ZERO miter cuts!)
    cage_parts = []
    outrigger_len = 560.0 - 25.4 - (Y_FRAME_RAIL + T_200 / 2.0) - 2.0
    outrigger_yc = (Y_FRAME_RAIL + T_200 / 2.0 + 560.0 - 25.4) / 2.0
    z_frame_c = (Z_FRAME_BOT + Z_FRAME_TOP) / 2.0
    z_roof_c = (ROOF_Z_BOT + ROOF_Z_TOP) / 2.0

    for side in (-1, 1):
        y_c = side * 560.0
        for ox in (-180.0, 620.0):
            cage_parts.append(
                bd.Pos(ox, side * outrigger_yc, z_frame_c)
                * telespar_tube(outrigger_len, T_200, axis="Y", hole_pitch=25.4)
            )
            # Full-height vertical A-pillars (X=+620) & B-pillars (X=-180): all 90-deg straight cuts!
            cage_parts.append(
                bd.Pos(ox, y_c, (432.0 + 1639.0) / 2.0)
                * telespar_tube(1207.0, T_200, axis="Z", hole_pitch=50.8)
            )
        # Straight overhead 2" Telespar roof side rail (X in [-205, +645], Z=1641..1691.8)
        cage_parts.append(
            bd.Pos(220.0, y_c, z_roof_c)
            * telespar_tube(850.0, T_200, axis="X", hole_pitch=50.8)
        )
        # Vertical 2" nose posts tying X=1260 crossmember up to grille (483..574)
        cage_parts.append(
            bd.Pos(1260.0, side * Y_FRAME_RAIL, (483.2 + 574.0) / 2.0)
            * telespar_tube(90.8, T_200, axis="Z", hole_pitch=25.4)
        )

    for rx, rz in ((-180.0, z_roof_c), (620.0, z_roof_c), (-180.0, 1140.0)):
        cage_parts.append(
            bd.Pos(rx, 0.0, rz) * telespar_tube(1067.0, T_200, axis="Y", hole_pitch=50.8)
        )
    cage_parts.append(
        bd.Pos(-180.0, 0.0, 680.0) * telespar_tube(1067.0, T_175, axis="Y", hole_pitch=50.8)
    )

    cab_cage = fuse_all(cage_parts)
    set_finish(cab_cage, "telespar_cab_cage", _galv(), COLOR_TELESPAR_GALV)
    children.append(cab_cage)

    # Identical 6"x6" L-gusset plates on all 4 vertical roof corners
    gusset_shape = scs_telespar_l_gusset().shape
    for c_tag, gx, rot_y in (("rear", -205.0, 0.0), ("front", 645.0, 90.0)):
        for side, tag in ((1, "l"), (-1, "r")):
            y_g = side * (560.0 + T_200 / 2.0 + 0.5 + 4.775 / 2.0)
            ang = -90.0 if c_tag == "rear" else 180.0
            rg = (
                bd.Pos(gx, y_g, ROOF_Z_TOP)
                * bd.Rot(90, 0, 0)
                * bd.Rot(0, 0, ang)
                * gusset_shape
            )
            rg.label = f"roof_gusset_{c_tag}_{tag}"
            children.append(rg)

    # 8. 48V -> 120V 2,000W Jobsite Inverter mounted at Z=1145..1295
    inv_box = bd.Pos(-154.0, 0.0, 1145.0) * bd.Box(
        82.0, 260.0, 150.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)
    )
    set_finish(
        inv_box,
        "inverter_2000w",
        materials.powder_coat(COLOR_SCHENK_ORANGE, finish="satin", substrate=metals.aluminum()),
    )
    children.append(inv_box)

    inv_outlet = bd.Pos(-71.0, 65.0, 1220.0) * bd.Box(
        8.0, 85.0, 52.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    set_finish(inv_outlet, "inverter_gfci_outlets", plastics.abs_(), COLOR_HDPE_WORKTOP)
    children.append(inv_outlet)

    # 9. Full-length 1/4" Black HDPE Canopy Roof + 20" LED Roof Lightbar + Vertical Half Windshield
    roof = bd.Pos(220.0, 0.0, ROOF_Z_TOP + 1.0) * bd.Box(
        880.0, 1180.0, HDPE_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    set_finish(roof, "roof_panel", plastics.abs_(), COLOR_PANEL_BLACK)
    children.append(roof)

    lightbar_housing = bd.Pos(610.0, 0.0, ROOF_Z_TOP + 1.5 + HDPE_T + 26.0) * bd.Box(55.0, 510.0, 50.0)
    set_finish(lightbar_housing, "lightbar_housing", plastics.abs_(), "#141619")
    children.append(lightbar_housing)

    lightbar_lens = bd.Pos(638.5, 0.0, ROOF_Z_TOP + 1.5 + HDPE_T + 26.0) * bd.Box(
        8.0, 490.0, 36.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    set_finish(lightbar_lens, "lightbar_lens", materials.led_lens("white"))
    children.append(lightbar_lens)

    # Simple flat vertical 1/4" polycarbonate half windshield clamped right across A-pillars (X=648)
    windshield = bd.Pos(649.0, 0.0, 1020.0) * bd.Box(HDPE_T, 1060.0, 390.0)
    set_finish(windshield, "half_windshield", glass.soda_lime(), "#DDEEFF")
    children.append(windshield)

    return bd.Compound(children=children, label="cab")


if __name__ == "__main__":
    cab()
    front_hood_asm()
