"""Batch render SCHENK Mk 5 IKEA-style manual figures, 36 SendCutSend thumbnails & brochure CAD refs."""

import json
import re
import shutil
import subprocess
from pathlib import Path

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
OUT = PROJ / "tmp" / "manual_figs"
REFS = PROJ / "tmp" / "brochure_refs"
BRAIN_MAN = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)
BRAIN_BRO = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_brochure_figs"
)

UTV_MK5_ID = "2765b1f2-b9c2-5770-8a21-945c56906c1f"

W1_1 = [
    "*mk5_rail_*",
    "*mk5_splice_*",
    "*mk5_crossmember_*",
    "*mk5_outrigger_*",
    "*mk5_front_bumper",
    "*spring_hanger_*",
]

W1_2 = W1_1 + [
    "*rear_eaxle_5kw",
    "*rear_brake_drum_*",
    "*leaf_spring_rear_*",
    "*shackle_rear_*",
    "*spring_pins_rear_*",
    "*shock_tower_rear_*",
    "*ubolt_shock_plate_rear_*",
    "*bump_stop_rear_*",
    "*shock_rear_*",
]

W1_3 = W1_2 + [
    "*solid_front_beam_axle",
    "*steering_rack_and_links",
    "*leaf_spring_front_*",
    "*shackle_front_*",
    "*spring_pins_front_*",
    "*shock_tower_front_*",
    "*ubolt_shock_plate_front_*",
    "*bump_stop_front_*",
    "*shock_front_*",
    "*front_l_*",
    "*front_r_*",
    "*mk5_pedal_tray",
    "*brake_master_and_pedals",
    "*front_brake_lines",
    "*center_handbrake_lever",
]

W1_4 = W1_3 + [
    "*cab_mk5/mk5_steering_saddle_*",
    "*cab_mk5/steering_flange_bearings_2x",
    "*cab_mk5/steering_ujoint_single",
    "*cab_mk5/steering_shaft_3_4_dd",
    "*mk5_battery_tray",
    "*battery_*",
    "*mk5_electronics_tray",
    "*controller_48v_5kw",
    "*hv_contactor_precharge_box",
    "*hv_cables",
    "*wheel_*",
    "*cab_mk5/cab_floor",
    "*cab_mk5/mk5_seat_pedestal_*",
    "*cab_mk5/seat_sliders",
    "*cab_mk5/driver_seat",
    "*cab_mk5/passenger_seat",
    "*cab_mk5/mk5_nose_side_*",
    "*cab_mk5/mk5_cowl_brace",
    "*cab_mk5/mk5_dash_panel",
    "*cab_mk5/dash_*",
    "*cab_mk5/steering_wheel",
    "*rear_tail_brake_lights",
]

W2_1 = W1_4 + [
    "*actuator_base_clevis",
    "*dump_hinge_*",
    "*dump_actuator_*",
    "*mk5_bed_rail_*",
    "*mk5_bed_crossmember_*",
    "*bed_actuator_clevis",
    "*bed_plywood_deck",
    "*mk5_bed_headache_wall",
    "*mk5_bed_gate_pivot_*",
    "*bed_gate_pivot_pins",
    "*bed_front_draw_latches",
]

W2_2 = W2_1 + [
    "*workbench_wall_*",
    "*schenk_tailgate_*",
    "*workbench_arm_*",
    "*cots_rear_step_hitch",
]

W3_1 = W2_2 + [
    "*mk5_rocker_sill_*",
    "*mk5_a_pillar_*",
    "*mk5_b_pillar_*",
    "*mk5_roof_side_rail_*",
    "*mk5_cab_grade8_bolts",
    "*mk5_harness_bar",
    "*mk5_rear_bulkhead",
    "*mk5_rear_header_schenk",
    "*mk5_roof_panel",
    "*lightbar_*",
    "*half_windshield",
]

RENDERS = [
    ("cover_hero.png", "shaded", "36:18", None, "parked"),
    ("w1_01_frame.png", "hidden-line", "40:25", W1_1, None),
    ("w1_02_rear_axle.png", "hidden-line", "218:18", W1_2, None),
    ("w1_03_front_clip.png", "hidden-line", "38:18", W1_3, None),
    ("w1_04_power_drive_mule.png", "hidden-line", "42:22", W1_4, None),
    ("w1_milestone_mule.png", "shaded", "40:20", W1_4, None),
    ("w2_01_bed_stack.png", "hidden-line", "225:25", W2_1, None),
    ("w2_02_walls_tailgate.png", "hidden-line", "222:20", W2_2, "parked"),
    ("w2_03_workbench_open.png", "hidden-line", "225:24", W2_2, "workbench"),
    ("w2_04_dump_live.png", "hidden-line", "225:18", W2_2, "dump"),
    ("w2_milestone_bed.png", "shaded", "220:22", W2_2, "workbench"),
    ("w3_01_sheetmetal_cab.png", "hidden-line", "42:22", W3_1, None),
    ("w3_02_hood_cheeks_winch.png", "hidden-line", "38:24", None, "frunk_open"),
    ("w3_milestone_complete.png", "shaded", "220:20", None, "workbench"),
]

BROCHURE_REFS = [
    ("ref_side_profile.png", "shaded", "0:4", "parked"),
    ("ref_front_elevation.png", "shaded", "90:4", "parked"),
    ("ref_dump_shaded.png", "shaded", "235:16", "dump"),
    ("ref_frunk_shaded.png", "shaded", "38:22", "frunk_open"),
]


def _resolve_scs_ids() -> list[tuple[str, str]]:
    res = subprocess.run(
        ["cad", "run", "src/scs_mk5_parts.py"],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
        check=True,
    )
    combined = res.stdout + "\n" + res.stderr
    pairs = []
    cur_fn = None
    for line in combined.splitlines():
        m_fn = re.search(r"src/scs_mk5_parts\.py::(mk5_\w+)", line)
        if m_fn:
            cur_fn = m_fn.group(1)
            continue
        m_id = re.search(r"^\s*id:\s*([0-9a-f-]{36})\s*$", line)
        if m_id and cur_fn:
            pairs.append((cur_fn, m_id.group(1)))
            cur_fn = None
    assert len(pairs) == 36, f"Expected 36 SendCutSend IDs, resolved {len(pairs)}: {[p[0] for p in pairs]}"
    return pairs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REFS.mkdir(parents=True, exist_ok=True)
    BRAIN_MAN.mkdir(parents=True, exist_ok=True)
    BRAIN_BRO.mkdir(parents=True, exist_ok=True)

    scs_pairs = _resolve_scs_ids()
    jobs = []
    for name, mid in scs_pairs:
        jobs.append(
            {
                "input": mid,
                "camera": "45:25",
                "display": {"mode": "hidden-line"},
                "output": {"background": "#ffffff", "renderScale": 2},
                "outputs": [{"path": str(OUT / f"{name}.png"), "width": 640, "height": 480}],
            }
        )

    for fname, mode, cam, iso, pose in RENDERS:
        disp = {"mode": mode}
        if iso is not None:
            disp["isolated"] = iso
        job = {
            "input": UTV_MK5_ID,
            "camera": cam,
            "display": disp,
            "output": {"background": "#ffffff", "renderScale": 2},
            "outputs": [{"path": str(OUT / fname), "width": 1400, "height": 950}],
        }
        if pose is not None:
            job["jointValues"] = pose
        jobs.append(job)

    for fname, mode, cam, pose in BROCHURE_REFS:
        jobs.append(
            {
                "input": UTV_MK5_ID,
                "camera": cam,
                "display": {"mode": mode},
                "jointValues": pose,
                "output": {"background": "#ffffff", "renderScale": 2},
                "outputs": [{"path": str(REFS / fname), "width": 1400, "height": 950}],
            }
        )

    jobs_file = PROJ / "tmp" / "mk5_manual_jobs.json"
    jobs_file.write_text(json.dumps(jobs, indent=2))
    subprocess.run(
        ["cad", "model", "snapshot", "--job", str(jobs_file)],
        cwd=str(PROJ),
        check=True,
    )
    for p in OUT.glob("*.png"):
        shutil.copy2(p, BRAIN_MAN / p.name)
    for p in REFS.glob("*.png"):
        shutil.copy2(p, BRAIN_BRO / p.name)
    print(f"Rendered {len(scs_pairs)} SCS thumbs + {len(RENDERS)} manual figs + {len(BROCHURE_REFS)} brochure CAD refs.")


if __name__ == "__main__":
    main()
