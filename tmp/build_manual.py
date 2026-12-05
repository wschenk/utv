"""Generate SCHENK Mk 5 2-Phase Gated + FEA IKEA-style ASSEMBLY_MANUAL.html & ASSEMBLY_MANUAL.pdf."""

import base64
import re
import subprocess
from pathlib import Path

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
FIGS = PROJ / "tmp" / "manual_figs"
BRAIN_FIGS = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)
HTML_OUT = PROJ / "ASSEMBLY_MANUAL.html"
PDF_OUT = PROJ / "ASSEMBLY_MANUAL.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def img_uri(name: str) -> str:
    p = FIGS / name
    if not p.exists():
        p = BRAIN_FIGS / name
    if not p.exists():
        raise FileNotFoundError(f"Missing manual image: {name}")
    return f"data:image/png;base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


SVG_NO_WELD = """<svg viewBox="0 0 64 64" width="40" height="40"><rect x="10" y="28" width="24" height="18" fill="none" stroke="#111" stroke-width="2.5"/><path d="M34 34 L48 24 L54 28" fill="none" stroke="#111" stroke-width="2.5"/><circle cx="32" cy="32" r="28" fill="none" stroke="#D92B2B" stroke-width="3.5"/><line x1="12" y1="52" x2="52" y2="12" stroke="#D92B2B" stroke-width="3.5"/></svg>"""
SVG_CNC = """<svg viewBox="0 0 64 64" width="40" height="40"><rect x="12" y="14" width="40" height="36" fill="none" stroke="#111" stroke-width="2.5"/><circle cx="24" cy="26" r="4" fill="none" stroke="#FF6B00" stroke-width="2.5"/><circle cx="40" cy="38" r="4" fill="none" stroke="#FF6B00" stroke-width="2.5"/><line x1="12" y1="32" x2="52" y2="32" stroke="#111" stroke-dasharray="4,3" stroke-width="2"/></svg>"""
SVG_TWO_PEOPLE = """<svg viewBox="0 0 64 64" width="40" height="40"><circle cx="22" cy="14" r="6" fill="none" stroke="#111" stroke-width="2.5"/><path d="M12 52 L16 32 L12 24 L32 24 L28 32 L32 52 M18 32 L26 32" fill="none" stroke="#111" stroke-width="2.5"/><circle cx="44" cy="14" r="6" fill="none" stroke="#111" stroke-width="2.5"/><path d="M34 52 L38 32 L34 24 L54 24 L50 32 L54 52 M40 32 L48 32" fill="none" stroke="#111" stroke-width="2.5"/></svg>"""
SVG_FEA = """<svg viewBox="0 0 64 64" width="40" height="40"><polygon points="32,8 56,22 56,42 32,56 8,42 8,22" fill="#E8F5E9" stroke="#111" stroke-width="2.5"/><path d="M22 32 L29 39 L44 23" fill="none" stroke="#007A6E" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
SVG_BRAKES = """<svg viewBox="0 0 64 64" width="40" height="40"><circle cx="32" cy="32" r="22" fill="none" stroke="#111" stroke-width="2.5"/><circle cx="32" cy="32" r="8" fill="none" stroke="#111" stroke-width="2"/><path d="M44 12 A24 24 0 0 1 56 32 L46 32 A14 14 0 0 0 38 18 Z" fill="#FF6B00" stroke="#111" stroke-width="1.8"/></svg>"""
SVG_HV_OFF = """<svg viewBox="0 0 64 64" width="40" height="40"><polygon points="32,8 58,54 6,54" fill="#FFDA1A" stroke="#111" stroke-width="2.5" stroke-linejoin="round"/><path d="M34 22 L26 36 L34 36 L29 48" fill="none" stroke="#111" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

SVG_BOLT_38 = """<svg viewBox="0 0 120 44" width="82" height="30"><rect x="6" y="10" width="10" height="24" fill="none" stroke="#111" stroke-width="2"/><rect x="16" y="16" width="54" height="12" fill="none" stroke="#111" stroke-width="2"/><rect x="30" y="13" width="24" height="18" fill="none" stroke="#FF6B00" stroke-width="1.6" stroke-dasharray="3,2"/><polygon points="82,12 94,12 97,22 94,32 82,32 79,22" fill="none" stroke="#111" stroke-width="2"/><circle cx="88" cy="22" r="4" fill="none" stroke="#111" stroke-width="1.5"/></svg>"""
SVG_BOLT_14 = """<svg viewBox="0 0 120 44" width="82" height="30"><rect x="14" y="12" width="8" height="20" fill="none" stroke="#111" stroke-width="2"/><rect x="22" y="18" width="38" height="8" fill="none" stroke="#111" stroke-width="2"/><polygon points="74,14 84,14 86,22 84,30 74,30 72,22" fill="none" stroke="#111" stroke-width="2"/><circle cx="79" cy="22" r="3" fill="none" stroke="#111" stroke-width="1.5"/></svg>"""
SVG_BOLT_916 = """<svg viewBox="0 0 120 44" width="82" height="30"><rect x="4" y="8" width="12" height="28" fill="none" stroke="#111" stroke-width="2.2"/><rect x="16" y="14" width="60" height="16" fill="none" stroke="#111" stroke-width="2.2"/><polygon points="86,10 100,10 104,22 100,34 86,34 82,22" fill="none" stroke="#111" stroke-width="2.2"/><circle cx="93" cy="22" r="5" fill="none" stroke="#111" stroke-width="1.6"/></svg>"""

SCS_ITEMS_PG2 = [
    ("A1", "mk5_rail_center.png", "Center Rail", "HRP-188", "2× (W1)"),
    ("A2", "mk5_rail_end.png", "Sym End Rail", "HRP-188", "4× (W1)"),
    ("A3", "mk5_splice_sleeve.png", "Splice Sleeve", "HRP-188", "4× (W1)"),
    ("A4", "mk5_front_bumper.png", "Front Bumper", "HRP-188", "1× (W1)"),
    ("A5", "mk5_outrigger_bracket.png", "Outrigger Brkt", "HRP-188", "4× (W1)"),
    ("A6", "mk5_b_pillar.png", "B-Pillar", "HRP-188", "2× (W3)"),
    ("A7", "mk5_harness_bar.png", "Harness Bar", "HRP-188", "1× (W3)"),
    ("A8", "mk5_spring_hanger.png", "Spring Hanger", "HRP-188", "8× (W1)"),
    ("A9", "mk5_shackle_strap.png", "Shackle Strap", "HRP-188", "8× (W1)"),
    ("A10", "mk5_shock_tower.png", "Shock Tower", "HRP-188", "4× (W1)"),
    ("A11", "mk5_dump_hinge.png", "Dump Hinge", "HRP-188", "2× (W2)"),
    ("A12", "mk5_bed_rail.png", "Bed Tilt Rail", "HRP-188", "2× (W2)"),
    ("A13", "mk5_actuator_clevis.png", "Actuator Clevis", "HRP-188", "2× (W2)"),
    ("B1", "mk5_crossmember.png", "Crossmember", "CRS-135", "7× (W1)"),
    ("B2", "mk5_cowl_brace.png", "Cowl Brace", "CRS-135", "1× (W1)"),
    ("B3", "mk5_steering_saddle.png", "55.8° Saddle", "CRS-135", "2× (W1)"),
    ("B4", "mk5_pedal_tray.png", "Pedal Tray", "CRS-135", "1× (W1)"),
    ("B5", "mk5_seat_pedestal.png", "Seat Pedestal", "CRS-135", "2× (W1)"),
]

SCS_ITEMS_PG3 = [
    ("B6", "mk5_battery_tray.png", "Battery Tray", "CRS-135", "1× (W1)"),
    ("B7", "mk5_electronics_tray.png", "Elec Tray", "CRS-135", "1× (W1)"),
    ("B8", "mk5_rocker_sill.png", "Rocker Sill", "CRS-135", "2× (W3)"),
    ("B9", "mk5_a_pillar.png", "1-Pc A-Pillar", "CRS-135", "2× (W3)"),
    ("B10", "mk5_roof_side_rail.png", "Roof Side Rail", "CRS-135", "2× (W3)"),
    ("B11", "mk5_nose_side_panel.png", "Nose Side Panel", "CRS-135", "2× (W1)"),
    ("B12", "mk5_bed_crossmember.png", "Bed Crossmem", "CRS-135", "4× (W2)"),
    ("B13", "mk5_bed_gate_pivot.png", "Gate Pivot", "CRS-135", "6× (W2)"),
    ("B14", "mk5_bed_gate_arm.png", "Gate Arm (6×)", "CRS-135", "6× (W2)"),
    ("C1", "mk5_dash_panel.png", "Folded Dash", "ALU-125", "1× (W1)"),
    ("C2", "mk5_bed_headache_wall.png", "Headache Wall", "ALU-125", "1× (W2)"),
    ("C3", "mk5_bed_side_wall.png", "Bench Side Wall", "ALU-125", "2× (W2)"),
    ("C4", "mk5_schenk_tailgate.png", "SCHENK Gate", "ALU-125", "1× (W2)"),
    ("C5", "mk5_rear_bulkhead.png", "Rear Bulkhead", "ALU-125", "1× (W3)"),
    ("C6", "mk5_rear_header_schenk.png", "SCHENK Header", "ALU-125", "1× (W3)"),
    ("C7", "mk5_roof_panel.png", "1-Pc Roof Panel", "ALU-125", "1× (W3)"),
    ("C8", "mk5_sloped_hood.png", "5.4° Hood", "ALU-125", "1× (W3)"),
    ("C9", "mk5_louvered_grille.png", "Louver Grille", "ALU-125", "1× (W3)"),
]

FEA_CARDS = [
    (
        "fea_mk5_bed_rail_stress.png",
        "Dump Bed Tilt Rail (HRP-188)",
        "2,224 N (500 lb) + 3g",
        "115.1 MPa",
        "250 MPa",
        "2.17 PASS",
        "0.50 mm",
        "Integral 9/16\" dump pivot + crossmembers",
    ),
    (
        "fea_mk5_outrigger_bracket_stress.png",
        "Cab Outrigger Bracket (HRP-188)",
        "1,000 N Vert + 400 N Lat + 3g",
        "93.6 MPa",
        "250 MPa",
        "2.67 PASS",
        "1.07 mm",
        "Zero FEA warnings · 2×2 Grade-8 rail grid",
    ),
    (
        "fea_mk5_b_pillar_stress.png",
        "Vertical B-Pillar Portal (HRP-188)",
        "1,000 N Vert + 450 N Lat",
        "108.6 MPa",
        "250 MPa",
        "2.30 PASS",
        "0.33 mm",
        "Tied at outrigger, bulkhead, harness & header",
    ),
    (
        "fea_mk5_spring_hanger_stress.png",
        "4-Corner Spring Hanger (HRP-188)",
        "5,880 N (~3g Bump)",
        "66.1 MPa",
        "250 MPa",
        "3.78 PASS",
        "0.04 mm",
        "Zero FEA warnings · 8× identical hangers",
    ),
    (
        "fea_mk5_bed_gate_arm_stress.png",
        "Swing-Out Workbench Gate Arm (CRS-135)",
        "667 N (150 lb/Arm · 300 lb/Side)",
        "104.7 MPa",
        "250 MPa",
        "2.39 PASS",
        "0.40 mm",
        "Zero FEA warnings · clear-deck under-bed support",
    ),
    (
        "fea_mk5_actuator_clevis_stress.png",
        "1-Pc Dump Actuator Clevis (HRP-188)",
        "4,442 N (1,000 lbf) Double-Shear",
        "203.7 MPa*",
        "250 MPa",
        "1.23 OK*",
        "0.04 mm",
        "*Peak at bend fixture edge; ear/pin body ~30–50 MPa",
    ),
]

WEEKENDS = [
    {
        "num": 1,
        "accent": "#FF6B00",
        "tag": "PHASE 1 · WEEKENDS 1–2 · DRIVEABLE, STOPPABLE ZERO-TELESPAR MULE",
        "title": "3-MODULE BOLTED CHASSIS, STRAIGHT STEERING & 4-CORNER LEAF SUSPENSION",
        "goal": "Bolt all Phase-1 SendCutSend parts with zero saw cuts and zero drilling: 3-module HRP-188 ladder frame, 4 identical leaf/12\" shock corners, solid front disc beam axle, straight 1-U-joint 3/4\"-DD steering column on 55.8° saddles, 5 kW rear e-axle, 48V 105Ah pack & HV safety.",
        "cuts": [
            ("A1/2/3", "2+4+4×", "HRP-188 (3/16\")", "Center/End Ladder Rails (`760/960 mm`) + 4× 8-Bolt Splices"),
            ("B1–B7", "14×", "CRS-135 (10 ga)", "7× Crossmembers, Cowl Brace, 2× Saddles, Pedal/Batt/Elec Trays"),
            ("B11/C1", "2+1×", "CRS / ALU-125", "Nose Side Stanchions & Slotted Instrument Dash"),
        ],
        "kit": [
            "SCS Phase 1 (53 pcs): A1(2), A2(4), A3(4), A4(1), A5(4), A8(8), A9(8), A10(4), B1(7), B2(1), B3(2), B4(1), B5(2), B6(1), B7(1), B11(2), C1(1)",
            "Suspension & Brakes: 4× 25-1/4\" 4-leaf springs (`620 mm`), 4× 12\" (`305 mm`) shocks, solid front beam disc kit + rear drum e-axle",
            "Simplest Straight Steering: `30\"` `3/4\"-DD` shaft (`719.8 mm` installed, `0.00°` yaw), 2× `3/4\"` flange bearings, 1× `3/4\"-DD` U-joint",
            "HV & Plywood: 48V 5 kW E-Axle, 105Ah LiFePO4, Contactor/Pre-charge/E-Stop, `3/4\"` ripped cab floor + 22×10-10 wheels",
        ],
        "steps": [
            {
                "num": "1.1",
                "title": "Bolt 3-Module HRP-188 Ladder Frame, Outriggers & Spring Hangers",
                "img": "w1_01_frame.png",
                "parts": [
                    ("A1/A2", "Center+End Rails", "2+4×"),
                    ("A3/A4", "Splice+Bumper", "4+1×"),
                    ("B1/A5", "Cross+Outrigger", "7+4×"),
                    ("A8", "Spring Hangers", "8×"),
                ],
                "actions": [
                    "Assemble `2×` A1 center rails (`760 mm`) and `4×` A2 end rails (`960 mm`) on level stands using `4×` A3 inner splice sleeves & `32×` `3/8\"` Grade-8 bolts (`35 ft-lb`).",
                    "Drop all `7×` B1 `CRS-135` crossmembers (`-1320, -1140, -560, -276, +276, +1140, +1320`) coaxially into rail flange holes (`1/4\"` / `3/8\"` bolts).",
                    "Bolt `4×` A5 full-depth cab outrigger brackets coaxially onto the `2×2` side rail web grids (`-181/-157` & `594/618`) and `8×` A8 spring hangers (`620 mm` spans).",
                    "Bolt flush A4 `HRP-188` front recovery bumper over `X=1320` crossmember & nose rail tips.",
                ],
                "tip": "ALL COAXIAL, ZERO TELESPAR: All `7` B1 crossmembers and `8` A8 spring hangers drop cleanly into pre-lasered bores (`<= 0.014 mm` error).",
            },
            {
                "num": "1.2",
                "title": "Hang Matched 4-Corner Leaf Springs, 12\" Shocks & 5 kW Rear E-Axle",
                "img": "w1_02_rear_axle.png",
                "parts": [
                    ("K1a", "48V 5 kW E-Axle", "1×"),
                    ("A9/A10", "Shackle+Tower", "8+4×"),
                    ("SP1", "25-1/4\" Leaf", "2× rear"),
                    ("SH1", "12\" Coil Shock", "2× rear"),
                ],
                "actions": [
                    "Press nylon eye bushings + steel sleeves into `25-1/4\"` 4-leaf springs; bolt front eyes & `9/16\"` A9 double shackle straps into `620.0 mm` rear A8 hangers.",
                    "Clamp `48V 5 kW` differential e-axle (motor forward) atop leaf packs with U-bolt plates and bolt `2×` A10 shock towers to outer rear rail webs.",
                    "Hang matched `12\"` (`304.5 mm` eye-to-eye) shocks between axle plates & A10 towers and install rubber axle bump stops.",
                    "Connect center ratcheting handbrake lever & rear drum equalizer pull cables.",
                ],
                "tip": "IDENTICAL 4-CORNER PARTS: Rear and front use the exact same `25-1/4\"` trailer springs, `9/16\"` shackle straps (`A9`), hangers (`A8`), and `12\"` shocks (`A10`).",
            },
            {
                "num": "1.3",
                "title": "Bolt Solid Front Disc Beam Axle, Front Leaves & Hydraulic Brake Lines",
                "img": "w1_03_front_clip.png",
                "parts": [
                    ("FA1", "Solid Beam Axle", "1×"),
                    ("BR1", "Disc Caliper Kit", "1×"),
                    ("B4/BR2", "PedalTray+MC", "1+1×"),
                    ("RK1", "Rack & Tie Rod", "1×"),
                ],
                "actions": [
                    "Hang front pair of `25-1/4\"` 4-leaf springs + A9 shackles into front A8 hangers (`620.0 mm` span) and mount `12\"` front shocks to front A10 towers.",
                    "U-bolt the golf-cart solid front beam axle beneath the leaf packs; install kingpin uprights, `4×4\"` hubs, slotted disc rotors & hydraulic calipers.",
                    "Bolt golf-cart steering rack & pinion + drag link/tie rod squarely behind front beam.",
                    "Bolt B4 `CRS-135` pedal tray across front chassis bays (`X = 722`), mount floor hydraulic master cylinder (`Y=318`) & throttle, and plumb AN-3 front brake tee/hoses.",
                ],
                "tip": "BRAKE GATE FIRST: Bleed front hydraulic calipers (`DOT 3/4`) and verify both rear drum cables lock squarely before electrifying drivetrain.",
            },
            {
                "num": "1.4",
                "title": "Fit Straight 3/4\"-DD Steering Column, Nose Stanchions, 105Ah Pack & Mule Rollout",
                "img": "w1_04_power_drive_mule.png",
                "parts": [
                    ("ST1", "3/4\"-DD Col+U", "1 set"),
                    ("B2/B3", "Cowl+55.8°Sad", "1+2×"),
                    ("B6/K2", "Tray+105Ah", "1+1×"),
                    ("B11/C1", "Nose+Dash", "2+1×"),
                ],
                "actions": [
                    "Bolt B11 nose side panels and B2 structural cowl brace (`X=602`) onto front ladder rails; mount C1 slotted dash behind cowl.",
                    "Bolt upper & lower B3 `55.8°` saddles (`C1` dash bottom shelf & `B4` pedal tray) + `2×` `3/4\"` flange bearings coaxially at `Y = +250.0 mm` (`0.00°` lateral yaw).",
                    "Slip straight `719.8 mm` (`28.34\"`) `3/4\"-DD` shaft through C1 slotted dash & both bearings into **one single `3/4\"-DD` U-joint** on the rack spline; fit `13\"` wheel.",
                    "Drop `48V 105Ah` pack + EPDM liners into B6 tray; bolt B7 electronics tray (`X=-560..-276`), B5 seat pedestals, sliders, seats, ripped plywood floor & `22\"` wheels.",
                ],
                "tip": "STRAIGHT LINE SIMPLICITY: With `0.00°` lateral yaw (`Y=+250` everywhere), the steering shaft drops through both saddles in a single straight line to `1` U-joint.",
            },
        ],
        "milestone_title": "PHASE 1 GATE · STRAIGHT STEERING, 4-WHEEL BRAKES & MULE SHAKEDOWN",
        "milestone_img": "w1_milestone_mule.png",
        "checks": [
            "Spin `13\"` wheel full `±20°` lock-to-lock: zero U-joint bind (`28.34\"` straight column) and clean tire clearance to front springs & B11 panels.",
            "Test `15 mph` emergency stop with front hydraulic discs + motor regen cutoff, and confirm center handbrake holds both rear drums on a slope.",
            "Confirm E-stop button drops `200A` contactor immediately and check `32×` rail splice bolts (`35 ft-lb`) before unboxing Phase 2.",
        ],
    },
    {
        "num": 2,
        "accent": "#007A6E",
        "tag": "PHASE 2A · WEEKEND 3 · 0-TELESPAR GATE-ARM WORKBENCH DUMP BED",
        "title": "FORMED SENDCUTSEND TILT BED & 6 UNDER-DECK WORKBENCH ARMS",
        "goal": "Assemble a 100% Telespar-free, post-free SendCutSend dump bed (`A11–A13`, `B12–B14`, `C2–C4`), wire the `12V 2,000 lb 8\"` dump actuator, bolt flush `2\"`-pitch workbench walls, and install `6` under-deck swing-out steel gate arms.",
        "cuts": [
            ("PLY1", "1× 43.86\"×43.86\"", "3/4\" Marine Ply", "Dump bed deck ripped straight from 4'×8' sheet (`1,114 × 1,114 mm`)"),
            ("HDPE1", "2× 42.2\"×11.6\"", "1/4\" White HDPE", "Side workbench inner tabletops (`1,072 × 294 mm`) + `4'` hinges"),
        ],
        "kit": [
            "SCS Phase 2A (26 pcs): A11(2 Dump Hinges), A12(2 Bed Tilt Rails), A13(2 Actuator Clevises), B12(4 Bed Crossmembers), B13(6 Gate Pivots), B14(6 Gate Arms), C2(1 Headache Wall), C3(2 Bench Side Walls), C4(1 SCHENK Tailgate)",
            "Actuator & Latches: 12V 2,000 lb 8\" Stroke Actuator (`17.03\"` closed / `7.66\"` stroke), Rocker Switch, 4× Exterior Stainless Draw Latches",
            "Hardware: 2× `9/16\"` dump pivot bolts, 6× `3/8\"×2\"` stainless gate-arm pivot bolts w/ nylon washers, `3× 43\"` 2\"-pitch continuous SS piano hinges",
        ],
        "steps": [
            {
                "num": "2.1",
                "title": "Bolt Formed Tilt Rails, 4 Bed Crossmembers, Actuator & Deck",
                "img": "w2_01_bed_stack.png",
                "parts": [
                    ("A11/A12", "Hinge+BedRails", "2+2×"),
                    ("B12", "Bed Crossmem", "4×"),
                    ("A13/K6", "Clevis+8\" Act", "2+1×"),
                    ("C2/PLY1", "Headache+Deck", "1+1×"),
                ],
                "actions": [
                    "Bolt `2×` A11 dump hinges (`X=-1265`) onto rear ladder rails and `1×` A13 actuator U-clevis under B1 crossmember #2 (`X=-560`).",
                    "Assemble the `2×` A12 `76 mm` `HRP-188` bed rails with `4×` B12 `CRS-135` crossmembers (`-1235, -930, -560, -268`) and bolt second A13 clevis beneath `X=-930`.",
                    "Pin A12 pivot bores into A11 hinges with `9/16\"` Grade-8 bolts, bolt the `43.86\"×43.86\"` plywood deck & C2 headache wall, and pin the `8\"` actuator.",
                ],
                "tip": "ZERO NOTCHING, ZERO TELESPAR: All `4` crossmembers bolt coaxially into top/bottom A12 flanges — stiffer and lighter than tube.",
            },
            {
                "num": "2.2",
                "title": "Mount Closed-Corner Side Walls, 2\" Hinges & SCHENK Tailgate",
                "img": "w2_02_walls_tailgate.png",
                "parts": [
                    ("C3/C4", "Walls+SCHENK Gate", "2+1×"),
                    ("HDPE1", "1/4\" White Tops", "2×"),
                    ("H1", "2\" SS Hinges", "3×"),
                    ("L4", "Corner Latches", "4×"),
                ],
                "actions": [
                    "Bolt `1/4\"` white HDPE tabletop liners inside both C3 side walls using pre-lasered `1/4\"` web bores.",
                    "Attach `43.31\"` (`1100 mm`) C3 side walls and `43.46\"` (`1104 mm`) C4 `SCHENK` tailgate flush to bed deck perimeter with `2\"`-pitch stainless piano hinges.",
                    "Mount front draw latches on C2 headache wall edges and rear draw latches on C3 side wall outer corners so corners lock tightly with zero rear corner posts.",
                ],
                "tip": "FLUSH CLEAN BACK: Because C3 & C4 meet directly with exterior spring draw latches, no corner posts obstruct rear loading or workbench wrap-around!",
            },
            {
                "num": "2.3",
                "title": "Install All 6 Under-Deck Swing-Out Steel Gate Arms (No Cables)",
                "img": "w2_03_workbench_open.png",
                "parts": [
                    ("B13", "Under-Deck Pivots", "6×"),
                    ("B14", "205mm Gate Arms", "6×"),
                    ("PV1", "3/8\"×2\" SS Bolts", "6×"),
                ],
                "actions": [
                    "Bolt `4×` B13 `CRS-135` U-pivots under left/right deck edges (`X=-335, -1175, Y=±530`) and `2×` B13 rear pivots between A12 rails (`X=-1332, Y=±250`).",
                    "Slip `6×` B14 `38 mm` C-channel arms (`205 mm` long, `Z=620.5..658.5 mm`) into B13 clevises with nylon washers and torque `3/8\"` vertical pivot bolts snug-free.",
                    "Swing all `6` arms `90°` outward underneath opened C3 worktops & C4 tailgate (`187 mm` support reach); verify zero fender rub & stow flat under deck when finished.",
                ],
                "tip": "UNOBSTRUCTED TABLETOP: Arms stow completely inside the bed shadow (`Z=620.5 mm`, above rear fenders!) and swing under the leaves so the bench top stays 100% open.",
            },
            {
                "num": "2.4",
                "title": "Live 40° Electric Dump Cycle & Gate-Arm Workbench Sign-Off",
                "img": "w2_04_dump_live.png",
                "img2": "w2_milestone_bed.png",
                "parts": [
                    ("SW1", "Dump Rocker", "1×"),
                    ("HITCH", "2\" Step Hitch", "1×"),
                ],
                "actions": [
                    "Ensure all `6` B14 gate arms are swung to `0°` STOWED under the deck, release rear corner draw latches, and flip dash rocker to run `0° → 40° → 0°` dump.",
                    "Verify `7.66\"` actuator stroke reaches `40°` smoothly (`0` interference between B12 #0 crossmember at `-1235` & A11 hinges) and bolt rear `2\"` step hitch.",
                ],
                "tip": "STOW BEFORE DUMP: Always swing all `6` B14 support arms flat (`0°`) under the bed deck before running full `40°` tilt cycles.",
            },
        ],
        "milestone_title": "PHASE 2A CHECKPOINT · CLEAR-DECK GATE-ARM WORKBENCH & 40° DUMP",
        "milestone_img": "w2_milestone_bed.png",
        "checks": [
            "Deploy all `6` under-deck B14 gate arms and load-check left/right worktops (`300 lb/side` verified `SF=2.39`) with zero posts or overhead cables.",
            "Confirm full `0°–90°` swing clearance on all `6` arms (`Z=620.5 mm` clears `fender_rl/rr` throughout travel) and smooth `40°` dump stroke.",
        ],
    },
    {
        "num": 3,
        "accent": "#1B4F72",
        "tag": "PHASE 2B · WEEKENDS 4–5 · STEEL CAB PORTAL, 1-PC ROOF & 12-GAL FRUNK",
        "title": "1-PC CAB PILLARS, HARNESS BAR, HALF WINDSHIELD & 5.4° HOOD",
        "goal": "Bolt up the full SendCutSend cab cage (`A6–A7`, `B8–B10`, `C5–C7` + clamp half-windshield + `20\"` roof lightbar) and finish the front storage frunk (`12-gal` Husky tote + `5.4°` sloped `ALU-125` hood + `4×` fender flares).",
        "cuts": [
            ("PLY2", "1× 15.1\"×19.8\"", "3/4\" Marine Ply", "Frunk tote support shelf (`384 × 504 mm`) bolted between rails"),
        ],
        "kit": [
            "SCS Phase 2B (14 pcs): A6(2 B-Pillars), A7(1 Harness Bar), B8(2 Rocker Sills), B9(2 1-Pc A-Pillars), B10(2 Roof Side Rails), C5(1 Rear Bulkhead), C6(1 SCHENK Header), C7(1 Roof Panel), C8(1 5.4° Sloped Hood), C9(1 Louvered Grille)",
            "Cab & Frunk Extras: Clamp-On Poly Half-Windshield, 2× 3-Pt SAE Seatbelts (`7/16\"-20`), Husky `12-Gal` Waterproof Tote, `20\"` Lightbar, 4×` LEDs & Molded Fender Flares",
        ],
        "steps": [
            {
                "num": "3.1",
                "title": "Bolt B8 Rocker Sills, B9/A6 Pillars, A7 Harness Bar & C7 1-Pc Roof",
                "img": "w3_01_sheetmetal_cab.png",
                "parts": [
                    ("B8/B9", "Sills+1-Pc A-Pil", "2+2×"),
                    ("A6/A7", "B-Pil+Harness", "2+1×"),
                    ("C5/C6", "Bulkhead+Hdr", "1+1×"),
                    ("C7", "1-Pc Roof", "1×"),
                ],
                "actions": [
                    "Bolt `2×` B8 `CRS-135` rocker sills along left/right doorways and bolt `2×` A6 `HRP-188` vertical B-pillars coaxially into rear outrigger pockets.",
                    "Tie A6 pillars together with A7 `HRP-188` harness bar (`Z=1146`), C5 solid bulkhead, and C6 `SCHENK` cutout header; anchor 3-pt SAE belts (`7/16\"-20`).",
                    "Bolt `2×` 1-piece `10°` B9 A-pillars from front outriggers & B2 cowl brace up to `2×` B10 roof side rails and drop C7 `ALU-125` canopy roof panel on top.",
                    "Mount `20\"` LED roof lightbar on front C7 brow and clamp polycarbonate half-windshield squarely onto B9 A-pillars.",
                ],
                "tip": "ALL COAXIAL CAB JOINTS: `A5` outriggers (`SF=2.67`) and `A6` B-pillars (`SF=2.30`) share pre-lasered `3/8\"` grids — zero field drilling.",
            },
            {
                "num": "3.2",
                "title": "Fit 12-Gal Husky Tote, C9 Louvered Grille, C8 5.4° Hood & Fender Flares",
                "img": "w3_02_hood_cheeks_winch.png",
                "parts": [
                    ("C8/C9", "Hood+Grille", "1+1×"),
                    ("KT1", "12-Gal Tote+Ply", "1+1×"),
                    ("FL1", "4× Arch Flares", "4×"),
                    ("LT1", "Lights+Latches", "2+2×"),
                ],
                "actions": [
                    "Drop `15.1\"×19.8\"` plywood shelf (`Y=-45 mm`) into front frame bay next to steering shaft and nest the `12-gal` waterproof Husky tote inside.",
                    "Bolt C9 louvered SCHENK nose grille + `4\"` round LED headlights across B11 nose side panels.",
                    "Hinge `5.4°` sloped C8 aluminum hood atop B2 cowl brace (`Z=886`, `2\"` SS piano hinge pitch), attach orange pull handle & rubber T-latches.",
                    "Bolt `4×` black molded poly fender flares over rear and front wheel arches and complete torque check across all `93` SendCutSend parts.",
                ],
                "tip": "CLEAN FRUNK PACKAGING: Passenger-offset `12-gal` Husky tote avoids steering shaft `Y=+250 mm` cleanly while C8 hood swings `56°` open.",
            },
        ],
        "milestone_title": "SCHENK MK 5 TURNKEY DELIVERY · ZERO GHOST PARTS, ZERO POSTS",
        "milestone_img": "w3_milestone_complete.png",
        "checks": [
            "Open & close C8 `5.4°` hood smoothly over `12-gal` tote; verify headlights, `20\"` roof lightbar, brake lights & dash E-stop.",
            "Pull-test 3-point seatbelts on A7 `7/16\"-20` anchors and verify clear 3-sided workbench deployment & `40°` electric dump.",
            "Retain FEA dossier notes: CalculiX 2.23 elastic static checks verify structural yield margins (`SF 2.17–3.78`), not certified DOT/OSHA ROPS rollover ratings.",
        ],
    },
]


def render_page_foot(num: int, total: int, label: str = "SCHENK MK 5 · Schenk Light Industry CORP") -> str:
    return f'<footer class="page-foot"><span>{label}</span><span>Page {num} / {total}</span></footer>'


def _build_scs_cards(items):
    cards = []
    for code, fname, label, sku, qty in items:
        w_cls = "w1" if "(W1" in qty else ("w2" if "(W2" in qty else "w3")
        cards.append(
            f"""
            <div class="part-card">
              <div class="part-head"><span class="code">{code}</span><span class="qty {w_cls}">{qty}</span></div>
              <img src="{img_uri(fname)}" alt="{label}">
              <div class="part-name">{label}</div>
              <div class="part-sku">{sku}</div>
            </div>
            """
        )
    return "".join(cards)


def main():
    scs_cards_pg2 = _build_scs_cards(SCS_ITEMS_PG2)
    scs_cards_pg3 = _build_scs_cards(SCS_ITEMS_PG3)

    fea_cards_html = []
    for img_f, title, load_str, vm, yld, sf, disp, note in FEA_CARDS:
        fea_cards_html.append(
            f"""
            <div class="fea-card">
              <div class="fea-top"><span class="fea-title">{title}</span><span class="fea-sf">SF {sf}</span></div>
              <img src="{img_uri(img_f)}" alt="{title}">
              <div class="fea-meta">
                <div><b>Load:</b> {load_str}</div>
                <div><b>Stress:</b> {vm} / {yld} &nbsp;|&nbsp; <b>Disp:</b> {disp}</div>
                <div class="fea-note">{note}</div>
              </div>
            </div>
            """
        )

    TOTAL_PAGES = 20
    pnum = 5
    weekend_sections = []

    for w in WEEKENDS:
        cut_rows = "".join(
            f'<tr><td><span class="badge">{ref}</span></td><td><b>{qty}</b></td><td>{sz}</td><td>{use}</td></tr>'
            for ref, qty, sz, use in w["cuts"]
        )
        kit_lis = "".join(f"<li>{k}</li>" for k in w["kit"])
        weekend_sections.append(
            f"""
            <section class="page wk-intro">
              <div class="wk-banner" style="background:{w['accent']};">
                <div class="wk-tag">{w['tag']}</div>
                <div class="wk-title">STAGE {w['num']}: {w['title']}</div>
              </div>
              <p class="wk-goal">{w['goal']}</p>
              <div class="wk-grid">
                <div class="wk-box">
                  <h3>Stage {w['num']} Sub-Kit Summary</h3>
                  <table class="cut-table">
                    <thead><tr><th>Ref</th><th>Qty / Dim</th> Stock</th><th>Location</th></tr></thead>
                    <tbody>{cut_rows}</tbody>
                  </table>
                </div>
                <div class="wk-box">
                  <h3>Staging Table (Ready Before Assembly)</h3>
                  <ul class="kit-list">{kit_lis}</ul>
                  <div class="zero-pill">1-VENDOR SENDCUTSEND · 0 TELESPAR · 0 SAW CUTS</div>
                </div>
              </div>
              <div class="wk-preview">
                <div class="wk-prev-hdr">STAGE {w['num']} TARGET RESULT</div>
                <img src="{img_uri(w['milestone_img'])}" alt="Stage {w['num']} Milestone">
              </div>
              {render_page_foot(pnum, TOTAL_PAGES, f"STAGE {w['num']} · {w['title']}")}
            </section>
            """
        )
        pnum += 1

        for st in w["steps"]:
            badges = "".join(
                f'<div class="step-part"><span class="sp-code">{c}</span><span class="sp-lbl">{l}</span><span class="sp-qty">{q}</span></div>'
                for c, l, q in st["parts"]
            )
            if "img2" in st:
                imgs_html = f"""
                <div class="fig-dual">
                  <div class="fig-sub"><div class="sub-tag">A · 40° LIVE DUMP TEST</div><img src="{img_uri(st['img'])}" alt="Dump"></div>
                  <div class="fig-sub"><div class="sub-tag">B · CLEAR 3-SIDE WORKBENCH</div><img src="{img_uri(st['img2'])}" alt="Workbench"></div>
                </div>
                """
            else:
                imgs_html = f'<div class="fig-wrap"><img src="{img_uri(st["img"])}" alt="Step {st["num"]}"></div>'
            acts = "".join(
                f'<li><span class="bul" style="background:{w["accent"]};">{i}</span><span>{txt}</span></li>'
                for i, txt in enumerate(st["actions"], 1)
            )
            weekend_sections.append(
                f"""
                <section class="page step-page">
                  <header class="step-header">
                    <div class="step-num-block">
                      <div class="step-num" style="color:{w['accent']};">{st['num']}</div>
                      <div>
                        <div class="step-wk">STAGE {w['num']} · {w['title']}</div>
                        <div class="step-title">{st['title']}</div>
                      </div>
                    </div>
                    <div class="step-parts-box">{badges}</div>
                  </header>
                  {imgs_html}
                  <div class="step-footer">
                    <ul class="action-list">{acts}</ul>
                    <div class="ikea-tip"><span class="tip-badge">!</span><span>{st['tip']}</span></div>
                  </div>
                  {render_page_foot(pnum, TOTAL_PAGES, f"STAGE {w['num']} · STEP {st['num']}")}
                </section>
                """
            )
            pnum += 1

        chk_lis = "".join(f'<li><span class="chk-box">☐</span><span>{c}</span></li>' for c in w["checks"])
        weekend_sections.append(
            f"""
            <section class="page mile-page">
              <div class="mile-hdr" style="border-color:{w['accent']};">
                <span class="mile-badge" style="background:{w['accent']};">CHECKPOINT</span>
                <h2>{w['milestone_title']}</h2>
              </div>
              <div class="fig-wrap mile-fig"><img src="{img_uri(w['milestone_img'])}" alt="Milestone"></div>
              <div class="chk-card">
                <h3>Sign-Off Gate Before Proceeding:</h3>
                <ul class="chk-list">{chk_lis}</ul>
              </div>
              {render_page_foot(pnum, TOTAL_PAGES, f"STAGE {w['num']} SIGN-OFF")}
            </section>
            """
        )
        pnum += 1

    assert pnum - 1 == TOTAL_PAGES, f"Expected {TOTAL_PAGES}, got {pnum - 1}"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>SCHENK Mk 5 — Gated Assembly Instructions | Schenk Light Industry CORP</title>
<style>
  @page {{ size: letter portrait; margin: 0.35in; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    color: #111111; background: #ffffff;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  .page {{
    width: 7.8in; height: 10.25in; margin: 0 auto 16px auto;
    padding: 14px 16px 12px 16px; border: 1.5px solid #111111; background: #ffffff;
    display: flex; flex-direction: column; justify-content: space-between;
    page-break-after: always; break-after: page;
  }}
  .page:last-child {{ page-break-after: auto; break-after: auto; }}
  @media print {{ .page {{ border: 1.5px solid #111111; margin: 0; width: 100%; height: 10.25in; }} }}

  .cover-top {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 4px solid #111111; padding-bottom: 7px; }}
  .brand-title {{ font-size: 44px; font-weight: 900; letter-spacing: 2px; line-height: 0.95; }}
  .brand-sub {{ font-size: 10.5px; font-weight: 800; color: #FF6B00; text-transform: uppercase; letter-spacing: 0.6px; margin-top: 4px; }}
  .cover-meta {{ text-align: right; font-size: 9.5px; font-weight: 700; line-height: 1.38; }}
  .cover-hero {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 4px 0; }}
  .cover-hero img {{ max-width: 100%; max-height: 5.15in; object-fit: contain; }}
  .roadmap-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 7px; }}
  .rm-card {{ border: 1.5px solid #111111; padding: 6px 8px; background: #fafafa; }}
  .rm-tag {{ font-size: 8.5px; font-weight: 900; color: #fff; padding: 2px 5px; display: inline-block; margin-bottom: 3px; }}
  .rm-title {{ font-size: 10.2px; font-weight: 900; text-transform: uppercase; }}
  .rm-desc {{ font-size: 8.5px; color: #333; margin-top: 2px; line-height: 1.24; }}
  .icon-strip {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; border-top: 2px solid #111111; padding-top: 7px; }}
  .icon-box {{ border: 1.25px solid #111111; padding: 4px 3px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 2px; }}
  .icon-label {{ font-size: 8.2px; font-weight: 800; text-transform: uppercase; line-height: 1.12; }}

  .inv-header {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 3px solid #111111; padding-bottom: 4px; margin-bottom: 6px; }}
  .inv-header h2 {{ font-size: 14.5px; font-weight: 900; }}
  .inv-grid-6 {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; margin-bottom: 7px; }}
  .part-card {{ border: 1.1px solid #111111; padding: 4px 5px; display: flex; flex-direction: column; align-items: center; justify-content: space-between; height: 112px; }}
  .part-head {{ width: 100%; display: flex; justify-content: space-between; font-size: 8px; font-weight: 900; }}
  .qty {{ color: #fff; padding: 1px 4px; font-size: 7.2px; }}
  .qty.w1 {{ background: #FF6B00; }}
  .qty.w2 {{ background: #007A6E; }}
  .qty.w3 {{ background: #1B4F72; }}
  .part-card img {{ width: 100%; height: 64px; object-fit: contain; }}
  .part-name {{ font-size: 8px; font-weight: 800; text-align: center; line-height: 1.08; }}
  .part-sku {{ font-size: 7px; color: #555; font-weight: 700; }}
  .hw-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-bottom: 6px; }}
  .hw-card {{ border: 1.3px solid #111111; padding: 5px 7px; display: flex; align-items: center; gap: 6px; }}
  .hw-info {{ font-size: 8.3px; line-height: 1.24; }}
  .hw-info b {{ font-size: 9px; display: block; }}
  .cut-box {{ border: 1.5px solid #111111; padding: 6px 9px; font-size: 8.7px; line-height: 1.32; background: #FFF8EC; }}
  .cut-box h3 {{ font-size: 9.4px; font-weight: 900; text-transform: uppercase; margin-bottom: 2px; }}

  .fea-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; flex: 1; margin: 4px 0; }}
  .fea-card {{ border: 1.4px solid #111; padding: 5px 7px; display: flex; flex-direction: column; justify-content: space-between; }}
  .fea-top {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #ddd; padding-bottom: 3px; }}
  .fea-title {{ font-size: 9.6px; font-weight: 900; }}
  .fea-sf {{ background: #007A6E; color: #fff; font-size: 8.6px; font-weight: 900; padding: 1.5px 6px; }}
  .fea-card img {{ width: 100%; height: 118px; object-fit: contain; }}
  .fea-meta {{ font-size: 8.2px; line-height: 1.25; background: #f7f7f7; padding: 3px 5px; border: 1px solid #ddd; }}
  .fea-note {{ font-weight: 800; color: #111; margin-top: 1px; }}
  .fea-foot-note {{ background: #FFDA1A; border: 1.4px solid #111; padding: 5px 8px; font-size: 8.5px; font-weight: 800; line-height: 1.26; }}

  .wk-banner {{ color: #fff; padding: 9px 13px; border: 2px solid #111; }}
  .wk-tag {{ font-size: 9px; font-weight: 900; letter-spacing: 0.7px; opacity: 0.95; }}
  .wk-title {{ font-size: 17px; font-weight: 900; margin-top: 2px; }}
  .wk-goal {{ font-size: 9.8px; font-weight: 600; line-height: 1.3; margin: 6px 0; }}
  .wk-grid {{ display: grid; grid-template-columns: 1.02fr 0.98fr; gap: 9px; }}
  .wk-box {{ border: 1.4px solid #111; padding: 6px 8px; }}
  .wk-box h3 {{ font-size: 9.8px; font-weight: 900; text-transform: uppercase; border-bottom: 1.5px solid #111; padding-bottom: 3px; margin-bottom: 4px; }}
  .cut-table {{ width: 100%; border-collapse: collapse; font-size: 8.4px; }}
  .cut-table th, .cut-table td {{ text-align: left; padding: 2.5px 3px; border-bottom: 1px solid #ddd; vertical-align: top; }}
  .badge {{ background: #111; color: #fff; font-weight: 900; padding: 1px 4px; font-size: 7.5px; }}
  .kit-list {{ font-size: 8.4px; line-height: 1.28; padding-left: 13px; }}
  .kit-list li {{ margin-bottom: 2.5px; }}
  .zero-pill {{ margin-top: 5px; background: #FFDA1A; border: 1.2px solid #111; padding: 3px 5px; font-size: 7.8px; font-weight: 900; text-align: center; }}
  .wk-preview {{ flex: 1; border: 1.4px solid #111; margin-top: 6px; padding: 4px; display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden; }}
  .wk-prev-hdr {{ width: 100%; font-size: 8.6px; font-weight: 900; background: #111; color: #fff; padding: 2px 6px; }}
  .wk-preview img {{ max-width: 100%; max-height: 3.3in; object-fit: contain; }}

  .step-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; border-bottom: 2.5px solid #111; padding-bottom: 5px; }}
  .step-num-block {{ display: flex; align-items: center; gap: 10px; }}
  .step-num {{ font-size: 42px; font-weight: 900; line-height: 0.9; }}
  .step-wk {{ font-size: 8.3px; font-weight: 900; color: #555; letter-spacing: 0.6px; }}
  .step-title {{ font-size: 14.5px; font-weight: 900; text-transform: uppercase; }}
  .step-parts-box {{ border: 1.3px solid #111; padding: 4px 6px; display: grid; grid-template-columns: repeat(2, auto); gap: 2px 8px; background: #f7f7f7; font-size: 8.3px; }}
  .step-part {{ display: flex; gap: 4px; align-items: center; white-space: nowrap; }}
  .sp-code {{ font-weight: 900; background: #111; color: #fff; padding: 1px 4px; font-size: 7.6px; }}
  .sp-qty {{ font-weight: 900; color: #333; }}
  .fig-wrap {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 4px 0; overflow: hidden; }}
  .fig-wrap img {{ max-width: 100%; max-height: 5.55in; object-fit: contain; }}
  .fig-dual {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 8px; padding: 6px 0; align-items: center; }}
  .fig-sub {{ border: 1.2px solid #111; height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 4px; }}
  .sub-tag {{ align-self: flex-start; font-size: 8.4px; font-weight: 900; background: #111; color: #fff; padding: 2px 5px; margin-bottom: 4px; }}
  .fig-sub img {{ max-width: 100%; max-height: 4.85in; object-fit: contain; }}
  .step-footer {{ border-top: 2px solid #111; padding-top: 5px; }}
  .action-list {{ list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 4px 12px; margin-bottom: 5px; }}
  .action-list li {{ display: flex; align-items: flex-start; gap: 5px; font-size: 9px; font-weight: 600; line-height: 1.2; }}
  .bul {{ min-width: 15px; height: 15px; border-radius: 50%; color: #fff; font-size: 8.4px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; margin-top: 1px; }}
  .ikea-tip {{ background: #FFDA1A; border: 1.4px solid #111; padding: 4px 7px; display: flex; align-items: center; gap: 7px; font-size: 8.8px; font-weight: 800; line-height: 1.2; }}
  .tip-badge {{ min-width: 16px; height: 16px; border-radius: 50%; background: #111; color: #FFDA1A; display: inline-flex; align-items: center; justify-content: center; font-weight: 900; font-size: 11px; }}

  .mile-hdr {{ display: flex; align-items: center; gap: 10px; border-bottom: 3.5px solid #111; padding-bottom: 6px; }}
  .mile-badge {{ color: #fff; font-size: 10px; font-weight: 900; padding: 4px 8px; letter-spacing: 0.7px; }}
  .mile-hdr h2 {{ font-size: 16px; font-weight: 900; }}
  .mile-fig img {{ max-height: 5.5in; }}
  .chk-card {{ border: 1.8px solid #111; background: #fafafa; padding: 9px 11px; }}
  .chk-card h3 {{ font-size: 11px; font-weight: 900; text-transform: uppercase; margin-bottom: 5px; }}
  .chk-list {{ list-style: none; display: flex; flex-direction: column; gap: 4.5px; }}
  .chk-list li {{ display: flex; align-items: flex-start; gap: 8px; font-size: 9.6px; font-weight: 700; line-height: 1.26; }}
  .chk-box {{ font-size: 13px; line-height: 1; }}
  .page-foot {{ display: flex; justify-content: space-between; font-size: 8px; font-weight: 700; color: #555; margin-top: 3px; }}
</style>
</head>
<body>

<!-- PAGE 1: COVER -->
<section class="page">
  <div class="cover-top">
    <div>
      <div class="brand-title">SCHENK MK 5</div>
      <div class="brand-sub">Schenk Light Industry CORP · 1-Vendor Sheet-Metal UTV · Straight Steering, 4-Leaf Axles &amp; Clear-Deck Bed</div>
    </div>
    <div class="cover-meta">
      <div>48V 5 kW RWD · 105Ah LiFePO4 · 4-Wheel Disc/Drum</div>
      <div>75.2" WB · 52.0" Track · 15.26" Clear · 2,795 × 1,581 × 1,695 mm</div>
      <div>36 SENDCUTSEND STEPs (93 PCS · 0 TELESPAR · 1 COLOR)</div>
    </div>
  </div>
  <div class="cover-hero">
    <img src="{img_uri('cover_hero.png')}" alt="SCHENK Mk 5">
  </div>
  <div class="roadmap-row">
    <div class="rm-card">
      <div class="rm-tag" style="background:#FF6B00;">PHASE 1 · PAGES 5–10</div>
      <div class="rm-title">Driveable, Stoppable Mule</div>
      <div class="rm-desc">3-module ladder frame, straight 28.34" 1-U-joint column, solid front disc beam axle &amp; 48V HV switchgear.</div>
    </div>
    <div class="rm-card">
      <div class="rm-tag" style="background:#007A6E;">PHASE 2A · PAGES 11–16</div>
      <div class="rm-title">Gate-Arm Workbench Bed</div>
      <div class="rm-desc">0-Telespar SendCutSend tilt bed, 40° 8" actuator, closed corners (0 posts/cables) &amp; 6 under-deck gate arms.</div>
    </div>
    <div class="rm-card">
      <div class="rm-tag" style="background:#1B4F72;">PHASE 2B · PAGES 17–20</div>
      <div class="rm-title">Sheet-Metal Cab &amp; Frunk</div>
      <div class="rm-desc">1-pc A-pillars, harness bar, solid bulkhead, 1-pc canopy roof, clamp windshield &amp; 12-gal tote frunk.</div>
    </div>
  </div>
  <div class="icon-strip">
    <div class="icon-box">{SVG_NO_WELD}<div class="icon-label">0 Welding<br>0 Saw Cuts</div></div>
    <div class="icon-box">{SVG_CNC}<div class="icon-label">36 SCS STEPs<br>93 Satin Charcoal</div></div>
    <div class="icon-box">{SVG_BRAKES}<div class="icon-label">4-Whl Brakes<br>+ Park Lever</div></div>
    <div class="icon-box">{SVG_FEA}<div class="icon-label">CalculiX 2.23<br>6 FEA Studies</div></div>
    <div class="icon-box">{SVG_TWO_PEOPLE}<div class="icon-label">2-Person Lift<br>Pack &amp; Bed</div></div>
    <div class="icon-box">{SVG_HV_OFF}<div class="icon-label">48V Lockout<br>200A + E-Stop</div></div>
  </div>
</section>

<!-- PAGE 2: MASTER INVENTORY (1 OF 2) -->
<section class="page">
  <div class="inv-header">
    <h2>SENDCUTSEND CNC KIT (1 OF 2) · GROUP A (HRP-188) + GROUP B PART 1</h2>
    <span style="font-size:9px;font-weight:800;">ALL 36 STEPs &le; 43.94" × 27.84"</span>
  </div>
  <div class="inv-grid-6">
    {scs_cards_pg2}
  </div>
  <div class="cut-box">
    <h3>36-STEP, 93-PIECE 1-VENDOR BATCH — ZERO TELESPAR, ZERO SAWING ON STEEL:</h3>
    <p><b>Group A (`HRP-188`, `0.188"` A36, `13` STEPs / `44` pcs):</b> Main 3-module chassis rails, splices, front bumper, outriggers, B-pillars, harness bar, 4-corner spring hangers/shackles/towers, dump hinges, formed bed rails &amp; actuator clevises.<br>
    <b>All units imported in Millimeters (`MM`), finished in single-batch `Satin Charcoal` powder coat.</b></p>
  </div>
  {render_page_foot(2, TOTAL_PAGES, "MASTER SCS KIT INVENTORY (1 OF 2)")}
</section>

<!-- PAGE 3: MASTER INVENTORY (2 OF 2) -->
<section class="page">
  <div class="inv-header">
    <h2>SENDCUTSEND CNC KIT (2 OF 2) · GROUP B PART 2 + GROUP C (ALU-125)</h2>
    <span style="font-size:9px;font-weight:800;">93 PCS TOTAL · COAXIAL <= 0.014 MM</span>
  </div>
  <div class="inv-grid-6">
    {scs_cards_pg3}
  </div>
  <div class="hw-row">
    <div class="hw-card">{SVG_BOLT_38}<div class="hw-info"><b>B1 · 3/8"-16 Grade-8 (~110×) + SS Pivots</b>Frame splices (`35 ft-lb`), outriggers, gate-arm pivots.</div></div>
    <div class="hw-card">{SVG_BOLT_14}<div class="hw-info"><b>B2 · 1/4"-20 SS Button-Head (~65×)</b>All `ALU-125` cab, nose, dash, HDPE &amp; `2"` hinges.</div></div>
    <div class="hw-card">{SVG_BOLT_916}<div class="hw-info"><b>B3 · 9/16" Grade-8 Pivot Bolts (14×)</b>`12×` 4-corner leaf/shackle eyes + `2×` dump hinges.</div></div>
  </div>
  <div class="cut-box">
    <h3>ONLY LOCAL WOOD &amp; HDPE NEED STRAIGHT HOME RIP CUTS (0 METAL CUTS):</h3>
    <p><b>3/4" Marine AB Plywood (`1` sheet `4'×8'`):</b> Ripped straight into `43.86"×43.86"` dump bed deck, `15.1"×19.8"` frunk shelf, and notched cab floor.<br>
    <b>1/4" White HDPE (`1` sheet `4'×4'`):</b> Two `42.2"×11.6"` workbench liners (`1,072×294 mm`) bolted directly onto `C3` side walls.</p>
  </div>
  {render_page_foot(3, TOTAL_PAGES, "MASTER SCS KIT INVENTORY (2 OF 2)")}
</section>

<!-- PAGE 4: FEA VERIFICATION -->
<section class="page">
  <div class="inv-header">
    <h2>MK 5 LINEAR STATIC FEA STRESS VERIFICATION (CALCULIX 2.23)</h2>
    <span style="font-size:9px;font-weight:800;">A36 STEEL YIELD = 250 MPA · REAL BOLTED CONSTRAINTS</span>
  </div>
  <div class="fea-grid">
    {''.join(fea_cards_html)}
  </div>
  <div class="fea-foot-note">
    ! ENGINEERING NOTES: (1) Under `2,224 N` + `3g`, `mk5_bed_rail` passes at `SF = 2.17` (`115.1 MPa`, `0.50 mm`). (2) `mk5_outrigger_bracket` (`SF = 2.67`), `mk5_b_pillar` (`SF = 2.30`), `mk5_spring_hanger` (`SF = 3.78`), and `mk5_bed_gate_arm` (`150 lb/arm` -> `SF = 2.39`) all pass cleanly. (3) `mk5_actuator_clevis` (`1,000 lbf` pull) shows `203.7 MPa` localized at sharp bend fixture edge (`ear/pin body ~30–50 MPa`). (4) Elastic static FEA is not DOT/OSHA ROPS certification.
  </div>
  {render_page_foot(4, TOTAL_PAGES, "MK 5 STRUCTURAL FEA SUMMARY")}
</section>

{''.join(weekend_sections)}

</body>
</html>
"""
    html = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html)
    html = html.replace("`", "")
    # fix stray missing <th> tag in Stock column
    html = html.replace("<th>Qty / Dim</th> Stock</th>", "<th>Qty / Dim</th><th>Stock</th>")
    HTML_OUT.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            CHROME,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF_OUT}",
            "--print-to-pdf-no-header",
            HTML_OUT.resolve().as_uri(),
        ],
        check=True,
    )
    print(f"Generated {HTML_OUT} ({HTML_OUT.stat().st_size // 1024} KB)")
    print(f"Generated {PDF_OUT} ({PDF_OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
