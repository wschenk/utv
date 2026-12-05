"""SCHENK Mk 5 1-Vendor All-SendCutSend Swing-Out Gate-Arm Workbench Dump Bed (ZERO Telespar, NO Rear Posts!)."""

import build123d as bd
from cad import model
from bd_materials import metals, plastics

from lib.spec_mk5 import (
    ACT_TOP_CLOSED,
    BED_CROSS_XS,
    BED_CROSS_Z_BOT,
    BED_DECK_Z_BOT,
    BED_DECK_Z_TOP,
    BED_LEN,
    BED_RAIL_Z_BOT,
    BED_RAIL_Z_TOP,
    BED_X_CENTER,
    BED_X_MAX,
    BED_X_MIN,
    BED_Y_HALF,
    COLOR_HDPE_WORKTOP,
    COLOR_PLYWOOD_LINED,
    GAP_COAT,
    GATE_ARM_Z_BOT,
    GATE_PIVOT_REAR_X,
    GATE_PIVOT_REAR_Y,
    GATE_PIVOT_SIDE_XS,
    GATE_PIVOT_SIDE_Y,
    HDPE_T,
    PLYWOOD_T,
    WALL_CENTER_X,
    WALL_HEIGHT,
    WALL_LEN,
    Y_FRAME_RAIL,
    fuse_all,
    set_finish,
)
from scs_mk5_parts import (
    mk5_actuator_clevis,
    mk5_bed_crossmember,
    mk5_bed_gate_arm,
    mk5_bed_gate_pivot,
    mk5_bed_headache_wall,
    mk5_bed_rail,
    mk5_bed_side_wall,
    mk5_schenk_tailgate,
)


@model
def dump_bed_base_mk5():
    """All-SendCutSend tilt subframe + 6 under-deck workbench gate pivots + exterior corner latches."""
    children = []
    rail_shape = mk5_bed_rail().shape
    cross_shape = mk5_bed_crossmember().shape
    clevis_shape = mk5_actuator_clevis().shape
    pivot_shape = mk5_bed_gate_pivot().shape

    # 1. Left & Right HRP-188 76 mm Bed Rails (web inside dump_hinge clevis at Y=+/-354.2, flange bolts at Y=+/-330.2)
    rail_l = bd.Pos(BED_X_CENTER, Y_FRAME_RAIL + 24.0, BED_RAIL_Z_BOT) * rail_shape
    rail_l.label = "mk5_bed_rail_l"
    rail_r = bd.Pos(BED_X_CENTER, -(Y_FRAME_RAIL + 24.0), BED_RAIL_Z_TOP) * bd.Rot(180, 0, 0) * rail_shape
    rail_r.label = "mk5_bed_rail_r"
    children.extend([rail_l, rail_r])

    # 2. 4x CRS-135 Bed Crossmembers atop bed rails (X=-1235, -930, -560, -268)
    for idx, cx in enumerate(BED_CROSS_XS):
        cm = bd.Pos(cx + 22.0, 0.0, BED_CROSS_Z_BOT) * cross_shape
        cm.label = f"mk5_bed_crossmember_{idx}"
        children.append(cm)

    # 3. 1-pc Top Actuator U-Clevis bolted under X=-930 bed crossmember
    ac_top = bd.Pos(ACT_TOP_CLOSED[0] - 6.4, 0.0, BED_CROSS_Z_BOT - GAP_COAT) * bd.Rot(180, 0, 0) * clevis_shape
    ac_top.label = "bed_actuator_clevis"
    children.append(ac_top)

    # 4. 43.86" x 43.86" 3/4" Marine Plywood Flatbed Deck (Z=663.8..682.85)
    deck = bd.Pos(BED_X_CENTER, 0.0, BED_DECK_Z_BOT) * bd.Box(
        BED_LEN, 2.0 * BED_Y_HALF, PLYWOOD_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    children.append(set_finish(deck, "bed_plywood_deck", plastics.abs_(), COLOR_PLYWOOD_LINED))

    # 5. Bolted ALU-125 Charcoal Front Bed Headache Wall (X=-242, Z=683..1023)
    hw = bd.Pos(BED_X_MAX - 3.175, 0.0, BED_DECK_Z_TOP + GAP_COAT) * mk5_bed_headache_wall().shape
    hw.label = "mk5_bed_headache_wall"
    children.append(hw)

    # 6. 6x CRS-135 Under-Deck Swing-Out Gate Pivot Brackets + 3/8" Stainless Pivot Pins (flush under deck!)
    pivot_specs = [
        ("mk5_bed_gate_pivot_fl", GATE_PIVOT_SIDE_XS[0], GATE_PIVOT_SIDE_Y - 33.0, -90.0),
        ("mk5_bed_gate_pivot_rl", GATE_PIVOT_SIDE_XS[1], GATE_PIVOT_SIDE_Y - 33.0, -90.0),
        ("mk5_bed_gate_pivot_fr", GATE_PIVOT_SIDE_XS[0], -GATE_PIVOT_SIDE_Y + 33.0, 90.0),
        ("mk5_bed_gate_pivot_rr", GATE_PIVOT_SIDE_XS[1], -GATE_PIVOT_SIDE_Y + 33.0, 90.0),
        ("mk5_bed_gate_pivot_rear_l", GATE_PIVOT_REAR_X + 33.0, GATE_PIVOT_REAR_Y, 0.0),
        ("mk5_bed_gate_pivot_rear_r", GATE_PIVOT_REAR_X + 33.0, -GATE_PIVOT_REAR_Y, 0.0),
    ]
    pins = []
    for label, bx, by, rz in pivot_specs:
        piv = bd.Pos(bx, by, BED_DECK_Z_BOT - GAP_COAT - 46.8) * bd.Rot(0, 0, rz) * pivot_shape
        piv.label = label
        children.append(piv)
    for px in GATE_PIVOT_SIDE_XS:
        for side in (-1, 1):
            pins.append(bd.Pos(px, side * GATE_PIVOT_SIDE_Y, 638.0) * bd.Cylinder(4.76, 50.0))
    for side in (-1, 1):
        pins.append(bd.Pos(GATE_PIVOT_REAR_X, side * GATE_PIVOT_REAR_Y, 638.0) * bd.Cylinder(4.76, 50.0))
    children.append(set_finish(fuse_all(pins), "bed_gate_pivot_pins", metals.stainless()))

    # 7. Front corner stainless spring draw latches mounted flush to headache wall outer edges
    latches = [
        bd.Pos(-245.5, side * 560.5, 850.0) * bd.Box(22.0, 5.0, 48.0)
        for side in (-1, 1)
    ]
    children.append(set_finish(fuse_all(latches), "bed_front_draw_latches", metals.stainless()))

    return bd.Compound(children=children, label="dump_bed_base_mk5")


def _build_side_wall_mk5(side: int, prefix: str):
    """Outward-flanged ALU-125 closed-corner workbench wall + 1/4\" white HDPE inner worktop."""
    rot_z = -90.0 if side > 0 else 90.0
    y_wall = side * (BED_Y_HALF + GAP_COAT)
    wall_shell = bd.Pos(WALL_CENTER_X, y_wall, BED_DECK_Z_TOP + 0.5) * bd.Rot(0, 0, rot_z) * mk5_bed_side_wall().shape
    wall_shell.label = f"{prefix}_shell"

    y_liner = side * (BED_Y_HALF + GAP_COAT - 3.175 - 0.5)
    align_y = bd.Align.MAX if side > 0 else bd.Align.MIN
    liner = bd.Pos(WALL_CENTER_X, y_liner, BED_DECK_Z_TOP + 23.5) * bd.Box(
        WALL_LEN - 28.0, HDPE_T, WALL_HEIGHT - 46.0, align=(bd.Align.CENTER, align_y, bd.Align.MIN)
    )
    set_finish(liner, f"{prefix}_hdpe_worktop", plastics.abs_(), COLOR_HDPE_WORKTOP)
    rear_latch = bd.Pos(-1336.0, side * (BED_Y_HALF + GAP_COAT + 3.0), 850.0) * bd.Box(22.0, 5.0, 48.0)
    set_finish(rear_latch, f"{prefix}_rear_latch", metals.stainless())
    return bd.Compound(children=[wall_shell, liner, rear_latch], label=prefix)


@model
def workbench_wall_left_mk5():
    """Fold-down gate-arm-supported left workbench wall."""
    return _build_side_wall_mk5(1, "workbench_wall_left")


@model
def workbench_wall_right_mk5():
    """Fold-down gate-arm-supported right workbench wall."""
    return _build_side_wall_mk5(-1, "workbench_wall_right")


@model
def schenk_tailgate_mk5():
    """Fold-down closed-corner SCHENK tailgate (supported underneath by swing-out rear gate arms)."""
    tg = bd.Pos(BED_X_MIN, 0.0, BED_DECK_Z_TOP + 0.5) * mk5_schenk_tailgate().shape
    tg.label = "schenk_tailgate_shell"
    return bd.Compound(children=[tg], label="schenk_tailgate_mk5")


def _build_gate_arm(px: float, py: float, rz_stowed: float, label: str):
    arm = bd.Pos(px, py, GATE_ARM_Z_BOT) * bd.Rot(0, 0, rz_stowed) * bd.Pos(84.5, 18.5, 0.0) * mk5_bed_gate_arm().shape
    arm.label = label
    return arm


@model
def workbench_arm_fl_mk5():
    """Front-left under-deck swing-out workbench support gate arm."""
    return _build_gate_arm(GATE_PIVOT_SIDE_XS[0], GATE_PIVOT_SIDE_Y, 180.0, "workbench_arm_fl")


@model
def workbench_arm_rl_mk5():
    """Rear-left under-deck swing-out workbench support gate arm."""
    return _build_gate_arm(GATE_PIVOT_SIDE_XS[1], GATE_PIVOT_SIDE_Y, 0.0, "workbench_arm_rl")


@model
def workbench_arm_fr_mk5():
    """Front-right under-deck swing-out workbench support gate arm."""
    return _build_gate_arm(GATE_PIVOT_SIDE_XS[0], -GATE_PIVOT_SIDE_Y, 180.0, "workbench_arm_fr")


@model
def workbench_arm_rr_mk5():
    """Rear-right under-deck swing-out workbench support gate arm."""
    return _build_gate_arm(GATE_PIVOT_SIDE_XS[1], -GATE_PIVOT_SIDE_Y, 0.0, "workbench_arm_rr")


@model
def workbench_arm_rear_l_mk5():
    """Rear-tailgate left under-deck swing-out workbench support gate arm."""
    return _build_gate_arm(GATE_PIVOT_REAR_X, GATE_PIVOT_REAR_Y, -90.0, "workbench_arm_rear_l")


@model
def workbench_arm_rear_r_mk5():
    """Rear-tailgate right under-deck swing-out workbench support gate arm."""
    return _build_gate_arm(GATE_PIVOT_REAR_X, -GATE_PIVOT_REAR_Y, 90.0, "workbench_arm_rear_r")


if __name__ == "__main__":
    dump_bed_base_mk5()
    workbench_wall_left_mk5()
    workbench_wall_right_mk5()
    schenk_tailgate_mk5()
    workbench_arm_fl_mk5()
    workbench_arm_rl_mk5()
    workbench_arm_fr_mk5()
    workbench_arm_rr_mk5()
    workbench_arm_rear_l_mk5()
    workbench_arm_rear_r_mk5()
