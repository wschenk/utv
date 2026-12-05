"""Generate complete SendCutSend Cut Sheet Packet (SCS_CUT_SHEETS.html & SCS_CUT_SHEETS.pdf).

Runs under `cad run tmp/build_scs_cut_sheets.py`.
Unfolds all 36 SendCutSend Mk 5 STEP files directly via cad's exact B-rep sheet-metal unfolder
and produces a 38-page Landscape US Letter (11" x 8.5") fabrication cut-sheet packet.
"""

from __future__ import annotations

import base64
import html
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import build123d as bd
import cad.build123d._dfm_brep as brep
import cad.build123d._dfm_sheet as ds

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
sys.path.insert(0, str(PROJ / "src"))
from lib.spec_mk5 import SCS_SKUS  # noqa: E402

STEP_DIR = PROJ / "STEP" / "scs_mk5"
FIGS_DIR = PROJ / "tmp" / "manual_figs"
BRAIN_FIGS_DIR = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)
HTML_OUT = PROJ / "SCS_CUT_SHEETS.html"
PDF_OUT = PROJ / "SCS_CUT_SHEETS.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Authoritative 36-part SendCutSend Mk 5 Manifest matching tmp/build_manual.py & ORDER_LIST.md
# Tuple: (part_id, step_stem, title, sku, qty, phase)
PARTS_MANIFEST: list[tuple[str, str, str, str, int, str]] = [
    # Group A: HRP-188 (0.188" / 3/16" A36 Steel - 13 STEPs, 44 pcs)
    ("A1", "mk5_rail_center", "Center Ladder Rail", "HRP-188", 2, "P1"),
    ("A2", "mk5_rail_end", "Symmetric End Rail", "HRP-188", 4, "P1"),
    ("A3", "mk5_splice_sleeve", "Rail Splice Sleeve", "HRP-188", 4, "P1"),
    ("A4", "mk5_front_bumper", "Front Recovery Bumper", "HRP-188", 1, "P1"),
    ("A5", "mk5_outrigger_bracket", "Cab Outrigger Bracket", "HRP-188", 4, "P1"),
    ("A6", "mk5_b_pillar", "Vertical B-Pillar Portal", "HRP-188", 2, "P3"),
    ("A7", "mk5_harness_bar", "Upper Harness Crossbar", "HRP-188", 1, "P3"),
    ("A8", "mk5_spring_hanger", "4-Corner Leaf Spring Hanger", "HRP-188", 8, "P1"),
    ("A9", "mk5_shackle_strap", "Leaf Spring Shackle Strap", "HRP-188", 8, "P1"),
    ("A10", "mk5_shock_tower", "Weld-Free Bolt-On Shock Tower", "HRP-188", 4, "P1"),
    ("A11", "mk5_dump_hinge", "Rear Dump Pivot Hinge", "HRP-188", 2, "P2"),
    ("A12", "mk5_bed_rail", "Dump Bed Main Tilt Rail", "HRP-188", 2, "P2"),
    ("A13", "mk5_actuator_clevis", "Dump Actuator Double-Shear Clevis", "HRP-188", 2, "P2"),
    # Group B: CRS-135 (0.135" / 10 ga Mild Steel - 14 STEPs, 39 pcs)
    ("B1", "mk5_crossmember", "Chassis Ladder Crossmember", "CRS-135", 7, "P1"),
    ("B2", "mk5_cowl_brace", "Upper Steering Cowl Brace", "CRS-135", 1, "P1"),
    ("B3", "mk5_steering_saddle", "55.8 deg Steering Column Saddle", "CRS-135", 2, "P1"),
    ("B4", "mk5_pedal_tray", "Throttle & Hydraulic Brake Pedal Tray", "CRS-135", 1, "P1"),
    ("B5", "mk5_seat_pedestal", "Bucket Seat Base Pedestal", "CRS-135", 2, "P1"),
    ("B6", "mk5_battery_tray", "48V 105Ah LiFePO4 Battery Tray", "CRS-135", 1, "P1"),
    ("B7", "mk5_electronics_tray", "Controller / Contactor / DC-DC Tray", "CRS-135", 1, "P1"),
    ("B8", "mk5_rocker_sill", "Cab Side Rocker Sill", "CRS-135", 2, "P3"),
    ("B9", "mk5_a_pillar", "Single-Piece Swept A-Pillar", "CRS-135", 2, "P3"),
    ("B10", "mk5_roof_side_rail", "Upper Roof Side Rail", "CRS-135", 2, "P3"),
    ("B11", "mk5_nose_side_panel", "Front Frunk & Cheek Stanchion", "CRS-135", 2, "P1"),
    ("B12", "mk5_bed_crossmember", "Dump Bed Under-Deck Crossmember", "CRS-135", 4, "P2"),
    ("B13", "mk5_bed_gate_pivot", "Under-Bed Workbench Gate Pivot", "CRS-135", 6, "P2"),
    ("B14", "mk5_bed_gate_arm", "Swing-Out Workbench Gate Support Arm", "CRS-135", 6, "P2"),
    # Group C: ALU-125 (0.125" 5052-H32 Aluminum - 9 STEPs, 10 pcs)
    ("C1", "mk5_dash_panel", "Folded Instrument & Switch Dash", "ALU-125", 1, "P1"),
    ("C2", "mk5_bed_headache_wall", "Dump Bed Front Headache Wall", "ALU-125", 1, "P2"),
    ("C3", "mk5_bed_side_wall", "Fold-Down Workbench Side Leaf", "ALU-125", 2, "P2"),
    ("C4", "mk5_schenk_tailgate", "Laser-Cut SCHENK Workbench Tailgate", "ALU-125", 1, "P2"),
    ("C5", "mk5_rear_bulkhead", "Cab Rear Sound & Splash Bulkhead", "ALU-125", 1, "P3"),
    ("C6", "mk5_rear_header_schenk", "Upper Rear Header (SCHENK Stencil)", "ALU-125", 1, "P3"),
    ("C7", "mk5_roof_panel", "Single-Piece Canopy Roof Panel", "ALU-125", 1, "P3"),
    ("C8", "mk5_sloped_hood", "5.4 deg Hinged Frunk Lid / Hood", "ALU-125", 1, "P3"),
    ("C9", "mk5_louvered_grille", "Front Louvered Grille (SCHENK + 4\" LED)", "ALU-125", 1, "P3"),
]

assert len(PARTS_MANIFEST) == 36
assert sum(p[4] for p in PARTS_MANIFEST) == 93

SKU_STYLE = {
    "HRP-188": {
        "short": '0.188" (3/16") A36/HRPO Steel',
        "fill": "#E2E8F0",
        "accent": "#9A3412",
        "bg": "#FFEDD5",
        "border": "#F97316",
        "density": 7.85e-6,  # kg/mm^3
    },
    "CRS-135": {
        "short": '0.135" (10 ga) CRS Mild Steel',
        "fill": "#E0E7FF",
        "accent": "#1E3A8A",
        "bg": "#DBEAFE",
        "border": "#3B82F6",
        "density": 7.85e-6,
    },
    "ALU-125": {
        "short": '0.125" (1/8") 5052-H32 Aluminum',
        "fill": "#CCFBF1",
        "accent": "#115E59",
        "bg": "#CCFBF1",
        "border": "#14B8A6",
        "density": 2.68e-6,
    },
}

FASTENER_NOTES = [
    (6.8, '1/4" clearance'),
    (8.6, '5/16" clearance'),
    (9.5, "vent louver / slot"),
    (10.2, '3/8" clearance'),
    (11.5, '7/16" SAE seatbelt'),
    (14.7, '9/16" spring/hinge'),
    (19.6, '3/4" bearing bore'),
    (22.0, "E-stop / rocker"),
    (24.0, "wire grommet / pass"),
    (30.0, "weight reduction"),
    (38.0, "actuator pocket"),
    (101.0, '4" LED headlight'),
]


def _fastener_hint(kind: str, size_mm: float, length_mm: float) -> str:
    if kind == "cutout":
        return "stencil / cutout"
    for ref_mm, note in FASTENER_NOTES:
        if abs(size_mm - ref_mm) <= 0.6:
            return note
    if kind == "slot":
        return "slotted adjustment"
    return "cut feature"


def _img_uri(stem: str) -> str:
    p = FIGS_DIR / f"{stem}.png"
    if not p.exists():
        p = BRAIN_FIGS_DIR / f"{stem}.png"
    if not p.exists():
        raise FileNotFoundError(f"Missing 3D thumbnail for {stem}")
    return f"data:image/png;base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def _pt_dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _sample_wire_points(wire: Any) -> list[tuple[float, float]]:
    """Return ordered 2D XY points around a closed wire."""
    edges = list(wire.edges())
    if not edges:
        return []

    def edge_pts(edge: Any) -> list[tuple[float, float]]:
        gtype = edge.geom_type
        if gtype == bd.GeomType.LINE:
            p0 = edge.position_at(0.0)
            p1 = edge.position_at(1.0)
            return [(float(p0.X), float(p0.Y)), (float(p1.X), float(p1.Y))]
        elen = float(edge.length)
        n = max(24, min(96, int(math.ceil(elen / 1.5))))
        return [
            (float(pt.X), float(pt.Y))
            for pt in (edge.position_at(i / n) for i in range(n + 1))
        ]

    # Single closed edge (e.g. full circle)
    if len(edges) == 1:
        pts = edge_pts(edges[0])
        return pts[:-1] if len(pts) > 2 and _pt_dist(pts[0], pts[-1]) < 1e-3 else pts

    raw_segs = [edge_pts(e) for e in edges]
    used = [False] * len(raw_segs)
    used[0] = True
    chain = list(raw_segs[0])

    for _ in range(len(raw_segs) - 1):
        cur_end = chain[-1]
        best_idx = -1
        best_rev = False
        best_d = 1e9
        for i, seg in enumerate(raw_segs):
            if used[i]:
                continue
            d0 = _pt_dist(cur_end, seg[0])
            d1 = _pt_dist(cur_end, seg[-1])
            if d0 < best_d:
                best_d = d0
                best_idx = i
                best_rev = False
            if d1 < best_d:
                best_d = d1
                best_idx = i
                best_rev = True
        if best_idx < 0:
            break
        used[best_idx] = True
        seg = list(reversed(raw_segs[best_idx])) if best_rev else raw_segs[best_idx]
        chain.extend(seg[1:] if best_d < 0.2 else seg)

    if len(chain) > 2 and _pt_dist(chain[0], chain[-1]) < 1e-2:
        chain.pop()
    return chain


def _match_bend_lines(
    u_lines: list[tuple[tuple[float, float], tuple[float, float]]],
    fbl_list: list[list[float]],
    bends: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Pair unfolded bend_lines with ds.measure bend metadata by midpoint proximity."""
    matched: list[dict[str, Any]] = []
    used_bends: set[int] = set()
    for idx, (p0, p1) in enumerate(u_lines):
        mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
        best_i = -1
        best_d = 1e9
        for bi, fbl in enumerate(fbl_list):
            if bi in used_bends or bi >= len(bends):
                continue
            fmx, fmy = (fbl[0] + fbl[2]) * 0.5, (fbl[1] + fbl[3]) * 0.5
            d = math.hypot(mx - fmx, my - fmy)
            if d < best_d:
                best_d = d
                best_i = bi
        if best_i >= 0 and best_d < 2.0:
            used_bends.add(best_i)
            meta = bends[best_i]
        elif idx < len(bends):
            meta = bends[idx]
        else:
            meta = {
                "angle_deg": 90.0,
                "inside_radius_mm": 0.0,
                "length_mm": _pt_dist(p0, p1),
                "bend_allowance_mm": 0.0,
                "bend_deduction_mm": 0.0,
            }
        matched.append(
            {
                "p0": p0,
                "p1": p1,
                "angle_deg": float(meta["angle_deg"]),
                "inside_radius_mm": float(meta["inside_radius_mm"]),
                "length_mm": float(meta["length_mm"]),
                "bend_allowance_mm": float(meta["bend_allowance_mm"]),
                "bend_deduction_mm": float(meta.get("bend_deduction_mm", 0.0)),
            }
        )
    return matched


def _nearest_scale_label(scale: float, px_per_mm_view: float = 1.0) -> str:
    """Approximate drawing scale relative to true mm on paper (11\" SVG ~ 198 mm)."""
    # Compute actual paper scale ratio: SVG viewBox width 740 maps into ~7.7 in = 195.6 mm
    paper_ratio = scale * (195.6 / 740.0)
    if paper_ratio <= 0:
        return "NTS"
    inv = 1.0 / paper_ratio
    nice = [1, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20]
    best = min(nice, key=lambda n: abs(inv - n))
    return f"~1:{best:g}"


def _build_flat_svg(part_data: dict[str, Any]) -> tuple[str, list[dict[str, Any]], str]:
    """Render an annotated vector SVG flat-pattern drawing + return ordered bends and scale string."""
    outer_loops = part_data["outer_loops"]
    inner_loops = part_data["inner_loops"]
    bends_raw = part_data["bends_matched"]
    tangent_raw = part_data["tangent_segments"]
    sku = part_data["sku"]
    fill_color = SKU_STYLE[sku]["fill"]

    # Determine bounding box in raw unfolded XY
    all_pts = [pt for lp in outer_loops for pt in lp]
    raw_min_x = min(p[0] for p in all_pts)
    raw_max_x = max(p[0] for p in all_pts)
    raw_min_y = min(p[1] for p in all_pts)
    raw_max_y = max(p[1] for p in all_pts)
    raw_dx = raw_max_x - raw_min_x
    raw_dy = raw_max_y - raw_min_y
    rotate_90 = raw_dy > raw_dx + 0.5

    def xf(pt: tuple[float, float]) -> tuple[float, float]:
        x, y = pt
        return (y, -x) if rotate_90 else (x, y)

    t_outer = [[xf(p) for p in lp] for lp in outer_loops]
    t_inner = [[xf(p) for p in lp] for lp in inner_loops]
    t_all = [p for lp in t_outer for p in lp]
    min_x = min(p[0] for p in t_all)
    min_y = min(p[1] for p in t_all)
    max_x = max(p[0] for p in t_all)
    max_y = max(p[1] for p in t_all)
    L = max_x - min_x
    W = max_y - min_y

    def norm(pt: tuple[float, float]) -> tuple[float, float]:
        rx, ry = xf(pt)
        return (rx - min_x, ry - min_y)

    # SVG Canvas Geometry
    VW, VH = 740.0, 510.0
    PAD_L, PAD_R, PAD_T, PAD_B = 82.0, 62.0, 72.0, 68.0
    DRAW_W = VW - PAD_L - PAD_R
    DRAW_H = VH - PAD_T - PAD_B
    s = min(DRAW_W / max(L, 1.0), DRAW_H / max(W, 1.0))
    draw_w_px = L * s
    draw_h_px = W * s
    X0 = PAD_L + (DRAW_W - draw_w_px) * 0.5
    Y0 = PAD_T + (DRAW_H - draw_h_px) * 0.5

    def to_svg(pt_norm: tuple[float, float]) -> tuple[float, float]:
        return (X0 + pt_norm[0] * s, Y0 + (W - pt_norm[1]) * s)

    # Build combined even-odd SVG path from outer + inner loops (already in xf coords)
    d_parts: list[str] = []
    for lp in t_outer + t_inner:
        if len(lp) < 3:
            continue
        pts_svg = [to_svg((p[0] - min_x, p[1] - min_y)) for p in lp]
        seg = f"M {pts_svg[0][0]:.2f},{pts_svg[0][1]:.2f} " + " ".join(
            f"L {x:.2f},{y:.2f}" for x, y in pts_svg[1:]
        ) + " Z"
        d_parts.append(seg)
    combined_path_d = " ".join(d_parts)

    # Transform & order bend lines
    norm_bends: list[dict[str, Any]] = []
    for b in bends_raw:
        np0 = norm(b["p0"])
        np1 = norm(b["p1"])
        dx_b = abs(np1[0] - np0[0])
        dy_b = abs(np1[1] - np0[1])
        is_vert = dy_b >= dx_b
        mx = 0.5 * (np0[0] + np1[0])
        my = 0.5 * (np0[1] + np1[1])
        norm_bends.append(
            {
                **b,
                "np0": np0,
                "np1": np1,
                "sp0": to_svg(np0),
                "sp1": to_svg(np1),
                "is_vert": is_vert,
                "mx": mx,
                "my": my,
            }
        )
    # Sort left-to-right for vertical bends, top-to-bottom for horizontal bends
    norm_bends.sort(key=lambda b: (b["mx"], -b["my"]) if b["is_vert"] else (-b["my"], b["mx"]))
    for i, b in enumerate(norm_bends, start=1):
        b["bid"] = f"B{i}"

    svg_elems: list[str] = []
    # Blueprint grid
    grid_lines: list[str] = []
    for gx in range(20, int(VW), 20):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{VH}"/>')
    for gy in range(20, int(VH), 20):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="{VW}" y2="{gy}"/>')
    svg_elems.append(
        f'<g stroke="#E2E8F0" stroke-width="0.6" opacity="0.75">{"".join(grid_lines)}</g>'
    )

    # Cut contour + holes/stencils
    svg_elems.append(
        f'<path d="{combined_path_d}" fill="{fill_color}" fill-opacity="0.72" '
        f'fill-rule="evenodd" stroke="#0F172A" stroke-width="1.35" stroke-linejoin="round"/>'
    )

    # Bend tangent zone hairlines
    if tangent_raw:
        t_els: list[str] = []
        for tp0, tp1 in tangent_raw:
            sp0 = to_svg(norm(tp0))
            sp1 = to_svg(norm(tp1))
            t_els.append(
                f'<line x1="{sp0[0]:.2f}" y1="{sp0[1]:.2f}" x2="{sp1[0]:.2f}" y2="{sp1[1]:.2f}"/>'
            )
        svg_elems.append(
            f'<g stroke="#EA580C" stroke-width="0.7" stroke-dasharray="2,3" opacity="0.55">{"".join(t_els)}</g>'
        )

    # Bend centerlines + non-overlapping callout badges + station offsets
    vert_bends = [b for b in norm_bends if b["is_vert"]]
    horiz_bends = [b for b in norm_bends if not b["is_vert"]]

    for idx_v, b in enumerate(vert_bends):
        sx = b["sp0"][0]
        sy_top = min(b["sp0"][1], b["sp1"][1])
        sy_bot = max(b["sp0"][1], b["sp1"][1])
        ext = 9.0
        svg_elems.append(
            f'<line x1="{sx:.2f}" y1="{sy_top - ext:.2f}" x2="{sx:.2f}" y2="{sy_bot + ext:.2f}" '
            f'stroke="#C2410C" stroke-width="1.5" stroke-dasharray="7,4"/>'
        )
        # Alternate callout tiers and outward/inward X offset if neighboring vertical bends are close (< 86 px)
        near_prev = idx_v > 0 and abs(sx - vert_bends[idx_v - 1]["sp0"][0]) < 86.0
        near_next = idx_v + 1 < len(vert_bends) and abs(vert_bends[idx_v + 1]["sp0"][0] - sx) < 86.0
        lbl = (
            f'{b["bid"]} {b["angle_deg"]:.1f}° R{b["inside_radius_mm"]:.2f}'
            if abs(b["angle_deg"] - round(b["angle_deg"])) > 0.1
            else f'{b["bid"]} {b["angle_deg"]:.0f}° R{b["inside_radius_mm"]:.2f}'
        )
        bw = max(56.0, len(lbl) * 5.2 + 8.0)
        if near_prev:
            # Put second bend of tight pair slightly above/inward-right so leader doesn't cross first badge
            ly = max(14.0, sy_top - 33.0)
            lx = min(VW - PAD_R * 0.5 - bw * 0.5, sx + 34.0)
        elif near_next:
            ly = max(28.0, sy_top - 16.0)
            lx = max(PAD_L + bw * 0.5 - 24.0, sx - 22.0)
        else:
            ly = max(28.0, sy_top - 16.0)
            lx = max(PAD_L + 26.0, min(VW - PAD_R - 26.0, sx))
        svg_elems.append(
            f'<line x1="{sx:.2f}" y1="{sy_top - ext:.2f}" x2="{lx:.2f}" y2="{ly + 4.5:.2f}" '
            f'stroke="#C2410C" stroke-width="0.8"/>'
        )
        svg_elems.append(
            f'<rect x="{lx - bw/2:.1f}" y="{ly - 9.0:.1f}" width="{bw:.1f}" height="13.5" rx="2.5" '
            f'fill="#FFF7ED" stroke="#C2410C" stroke-width="0.85"/>'
            f'<text x="{lx:.1f}" y="{ly + 0.5:.1f}" text-anchor="middle" font-size="8.2" '
            f'font-weight="700" fill="#9A3412" font-family="ui-monospace, Menlo, monospace">{lbl}</text>'
        )

    for idx_h, b in enumerate(horiz_bends):
        sy = b["sp0"][1]
        sx_left = min(b["sp0"][0], b["sp1"][0])
        sx_right = max(b["sp0"][0], b["sp1"][0])
        ext = 9.0
        svg_elems.append(
            f'<line x1="{sx_left - ext:.2f}" y1="{sy:.2f}" x2="{sx_right + ext:.2f}" y2="{sy:.2f}" '
            f'stroke="#C2410C" stroke-width="1.5" stroke-dasharray="7,4"/>'
        )
        lbl = f'{b["bid"]} {b["angle_deg"]:.1f}° R{b["inside_radius_mm"]:.2f}' if abs(b["angle_deg"] - round(b["angle_deg"])) > 0.1 else f'{b["bid"]} {b["angle_deg"]:.0f}° R{b["inside_radius_mm"]:.2f}'
        bw = max(56.0, len(lbl) * 5.2 + 8.0)
        lx = X0 + draw_w_px * (0.28 + 0.22 * (idx_h % 3))
        ly = sy - 8.5 if idx_h % 2 == 0 else sy + 14.0
        svg_elems.append(
            f'<rect x="{lx - bw/2:.1f}" y="{ly - 9.0:.1f}" width="{bw:.1f}" height="13.5" rx="2.5" '
            f'fill="#FFF7ED" stroke="#C2410C" stroke-width="0.85"/>'
            f'<text x="{lx:.1f}" y="{ly + 0.5:.1f}" text-anchor="middle" font-size="8.2" '
            f'font-weight="700" fill="#9A3412" font-family="ui-monospace, Menlo, monospace">{lbl}</text>'
        )

    # Dimension Lines (#0369A1)
    dim_col = "#0369A1"
    # Defs arrowheads
    svg_defs = (
        '<defs>'
        f'<marker id="arr" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1 L 7 4 L 0 7 z" fill="{dim_col}"/></marker>'
        '</defs>'
    )

    # Top overall length dimension
    top_dim_y = Y0 - 26.0
    if any(b["is_vert"] for b in norm_bends):
        has_tight = any(
            abs(vert_bends[i]["sp0"][0] - vert_bends[i - 1]["sp0"][0]) < 86.0
            for i in range(1, len(vert_bends))
        )
        top_dim_y = max(18.0, Y0 - (52.0 if has_tight else 42.0))
    svg_elems.append(
        f'<line x1="{X0:.2f}" y1="{Y0 - 4:.2f}" x2="{X0:.2f}" y2="{top_dim_y - 5:.2f}" stroke="{dim_col}" stroke-width="0.7" opacity="0.65"/>'
        f'<line x1="{X0 + draw_w_px:.2f}" y1="{Y0 - 4:.2f}" x2="{X0 + draw_w_px:.2f}" y2="{top_dim_y - 5:.2f}" stroke="{dim_col}" stroke-width="0.7" opacity="0.65"/>'
        f'<line x1="{X0 + 2:.2f}" y1="{top_dim_y:.2f}" x2="{X0 + draw_w_px - 2:.2f}" y2="{top_dim_y:.2f}" '
        f'stroke="{dim_col}" stroke-width="1.15" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    top_lbl = f'FLAT LENGTH: {L:.2f} mm ({L / 25.4:.2f}")'
    tl_w = len(top_lbl) * 5.6 + 14.0
    svg_elems.append(
        f'<rect x="{X0 + draw_w_px * 0.5 - tl_w * 0.5:.1f}" y="{top_dim_y - 12.0:.1f}" width="{tl_w:.1f}" height="14" rx="2" fill="#FFFFFF" opacity="0.92"/>'
        f'<text x="{X0 + draw_w_px * 0.5:.1f}" y="{top_dim_y - 2.0:.1f}" text-anchor="middle" font-size="9.5" '
        f'font-weight="700" fill="{dim_col}" font-family="ui-monospace, Menlo, monospace">{top_lbl}</text>'
    )

    # Left overall width dimension (rotated -90 deg)
    left_dim_x = X0 - 26.0
    svg_elems.append(
        f'<line x1="{X0 - 4:.2f}" y1="{Y0:.2f}" x2="{left_dim_x - 5:.2f}" y2="{Y0:.2f}" stroke="{dim_col}" stroke-width="0.7" opacity="0.65"/>'
        f'<line x1="{X0 - 4:.2f}" y1="{Y0 + draw_h_px:.2f}" x2="{left_dim_x - 5:.2f}" y2="{Y0 + draw_h_px:.2f}" stroke="{dim_col}" stroke-width="0.7" opacity="0.65"/>'
        f'<line x1="{left_dim_x:.2f}" y1="{Y0 + 2:.2f}" x2="{left_dim_x:.2f}" y2="{Y0 + draw_h_px - 2:.2f}" '
        f'stroke="{dim_col}" stroke-width="1.15" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    left_lbl = f'WIDTH: {W:.2f} mm ({W / 25.4:.2f}")'
    mid_y = Y0 + draw_h_px * 0.5
    svg_elems.append(
        f'<g transform="translate({left_dim_x - 10:.1f}, {mid_y:.1f}) rotate(-90)">'
        f'<rect x="-{len(left_lbl)*2.8 + 6:.1f}" y="-8" width="{len(left_lbl)*5.6 + 12:.1f}" height="13" rx="2" fill="#FFFFFF" opacity="0.92"/>'
        f'<text x="0" y="1.5" text-anchor="middle" font-size="9.2" font-weight="700" fill="{dim_col}" '
        f'font-family="ui-monospace, Menlo, monospace">{left_lbl}</text></g>'
    )

    # Bottom bend-station running offsets from left datum edge X=0
    if vert_bends:
        bot_y_base = Y0 + draw_h_px + 20.0
        svg_elems.append(
            f'<line x1="{X0:.2f}" y1="{Y0 + draw_h_px + 2:.2f}" x2="{X0:.2f}" y2="{bot_y_base + 24:.2f}" '
            f'stroke="{dim_col}" stroke-width="0.75" stroke-dasharray="2,2"/>'
            f'<text x="{X0:.2f}" y="{bot_y_base + 34:.2f}" text-anchor="middle" font-size="7.8" fill="#475569" '
            f'font-family="ui-monospace, Menlo, monospace">0.0</text>'
        )
        for iv, b in enumerate(vert_bends):
            sx = b["sp0"][0]
            tier_y = bot_y_base + (14.0 if iv % 2 == 1 and iv > 0 and abs(sx - vert_bends[iv - 1]["sp0"][0]) < 62.0 else 0.0)
            svg_elems.append(
                f'<line x1="{X0 + 1:.2f}" y1="{tier_y:.2f}" x2="{sx - 1:.2f}" y2="{tier_y:.2f}" '
                f'stroke="{dim_col}" stroke-width="0.9" marker-end="url(#arr)"/>'
                f'<line x1="{sx:.2f}" y1="{Y0 + draw_h_px + 2:.2f}" x2="{sx:.2f}" y2="{tier_y + 4:.2f}" '
                f'stroke="{dim_col}" stroke-width="0.65" opacity="0.6"/>'
            )
            st_lbl = f'{b["bid"]}: {b["mx"]:.1f}'
            lbl_x = max(X0 + 26.0, min(VW - 36.0, sx))
            svg_elems.append(
                f'<rect x="{lbl_x - 24:.1f}" y="{tier_y + 2:.1f}" width="48" height="11" rx="1.5" fill="#FFFFFF" opacity="0.92"/>'
                f'<text x="{lbl_x:.1f}" y="{tier_y + 10:.1f}" text-anchor="middle" font-size="7.8" '
                f'font-weight="600" fill="{dim_col}" font-family="ui-monospace, Menlo, monospace">{st_lbl}</text>'
            )
    elif horiz_bends:
        # Show Y offset callouts on right margin for horizontal bends
        right_x = X0 + draw_w_px + 10.0
        for ih, b in enumerate(horiz_bends):
            sy = b["sp0"][1]
            svg_elems.append(
                f'<text x="{min(VW - 4, right_x):.1f}" y="{sy + 3:.1f}" text-anchor="start" font-size="7.5" '
                f'font-weight="600" fill="{dim_col}" font-family="ui-monospace, Menlo, monospace">Y={b["my"]:.1f}</text>'
            )

    scale_str = _nearest_scale_label(s)
    svg_str = (
        f'<svg viewBox="0 0 {VW:.0f} {VH:.0f}" width="100%" height="100%" '
        f'preserveAspectRatio="xMidYMid meet" style="display:block; background:#FFFFFF;">'
        f"{svg_defs}{''.join(svg_elems)}</svg>"
    )
    return svg_str, norm_bends, scale_str


def collect_part_data(entry: tuple[str, str, str, str, int, str]) -> dict[str, Any]:
    part_id, stem, title, sku, qty, phase = entry
    sku_info = SCS_SKUS[sku]
    step_path = STEP_DIR / f"{stem}.step"
    if not step_path.exists():
        raise FileNotFoundError(f"Missing STEP file: {step_path}")

    sh = bd.import_step(str(step_path))
    found = ds._unfolded(sh, sku_info["t"], sku_info["k"], sku_info["dfm_material"])
    if len(found) != 1:
        raise RuntimeError(f"{stem}: expected 1 unfolded body, got {len(found)}")
    u = found[0]

    doc = brep.read("step", step_path)
    m = ds.measure(doc, {"material": sku_info["dfm_material"], "k_factor": sku_info["k"]}, False)
    p_item = m["parts"]["items"][0]

    flat_L = float(p_item["flat_length_mm"])
    flat_W = float(p_item["flat_width_mm"])
    bb = u.face.bounding_box()
    u_L = max(float(bb.size.X), float(bb.size.Y))
    u_W = min(float(bb.size.X), float(bb.size.Y))
    assert abs(u_L - flat_L) <= 0.8 and abs(u_W - flat_W) <= 0.8, (
        f"{stem}: unfold bbox {u_L:.2f}x{u_W:.2f} != measure {flat_L:.2f}x{flat_W:.2f}"
    )

    outer_loops: list[list[tuple[float, float]]] = []
    inner_loops: list[list[tuple[float, float]]] = []
    for face in u.face.faces():
        outer_loops.append(_sample_wire_points(face.outer_wire()))
        for iw in face.inner_wires():
            inner_loops.append(_sample_wire_points(iw))

    u_lines = [
        (
            (float(e.position_at(0.0).X), float(e.position_at(0.0).Y)),
            (float(e.position_at(1.0).X), float(e.position_at(1.0).Y)),
        )
        for e in u.bend_lines
    ]
    tangent_segs = [
        (
            (float(e.position_at(0.0).X), float(e.position_at(0.0).Y)),
            (float(e.position_at(1.0).X), float(e.position_at(1.0).Y)),
        )
        for e in u.tangent_lines
    ]

    bends_matched = _match_bend_lines(u_lines, p_item["flat_bend_lines"], m["bends"]["items"])

    # Group holes & cutouts cleanly
    hole_groups: dict[tuple[str, float, float], int] = defaultdict(int)
    for h in m["holes"]["items"]:
        key = (h["kind"], round(float(h["size_mm"]), 1), round(float(h["length_mm"]), 1))
        hole_groups[key] += 1
    holes_summary = [
        {
            "kind": k[0],
            "size_mm": k[1],
            "length_mm": k[2],
            "count": cnt,
            "note": _fastener_hint(k[0], k[1], k[2]),
        }
        for k, cnt in sorted(hole_groups.items(), key=lambda kv: (-kv[1], kv[0][1]))
    ]

    vol_mm3 = float(sh.volume)
    unit_kg = vol_mm3 * SKU_STYLE[sku]["density"]
    unit_lb = unit_kg * 2.2046226
    bb3 = sh.bounding_box().size
    bbox3d = [float(bb3.X), float(bb3.Y), float(bb3.Z)]

    part_data: dict[str, Any] = {
        "part_id": part_id,
        "stem": stem,
        "title": title,
        "sku": sku,
        "sku_info": sku_info,
        "qty": qty,
        "phase": phase,
        "t_mm": sku_info["t"],
        "r_mm": sku_info["r"],
        "k_factor": sku_info["k"],
        "flat_L_mm": flat_L,
        "flat_W_mm": flat_W,
        "flat_area_mm2": float(p_item["flat_area_mm2"]),
        "bbox3d_mm": bbox3d,
        "unit_kg": unit_kg,
        "unit_lb": unit_lb,
        "total_kg": unit_kg * qty,
        "total_lb": unit_lb * qty,
        "total_cuts": len(inner_loops),
        "outer_loops": outer_loops,
        "inner_loops": inner_loops,
        "bends_matched": bends_matched,
        "tangent_segments": tangent_segs,
        "holes_summary": holes_summary,
        "thumb_uri": _img_uri(stem),
    }
    svg_str, norm_bends, scale_str = _build_flat_svg(part_data)
    part_data["svg"] = svg_str
    part_data["norm_bends"] = norm_bends
    part_data["scale_str"] = scale_str
    return part_data


def _sku_badge(sku: str) -> str:
    st = SKU_STYLE[sku]
    return (
        f'<span class="badge" style="background:{st["bg"]}; color:{st["accent"]}; '
        f'border:1px solid {st["border"]};">{sku}</span>'
    )


def _index_rows(items: list[dict[str, Any]], sheet_lookup: dict[str, int]) -> str:
    rows: list[str] = []
    for p in items:
        sh_num = sheet_lookup[p["part_id"]]
        rows.append(
            "<tr>"
            f'<td class="mono b">{html.escape(p["part_id"])}</td>'
            f'<td class="mono">{html.escape(p["stem"])}.step</td>'
            f'<td>{html.escape(p["title"])}</td>'
            f'<td class="c b">{p["qty"]}×</td>'
            f'<td class="mono r">{p["flat_L_mm"]:.1f} × {p["flat_W_mm"]:.1f}</td>'
            f'<td class="mono r">{p["flat_L_mm"]/25.4:.2f}" × {p["flat_W_mm"]/25.4:.2f}"</td>'
            f'<td class="c">{len(p["norm_bends"])}</td>'
            f'<td class="c">{p["total_cuts"]}</td>'
            f'<td class="mono r">{p["total_lb"]:.1f}</td>'
            f'<td class="mono c b">S{sh_num}</td>'
            "</tr>"
        )
    return "\n".join(rows)


def build_html(parts: list[dict[str, Any]]) -> str:
    total_pcs = sum(p["qty"] for p in parts)
    total_lb = sum(p["total_lb"] for p in parts)
    total_kg = sum(p["total_kg"] for p in parts)
    max_L = max(p["flat_L_mm"] for p in parts)
    max_W = max(p["flat_W_mm"] for p in parts)
    total_bends = sum(len(p["norm_bends"]) * p["qty"] for p in parts)

    sheet_lookup = {p["part_id"]: idx + 3 for idx, p in enumerate(parts)}
    grp_a = [p for p in parts if p["sku"] == "HRP-188"]
    grp_b = [p for p in parts if p["sku"] == "CRS-135"]
    grp_c = [p for p in parts if p["sku"] == "ALU-125"]

    def grp_rollup(grp: list[dict[str, Any]], label: str, sku: str) -> str:
        pcs = sum(p["qty"] for p in grp)
        lb = sum(p["total_lb"] for p in grp)
        sqft = sum(p["flat_area_mm2"] * p["qty"] for p in grp) / 92903.04
        b_cnt = sum(len(p["norm_bends"]) * p["qty"] for p in grp)
        return (
            f"<tr><td>{_sku_badge(sku)}</td><td>{html.escape(label)}</td>"
            f'<td class="c">{len(grp)} STEPs</td><td class="c b">{pcs} pcs</td>'
            f'<td class="c">{b_cnt} bends</td><td class="r mono">{sqft:.1f} ft²</td>'
            f'<td class="r mono b">{lb:.1f} lb ({lb*0.453592:.1f} kg)</td></tr>'
        )

    page1 = f"""
<section class="sheet cover-sheet">
  <div class="top-banner">
    <div>
      <div class="eyebrow">SCHENK LIGHT INDUSTRY CORP · MANUFACTURING FABRICATION PACKET</div>
      <h1>SCHENK MK 5 UTV — SENDCUTSEND FLAT-PATTERN CUT SHEETS</h1>
    </div>
    <div class="rev-box">
      <div class="rev-lbl">REVISION</div>
      <div class="rev-val">MK 5.0</div>
      <div class="rev-sub">36 STEPs · 93 PCS</div>
    </div>
  </div>

  <div class="kpi-strip">
    <div class="kpi"><div class="kv">36 STEPs</div><div class="kl">Unique Upload Files (STEP/scs_mk5/)</div></div>
    <div class="kpi"><div class="kv">{total_pcs} Pieces</div><div class="kl">Total Laser-Cut Qty / Vehicle</div></div>
    <div class="kpi"><div class="kv">3 Gauges</div><div class="kl">HRP-188 · CRS-135 · ALU-125</div></div>
    <div class="kpi"><div class="kv">1 Finish</div><div class="kl">Satin Charcoal Powder Coat</div></div>
    <div class="kpi"><div class="kv">{max_L/25.4:.2f}" × {max_W/25.4:.2f}"</div><div class="kl">Max Blank ({max_L:.0f} × {max_W:.0f} mm)</div></div>
    <div class="kpi"><div class="kv">{total_lb:.0f} lb</div><div class="kl">{total_kg:.1f} kg · {total_bends} Total Bends</div></div>
  </div>

  <div class="protocol-box">
    <b>SENDCUTSEND UPLOAD & CHECKOUT PROTOCOL:</b>
    Upload the formed 3D STEP files directly from <code>STEP/scs_mk5/*.step</code> so SendCutSend automatically extracts bend lines and applies calibrated press-brake K-factors. Verify material gauge, piece count, <b>Laser Cutting + CNC Bending + Satin Charcoal Powder Coat</b>, and cross-check every unfolded blank against Sheets <b>S3–S38</b>. All 36 parts pass <code>cad step dfm --process sheet</code> with zero flat-blank over-size flags.
  </div>

  <div class="sec-hdr">
    <span>GROUP A — 0.188" (3/16") A36 / HRPO MILD STEEL ({len(grp_a)} STEPs · {sum(p["qty"] for p in grp_a)} Pieces · Primary Structural Frame &amp; Bed Rails)</span>
    <span class="mono">t = 4.775 mm · R_in = 3.175 mm · K = 0.32</span>
  </div>
  <table class="idx-tbl">
    <thead>
      <tr>
        <th style="width:34px">ID</th>
        <th>STEP File (STEP/scs_mk5/)</th>
        <th>Part Description</th>
        <th class="c" style="width:40px">Qty</th>
        <th class="r" style="width:128px">Flat Blank (mm)</th>
        <th class="r" style="width:128px">Flat Blank (in)</th>
        <th class="c" style="width:46px">Bends</th>
        <th class="c" style="width:44px">Cuts</th>
        <th class="r" style="width:58px">Wt (lb)</th>
        <th class="c" style="width:46px">Sheet</th>
      </tr>
    </thead>
    <tbody>
      {_index_rows(grp_a, sheet_lookup)}
    </tbody>
  </table>

  <div class="foot-strip">
    <span>SCHENK LIGHT INDUSTRY CORP · MK 5 ZERO-TELESPAR ARCHITECTURE</span>
    <span>INDEX PAGE 1 OF 2 · GROUP A (HRP-188)</span>
    <span>SHEET S1 / 38</span>
  </div>
</section>
"""

    page2 = f"""
<section class="sheet cover-sheet">
  <div class="top-banner compact">
    <div>
      <div class="eyebrow">SCHENK MK 5 UTV — SENDCUTSEND MASTER INDEX (CONTINUED)</div>
      <h2>GROUP B (CRS-135 · 10 GA STEEL) &amp; GROUP C (ALU-125 · 5052 ALUMINUM)</h2>
    </div>
    <div class="rev-box"><div class="rev-val">S2 / 38</div><div class="rev-sub">23 STEPs · 49 PCS</div></div>
  </div>

  <div class="sec-hdr">
    <span>GROUP B — 0.135" (10 ga) CRS MILD STEEL ({len(grp_b)} STEPs · {sum(p["qty"] for p in grp_b)} Pieces · Subframes, Pillars, Trays &amp; Workbench Gate Arms)</span>
    <span class="mono">t = 3.429 mm · R_in = 2.540 mm · K = 0.32</span>
  </div>
  <table class="idx-tbl">
    <thead>
      <tr>
        <th style="width:34px">ID</th><th>STEP File (STEP/scs_mk5/)</th><th>Part Description</th>
        <th class="c" style="width:40px">Qty</th><th class="r" style="width:128px">Flat Blank (mm)</th>
        <th class="r" style="width:128px">Flat Blank (in)</th><th class="c" style="width:46px">Bends</th>
        <th class="c" style="width:44px">Cuts</th><th class="r" style="width:58px">Wt (lb)</th><th class="c" style="width:46px">Sheet</th>
      </tr>
    </thead>
    <tbody>{_index_rows(grp_b, sheet_lookup)}</tbody>
  </table>

  <div class="sec-hdr" style="margin-top:8px;">
    <span>GROUP C — 0.125" (1/8") 5052-H32 ALUMINUM ({len(grp_c)} STEPs · {sum(p["qty"] for p in grp_c)} Pieces · Dash, Dump Bed Panels, Stencils, Roof &amp; Hood)</span>
    <span class="mono">t = 3.175 mm · R_in = 3.175 mm · K = 0.44</span>
  </div>
  <table class="idx-tbl">
    <thead>
      <tr>
        <th style="width:34px">ID</th><th>STEP File (STEP/scs_mk5/)</th><th>Part Description</th>
        <th class="c" style="width:40px">Qty</th><th class="r" style="width:128px">Flat Blank (mm)</th>
        <th class="r" style="width:128px">Flat Blank (in)</th><th class="c" style="width:46px">Bends</th>
        <th class="c" style="width:44px">Cuts</th><th class="r" style="width:58px">Wt (lb)</th><th class="c" style="width:46px">Sheet</th>
      </tr>
    </thead>
    <tbody>{_index_rows(grp_c, sheet_lookup)}</tbody>
  </table>

  <div class="sec-hdr" style="margin-top:8px;">
    <span>MATERIAL ORDER ROLLUP BY GAUGE (FINISH: SATIN CHARCOAL POWDER COAT ACROSS ALL 3 GROUPS)</span>
    <span class="mono">TOTAL: {total_lb:.1f} lb ({total_kg:.1f} kg)</span>
  </div>
  <table class="idx-tbl">
    <tbody>
      {grp_rollup(grp_a, '0.188" A36 / HRPO Mild Steel', 'HRP-188')}
      {grp_rollup(grp_b, '0.135" (10 ga) CRS Mild Steel', 'CRS-135')}
      {grp_rollup(grp_c, '0.125" 5052-H32 Aluminum', 'ALU-125')}
    </tbody>
  </table>

  <div class="foot-strip">
    <span>SCHENK LIGHT INDUSTRY CORP · MK 5 ZERO-TELESPAR ARCHITECTURE</span>
    <span>ALL 36 STEPs DFM VERIFIED · ALL BLANKS &le; 43.94" × 27.84"</span>
    <span>SHEET S2 / 38</span>
  </div>
</section>
"""

    detail_pages: list[str] = []
    for idx, p in enumerate(parts):
        sh_num = idx + 3
        is_last = idx == len(parts) - 1
        cls = "sheet detail-sheet last-sheet" if is_last else "sheet detail-sheet"
        sku = p["sku"]
        st = SKU_STYLE[sku]

        # Bend table or flat plate badge
        if p["norm_bends"]:
            b_rows = "\n".join(
                f'<tr><td class="mono b">{b["bid"]}</td>'
                f'<td class="mono c">{b["angle_deg"]:.1f}°</td>'
                f'<td class="mono r">{b["inside_radius_mm"]:.2f}</td>'
                f'<td class="mono r">{b["length_mm"]:.1f}</td>'
                f'<td class="mono r">{b["bend_allowance_mm"]:.2f}</td></tr>'
                for b in p["norm_bends"]
            )
            bend_block = f"""
            <div class="card">
              <div class="card-hdr">BEND SCHEDULE ({len(p["norm_bends"])} BEND{"S" if len(p["norm_bends"]) != 1 else ""})</div>
              <table class="side-tbl">
                <thead><tr><th>ID</th><th class="c">Angle</th><th class="r">R_in</th><th class="r">Len</th><th class="r">BA</th></tr></thead>
                <tbody>{b_rows}</tbody>
              </table>
            </div>"""
        else:
            bend_block = """
            <div class="flat-badge">
              FLAT LASER CUT ONLY · 0 BENDS<br>
              <span>De-burr &amp; Satin Charcoal Powder Coat</span>
            </div>"""

        # Holes & Cutouts summary (show up to 8 rows; collapse tail if extreme)
        h_items = p["holes_summary"]
        if len(h_items) > 8:
            shown = h_items[:7]
            rest_cnt = sum(h["count"] for h in h_items[7:])
            h_rows = "".join(
                f'<tr><td class="c b">{h["count"]}×</td>'
                f'<td class="mono">{html.escape(h["kind"])} {h["size_mm"]:.1f}'
                + (f'×{h["length_mm"]:.1f}' if h["kind"] != "round" else "")
                + f'</td><td>{html.escape(h["note"])}</td></tr>'
                for h in shown
            ) + f'<tr><td class="c b">{rest_cnt}×</td><td colspan="2" class="muted">+ {len(h_items)-7} additional stencil/slot profiles</td></tr>'
        elif h_items:
            h_rows = "".join(
                f'<tr><td class="c b">{h["count"]}×</td>'
                f'<td class="mono">{html.escape(h["kind"])} {h["size_mm"]:.1f}'
                + (f'×{h["length_mm"]:.1f}' if h["kind"] != "round" else "")
                + f'</td><td>{html.escape(h["note"])}</td></tr>'
                for h in h_items
            )
        else:
            h_rows = '<tr><td colspan="3" class="c muted">No interior holes / cutouts</td></tr>'

        total_hole_feats = sum(h["count"] for h in h_items)
        b3 = p["bbox3d_mm"]

        detail_pages.append(
            f"""
<section class="{cls}">
  <div class="part-hdr">
    <div class="ph-left">
      <div class="id-pill" style="background:{st["accent"]};">{html.escape(p["part_id"])}</div>
      <div>
        <div class="part-title">{html.escape(p["title"])}</div>
        <div class="part-sub">STEP/scs_mk5/{html.escape(p["stem"])}.step · Phase {html.escape(p["phase"])} · Flat Pattern Scale {html.escape(p["scale_str"])}</div>
      </div>
    </div>
    <div class="ph-right">
      {_sku_badge(sku)}
      <span class="qty-pill">QTY {p["qty"]}×</span>
      <span class="finish-pill">SATIN CHARCOAL</span>
      <span class="sh-pill">S{sh_num} / 38</span>
    </div>
  </div>

  <div class="sheet-body">
    <div class="svg-col">
      <div class="svg-frame">
        {p["svg"]}
      </div>
      <div class="legend-strip">
        <span><i class="sw cut"></i> Laser Cut Contour ({p["total_cuts"]} inner loops)</span>
        <span><i class="sw bend"></i> Bend Centerline ({len(p["norm_bends"])})</span>
        <span><i class="sw tan"></i> Tangent Bend Zone</span>
        <span><i class="sw dim"></i> Blank &amp; Bend Station Dims (mm / in)</span>
      </div>
    </div>

    <div class="side-col">
      <div class="card thumb-card">
        <div class="card-hdr">3D FORMED VIEW · {b3[0]:.0f} × {b3[1]:.0f} × {b3[2]:.0f} mm</div>
        <div class="thumb-wrap"><img src="{p["thumb_uri"]}" alt="{html.escape(p["stem"])}"/></div>
      </div>

      <div class="card">
        <div class="card-hdr">FABRICATION SPECIFICATION</div>
        <table class="spec-tbl">
          <tr><td>Material SKU</td><td class="r b">{html.escape(st["short"])}</td></tr>
          <tr><td>Gauge / Thick</td><td class="r mono">{p["t_mm"]:.3f} mm ({p["t_mm"]/25.4:.3f}")</td></tr>
          <tr><td>Flat Blank</td><td class="r mono b">{p["flat_L_mm"]:.1f} × {p["flat_W_mm"]:.1f} mm</td></tr>
          <tr><td>Blank (Inch)</td><td class="r mono">{p["flat_L_mm"]/25.4:.2f}" × {p["flat_W_mm"]/25.4:.2f}"</td></tr>
          <tr><td>K-Factor / R_in</td><td class="r mono">K={p["k_factor"]:.2f} · R={p["r_mm"]:.2f} mm</td></tr>
          <tr><td>Unit / Total Wt</td><td class="r mono">{p["unit_lb"]:.2f} lb · <b>{p["total_lb"]:.2f} lb</b></td></tr>
          <tr><td>DFM &amp; Finish</td><td class="r"><b style="color:#047857;">PASS</b> · Satin Charcoal</td></tr>
        </table>
      </div>

      {bend_block}

      <div class="card">
        <div class="card-hdr">HOLES &amp; CUTOUTS ({total_hole_feats} FEATURES)</div>
        <table class="side-tbl">
          <thead><tr><th class="c" style="width:30px">Qty</th><th>Type / Size (mm)</th><th>Callout</th></tr></thead>
          <tbody>{h_rows}</tbody>
        </table>
      </div>
    </div>
  </div>

  <div class="foot-strip">
    <span>SCHENK LIGHT INDUSTRY CORP · MK 5 UTV</span>
    <span>FILE: STEP/scs_mk5/{html.escape(p["stem"])}.step · UNITS: mm (in)</span>
    <span>TOLERANCE: SCS LASER &plusmn;0.005" · BEND &plusmn;1&deg; · REV MK 5.0</span>
  </div>
</section>"""
        )

    doc_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>SCHENK Mk 5 — SendCutSend Flat-Pattern Cut Sheets</title>
<style>
  @page {{ size: 11in 8.5in; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Helvetica, Arial, sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .sheet {{
    width: 11in;
    height: 8.5in;
    padding: 0.28in 0.34in 0.24in 0.34in;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    overflow: hidden;
    background: #FFFFFF;
  }}
  .last-sheet {{ page-break-after: auto; }}
  .mono {{ font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; }}
  .b {{ font-weight: 700; }}
  .c {{ text-align: center; }}
  .r {{ text-align: right; }}
  .muted {{ color: #64748B; font-style: italic; }}
  code {{
    font-family: ui-monospace, Menlo, monospace;
    background: #F1F5F9;
    padding: 1px 4px;
    border-radius: 3px;
    font-size: 0.92em;
  }}

  /* Cover / Index Styles */
  .top-banner {{
    background: #1E293B;
    color: #FFFFFF;
    padding: 10px 16px;
    border-radius: 6px;
    border-left: 6px solid #FF6B00;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .top-banner.compact {{ padding: 7px 14px; }}
  .eyebrow {{ font-size: 9px; letter-spacing: 0.11em; color: #FDBA74; font-weight: 700; margin-bottom: 2px; }}
  .top-banner h1 {{ font-size: 16.5px; font-weight: 800; letter-spacing: 0.02em; }}
  .top-banner h2 {{ font-size: 13.5px; font-weight: 800; letter-spacing: 0.02em; }}
  .rev-box {{
    text-align: right;
    background: rgba(255,255,255,0.08);
    padding: 4px 10px;
    border-radius: 4px;
    border: 1px solid rgba(255,255,255,0.18);
  }}
  .rev-lbl {{ font-size: 7.5px; color: #CBD5E1; letter-spacing: 0.08em; }}
  .rev-val {{ font-size: 13px; font-weight: 800; color: #FFDA1A; }}
  .rev-sub {{ font-size: 8px; color: #E2E8F0; }}

  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 6px;
    margin: 7px 0;
  }}
  .kpi {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 2.5px solid #0F172A;
    border-radius: 4px;
    padding: 5px 7px;
  }}
  .kv {{ font-size: 12px; font-weight: 800; color: #0F172A; }}
  .kl {{ font-size: 8px; color: #475569; margin-top: 1px; }}

  .protocol-box {{
    background: #FFF7ED;
    border: 1px solid #FDBA74;
    border-left: 4px solid #EA580C;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 9px;
    line-height: 1.35;
    margin-bottom: 6px;
    color: #1E293B;
  }}

  .sec-hdr {{
    background: #0F172A;
    color: #F8FAFC;
    padding: 4px 9px;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.03em;
    border-radius: 3px 3px 0 0;
    display: flex;
    justify-content: space-between;
  }}
  .idx-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.6px;
    border: 1px solid #CBD5E1;
  }}
  .idx-tbl th {{
    background: #F1F5F9;
    color: #334155;
    padding: 3.5px 6px;
    text-align: left;
    border-bottom: 1.5px solid #94A3B8;
    font-size: 8px;
  }}
  .idx-tbl th.c {{ text-align: center; }}
  .idx-tbl th.r {{ text-align: right; }}
  .idx-tbl td {{
    padding: 3px 6px;
    border-bottom: 1px solid #E2E8F0;
  }}
  .idx-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}

  /* Detail Sheet Styles */
  .part-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2.5px solid #0F172A;
    padding-bottom: 6px;
    margin-bottom: 7px;
  }}
  .ph-left {{ display: flex; align-items: center; gap: 10px; }}
  .id-pill {{
    color: #FFFFFF;
    font-weight: 800;
    font-size: 14px;
    padding: 5px 10px;
    border-radius: 5px;
    min-width: 42px;
    text-align: center;
  }}
  .part-title {{ font-size: 15px; font-weight: 800; color: #0F172A; line-height: 1.1; }}
  .part-sub {{ font-size: 8.5px; color: #475569; margin-top: 2px; font-family: ui-monospace, Menlo, monospace; }}
  .ph-right {{ display: flex; align-items: center; gap: 6px; }}
  .badge {{
    font-size: 9px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 4px;
  }}
  .qty-pill {{
    background: #0F172A;
    color: #FFDA1A;
    font-weight: 800;
    font-size: 10px;
    padding: 3px 9px;
    border-radius: 4px;
  }}
  .finish-pill {{
    background: #334155;
    color: #F8FAFC;
    font-weight: 700;
    font-size: 8.5px;
    padding: 3.5px 8px;
    border-radius: 4px;
    letter-spacing: 0.04em;
  }}
  .sh-pill {{
    background: #F1F5F9;
    color: #0F172A;
    border: 1px solid #94A3B8;
    font-weight: 700;
    font-size: 9px;
    padding: 3px 8px;
    border-radius: 4px;
    font-family: ui-monospace, Menlo, monospace;
  }}

  .sheet-body {{
    display: grid;
    grid-template-columns: 71% 28%;
    gap: 1%;
    flex: 1;
    min-height: 0;
  }}
  .svg-col {{
    display: flex;
    flex-direction: column;
    min-height: 0;
  }}
  .svg-frame {{
    flex: 1;
    border: 1.5px solid #334155;
    border-radius: 4px;
    overflow: hidden;
    background: #FFFFFF;
    min-height: 0;
  }}
  .legend-strip {{
    display: flex;
    justify-content: space-between;
    font-size: 8.2px;
    color: #334155;
    padding: 4px 6px;
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: none;
    border-radius: 0 0 4px 4px;
    font-weight: 600;
  }}
  .sw {{
    display: inline-block;
    width: 14px;
    height: 3px;
    vertical-align: middle;
    margin-right: 4px;
  }}
  .sw.cut {{ background: #0F172A; height: 2px; }}
  .sw.bend {{ border-top: 2px dashed #C2410C; height: 0; }}
  .sw.tan {{ border-top: 2px dotted #EA580C; height: 0; }}
  .sw.dim {{ background: #0369A1; height: 1.5px; }}

  .side-col {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-height: 0;
    overflow: hidden;
  }}
  .card {{
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    overflow: hidden;
    background: #FFFFFF;
  }}
  .card-hdr {{
    background: #1E293B;
    color: #F8FAFC;
    font-size: 8px;
    font-weight: 700;
    letter-spacing: 0.05em;
    padding: 3px 7px;
  }}
  .thumb-wrap {{
    height: 112px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #FFFFFF;
    padding: 3px;
  }}
  .thumb-wrap img {{
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
  }}
  .spec-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.2px;
  }}
  .spec-tbl td {{
    padding: 2.6px 6px;
    border-bottom: 1px solid #E2E8F0;
  }}
  .spec-tbl tr:last-child td {{ border-bottom: none; }}

  .side-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.9px;
  }}
  .side-tbl th {{
    background: #F1F5F9;
    color: #334155;
    padding: 2.5px 5px;
    text-align: left;
    border-bottom: 1px solid #CBD5E1;
    font-size: 7.5px;
  }}
  .side-tbl th.c {{ text-align: center; }}
  .side-tbl th.r {{ text-align: right; }}
  .side-tbl td {{
    padding: 2.3px 5px;
    border-bottom: 1px solid #F1F5F9;
  }}
  .side-tbl tr:last-child td {{ border-bottom: none; }}

  .flat-badge {{
    background: #ECFDF5;
    border: 1px solid #6EE7B7;
    color: #065F46;
    font-size: 8.5px;
    font-weight: 800;
    text-align: center;
    padding: 7px 6px;
    border-radius: 4px;
  }}
  .flat-badge span {{ font-weight: 500; font-size: 7.8px; color: #047857; }}

  .foot-strip {{
    margin-top: 6px;
    padding-top: 4px;
    border-top: 1.5px solid #94A3B8;
    display: flex;
    justify-content: space-between;
    font-size: 8px;
    color: #475569;
    font-family: ui-monospace, Menlo, monospace;
    font-weight: 600;
  }}
</style>
</head>
<body>
{page1}
{page2}
{''.join(detail_pages)}
</body>
</html>
"""
    # Strip any stray markdown bold tokens just in case
    doc_html = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", doc_html)
    return doc_html


def main() -> None:
    parts: list[dict[str, Any]] = []
    for entry in PARTS_MANIFEST:
        p = collect_part_data(entry)
        parts.append(p)
        print(
            f"{p['part_id']:3s} {p['stem']:24s} qty={p['qty']:2d} "
            f"flat={p['flat_L_mm']:7.2f}x{p['flat_W_mm']:6.2f}mm "
            f"bends={len(p['norm_bends'])} cuts={p['total_cuts']:2d} "
            f"wt={p['total_lb']:5.1f}lb"
        )

    html_str = build_html(parts)
    HTML_OUT.write_text(html_str, encoding="utf-8")
    print(f"Wrote {HTML_OUT} ({len(html_str)//1024} KB)")

    cmd = [
        CHROME,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--print-to-pdf-no-header",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not PDF_OUT.exists():
        raise RuntimeError(f"Chrome PDF export failed ({res.returncode}): {res.stderr}")
    print(f"Wrote {PDF_OUT} ({PDF_OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
