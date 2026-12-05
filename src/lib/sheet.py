"""Deterministic sheet-metal builders with concentric bend arcs for DFM compliance."""

import math
import build123d as bd

from lib.spec import SCS_MAX_LONG, SCS_MAX_SHORT


def _plane_from_name(name):
    if name == "XZ":
        return bd.Plane.XZ
    if name == "YZ":
        return bd.Plane.YZ
    if name == "XY":
        return bd.Plane.XY
    raise ValueError(f"Unsupported plane {name!r}")


def bent_sheet(
    centerline_pts,
    thickness,
    bend_r,
    width,
    plane="XZ",
    k_factor=0.40,
    min_flange=None,
    check_scs_limits=True,
):
    """Build a uniform-thickness bent sheet solid from an open 2D centerline polyline.

    Every corner uses exact concentric arcs (inside radius = bend_r, outside = bend_r + thickness)
    tangent to adjacent straight legs so `cad model dfm --process sheet` unfolds cleanly.
    Extrudes symmetrically `[-width/2, +width/2]` normal to `plane`.
    """
    n = len(centerline_pts)
    if n < 2:
        raise ValueError("bent_sheet requires at least 2 centerline points")

    half_t = thickness / 2.0
    r_c = bend_r + half_t

    # Segment unit directions, left normals, and raw lengths
    dirs = []
    norms = []
    seg_lens = []
    for i in range(n - 1):
        ux = centerline_pts[i + 1][0] - centerline_pts[i][0]
        uv = centerline_pts[i + 1][1] - centerline_pts[i][1]
        L = math.hypot(ux, uv)
        if L < 1e-6:
            raise ValueError(f"Zero-length segment at index {i}")
        tx, tv = ux / L, uv / L
        dirs.append((tx, tv))
        norms.append((-tv, tx))  # +90 deg CCW left normal
        seg_lens.append(L)

    # Corner geometry: tangent pullbacks & arc centers
    pullbacks = [0.0] * n
    corners = []
    total_bend_allowance = 0.0
    for i in range(1, n - 1):
        t_in = dirs[i - 1]
        t_out = dirs[i]
        dot = max(-1.0, min(1.0, t_in[0] * t_out[0] + t_in[1] * t_out[1]))
        cross = t_in[0] * t_out[1] - t_in[1] * t_out[0]
        alpha = math.acos(dot)
        if alpha < 1e-4 or abs(cross) < 1e-6:
            raise ValueError(f"Degenerate corner at index {i}")
        sign = 1.0 if cross > 0 else -1.0
        d = r_c * math.tan(alpha / 2.0)
        pullbacks[i] = d
        total_bend_allowance += alpha * (bend_r + k_factor * thickness)

        vx, vv = centerline_pts[i]
        # Tangent points on centerline
        p_in = (vx - d * t_in[0], vv - d * t_in[1])
        p_out = (vx + d * t_out[0], vv + d * t_out[1])
        # Arc center is r_c inward from p_in along (sign * left_normal)
        nx, nv = norms[i - 1]
        cx = p_in[0] + sign * r_c * nx
        cv = p_in[1] + sign * r_c * nv

        # Midpoint angle on centerline arc for ThreePointArc
        n_in_from_c = (p_in[0] - cx, p_in[1] - cv)
        n_out_from_c = (p_out[0] - cx, p_out[1] - cv)
        mx = n_in_from_c[0] + n_out_from_c[0]
        mv = n_in_from_c[1] + n_out_from_c[1]
        ml = math.hypot(mx, mv)
        if ml < 1e-6:
            raise ValueError(f"180-deg bend unsupported at index {i}")
        mx, mv = mx / ml, mv / ml

        corners.append(
            {
                "idx": i,
                "sign": sign,
                "p_in": p_in,
                "p_out": p_out,
                "center": (cx, cv),
                "mid_dir": (mx, mv),
            }
        )

    # Check straight lengths & SendCutSend flat size limits
    flat_len = total_bend_allowance
    for i in range(n - 1):
        straight = seg_lens[i] - pullbacks[i] - pullbacks[i + 1]
        if straight <= 0.1:
            raise ValueError(
                f"Segment {i} too short ({seg_lens[i]:.2f} mm) for bend pullbacks "
                f"{pullbacks[i]:.2f} + {pullbacks[i+1]:.2f}"
            )
        if min_flange is not None and (i == 0 or i == n - 2):
            # Flanges measured from outside of bend (straight + bend_r + t)
            flange_ext = straight + bend_r + thickness
            if flange_ext < min_flange - 1e-4:
                raise ValueError(
                    f"End flange {i} is {flange_ext:.2f} mm < min_flange {min_flange:.2f} mm"
                )
        flat_len += straight

    if check_scs_limits:
        big = max(flat_len, width)
        small = min(flat_len, width)
        if big > SCS_MAX_LONG + 0.1 or small > SCS_MAX_SHORT + 0.1:
            raise ValueError(
                f"Flat size {flat_len:.1f} x {width:.1f} mm exceeds SendCutSend 44x30\" "
                f"({SCS_MAX_LONG} x {SCS_MAX_SHORT} mm)"
            )

    # Helper to compute left (+half_t) and right (-half_t) offset points at a vertex or tangent
    def offset_pt(pt, nvec, side_sign):
        return (pt[0] + side_sign * half_t * nvec[0], pt[1] + side_sign * half_t * nvec[1])

    # Build left (+1) chain from start to end, and right (-1) chain from end to start
    edges = []

    def build_chain(side_sign):
        pts_chain = []
        # Start point
        cur = offset_pt(centerline_pts[0], norms[0], side_sign)
        for c in corners:
            i = c["idx"]
            # Line from cur to offset(p_in)
            p_in_off = offset_pt(c["p_in"], norms[i - 1], side_sign)
            pts_chain.append(("line", cur, p_in_off))

            # Arc from p_in_off to p_out_off around center
            p_out_off = offset_pt(c["p_out"], norms[i], side_sign)
            cx, cv = c["center"]
            # If side_sign == c["sign"] (inside of bend), radius is r_c - half_t = bend_r
            # If side_sign != c["sign"] (outside of bend), radius is r_c + half_t = bend_r + t
            arc_r = r_c - side_sign * c["sign"] * half_t
            mx, mv = c["mid_dir"]
            p_mid_off = (cx + arc_r * mx, cv + arc_r * mv)
            pts_chain.append(("arc", p_in_off, p_mid_off, p_out_off))
            cur = p_out_off
        end_pt = offset_pt(centerline_pts[-1], norms[-1], side_sign)
        pts_chain.append(("line", cur, end_pt))
        return pts_chain

    left_chain = build_chain(1.0)
    right_chain = build_chain(-1.0)

    def add_seg(seg):
        if seg[0] == "line":
            _, a, b = seg
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6:
                edges.append(bd.Edge.make_line((a[0], a[1], 0.0), (b[0], b[1], 0.0)))
        else:
            _, a, m, b = seg
            edges.append(
                bd.Edge.make_three_point_arc(
                    (a[0], a[1], 0.0), (m[0], m[1], 0.0), (b[0], b[1], 0.0)
                )
            )

    for seg in left_chain:
        add_seg(seg)
    # Cap at end: left_end -> right_end
    left_end = left_chain[-1][2]
    right_end = right_chain[-1][2]
    edges.append(bd.Edge.make_line((left_end[0], left_end[1], 0.0), (right_end[0], right_end[1], 0.0)))
    # Reverse right chain
    for seg in reversed(right_chain):
        if seg[0] == "line":
            _, a, b = seg
            add_seg(("line", b, a))
        else:
            _, a, m, b = seg
            add_seg(("arc", b, m, a))
    # Cap at start: right_start -> left_start
    right_start = right_chain[0][1]
    left_start = left_chain[0][1]
    edges.append(bd.Edge.make_line((right_start[0], right_start[1], 0.0), (left_start[0], left_start[1], 0.0)))

    wire = bd.Wire(edges)
    face_2d = bd.Face(wire)
    if face_2d.normal_at().Z < 0:
        face_2d = -face_2d
    pln = _plane_from_name(plane)
    face_3d = pln * face_2d
    solid = bd.extrude(face_3d, width / 2.0, both=True)
    return solid, flat_len


def flat_plate(outline_pts, thickness, holes=(), plane="XY", check_scs_limits=True):
    """Build a flat laser-cut sheet plate of exact thickness with optional circular holes."""
    poly = bd.Polygon(outline_pts)
    face_2d = bd.Face(poly.wire())
    if face_2d.normal_at().Z < 0:
        face_2d = -face_2d
    bb = face_2d.bounding_box()
    if check_scs_limits:
        big = max(bb.size.X, bb.size.Y)
        small = min(bb.size.X, bb.size.Y)
        if big > SCS_MAX_LONG + 0.1 or small > SCS_MAX_SHORT + 0.1:
            raise ValueError(
                f"Plate {bb.size.X:.1f} x {bb.size.Y:.1f} mm exceeds SendCutSend 44x30\""
            )
    pln = _plane_from_name(plane)
    plate = bd.extrude(pln * face_2d, thickness / 2.0, both=True)
    if holes:
        cutters = []
        for hx, hy, dia in holes:
            c = pln * bd.Pos(hx, hy, 0.0) * bd.Cylinder(dia / 2.0, thickness + 4.0)
            cutters.append(c)
        plate = plate - cutters
    return plate
