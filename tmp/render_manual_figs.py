"""Batch render IKEA hidden-line step figures, weekend milestones & SCS thumbnails."""

import json
import shutil
import subprocess
from pathlib import Path

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
OUT = PROJ / "tmp" / "manual_figs"
BRAIN_FIGS = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)

UTV_ID = "319766ba-3925-501b-92e5-3670aaeef634"

SCS_THUMBS = [
    ("scs_01_l_gusset.png", "d1f37090-b1bd-5d7b-898e-6b8d725697bd"),
    ("scs_02_spring_hanger.png", "9ced9d05-79a9-5194-8917-691bb3afddac"),
    ("scs_03_shackle_strap.png", "b4772ed6-4145-5b49-9781-a693d90707c6"),
    ("scs_04_battery_tray.png", "28aa4968-d916-5c00-998d-54590264a898"),
    ("scs_05_dash_panel.png", "23b06019-daaa-54c2-b948-da97bac547e3"),
    ("scs_06_splice.png", "8c3ccf2d-7599-585c-9a33-3b6f25f1800e"),
    ("scs_07_dump_hinge.png", "2c22d47a-6a8d-5dd9-ac87-689a8b052f2d"),
    ("scs_08_bed_side_wall.png", "471c3b90-d571-5658-bff2-ed6092fac8a1"),
    ("scs_09_schenk_tailgate.png", "87bc55b8-c1bb-53ea-88bb-15e169c43232"),
    ("scs_10_schenk_backer.png", "35f4b6fd-8196-541e-a7a8-51383e4b5bf1"),
    ("scs_11_frunk_hood.png", "2c286c47-1296-5a30-8577-65361889a76a"),
    ("scs_12_schenk_grille.png", "d8ae3c5c-6aba-5611-b34c-0bc70aa67ad5"),
    ("scs_13_grille_backer.png", "072effb3-ce6e-5f64-bf9c-58b89bc27d46"),
    ("scs_14_winch_plate.png", "3376fd29-e2bd-506d-b316-ed30e19d8b75"),
]

# Cumulative isolated leaf-label globs per weekend step
W1_1 = [
    "*telespar_main_frame",
    "*chassis_gusset_*",
    "*rear_spring_hanger_*",
]

W1_2 = W1_1 + [
    "*rear_eaxle_5kw",
    "*rear_brake_drum_*",
    "*rear_leaf_*",
    "*rear_shackle_*",
    "*rear_shock_*",
]

W1_3 = W1_2 + [
    "*front_precedent_cradle",
    "*front_clip_*",
    "*steering_rack",
    "*front_l_*",
    "*front_r_*",
]

W1_4 = W1_3 + [
    "*battery_*",
    "*controller_*",
    "*hv_cables",
    "*wheel_*",
    "*cab_floor",
    "*seat_pedestal",
    "*driver_seat",
    "*passenger_seat",
    "*dash_*",
    "*steering_wheel",
    "*pedals",
]

W2_1 = W1_4 + [
    "*dropped_actuator_bar",
    "*actuator_*",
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
    "*chassis_hitch_pins",
]

W3_1 = W2_2 + [
    "*telespar_cab_cage",
    "*roof_gusset_*",
    "*roof_panel",
    "*lightbar_*",
    "*half_windshield",
    "*inverter_*",
]

RENDERS = [
    # Cover Hero
    ("cover_hero.png", "shaded", "36:20", None, None),
    # Weekend 1: Rolling Mule
    ("w1_01_frame.png", "hidden-line", "40:25", W1_1, None),
    ("w1_02_rear_axle.png", "hidden-line", "218:18", W1_2, None),
    ("w1_03_front_clip.png", "hidden-line", "38:18", W1_3, None),
    ("w1_04_power_drive_mule.png", "hidden-line", "42:22", W1_4, None),
    ("w1_milestone_mule.png", "shaded", "40:20", W1_4, None),
    # Weekend 2: SCHENK Workbench Dump Bed
    ("w2_01_bed_stack.png", "hidden-line", "225:25", W2_1, None),
    ("w2_02_walls_tailgate.png", "hidden-line", "222:20", W2_2, "parked"),
    ("w2_03_workbench_open.png", "hidden-line", "225:24", W2_2, "workbench"),
    ("w2_04_dump_live.png", "hidden-line", "225:18", W2_2, "dump"),
    ("w2_milestone_bed.png", "shaded", "220:22", W2_2, "workbench"),
    # Weekend 3: 90-deg Cab, Tote Frunk & Power
    ("w3_01_vertical_cage.png", "hidden-line", "42:22", W3_1, None),
    ("w3_02_tote_frunk.png", "hidden-line", "38:24", None, "frunk_open"),
    ("w3_milestone_complete.png", "shaded", "36:20", None, "parked"),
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
            "input": UTV_ID,
            "camera": cam,
            "display": disp,
            "output": {"background": "#ffffff", "renderScale": 2},
            "outputs": [{"path": str(OUT / fname), "width": 1400, "height": 950}],
        }
        if pose is not None:
            job["jointValues"] = pose
        jobs.append(job)

    jobs_file = PROJ / "tmp" / "manual_jobs.json"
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
