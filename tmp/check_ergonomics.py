"""Build and snapshot SCHENK Mk 4.1 with a 6'0" (1829 mm) articulated adult driver mannequin."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import plastics

from lib.spec import fuse_all, set_finish
from schenk_utv_mk4 import schenk_utv_mk4


def _limb(p1, p2, r1, r2=None):
    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(
        origin=((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0),
        z_dir=(dx, dy, dz),
    )
    if r2 is None or abs(r1 - r2) < 1e-3:
        cyl = plane.location * bd.Cylinder(r1, L)
    else:
        cyl = plane.location * bd.Cone(r1, r2, L)
    s1 = bd.Pos(*p1) * bd.Sphere(r1)
    s2 = bd.Pos(*p2) * bd.Sphere(r2 if r2 else r1)
    return fuse_all([cyl, s1, s2])


def _solve_2link(hip, ankle, L1=445.0, L2=445.0):
    dx = ankle[0] - hip[0]
    dz = ankle[2] - hip[2]
    D = min(math.hypot(dx, dz), L1 + L2 - 5.0)
    base = math.atan2(dz, dx)
    cos_a = (L1 * L1 + D * D - L2 * L2) / (2.0 * L1 * D)
    alpha = math.acos(max(-1.0, min(1.0, cos_a)))
    ang = base + alpha
    return (hip[0] + L1 * math.cos(ang), hip[1], hip[2] + L1 * math.sin(ang))


@model
def driver_mannequin_6ft():
    """6'0\" (1829 mm) adult male anthropometric mannequin seated at Y=+290 driver station."""
    # Driver H-point on Z=740 compressed bucket seat cushion (base Z=684..740, X=-43 backrest)
    hip_l = (30.0, 385.0, 765.0)
    hip_r = (30.0, 195.0, 765.0)
    hip_c = (30.0, 290.0, 765.0)

    # Ankles resting on floor with feet angled cleanly against brake (X=660) & throttle (X=684) pedals
    ankle_l = (625.0, 345.0, 560.0)
    ankle_r = (645.0, 205.0, 560.0)
    knee_l = _solve_2link(hip_l, ankle_l, 445.0, 445.0)
    knee_r = _solve_2link(hip_r, ankle_r, 445.0, 445.0)

    # Reclined torso (-11 deg matching backrest) + head/helmet
    recline = math.radians(11.0)
    sh_c = (hip_c[0] - 535.0 * math.sin(recline), 290.0, hip_c[2] + 535.0 * math.cos(recline))
    sh_l = (sh_c[0], 455.0, sh_c[2])
    sh_r = (sh_c[0], 125.0, sh_c[2])
    head_c = (sh_c[0] - 5.0, 290.0, sh_c[2] + 205.0)

    # Hands gripping steering wheel at col_p2=(400, 290, 1110), R=165
    hand_l = (400.0, 440.0, 1115.0)
    hand_r = (400.0, 140.0, 1115.0)
    elbow_l = (235.0, 465.0, 1045.0)
    elbow_r = (235.0, 115.0, 1045.0)

    parts = [
        _limb(hip_l, hip_r, 85.0),
        _limb(hip_c, sh_c, 118.0, 132.0),
        _limb(sh_l, sh_r, 70.0),
        bd.Pos(*head_c) * bd.Sphere(108.0),
        _limb(hip_l, knee_l, 74.0, 56.0),
        _limb(knee_l, ankle_l, 54.0, 40.0),
        _limb(hip_r, knee_r, 74.0, 56.0),
        _limb(knee_r, ankle_r, 54.0, 40.0),
        _limb(sh_l, elbow_l, 46.0, 38.0),
        _limb(elbow_l, hand_l, 36.0, 28.0),
        _limb(sh_r, elbow_r, 46.0, 38.0),
        _limb(elbow_r, hand_r, 36.0, 28.0),
        # Size-11 boots (heel at ~575, toe ~640 on pedals)
        bd.Pos(ankle_l[0] + 38.0, ankle_l[1], 550.0) * bd.Rot(0, -58, 0) * bd.Box(265.0, 95.0, 72.0),
        bd.Pos(ankle_r[0] + 38.0, ankle_r[1], 550.0) * bd.Rot(0, -58, 0) * bd.Box(265.0, 95.0, 72.0),
    ]
    print(f"MANNEQUIN_CHECK knee_l={knee_l}, knee_r={knee_r}, head_top_z={head_c[2] + 108.0:.1f}")
    return set_finish(fuse_all(parts), "driver_mannequin_6ft", plastics.abs_(), "#FF8C00")


@model
def mk4_with_6ft_driver():
    """Verify SCHENK Mk 4.1 Option A adult cab fit with seated 6-foot driver."""
    utv = schenk_utv_mk4()
    man = driver_mannequin_6ft()
    return bd.Compound(children=[utv.shape, man.shape], label="mk4_with_6ft_driver")


if __name__ == "__main__":
    mk4_with_6ft_driver()
