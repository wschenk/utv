"""SCHENK Mk 5 running gear: 4-corner 25-1/4\" leaf suspension, solid front disc axle, narrowed battery & actuator."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals, plastics

from lib.spec_mk5 import (
    ACT_BASE_POS,
    ACT_DIR,
    ACT_LEN_CLOSED,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_PANEL_BLACK,
    COLOR_SCHENK_ORANGE,
    COLOR_YELLOW_ZINC,
    CROSS_Z_BOT,
    CROSS_H,
    GAP_COAT,
    KINGPIN_Y,
    SHOCK_BOT_Z,
    SHOCK_TOP_Z,
    SHOCK_X_ABS,
    SHOCK_Y_ABS,
    STEER_Y,
    X_FRONT_AXLE,
    X_REAR_AXLE,
    Y_FRAME_RAIL,
    Y_RAIL_OUT,
    Z_AXLE,
    Z_FRAME_TOP,
    fuse_all,
    set_finish,
)
from scs_mk5_parts import (
    mk5_battery_tray,
    mk5_electronics_tray,
    mk5_shackle_strap,
    mk5_shock_tower,
)


def _chassis_steel():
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


def _make_leaf_spring(x_center, y_pos, x_span, z_eye_l, z_eye_r, z_pad, label):
    """Build real 25-1/4\" (641.4 mm) 4-leaf 1,000 lb trailer spring pack matching hangers (-1265..-645 / +645..+1265)."""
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
            dx, dz_s = x2 - x1, z2 - z1
            seg_l = math.hypot(dx, dz_s)
            ang = -math.degrees(math.atan2(dz_s, dx))
            parts.append(
                bd.Pos((x1 + x2) / 2.0, y_pos, (z1 + z2) / 2.0 + 3.5)
                * bd.Rot(0, ang, 0)
                * bd.Box(seg_l + 4.0, 44.5, 6.5)
            )
    for ex, ez in ((x_center - half_s, z_eye_l), (x_center + half_s, z_eye_r)):
        parts.append(bd.Pos(ex, y_pos, ez) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 44.5))
    parts.append(bd.Pos(x_center, y_pos, z_pad + 29.0) * bd.Box(75.0, 68.0, 8.0))
    spring = fuse_all(parts)
    pin_holes = [
        bd.Pos(ex, y_pos, ez) * bd.Rot(90, 0, 0) * bd.Cylinder(7.3, 54.0)
        for ex, ez in ((x_center - half_s, z_eye_l), (x_center + half_s, z_eye_r))
    ]
    return set_finish(spring - pin_holes, label, metals.spring_steel(), "#2E343B")


def _make_shock(p_bot, p_top, label):
    """Build real 12\" (305.0 mm) eye-to-eye COTS hydraulic/coil shock."""
    dx, dy, dz = p_top[0] - p_bot[0], p_top[1] - p_bot[1], p_top[2] - p_bot[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(origin=p_bot, z_dir=(dx, dy, dz))
    outer = plane.location * bd.Pos(0.0, 0.0, L * 0.62) * bd.Cylinder(17.0, L * 0.56)
    rod = plane.location * bd.Pos(0.0, 0.0, L * 0.28) * bd.Cylinder(8.0, L * 0.48)
    springs = [plane.location * bd.Pos(0.0, 0.0, L * (0.28 + 0.11 * i)) * bd.Torus(22.0, 4.2) for i in range(5)]
    shock_body = set_finish(fuse_all([outer, rod]), f"{label}_body", plastics.abs_(), COLOR_PANEL_BLACK)
    shock_coil = set_finish(
        fuse_all(springs),
        f"{label}_coil",
        materials.powder_coat(COLOR_SCHENK_ORANGE, finish="gloss", substrate=metals.spring_steel()),
    )
    return [shock_body, shock_coil]


@model
def dump_actuator_barrel_mk5():
    """Live 12V 2,000 lb 8\"-stroke electric dump actuator barrel clearing clevis & X=-560 crossmember."""
    p = bd.Plane(origin=ACT_BASE_POS, x_dir=(0, 1, 0), z_dir=ACT_DIR)
    clevis_neck = p.location * bd.Pos(0.0, 0.0, 37.0) * bd.Box(20.0, 12.0, 74.0)
    slim_sleeve = p.location * bd.Pos(0.0, 0.0, 94.0) * (bd.Cylinder(14.5, 40.0) - bd.Cylinder(12.2, 42.0))
    barrel_tube = p.location * bd.Pos(0.0, 0.0, 224.0) * (bd.Cylinder(25.0, 260.0) - bd.Cylinder(14.0, 264.0))
    motor_cyl = p.location * bd.Pos(-54.0, 0.0, 150.0) * bd.Cylinder(25.0, 95.0)
    motor_neck = p.location * bd.Pos(-30.0, 0.0, 140.0) * bd.Box(24.0, 18.0, 28.0)
    return set_finish(fuse_all([barrel_tube, slim_sleeve, clevis_neck, motor_cyl, motor_neck]), "dump_actuator_barrel", plastics.abs_(), COLOR_PANEL_BLACK)


@model
def dump_actuator_rod_mk5():
    """Live 12V 2,000 lb dump actuator stainless telescoping rod & upper clevis eye."""
    p = bd.Plane(origin=ACT_BASE_POS, x_dir=(0, 1, 0), z_dir=ACT_DIR)
    rod_len = ACT_LEN_CLOSED - 88.0
    rod_mid = 78.0 + rod_len / 2.0
    shaft = p.location * bd.Pos(0.0, 0.0, rod_mid) * bd.Cylinder(11.5, rod_len)
    eye = p.location * bd.Pos(0.0, 0.0, ACT_LEN_CLOSED - 3.0) * bd.Rot(0, 90, 0) * bd.Cylinder(9.5, 20.0)
    return set_finish(shaft + eye, "dump_actuator_rod", metals.stainless())


@model
def running_gear_mk5():
    """Mk 5 running gear: 4-corner 25-1/4\" leaf springs + 12\" shocks, solid disc front axle, 5kW e-axle & narrowed battery tray."""
    children = []

    # 1. Narrowed 286 mm battery tray bolted atop mk5_rail_center + coaxial seat bolts + steel top hold-down
    tray = bd.Pos(0.0, 0.0, Z_FRAME_TOP + GAP_COAT + 3.429) * mk5_battery_tray().shape
    tray.label = "mk5_battery_tray"
    children.append(tray)

    # 48V 105Ah LiFePO4 battery (~500x268x195 mm) seated cleanly inside 286 mm tray (tray floor @ 275.8)
    battery = bd.Pos(0.0, 0.0, 276.4) * bd.Box(498.0, 266.0, 194.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    children.append(set_finish(battery, "battery_48v_105ah", plastics.abs_(), "#1A1E24"))

    foam_pads = fuse_all(
        [bd.Pos(0.0, sy, 276.4) * bd.Box(480.0, 5.5, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)) for sy in (-138.0, 138.0)]
    )
    children.append(set_finish(foam_pads, "battery_foam_liners", plastics.tpu(), "#262B32"))

    strap = bd.Pos(0.0, 0.0, 471.5) * bd.Box(40.0, 282.0, 3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    children.append(set_finish(strap, "battery_hold_down", metals.mild_steel()))

    # 2. Protected Steel Electronics Tray bolted across X=-560 & X=-276 crossmembers (no overlap w/ actuator or rails!)
    elec_top_z = CROSS_Z_BOT + CROSS_H + GAP_COAT  # 476.5 mm
    etray = bd.Pos(-578.0, 0.0, elec_top_z) * mk5_electronics_tray().shape
    etray.label = "mk5_electronics_tray"
    children.append(etray)

    ctrl_body = bd.Pos(-420.0, 155.0, elec_top_z + 4.0) * bd.Box(160.0, 145.0, 58.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ctrl_fins = [
        bd.Pos(float(fx), 155.0, elec_top_z + 62.0) * bd.Box(8.0, 138.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for fx in range(-485, -355, 22)
    ]
    children.append(set_finish(fuse_all([ctrl_body] + ctrl_fins), "controller_48v_5kw", metals.aluminum()))

    contactor_box = bd.Pos(-380.0, -145.0, elec_top_z + 4.0) * bd.Box(130.0, 145.0, 64.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    children.append(set_finish(contactor_box, "hv_contactor_precharge_box", plastics.abs_(), "#1E2228"))

    # 3. 2WD 5kW BLDC rear differential crate e-axle & mechanical drums
    axle_tube = bd.Pos(X_REAR_AXLE, 0.0, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(30.0, 1050.0)
    diff_housing = bd.Pos(X_REAR_AXLE, 0.0, Z_AXLE) * bd.Cylinder(78.0, 165.0)
    diff_ball = bd.Pos(X_REAR_AXLE, 0.0, Z_AXLE) * bd.Sphere(78.0)
    motor_cyl = bd.Pos(X_REAR_AXLE + 170.0, 0.0, Z_AXLE) * bd.Rot(0, 90, 0) * bd.Cylinder(76.0, 195.0)
    children.append(set_finish(fuse_all([axle_tube, diff_housing, diff_ball, motor_cyl]), "rear_eaxle_5kw", metals.aluminum()))

    for side, tag in ((1, "l"), (-1, "r")):
        drum = bd.Pos(X_REAR_AXLE, side * 551.8, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(90.0, 50.0)
        children.append(set_finish(drum, f"rear_brake_drum_{tag}", metals.mild_steel(), "#3B4046"))

    # 4. Solid Golf-Cart Front Beam Axle + Forked Kingpin Clevises + Mounted Rack + Drag Link
    front_beam = bd.Pos(X_FRONT_AXLE, 0.0, Z_AXLE) * bd.Box(48.0, (KINGPIN_Y - 38.0) * 2.0, 48.0)
    front_pads = fuse_all(
        [bd.Pos(X_FRONT_AXLE, sy, 303.6) * bd.Box(72.0, 62.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)) for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)]
    )
    kp_clevis_parts = []
    for side in (-1, 1):
        for kz in (233.0, 325.0):
            kp_clevis_parts.append(bd.Pos(X_FRONT_AXLE, side * KINGPIN_Y, kz) * bd.Cylinder(19.0, 14.0))
        kp_clevis_parts.append(bd.Pos(X_FRONT_AXLE + 8.0, side * (KINGPIN_Y - 34.0), Z_AXLE) * bd.Box(26.0, 20.0, 96.0))
    children.append(set_finish(fuse_all([front_beam, front_pads] + kp_clevis_parts), "solid_front_beam_axle", _chassis_steel()))

    # Frame-mounted Golf Cart Rack & Pinion at X=855, Z=365 bolted cleanly below main rails (Y=+/-330.2, Z<=387.0)
    rack_body = bd.Pos(855.0, 0.0, 365.0) * bd.Rot(90, 0, 0) * bd.Cylinder(17.0, 500.0)
    pinion_stub = _tube_between((855.0, STEER_Y, 365.0), (855.0, STEER_Y, 383.0), 13.0)
    rack_mounts = fuse_all([
        _tube_between((855.0, sy * 210.0, 365.0), (855.0, sy * Y_FRAME_RAIL, 377.5), 8.0)
        for sy in (-1, 1)
    ] + [
        bd.Pos(855.0, sy * Y_FRAME_RAIL, 383.2) * bd.Box(44.0, 44.0, 6.0)
        for sy in (-1, 1)
    ])
    # Drag link & full-width tie rod at Z=277 (clears Z=300 steering arm cleanly!)
    pitman_drop = _tube_between((855.0, STEER_Y - 25.0, 365.0), (855.0, STEER_Y - 10.0, 277.0), 9.0)
    drag_link = _tube_between((855.0, STEER_Y - 5.0, 277.0), (875.0, 480.0, 277.0), 8.5)
    tie_rod = _tube_between((875.0, 480.0, 277.0), (875.0, -480.0, 277.0), 9.0)
    children.append(
        set_finish(fuse_all([rack_body, pinion_stub, rack_mounts, pitman_drop, drag_link, tie_rod]), "steering_rack_and_links", metals.aluminum())
    )

    # 5. 4-Corner IDENTICAL 25-1/4" (641.4 mm) 4-Leaf Trailer Springs + Shackles + 12" (305 mm) Shocks!
    shackle_shape = mk5_shackle_strap().shape
    shock_twr_shape = mk5_shock_tower().shape
    for sx_sign, end_tag, shackle_x, fixed_x in (
        (-1, "rear", -1265.0, -645.0),
        (1, "front", 645.0, 1265.0),
    ):
        x_ctr = sx_sign * 955.0
        z_eye_l = 317.4 if shackle_x < fixed_x else 355.4
        z_eye_r = 355.4 if shackle_x < fixed_x else 317.4
        for side, side_tag in ((1, "l"), (-1, "r")):
            children.append(_make_leaf_spring(x_ctr, side * Y_FRAME_RAIL, 620.0, z_eye_l, z_eye_r, 311.0, f"leaf_spring_{end_tag}_{side_tag}"))
            for inner_out, sub in ((-1, "in"), (1, "out")):
                sh = bd.Pos(shackle_x, side * Y_FRAME_RAIL + inner_out * 24.8, 336.4) * bd.Rot(90, 0, 0) * shackle_shape
                sh.label = f"shackle_{end_tag}_{side_tag}_{sub}"
                children.append(sh)
            pins = fuse_all([
                bd.Pos(shackle_x, side * Y_FRAME_RAIL, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(6.8, 70.0)
                for pz in (317.4, 355.4)
            ] + [bd.Pos(fixed_x, side * Y_FRAME_RAIL, 355.4) * bd.Rot(90, 0, 0) * bd.Cylinder(6.8, 70.0)])
            children.append(set_finish(pins, f"spring_pins_{end_tag}_{side_tag}", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC))

            twr = bd.Pos(sx_sign * SHOCK_X_ABS, side * (Y_RAIL_OUT + 2.4), 409.7) * bd.Rot(90, 0, 0) * shock_twr_shape
            twr.label = f"shock_tower_{end_tag}_{side_tag}"
            children.append(twr)

            sh_bot_x = sx_sign * (SHOCK_X_ABS + 46.0)  # -1001 rear, +1001 front (exact L=304.5 mm!)
            u_plate = bd.Pos((sx_sign * SHOCK_X_ABS + sh_bot_x) / 2.0, side * (SHOCK_Y_ABS - 6.0), SHOCK_BOT_Z - 10.0) * bd.Box(110.0, 76.0, 8.0)
            children.append(set_finish(u_plate, f"ubolt_shock_plate_{end_tag}_{side_tag}", _chassis_steel()))

            bstop = bd.Pos(sx_sign * SHOCK_X_ABS, side * Y_FRAME_RAIL, 357.6) * bd.Cylinder(22.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            children.append(set_finish(bstop, f"bump_stop_{end_tag}_{side_tag}", plastics.tpu(), "#141619"))

            children.extend(
                _make_shock(
                    (sh_bot_x, side * SHOCK_Y_ABS, SHOCK_BOT_Z),
                    (sx_sign * SHOCK_X_ABS, side * SHOCK_Y_ABS, SHOCK_TOP_Z),
                    f"shock_{end_tag}_{side_tag}",
                )
            )

    # 6. Routed 48V HV Orange Cables behind X=-233.4 bulkhead, up at X=-242 to Z=514
    hv1 = _tube_between((-170.0, -70.0, 478.0), (-242.0, -70.0, 478.0), 6.5)
    hv1b = _tube_between((-242.0, -70.0, 478.0), (-242.0, -70.0, 514.0), 6.5)
    hv1c = _tube_between((-242.0, -70.0, 514.0), (-310.0, -145.0, 514.0), 6.5)
    hv2 = _tube_between((-405.0, -64.0, 514.0), (-405.0, 74.0, 514.0), 6.5)
    hv3 = _tube_between((-510.0, 155.0, 514.0), (-590.0, 155.0, 514.0), 6.5)
    hv4 = _tube_between((-590.0, 155.0, 514.0), (X_REAR_AXLE + 272.0, 65.0, Z_AXLE + 60.0), 6.5)
    children.append(set_finish(fuse_all([hv1, hv1b, hv1c, hv2, hv3, hv4]), "hv_cables", plastics.tpu(), COLOR_SCHENK_ORANGE))

    return bd.Compound(children=children, label="running_gear_mk5")


def _front_knuckle_side_mk5(side: int, prefix: str):
    """Steerable front solid-axle spindle upright (nested inside kingpin clevis) w/ integral caliper & steering arm."""
    upright_core = bd.Pos(X_FRONT_AXLE, side * KINGPIN_Y, Z_AXLE) * bd.Cylinder(17.0, 72.0)  # Z=243.4..315.4
    spindle_len = 655.0 - KINGPIN_Y
    spindle_yc = side * (KINGPIN_Y + spindle_len / 2.0)
    spindle = bd.Pos(X_FRONT_AXLE, spindle_yc, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(26.0, spindle_len)
    # Rearward steering arm starts behind spine (X=944) to (875, +/-480, 300) cleanly above Z=277 tie_rod!
    steer_arm = _tube_between((944.0, side * KINGPIN_Y, Z_AXLE + 10.0), (875.0, side * 480.0, 300.0), 9.5)
    cal_arm = _tube_between((X_FRONT_AXLE, side * 548.0, Z_AXLE), (X_FRONT_AXLE - 60.0, side * 548.0, Z_AXLE + 60.0), 9.5)
    cal_ear = bd.Pos(X_FRONT_AXLE - 60.0, side * 556.0, Z_AXLE + 60.0) * bd.Box(38.0, 7.0, 32.0)
    upright = set_finish(fuse_all([upright_core, spindle, steer_arm, cal_arm, cal_ear]), f"{prefix}_upright", metals.aluminum())

    rotor = bd.Pos(X_FRONT_AXLE, side * 577.8, Z_AXLE) * bd.Rot(90, 0, 0) * (bd.Cylinder(88.0, 12.0) - bd.Cylinder(34.0, 16.0))
    set_finish(rotor, f"{prefix}_rotor", metals.stainless())

    caliper_body = bd.Pos(X_FRONT_AXLE - 60.0, side * 577.8, Z_AXLE + 60.0) * bd.Rot(0, 45, 0) * bd.Box(54.0, 32.0, 42.0)
    rotor_slot = bd.Pos(X_FRONT_AXLE, side * 577.8, Z_AXLE) * bd.Rot(90, 0, 0) * bd.Cylinder(92.0, 16.0)
    caliper = set_finish(
        caliper_body - rotor_slot,
        f"{prefix}_caliper",
        materials.powder_coat("#C62828", finish="gloss", substrate=metals.aluminum()),
    )
    return [upright, rotor, caliper]


@model
def front_knuckle_left_mk5():
    """Steerable front-left solid-axle knuckle w/ integral caliper bracket & steering arm."""
    return bd.Compound(children=_front_knuckle_side_mk5(1, "front_l"), label="front_knuckle_left_mk5")


@model
def front_knuckle_right_mk5():
    """Steerable front-right solid-axle knuckle w/ integral caliper bracket & steering arm."""
    return bd.Compound(children=_front_knuckle_side_mk5(-1, "front_r"), label="front_knuckle_right_mk5")


if __name__ == "__main__":
    running_gear_mk5()
    dump_actuator_barrel_mk5()
    dump_actuator_rod_mk5()
    front_knuckle_left_mk5()
    front_knuckle_right_mk5()
