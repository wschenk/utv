"""Perforated Telespar square tube, hitch pin, and SCHENK block letter helpers."""

import math
import build123d as bd

from lib.spec import T_HOLE, T_PITCH, T_WALL


def telespar_tube(
    length,
    size=50.8,
    wall=T_WALL,
    axis="X",
    hole_pitch=None,
    hole_d=T_HOLE,
    end_margin=25.4,
):
    """Build a straight perforated square Telespar tube centered at origin along `axis`.

    Uses standard 7/16" holes on 1" pitch (or 2" pitch on rails > 750 mm for fast builds).
    """
    inner_w = size - 2.0 * wall
    if inner_w <= 0:
        raise ValueError(f"Wall {wall} too thick for size {size}")

    # Extrude hollow cross-section once along Z, then rotate to target axis
    half_o = size / 2.0
    half_i = inner_w / 2.0
    outer_sq = bd.Rectangle(size, size)
    inner_sq = bd.Rectangle(inner_w, inner_w)
    tube = bd.extrude(outer_sq - inner_sq, length / 2.0, both=True)

    pitch = hole_pitch if hole_pitch is not None else (T_PITCH if length <= 750.0 else 2.0 * T_PITCH)
    r_hole = hole_d / 2.0
    usable = length / 2.0 - end_margin
    if usable >= 0.0 and pitch > 0.0:
        n_half = int(math.floor(usable / pitch))
        z_coords = [k * pitch for k in range(-n_half, n_half + 1)]
        cutters = []
        span = size + 6.0
        for zc in z_coords:
            cutters.append(bd.Pos(0.0, 0.0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(r_hole, span))
            cutters.append(bd.Pos(0.0, 0.0, zc) * bd.Rot(90, 0, 0) * bd.Cylinder(r_hole, span))
        if cutters:
            tube = tube - cutters

    if axis == "Z":
        return tube
    if axis == "X":
        return bd.Rot(0, 90, 0) * tube
    if axis == "Y":
        return bd.Rot(90, 0, 0) * tube
    raise ValueError(f"Unsupported axis {axis!r}")


def telespar_beam_between(p1, p2, size=50.8, wall=T_WALL, hole_pitch=50.8):
    """Build a straight perforated Telespar tube spanning 3D points p1 -> p2."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    plane = bd.Plane(origin=((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0), z_dir=(dx, dy, dz))
    return plane.location * telespar_tube(length, size=size, wall=wall, axis="Z", hole_pitch=hole_pitch)


def hitch_pin(length=72.0, dia=9.5):
    """Build a quick-release wire-lock Telespar hitch pin aligned along Y."""
    shaft = bd.Rot(90, 0, 0) * bd.Cylinder(dia / 2.0, length)
    head = bd.Pos(0.0, -length / 2.0 - 3.0, 0.0) * bd.Rot(90, 0, 0) * bd.Cylinder(dia * 0.9, 6.0)
    bail = bd.Pos(0.0, length / 2.0 - 4.0, -dia) * bd.Box(4.0, 4.0, 2.0 * dia)
    return shaft + head + bail


def schenk_letter_polygons(letter_h=130.0):
    """Return a list of 2D Polygon faces spelling 'SCHENK' centered at (0, 0) in XY.

    Every letter is a single simple closed polygon with zero enclosed loops,
    guaranteed stencil-free and DFM-clean for SendCutSend laser cutting.
    """
    s = 0.185
    w = 0.66
    specs = {
        "S": [
            (w, 1.0), (0.0, 1.0), (0.0, 0.5 - s / 2.0), (w - s, 0.5 - s / 2.0),
            (w - s, s), (0.0, s), (0.0, 0.0), (w, 0.0), (w, 0.5 + s / 2.0),
            (s, 0.5 + s / 2.0), (s, 1.0 - s), (w, 1.0 - s),
        ],
        "C": [
            (w, 1.0), (0.0, 1.0), (0.0, 0.0), (w, 0.0),
            (w, s), (s, s), (s, 1.0 - s), (w, 1.0 - s),
        ],
        "H": [
            (0.0, 1.0), (0.0, 0.0), (s, 0.0), (s, 0.5 - s / 2.0),
            (w - s, 0.5 - s / 2.0), (w - s, 0.0), (w, 0.0), (w, 1.0),
            (w - s, 1.0), (w - s, 0.5 + s / 2.0), (s, 0.5 + s / 2.0), (s, 1.0),
        ],
        "E": [
            (w, 1.0), (0.0, 1.0), (0.0, 0.0), (w, 0.0), (w, s), (s, s),
            (s, 0.5 - s / 2.0), (w * 0.80, 0.5 - s / 2.0), (w * 0.80, 0.5 + s / 2.0),
            (s, 0.5 + s / 2.0), (s, 1.0 - s), (w, 1.0 - s),
        ],
        "N": [
            (0.0, 1.0), (0.0, 0.0), (s, 0.0), (s, 0.62), (w - s, 0.0),
            (w, 0.0), (w, 1.0), (w - s, 1.0), (w - s, 0.38), (s, 1.0),
        ],
        "K": [
            (0.0, 1.0), (0.0, 0.0), (s, 0.0), (s, 0.34), (s + 0.09, 0.43),
            (w - 0.21, 0.0), (w, 0.0), (s + 0.22, 0.50), (w, 1.0),
            (w - 0.21, 1.0), (s + 0.09, 0.57), (s, 0.66), (s, 1.0),
        ],
    }

    gap = 0.22
    letters = "SCHENK"
    total_norm_w = len(letters) * w + (len(letters) - 1) * gap
    x_cursor = -total_norm_w / 2.0
    faces = []
    for ch in letters:
        pts_world = [
            ((x + x_cursor) * letter_h, (y - 0.5) * letter_h)
            for (x, y) in specs[ch]
        ]
        poly = bd.Polygon(pts_world)
        f = bd.Face(poly.wire())
        if f.normal_at().Z < 0:
            f = -f
        faces.append(f)
        x_cursor += w + gap
    return faces
