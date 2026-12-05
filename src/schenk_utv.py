"""Root 12-joint SCHENK 2WD Telespar e-UTV (frunk, dead-flush 3-side workbench & live dump)."""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, mechanism_state

from bed import (
    bench_arms_left,
    bench_arms_rear,
    bench_arms_right,
    dump_bed_base,
    schenk_tailgate_asm,
    workbench_wall_left,
    workbench_wall_right,
)
from cab import cab, front_hood_asm
from chassis import chassis
from lib.spec import (
    ACT_BASE_POS,
    ACT_DIR,
    ACT_PIVOT_DUMP_DEG,
    ACT_STROKE_DUMP_MM,
    BED_X_CENTER,
    BENCH_ARM_STROKE,
    BENCH_ARM_Z,
    DUMP_HINGE_POS,
    DUMP_MAX_DEG,
    HOOD_HINGE_POS,
    HOOD_MAX_DEG,
    KINGPIN_Y,
    LEFT_WALL_HINGE_POS,
    REAR_ARM_STROKE,
    REAR_ARM_Z,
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
from running_gear import (
    dump_actuator_barrel,
    dump_actuator_rod,
    front_knuckle_left,
    front_knuckle_right,
    running_gear,
)
from wheel import wheel


@model
def schenk_utv():
    """Assemble the complete 12-joint SCHENK 2WD Telespar workbench & frunk e-UTV."""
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
            chassis().shape,
            running_gear().shape,
            cab().shape,
            rl_wheel,
            rr_wheel,
        ],
        label="chassis_group",
    )

    front_left_corner = bd.Compound(
        children=[front_knuckle_left().shape, fl_wheel],
        label="front_left_corner",
    )
    front_right_corner = bd.Compound(
        children=[front_knuckle_right().shape, fr_wheel],
        label="front_right_corner",
    )

    frunk_hood = front_hood_asm().shape
    act_barrel = dump_actuator_barrel().shape
    act_rod = dump_actuator_rod().shape
    bed_base = dump_bed_base().shape
    tailgate = schenk_tailgate_asm().shape
    wall_l = workbench_wall_left().shape
    wall_r = workbench_wall_right().shape
    arms_l = bench_arms_left().shape
    arms_r = bench_arms_right().shape
    arms_rear = bench_arms_rear().shape

    # 1. Opening waterproof front trunk (frunk) hood
    hood_j = bd.RevoluteJoint(
        "hood_open",
        chassis_group,
        axis=bd.Axis(HOOD_HINGE_POS, (0, -1, 0)),
        angular_range=(0.0, HOOD_MAX_DEG),
    )
    bd.RigidJoint("hood_open", frunk_hood, hood_j.location)
    hood_j.connect_to(frunk_hood.joints["hood_open"], angle=0.0)

    # 2. Live 12V 2,000 lb electric linear dump actuator (pivot on chassis -> stroke rod inside barrel)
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
        "act_stroke", act_barrel, axis=act_slide_axis, linear_range=(0.0, 285.0)
    )
    bd.RigidJoint("act_stroke", act_rod, bd.Location(act_slide_axis.position))
    act_str_j.connect_to(act_rod.joints["act_stroke"], position=0.0)

    # 3. Dump bed pivot (0..42 deg)
    dump_j = bd.RevoluteJoint(
        "dump_bed",
        chassis_group,
        axis=bd.Axis(DUMP_HINGE_POS, (0, -1, 0)),
        angular_range=(0.0, DUMP_MAX_DEG),
    )
    bd.RigidJoint("dump_bed", bed_base, dump_j.location)
    dump_j.connect_to(bed_base.joints["dump_bed"], angle=0.0)

    # 4. Dead-flush 3-side workbench fold-down doors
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

    # 5. All 3 sets of telescoping 1-1/2" Telespar workbench support arms (left, right, rear)
    slide_l = bd.Axis((BED_X_CENTER, 0.0, BENCH_ARM_Z), (0, 1, 0))
    arm_l_j = bd.LinearJoint(
        "bench_arms_l", bed_base, axis=slide_l, linear_range=(0.0, BENCH_ARM_STROKE)
    )
    bd.RigidJoint("bench_arms_l", arms_l, bd.Location(slide_l.position))
    arm_l_j.connect_to(arms_l.joints["bench_arms_l"], position=0.0)

    slide_r = bd.Axis((BED_X_CENTER, 0.0, BENCH_ARM_Z), (0, -1, 0))
    arm_r_j = bd.LinearJoint(
        "bench_arms_r", bed_base, axis=slide_r, linear_range=(0.0, BENCH_ARM_STROKE)
    )
    bd.RigidJoint("bench_arms_r", arms_r, bd.Location(slide_r.position))
    arm_r_j.connect_to(arms_r.joints["bench_arms_r"], position=0.0)

    slide_rear = bd.Axis((-1136.8, 0.0, REAR_ARM_Z), (-1, 0, 0))
    arm_rear_j = bd.LinearJoint(
        "bench_arms_rear", bed_base, axis=slide_rear, linear_range=(0.0, REAR_ARM_STROKE)
    )
    bd.RigidJoint("bench_arms_rear", arms_rear, bd.Location(slide_rear.position))
    arm_rear_j.connect_to(arms_rear.joints["bench_arms_rear"], position=0.0)

    # 6. Front kingpin steering joints (+/-22 deg coupled)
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
            arms_l,
            arms_r,
            arms_rear,
        ],
        label="schenk_utv",
    )

    gear_pair(utv_asm, "steering", steer_fl=1.0, steer_fr=1.0)

    mechanism_state(utv_asm, "parked")
    mechanism_state(
        utv_asm,
        "workbench",
        left_wall=90.0,
        right_wall=90.0,
        tailgate=90.0,
        bench_arms_l=BENCH_ARM_STROKE,
        bench_arms_r=BENCH_ARM_STROKE,
        bench_arms_rear=REAR_ARM_STROKE,
    )
    mechanism_state(utv_asm, "frunk_open", hood_open=58.0)
    mechanism_state(utv_asm, "loading", tailgate=90.0, bench_arms_rear=REAR_ARM_STROKE)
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

    bb = utv_asm.bounding_box()
    assert abs(bb.min.Z) < 1.5, f"Tire bottom expected near Z=0, got {bb.min.Z}"
    assert 2700.0 <= bb.size.X <= 3150.0, f"Unexpected length {bb.size.X}"
    assert 1500.0 <= bb.size.Y <= 1700.0, f"Unexpected width {bb.size.Y}"
    assert 1680.0 <= bb.size.Z <= 1850.0, f"Unexpected height {bb.size.Z}"

    return utv_asm


if __name__ == "__main__":
    schenk_utv()
