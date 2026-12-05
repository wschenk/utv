"""SCHENK Mk 5 Studio Cab: straight 1-U-joint 3/4\"-DD steering, dual bearings, steel pedal tray & zero-gap overlaps."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import glass, metals, plastics, textile

from lib.spec_mk5 import (
    A_PILLAR_BASE_X,
    A_PILLAR_BASE_Z,
    A_PILLAR_RAKE_DEG,
    B_PILLAR_X,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_PANEL_BLACK,
    COLOR_PLYWOOD_LINED,
    COLOR_RUBBER_SEAL,
    COLOR_SCHENK_ORANGE,
    COLOR_SEAT_DARK,
    COLOR_YELLOW_ZINC,
    COWL_X_FRONT,
    GAP_COAT,
    HDPE_T,
    HOOD_HINGE_POS_MK5,
    HOOD_PITCH_DEG_MK5,
    PLYWOOD_T,
    STEER_BEARING_BOT_X,
    STEER_BEARING_BOT_Z,
    STEER_BEARING_TOP_X,
    STEER_BEARING_TOP_Z,
    STEER_COL_LEN,
    STEER_PINION_POS,
    STEER_WHEEL_POS,
    STEER_Y,
    X_FRONT_AXLE,
    X_REAR_AXLE,
    Y_CAB_PILLAR_OUT,
    Y_FRAME_RAIL,
    Y_RAIL_OUT,
    Y_WHEEL_CENTER,
    Z_AXLE,
    Z_FRAME_TOP,
    fuse_all,
    set_finish,
)
from scs_mk5_parts import (
    mk5_a_pillar,
    mk5_b_pillar,
    mk5_cowl_brace,
    mk5_dash_panel,
    mk5_harness_bar,
    mk5_louvered_grille,
    mk5_nose_side_panel,
    mk5_pedal_tray,
    mk5_rear_bulkhead,
    mk5_rear_header_schenk,
    mk5_rocker_sill,
    mk5_roof_panel,
    mk5_roof_side_rail,
    mk5_seat_pedestal,
    mk5_sloped_hood,
    mk5_steering_saddle,
)


def _charcoal():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


def _tube_between(p1, p2, r):
    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(
        origin=((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0),
        z_dir=(dx, dy, dz),
    )
    return plane.location * bd.Cylinder(r, length)


def _make_contoured_seat(y_center: float, label: str):
    """Contoured COTS UTV bucket seat mounted atop mk5_seat_pedestal (+55 mm fwd, clear of harness bar!)."""
    base_core = bd.Pos(75.0, y_center, 626.0) * bd.Box(356.0, 340.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    thigh_bolsters = [
        bd.Pos(80.0, y_center + sy * 174.0, 635.0)
        * bd.Rot(sy * -14.0, 0, 0)
        * bd.Box(330.0, 54.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1, 1)
    ]
    back_core = bd.Pos(-48.0, y_center, 684.0) * bd.Rot(0, -11, 0) * bd.Box(58.0, 325.0, 355.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    side_bolsters = [
        bd.Pos(-38.0, y_center + sy * 166.0, 695.0)
        * bd.Rot(0, -11, sy * 18.0)
        * bd.Box(84.0, 48.0, 315.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1, 1)
    ]
    headrest = bd.Pos(-102.0, y_center, 1035.0) * bd.Rot(0, -3, 0) * bd.Box(54.0, 210.0, 128.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    raw = fuse_all([base_core] + thigh_bolsters + [back_core] + side_bolsters + [headrest])
    try:
        smooth = bd.fillet(raw.edges(), 8.0)
    except Exception:
        smooth = raw
    return set_finish(smooth, label, textile.leather(), COLOR_SEAT_DARK)


def _make_flared_fender(x_c: float, y_c: float, side: int, r_in: float, width: float, half_deg: float, label: str):
    """Molded COTS UTV fender flare w/ visible bolted L-brackets outboard of bed crossmembers."""
    n_seg = 16
    r_out = r_in + 8.0
    pts_outer, pts_inner = [], []
    for i in range(n_seg + 1):
        a = math.radians(-half_deg + (2.0 * half_deg) * i / n_seg)
        pts_outer.append((x_c + r_out * math.sin(a), Z_AXLE + r_out * math.cos(a)))
        pts_inner.append((x_c + r_in * math.sin(a), Z_AXLE + r_in * math.cos(a)))
    face = bd.Plane.XZ * bd.Face(bd.Polygon(pts_outer + list(reversed(pts_inner))).wire())
    arch = bd.Pos(0.0, y_c, 0.0) * bd.extrude(face, width / 2.0, both=True)
    pts_lip_o, pts_lip_i = [], []
    for i in range(n_seg + 1):
        a = math.radians(-half_deg + (2.0 * half_deg) * i / n_seg)
        pts_lip_o.append((x_c + (r_out + 1.0) * math.sin(a), Z_AXLE + (r_out + 1.0) * math.cos(a)))
        pts_lip_i.append((x_c + (r_in - 16.0) * math.sin(a), Z_AXLE + (r_in - 16.0) * math.cos(a)))
    lip_face = bd.Plane.XZ * bd.Face(bd.Polygon(pts_lip_o + list(reversed(pts_lip_i))).wire())
    y_outer_edge = y_c + side * (width / 2.0 - 4.0)
    lip = bd.Pos(0.0, y_outer_edge, 0.0) * bd.extrude(lip_face, 4.0, both=True)
    stays = [
        bd.Pos(x_c + sx, side * 572.0, Z_AXLE + r_in * math.cos(math.radians(22)) - 22.0)
        * bd.Box(24.0, 24.0, 26.0)
        for sx in (-120.0, 120.0)
    ]
    return set_finish(fuse_all([arch, lip] + stays), label, plastics.abs_(), COLOR_PANEL_BLACK)


@model
def front_hood_mk5_asm():
    """ALU-125 sloped hood hinged cleanly ahead/above cowl brace (Z=886) + rubber latches."""
    hood_shape = mk5_sloped_hood().shape
    hood = (
        bd.Pos(*HOOD_HINGE_POS_MK5)
        * bd.Rot(0, HOOD_PITCH_DEG_MK5, 0)
        * bd.Pos(314.0, 0.0, 0.0)
        * hood_shape
    )
    hood.label = "frunk_hood_lid"
    handle = (
        bd.Pos(*HOOD_HINGE_POS_MK5)
        * bd.Rot(0, HOOD_PITCH_DEG_MK5, 0)
        * bd.Pos(586.0, 0.0, 2.5)
        * bd.Box(24.0, 144.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    set_finish(handle, "frunk_hood_handle", plastics.abs_(), COLOR_SCHENK_ORANGE)
    return bd.Compound(children=[hood, handle], label="front_hood_mk5_asm")


@model
def cab_mk5():
    """Mk 5 zero-ghost-part cab: 1-U-joint straight 3/4\"-DD steering, dual bearings, steel pedal tray & coaxial frame."""
    children = []
    floor_z = Z_FRAME_TOP + 3.429 + 0.8  # 486.8 mm (clear of battery tray flange 486.4)

    # 1. Flat 3/4" marine plywood cab floor (clears outriggers, -85/+115 seat pedestals, pedal tray & nose X>=602!)
    floor_rear = bd.Pos(-155.5, 0.0, floor_z) * bd.Box(93.0, 690.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    hatch = bd.Pos(14.5, 0.0, floor_z) * bd.Box(151.0, 290.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    floor_sides_mid = [
        bd.Pos(14.5, sy, floor_z) * bd.Box(151.0, 350.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-324.0, 324.0)
    ]
    floor_fwd_rear = bd.Pos(337.0, 0.0, floor_z) * bd.Box(396.0, 996.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    floor_fwd_r = bd.Pos(668.0, -88.0, floor_z) * bd.Box(262.0, 440.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    toe_pts = [(802.0, floor_z), (821.0, floor_z), (844.0, 745.0), (825.0, 745.0)]
    toe_board = bd.extrude(bd.Plane.XZ * bd.Polygon(toe_pts), 306.0, both=True)
    toe_cut = _tube_between(STEER_WHEEL_POS, STEER_PINION_POS, 26.0)
    floor_solid = fuse_all([floor_rear, hatch] + floor_sides_mid + [floor_fwd_rear, floor_fwd_r, toe_board]) - [toe_cut]
    children.append(set_finish(floor_solid, "cab_floor", plastics.abs_(), COLOR_PLYWOOD_LINED))

    # 2. Structural Phase 1 Nose Side Stanchions (X=602..1280) + Front SCHENK Grille + Twin 4" Headlights
    np_shape = mk5_nose_side_panel().shape
    for side, tag in ((1, "l"), (-1, "r")):
        np_s = (
            bd.Pos(941.0, side * Y_RAIL_OUT, Z_FRAME_TOP + GAP_COAT)
            * (bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180))
            * np_shape
        )
        np_s.label = f"mk5_nose_side_{tag}"
        children.append(np_s)

    grille = bd.Pos(1280.4, 0.0, 575.0) * mk5_louvered_grille().shape
    grille.label = "mk5_louvered_grille"
    children.append(grille)

    hl_parts = [
        bd.Pos(1277.0, side * 265.0, 692.5) * bd.Rot(0, 90, 0) * bd.Cylinder(49.0, 26.0)
        for side in (-1, 1)
    ]
    children.append(set_finish(fuse_all(hl_parts), "headlights", materials.led_lens("white")))

    bezels = [
        bd.Pos(1285.0, side * 265.0, 692.5) * bd.Rot(0, 90, 0) * (bd.Cylinder(55.5, 6.0) - bd.Cylinder(50.2, 8.0))
        for side in (-1, 1)
    ]
    children.append(set_finish(fuse_all(bezels), "mk5_headlight_bezels", _charcoal()))

    # 3. 12-gal Low-Profile Waterproof Husky Tote Frunk
    tote_shelf = bd.Pos(1045.0, -45.0, Z_FRAME_TOP + GAP_COAT) * bd.Box(384.0, 504.0, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    children.append(set_finish(tote_shelf, "frunk_plywood_shelf", plastics.abs_(), COLOR_PLYWOOD_LINED))

    tote_z0 = Z_FRAME_TOP + GAP_COAT + PLYWOOD_T + GAP_COAT
    tote_outer = bd.Pos(1045.0, -45.0, tote_z0) * bd.Box(380.0, 500.0, 246.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    tote_inner = bd.Pos(1045.0, -45.0, tote_z0 + 8.0) * bd.Box(362.0, 482.0, 242.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    tote_lip = (
        bd.Pos(1045.0, -45.0, tote_z0 + 232.0) * bd.Box(402.0, 520.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(1045.0, -45.0, tote_z0 + 228.0) * bd.Box(362.0, 482.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    children.append(set_finish((tote_outer - tote_inner) + tote_lip, "frunk_waterproof_tote", plastics.abs_(), "#16191E"))

    tote_snaps = fuse_all(
        [bd.Pos(1045.0 + sx, -45.0 + sy, tote_z0 + 222.0) * bd.Box(46.0, 6.0, 28.0) for sx in (-95.0, 95.0) for sy in (-264.0, 264.0)]
    )
    children.append(set_finish(tote_snaps, "frunk_tote_latches", plastics.tpu(), COLOR_SCHENK_ORANGE))

    latches = fuse_all(
        [bd.Pos(1281.5, sy, 755.0) * bd.Box(10.0, 26.0, 28.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)) for sy in (-332.0, 332.0)]
    )
    children.append(set_finish(latches, "frunk_draw_latches", plastics.tpu(), COLOR_RUBBER_SEAL))

    # 4. 4x Molded Fender Flares w/ Steel Brackets (rear arch strictly outboard of |Y|=557 bed!)
    children.append(_make_flared_fender(X_REAR_AXLE, Y_WHEEL_CENTER, 1, 328.0, 196.0, 46.0, "fender_rl"))
    children.append(_make_flared_fender(X_REAR_AXLE, -Y_WHEEL_CENTER, -1, 328.0, 196.0, 46.0, "fender_rr"))
    children.append(_make_flared_fender(X_FRONT_AXLE, Y_WHEEL_CENTER, 1, 376.0, 260.0, 42.0, "fender_fl"))
    children.append(_make_flared_fender(X_FRONT_AXLE, -Y_WHEEL_CENTER, -1, 376.0, 260.0, 42.0, "fender_fr"))

    # 5. Structural Cowl Brace (Z=820..880), ALU-125 Dash (X=556 behind cowl & nose >=602!), Straight 1-U-Joint Steering
    cowl_brace = bd.Pos(COWL_X_FRONT, 0.0, 820.0) * mk5_cowl_brace().shape
    cowl_brace.label = "mk5_cowl_brace"
    children.append(cowl_brace)

    dash = bd.Pos(550.0, 0.0, 882.0) * mk5_dash_panel().shape
    dash.label = "mk5_dash_panel"
    children.append(dash)

    children.append(set_finish(bd.Pos(546.0, 0.0, 797.0) * bd.Box(6.0, 132.0, 68.0), "dash_screen", glass.soda_lime(), "#11151C"))
    estop = bd.Pos(546.0, -400.0, 792.0) * bd.Rot(0, 90, 0) * bd.Cylinder(17.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    children.append(set_finish(estop, "dash_estop_button", plastics.abs_(), "#D32F2F"))

    dx_s, dz_s = STEER_PINION_POS[0] - STEER_WHEEL_POS[0], STEER_PINION_POS[2] - STEER_WHEEL_POS[2]
    sw_plane = bd.Plane(origin=STEER_WHEEL_POS, z_dir=(dx_s, 0.0, dz_s))
    sw_rim = bd.Torus(major_radius=162.0, minor_radius=13.0)
    sw_hub = bd.Cylinder(36.0, 28.0)
    sw_spokes = [bd.Rot(0, 0, a) * bd.Pos(90.0, 0.0, 0.0) * bd.Box(140.0, 20.0, 12.0) for a in (0.0, 120.0, 240.0)]
    steering_wheel = sw_plane.location * fuse_all([sw_rim, sw_hub] + sw_spokes)
    children.append(set_finish(steering_wheel, "steering_wheel", plastics.tpu(), "#1A1C20"))

    # Shaft starts 0.4 mm cleanly below steering wheel hub and ends cleanly above U-joint yoke
    ux_s, uz_s = dx_s / math.hypot(dx_s, dz_s), dz_s / math.hypot(dx_s, dz_s)
    dd_shaft = _tube_between(
        (STEER_WHEEL_POS[0] + 15.0 * ux_s, STEER_Y, STEER_WHEEL_POS[2] + 15.0 * uz_s),
        (STEER_PINION_POS[0] - 32.0 * ux_s, STEER_Y, STEER_PINION_POS[2] - 32.0 * uz_s),
        10.0,
    )
    children.append(set_finish(dd_shaft, "steering_shaft_3_4_dd", metals.mild_steel()))

    ujoint = _tube_between(
        (STEER_PINION_POS[0] - 24.0 * ux_s, STEER_Y, STEER_PINION_POS[2] - 24.0 * uz_s),
        (STEER_PINION_POS[0], STEER_Y, STEER_PINION_POS[2] - 2.5),
        14.5,
    )
    children.append(set_finish(ujoint, "steering_ujoint_single", metals.mild_steel()))

    # 2x SendCutSend mk5_steering_saddle + 2x COTS 3/4" 2-bolt flange bearings (hollow bore + flush along -u_s)
    saddle_shape = mk5_steering_saddle().shape
    sad_hi = bd.Pos(590.5, STEER_Y, 709.0) * saddle_shape
    sad_hi.label = "mk5_steering_saddle_top"
    sad_lo = bd.Pos(739.1, STEER_Y, 490.6) * saddle_shape
    sad_lo.label = "mk5_steering_saddle_bot"
    children.extend([sad_hi, sad_lo])

    ang_sad = math.atan2(405.0, 595.0)
    flange_bearings = []
    for ox_s, oz_s in ((590.5, 709.0), (739.1, 490.6)):
        bx_b = ox_s + 42.0 * math.cos(ang_sad) - 10.5 * ux_s
        bz_b = oz_s + 42.0 * math.sin(ang_sad) - 10.5 * uz_s
        bp = bd.Plane(origin=(bx_b, STEER_Y, bz_b), x_dir=(0, 1, 0), z_dir=(dx_s, 0.0, dz_s))
        housing = bp.location * (bd.Box(68.0, 38.0, 12.0) - bd.Cylinder(11.0, 26.0))
        collar = bp.location * bd.Pos(0.0, 0.0, -4.5) * (bd.Cylinder(16.0, 15.0) - bd.Cylinder(11.0, 26.0))
        flange_bearings.extend([housing, collar])
    children.append(set_finish(fuse_all(flange_bearings), "steering_flange_bearings_2x", metals.aluminum()))

    # 6. Steel Pedal Tray + Hydraulic Brake MC & Throttle (all >=15 mm from Y=250 steering!) + Routed Front Brake Lines
    ptray = bd.Pos(648.0, 157.0, floor_z) * mk5_pedal_tray().shape
    ptray.label = "mk5_pedal_tray"
    children.append(ptray)

    ptop_z = floor_z + 3.429 + GAP_COAT  # 490.6 mm
    pedal_mount = bd.Pos(680.0, 318.0, ptop_z) * bd.Box(68.0, 40.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    master_cyl = bd.Pos(684.0, 318.0, ptop_z + 45.0) * bd.Rot(0, 90, 0) * bd.Cylinder(15.5, 62.0)
    reservoir = bd.Pos(694.0, 318.0, ptop_z + 78.0) * bd.Cylinder(21.0, 38.0)
    brake_arm = bd.Pos(658.0, 318.0, ptop_z + 60.0) * bd.Rot(0, -24, 0) * bd.Box(12.0, 22.0, 90.0)
    brake_pad = bd.Pos(640.0, 318.0, ptop_z + 92.0) * bd.Rot(0, -24, 0) * bd.Box(14.0, 50.0, 56.0)
    throt_base = bd.Pos(665.0, 178.0, ptop_z) * bd.Box(68.0, 44.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    throttle_ped = bd.Pos(653.0, 178.0, ptop_z + 46.0) * bd.Rot(0, -30, 0) * bd.Box(14.0, 42.0, 82.0)
    children.append(
        set_finish(
            fuse_all([pedal_mount, master_cyl, reservoir, brake_arm, brake_pad, throt_base, throttle_ped]),
            "brake_master_and_pedals",
            metals.aluminum(),
        )
    )

    # Braided Front Brake Lines running at Y=304 (strictly outside sad_lo Y<=293 & inside rail/nose Y>=311.1!)
    bl1 = _tube_between((717.0, 318.0, ptop_z + 45.0), (790.0, 304.0, ptop_z + 45.0), 3.0)
    bl2 = _tube_between((790.0, 304.0, ptop_z + 45.0), (790.0, 304.0, 380.0), 3.0)
    bl3 = _tube_between((790.0, 304.0, 380.0), (820.0, 304.0, 380.0), 3.0)
    bl4 = _tube_between((820.0, 390.0, 380.0), (820.0, -390.0, 380.0), 3.0)
    children.append(set_finish(fuse_all([bl1, bl2, bl3, bl4]), "front_brake_lines", metals.stainless()))

    hb_base = bd.Pos(115.0, 40.0, 602.2) * bd.Box(44.0, 44.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    hb_lever = bd.Pos(130.0, 40.0, 715.0) * bd.Rot(0, -26, 0) * bd.Box(22.0, 18.0, 195.0)
    children.append(set_finish(fuse_all([hb_base, hb_lever]), "center_handbrake_lever", _charcoal()))

    # 7. 2x Steel Seat Pedestal Channels (clear ahead of -133 rear outrigger) + Contoured Bucket Seats
    sp_shape = mk5_seat_pedestal().shape
    for idx, sx in enumerate((-85.0, 115.0)):
        sp = bd.Pos(sx + 22.0, 0.0, Z_FRAME_TOP + 3.429 + GAP_COAT * 2.0) * sp_shape
        sp.label = f"mk5_seat_pedestal_{idx}"
        children.append(sp)
    sliders = fuse_all(
        [bd.Pos(55.0, sy, 602.2) * bd.Box(290.0, 32.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)) for sy in (-430.0, -150.0, 150.0, 430.0)]
    )
    children.append(set_finish(sliders, "seat_sliders", _charcoal()))

    children.append(_make_contoured_seat(290.0, "driver_seat"))
    children.append(_make_contoured_seat(-290.0, "passenger_seat"))

    # 8. Zero-Gap Coaxial Bolted Cab Structure
    sill_shape = mk5_rocker_sill().shape
    ap_shape = mk5_a_pillar().shape
    bp_shape = mk5_b_pillar().shape
    rsr_shape = mk5_roof_side_rail().shape
    cab_bolts = []

    ap_xc = A_PILLAR_BASE_X - (1107.4 / 2.0) * math.sin(math.radians(A_PILLAR_RAKE_DEG))
    ap_zc = A_PILLAR_BASE_Z + (1107.4 / 2.0) * math.cos(math.radians(A_PILLAR_RAKE_DEG))

    for side, tag in ((1, "l"), (-1, "r")):
        rot = bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180)
        sill = bd.Pos(231.5, side * (Y_CAB_PILLAR_OUT - 1.4), 422.0) * rot * sill_shape
        sill.label = f"mk5_rocker_sill_{tag}"
        children.append(sill)

        bp = bd.Pos(B_PILLAR_X, side * Y_CAB_PILLAR_OUT, 1039.0) * rot * bp_shape
        bp.label = f"mk5_b_pillar_{tag}"
        children.append(bp)

        ap = bd.Pos(ap_xc, side * (Y_CAB_PILLAR_OUT - 1.3), ap_zc) * bd.Rot(0, -A_PILLAR_RAKE_DEG, 0) * rot * ap_shape
        ap.label = f"mk5_a_pillar_{tag}"
        children.append(ap)

        rsr = bd.Pos(125.0, side * (Y_CAB_PILLAR_OUT + 3.8), 1525.0) * rot * rsr_shape
        rsr.label = f"mk5_roof_side_rail_{tag}"
        children.append(rsr)

        for bz in (453.5, 510.0, 545.0, 1565.0):
            bx_p = -157.0 if bz != 1565.0 else -175.0
            cab_bolts.append(bd.Pos(bx_p, side * (Y_CAB_PILLAR_OUT + 6.5), bz) * bd.Rot(90, 0, 0) * bd.Cylinder(6.5, 4.0))
        for bx_a, bz_a in ((618.0, 453.5), (618.0, 510.0), (618.0, 545.0), (432.77, 1546.48)):
            cab_bolts.append(bd.Pos(bx_a, side * (Y_CAB_PILLAR_OUT + 6.5), bz_a) * bd.Rot(90, 0, 0) * bd.Cylinder(6.5, 4.0))

    children.append(
        set_finish(fuse_all(cab_bolts), "mk5_cab_grade8_bolts", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC)
    )

    # 9. Cross-Cab Structure Flush Behind B-Pillar Rear Flange (X=-205.4, flanges pointing -X to -235!)
    hbar = bd.Pos(-205.4, 0.0, 1114.0) * mk5_harness_bar().shape
    hbar.label = "mk5_harness_bar"
    children.append(hbar)

    bh_main = bd.Pos(-205.4, 0.0, 510.0) * mk5_rear_bulkhead().shape
    bh_main.label = "mk5_rear_bulkhead"
    children.append(bh_main)

    hdr = bd.Pos(-205.4, 0.0, 1465.0) * mk5_rear_header_schenk().shape
    hdr.label = "mk5_rear_header_schenk"
    children.append(hdr)

    roof = bd.Pos(125.0, 0.0, 1648.0) * mk5_roof_panel().shape
    roof.label = "mk5_roof_panel"
    children.append(roof)

    lb_housing = bd.Pos(380.0, 0.0, 1672.0) * bd.Box(55.0, 510.0, 44.0)
    children.append(set_finish(lb_housing, "lightbar_housing", plastics.abs_(), "#141619"))
    lb_lens = bd.Pos(408.5, 0.0, 1672.0) * bd.Box(8.0, 490.0, 32.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    children.append(set_finish(lb_lens, "lightbar_lens", materials.led_lens("white")))

    # Half-windshield mounted clean ABOVE top of steering wheel rim (Z>=1215..1535)
    ws_center_z = 1375.0
    ws_center_x = A_PILLAR_BASE_X - (ws_center_z - A_PILLAR_BASE_Z) * math.tan(math.radians(A_PILLAR_RAKE_DEG)) + 44.0
    windshield = bd.Pos(ws_center_x, 0.0, ws_center_z) * bd.Rot(0, -A_PILLAR_RAKE_DEG, 0) * bd.Box(HDPE_T, 1028.0, 320.0)
    children.append(set_finish(windshield, "half_windshield", glass.soda_lime(), "#DDEEFF"))

    return bd.Compound(children=children, label="cab_mk5")


if __name__ == "__main__":
    cab_mk5()
    front_hood_mk5_asm()
