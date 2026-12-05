"""4-bolt Club Car Precedent front A-arm clip, 5kW rear e-axle, shackles, shocks & battery."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals, plastics

from lib.spec import (
    ACT_BASE_POS,
    ACT_DIR,
    ACT_LEN_CLOSED,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_PANEL_BLACK,
    COLOR_SCHENK_ORANGE,
    COLOR_YELLOW_ZINC,
    KINGPIN_Y,
    T_175,
    X_FRONT_AXLE,
    X_REAR_AXLE,
    Y_FRAME_RAIL,
    Z_AXLE,
    Z_FRAME_BOT,
    Z_FRAME_TOP,
    fuse_all,
    set_finish,
)
from scs_parts import scs_battery_tray, scs_shackle_strap, scs_shock_tower


def _chassis_steel():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


def _tube_between(p1, p2, r):
    """Build a solid round steel suspension tube cleanly spanning 3D points p1 -> p2."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(
        origin=((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0),
        z_dir=(dx, dy, dz),
    )
    return plane.location * bd.Cylinder(r, length)


def _make_leaf_spring(x_center, y_pos, x_span, z_eye_l, z_eye_r, z_pad, label):
    """Build a 4-leaf 1,000 lb trailer spring pack with independent rear/front eye heights."""
    half_s = x_span / 2.0
    parts = []
    for idx, (frac, dz) in enumerate(((1.0, 0.0), (0.82, 7.0), (0.64, 14.0), (0.46, 21.0))):
        l_span = x_span * frac
        pts = [
            (x_center - l_span / 2.0, z_eye_l - idx * 1.5 if idx == 0 else z_pad + dz + 12.0),
            (x_center - l_span * 0.25, z_pad + dz + 3.0),
            (x_center, z_pad + dz),
            (x_center + l_span * 0.25, z_pad + dz + 3.0),
            (x_center + l_span / 2.0, z_eye_r - idx * 1.5 if idx == 0 else z_pad + dz + 12.0),
        ]
        for i in range(len(pts) - 1):
            x1, z1 = pts[i]
            x2, z2 = pts[i + 1]
            dx = x2 - x1
            dz_s = z2 - z1
            seg_l = math.hypot(dx, dz_s)
            ang = -math.degrees(math.atan2(dz_s, dx))
            leaf_seg = (
                bd.Pos((x1 + x2) / 2.0, y_pos, (z1 + z2) / 2.0 + 3.5)
                * bd.Rot(0, ang, 0)
                * bd.Box(seg_l + 4.0, 44.5, 6.5)
            )
            parts.append(leaf_seg)

    eyes = [
        bd.Pos(ex, y_pos, ez) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 44.5)
        for ex, ez in ((x_center - half_s, z_eye_l), (x_center + half_s, z_eye_r))
    ]
    parts.extend(eyes)
    plate = bd.Pos(x_center, y_pos, z_pad + 29.0) * bd.Box(75.0, 68.0, 8.0)
    parts.append(plate)
    spring = fuse_all(parts)
    pin_holes = [
        bd.Pos(ex, y_pos, ez) * bd.Rot(90, 0, 0) * bd.Cylinder(7.3, 54.0)
        for ex, ez in ((x_center - half_s, z_eye_l), (x_center + half_s, z_eye_r))
    ]
    return set_finish(spring - pin_holes, label, metals.spring_steel(), "#2E343B")


def _make_precedent_front_clip():
    """1-piece 4-bolt factory Golf Cart Precedent Front A-Arm Clip + Steering Rack.

    Zero A-arm jigging or alignment required: bolts directly under the 95 mm main frame rails
    (Z_RAIL_BOT=387.6) via top mounting pads with 4 Grade 8 bolts!
    """
    # Top 4-bolt rail mounting pads (|Y|=330.2, Z in [376..387.0], 0.6 mm below Z_RAIL_BOT)
    pads = [
        bd.Pos(X_FRONT_AXLE, sy, 381.5) * bd.Box(160.0, 64.0, 11.0)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    # Vertical side saddle walls dropping down to cradle crossbeam (|Y|=225..310)
    saddles = [
        bd.Pos(X_FRONT_AXLE, side * 270.0, 355.0) * bd.Rot(side * 24, 0, 0) * bd.Box(110.0, 75.0, 20.0)
        for side in (-1, 1)
    ]
    # Central welded crossmember & lower pivot saddle (Z in [248..356], |Y|<=225)
    core_box = bd.Pos(X_FRONT_AXLE, 0.0, 302.0) * bd.Box(115.0, 450.0, 108.0)
    # Upper shock ear brackets integrated onto factory cradle at |Y|=355, Z in [356..384]
    shock_ears = [
        bd.Pos(X_FRONT_AXLE, side * 355.0, 370.0) * bd.Box(52.0, 40.0, 28.0)
        for side in (-1, 1)
    ]
    cradle = fuse_all(pads + saddles + [core_box] + shock_ears)
    set_finish(cradle, "front_precedent_cradle", _chassis_steel())

    # Pre-aligned Left & Right Upper + Lower A-Arms bolted inside factory cradle
    arm_parts = []
    for side in (-1, 1):
        low_bj = (X_FRONT_AXLE, side * 482.0, 232.0)
        for ax in (915.0, 1015.0):
            arm_parts.append(_tube_between((ax, side * 238.0, 268.0), low_bj, 11.5))
        arm_parts.append(bd.Pos(*low_bj) * bd.Cylinder(13.0, 20.0))
        arm_parts.append(
            _tube_between(
                (X_FRONT_AXLE - 28.0, side * 405.0, 250.0),
                (X_FRONT_AXLE + 28.0, side * 405.0, 250.0),
                8.5,
            )
        )
        # Upper legs spread wide (895, 1035) from |Y|=335 so coilover passes freely through triangle
        up_bj = (X_FRONT_AXLE, side * 482.0, 344.0)
        for ax in (895.0, 1035.0):
            arm_parts.append(_tube_between((ax, side * 335.0, 362.0), up_bj, 10.0))
        arm_parts.append(bd.Pos(*up_bj) * bd.Cylinder(12.5, 18.0))

    arms = fuse_all(arm_parts)
    set_finish(arms, "front_clip_aarms", _chassis_steel())

    # Compact Coilover Struts tucked inside factory clip (Z=256 -> Z=364, below shock_ears)
    dampers, chromes, springs = [], [], []
    for side in (-1, 1):
        p_bot = (X_FRONT_AXLE, side * 408.0, 260.0)
        p_top = (X_FRONT_AXLE, side * 365.0, 364.0)
        dx, dy, dz = p_top[0] - p_bot[0], p_top[1] - p_bot[1], p_top[2] - p_bot[2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        plane = bd.Plane(origin=p_bot, x_dir=(1, 0, 0), z_dir=(dx, dy, dz))
        dampers.append(
            plane.location * bd.Pos(0.0, 0.0, L * 0.66) * (bd.Cylinder(13.0, L * 0.44) - bd.Cylinder(8.0, L * 0.45))
        )
        chromes.append(plane.location * bd.Pos(0.0, 0.0, L * 0.25) * bd.Cylinder(6.5, L * 0.42))
        for i in range(5):
            springs.append(plane.location * bd.Pos(0.0, 0.0, L * (0.26 + 0.11 * i)) * bd.Torus(18.0, 3.8))

    damper_asm = set_finish(fuse_all(dampers), "front_clip_shocks", plastics.abs_(), COLOR_PANEL_BLACK)
    chrome_asm = set_finish(fuse_all(chromes), "front_clip_shafts", metals.stainless())
    spring_asm = set_finish(
        fuse_all(springs),
        "front_clip_springs",
        materials.powder_coat(COLOR_SCHENK_ORANGE, finish="gloss", substrate=metals.spring_steel()),
    )

    # Pre-mounted Steering Rack, LHD driver-side angled pinion boss (Y=+240) & Tie-Rods forward of cradle
    rack = bd.Pos(888.0, 0.0, 315.0) * bd.Rot(90, 0, 0) * bd.Cylinder(16.0, 500.0)
    pinion_boss = _tube_between((888.0, 240.0, 315.0), (883.0, 241.0, 334.5), 16.5)
    tie_l = _tube_between((888.0, 250.0, 315.0), (900.0, 488.0, 305.0), 8.0)
    tie_r = _tube_between((888.0, -250.0, 315.0), (900.0, -488.0, 305.0), 8.0)
    rack_asm = set_finish(fuse_all([rack, pinion_boss, tie_l, tie_r]), "steering_rack", metals.aluminum())

    return [cradle, arms, damper_asm, chrome_asm, spring_asm, rack_asm]


def _make_rear_shock(p_bot, p_top, tag):
    """Build a rear hydraulic golf-cart shock absorber."""
    dx = p_top[0] - p_bot[0]
    dy = p_top[1] - p_bot[1]
    dz = p_top[2] - p_bot[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(origin=p_bot, z_dir=(dx, dy, dz))
    outer = plane.location * bd.Pos(0.0, 0.0, L * 0.62) * bd.Cylinder(16.0, L * 0.60)
    rod = plane.location * bd.Pos(0.0, 0.0, L * 0.28) * bd.Cylinder(8.0, L * 0.50)
    return set_finish(fuse_all([outer, rod]), f"rear_shock_{tag}", plastics.abs_(), COLOR_PANEL_BLACK)


@model
def dump_actuator_barrel():
    """Live 12V 2,000 lb electric linear dump actuator hollow barrel & DC drive motor."""
    p = bd.Plane(origin=ACT_BASE_POS, z_dir=ACT_DIR)
    barrel_tube = p.location * bd.Pos(0.0, 0.0, 210.0) * (
        bd.Cylinder(25.0, 340.0) - bd.Cylinder(14.0, 344.0)
    )
    base_cap = p.location * bd.Pos(0.0, 0.0, 10.0) * bd.Box(20.0, 20.0, 24.0)
    motor_cyl = p.location * bd.Pos(0.0, -54.0, 118.0) * bd.Cylinder(25.0, 105.0)
    motor_neck = p.location * bd.Pos(0.0, -30.0, 108.0) * bd.Box(24.0, 18.0, 28.0)
    barrel = fuse_all([barrel_tube, base_cap, motor_cyl, motor_neck])
    return set_finish(barrel, "dump_actuator_barrel", plastics.abs_(), COLOR_PANEL_BLACK)


@model
def dump_actuator_rod():
    """Live 12V electric linear actuator telescoping stainless rod & upper clevis eye."""
    p = bd.Plane(origin=ACT_BASE_POS, z_dir=ACT_DIR)
    rod_len = ACT_LEN_CLOSED - 36.0
    rod_mid = 26.0 + rod_len / 2.0
    shaft = p.location * bd.Pos(0.0, 0.0, rod_mid) * bd.Cylinder(11.5, rod_len)
    eye = (
        p.location
        * bd.Pos(0.0, 0.0, ACT_LEN_CLOSED - 5.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(9.5, 20.0)
    )
    return set_finish(shaft + eye, "dump_actuator_rod", metals.stainless())


@model
def running_gear():
    """Build 48V battery, 5kW rear e-axle w/ shackles & shocks + 4-bolt Precedent front clip."""
    children = []

    tray_z = Z_FRAME_TOP + 3.429 + 0.5
    tray = bd.Pos(0.0, 0.0, tray_z) * scs_battery_tray().shape
    tray.label = "battery_tray"
    children.append(tray)

    battery = bd.Pos(0.0, 0.0, 281.0) * bd.Box(
        500.0, 268.0, 204.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    set_finish(battery, "battery_48v_105ah", plastics.abs_(), "#1A1E24")
    children.append(battery)

    # HDPE lateral spacer blocks eliminating 148 mm/side slop in tray + top steel J-bolt hold-down strap
    spacers = fuse_all(
        [
            bd.Pos(0.0, sy, 281.0)
            * bd.Box(460.0, 140.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for sy in (-208.0, 208.0)
        ]
    )
    set_finish(spacers, "battery_hdpe_spacers", plastics.abs_(), "#262B32")
    children.append(spacers)

    strap = bd.Pos(0.0, 0.0, 487.5) * bd.Box(
        40.0, 566.0, 3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    set_finish(strap, "battery_hold_down", metals.mild_steel())
    children.append(strap)

    # 48V 200A DC Contactor + Pre-Charge Resistor & ANL Main Fuse Box on starboard side rail shelf
    contactor_box = bd.Pos(-320.0, -210.0, 483.0) * bd.Box(
        130.0, 145.0, 68.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    set_finish(contactor_box, "hv_contactor_precharge_box", plastics.abs_(), "#1E2228")
    children.append(contactor_box)

    # 5kW Controller mounted on offset left-side rails (X=-610, clear of X=-480/-502 crossmember!) + belly shield
    ctrl_rails = fuse_all(
        [
            bd.Pos(-615.0, sy, 484.0) * bd.Box(190.0, T_175, 22.0)
            for sy in (145.0, 265.0)
        ]
    )
    set_finish(ctrl_rails, "controller_mount_rails", _chassis_steel())
    children.append(ctrl_rails)

    ctrl_body = bd.Pos(-615.0, 205.0, 496.0) * bd.Box(
        170.0, 155.0, 64.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ctrl_fins = [
        bd.Pos(float(fx), 205.0, 560.0)
        * bd.Box(8.0, 145.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for fx in range(-680, -545, 22)
    ]
    controller = fuse_all([ctrl_body] + ctrl_fins)
    set_finish(controller, "controller_48v_5kw", metals.aluminum())
    children.append(controller)

    splash_shield = bd.Pos(-615.0, 205.0, 469.0) * bd.Box(200.0, 190.0, 3.0)
    set_finish(splash_shield, "controller_splash_shield", _chassis_steel())
    children.append(splash_shield)

    # 2WD 5kW BLDC rear differential crate e-axle
    axle_tube = bd.Pos(X_REAR_AXLE, 0.0, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(30.0, 1050.0)
    diff_housing = bd.Pos(X_REAR_AXLE, 0.0, Z_AXLE) * bd.Cylinder(78.0, 165.0)
    diff_ball = bd.Pos(X_REAR_AXLE, 0.0, Z_AXLE) * bd.Sphere(78.0)
    motor_cyl = (
        bd.Pos(X_REAR_AXLE + 170.0, 0.0, Z_AXLE)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(76.0, 195.0)
    )
    rear_eaxle = fuse_all([axle_tube, diff_housing, diff_ball, motor_cyl])
    set_finish(rear_eaxle, "rear_eaxle_5kw", metals.aluminum())
    children.append(rear_eaxle)

    for side, tag in ((1, "l"), (-1, "r")):
        drum = bd.Pos(X_REAR_AXLE, side * 551.8, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(
            90.0, 50.0
        )
        set_finish(drum, f"rear_brake_drum_{tag}", metals.mild_steel(), "#3B4046")
        children.append(drum)

    children.append(_make_leaf_spring(-965.0, Y_FRAME_RAIL, 550.0, 317.4, 355.4, 311.0, "rear_leaf_l"))
    children.append(_make_leaf_spring(-965.0, -Y_FRAME_RAIL, 550.0, 317.4, 355.4, 311.0, "rear_leaf_r"))

    shackle_shape = scs_shackle_strap().shape
    shock_twr_shape = scs_shock_tower().shape
    for side, tag in ((1, "l"), (-1, "r")):
        for inner_out, sub in ((-1, "in"), (1, "out")):
            sh = (
                bd.Pos(-1240.0, side * Y_FRAME_RAIL + inner_out * 24.8, 336.4)
                * bd.Rot(90, 0, 0)
                * shackle_shape
            )
            sh.label = f"rear_shackle_{tag}_{sub}"
            children.append(sh)
        pins = fuse_all(
            [
                bd.Pos(-1240.0, side * Y_FRAME_RAIL, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(6.8, 70.0)
                for pz in (317.4, 355.4)
            ]
        )
        set_finish(pins, f"rear_shackle_pins_{tag}", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC)
        children.append(pins)

        # Bolted HRP-188 rear shock tower atop outer main rail web (X=-890, stud at Z=544.7)
        twr = bd.Pos(-890.0, side * (355.6 + 2.4), 409.7) * bd.Rot(90, 0, 0) * shock_twr_shape
        twr.label = f"rear_shock_tower_{tag}"
        children.append(twr)

        # Lower COTS trailer U-bolt shock tie plate on rear axle tube (X=-885, |Y|=385)
        u_plate = bd.Pos(-885.0, side * 385.0, Z_AXLE - 36.0) * bd.Box(110.0, 88.0, 8.0)
        set_finish(u_plate, f"rear_ubolt_shock_plate_{tag}", _chassis_steel())
        children.append(u_plate)

        # Rubber compression bump stop bolted under main rail above rear axle (Z=357.6..387.6)
        bstop = bd.Pos(X_REAR_AXLE, side * Y_FRAME_RAIL, 357.6) * bd.Cylinder(
            22.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        set_finish(bstop, f"rear_bump_stop_{tag}", plastics.tpu(), "#141619")
        children.append(bstop)

        children.append(
            _make_rear_shock(
                (-885.0, side * 440.0, 232.0),
                (-890.0, side * 384.0, 544.7),
                tag,
            )
        )

    # 1-piece 4-bolt Club Car Precedent Front A-Arm Clip + integrated coilovers & rack
    children.extend(_make_precedent_front_clip())

    hv_batt_ctrl = bd.Pos(-390.0, 205.0, 512.0) * bd.Rot(0, 90, 0) * bd.Cylinder(9.0, 260.0)
    hv_drop = bd.Pos(-725.0, 205.0, 415.0) * bd.Cylinder(9.0, 140.0)
    hv_run = (
        bd.Pos(-810.0, 145.0, 330.0)
        * bd.Rot(0, 108, 0)
        * bd.Cylinder(9.0, 160.0)
    )
    hv_cables = fuse_all([hv_batt_ctrl, hv_drop, hv_run])
    set_finish(hv_cables, "hv_cables", plastics.tpu(), COLOR_SCHENK_ORANGE)
    children.append(hv_cables)

    return bd.Compound(children=children, label="running_gear")


def _front_knuckle_side(side, prefix):
    """Build steerable SLA upright (paired to Precedent front clip) & disc brake."""
    upright_core = bd.Pos(X_FRONT_AXLE, side * KINGPIN_Y, 288.0) * bd.Cylinder(17.0, 112.0)
    up_stud = _tube_between((X_FRONT_AXLE, side * 499.5, 344.0), (X_FRONT_AXLE, side * KINGPIN_Y, 344.0), 8.0)
    low_stud = _tube_between((X_FRONT_AXLE, side * 499.5, 232.0), (X_FRONT_AXLE, side * KINGPIN_Y, 232.0), 8.0)
    spindle_len = 655.0 - KINGPIN_Y
    spindle_yc = side * (KINGPIN_Y + spindle_len / 2.0)
    spindle = bd.Pos(X_FRONT_AXLE, spindle_yc, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(30.0, spindle_len)
    upright = fuse_all([upright_core, up_stud, low_stud, spindle])
    set_finish(upright, f"{prefix}_upright", metals.aluminum())

    rotor = bd.Pos(X_FRONT_AXLE, side * 577.8, Z_AXLE) * bd.Rot(90, 0, 0) * (
        bd.Cylinder(88.0, 12.0) - bd.Cylinder(34.0, 16.0)
    )
    set_finish(rotor, f"{prefix}_rotor", metals.stainless())

    caliper_body = bd.Pos(X_FRONT_AXLE - 60.0, side * 577.8, Z_AXLE + 60.0) * bd.Rot(
        0, 45, 0
    ) * bd.Box(54.0, 32.0, 42.0)
    rotor_slot = bd.Pos(X_FRONT_AXLE, side * 577.8, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(92.0, 16.0)
    caliper = caliper_body - rotor_slot
    set_finish(
        caliper,
        f"{prefix}_caliper",
        materials.powder_coat("#C62828", finish="gloss", substrate=metals.aluminum()),
    )
    return [upright, rotor, caliper]


@model
def front_knuckle_left():
    """Steerable front-left SLA knuckle and disc brake."""
    return bd.Compound(children=_front_knuckle_side(1, "front_l"), label="front_knuckle_left")


@model
def front_knuckle_right():
    """Steerable front-right SLA knuckle and disc brake."""
    return bd.Compound(children=_front_knuckle_side(-1, "front_r"), label="front_knuckle_right")


if __name__ == "__main__":
    running_gear()
    dump_actuator_barrel()
    dump_actuator_rod()
    front_knuckle_left()
    front_knuckle_right()
