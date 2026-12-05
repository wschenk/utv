"""Master dimensions, Telespar 2\"/1-3/4\" standards & SendCutSend SKUs for SCHENK Mk 3 Lite.

Coordinate system:
- Units: millimetres (mm)
- +X: forward
- +Y: driver's left
- +Z: up (Z = 0.0 is ground plane at tire bottom)
"""

import math
import build123d as bd
from cad import model

# Tunable top-level vehicle parameters (planted 52" UTV stance)
WHEELBASE = model.param("wheelbase", 1930.4, min=1750.0, max=2200.0, unit="mm")      # 76"
TRACK_WIDTH = model.param("track_width", 1320.8, min=1150.0, max=1450.0, unit="mm")  # 52"
TIRE_OD = model.param("tire_od", 558.8, min=500.0, max=650.0, unit="mm")             # 22"
TIRE_WIDTH = model.param("tire_width", 254.0, min=200.0, max=280.0, unit="mm")       # 10"
STEER_MAX_DEG = model.param("steer_max_deg", 22.0, min=15.0, max=26.0, unit="deg")

# Derived axle & wheel datums (22x10-10 off-road utility tires)
X_FRONT_AXLE = WHEELBASE / 2.0        # +965.2 mm
X_REAR_AXLE = -WHEELBASE / 2.0        # -965.2 mm
Y_WHEEL_CENTER = TRACK_WIDTH / 2.0    # 660.4 mm (52" track)
TIRE_R = TIRE_OD / 2.0                # 279.4 mm
Z_AXLE = TIRE_R                       # 279.4 mm
RIM_R = 127.0                         # 10" rim outer radius
RIM_BARREL_IR = 116.0                 # hollow barrel inner radius
KINGPIN_Y = 520.0                     # front A-arm upright pivot

# ONLY 2 Telespar 12-ga sizes across the entire build (0 notching, 0 miters!)
T_200 = 50.8                          # 2.00" x 2.00" main chassis, cab & stacked bed frame
T_175 = 44.45                         # 1.75" x 1.75" outer size for bumper/hitch sliders
T_175_SLIDE = 43.6                    # 1.75" nominal inner workbench arm (clears T_200 45.46 bore!)
T_WALL = 2.67                         # 12 ga (0.105")
T_HOLE = 11.1                         # 7/16" standard Telespar hole
T_PITCH = 25.4                        # 1.00" standard hole grid
PLYWOOD_T = 19.05                     # 3/4" exterior/marine plywood
HDPE_T = 6.35                         # 1/4" HDPE liner / roof

# Lower chassis & cab datums
Y_FRAME_RAIL = 330.2                  # +/-13.0" (|Y| in [304.8, 355.6], 24" clear bay)
Z_FRAME_BOT = 431.8                   # 17.0" nominal datum under 2" rail
Z_RAIL_BOT = 387.6                    # 15.26" bottom of uniform 95 mm (3.74") HRP-188 main rail
Z_FRAME_TOP = Z_FRAME_BOT + T_200     # 482.6 mm (19.0") top of main rail
X_FRAME_HALF = 1320.8                 # +/-52.0" (104" main rails)
Z_SUBFRAME_BOT = 380.0                # dropped actuator/hitch bottom datum
Z_SUBFRAME_TOP = Z_SUBFRAME_BOT + T_200  # 430.8 mm

# Planted 68" canopy roof (all 90-deg cuts) & flat hinged tote-frunk hood
ROOF_Z_BOT = 1641.0
ROOF_Z_TOP = ROOF_Z_BOT + T_200       # 1691.8 mm (~68.8" overall height w/ lightbar)
HOOD_HINGE_POS = (660.0, 0.0, 810.0)  # flat horizontal cowl hinge (+angle lifts hood UP)
HOOD_MAX_DEG = 60.0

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
    "ALU-080": {
        "name": "5052-H32 Aluminum 0.080\"",
        "t": 2.032,
        "r": 0.965,
        "k": 0.48,
        "min_flange": 8.5,
        "dfm_material": "aluminum",
    },
    "ALU-063": {
        "name": "5052-H32 Aluminum 0.063\"",
        "t": 1.600,
        "r": 1.600,
        "k": 0.44,
        "min_flange": 8.0,
        "dfm_material": "aluminum",
    },
}

# Standardized fastener clearances
HOLE_3_8 = 10.2                       # 3/8" bolt clearance
HOLE_1_4 = 6.8                        # 1/4" bolt clearance
HOLE_9_16 = 14.5                      # 9/16" leaf spring eye / dump hinge pin

# 44" x 44" Stacked Zero-Notch 3-Side Workbench Dump Flatbed datums (raised +15 mm for 42-deg rail clearance)
BED_LEN = 1117.6                      # 44.0"
BED_X_MIN = -1332.0
BED_X_MAX = BED_X_MIN + BED_LEN       # -214.4 mm
BED_X_CENTER = (BED_X_MIN + BED_X_MAX) / 2.0  # -773.2 mm
BED_Y_HALF = 558.8                    # +/-22.0" (44.0" wide)

# Two stacked 2" Telespar layers (bottom rails carry rear arms; top crossbars carry L/R arms!)
BED_LOW_Z_BOT = 587.0
BED_LOW_Z_TOP = BED_LOW_Z_BOT + T_200         # 637.8 mm
BED_TOP_Z_BOT = 639.0
BED_TOP_Z_TOP = BED_TOP_Z_BOT + T_200         # 689.8 mm
BED_DECK_Z_BOT = 690.4
BED_DECK_Z_TOP = BED_DECK_Z_BOT + PLYWOOD_T   # 709.45 mm

WALL_LEN = 1050.0                     # 41.3" (< 44.0" SendCutSend max)
WALL_HEIGHT = 340.0                   # 13.39"
WALL_FLANGE = 19.5

DUMP_HINGE_POS = (-1240.0, 0.0, 575.0)
DUMP_MAX_DEG = 42.0

TAILGATE_HINGE_POS = (-1333.0, 0.0, 709.6)
TAILGATE_MAX_DEG = 90.0

LEFT_WALL_HINGE_POS = (-800.0, 560.0, 709.6)
RIGHT_WALL_HINGE_POS = (-800.0, -560.0, 709.6)
SIDE_WALL_MAX_DEG = 90.0

BENCH_ARM_STROKE = 280.0
REAR_ARM_STROKE = 260.0
BENCH_ARM_Z = (BED_TOP_Z_BOT + BED_TOP_Z_TOP) / 2.0  # 664.4 mm
REAR_ARM_Z = (BED_LOW_Z_BOT + BED_LOW_Z_TOP) / 2.0   # 612.4 mm

# Exact 12V 2,000 lb 8"-Stroke Dump Actuator Kinematics Triangle (X=-480 crossmember -> X=-920 bed bar)
ACT_BASE_POS = (-485.0, 0.0, 490.0)   # mounted atop X=-485 steel crossmember
ACT_TOP_CLOSED = (-920.0, 0.0, 629.0) # under-bed crossmember clevis on top layer
_act_v0 = (ACT_TOP_CLOSED[0] - ACT_BASE_POS[0], ACT_TOP_CLOSED[2] - ACT_BASE_POS[2])
ACT_LEN_CLOSED = math.hypot(_act_v0[0], _act_v0[1])  # ~309.4 mm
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
ACT_STROKE_DUMP_MM = ACT_LEN_OPEN - ACT_LEN_CLOSED
_ang0 = math.atan2(_act_v0[1], -_act_v0[0])
_ang1 = math.atan2(_act_v1[1], -_act_v1[0])
ACT_PIVOT_DUMP_DEG = math.degrees(_ang1 - _ang0)

# Color & finish palette
COLOR_TELESPAR_GALV = "#B8C0C8"
COLOR_PANEL_BLACK = "#22262B"
COLOR_CHASSIS_CHARCOAL = "RAL7016"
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
