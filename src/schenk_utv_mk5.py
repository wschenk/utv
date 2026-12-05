"""SCHENK Mk 5 Zero-Ghost-Parts, 1-Vendor Sheet-Metal Build root assembly (15 joints, 7 poses)."""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, mechanism_state

from bed_mk5 import (
    dump_bed_base_mk5,
    schenk_tailgate_mk5,
    workbench_arm_fl_mk5,
    workbench_arm_fr_mk5,
    workbench_arm_rear_l_mk5,
    workbench_arm_rear_r_mk5,
    workbench_arm_rl_mk5,
    workbench_arm_rr_mk5,
    workbench_wall_left_mk5,
    workbench_wall_right_mk5,
)
from cab_mk5 import cab_mk5, front_hood_mk5_asm
from chassis_mk5 import chassis_mk5
from lib.spec_mk5 import (
    ACT_BASE_POS,
    ACT_DIR,
    ACT_PIVOT_DUMP_DEG,
    ACT_STROKE_DUMP_MM,
    DUMP_HINGE_POS,
    DUMP_MAX_DEG,
    GATE_ARM_Z_BOT,
    GATE_PIVOT_REAR_X,
    GATE_PIVOT_REAR_Y,
    GATE_PIVOT_SIDE_XS,
    GATE_PIVOT_SIDE_Y,
    HOOD_HINGE_POS_MK5,
    HOOD_MAX_DEG,
    KINGPIN_Y,
    LEFT_WALL_HINGE_POS,
    RIGHT_WALL_HINGE_POS,
    SIDE_WALL_MAX_DEG,
    STEER_MAX_DEG,
    TAILGATE_HINGE_POS,
    TAILGATE_MAX_DEG,
    X_FRONT_AXLE,
    X_REAR_AXLE,
    Y_WHEEL_CENTER,
    Z_AXLE,
)
from running_gear_mk5 import (
    dump_actuator_barrel_mk5,
    dump_actuator_rod_mk5,
    front_knuckle_left_mk5,
    front_knuckle_right_mk5,
    running_gear_mk5,
)
from wheel import wheel


@model
def schenk_utv_mk5():
    """Assemble complete SCHENK Mk 5 (straight 1-U-joint steering, leaf-sprung solid front axle, clear-deck gate-arm workbench)."""
    w_shape = wheel().shape

    rl_wheel = bd.Pos(X_REAR_AXLE, Y_WHEEL_CENTER, Z_AXLE) * w_shape
    rl_wheel.label = "wheel_rl"
    rr_wheel = bd.Pos(X_REAR_AXLE, -Y_WHEEL_CENTER, Z_AXLE) * bd.Rot(0, 0, 180) * w_shape
    rr_wheel.label = "wheel_rr"

    fl_wheel = bd.Pos(X_FRONT_AXLE, Y_WHEEL_CENTER, Z_AXLE) * w_shape
    fl_wheel.label = "wheel_fl"
    fr_wheel = bd.Pos(X_FRONT_AXLE, -Y_WHEEL_CENTER, Z_AXLE) * bd.Rot(0, 0, 180) * w_shape
    fr_wheel.label = "wheel_fr"

    chassis_group = bd.Compound(
        children=[
            chassis_mk5().shape,
            running_gear_mk5().shape,
            cab_mk5().shape,
            rl_wheel,
            rr_wheel,
        ],
        label="chassis_group",
    )

    front_left_corner = bd.Compound(
        children=[front_knuckle_left_mk5().shape, fl_wheel],
        label="front_left_corner",
    )
    front_right_corner = bd.Compound(
        children=[front_knuckle_right_mk5().shape, fr_wheel],
        label="front_right_corner",
    )

    frunk_hood = front_hood_mk5_asm().shape
    act_barrel = dump_actuator_barrel_mk5().shape
    act_rod = dump_actuator_rod_mk5().shape
    bed_base = dump_bed_base_mk5().shape
    tailgate = schenk_tailgate_mk5().shape
    wall_l = workbench_wall_left_mk5().shape
    wall_r = workbench_wall_right_mk5().shape
    arm_fl = workbench_arm_fl_mk5().shape
    arm_rl = workbench_arm_rl_mk5().shape
    arm_fr = workbench_arm_fr_mk5().shape
    arm_rr = workbench_arm_rr_mk5().shape
    arm_rear_l = workbench_arm_rear_l_mk5().shape
    arm_rear_r = workbench_arm_rear_r_mk5().shape

    hood_j = bd.RevoluteJoint(
        "hood_open",
        chassis_group,
        axis=bd.Axis(HOOD_HINGE_POS_MK5, (0, -1, 0)),
        angular_range=(0.0, HOOD_MAX_DEG),
    )
    bd.RigidJoint("hood_open", frunk_hood, hood_j.location)
    hood_j.connect_to(frunk_hood.joints["hood_open"], angle=0.0)

    act_piv_j = bd.RevoluteJoint(
        "act_pivot",
        chassis_group,
        axis=bd.Axis(ACT_BASE_POS, (0, 1, 0)),
        angular_range=(0.0, 22.0),
    )
    bd.RigidJoint("act_pivot", act_barrel, act_piv_j.location)
    act_piv_j.connect_to(act_barrel.joints["act_pivot"], angle=0.0)

    act_slide_axis = bd.Axis(ACT_BASE_POS, ACT_DIR)
    act_str_j = bd.LinearJoint(
        "act_stroke", act_barrel, axis=act_slide_axis, linear_range=(0.0, 260.0)
    )
    bd.RigidJoint("act_stroke", act_rod, bd.Location(act_slide_axis.position))
    act_str_j.connect_to(act_rod.joints["act_stroke"], position=0.0)

    dump_j = bd.RevoluteJoint(
        "dump_bed",
        chassis_group,
        axis=bd.Axis(DUMP_HINGE_POS, (0, -1, 0)),
        angular_range=(0.0, DUMP_MAX_DEG),
    )
    bd.RigidJoint("dump_bed", bed_base, dump_j.location)
    dump_j.connect_to(bed_base.joints["dump_bed"], angle=0.0)

    gate_j = bd.RevoluteJoint(
        "tailgate",
        bed_base,
        axis=bd.Axis(TAILGATE_HINGE_POS, (0, -1, 0)),
        angular_range=(0.0, TAILGATE_MAX_DEG),
    )
    bd.RigidJoint("tailgate", tailgate, gate_j.location)
    gate_j.connect_to(tailgate.joints["tailgate"], angle=0.0)

    wall_l_j = bd.RevoluteJoint(
        "left_wall",
        bed_base,
        axis=bd.Axis(LEFT_WALL_HINGE_POS, (-1, 0, 0)),
        angular_range=(0.0, SIDE_WALL_MAX_DEG),
    )
    bd.RigidJoint("left_wall", wall_l, wall_l_j.location)
    wall_l_j.connect_to(wall_l.joints["left_wall"], angle=0.0)

    wall_r_j = bd.RevoluteJoint(
        "right_wall",
        bed_base,
        axis=bd.Axis(RIGHT_WALL_HINGE_POS, (1, 0, 0)),
        angular_range=(0.0, SIDE_WALL_MAX_DEG),
    )
    bd.RigidJoint("right_wall", wall_r, wall_r_j.location)
    wall_r_j.connect_to(wall_r.joints["right_wall"], angle=0.0)

    # 6 Under-deck swing-out steel workbench support gate arms (stowed at 0 deg, deployed 90 deg under open leaves)
    arm_specs = [
        ("arm_fl", arm_fl, (GATE_PIVOT_SIDE_XS[0], GATE_PIVOT_SIDE_Y, GATE_ARM_Z_BOT), (0, 0, -1)),
        ("arm_rl", arm_rl, (GATE_PIVOT_SIDE_XS[1], GATE_PIVOT_SIDE_Y, GATE_ARM_Z_BOT), (0, 0, 1)),
        ("arm_fr", arm_fr, (GATE_PIVOT_SIDE_XS[0], -GATE_PIVOT_SIDE_Y, GATE_ARM_Z_BOT), (0, 0, 1)),
        ("arm_rr", arm_rr, (GATE_PIVOT_SIDE_XS[1], -GATE_PIVOT_SIDE_Y, GATE_ARM_Z_BOT), (0, 0, -1)),
        ("arm_rear_l", arm_rear_l, (GATE_PIVOT_REAR_X, GATE_PIVOT_REAR_Y, GATE_ARM_Z_BOT), (0, 0, -1)),
        ("arm_rear_r", arm_rear_r, (GATE_PIVOT_REAR_X, -GATE_PIVOT_REAR_Y, GATE_ARM_Z_BOT), (0, 0, 1)),
    ]
    for jname, apart, origin, zdir in arm_specs:
        arm_j = bd.RevoluteJoint(jname, bed_base, axis=bd.Axis(origin, zdir), angular_range=(0.0, 90.0))
        bd.RigidJoint(jname, apart, arm_j.location)
        arm_j.connect_to(apart.joints[jname], angle=0.0)

    fl_j = bd.RevoluteJoint(
        "steer_fl",
        chassis_group,
        axis=bd.Axis((X_FRONT_AXLE, KINGPIN_Y, Z_AXLE), (0, 0, 1)),
        angular_range=(-STEER_MAX_DEG, STEER_MAX_DEG),
    )
    bd.RigidJoint("steer_fl", front_left_corner, fl_j.location)
    fl_j.connect_to(front_left_corner.joints["steer_fl"], angle=0.0)

    fr_j = bd.RevoluteJoint(
        "steer_fr",
        chassis_group,
        axis=bd.Axis((X_FRONT_AXLE, -KINGPIN_Y, Z_AXLE), (0, 0, 1)),
        angular_range=(-STEER_MAX_DEG, STEER_MAX_DEG),
    )
    bd.RigidJoint("steer_fr", front_right_corner, fr_j.location)
    fr_j.connect_to(front_right_corner.joints["steer_fr"], angle=0.0)

    utv_asm = bd.Compound(
        children=[
            chassis_group,
            front_left_corner,
            front_right_corner,
            frunk_hood,
            act_barrel,
            act_rod,
            bed_base,
            tailgate,
            wall_l,
            wall_r,
            arm_fl,
            arm_rl,
            arm_fr,
            arm_rr,
            arm_rear_l,
            arm_rear_r,
        ],
        label="schenk_utv_mk5",
    )

    gear_pair(utv_asm, "steering", steer_fl=1.0, steer_fr=1.0)

    mechanism_state(utv_asm, "parked")
    mechanism_state(
        utv_asm,
        "workbench",
        left_wall=90.0,
        right_wall=90.0,
        tailgate=90.0,
        arm_fl=90.0,
        arm_rl=90.0,
        arm_fr=90.0,
        arm_rr=90.0,
        arm_rear_l=90.0,
        arm_rear_r=90.0,
    )
    mechanism_state(utv_asm, "frunk_open", hood_open=56.0)
    mechanism_state(utv_asm, "loading", tailgate=90.0, arm_rear_l=90.0, arm_rear_r=90.0)
    mechanism_state(
        utv_asm,
        "dump",
        dump_bed=DUMP_MAX_DEG,
        tailgate=85.0,
        act_pivot=ACT_PIVOT_DUMP_DEG,
        act_stroke=ACT_STROKE_DUMP_MM,
    )
    mechanism_state(utv_asm, "turn_left", steering=20.0)
    mechanism_state(utv_asm, "turn_right", steering=-20.0)

    configuration_sequence(
        utv_asm,
        "workbench_setup",
        [(0, "parked"), (2.0, "workbench"), (5.0, "workbench"), (7.0, "parked")],
    )
    configuration_sequence(
        utv_asm,
        "dump_cycle",
        [(0, "parked"), (1.5, "loading"), (3.5, "dump"), (5.5, "loading"), (7.0, "parked")],
    )
    configuration_sequence(
        utv_asm,
        "frunk_check",
        [(0, "parked"), (1.5, "frunk_open"), (4.0, "frunk_open"), (5.5, "parked")],
    )
    configuration_sequence(
        utv_asm,
        "steer_test",
        [(0, "parked"), (1.5, "turn_left"), (4.5, "turn_right"), (6.0, "parked")],
    )

    return utv_asm


if __name__ == "__main__":
    schenk_utv_mk5()
