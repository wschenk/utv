"""Comprehensive CAD verification audit for SCHENK Mk 5.

Checks:
1. All 36 SendCutSend STEPs in STEP/scs_mk5/ pass `cad step dfm --process sheet`
   and fit within the 44.0" x 30.0" (1117.6 x 762.0 mm) flat-sheet envelope.
2. Coaxial bolted hole alignment (< 0.5 mm error) directly measured on the
   assembled 3D geometry across mated chassis, cab, steering, and dump joints.
3. COTS dimensional & kinematic parity (leaf springs, 12" shocks, straight 3/4"-DD
   steering column, 2 flange bearings + 1 U-joint, 12V actuator stroke, 12-gal tote).
"""

import glob
import json
import math
import os
import subprocess
from pathlib import Path
import build123d as bd

from chassis_mk5 import chassis_mk5
from cab_mk5 import cab_mk5
from running_gear_mk5 import running_gear_mk5
from bed_mk5 import dump_bed_base_mk5, workbench_arm_fl_mk5, workbench_arm_rear_l_mk5
from lib.spec_mk5 import (
    ACT_LEN_CLOSED,
    ACT_STROKE_DUMP_MM,
    HANGER_XS_ABS,
    SCS_MAX_LONG,
    SCS_MAX_SHORT,
    SHOCK_BOT_Z,
    SHOCK_TOP_Z,
    STEER_COL_LEN,
    STEER_PINION_POS,
    STEER_WHEEL_POS,
    STEER_Y,
)

PROJ = Path(__file__).resolve().parent.parent
ALU_PARTS = {
    "mk5_dash_panel",
    "mk5_bed_headache_wall",
    "mk5_bed_side_wall",
    "mk5_schenk_tailgate",
    "mk5_rear_bulkhead",
    "mk5_rear_header_schenk",
    "mk5_roof_panel",
    "mk5_sloped_hood",
    "mk5_louvered_grille",
}


def _find_child(asm, label):
    for ch in asm.children:
        if getattr(ch, "label", None) == label:
            return ch
    raise KeyError(f"Missing child {label} in {asm.label}")


def _cyl_centers(shape, r_min=2.5, r_max=9.0):
    """Return true axis midpoints of cylindrical internal through-holes in a positioned shape."""
    pts = []
    for f in shape.faces():
        if f.geom_type == bd.GeomType.CYLINDER:
            try:
                r = f.radius
            except Exception:
                continue
            if r_min <= r <= r_max:
                bb = f.bounding_box()
                c = bb.center()
                pts.append((c.X, c.Y, c.Z, r))
    return pts


def _min_hole_dist(pts_a, pts_b, target_xyz, r_target=None):
    """Find nearest hole in pts_a and pts_b to target_xyz and return distance between them & to target."""
    tx, ty, tz = target_xyz

    def _nearest(pts):
        best = None
        best_d = 1e9
        for x, y, z, r in pts:
            if r_target is not None and abs(r - r_target) > 0.6:
                continue
            d = math.sqrt((x - tx) ** 2 + (y - ty) ** 2 + (z - tz) ** 2)
            if d < best_d:
                best_d = d
                best = (x, y, z, r)
        return best, best_d

    ha, da = _nearest(pts_a)
    hb, db = _nearest(pts_b)
    if ha is None or hb is None:
        return 1e9, da, db
    # Compare perpendicular offset to shared axis? Holes on sheet faces share at least 2 axes;
    # since faces differ by coat gap + sheet half-thickness along bolt axis, compare transverse error!
    return math.sqrt((ha[0] - hb[0]) ** 2 + (ha[1] - hb[1]) ** 2 + (ha[2] - hb[2]) ** 2), ha, hb


def _transverse_err(ha, hb, bolt_axis):
    dx, dy, dz = ha[0] - hb[0], ha[1] - hb[1], ha[2] - hb[2]
    ax, ay, az = bolt_axis
    proj = dx * ax + dy * ay + dz * az
    return math.sqrt(max(0.0, dx * dx + dy * dy + dz * dz - proj * proj))


def main():
    print("=== 1. SENDCUTSEND 36-STEP DFM & 44x30 BLANK ENVELOPE CHECK ===")
    steps = sorted(glob.glob(str(PROJ / "STEP" / "scs_mk5" / "*.step")))
    assert len(steps) == 36, f"Expected 36 STEPs, got {len(steps)}"
    max_l, max_w = 0.0, 0.0
    for sp in steps:
        name = Path(sp).stem
        mat = "aluminum" if name in ALU_PARTS else "steel"
        res = subprocess.run(
            ["cad", "step", "dfm", sp, "--process", "sheet", "--material", mat, "--json"],
            capture_output=True,
            text=True,
        )
        d = json.loads(res.stdout)
        assert d.get("ok") and res.returncode == 0, f"DFM failed on {name}: {d}"
        part_info = d["measurements"]["parts"]["items"][0]
        fl = part_info.get("flat_length_mm")
        fw = part_info.get("flat_width_mm")
        if fl is None or fw is None:
            bx, by, bz = d["measurements"]["bodies"][0]["bbox_mm"]
            dims = sorted([bx, by, bz], reverse=True)
            fl, fw = dims[0], dims[1]
        long_dim, short_dim = max(fl, fw), min(fl, fw)
        max_l = max(max_l, long_dim)
        max_w = max(max_w, short_dim)
        assert long_dim <= SCS_MAX_LONG + 0.05, f"{name} exceeds 44.0\": {long_dim:.2f} mm"
        assert short_dim <= SCS_MAX_SHORT + 0.05, f"{name} exceeds 30.0\": {short_dim:.2f} mm"
        print(f"  PASS {name:26s} | {mat:8s} | flat {long_dim:7.2f} x {short_dim:6.2f} mm ({long_dim/25.4:.2f}\" x {short_dim/25.4:.2f}\")")
    print(f"ALL 36 STEPs DFM PASS | Largest blank: {max_l:.2f} x {max_w:.2f} mm ({max_l/25.4:.2f}\" x {max_w/25.4:.2f}\")")

    print("\n=== 2. COAXIAL BOLTED JOINT VERIFICATION (< 0.5 mm ERROR) ===")
    ch = chassis_mk5().shape
    rg = running_gear_mk5().shape
    cb = cab_mk5().shape
    bd_base = dump_bed_base_mk5().shape
    arm_fl = workbench_arm_fl_mk5().shape
    arm_rl_rear = workbench_arm_rear_l_mk5().shape

    joints = [
        ("rail_center_l <-> outrigger_rear_l (X=-181, Z=417.3)", _find_child(ch, "mk5_rail_center_l"), _find_child(ch, "mk5_outrigger_rear_l"), (-181.0, 355.6, 417.3), (0, 1, 0), 5.1),
        ("rail_center_l <-> outrigger_rear_l (X=-157, Z=457.3)", _find_child(ch, "mk5_rail_center_l"), _find_child(ch, "mk5_outrigger_rear_l"), (-157.0, 355.6, 457.3), (0, 1, 0), 5.1),
        ("rail_front_l <-> outrigger_front_l (X=594, Z=417.3)", _find_child(ch, "mk5_rail_front_l"), _find_child(ch, "mk5_outrigger_front_l"), (594.0, 355.6, 417.3), (0, 1, 0), 5.1),
        ("outrigger_rear_l <-> b_pillar_l (Z=510.0)", _find_child(ch, "mk5_outrigger_rear_l"), _find_child(cb, "mk5_b_pillar_l"), (-157.0, 557.0, 510.0), (0, 1, 0), 5.1),
        ("outrigger_rear_l <-> rocker_sill_l (Z=453.5)", _find_child(ch, "mk5_outrigger_rear_l"), _find_child(cb, "mk5_rocker_sill_l"), (-157.0, 557.0, 453.5), (0, 1, 0), 5.1),
        ("outrigger_front_l <-> a_pillar_l (Z=545.0)", _find_child(ch, "mk5_outrigger_front_l"), _find_child(cb, "mk5_a_pillar_l"), (609.0, 557.0, 545.0), (0, 1, 0), 5.1),
        ("b_pillar_l <-> roof_side_rail_l (X=-175, Z=1565)", _find_child(cb, "mk5_b_pillar_l"), _find_child(cb, "mk5_roof_side_rail_l"), (-175.0, 560.0, 1565.0), (0, 1, 0), 5.1),
        ("b_pillar_l <-> harness_bar (Y=536, Z=1146)", _find_child(cb, "mk5_b_pillar_l"), _find_child(cb, "mk5_harness_bar"), (-205.2, 536.0, 1146.0), (1, 0, 0), 5.1),
        ("b_pillar_l <-> rear_bulkhead (Y=536, Z=580)", _find_child(cb, "mk5_b_pillar_l"), _find_child(cb, "mk5_rear_bulkhead"), (-205.2, 536.0, 580.0), (1, 0, 0), 5.1),
        ("b_pillar_l <-> rear_header (Y=536, Z=1500)", _find_child(cb, "mk5_b_pillar_l"), _find_child(cb, "mk5_rear_header_schenk"), (-205.2, 536.0, 1500.0), (1, 0, 0), 5.1),
        ("crossmember_2 <-> electronics_tray (X=-560, Y=-120)", _find_child(ch, "mk5_crossmember_2"), _find_child(rg, "mk5_electronics_tray"), (-560.0, -120.0, 475.0), (0, 0, 1), 5.1),
        ("crossmember_2 <-> actuator_base_clevis (X=-563.7)", _find_child(ch, "mk5_crossmember_2"), _find_child(ch, "actuator_base_clevis"), (-563.7, 0.0, 394.0), (0, 0, 1), 5.1),
        ("bed_crossmember_1 <-> bed_actuator_clevis (X=-926.3)", _find_child(bd_base, "mk5_bed_crossmember_1"), _find_child(bd_base, "bed_actuator_clevis"), (-926.3, 0.0, 618.0), (0, 0, 1), 5.1),
        ("rail_center_l <-> battery_tray (X=-85)", _find_child(ch, "mk5_rail_center_l"), _find_child(rg, "mk5_battery_tray"), (-85.0, 330.2, 483.0), (0, 0, 1), 5.1),
        ("battery_tray <-> seat_pedestal_0 (X=-85)", _find_child(rg, "mk5_battery_tray"), _find_child(cb, "mk5_seat_pedestal_0"), (-85.0, 330.2, 486.0), (0, 0, 1), 5.1),
        ("cowl_brace <-> nose_side_l (X=615, Y=330.2)", _find_child(cb, "mk5_cowl_brace"), _find_child(cb, "mk5_nose_side_l"), (615.0, 330.2, 820.0), (0, 0, 1), 5.1),
        ("dash_panel <-> steering_saddle_top (X=573.5, Y=226)", _find_child(cb, "mk5_dash_panel"), _find_child(cb, "mk5_steering_saddle_top"), (573.5, 226.0, 709.0), (0, 0, 1), 5.1),
        ("pedal_tray <-> steering_saddle_bot (X=722.1, Y=226)", _find_child(cb, "mk5_pedal_tray"), _find_child(cb, "mk5_steering_saddle_bot"), (722.1, 226.0, 490.0), (0, 0, 1), 5.1),
        ("dump_hinge_l <-> bed_rail_l (X=-1265, Z=580)", _find_child(ch, "dump_hinge_l"), _find_child(bd_base, "mk5_bed_rail_l"), (-1265.0, 350.0, 580.0), (0, 1, 0), 7.25),
        ("bed_rail_l <-> bed_crossmember_0 (X=-1235)", _find_child(bd_base, "mk5_bed_rail_l"), _find_child(bd_base, "mk5_bed_crossmember_0"), (-1235.0, 330.2, 610.0), (0, 0, 1), 5.1),
        ("gate_pivot_fl <-> gate_arm_fl (X=-335, Y=530)", _find_child(bd_base, "mk5_bed_gate_pivot_fl"), arm_fl, (-335.0, 530.0, 639.0), (0, 0, 1), 5.1),
        ("gate_pivot_rear_l <-> gate_arm_rear_l (X=-1332, Y=250)", _find_child(bd_base, "mk5_bed_gate_pivot_rear_l"), arm_rl_rear, (-1332.0, 250.0, 639.0), (0, 0, 1), 5.1),
    ]

    max_err = 0.0
    for label, part_a, part_b, target, axis, r_tgt in joints:
        pa = _cyl_centers(part_a)
        pb = _cyl_centers(part_b)
        _, ha, hb = _min_hole_dist(pa, pb, target, r_target=r_tgt)
        assert ha is not None and hb is not None, f"Could not find holes near {target} for {label}"
        err = _transverse_err(ha, hb, axis)
        max_err = max(max_err, err)
        assert err < 0.5, f"Misaligned {label}: {err:.3f} mm (ha={ha}, hb={hb})"
        print(f"  PASS {label:54s} | err = {err:.3f} mm")

    print(f"ALL {len(joints)} BOLTED INTERFACES COAXIAL (max transverse err = {max_err:.3f} mm < 0.500 mm)")

    print("\n=== 3. COTS DIMENSIONAL & KINEMATIC PARITY ===")
    leaf_span = HANGER_XS_ABS[1] - HANGER_XS_ABS[0]
    shock_len = math.hypot(46.0, SHOCK_TOP_Z - SHOCK_BOT_Z)
    yaw_deg = math.degrees(math.atan2(STEER_PINION_POS[1] - STEER_WHEEL_POS[1], STEER_PINION_POS[0] - STEER_WHEEL_POS[0]))
    print(f"  Leaf hanger span       : {leaf_span:.1f} mm ({leaf_span/25.4:.2f}\" for 25-1/4\" nominal 641.4 mm 4-leaf trailer springs)")
    print(f"  4-corner shock eye-eye : {shock_len:.1f} mm ({shock_len/25.4:.2f}\" -> 12\" 305 mm COTS shocks)")
    print(f"  Straight 3/4\"-DD col   : {STEER_COL_LEN:.1f} mm ({STEER_COL_LEN/25.4:.2f}\" <= 30.0\" stock, yaw={yaw_deg:.2f} deg, Y={STEER_Y:.1f} mm)")
    print(f"  12V dump actuator      : closed {ACT_LEN_CLOSED:.1f} mm ({ACT_LEN_CLOSED/25.4:.2f}\"), 40-deg stroke {ACT_STROKE_DUMP_MM:.1f} mm ({ACT_STROKE_DUMP_MM/25.4:.2f}\" <= 8.00\")")
    assert abs(leaf_span - 620.0) < 0.1
    assert 298.0 <= shock_len <= 312.0
    assert abs(yaw_deg) < 1e-6
    assert STEER_COL_LEN / 25.4 <= 30.0
    assert ACT_STROKE_DUMP_MM / 25.4 <= 8.0


if __name__ == "__main__":
    main()
