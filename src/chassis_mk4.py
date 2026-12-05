"""SCHENK Mk 4.1 3-module SendCutSend chassis assembled directly from exported STEPs + flush HRP-188 bumper."""

import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals

from lib.spec import (
    ACT_BASE_POS,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_YELLOW_ZINC,
    T_175,
    T_200,
    Y_FRAME_RAIL,
    Z_FRAME_TOP,
    Z_RAIL_BOT,
    Z_SUBFRAME_BOT,
    fuse_all,
    set_finish,
)
from lib.telespar import hitch_pin, telespar_tube
from scs_mk4_parts import (
    mk4_crossmember,
    mk4_front_bumper,
    mk4_rail_center,
    mk4_rail_end,
    mk4_splice_sleeve,
)
from scs_parts import scs_dump_hinge, scs_spring_hanger

Y_RAIL_OUT = Y_FRAME_RAIL + T_200 / 2.0  # 355.6 mm


def _charcoal_steel():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


@model
def chassis_mk4():
    """SCHENK Mk 4.1 3-module SendCutSend chassis from actual STEP geometry (0 mock polygons)."""
    children = []
    z_sub_c = Z_SUBFRAME_BOT + T_200 / 2.0

    rail_center_shape = mk4_rail_center().shape
    rail_end_shape = mk4_rail_end().shape
    sleeve_shape = mk4_splice_sleeve().shape
    cross_shape = mk4_crossmember().shape

    # Left (+Y) and Right (-Y) 3-module rails: 2x center + 4x symmetric interchangeable end rails + 4x sleeves
    for side, tag in ((1, "l"), (-1, "r")):
        rc = (
            bd.Pos(0.0, side * Y_RAIL_OUT, Z_RAIL_BOT)
            * (bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180))
            * rail_center_shape
        )
        rc.label = f"mk4_rail_center_{tag}"
        children.append(rc)

        # Front module (+X in [381.0, 1320.8])
        if side > 0:
            rf = bd.Pos(850.9, side * Y_RAIL_OUT, Z_RAIL_BOT) * rail_end_shape
            rr = bd.Pos(-850.9, side * Y_RAIL_OUT, Z_FRAME_TOP) * bd.Rot(0, 180, 0) * rail_end_shape
        else:
            rf = bd.Pos(850.9, side * Y_RAIL_OUT, Z_FRAME_TOP) * bd.Rot(180, 0, 0) * rail_end_shape
            rr = bd.Pos(-850.9, side * Y_RAIL_OUT, Z_RAIL_BOT) * bd.Rot(0, 0, 180) * rail_end_shape
        rf.label = f"mk4_rail_front_{tag}"
        rr.label = f"mk4_rail_rear_{tag}"
        children.extend([rf, rr])

        # Nested inner HRP-188 splice sleeves centered at X=+/-380.5, Z_c=435.1 (2.7 mm top/bot clearance)
        for sx, end_tag in ((-380.5, "rear"), (380.5, "front")):
            sl = (
                bd.Pos(sx, side * (Y_RAIL_OUT - 4.775 - 1.2), 395.1)
                * (bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180))
                * sleeve_shape
            )
            sl.label = f"mk4_splice_{end_tag}_{tag}"
            children.append(sl)

    # 32x Grade-8 3/8" splice bolts (16 per side)
    splice_bolts = [
        bd.Pos(sx + dx, side * (Y_RAIL_OUT + 2.8), bz)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(7.2, 5.2)
        for side in (-1, 1)
        for sx in (-380.5, 380.5)
        for dx in (-66.0, -22.0, 22.0, 66.0)
        for bz in (419.1, 451.1)
    ]
    children.append(
        set_finish(
            fuse_all(splice_bolts),
            "mk4_splice_grade8_bolts",
            materials.zinc_plated("yellow"),
            COLOR_YELLOW_ZINC,
        )
    )

    # 6x CRS-135 crossmembers nested inside rails at exact flange bolt stations (394.1..476.1)
    for idx, cx in enumerate((-1120.0, -485.0, -276.0, 276.0, 620.0, 1300.0)):
        if cx > 0:
            cm = bd.Pos(cx - 22.0, 0.0, 394.1) * bd.Rot(0, 0, 180) * cross_shape
        else:
            cm = bd.Pos(cx + 22.0, 0.0, 394.1) * cross_shape
        cm.label = f"mk4_crossmember_{idx}"
        children.append(cm)

    # Actuator double-shear HRP-188 base clevis bolted atop X=-480 crossmember (ACT_BASE_POS=(-480, 0, 485))
    clevis_ears = fuse_all(
        [
            bd.Pos(ACT_BASE_POS[0], sy, 476.5)
            * bd.Box(42.0, 6.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for sy in (-16.0, 16.0)
        ]
    )
    children.append(set_finish(clevis_ears, "actuator_base_clevis", _charcoal_steel()))

    # Rear leaf-spring hangers (under Z_RAIL_BOT=387.6 at X=-1240, -690) & raised dump hinges (X=-1240)
    r_hanger_shape = scs_spring_hanger().shape
    for idx, hx in enumerate((-1240.0, -690.0)):
        for side, tag in ((1, "l"), (-1, "r")):
            rh = bd.Pos(hx, side * Y_FRAME_RAIL, Z_RAIL_BOT - 0.5) * r_hanger_shape
            rh.label = f"rear_spring_hanger_{idx}_{tag}"
            children.append(rh)

    hinge_shape = scs_dump_hinge().shape
    for side, tag in ((1, "l"), (-1, "r")):
        dh = bd.Pos(-1240.0, side * Y_FRAME_RAIL, Z_FRAME_TOP + 0.5) * hinge_shape
        dh.label = f"dump_hinge_{tag}"
        children.append(dh)

    # Flush HRP-188 front recovery & rack-guard bumper wrapping X=1320.8 rail tips directly (0 gap!)
    front_bumper = bd.Pos(1320.8, 0.0, Z_RAIL_BOT) * mk4_front_bumper().shape
    front_bumper.label = "mk4_front_bumper"
    children.append(front_bumper)

    # Charcoal rear hitch receiver & telescoping stinger under X=-1120/-1300 rear frame
    rear_receiver = bd.Pos(-1295.0, 0.0, z_sub_c - 18.0) * telespar_tube(140.0, T_200, axis="X", hole_pitch=25.4)
    rear_stinger = bd.Pos(-1345.8, 0.0, z_sub_c - 18.0) * telespar_tube(170.0, T_175, axis="X", hole_pitch=25.4)
    rear_ball = bd.Pos(-1418.0, 0.0, z_sub_c + 8.0) * bd.Cylinder(25.4, 24.0)
    children.append(
        set_finish(fuse_all([rear_receiver, rear_stinger, rear_ball]), "telescoping_rear_hitch", _charcoal_steel())
    )
    hpin = bd.Pos(-1320.4, 0.0, z_sub_c - 18.0) * hitch_pin(length=72.0, dia=8.5)
    children.append(set_finish(hpin, "rear_hitch_pin", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC))

    return bd.Compound(children=children, label="chassis_mk4")


if __name__ == "__main__":
    chassis_mk4()
