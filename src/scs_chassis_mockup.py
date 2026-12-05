"""3-Module SendCutSend CRS-135 (10 ga) folded C-channel ladder chassis mockup."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals, plastics

from lib.spec import (
    ACT_BASE_POS,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_PANEL_BLACK,
    COLOR_SCHENK_ORANGE,
    COLOR_TELESPAR_GALV,
    COLOR_YELLOW_ZINC,
    T_175,
    T_200,
    X_FRAME_HALF,
    Y_FRAME_RAIL,
    Z_FRAME_BOT,
    Z_FRAME_TOP,
    Z_SUBFRAME_BOT,
    fuse_all,
    set_finish,
)
from lib.telespar import hitch_pin, telespar_tube
from scs_parts import (
    scs_dump_hinge,
    scs_spring_hanger,
    scs_telespar_splice,
    scs_winch_plate,
)

SCS_T = 3.429          # CRS-135 10 ga mild steel
Z_BELLY_BOT = 372.0    # 110.6 mm (~4.35") deep center belly web
Y_RAIL_OUT = Y_FRAME_RAIL + T_200 / 2.0  # 355.6 mm outer web plane
FLANGE_W = 44.5        # 1.75" folded top/bottom return flanges (|Y| in [311.1, 355.6])


def _galv():
    return materials.zinc_plated("clear")


def _charcoal_steel():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


def _c_channel_module(side: int, pts_xz: list[tuple[float, float]], hole_xs: list[float], hole_z: float):
    """Build one laser-cut & press-brake bent CRS-135 C-channel rail module on side (+1 L / -1 R).

    pts_xz: closed polygon outline in XZ plane (top flat at Z_FRAME_TOP, bottom contoured).
    Flanges fold INWARD from outer web |Y| = Y_RAIL_OUT toward chassis centerline.
    """
    y_dir = -side  # flanges fold toward Y=0
    y_web_c = side * (Y_RAIL_OUT - SCS_T / 2.0)

    # Outer web w/ circular lightening holes
    web_face = bd.Plane.XZ * bd.Face(bd.Polygon(pts_xz).wire())
    holes = [
        bd.Plane.XZ * (bd.Pos(hx, hole_z) * bd.Circle(18.0))
        for hx in hole_xs
    ]
    for h in holes:
        web_face = web_face - h
    web = bd.Pos(0.0, y_web_c, 0.0) * bd.extrude(web_face, SCS_T / 2.0, both=True)

    # Top inward flange spanning module X extent
    x_min = min(p[0] for p in pts_xz)
    x_max = max(p[0] for p in pts_xz)
    top_flange = (
        bd.Pos((x_min + x_max) / 2.0, side * (Y_RAIL_OUT - FLANGE_W / 2.0), Z_FRAME_TOP - SCS_T / 2.0)
        * bd.Box(x_max - x_min, FLANGE_W, SCS_T)
    )

    # Bottom inward flange segments tracing every lower edge segment
    bot_flanges = []
    # Lower contour is pts_xz[2:] (from right-bottom back to left-bottom)
    lower_pts = pts_xz[2:]
    for i in range(len(lower_pts) - 1):
        x1, z1 = lower_pts[i]
        x2, z2 = lower_pts[i + 1]
        dx = x2 - x1
        dz = z2 - z1
        seg_len = math.hypot(dx, dz)
        if seg_len < 1.0:
            continue
        ang_y = math.degrees(math.atan2(dz, -dx)) if dx < 0 else -math.degrees(math.atan2(dz, dx))
        # Use exact plane aligned with edge direction along X-Z -> normal inward & up
        ux, uz = dx / seg_len, dz / seg_len
        # Edge runs from right to left (dx < 0), so upward normal in XZ is (-uz, ux) ->Wait:
        # dx < 0, dz = 0 -> (-0, -1) Wait! Let's orient directly via Plane origin + axis!
        nx, nz = uz, -ux  # rotates (-1, 0) CCW by +90 deg -> (0, +1) UP!
        cx, cz = (x1 + x2) / 2.0 + nx * (SCS_T / 2.0), (z1 + z2) / 2.0 + nz * (SCS_T / 2.0)
        p = bd.Plane(
            origin=(cx, side * (Y_RAIL_OUT - FLANGE_W / 2.0), cz),
            x_dir=(abs(ux) if dx >= 0 else -ux, 0.0, -uz if dx < 0 else uz),
            z_dir=(nx, 0.0, nz),
        )
        bot_flanges.append(p.location * bd.Box(seg_len, FLANGE_W, SCS_T))

    return fuse_all([web, top_flange] + bot_flanges)


def _folded_crossmember(cx: float):
    """Build a folded CRS-135 C-channel ladder crossmember at X=cx between rail flanges."""
    length = 2.0 * (Y_RAIL_OUT - FLANGE_W) - 10.0  # 612.2 mm (|Y|<=306.1), clears bumper arms |Y|>=308.7
    web = (
        bd.Pos(cx + T_200 / 2.0 - SCS_T / 2.0, 0.0, (Z_FRAME_BOT + Z_FRAME_TOP) / 2.0)
        * bd.Box(SCS_T, length, T_200)
    )
    top_f = (
        bd.Pos(cx + (T_200 - 44.0) / 2.0, 0.0, Z_FRAME_TOP - SCS_T / 2.0)
        * bd.Box(44.0, length, SCS_T)
    )
    bot_f = (
        bd.Pos(cx + (T_200 - 44.0) / 2.0, 0.0, Z_FRAME_BOT + SCS_T / 2.0)
        * bd.Box(44.0, length, SCS_T)
    )
    return fuse_all([web, top_f, bot_f])


@model
def scs_chassis_mockup():
    """3-Module SendCutSend CRS-135 (10 ga) folded C-channel chassis + bolted splices."""
    children = []
    z_rail_c = Z_FRAME_BOT + T_200 / 2.0
    z_sub_c = Z_SUBFRAME_BOT + T_200 / 2.0

    # 1. Three folded C-channel modules per side (all <= 37.0" x 4.35", easily inside 44"x30" blank!)
    # Rear module [-1320.8 .. -381.0] (37.0"): drops behind -468 after clearing -550 actuator bar
    rear_pts = [
        (-1320.8, Z_FRAME_TOP),
        (-381.0, Z_FRAME_TOP),
        (-381.0, Z_BELLY_BOT),
        (-452.0, Z_BELLY_BOT),
        (-472.0, Z_FRAME_BOT),
        (-1320.8, Z_FRAME_BOT),
    ]
    # Center module [-380.0 .. +380.0] (29.9"): full 4.35" deep belly under cab & battery
    center_pts = [
        (-380.0, Z_FRAME_TOP),
        (380.0, Z_FRAME_TOP),
        (380.0, Z_BELLY_BOT),
        (-380.0, Z_BELLY_BOT),
    ]
    # Front module [+381.0 .. +1320.8] (37.0"): tapers cleanly forward of +520 for Precedent clip
    front_pts = [
        (381.0, Z_FRAME_TOP),
        (1320.8, Z_FRAME_TOP),
        (1320.8, Z_FRAME_BOT),
        (640.0, Z_FRAME_BOT),
        (520.0, Z_BELLY_BOT),
        (381.0, Z_BELLY_BOT),
    ]

    rail_modules = []
    splice_sleeves = []
    splice_bolts = []

    for side in (-1, 1):
        rail_modules.append(
            _c_channel_module(side, rear_pts, [-1110.0, -970.0, -820.0, -560.0], 457.2)
        )
        rail_modules.append(
            _c_channel_module(side, center_pts, [-260.0, -150.0, -40.0, 40.0, 150.0, 260.0], 427.0)
        )
        rail_modules.append(
            _c_channel_module(side, front_pts, [540.0, 760.0, 1080.0, 1200.0], 457.2)
        )

        # Nested inner CRS-135 C-channel splice sleeves spanning X = -380.5 & +380.5 (124 mm lap)
        for sx in (-380.5, 380.5):
            y_sl_web = side * (Y_RAIL_OUT - SCS_T - 0.6 - SCS_T / 2.0)
            y_sl_fl_c = side * (Y_RAIL_OUT - SCS_T - 0.6 - 34.0 / 2.0)
            sl_web = (
                bd.Pos(sx, y_sl_web, (Z_BELLY_BOT + 4.0 + Z_FRAME_TOP - 4.0) / 2.0)
                * bd.Box(124.0, SCS_T, (Z_FRAME_TOP - Z_BELLY_BOT) - 8.0)
            )
            sl_top = (
                bd.Pos(sx, y_sl_fl_c, Z_FRAME_TOP - 4.0 - SCS_T / 2.0)
                * bd.Box(124.0, 34.0, SCS_T)
            )
            sl_bot = (
                bd.Pos(sx, y_sl_fl_c, Z_BELLY_BOT + 4.0 + SCS_T / 2.0)
                * bd.Box(124.0, 34.0, SCS_T)
            )
            splice_sleeves.append(fuse_all([sl_web, sl_top, sl_bot]))

            # Twin vertical rows of bright yellow-zinc 3/8" Grade-8 hex bolt heads on outside web
            for bx in (sx - 30.0, sx + 30.0):
                for bz in (394.0, 427.0, 460.0):
                    bolt = (
                        bd.Pos(bx, side * (Y_RAIL_OUT + 2.8), bz)
                        * bd.Rot(90, 0, 0)
                        * bd.Cylinder(7.2, 5.2)
                    )
                    splice_bolts.append(bolt)

    # 6x Folded CRS-135 C-Channel crossmembers matching existing X grid
    cross_xs = (-1260.0, -710.0, -320.0, 320.0, 680.0, 1260.0)
    crossmembers = [_folded_crossmember(cx) for cx in cross_xs]

    pin_clearance_holes = [
        bd.Pos(1270.0, side * Y_RAIL_OUT, z_rail_c) * bd.Rot(90, 0, 0) * bd.Cylinder(5.5, 24.0)
        for side in (-1, 1)
    ]
    frame_solid = fuse_all(rail_modules + crossmembers) - pin_clearance_holes
    set_finish(frame_solid, "scs_3part_chassis_rails", _charcoal_steel())
    children.append(frame_solid)

    sleeve_solid = set_finish(fuse_all(splice_sleeves), "scs_splice_sleeves", _charcoal_steel())
    children.append(sleeve_solid)

    bolt_solid = set_finish(
        fuse_all(splice_bolts),
        "scs_splice_grade8_bolts",
        materials.zinc_plated("yellow"),
        COLOR_YELLOW_ZINC,
    )
    children.append(bolt_solid)

    # Safety-orange anodized corner accent washer plates on outer crossmembers (clears hinges/shelves)
    accents = [
        bd.Pos(cx + 3.0, sy, Z_FRAME_TOP + 0.5 + 1.5) * bd.Box(38.0, 42.0, 3.0)
        for cx in (-1260.0, -710.0, 1260.0)
        for sy in (-250.0, 250.0)
    ]
    accent_solid = set_finish(
        fuse_all(accents),
        "scs_orange_accent_washers",
        materials.powder_coat(COLOR_SCHENK_ORANGE, finish="satin", substrate=metals.aluminum()),
    )
    children.append(accent_solid)

    # 2. Dropped 2" dump-actuator lift crossmember at X=-550 + side splices + base clevis
    cross_len = 2.0 * (Y_FRAME_RAIL - T_200 / 2.0) - 1.6  # 608.0 mm
    drop_cross = (
        bd.Pos(ACT_BASE_POS[0], 0.0, z_sub_c)
        * telespar_tube(cross_len, T_200, axis="Y", hole_pitch=25.4)
    )
    drop_stubs = [
        bd.Pos(ACT_BASE_POS[0], sy, z_sub_c) * telespar_tube(150.0, T_200, axis="X", hole_pitch=25.4)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    dropped_act = fuse_all([drop_cross] + drop_stubs)
    set_finish(dropped_act, "dropped_actuator_bar", _charcoal_steel())
    children.append(dropped_act)

    splice_shape = scs_telespar_splice().shape
    for side, tag in ((1, "l"), (-1, "r")):
        sp = (
            bd.Pos(ACT_BASE_POS[0], side * (Y_RAIL_OUT + 0.5 + 4.775 / 2.0), 431.3)
            * bd.Rot(90, 0, 0)
            * splice_shape
        )
        sp.label = f"actuator_drop_splice_{tag}"
        children.append(sp)

    clevis_ears = fuse_all(
        [
            bd.Pos(ACT_BASE_POS[0], sy, 431.5)
            * bd.Box(40.0, 6.0, 25.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for sy in (-16.0, 16.0)
        ]
    )
    set_finish(clevis_ears, "actuator_base_clevis", _charcoal_steel())
    children.append(clevis_ears)

    # 3. Rear leaf-spring hangers (4x) & rear dump hinges (2x)
    r_hanger_shape = scs_spring_hanger().shape
    for idx, hx in enumerate((-1240.0, -690.0)):
        for side, tag in ((1, "l"), (-1, "r")):
            rh = bd.Pos(hx, side * Y_FRAME_RAIL, Z_FRAME_BOT - 0.5) * r_hanger_shape
            rh.label = f"rear_spring_hanger_{idx}_{tag}"
            children.append(rh)

    hinge_shape = scs_dump_hinge().shape
    for side, tag in ((1, "l"), (-1, "r")):
        dh = bd.Pos(-1210.0, side * Y_FRAME_RAIL, Z_FRAME_TOP + 0.5) * hinge_shape
        dh.label = f"dump_hinge_{tag}"
        children.append(dh)

    # 4. Telescoping Front Bumper (arms sized 43.0 mm to clear inside CRS-135 C-channel cavity!) + Winch
    bumper_arms = [
        bd.Pos(1270.0, sy, z_rail_c) * telespar_tube(280.0, 43.0, wall=2.4, axis="X", hole_pitch=25.4)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    bumper_bar = bd.Pos(1436.4, 0.0, z_rail_c) * telespar_tube(1040.0, T_200, axis="Y", hole_pitch=25.4)
    front_bumper = fuse_all(bumper_arms + [bumper_bar])
    set_finish(front_bumper, "telescoping_front_bumper", _galv(), COLOR_TELESPAR_GALV)
    children.append(front_bumper)

    winch_plate = bd.Pos(1436.4, 0.0, Z_FRAME_TOP + 0.5 + 4.775 / 2.0) * scs_winch_plate().shape
    winch_plate.label = "winch_plate"
    children.append(winch_plate)

    winch_base = bd.Pos(1436.4, 0.0, Z_FRAME_TOP + 5.8) * bd.Box(
        106.0, 290.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    winch_drum = bd.Pos(1436.4, -20.0, Z_FRAME_TOP + 68.0) * bd.Rot(90, 0, 0) * bd.Cylinder(42.0, 90.0)
    winch_motor = bd.Pos(1436.4, 70.0, Z_FRAME_TOP + 68.0) * bd.Rot(90, 0, 0) * bd.Cylinder(44.0, 96.0)
    winch_gear = bd.Pos(1436.4, -95.0, Z_FRAME_TOP + 68.0) * bd.Rot(90, 0, 0) * bd.Cylinder(44.0, 52.0)
    winch_fairlead = bd.Pos(1494.0, -20.0, Z_FRAME_TOP + 48.0) * bd.Box(18.0, 120.0, 48.0)
    winch_body = fuse_all([winch_base, winch_drum, winch_motor, winch_gear, winch_fairlead])
    set_finish(winch_body, "winch_2500lb", plastics.abs_(), COLOR_PANEL_BLACK)
    children.append(winch_body)

    winch_hook = bd.Pos(1514.0, -20.0, Z_FRAME_TOP + 48.0) * bd.Rot(0, 90, 0) * bd.Box(24.0, 18.0, 22.0)
    set_finish(
        winch_hook,
        "winch_hook",
        materials.powder_coat(COLOR_SCHENK_ORANGE, substrate=metals.mild_steel()),
    )
    children.append(winch_hook)

    # 5. Rear 2" Telespar hitch receiver & telescoping 1-3/4" stinger + quick-release pins
    rear_receiver = bd.Pos(-1295.0, 0.0, z_sub_c) * telespar_tube(140.0, T_200, axis="X", hole_pitch=25.4)
    rear_stinger = bd.Pos(-1345.8, 0.0, z_sub_c) * telespar_tube(170.0, T_175, axis="X", hole_pitch=25.4)
    rear_ball = bd.Pos(-1418.0, 0.0, z_sub_c + 26.0) * bd.Cylinder(25.4, 24.0)
    rear_hitch = fuse_all([rear_receiver, rear_stinger, rear_ball])
    set_finish(rear_hitch, "telescoping_rear_hitch", _galv(), COLOR_TELESPAR_GALV)
    children.append(rear_hitch)

    pins = fuse_all(
        [
            bd.Pos(1270.0, Y_FRAME_RAIL, z_rail_c) * hitch_pin(length=72.0, dia=8.5),
            bd.Pos(1270.0, -Y_FRAME_RAIL, z_rail_c) * hitch_pin(length=72.0, dia=8.5),
            bd.Pos(-1320.4, 0.0, z_sub_c) * hitch_pin(length=72.0, dia=8.5),
        ]
    )
    set_finish(pins, "chassis_hitch_pins", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC)
    children.append(pins)

    return bd.Compound(children=children, label="scs_chassis_mockup")


if __name__ == "__main__":
    scs_chassis_mockup()
