"""SCHENK Mk 4 charcoal-matched workbench dump bed components (non-destructive wrapper)."""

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
    COLOR_TELESPAR_GALV,
    HDPE_T,
    PLYWOOD_T,
    REAR_ARM_Z,
    T_200,
    WALL_HEIGHT,
    WALL_LEN,
    Y_FRAME_RAIL,
    fuse_all,
    set_finish,
)
from lib.telespar import telespar_tube
from scs_parts import scs_bed_side_wall


def _galv():
    return materials.zinc_plated("clear")


def _charcoal():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


@model
def dump_bed_base_mk4():
    """Stacked 2\" Telespar tilt subframe w/ charcoal-matched Mk 4 front headache bulkhead."""
    children = []
    z_low_c = REAR_ARM_Z
    z_top_c = BENCH_ARM_Z

    low_rails = [
        bd.Pos(BED_X_CENTER, sy, z_low_c)
        * telespar_tube(BED_LEN - 4.0, T_200, axis="X", hole_pitch=25.4)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    ears = [
        bd.Pos(-1240.0, sy, 577.0) * bd.Box(46.0, 46.0, 22.0)
        for sy in (-Y_FRAME_RAIL, Y_FRAME_RAIL)
    ]
    top_crossbars = [
        bd.Pos(cx, 0.0, z_top_c)
        * telespar_tube(1108.0, T_200, axis="Y", hole_pitch=25.4 if cx in (-990.0, -480.0) else 50.8)
        for cx in (BED_X_MIN + 26.0, -990.0, -480.0, BED_X_MAX - 26.0)
    ]
    children.append(set_finish(fuse_all(low_rails + ears + top_crossbars), "bed_telespar_subframe", _galv(), COLOR_TELESPAR_GALV))

    top_act_cross = bd.Pos(ACT_TOP_CLOSED[0], 0.0, z_top_c) * telespar_tube(
        608.0, T_200, axis="Y", hole_pitch=25.4
    )
    children.append(set_finish(top_act_cross, "bed_actuator_crossbar", _galv(), COLOR_TELESPAR_GALV))

    top_clevis = fuse_all(
        [
            bd.Pos(ACT_TOP_CLOSED[0], sy, BED_TOP_Z_BOT - 0.5)
            * bd.Box(30.0, 6.0, 19.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
            for sy in (-16.0, 16.0)
        ]
    )
    children.append(set_finish(top_clevis, "bed_actuator_top_clevis", _charcoal()))

    deck = bd.Pos(BED_X_CENTER, 0.0, BED_DECK_Z_BOT) * bd.Box(
        BED_LEN, 2.0 * BED_Y_HALF, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    children.append(set_finish(deck, "bed_plywood_deck", plastics.abs_(), COLOR_PLYWOOD_LINED))

    # Satin-charcoal matched front headache rack framing behind Mk 4.1 solid rear cab bulkhead
    bh_posts = [
        bd.Pos(BED_X_MAX - T_200 / 2.0, sy, 710.0 + WALL_HEIGHT / 2.0)
        * telespar_tube(WALL_HEIGHT, T_200, axis="Z", hole_pitch=50.8)
        for sy in (-534.0, 0.0, 534.0)
    ]
    bh_top = bd.Pos(BED_X_MAX - T_200 / 2.0, 0.0, 710.0 + WALL_HEIGHT - T_200 / 2.0) * telespar_tube(
        1014.0, T_200, axis="Y", hole_pitch=50.8
    )
    children.append(set_finish(fuse_all(bh_posts + [bh_top]), "bed_front_bulkhead_frame", _charcoal()))

    bh_panel = bd.Pos(BED_X_MAX - T_200 - 1.0, 0.0, 710.0) * bd.Box(
        HDPE_T, 1040.0, WALL_HEIGHT - T_200 - 2.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.MIN)
    )
    children.append(set_finish(bh_panel, "bed_front_bulkhead_panel", plastics.abs_(), COLOR_PLYWOOD_LINED))

    return bd.Compound(children=children, label="dump_bed_base_mk4")


def _build_side_wall_mk4(side: int, prefix: str):
    """Outward-flanged dead-flush ALU-125 wall + white HDPE worktop (2\" hinge pitch)."""
    rot_z = -90.0 if side > 0 else 90.0
    y_wall = side * 560.0
    wall_shell = bd.Pos(-800.0, y_wall, 710.0) * bd.Rot(0, 0, rot_z) * scs_bed_side_wall().shape
    wall_shell.label = f"{prefix}_shell"

    y_liner = side * (560.0 - 3.175 - 0.5)
    align_y = bd.Align.MAX if side > 0 else bd.Align.MIN
    liner = bd.Pos(-800.0, y_liner, 733.0) * bd.Box(
        WALL_LEN - 28.0, HDPE_T, WALL_HEIGHT - 46.0, align=(bd.Align.CENTER, align_y, bd.Align.MIN)
    )
    set_finish(liner, f"{prefix}_hdpe_worktop", plastics.abs_(), COLOR_HDPE_WORKTOP)

    return bd.Compound(children=[wall_shell, liner], label=prefix)


@model
def workbench_wall_left_mk4():
    """Mk 4 fold-down left workbench wall w/ exterior stiffness rib."""
    return _build_side_wall_mk4(1, "workbench_wall_left")


@model
def workbench_wall_right_mk4():
    """Mk 4 fold-down right workbench wall w/ exterior stiffness rib."""
    return _build_side_wall_mk4(-1, "workbench_wall_right")
