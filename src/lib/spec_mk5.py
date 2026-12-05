"""Master Mk 5 coordinate system, coaxial hole tables & COTS specs for SCHENK Mk 5.

Zero-Ghost-Parts, 1-Vendor Sheet-Metal Build:
- 1: Simplest straight 32" 3/4"-DD steering column w/ 2x flange bearings & 1x U-joint (0 deg yaw)
- 2A: Leaf-sprung solid golf-cart front axle matching rear 25-1/4" springs & 12" (305 mm) shocks
- 3B: All-SendCutSend cable-supported 43.9"x43.9" workbench dump bed (ZERO Telespar, 0 saw cuts)

All bolted interfaces share exact global X/Y/Z hole constants with a 0.4 mm powder-coat gap.
"""

import math
import build123d as bd
from cad import model

# Tunable top-level vehicle parameters (planted 52" UTV stance, 75.2" wheelbase)
WHEELBASE = model.param("mk5_wheelbase", 1910.0, min=1750.0, max=2100.0, unit="mm")      # 75.2"
TRACK_WIDTH = model.param("mk5_track_width", 1320.8, min=1150.0, max=1450.0, unit="mm")  # 52.0"
TIRE_OD = model.param("mk5_tire_od", 558.8, min=500.0, max=650.0, unit="mm")             # 22"
TIRE_WIDTH = model.param("mk5_tire_width", 254.0, min=200.0, max=280.0, unit="mm")       # 10"
STEER_MAX_DEG = model.param("mk5_steer_max_deg", 20.0, min=15.0, max=24.0, unit="deg")

# Derived axle & wheel datums (22x10-10 off-road tires)
X_FRONT_AXLE = WHEELBASE / 2.0        # +955.0 mm
X_REAR_AXLE = -WHEELBASE / 2.0        # -955.0 mm
Y_WHEEL_CENTER = TRACK_WIDTH / 2.0    # 660.4 mm
TIRE_R = TIRE_OD / 2.0                # 279.4 mm
Z_AXLE = TIRE_R                       # 279.4 mm
RIM_R = 127.0                         # 10" rim outer radius
RIM_BARREL_IR = 116.0
KINGPIN_Y = 520.0                     # front upright kingpin pivot

# Sheet, plywood & plastic gauges
PLYWOOD_T = 19.05                     # 3/4" marine plywood
HDPE_T = 6.35                         # 1/4" white HDPE workbench liner
GAP_COAT = 0.4                        # 0.4 mm powder-coat assembly clearance

# Main 3-module HRP-188 ladder frame datums
Y_FRAME_RAIL = 330.2                  # +/-13.0" flange bolt line (26" rail-to-rail bolts)
Y_RAIL_OUT = 355.6                    # +/-14.0" outer web face (28" overall rail outer width)
Z_RAIL_BOT = 387.6                    # 15.26" ground clearance under 95 mm main rail
RAIL_H = 95.0
Z_FRAME_TOP = Z_RAIL_BOT + RAIL_H     # 482.6 mm (19.00" chassis deck height)
SPLICE_X_ABS = 380.5                  # front/rear rail splice centers (160 mm lap sleeves)
RAIL_END_LEN = 960.0                  # symmetric FL/FR/RL/RR module length -> +/-1341.0 mm ends
X_FRAME_HALF = 381.0 + RAIL_END_LEN   # 1341.0 mm

# 7 identical CRS-135 crossmembers (full coaxial rail flange grid)
CROSSMEMBER_XS = (-1320.0, -1140.0, -560.0, -276.0, 276.0, 560.0, 1320.0)
CROSS_H = 82.0
CROSS_Z_BOT = 394.1                   # nested flush inside HRP-188 rail (Z=394.1..476.1)

# 4 identical HRP-188 cab outrigger brackets & seat pedestals
OUTRIGGER_XS = (-157.0, 618.0)        # rear B-pillar & front A-pillar structural stations
Y_CAB_PILLAR_OUT = 560.0              # outer face of A-pillar, B-pillar, rocker sill & roof rail
SEAT_RAIL_XS = (-85.0, 115.0)        # coaxial with mk5_rail_center top flange & mk5_seat_pedestal

# 4-Corner identical leaf-sprung suspension (25-1/4" trailer springs + 12" 305 mm shocks)
HANGER_XS_ABS = (645.0, 1265.0)       # 620.0 mm hanger span centered at +/-955.0 mm
SHOCK_X_ABS = 955.0
SHOCK_Y_ABS = 404.0                   # clears leaf spring (<=352.5) & shock tower web (358.4) by >19 mm
SHOCK_BOT_Z = 252.0                   # U-bolt axle shock stud behind/ahead of X=+/-955 axle
SHOCK_TOP_Z = 553.0                   # ~305.0 mm (12.0") COTS shock

# Simplest straight 1-U-joint steering geometry (0.0 deg lateral yaw, dual 3/4" flange bearings)
STEER_Y = 250.0                       # +250 mm inboard gives >=15 mm clearance from brake & throttle!
STEER_WHEEL_POS = (450.0, STEER_Y, 990.0)
STEER_PINION_POS = (855.0, STEER_Y, 395.0)
_st_dx = STEER_PINION_POS[0] - STEER_WHEEL_POS[0]
_st_dz = STEER_PINION_POS[2] - STEER_WHEEL_POS[2]
STEER_COL_LEN = math.hypot(_st_dx, _st_dz)  # 719.7 mm (28.34" standard 30" 3/4"-DD shaft)


def steer_z_at_x(x_val: float) -> float:
    """Return exact steering shaft centerline Z at any global X."""
    t = (x_val - STEER_WHEEL_POS[0]) / _st_dx
    return STEER_WHEEL_POS[2] + t * _st_dz


STEER_BEARING_TOP_X = 634.0           # mounted on Z=710.6 dash bottom shelf saddle (Z_bear=735.5)
STEER_BEARING_TOP_Z = steer_z_at_x(STEER_BEARING_TOP_X)
STEER_BEARING_BOT_X = 777.0           # mounted on mk5_pedal_tray Z=490.6 top saddle (Z_bear=515.0)
STEER_BEARING_BOT_Z = steer_z_at_x(STEER_BEARING_BOT_X)

# Cab cowl, hood hinge, windshield & roof datums
COWL_X_FRONT = 640.0                  # front web of mk5_cowl_brace (Z=820..880, X=582..640)
HOOD_HINGE_POS_MK5 = (COWL_X_FRONT + 4.0, 0.0, 886.0)
HOOD_PITCH_DEG_MK5 = 5.4
HOOD_MAX_DEG = 58.0

A_PILLAR_BASE_X = 618.0
A_PILLAR_BASE_Z = 496.0
A_PILLAR_RAKE_DEG = 10.0
B_PILLAR_X = -157.0
ROOF_Z_BOT_MK5 = 1645.0

# 1-Vendor All-SendCutSend Cable-Supported Workbench Dump Bed (ZERO Telespar!)
BED_LEN = 1114.0                      # 43.86"
BED_X_MIN = -1356.0
BED_X_MAX = BED_X_MIN + BED_LEN       # -242.0 mm
BED_X_CENTER = (BED_X_MIN + BED_X_MAX) / 2.0  # -799.0 mm
BED_Y_HALF = 557.0                    # +/-21.93"

BED_RAIL_Z_BOT = 542.0                # 59.4 mm above Z_FRAME_TOP=482.6 (clears 40-deg rear overhang!)
BED_RAIL_H = 76.0
BED_RAIL_Z_TOP = BED_RAIL_Z_BOT + BED_RAIL_H  # 618.0 mm
BED_CROSS_Z_BOT = BED_RAIL_Z_TOP + GAP_COAT   # 618.4 mm
BED_CROSS_H = 45.0
BED_CROSS_Z_TOP = BED_CROSS_Z_BOT + BED_CROSS_H  # 663.4 mm
BED_DECK_Z_BOT = BED_CROSS_Z_TOP + GAP_COAT   # 663.8 mm
BED_DECK_Z_TOP = BED_DECK_Z_BOT + PLYWOOD_T   # 682.85 mm (still 26.6 mm LOWER than Mk 4.1!)
BED_CROSS_XS = (-1235.0, -930.0, -560.0, -268.0)

DUMP_HINGE_POS = (-1265.0, 0.0, 580.0)        # coaxial w/ rear spring hanger X=-1265!
DUMP_MAX_DEG = 40.0

WALL_LEN = 1100.0                     # 43.31" side walls (X in [-1350, -250], closed corners)
WALL_HEIGHT = 340.0
WALL_FLANGE = 24.0
WALL_CENTER_X = -800.0

TAILGATE_HINGE_POS = (BED_X_MIN, 0.0, BED_DECK_Z_TOP + 0.5)
TAILGATE_MAX_DEG = 90.0
LEFT_WALL_HINGE_POS = (WALL_CENTER_X, BED_Y_HALF + 2.0, BED_DECK_Z_TOP + 0.5)
RIGHT_WALL_HINGE_POS = (WALL_CENTER_X, -(BED_Y_HALF + 2.0), BED_DECK_Z_TOP + 0.5)
SIDE_WALL_MAX_DEG = 90.0

# 6 under-deck swing-out steel workbench support gate arms (CRS-135)
GATE_ARM_LEN = 205.0
GATE_ARM_H = 38.0
GATE_ARM_Z_BOT = 620.5
GATE_PIVOT_SIDE_XS = (-335.0, -1175.0)
GATE_PIVOT_SIDE_Y = 530.0
GATE_PIVOT_REAR_X = -1332.0
GATE_PIVOT_REAR_Y = 250.0

# Exact 12V 2,000 lb 8"-Stroke Dump Actuator Kinematics (-560 crossmember -> -930 bed bar)
ACT_BASE_POS = (-560.0, 0.0, 353.7)   # pin inside deeper base clevis (clears crossmember_2 @ 40 deg)
ACT_TOP_CLOSED = (-930.0, 0.0, 578.0) # pin inside top clevis (618.0 - 40.0)
_act_v0 = (ACT_TOP_CLOSED[0] - ACT_BASE_POS[0], ACT_TOP_CLOSED[2] - ACT_BASE_POS[2])
ACT_LEN_CLOSED = math.hypot(_act_v0[0], _act_v0[1])  # 432.8 mm (17.04")
ACT_DIR = (_act_v0[0] / ACT_LEN_CLOSED, 0.0, _act_v0[1] / ACT_LEN_CLOSED)

_bed_r0 = (ACT_TOP_CLOSED[0] - DUMP_HINGE_POS[0], ACT_TOP_CLOSED[2] - DUMP_HINGE_POS[2])
_rad_d = math.radians(DUMP_MAX_DEG)
_top_open = (
    DUMP_HINGE_POS[0] + _bed_r0[0] * math.cos(_rad_d) - _bed_r0[1] * math.sin(_rad_d),
    0.0,
    DUMP_HINGE_POS[2] + _bed_r0[0] * math.sin(_rad_d) + _bed_r0[1] * math.cos(_rad_d),
)
_act_v1 = (_top_open[0] - ACT_BASE_POS[0], _top_open[2] - ACT_BASE_POS[2])
ACT_LEN_OPEN = math.hypot(_act_v1[0], _act_v1[1])
ACT_STROKE_DUMP_MM = ACT_LEN_OPEN - ACT_LEN_CLOSED    # 194.2 mm (7.65" <= 8.00")
_ang0 = math.atan2(_act_v0[1], -_act_v0[0])
_ang1 = math.atan2(_act_v1[1], -_act_v1[0])
ACT_PIVOT_DUMP_DEG = math.degrees(_ang1 - _ang0)

# SendCutSend exact catalog SKUs (all dims in mm, <= 44" x 30")
SCS_MAX_LONG = 1117.6                 # 44.0"
SCS_MAX_SHORT = 762.0                 # 30.0"

SCS_SKUS = {
    "HRP-188": {
        "name": "A36/1008 Mild Steel 0.188\"",
        "t": 4.775,
        "r": 3.175,
        "k": 0.32,
        "min_flange": 20.0,
        "dfm_material": "steel",
    },
    "CRS-135": {
        "name": "A36/1008 Mild Steel 0.135\" (10 ga)",
        "t": 3.429,
        "r": 2.540,
        "k": 0.32,
        "min_flange": 19.0,
        "dfm_material": "steel",
    },
    "ALU-125": {
        "name": "5052-H32 Aluminum 0.125\"",
        "t": 3.175,
        "r": 3.175,
        "k": 0.44,
        "min_flange": 12.5,
        "dfm_material": "aluminum",
    },
}

# Standardized fastener clearances
HOLE_3_8 = 10.2                       # 3/8" bolt clearance
HOLE_1_4 = 6.8                        # 1/4" bolt clearance
HOLE_7_16 = 11.5                      # 7/16"-20 SAE seatbelt anchor bore
HOLE_9_16 = 14.5                      # 9/16" leaf spring eye / dump hinge pin

# Color & finish palette
COLOR_CHASSIS_CHARCOAL = "RAL7016"
COLOR_PANEL_BLACK = "#22262B"
COLOR_SCHENK_ORANGE = "#FF6B00"
COLOR_YELLOW_ZINC = "#D4AF37"
COLOR_SEAT_DARK = "#26292E"
COLOR_TIRE_RUBBER = "#1E2022"
COLOR_RIM_ALLOY = "#555D66"
COLOR_PLYWOOD_LINED = "#2B2E33"
COLOR_HDPE_WORKTOP = "#D2D7DC"
COLOR_RUBBER_SEAL = "#16181B"


def fuse_all(shapes):
    """Fuse an iterable of solids cleanly."""
    items = [s for s in shapes if s is not None]
    if not items:
        raise ValueError("fuse_all received no shapes")
    acc = items[0]
    for s in items[1:]:
        acc = acc + s
    return acc


def set_finish(shape, label, material, color=None):
    """Assign label, material, and optional color after all Booleans."""
    shape.label = label
    shape.material = material
    if color is not None:
        shape.color = color
    return shape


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

