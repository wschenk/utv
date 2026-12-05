"""22x10-10 off-road utility tire on a 10-inch 4x4" lug pattern rim."""

import math
import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals, plastics

from lib.spec import (
    COLOR_RIM_ALLOY,
    COLOR_TIRE_RUBBER,
    RIM_BARREL_IR,
    RIM_R,
    TIRE_OD,
    TIRE_R,
    TIRE_WIDTH,
    fuse_all,
    set_finish,
)


@model
def wheel():
    """Build one 22x10-10 wheel/tire centered at origin with spin axis Y and outer face +Y."""
    half_w = TIRE_WIDTH / 2.0        # 127.0 mm (10" wide)
    carcass_r = TIRE_R - 14.0        # 265.4 mm (lugs reach 279.4 mm -> 22" OD)
    rim_half_w = 100.0

    # 1. Revolved tire carcass stepping cleanly over rim outer lip
    profile_pts = [
        (RIM_R + 0.5, -rim_half_w),
        (RIM_R + 36.0, -half_w),
        (carcass_r - 16.0, -half_w + 6.0),
        (carcass_r, -half_w + 20.0),
        (carcass_r, half_w - 20.0),
        (carcass_r - 16.0, half_w - 6.0),
        (RIM_R + 36.0, half_w),
        (RIM_R + 4.5, rim_half_w),
        (RIM_R + 4.5, 86.5),
        (RIM_R + 0.5, 86.5),
    ]
    tire_face = bd.Plane.XY * bd.Polygon(profile_pts)
    carcass = bd.revolve(tire_face, axis=bd.Axis.Y, revolution_arc=360.0)

    # 2. Staggered off-road tread lugs (22 pairs = 44 lugs)
    n_lugs = 22
    lugs = []
    lug_h = TIRE_R - (carcass_r - 4.0)
    lug_r_center = (carcass_r - 4.0 + TIRE_R) / 2.0
    for i in range(n_lugs):
        ang_l = (360.0 / n_lugs) * i
        lug_l = (
            bd.Rot(0, ang_l, 0)
            * bd.Pos(0.0, 56.0, lug_r_center)
            * bd.Rot(0, 0, 14.0)
            * bd.Box(30.0, 94.0, lug_h)
        )
        lugs.append(lug_l)

        ang_r = ang_l + (180.0 / n_lugs)
        lug_r = (
            bd.Rot(0, ang_r, 0)
            * bd.Pos(0.0, -56.0, lug_r_center)
            * bd.Rot(0, 0, -14.0)
            * bd.Box(30.0, 94.0, lug_h)
        )
        lugs.append(lug_r)

    tire = carcass + lugs
    set_finish(tire, "tire", plastics.rubber(), COLOR_TIRE_RUBBER)

    # 3. 10-inch steel/alloy rim with open inner cavity (Y in [-100, +20]) for drum/disc brake
    barrel = bd.Rot(90, 0, 0) * (
        bd.Cylinder(
            RIM_R,
            2.0 * rim_half_w,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        - bd.Cylinder(
            RIM_BARREL_IR,
            2.0 * rim_half_w + 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
    )
    outer_lip = bd.Pos(0.0, rim_half_w - 6.0, 0.0) * bd.Rot(90, 0, 0) * (
        bd.Cylinder(
            RIM_R + 4.0,
            13.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        - bd.Cylinder(
            RIM_BARREL_IR - 4.0,
            17.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
    )
    hub_pad = bd.Pos(0.0, 47.0, 0.0) * bd.Rot(90, 0, 0) * bd.Cylinder(
        60.0, 54.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    rim_parts = [barrel, outer_lip, hub_pad]
    for k in range(5):
        ang = k * 72.0
        spoke = (
            bd.Rot(0, ang, 0)
            * bd.Pos(0.0, 62.0, 82.0)
            * bd.Box(24.0, 22.0, 74.0)
        )
        rim_parts.append(spoke)

    rim = fuse_all(rim_parts)
    set_finish(rim, "rim", metals.aluminum(), COLOR_RIM_ALLOY)

    # 4. Center cap & 4x4" bolt-pattern zinc-plated lug nuts (Y >= 74.5, clear of hub_pad Y<=74)
    cap = bd.Pos(0.0, 82.5, 0.0) * bd.Rot(90, 0, 0) * bd.Cylinder(
        24.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    hardware = [cap]
    for k in range(4):
        rad = math.radians(45.0 + k * 90.0)
        lx = 50.8 * math.cos(rad)  # 4x4" bolt circle (R = 2.0" = 50.8 mm)
        lz = 50.8 * math.sin(rad)
        nut = bd.Pos(lx, 81.5, lz) * bd.Rot(90, 0, 0) * bd.Cylinder(
            9.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        hardware.append(nut)
    lug_nuts = fuse_all(hardware)
    set_finish(lug_nuts, "lug_nuts", materials.zinc_plated("clear"))

    asm = bd.Compound(children=[tire, rim, lug_nuts], label="wheel")
    bb = asm.bounding_box()
    assert abs(bb.size.Z - TIRE_OD) < 2.0, f"Unexpected tire OD {bb.size.Z}"
    return asm


if __name__ == "__main__":
    wheel()
