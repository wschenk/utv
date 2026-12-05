"""Pure 2\"/1-3/4\" Telespar ladder chassis, dropped actuator rail, hangers & winch bumper."""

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
    scs_telespar_l_gusset,
    scs_telespar_splice,
    scs_winch_plate,
)


def _galv():
    return materials.zinc_plated("clear")


@model
def chassis():
    """Build 100% 90-deg straight-cut 2\" Telespar ladder chassis & telescoping bumpers."""
    children = []
    z_rail_c = Z_FRAME_BOT + T_200 / 2.0
    z_sub_c = Z_SUBFRAME_BOT + T_200 / 2.0

    # 1. Main 104" (2641.6 mm) 2"x2" Telespar side rails + 6 crossmembers (Weekend 1 Step 1)
    rail_len = 2.0 * X_FRAME_HALF
    rails = [
        bd.Pos(0.0, sy, z_rail_c) * telespar_tube(rail_len, T_200, axis="X", hole_pitch=50.8)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    cross_xs = (-1260.0, -710.0, -320.0, 320.0, 680.0, 1260.0)
    cross_len = 2.0 * (Y_FRAME_RAIL - T_200 / 2.0) - 1.6  # 608.0 mm
    crossmembers = [
        bd.Pos(cx, 0.0, z_rail_c) * telespar_tube(cross_len, T_200, axis="Y", hole_pitch=50.8)
        for cx in cross_xs
    ]
    main_frame = fuse_all(rails + crossmembers)
    set_finish(main_frame, "telespar_main_frame", _galv(), COLOR_TELESPAR_GALV)
    children.append(main_frame)

    # Bottom 6"x6" L-gusset plates at X=-320, +320
    gusset_shape = scs_telespar_l_gusset().shape
    z_gusset = Z_FRAME_BOT - 0.5 - 4.775 / 2.0
    for i, cx in enumerate((-320.0, 320.0)):
        for side, tag in ((1, "l"), (-1, "r")):
            ang_z = 270.0 if side > 0 else 0.0
            g = (
                bd.Pos(cx - 25.0, side * (Y_FRAME_RAIL + 25.0), z_gusset)
                * bd.Rot(0, 0, ang_z)
                * gusset_shape
            )
            g.label = f"chassis_gusset_{i}_{tag}"
            children.append(g)

    # 2. Dropped 2" Telespar dump-actuator lift crossmember at X=-550 (Weekend 2 Step 4)
    drop_cross = (
        bd.Pos(ACT_BASE_POS[0], 0.0, z_sub_c)
        * telespar_tube(cross_len, T_200, axis="Y", hole_pitch=25.4)
    )
    drop_stubs = [
        bd.Pos(ACT_BASE_POS[0], sy, z_sub_c) * telespar_tube(160.0, T_200, axis="X", hole_pitch=25.4)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    dropped_act = fuse_all([drop_cross] + drop_stubs)
    set_finish(dropped_act, "dropped_actuator_bar", _galv(), COLOR_TELESPAR_GALV)
    children.append(dropped_act)

    splice_shape = scs_telespar_splice().shape
    for side, tag in ((1, "l"), (-1, "r")):
        sp = (
            bd.Pos(ACT_BASE_POS[0], side * (Y_FRAME_RAIL + T_200 / 2.0 + 0.5 + 4.775 / 2.0), 431.3)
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
    set_finish(
        clevis_ears,
        "actuator_base_clevis",
        materials.powder_coat(COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()),
    )
    children.append(clevis_ears)

    # 3. Rear leaf-spring hangers (4x, Weekend 1 Step 2) & rear dump hinges (2x, Weekend 2 Step 1)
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

    # 4. Telescoping Front Bumper + 2,500 lb ATV Winch (Weekend 3 Step 3)
    bumper_arms = [
        bd.Pos(1270.0, sy, z_rail_c) * telespar_tube(280.0, T_175, axis="X", hole_pitch=25.4)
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

    return bd.Compound(children=children, label="chassis")


if __name__ == "__main__":
    chassis()
