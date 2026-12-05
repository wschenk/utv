"""SCHENK Mk 5 3-module SendCutSend chassis assembled strictly from exported STEPs + COTS hitch."""

import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals, plastics

from lib.spec_mk5 import (
    ACT_BASE_POS,
    COLOR_CHASSIS_CHARCOAL,
    COLOR_YELLOW_ZINC,
    CROSSMEMBER_XS,
    CROSS_Z_BOT,
    GAP_COAT,
    HANGER_XS_ABS,
    OUTRIGGER_XS,
    SPLICE_X_ABS,
    Y_FRAME_RAIL,
    Y_RAIL_OUT,
    Z_FRAME_TOP,
    Z_RAIL_BOT,
    fuse_all,
    set_finish,
)
from scs_mk5_parts import (
    mk5_actuator_clevis,
    mk5_crossmember,
    mk5_dump_hinge,
    mk5_front_bumper,
    mk5_outrigger_bracket,
    mk5_rail_center,
    mk5_rail_end,
    mk5_splice_sleeve,
    mk5_spring_hanger,
)


def _charcoal():
    return materials.powder_coat(
        COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
    )


@model
def chassis_mk5():
    """SCHENK Mk 5 3-module SendCutSend ladder chassis (0 ghost blocks)."""
    children = []

    rc_shape = mk5_rail_center().shape
    re_shape = mk5_rail_end().shape
    sl_shape = mk5_splice_sleeve().shape
    cm_shape = mk5_crossmember().shape
    og_shape = mk5_outrigger_bracket().shape
    hg_shape = mk5_spring_hanger().shape
    dh_shape = mk5_dump_hinge().shape
    ac_shape = mk5_actuator_clevis().shape

    # 1. Left (+Y) & Right (-Y) 3-module rails + inner splice sleeves + Grade-8 bolts
    rc_l = bd.Pos(0.0, Y_RAIL_OUT, Z_RAIL_BOT) * rc_shape
    rc_l.label = "mk5_rail_center_l"
    rc_r = bd.Pos(0.0, -Y_RAIL_OUT, Z_FRAME_TOP) * bd.Rot(180, 0, 0) * rc_shape
    rc_r.label = "mk5_rail_center_r"

    rf_l = bd.Pos(861.0, Y_RAIL_OUT, Z_RAIL_BOT) * re_shape
    rf_l.label = "mk5_rail_front_l"
    rf_r = bd.Pos(861.0, -Y_RAIL_OUT, Z_FRAME_TOP) * bd.Rot(180, 0, 0) * re_shape
    rf_r.label = "mk5_rail_front_r"

    rr_l = bd.Pos(-861.0, Y_RAIL_OUT, Z_FRAME_TOP) * bd.Rot(0, 180, 0) * re_shape
    rr_l.label = "mk5_rail_rear_l"
    rr_r = bd.Pos(-861.0, -Y_RAIL_OUT, Z_RAIL_BOT) * bd.Rot(0, 0, 180) * re_shape
    rr_r.label = "mk5_rail_rear_r"
    children.extend([rc_l, rc_r, rf_l, rf_r, rr_l, rr_r])

    for side, tag in ((1, "l"), (-1, "r")):
        for sx, end_tag in ((-SPLICE_X_ABS, "rear"), (SPLICE_X_ABS, "front")):
            sl = (
                bd.Pos(sx, side * (Y_RAIL_OUT - 4.775 - 1.2), 395.1)
                * (bd.Rot(0, 0, 0) if side > 0 else bd.Rot(0, 0, 180))
                * sl_shape
            )
            sl.label = f"mk5_splice_{end_tag}_{tag}"
            children.append(sl)

    splice_bolts = [
        bd.Pos(sx + dx, side * (Y_RAIL_OUT + 2.8), bz) * bd.Rot(90, 0, 0) * bd.Cylinder(7.2, 5.2)
        for side in (-1, 1)
        for sx in (-SPLICE_X_ABS, SPLICE_X_ABS)
        for dx in (-66.0, -22.0, 22.0, 66.0)
        for bz in (419.1, 451.1)
    ]
    children.append(
        set_finish(fuse_all(splice_bolts), "mk5_splice_grade8_bolts", materials.zinc_plated("yellow"), COLOR_YELLOW_ZINC)
    )

    # 2. 7x identical CRS-135 crossmembers (-1320, -1140, -560, -276, +276, +560, +1320)
    # Flip -560 (+X flanges) alongside +X/-1320 so -560 base actuator U-clevis clears 44-deg barrel swing!
    for idx, cx in enumerate(CROSSMEMBER_XS):
        if cx > 0 or cx in (-1320.0, -560.0):
            cm = bd.Pos(cx - 22.0, 0.0, CROSS_Z_BOT) * bd.Rot(0, 0, 180) * cm_shape
        else:
            cm = bd.Pos(cx + 22.0, 0.0, CROSS_Z_BOT) * cm_shape
        cm.label = f"mk5_crossmember_{idx}"
        children.append(cm)

    # 3. 4x bolted HRP-188 full-rail-depth 4-bolt outrigger brackets at X=-157 & X=+618 (Z=387.6..565.0, center 476.3)
    for ox, tag_x in ((OUTRIGGER_XS[0], "rear"), (OUTRIGGER_XS[1], "front")):
        og_l = bd.Pos(ox + 23.0, Y_RAIL_OUT + GAP_COAT, 476.3) * og_shape
        og_l.label = f"mk5_outrigger_{tag_x}_l"
        og_r = bd.Pos(ox - 23.0, -(Y_RAIL_OUT + GAP_COAT), 476.3) * bd.Rot(0, 0, 180) * og_shape
        og_r.label = f"mk5_outrigger_{tag_x}_r"
        children.extend([og_l, og_r])

    # 4. 8x identical HRP-188 leaf-spring hangers (front X=645,1265 & rear X=-1265,-645)
    for sx_sign, end_tag in ((-1, "rear"), (1, "front")):
        for idx, hx in enumerate(HANGER_XS_ABS):
            for sy, side_tag in ((1, "l"), (-1, "r")):
                hg = bd.Pos(sx_sign * hx, sy * Y_FRAME_RAIL, Z_RAIL_BOT - GAP_COAT) * hg_shape
                hg.label = f"spring_hanger_{end_tag}_{idx}_{side_tag}"
                children.append(hg)

    # 5. 2x HRP-188 rear dump hinges at X=-1265 (coaxial w/ rear spring hangers!)
    for sy, side_tag in ((1, "l"), (-1, "r")):
        dh = bd.Pos(-1265.0, sy * Y_FRAME_RAIL, Z_FRAME_TOP + GAP_COAT) * dh_shape
        dh.label = f"dump_hinge_{side_tag}"
        children.append(dh)

    # 6. 1-pc HRP-188 base actuator U-clevis under X=-560 crossmember (rotated 180 deg Z so pin @ -560, +11.6 mm barrel clearance!)
    ac_base = bd.Pos(ACT_BASE_POS[0] + 6.4, 0.0, CROSS_Z_BOT - GAP_COAT) * bd.Rot(180, 0, 180) * ac_shape
    ac_base.label = "actuator_base_clevis"
    children.append(ac_base)

    # 7. Flush HRP-188 front recovery bumper (X=1341) + COTS 2" bolt-on step hitch on X=-1320 crossmember
    bumper = bd.Pos(1341.0, 0.0, Z_RAIL_BOT) * mk5_front_bumper().shape
    bumper.label = "mk5_front_bumper"
    children.append(bumper)

    hitch_plate = bd.Pos(-1342.4, 0.0, 435.1) * bd.Box(8.0, 320.0, 74.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER))
    hitch_box = bd.Pos(-1425.0, 0.0, 435.1) * (
        bd.Box(74.0, 63.5, 63.5, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
        - bd.Pos(-1.0, 0.0, 0.0) * bd.Box(76.0, 51.2, 51.2, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    )
    hitch_ball = bd.Pos(-1402.0, 0.0, 467.2) * bd.Cylinder(25.4, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    hitch = set_finish(fuse_all([hitch_plate, hitch_box, hitch_ball]), "cots_rear_step_hitch", _charcoal())
    children.append(hitch)

    # Flush tail/brake LED pods bolted directly onto outboard X=-1342 crossmember web
    tail_lights = fuse_all(
        [bd.Pos(-1344.0, sy, 435.1) * bd.Box(16.0, 110.0, 46.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER)) for sy in (-250.0, 250.0)]
    )
    children.append(set_finish(tail_lights, "rear_tail_brake_lights", materials.led_lens("red")))

    return bd.Compound(children=children, label="chassis_mk5")


if __name__ == "__main__":
    chassis_mk5()
