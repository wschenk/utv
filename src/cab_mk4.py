"""SCHENK Mk 4.1 Sculpted Sheet-Metal Cab: 1-pc roof/A-pillars, brakes, steering, harness bar & HV safety."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import glass, metals, plastics, textile

from lib.spec import (
    COLOR_CHASSIS_CHARCOAL,
    COLOR_PANEL_BLACK,
    COLOR_PLYWOOD_LINED,
    COLOR_RUBBER_SEAL,
    COLOR_SCHENK_ORANGE,
    COLOR_SEAT_DARK,
    COLOR_YELLOW_ZINC,
    HDPE_T,
    PLYWOOD_T,
    T_200,
    X_FRONT_AXLE,
    X_REAR_AXLE,
    Y_FRAME_RAIL,
    Y_WHEEL_CENTER,
    Z_AXLE,
    Z_FRAME_TOP,
    Z_RAIL_BOT,
    fuse_all,
    set_finish,
)
from scs_mk4_parts import (
    mk4_a_pillar,
    mk4_b_pillar,
    mk4_cowl_brace,
    mk4_harness_bar,
    mk4_louvered_grille,
    mk4_nose_cheek,
    mk4_rear_bulkhead,
    mk4_rear_header_schenk,
    mk4_rocker_sill,
    mk4_roof_panel,
    mk4_roof_side_rail,
    mk4_seat_rail,
    mk4_sloped_hood,
)
from scs_parts import scs_dash_panel

ROOF_Z_BOT_MK4 = 1645.0
HOOD_HINGE_POS_MK4 = (662.0, 0.0, 884.0)
HOOD_PITCH_DEG_MK4 = 4.5


def _charcoal():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


def _shaft_between(p1, p2, r):
    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(
        origin=((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0),
        z_dir=(dx, dy, dz),
    )
    return plane.location * bd.Cylinder(r, length)


def _make_contoured_seat(y_center: float, label: str):
    """Build a sculpted COTS off-road UTV bucket seat mounted on raised risers (Z=684 base, X=-45 mm shifted)."""
    base_core = bd.Pos(80.0, y_center, 684.0) * bd.Box(
        356.0, 340.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    thigh_bolsters = [
        bd.Pos(85.0, y_center + sy * 174.0, 693.0)
        * bd.Rot(sy * -14.0, 0, 0)
        * bd.Box(330.0, 54.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1, 1)
    ]
    back_core = (
        bd.Pos(-43.0, y_center, 742.0)
        * bd.Rot(0, -11, 0)
        * bd.Box(58.0, 325.0, 355.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    side_bolsters = [
        bd.Pos(-33.0, y_center + sy * 166.0, 753.0)
        * bd.Rot(0, -11, sy * 18.0)
        * bd.Box(84.0, 48.0, 315.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1, 1)
    ]
    headrest = (
        bd.Pos(-97.0, y_center, 1093.0)
        * bd.Rot(0, -3, 0)
        * bd.Box(54.0, 210.0, 128.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    raw = fuse_all([base_core] + thigh_bolsters + [back_core] + side_bolsters + [headrest])
    try:
        smooth = bd.fillet(raw.edges(), 8.0)
    except Exception:
        smooth = raw
    return set_finish(smooth, label, textile.leather(), COLOR_SEAT_DARK)


def _make_flared_fender(x_c: float, y_c: float, side: int, r_in: float, width: float, half_deg: float, label: str):
    """Build a rounded molded COTS polyethylene UTV fender flare."""
    n_seg = 16
    r_out = r_in + 8.0
    pts_outer, pts_inner = [], []
    for i in range(n_seg + 1):
        a = math.radians(-half_deg + (2.0 * half_deg) * i / n_seg)
        pts_outer.append((x_c + r_out * math.sin(a), Z_AXLE + r_out * math.cos(a)))
        pts_inner.append((x_c + r_in * math.sin(a), Z_AXLE + r_in * math.cos(a)))
    face = bd.Plane.XZ * bd.Face(bd.Polygon(pts_outer + list(reversed(pts_inner))).wire())
    y_shift = side * (-36.0)
    arch = bd.Pos(0.0, y_c + y_shift, 0.0) * bd.extrude(face, width / 2.0, both=True)
    pts_lip_o, pts_lip_i = [], []
    for i in range(n_seg + 1):
        a = math.radians(-half_deg + (2.0 * half_deg) * i / n_seg)
        pts_lip_o.append((x_c + (r_out + 1.0) * math.sin(a), Z_AXLE + (r_out + 1.0) * math.cos(a)))
        pts_lip_i.append((x_c + (r_in - 16.0) * math.sin(a), Z_AXLE + (r_in - 16.0) * math.cos(a)))
    lip_face = bd.Plane.XZ * bd.Face(bd.Polygon(pts_lip_o + list(reversed(pts_lip_i))).wire())
    y_outer_edge = y_c + y_shift + side * (width / 2.0 - 4.0)
    lip = bd.Pos(0.0, y_outer_edge, 0.0) * bd.extrude(lip_face, 4.0, both=True)
    return set_finish(fuse_all([arch, lip]), label, plastics.abs_(), COLOR_PANEL_BLACK)


@model
def front_hood_mk4_asm():
    """Sloped 4.5-deg multi-bend beveled aluminum hood over waterproof Husky tote."""
    hood_shape = mk4_sloped_hood().shape
    hood = (
        bd.Pos(*HOOD_HINGE_POS_MK4)
        * bd.Rot(0, HOOD_PITCH_DEG_MK4, 0)
        * bd.Pos(318.0, 0.0, 0.0)
        * hood_shape
    )
    hood.label = "frunk_hood_lid"
    handle = (
        bd.Pos(*HOOD_HINGE_POS_MK4)
        * bd.Rot(0, HOOD_PITCH_DEG_MK4, 0)
        * bd.Pos(590.0, 0.0, 2.5)
        * bd.Box(24.0, 144.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    set_finish(handle, "frunk_hood_handle", plastics.abs_(), COLOR_SCHENK_ORANGE)
    return bd.Compound(children=[hood, handle], label="front_hood_mk4_asm")


@model
def cab_mk4():
    """Mk 4.1 Studio Cab: 4-wheel brakes, continuous steering, harness bar, 1-pc A-pillars & roof."""
    children = []

    # 1. Option A Adult Cab floor + recessed between-tires footbox extension (toe-board at X=735..782)
    floor_flat = bd.Pos(223.5, 0.0, 491.0) * bd.Box(
        783.0, 1024.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    footbox_floor = bd.Pos(675.0, 0.0, 491.0) * bd.Box(
        130.0, 780.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    toe_pts = [(720.0, 491.0), (739.0, 491.0), (765.0, 760.0), (746.0, 760.0)]
    toe_board = bd.extrude(bd.Plane.XZ * bd.Polygon(toe_pts), 390.0, both=True)
    kick_pts = [(615.0, 510.0), (720.0, 510.0), (746.0, 760.0), (615.0, 760.0)]
    kick_sides = [
        bd.Pos(0.0, side * 380.0, 0.0) * bd.extrude(bd.Plane.XZ * bd.Polygon(kick_pts), 9.5, both=True)
        for side in (-1, 1)
    ]
    steer_pass = _shaft_between((685.0, 290.0, 810.0), (888.0, 240.0, 346.0), 24.0)
    children.append(
        set_finish(
            fuse_all([floor_flat, footbox_floor, toe_board] + kick_sides) - [steer_pass],
            "cab_floor",
            plastics.abs_(),
            COLOR_PLYWOOD_LINED,
        )
    )

    # 2. Louvered Front SCHENK Grille (Z=550..755) + Twin 4" Headlights + Orange Vinyl Backing Trim
    grille = bd.Pos(1278.0, 0.0, 550.0) * mk4_louvered_grille().shape
    grille.label = "schenk_grille"
    children.append(grille)

    hl_parts = [
        bd.Pos(1275.0, side * 320.0, 652.5) * bd.Rot(0, 90, 0) * bd.Cylinder(49.0, 26.0)
        for side in (-1, 1)
    ]
    children.append(set_finish(fuse_all(hl_parts), "headlights", materials.led_lens("white")))

    bezels = [
        bd.Pos(1282.5, side * 320.0, 652.5)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(55.5, 6.0) - bd.Cylinder(50.2, 8.0))
        for side in (-1, 1)
    ]
    children.append(set_finish(fuse_all(bezels), "mk4_headlight_bezels", _charcoal()))

    # Twin Rear LED Tail/Brake/Turn Light Pods on rear chassis corners
    tail_lights = fuse_all(
        [bd.Pos(-1324.0, sy, 435.0) * bd.Box(16.0, 120.0, 46.0) for sy in (-435.0, 435.0)]
    )
    children.append(set_finish(tail_lights, "rear_tail_brake_lights", materials.led_lens("red")))

    # 3. Drop-In Waterproof Tote Frunk offset -45 mm passenger-side (clears Y=+240..290 steering & X=765 toe-board)
    tote_shelf = bd.Pos(1005.0, -45.0, 483.5) * bd.Box(
        455.0, 500.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    children.append(set_finish(tote_shelf, "frunk_plywood_shelf", plastics.abs_(), COLOR_PLYWOOD_LINED))

    tote_outer = bd.Pos(1005.0, -45.0, 503.5) * bd.Box(
        450.0, 505.0, 248.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tote_inner = bd.Pos(1005.0, -45.0, 511.0) * bd.Box(
        430.0, 485.0, 245.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tote_lip = (
        bd.Pos(1005.0, -45.0, 738.0)
        * bd.Box(475.0, 525.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(1005.0, -45.0, 734.0)
        * bd.Box(430.0, 485.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    children.append(set_finish((tote_outer - tote_inner) + tote_lip, "frunk_waterproof_tote", plastics.abs_(), "#16191E"))

    tote_snaps = fuse_all(
        [
            bd.Pos(1005.0 + sx, -45.0 + sy, 725.0) * bd.Box(48.0, 12.0, 30.0)
            for sx in (-110.0, 110.0)
            for sy in (-269.0, 269.0)
        ]
    )
    children.append(set_finish(tote_snaps, "frunk_tote_latches", plastics.tpu(), COLOR_SCHENK_ORANGE))

    latches = fuse_all(
        [
            bd.Pos(1279.0, sy, 710.0)
            * bd.Box(10.0, 26.0, 28.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
            for sy in (-395.0, 395.0)
        ]
    )
    children.append(set_finish(latches, "frunk_draw_latches", plastics.tpu(), COLOR_RUBBER_SEAL))

    cheek_shape = mk4_nose_cheek().shape
    for side, tag in ((1, "l"), (-1, "r")):
        chk = (
            bd.Pos(938.0, side * 417.0, 580.0)
            * (bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180))
            * cheek_shape
        )
        chk.label = f"mk4_nose_cheek_{tag}"
        children.append(chk)

    # 4. 4x Molded Rounded Polyethylene Flared Fender Arches
    children.append(_make_flared_fender(X_REAR_AXLE, Y_WHEEL_CENTER, 1, 320.0, 290.0, 50.0, "fender_rl"))
    children.append(_make_flared_fender(X_REAR_AXLE, -Y_WHEEL_CENTER, -1, 320.0, 290.0, 50.0, "fender_rr"))
    children.append(_make_flared_fender(X_FRONT_AXLE, Y_WHEEL_CENTER, 1, 368.0, 300.0, 44.0, "fender_fl"))
    children.append(_make_flared_fender(X_FRONT_AXLE, -Y_WHEEL_CENTER, -1, 368.0, 300.0, 44.0, "fender_fr"))

    # 5. Raised Dash (+120 mm knee clearance), Steeper UTV Steering Column, Cowl Brace & E-Stop
    dash = bd.Pos(565.0, 0.0, 1000.0) * scs_dash_panel().shape
    dash.label = "dash_panel"
    children.append(dash)

    cowl_brace = bd.Pos(640.0, 0.0, 930.0) * mk4_cowl_brace().shape
    cowl_brace.label = "mk4_cowl_brace"
    children.append(cowl_brace)

    # Phase 1 bolted steel dash stanchions grounding mk4_cowl_brace directly to front outriggers (outside footbox)
    dash_stanchions = fuse_all(
        [
            bd.Pos(632.0, side * 440.0, 483.0)
            * bd.Box(32.0, 32.0, 446.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for side in (-1, 1)
        ]
    )
    children.append(set_finish(dash_stanchions, "mk4_dash_stanchions", _charcoal()))

    children.append(set_finish(bd.Pos(565.0, 0.0, 912.0) * bd.Box(8.0, 132.0, 72.0), "dash_screen", glass.soda_lime(), "#11151C"))
    estop = bd.Pos(552.0, -400.0, 900.0) * bd.Rot(0, 90, 0) * bd.Cylinder(17.0, 26.0)
    children.append(set_finish(estop, "dash_estop_button", plastics.abs_(), "#D32F2F"))

    col_p1 = (675.0, 290.0, 820.0)
    col_p2 = (400.0, 290.0, 1110.0)
    sw_dx, sw_dz = col_p2[0] - col_p1[0], col_p2[2] - col_p1[2]
    col_len = math.hypot(sw_dx, sw_dz)
    sw_plane = bd.Plane(origin=col_p2, z_dir=(sw_dx, 0.0, sw_dz))
    sw_rim = bd.Torus(major_radius=165.0, minor_radius=13.0)
    sw_hub = bd.Cylinder(36.0, 34.0)
    sw_col = bd.Pos(0.0, 0.0, -(col_len + 10.0) / 2.0) * bd.Cylinder(17.0, col_len - 16.0)
    sw_spokes = [bd.Rot(0, 0, a) * bd.Pos(92.0, 0.0, 0.0) * bd.Box(146.0, 20.0, 12.0) for a in (0.0, 120.0, 240.0)]
    steering_wheel = sw_plane.location * fuse_all([sw_rim, sw_hub, sw_col] + sw_spokes)
    children.append(set_finish(steering_wheel, "steering_wheel", plastics.tpu(), "#1A1C20"))

    # Continuous single-U-joint Precedent intermediate shaft (20.6° angle, tucked forward through upper toe-board)
    shaft_u1 = _shaft_between((681.5, 290.0, 813.0), (693.0, 285.8, 784.0), 14.5)
    shaft_mid = _shaft_between((693.5, 285.7, 783.0), (883.0, 241.2, 357.0), 10.5)
    ujoint = _shaft_between((883.2, 241.2, 356.5), (881.5, 241.5, 340.5), 14.0)
    children.append(set_finish(fuse_all([shaft_u1, shaft_mid, ujoint]), "precedent_intermediate_shaft", metals.mild_steel()))

    # 6. Floor-Mount Hydraulic Brake Pedal + Master Cylinder + Throttle (cleanly inside X<=718 behind toe-board!)
    pedal_mount = bd.Pos(680.0, 325.0, 513.0) * bd.Box(70.0, 82.0, 62.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    master_cyl = bd.Pos(684.0, 325.0, 562.0) * bd.Rot(0, 90, 0) * bd.Cylinder(16.0, 64.0)
    reservoir = bd.Pos(694.0, 325.0, 598.0) * bd.Cylinder(22.0, 40.0)
    brake_arm = bd.Pos(658.0, 325.0, 576.0) * bd.Rot(0, -24, 0) * bd.Box(12.0, 24.0, 96.0)
    brake_pad = bd.Pos(640.0, 325.0, 608.0) * bd.Rot(0, -24, 0) * bd.Box(14.0, 86.0, 62.0)
    throttle_ped = bd.Pos(664.0, 200.0, 574.0) * bd.Rot(0, -30, 0) * bd.Box(14.0, 50.0, 85.0)
    children.append(
        set_finish(
            fuse_all([pedal_mount, master_cyl, reservoir, brake_arm, brake_pad, throttle_ped]),
            "brake_master_and_pedals",
            metals.aluminum(),
        )
    )

    hb_base = bd.Pos(235.0, 0.0, 511.0) * bd.Box(140.0, 48.0, 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    hb_lever = bd.Pos(215.0, 0.0, 635.0) * bd.Rot(0, -26, 0) * bd.Box(22.0, 20.0, 210.0)
    children.append(set_finish(fuse_all([hb_base, hb_lever]), "center_handbrake_lever", _charcoal()))

    # 7. Steel Seat Slider Cross-Rails (shifted -20 mm back) + Raised Risers (+72 mm) + Contoured Seats & Hip Bars
    for idx, sx in enumerate((-130.0, 115.0)):
        sr = bd.Pos(sx + 22.0, 0.0, 511.0) * mk4_seat_rail().shape
        sr.label = f"mk4_seat_rail_{idx}"
        children.append(sr)
    risers = fuse_all(
        [
            bd.Pos(sx, sy, 562.5)
            * bd.Box(44.0, 44.0, 120.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for sx in (-130.0, 115.0)
            for sy in (-430.0, -150.0, 150.0, 430.0)
        ]
    )
    children.append(set_finish(risers, "seat_slider_risers", _charcoal()))

    children.append(_make_contoured_seat(290.0, "driver_seat"))
    children.append(_make_contoured_seat(-290.0, "passenger_seat"))

    grab_bars = []
    for side in (-1, 1):
        y_g = side * 534.0
        grab_bars.extend(
            [
                bd.Pos(105.0, y_g, 865.0) * bd.Rot(0, 90, 0) * bd.Cylinder(13.0, 185.0),
                bd.Pos(195.0, y_g, 679.0) * bd.Cylinder(13.0, 370.0),
                bd.Pos(15.0, y_g, 679.0) * bd.Cylinder(13.0, 370.0),
                bd.Pos(195.0, y_g, 865.0) * bd.Sphere(13.0),
                bd.Pos(15.0, y_g, 865.0) * bd.Sphere(13.0),
            ]
        )
    children.append(set_finish(fuse_all(grab_bars), "mk4_hip_grab_bars", _charcoal()))

    # 8. Bolted Steel Cab Structure from ACTUAL Exported STEPs
    outrigger_len = 515.0 - 357.5
    outrigger_yc = (357.5 + 515.0) / 2.0
    metal_cab_parts = []
    for side in (-1, 1):
        for ox in (-157.0, 618.0):
            metal_cab_parts.append(
                bd.Pos(ox, side * outrigger_yc, (Z_RAIL_BOT + Z_FRAME_TOP) / 2.0)
                * bd.Box(54.0, outrigger_len, 95.0)
            )
        kick_face = bd.Plane.XZ * bd.Face(
            bd.Polygon([(-108.5, 491.0), (-15.0, 491.0), (-108.5, 585.0)]).wire()
        )
        metal_cab_parts.append(
            bd.Pos(0.0, side * (560.0 - 22.25), 0.0) * bd.extrude(kick_face, 22.0, both=True)
        )
        metal_cab_parts.append(
            bd.Pos(1240.0, side * Y_FRAME_RAIL, (483.2 + 549.0) / 2.0) * bd.Box(50.8, 50.8, 65.8)
        )
    children.append(set_finish(fuse_all(metal_cab_parts), "mk4_cab_outriggers_posts", _charcoal()))

    sill_shape = mk4_rocker_sill().shape
    ap_shape = mk4_a_pillar().shape
    bp_shape = mk4_b_pillar().shape
    rsr_shape = mk4_roof_side_rail().shape
    cab_yellow_bolts = []

    for side, tag in ((1, "l"), (-1, "r")):
        rot = bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180)
        sill = bd.Pos(220.0, side * 560.0, 431.8) * rot * sill_shape
        sill.label = f"mk4_rocker_sill_{tag}"
        children.append(sill)

        ap = bd.Pos(540.0, side * 560.0, 1094.0) * bd.Rot(0, -10.0, 0) * rot * ap_shape
        ap.label = f"mk4_a_pillar_{tag}"
        children.append(ap)

        bp = bd.Pos(-157.0, side * 560.0, 1088.0) * rot * bp_shape
        bp.label = f"mk4_b_pillar_{tag}"
        children.append(bp)

        rsr = bd.Pos(152.0, side * 560.0, 1602.5) * rot * rsr_shape
        rsr.label = f"mk4_roof_side_rail_{tag}"
        children.append(rsr)

        for bz in (568.0, 833.0, 1147.0, 1378.0, 1602.5):
            cab_yellow_bolts.append(bd.Pos(-157.0, side * 562.2, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(6.5, 4.0))
        for az in (565.0, 865.0, 1602.5):
            ax = 636.7 - (az - 545.5) * math.tan(math.radians(10.0))
            cab_yellow_bolts.append(bd.Pos(ax, side * 562.2, az) * bd.Rot(90, 0, 0) * bd.Cylinder(6.5, 4.0))

    children.append(
        set_finish(fuse_all(cab_yellow_bolts), "mk4_cab_grade8_bolts", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC)
    )

    # 9. Raised Bolted HRP-188 Harness Bar + Solid Bulkhead + Rear SCHENK Header + 1-Pc Canopy Roof
    hbar = bd.Pos(-157.0, 0.0, 1118.0) * mk4_harness_bar().shape
    hbar.label = "mk4_harness_bar"
    children.append(hbar)

    bh_main = bd.Pos(-202.0, 0.0, 512.0) * mk4_rear_bulkhead().shape
    bh_main.label = "mk4_rear_cab_bulkhead"
    children.append(bh_main)

    hdr = bd.Pos(-202.0, 0.0, 1472.0) * mk4_rear_header_schenk().shape
    hdr.label = "mk4_rear_header_schenk"
    children.append(hdr)

    roof = bd.Pos(140.0, 0.0, 1673.5) * mk4_roof_panel().shape
    roof.label = "mk4_flanged_roof_panel"
    children.append(roof)

    lb_housing = bd.Pos(385.0, 0.0, 1698.5) * bd.Box(55.0, 510.0, 44.0)
    children.append(set_finish(lb_housing, "lightbar_housing", plastics.abs_(), "#141619"))
    lb_lens = bd.Pos(413.5, 0.0, 1698.5) * bd.Box(8.0, 490.0, 32.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    children.append(set_finish(lb_lens, "lightbar_lens", materials.led_lens("white")))

    # COTS Clamp-On UTV Polycarbonate Half Windshield
    ws_center_z = 1205.0
    ws_center_x = 636.7 - (ws_center_z - 545.5) * math.tan(math.radians(10.0)) + 48.0
    windshield = bd.Pos(ws_center_x, 0.0, ws_center_z) * bd.Rot(0, -10.0, 0) * bd.Box(HDPE_T, 1028.0, 360.0)
    children.append(set_finish(windshield, "half_windshield", glass.soda_lime(), "#DDEEFF"))

    return bd.Compound(children=children, label="cab_mk4")


if __name__ == "__main__":
    cab_mk4()
