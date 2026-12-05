"""Zero-notch stacked 2\" Telespar workbench dump bed + 1-3/4\" 3-side slide-out arms."""

import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals, plastics

from lib.spec import (
    ACT_TOP_CLOSED,
    BED_DECK_Z_BOT,
    BED_LEN,
    BED_LOW_Z_BOT,
    BED_TOP_Z_BOT,
    BED_X_CENTER,
    BED_X_MAX,
    BED_X_MIN,
    BED_Y_HALF,
    BENCH_ARM_Z,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_HDPE_WORKTOP,
    COLOR_PLYWOOD_LINED,
    COLOR_RUBBER_SEAL,
    COLOR_TELESPAR_GALV,
    COLOR_YELLOW_ZINC,
    HDPE_T,
    PLYWOOD_T,
    REAR_ARM_Z,
    T_175_SLIDE,
    T_200,
    WALL_HEIGHT,
    WALL_LEN,
    Y_FRAME_RAIL,
    fuse_all,
    set_finish,
)
from lib.telespar import hitch_pin, telespar_tube
from scs_parts import scs_bed_side_wall, scs_schenk_backer, scs_schenk_tailgate


def _galv():
    return materials.zinc_plated("clear")


@model
def dump_bed_base():
    """Zero-notch stacked 2\" Telespar tilt bed subframe (2 layers -> 0 cutouts needed!)."""
    children = []
    z_low_c = REAR_ARM_Z      # 597.4 mm (bottom longitudinal 2" rails)
    z_top_c = BENCH_ARM_Z     # 649.4 mm (top transverse 2" crossbars resting squarely on rails)

    # 1. BOTTOM LAYER: 2x straight 43.8" 2" Telespar rails at Y=+/-330.2 (open rear sleeves!)
    low_rails = [
        bd.Pos(BED_X_CENTER, sy, z_low_c)
        * telespar_tube(BED_LEN - 4.0, T_200, axis="X", hole_pitch=25.4)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    ears = [
        bd.Pos(-1210.0, sy, 562.0) * bd.Box(46.0, 46.0, 22.0)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]

    # 2. TOP LAYER: 4x straight full-width 2" Telespar crossbars bolted squarely ON TOP (0 notches!)
    # Open ends at X=-990 and X=-480 accept the 1-3/4" left/right workbench support arms cleanly!
    top_crossbars = [
        bd.Pos(cx, 0.0, z_top_c)
        * telespar_tube(1108.0, T_200, axis="Y", hole_pitch=25.4 if cx in (-990.0, -480.0) else 50.8)
        for cx in (BED_X_MIN + 26.0, -990.0, -480.0, BED_X_MAX - 26.0)
    ]

    bed_frame = fuse_all(low_rails + ears + top_crossbars)
    set_finish(bed_frame, "bed_telespar_subframe", _galv(), COLOR_TELESPAR_GALV)
    children.append(bed_frame)

    # Under-bed twin-ear steel actuator top clevis centered at ACT_TOP_CLOSED (-810, 0, 614)
    # Bottom of act_cross would overlap if clevis is directly under; mount clevis to front side of -810 cross
    # Wait: bottom of low_rails/act_cross is BED_LOW_Z_BOT=572! So ACT_TOP_CLOSED (-810,0,614) is INSIDE act_cross
    # unless act_cross is ABOVE or FORWARD! Let's place act_cross in TOP layer at X=-810 (Z_bot=624.0)!
    # Wait! Top crossbars at -990 and -480 don't cover -810: adding an actuator crossbar at X=-810 in TOP layer
    # (Z=624..674.8, |Y|<=304) puts top_clevis cleanly BELOW Z=624.0 centered right at ACT_TOP_CLOSED=(-810,0,614)!!
    top_act_cross = (
        bd.Pos(ACT_TOP_CLOSED[0], 0.0, z_top_c)
        * telespar_tube(608.0, T_200, axis="Y", hole_pitch=25.4)
    )
    set_finish(top_act_cross, "bed_actuator_crossbar", _galv(), COLOR_TELESPAR_GALV)
    children.append(top_act_cross)

    top_clevis = fuse_all(
        [
            bd.Pos(ACT_TOP_CLOSED[0], sy, BED_TOP_Z_BOT - 0.5)
            * bd.Box(30.0, 6.0, 19.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
            for sy in (-16.0, 16.0)
        ]
    )
    set_finish(
        top_clevis,
        "bed_actuator_top_clevis",
        materials.powder_coat(COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()),
    )
    children.append(top_clevis)

    # 3. 44"x44" 3/4" bedlined plywood flatbed deck (Z=675.4..694.45)
    deck = bd.Pos(BED_X_CENTER, 0.0, BED_DECK_Z_BOT) * bd.Box(
        BED_LEN,
        2.0 * BED_Y_HALF,
        PLYWOOD_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    set_finish(deck, "bed_plywood_deck", plastics.abs_(), COLOR_PLYWOOD_LINED)
    children.append(deck)

    # 4. Fixed front bed headache bulkhead (2" Telespar + plywood panel)
    bh_posts = [
        bd.Pos(BED_X_MAX - T_200 / 2.0, sy, 695.0 + WALL_HEIGHT / 2.0)
        * telespar_tube(WALL_HEIGHT, T_200, axis="Z", hole_pitch=50.8)
        for sy in (-534.0, 0.0, 534.0)
    ]
    bh_top = (
        bd.Pos(BED_X_MAX - T_200 / 2.0, 0.0, 695.0 + WALL_HEIGHT - T_200 / 2.0)
        * telespar_tube(1014.0, T_200, axis="Y", hole_pitch=50.8)
    )
    bh_frame = fuse_all(bh_posts + [bh_top])
    set_finish(bh_frame, "bed_front_bulkhead_frame", _galv(), COLOR_TELESPAR_GALV)
    children.append(bh_frame)

    bh_panel = bd.Pos(BED_X_MAX - T_200 - 1.0, 0.0, 695.0) * bd.Box(
        HDPE_T,
        1040.0,
        WALL_HEIGHT - T_200 - 2.0,
        align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.MIN),
    )
    set_finish(bh_panel, "bed_front_bulkhead_panel", plastics.abs_(), COLOR_PLYWOOD_LINED)
    children.append(bh_panel)

    return bd.Compound(children=children, label="dump_bed_base")


def _build_bench_arms(side, prefix):
    """Two 1-3/4\" Telespar workbench arms nested cleanly inside top-layer 2\" crossbars."""
    # Top crossbars centered at Y=0 with 25.4 pitch: +/-279.4 = +/-11*25.4, pin at +/-482.6 = +/-19*25.4!
    yc = side * 279.4  # |Y| in [50..508.8], slides +280 mm to [330..788.8]
    arms = [
        bd.Pos(cx, yc, BENCH_ARM_Z)
        * telespar_tube(458.0, T_175_SLIDE, wall=2.4, axis="Y", hole_pitch=25.4)
        for cx in (-990.0, -480.0)
    ]
    pins = [
        bd.Pos(cx, side * 482.6, BENCH_ARM_Z) * bd.Rot(0, 0, 90) * hitch_pin(length=64.0, dia=8.0)
        for cx in (-990.0, -480.0)
    ]
    arm_solid = set_finish(fuse_all(arms), f"{prefix}_arms", _galv(), COLOR_TELESPAR_GALV)
    pin_solid = set_finish(
        fuse_all(pins), f"{prefix}_pins", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC
    )
    return bd.Compound(children=[arm_solid, pin_solid], label=prefix)


@model
def bench_arms_left():
    """Left telescoping 1-3/4\" workbench support arms."""
    return _build_bench_arms(1, "bench_arms_left")


@model
def bench_arms_right():
    """Right telescoping 1-3/4\" workbench support arms."""
    return _build_bench_arms(-1, "bench_arms_right")


@model
def bench_arms_rear():
    """Rear telescoping 1-3/4\" Telespar arms nested directly inside bottom-layer 2\" rails."""
    # Bottom rails centered at BED_X_CENTER=-773.2 with 25.4 pitch; -1128.8 = -773.2 - 14*25.4
    xc = -1128.8
    arms = [
        bd.Pos(xc, sy, REAR_ARM_Z)
        * telespar_tube(380.0, T_175_SLIDE, wall=2.4, axis="X", hole_pitch=25.4)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    pins = [
        bd.Pos(-1154.2, sy, REAR_ARM_Z) * hitch_pin(length=64.0, dia=8.0)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    arm_solid = set_finish(fuse_all(arms), "bench_arms_rear_arms", _galv(), COLOR_TELESPAR_GALV)
    pin_solid = set_finish(
        fuse_all(pins), "bench_arms_rear_pins", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC
    )
    return bd.Compound(children=[arm_solid, pin_solid], label="bench_arms_rear")


def _build_side_wall(side, prefix):
    """Outward-flanged dead-flush ALU-125 wall + smooth 1/4\" HDPE inner workbench surface."""
    rot_z = -90.0 if side > 0 else 90.0
    y_wall = side * 560.0
    wall_shell = (
        bd.Pos(-808.0, y_wall, 695.0)
        * bd.Rot(0, 0, rot_z)
        * scs_bed_side_wall().shape
    )
    wall_shell.label = f"{prefix}_shell"

    y_liner = side * (560.0 - 3.175 - 0.5)
    align_y = bd.Align.MAX if side > 0 else bd.Align.MIN
    liner = bd.Pos(-808.0, y_liner, 718.0) * bd.Box(
        WALL_LEN - 28.0,
        HDPE_T,
        WALL_HEIGHT - 46.0,
        align=(bd.Align.CENTER, align_y, bd.Align.MIN),
    )
    set_finish(liner, f"{prefix}_hdpe_worktop", plastics.abs_(), COLOR_HDPE_WORKTOP)
    return bd.Compound(children=[wall_shell, liner], label=prefix)


@model
def workbench_wall_left():
    """Fold-down dead-flush left workbench bed wall."""
    return _build_side_wall(1, "workbench_wall_left")


@model
def workbench_wall_right():
    """Fold-down dead-flush right workbench bed wall."""
    return _build_side_wall(-1, "workbench_wall_right")


@model
def schenk_tailgate_asm():
    """Outward-flanged SCHENK tailgate (2\" hinge pitch) + rubber rest pads."""
    tg = bd.Pos(-1333.0, 0.0, 710.0) * scs_schenk_tailgate().shape
    tg.label = "schenk_tailgate_shell"

    stops = fuse_all(
        [
            bd.Pos(-1333.5, sy, 875.0)
            * bd.Box(73.0, 44.0, 56.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER))
            for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
        ]
    )
    set_finish(stops, "tailgate_bench_stops", plastics.tpu(), COLOR_RUBBER_SEAL)
    return bd.Compound(children=[tg, stops], label="schenk_tailgate_asm")


if __name__ == "__main__":
    dump_bed_base()
    bench_arms_left()
    bench_arms_right()
    bench_arms_rear()
    workbench_wall_left()
    workbench_wall_right()
    schenk_tailgate_asm()
