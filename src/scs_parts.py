"""SendCutSend laser-cut and CNC-bent sheet-metal parts for SCHENK Telespar e-UTV."""

import build123d as bd
from cad import model
from cad.build123d import materials
from bd_materials import metals

from lib.sheet import bent_sheet, flat_plate
from lib.spec import (
    COLOR_CHASSIS_CHARCOAL,
    COLOR_PANEL_BLACK,
    COLOR_SCHENK_ORANGE,
    HOLE_1_4,
    HOLE_3_8,
    HOLE_9_16,
    SCS_SKUS,
    WALL_FLANGE,
    WALL_HEIGHT,
    WALL_LEN,
    set_finish,
)
from lib.telespar import schenk_letter_polygons


def _steel_finish(shape, label):
    return set_finish(
        shape,
        label,
        materials.powder_coat(
            COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.mild_steel()
        ),
    )


def _alu_black_finish(shape, label):
    return set_finish(
        shape,
        label,
        materials.powder_coat(
            COLOR_PANEL_BLACK, finish="satin", substrate=metals.aluminum()
        ),
    )


def _alu_orange_finish(shape, label):
    return set_finish(
        shape,
        label,
        materials.powder_coat(
            COLOR_SCHENK_ORANGE, finish="gloss", substrate=metals.aluminum()
        ),
    )


@model
def scs_telespar_l_gusset():
    """HRP-188 6x6\" L-gusset plate with 7/16\" holes on 1\" Telespar grid (Qty 16)."""
    s = SCS_SKUS["HRP-188"]
    outline = [
        (0.0, 0.0),
        (152.4, 0.0),
        (152.4, 50.8),
        (50.8, 50.8),
        (50.8, 152.4),
        (0.0, 152.4),
    ]
    holes = [
        (25.4, 25.4, HOLE_3_8),
        (76.2, 25.4, HOLE_3_8),
        (127.0, 25.4, HOLE_3_8),
        (25.4, 76.2, HOLE_3_8),
        (25.4, 127.0, HOLE_3_8),
    ]
    return _steel_finish(flat_plate(outline, s["t"], holes=holes), "scs_telespar_l_gusset")


@model
def scs_telespar_splice():
    """HRP-188 8x4\" modular subframe splice/tie plate on 1\" Telespar grid (Qty 8)."""
    s = SCS_SKUS["HRP-188"]
    outline = [(-101.6, -50.8), (101.6, -50.8), (101.6, 50.8), (-101.6, 50.8)]
    holes = [
        (hx, hy, HOLE_3_8)
        for hx in (-76.2, -25.4, 25.4, 76.2)
        for hy in (-25.4, 25.4)
    ]
    return _steel_finish(flat_plate(outline, s["t"], holes=holes), "scs_telespar_splice")


@model
def scs_spring_hanger():
    """HRP-188 U-channel rear leaf-spring hanger bolted under Z=387.6 rail (Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    yc = 28.0 + t / 2.0  # 56 mm clear inner width for 1.75" leaf eye + flanged poly bushings
    body, _ = bent_sheet(
        [(-yc, -62.0), (-yc, -t / 2.0), (yc, -t / 2.0), (yc, -62.0)],
        t,
        r,
        74.0,
        plane="YZ",
        k_factor=k,
        min_flange=s["min_flange"],
    )
    holes = [
        bd.Pos(-25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(0.0, 0.0, -31.7) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_9_16 / 2.0, 90.0),
    ]
    return _steel_finish(body - holes, "scs_spring_hanger")


@model
def scs_front_spring_hanger():
    """HRP-188 U-channel front subframe leaf-spring hanger (Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    yc = 28.0 + t / 2.0
    body, _ = bent_sheet(
        [(-yc, -64.0), (-yc, -t / 2.0), (yc, -t / 2.0), (yc, -64.0)],
        t,
        r,
        74.0,
        plane="YZ",
        k_factor=k,
        min_flange=s["min_flange"],
    )
    holes = [
        bd.Pos(-25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(0.0, 0.0, -39.1) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_9_16 / 2.0, 90.0),
    ]
    return _steel_finish(body - holes, "scs_front_spring_hanger")


@model
def scs_dump_hinge():
    """HRP-188 rear dump bed hinge clevis bracket atop main rail (Z=575 pivot, Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    yc = 28.0 + t / 2.0  # 56 mm clear inner width for 2" (50.8 mm) stacked bed rail ear
    body, _ = bent_sheet(
        [(-yc, 117.0), (-yc, t / 2.0), (yc, t / 2.0), (yc, 117.0)],
        t,
        r,
        74.0,
        plane="YZ",
        k_factor=k,
        min_flange=s["min_flange"],
    )
    holes = [
        bd.Pos(-25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(25.4, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(0.0, 0.0, 91.9) * bd.Rot(90, 0, 0) * bd.Cylinder(HOLE_9_16 / 2.0, 86.0),
    ]
    return _steel_finish(body - holes, "scs_dump_hinge")


@model
def scs_battery_tray():
    """CRS-135 drop-in cradle for 48V 105Ah LiFePO4 battery (Qty 1). Rail flange Z=0."""
    s = SCS_SKUS["CRS-135"]
    t, r, k = s["t"], s["r"], s["k"]
    body, _ = bent_sheet(
        [
            (-352.0, -t / 2.0),
            (-282.0, -t / 2.0),
            (-282.0, -208.0),
            (282.0, -208.0),
            (282.0, -t / 2.0),
            (352.0, -t / 2.0),
        ],
        t,
        r,
        504.0,
        plane="YZ",
        k_factor=k,
        min_flange=s["min_flange"],
    )
    holes = []
    for fy in (-330.2, 330.2):
        for fx in (-203.2, -50.8, 50.8, 203.2):
            holes.append(bd.Pos(fx, fy, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0))
    for dx in (-180.0, 0.0, 180.0):
        for dy in (-100.0, 100.0):
            holes.append(bd.Pos(dx, dy, -208.0) * bd.Cylinder(12.0, 30.0))
    return _steel_finish(body - holes, "scs_battery_tray")


@model
def scs_winch_plate():
    """HRP-188 universal 2,500 lb ATV winch mount plate bolted to front Telespar bumper (Qty 1)."""
    s = SCS_SKUS["HRP-188"]
    outline = [(-90.0, -130.0), (90.0, -130.0), (90.0, 130.0), (-90.0, 130.0)]
    holes = [
        # Standard 3.0" x 4.875" ATV winch pattern (38.1 x 61.905 mm half-spans)
        (-38.1, -61.9, HOLE_3_8),
        (-38.1, 61.9, HOLE_3_8),
        (38.1, -61.9, HOLE_3_8),
        (38.1, 61.9, HOLE_3_8),
        # 1" Telespar frame mount holes along Y
        (-63.5, -101.6, HOLE_3_8),
        (-63.5, 101.6, HOLE_3_8),
        (63.5, -101.6, HOLE_3_8),
        (63.5, 101.6, HOLE_3_8),
    ]
    return _steel_finish(flat_plate(outline, s["t"], holes=holes), "scs_winch_plate")


@model
def scs_schenk_tailgate():
    """ALU-125 dead-flush fold-down rear tailgate with laser-cut SCHENK emblem (Qty 1).

    Vertical web lies along X in [0, t], Y in [-525, +525], Z in [0, 340], with 28 mm
    stiffening flanges extending outward (-X) so the flanges face DOWNWARD onto the
    Telespar support arms when folded open, leaving the top surface dead-flush.
    """
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [
        (-WALL_FLANGE, t / 2.0),
        (t / 2.0, t / 2.0),
        (t / 2.0, WALL_HEIGHT - t / 2.0),
        (-WALL_FLANGE, WALL_HEIGHT - t / 2.0),
    ]
    body, _ = bent_sheet(
        pts, t, r, WALL_LEN, plane="XZ", k_factor=k, min_flange=s["min_flange"]
    )
    letter_faces = schenk_letter_polygons(letter_h=128.0)
    tg_plane = bd.Plane(
        origin=(t / 2.0, 0.0, WALL_HEIGHT / 2.0),
        x_dir=(0, -1, 0),
        z_dir=(-1, 0, 0),
    )
    cutters = []
    for f in letter_faces:
        cutters.append(bd.extrude(tg_plane * f, 12.0, both=True))

    for by in (-370.0, 0.0, 370.0):
        for bz in (58.0, WALL_HEIGHT - 58.0):
            cutters.append(
                bd.Pos(t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0)
            )
    # Standard 2" (50.8 mm) COTS stainless piano hinge pitch along bottom vertical web (eliminates flange overhang)
    for hy in (-406.4, -304.8, -203.2, -101.6, 0.0, 101.6, 203.2, 304.8, 406.4):
        cutters.append(bd.Pos(t / 2.0, hy, 18.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))

    return _alu_black_finish(body - cutters, "scs_schenk_tailgate")


@model
def scs_schenk_backer():
    """ALU-063 Safety Orange flush backer plate behind tailgate SCHENK letters (Qty 1)."""
    s = SCS_SKUS["ALU-063"]
    outline = [(-390.0, -135.0), (390.0, -135.0), (390.0, 135.0), (-390.0, 135.0)]
    holes = [(by, bz, HOLE_1_4) for by in (-370.0, 0.0, 370.0) for bz in (-112.0, 112.0)]
    return _alu_orange_finish(flat_plate(outline, s["t"], holes=holes), "scs_schenk_backer")


@model
def scs_bed_side_wall():
    """ALU-125 dead-flush workbench fold-down side wall (Qty 2 identical L/R)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [
        (-WALL_FLANGE, t / 2.0),
        (t / 2.0, t / 2.0),
        (t / 2.0, WALL_HEIGHT - t / 2.0),
        (-WALL_FLANGE, WALL_HEIGHT - t / 2.0),
    ]
    body, _ = bent_sheet(
        pts, t, r, WALL_LEN, plane="XZ", k_factor=k, min_flange=s["min_flange"]
    )
    holes = []
    for by in (-460.0, -160.0, 160.0, 460.0):
        for bz in (65.0, WALL_HEIGHT - 65.0):
            holes.append(
                bd.Pos(t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0)
            )
    # Standard 2" (50.8 mm) COTS stainless piano hinge pitch along bottom vertical web
    for hy in (-406.4, -304.8, -203.2, -101.6, 0.0, 101.6, 203.2, 304.8, 406.4):
        holes.append(bd.Pos(t / 2.0, hy, 18.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0))
    return _alu_black_finish(body - holes, "scs_bed_side_wall")


@model
def scs_schenk_grille():
    """ALU-125 lowered front nose grille with SCHENK logo & dual 4\" headlights (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    grille_w = 880.0
    grille_h = 205.0
    pts = [
        (-28.0, t / 2.0),
        (-t / 2.0, t / 2.0),
        (-t / 2.0, grille_h - t / 2.0),
        (-28.0, grille_h - t / 2.0),
    ]
    body, _ = bent_sheet(
        pts, t, r, grille_w, plane="XZ", k_factor=k, min_flange=s["min_flange"]
    )
    gr_plane = bd.Plane(
        origin=(-t / 2.0, 0.0, grille_h / 2.0),
        x_dir=(0, 1, 0),
        z_dir=(1, 0, 0),
    )
    cutters = []
    for f in schenk_letter_polygons(letter_h=56.0):
        cutters.append(bd.extrude(gr_plane * f, 12.0, both=True))
    for hy in (-320.0, 320.0):
        cutters.append(
            bd.Pos(-t / 2.0, hy, grille_h / 2.0) * bd.Rot(0, 90, 0) * bd.Cylinder(52.0, 30.0)
        )
    for by in (-180.0, 180.0):
        for bz in (56.0, grille_h - 56.0):
            cutters.append(
                bd.Pos(-t / 2.0, by, bz) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_1_4 / 2.0, 30.0)
            )
    return _alu_black_finish(body - cutters, "scs_schenk_grille")


@model
def scs_grille_backer():
    """ALU-063 Safety Orange contrasting backer plate for front SCHENK grille (Qty 1)."""
    s = SCS_SKUS["ALU-063"]
    outline = [(-200.0, -64.0), (200.0, -64.0), (200.0, 64.0), (-200.0, 64.0)]
    holes = [(by, bz, HOLE_1_4) for by in (-180.0, 180.0) for bz in (-46.5, 46.5)]
    return _alu_orange_finish(flat_plate(outline, s["t"], holes=holes), "scs_grille_backer")


@model
def scs_frunk_hood():
    """ALU-125 waterproof front trunk hood lid with 30 mm downturned front drip lip (Qty 1).

    Hinged at (0, 0) facing +X (len=628 mm) x (width=840 mm), drip lip folded -Z at front.
    """
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [
        (0.0, -t / 2.0),
        (628.0 - t / 2.0, -t / 2.0),
        (628.0 - t / 2.0, -32.0),
    ]
    body, _ = bent_sheet(
        pts, t, r, 840.0, plane="XZ", k_factor=k, min_flange=s["min_flange"]
    )
    holes = [
        bd.Pos(24.0, hy, -t / 2.0) * bd.Cylinder(HOLE_1_4 / 2.0, 20.0)
        for hy in (-360.0, -180.0, 180.0, 360.0)
    ]
    return _alu_black_finish(body - holes, "scs_frunk_hood")


@model
def scs_dash_panel():
    """ALU-125 folded dash panel w/ SOC display, 22mm E-stop, 19mm key switch & rockers (Qty 1)."""
    s = SCS_SKUS["ALU-125"]
    t, r, k = s["t"], s["r"], s["k"]
    pts = [
        (0.0, 0.0),
        (36.0, -24.0),
        (10.0, -185.0),
        (-38.0, -195.0),
    ]
    body, _ = bent_sheet(
        pts, t, r, 1020.0, plane="XZ", k_factor=k, min_flange=s["min_flange"]
    )
    holes = [
        bd.Pos(20.0, 0.0, -90.0) * bd.Box(80.0, 136.0, 76.0),
        bd.Pos(20.0, 290.0, -90.0) * bd.Rot(0, 90, 0) * bd.Cylinder(24.0, 80.0),
        bd.Pos(20.0, -400.0, -100.0) * bd.Rot(0, 90, 0) * bd.Cylinder(11.0, 80.0),  # 22 mm E-stop
        bd.Pos(20.0, -340.0, -100.0) * bd.Rot(0, 90, 0) * bd.Cylinder(9.5, 80.0),   # 19 mm Key Switch
    ]
    for sy in (-250.0, -170.0, -110.0, 150.0):
        holes.append(bd.Pos(20.0, sy, -100.0) * bd.Rot(0, 90, 0) * bd.Cylinder(8.0, 80.0))
    return set_finish(
        body - holes,
        "scs_dash_panel",
        materials.powder_coat(COLOR_CHASSIS_CHARCOAL, finish="satin", substrate=metals.aluminum()),
    )


@model
def scs_aarm_clevis():
    """HRP-188 U-clevis bracket for front double A-arm pivots (Qty 8). Fore-aft bolt axis."""
    s = SCS_SKUS["HRP-188"]
    t, r, k = s["t"], s["r"], s["k"]
    yc = 24.0 + t / 2.0  # 48 mm clear inner width -> fits standard 40-44 mm ATV bushing cleanly
    body, _ = bent_sheet(
        [(-yc, 58.0), (-yc, t / 2.0), (yc, t / 2.0), (yc, 58.0)],
        t,
        r,
        50.8,
        plane="XZ",
        k_factor=k,
        min_flange=s["min_flange"],
    )
    holes = [
        bd.Pos(0.0, 0.0, 0.0) * bd.Cylinder(HOLE_3_8 / 2.0, 30.0),
        bd.Pos(0.0, 0.0, 38.0) * bd.Rot(0, 90, 0) * bd.Cylinder(HOLE_3_8 / 2.0, 86.0),
    ]
    return _steel_finish(body - holes, "scs_aarm_clevis")


@model
def scs_shock_tower():
    """HRP-188 flat gusset shock tower bolted to outer main frame rail (Qty 2)."""
    s = SCS_SKUS["HRP-188"]
    outline = [
        (-76.2, 0.0),
        (76.2, 0.0),
        (76.2, 50.8),
        (30.0, 165.0),
        (-30.0, 165.0),
        (-76.2, 50.8),
    ]
    holes = [
        (-50.8, 25.4, HOLE_3_8),
        (0.0, 25.4, HOLE_3_8),
        (50.8, 25.4, HOLE_3_8),
        (0.0, 135.0, HOLE_3_8),
    ]
    return _steel_finish(flat_plate(outline, s["t"], holes=holes), "scs_shock_tower")


@model
def scs_shackle_strap():
    """HRP-188 swinging rear leaf-spring shackle link (38 mm center-to-center, Qty 4)."""
    s = SCS_SKUS["HRP-188"]
    outline = [
        (-9.0, -34.0),
        (9.0, -34.0),
        (14.5, -24.0),
        (14.5, 24.0),
        (9.0, 34.0),
        (-9.0, 34.0),
        (-14.5, 24.0),
        (-14.5, -24.0),
    ]
    holes = [(0.0, -19.0, HOLE_9_16), (0.0, 19.0, HOLE_9_16)]
    return _steel_finish(flat_plate(outline, s["t"], holes=holes), "scs_shackle_strap")


if __name__ == "__main__":
    from pathlib import Path

    out_dir = Path(__file__).resolve().parent.parent / "STEP" / "scs"
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in (
        scs_spring_hanger(),
        scs_shackle_strap(),
        scs_shock_tower(),
        scs_dump_hinge(),
        scs_battery_tray(),
        scs_schenk_tailgate(),
        scs_bed_side_wall(),
        scs_dash_panel(),
    ):
        bd.export_step(p.shape, str(out_dir / f"{p.shape.label}.step"))
