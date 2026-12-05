"""Batch render SCHENK Mk 4.1 IKEA hidden-line steps, milestones & SendCutSend thumbnails."""

import json
import shutil
import subprocess
from pathlib import Path

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
OUT = PROJ / "tmp" / "manual_figs"
BRAIN_FIGS = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)

UTV_MK4_ID = "e2592d22-7c93-5b1d-b96c-0dd0591c9c60"

SCS_THUMBS = [
    ("scs_mk4_rail_center.png", "c54044d1-3229-5fed-bb31-f12b7796e8e5"),
    ("scs_mk4_rail_end.png", "4e112efa-6786-5d79-8e95-ac42eee1c851"),
    ("scs_mk4_splice.png", "dce64895-b674-5d46-a5a5-e77c87fcaf49"),
    ("scs_mk4_crossmember.png", "1f29956f-e3de-5704-8aeb-fc4574a2caf4"),
    ("scs_mk4_front_bumper.png", "9142e1fe-8b35-5e40-9b1e-f24d0ff9b35a"),
    ("scs_02_spring_hanger.png", "9ced9d05-79a9-5194-8917-691bb3afddac"),
    ("scs_03_shackle_strap.png", "b4772ed6-4145-5b49-9781-a693d90707c6"),
    ("scs_shock_tower.png", "906cb5ea-5e31-54ad-b164-382e4af4ebd5"),
    ("scs_04_battery_tray.png", "28aa4968-d916-5c00-998d-54590264a898"),
    ("scs_05_dash_panel.png", "23b06019-daaa-54c2-b948-da97bac547e3"),
    ("scs_07_dump_hinge.png", "2c22d47a-6a8d-5dd9-ac87-689a8b052f2d"),
    ("scs_08_bed_side_wall.png", "471c3b90-d571-5658-bff2-ed6092fac8a1"),
    ("scs_09_schenk_tailgate.png", "87bc55b8-c1bb-53ea-88bb-15e169c43232"),
    ("scs_mk4_rocker_sill.png", "ae7344b4-b0f9-5ee6-9c94-2c4a797f25e8"),
    ("scs_mk4_a_pillar.png", "417f8c2d-3274-5a01-9f47-25551ac73b32"),
    ("scs_mk4_b_pillar.png", "22f74be8-14e8-54ac-afa9-9deb844ca74e"),
    ("scs_mk4_harness_bar.png", "343e2b5b-2dc5-5c58-9ca2-0e7c9ae12d34"),
    ("scs_mk4_cowl_brace.png", "d1c48931-eef2-5978-953c-93a06ac78e9a"),
    ("scs_mk4_seat_rail.png", "6eaf8bd4-783e-503e-af02-cce6e4dd424a"),
    ("scs_mk4_roof_side_rail.png", "fab33db4-0576-5a88-951b-a83d32331c87"),
    ("scs_mk4_rear_bulkhead.png", "6eac1a3e-8608-527a-a732-77bd0f3c2501"),
    ("scs_mk4_rear_header.png", "d6cbda7d-94ae-54d7-9a1d-6e0937411864"),
    ("scs_mk4_roof_panel.png", "016eaeba-c7e8-5557-ac97-f308053c0855"),
    ("scs_mk4_sloped_hood.png", "b5324f3b-4290-5369-9e54-18833b101170"),
    ("scs_mk4_nose_cheek.png", "f2b0412a-8b93-54cc-b32c-be456db535fb"),
    ("scs_mk4_louvered_grille.png", "f463a4b4-74fb-5328-aa6e-6f762e13b22f"),
]

W1_1 = [
    "*mk4_rail_*",
    "*mk4_splice_*",
    "*mk4_crossmember_*",
    "*mk4_front_bumper",
    "*rear_spring_hanger_*",
]

W1_2 = W1_1 + [
    "*rear_eaxle_5kw",
    "*rear_brake_drum_*",
    "*rear_leaf_*",
    "*rear_shackle_*",
    "*rear_shock_*",
    "*rear_ubolt_shock_plate_*",
    "*rear_bump_stop_*",
]

W1_3 = W1_2 + [
    "*front_precedent_cradle",
    "*front_clip_*",
    "*steering_rack",
    "*front_l_*",
    "*front_r_*",
    "*precedent_intermediate_shaft",
    "*brake_master_and_pedals",
    "*center_handbrake_lever",
]

W1_4 = W1_3 + [
    "*battery_*",
    "*hv_contactor_precharge_box",
    "*controller_*",
    "*hv_cables",
    "*wheel_*",
    "*cab_floor",
    "*mk4_seat_rail_*",
    "*seat_slider_risers",
    "*driver_seat",
    "*passenger_seat",
    "*dash_*",
    "*mk4_cowl_brace",
    "*mk4_dash_stanchions",
    "*steering_wheel",
    "*rear_tail_brake_lights",
]

W2_1 = W1_4 + [
    "*actuator_base_clevis",
    "*dump_hinge_*",
    "*dump_actuator_*",
    "*bed_telespar_subframe",
    "*bed_actuator_*",
    "*bed_plywood_deck",
    "*bed_front_bulkhead_*",
]

W2_2 = W2_1 + [
    "*workbench_wall_*",
    "*schenk_tailgate_*",
    "*tailgate_bench_stops",
    "*bench_arms_*",
    "*telescoping_rear_hitch",
    "*rear_hitch_pin",
]

W3_1 = W2_2 + [
    "*mk4_cab_outriggers_posts",
    "*mk4_rocker_sill_*",
    "*mk4_a_pillar_*",
    "*mk4_b_pillar_*",
    "*mk4_roof_side_rail_*",
    "*mk4_harness_bar",
    "*mk4_cab_grade8_bolts",
    "*mk4_hip_grab_bars",
    "*mk4_rear_cab_bulkhead",
    "*mk4_rear_header_*",
    "*mk4_flanged_roof_panel",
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    BRAIN_FIGS.mkdir(parents=True, exist_ok=True)

    jobs = []
    for fname, mid in SCS_THUMBS:
        jobs.append(
            {
                "input": mid,
                "camera": "45:25",
                "display": {"mode": "hidden-line"},
                "output": {"background": "#ffffff", "renderScale": 2},
                "outputs": [{"path": str(OUT / fname), "width": 640, "height": 480}],
            }
        )

    for fname, mode, cam, iso, pose in RENDERS:
        disp = {"mode": mode}
        if iso is not None:
            disp["isolated"] = iso
        job = {
            "input": UTV_MK4_ID,
            "camera": cam,
            "display": disp,
            "output": {"background": "#ffffff", "renderScale": 2},
            "outputs": [{"path": str(OUT / fname), "width": 1400, "height": 950}],
        }
        if pose is not None:
            job["jointValues"] = pose
        jobs.append(job)

    jobs_file = PROJ / "tmp" / "mk4_manual_jobs.json"
    jobs_file.write_text(json.dumps(jobs, indent=2))
    subprocess.run(
        ["cad", "model", "snapshot", "--job", str(jobs_file)],
        cwd=str(PROJ),
        check=True,
    )
    for p in OUT.glob("*.png"):
        shutil.copy2(p, BRAIN_FIGS / p.name)
    print(f"Rendered and copied {len(list(OUT.glob('*.png')))} figures.")


if __name__ == "__main__":
    main()
