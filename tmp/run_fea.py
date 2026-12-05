"""Run honest CalculiX 2.23 linear static FEA stress studies on all 6 critical Mk 4.1 parts."""

import json
import shutil
import subprocess
from pathlib import Path

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
FEA_OUT = PROJ / "tmp" / "fea"
BRAIN_FIGS = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)

MAT_A36 = {
    "name": "A36 Mild Steel",
    "E_MPa": 200000.0,
    "nu": 0.29,
    "yield_MPa": 250.0,
    "density_t_per_mm3": 7.85e-9,
}

MAT_5052 = {
    "name": "5052-H32 Aluminum",
    "E_MPa": 70300.0,
    "nu": 0.33,
    "yield_MPa": 193.0,
    "density_t_per_mm3": 2.68e-9,
}

STUDIES = [
    {
        "name": "rail_center",
        "step": "STEP/scs_mk4/mk4_rail_center.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk4_rail_center/face 23",
                        "mk4_rail_center/face 24",
                        "mk4_rail_center/face 26",
                        "mk4_rail_center/face 27",
                        "mk4_rail_center/face 30",
                        "mk4_rail_center/face 31",
                        "mk4_rail_center/face 35",
                        "mk4_rail_center/face 36",
                    ],
                }
            ],
            "loads": [
                {"type": "force", "faces": ["mk4_rail_center/face 1"], "vector_N": [0, 0, -7360]},
                {"type": "gravity", "vector_g": [0, 0, -3]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "b_pillar",
        "step": "STEP/scs_mk4/mk4_b_pillar.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk4_b_pillar/face 15",
                        "mk4_b_pillar/face 16",
                        "mk4_b_pillar/face 17",
                    ],
                }
            ],
            "loads": [
                {
                    "type": "force",
                    "faces": ["mk4_b_pillar/face 18", "mk4_b_pillar/face 19"],
                    "vector_N": [0, 750, -1000],
                },
                {"type": "gravity", "vector_g": [0, 0, -1]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "front_bumper",
        "step": "STEP/scs_mk4/mk4_front_bumper.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk4_front_bumper/face 6",
                        "mk4_front_bumper/face 7",
                        "mk4_front_bumper/face 8",
                        "mk4_front_bumper/face 9",
                        "mk4_front_bumper/face 27",
                        "mk4_front_bumper/face 28",
                        "mk4_front_bumper/face 29",
                        "mk4_front_bumper/face 30",
                    ],
                }
            ],
            "loads": [
                {
                    "type": "force",
                    "faces": [
                        "mk4_front_bumper/face 19",
                        "mk4_front_bumper/face 20",
                        "mk4_front_bumper/face 21",
                        "mk4_front_bumper/face 26",
                    ],
                    "vector_N": [11120, 0, 0],
                },
                {"type": "gravity", "vector_g": [0, 0, -1]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "spring_hanger",
        "step": "STEP/scs/scs_spring_hanger.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "scs_spring_hanger/face 8",
                        "scs_spring_hanger/face 16",
                        "scs_spring_hanger/face 17",
                    ],
                }
            ],
            "loads": [
                {
                    "type": "force",
                    "faces": ["scs_spring_hanger/face 6", "scs_spring_hanger/face 18"],
                    "vector_N": [0, 0, 5880],
                },
                {"type": "gravity", "vector_g": [0, 0, -3]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "dump_hinge",
        "step": "STEP/scs/scs_dump_hinge.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "scs_dump_hinge/face 14",
                        "scs_dump_hinge/face 16",
                        "scs_dump_hinge/face 17",
                    ],
                }
            ],
            "loads": [
                {
                    "type": "force",
                    "faces": ["scs_dump_hinge/face 6", "scs_dump_hinge/face 18"],
                    "vector_N": [-800, 0, -2670],
                },
                {"type": "gravity", "vector_g": [0, 0, -2]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "bed_side_wall",
        "step": "STEP/scs/scs_bed_side_wall.step",
        "study": {
            "material": MAT_5052,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "scs_bed_side_wall/face 15",
                        "scs_bed_side_wall/face 17",
                        "scs_bed_side_wall/face 18",
                        "scs_bed_side_wall/face 20",
                        "scs_bed_side_wall/face 23",
                        "scs_bed_side_wall/face 24",
                        "scs_bed_side_wall/face 25",
                        "scs_bed_side_wall/face 27",
                        "scs_bed_side_wall/face 28",
                        "scs_bed_side_wall/face 22",
                        "scs_bed_side_wall/face 30",
                    ],
                }
            ],
            "loads": [
                {"type": "force", "faces": ["scs_bed_side_wall/face 13"], "vector_N": [-667, 0, 0]},
                {"type": "gravity", "vector_g": [-1, 0, 0]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
]


def main():
    FEA_OUT.mkdir(parents=True, exist_ok=True)
    BRAIN_FIGS.mkdir(parents=True, exist_ok=True)
    summary = {}
    for item in STUDIES:
        name = item["name"]
        out_dir = FEA_OUT / name
        study_path = FEA_OUT / f"{name}_study.json"
        study_path.write_text(json.dumps(item["study"], indent=2))
        cmd = [
            "cad",
            "step",
            "solve",
            item["step"],
            "--study",
            str(study_path),
            "--out",
            str(out_dir),
            "--json",
        ]
        res = subprocess.run(cmd, cwd=str(PROJ), capture_output=True, text=True)
        res_json_path = out_dir / "result.json"
        if res_json_path.exists():
            data = json.loads(res_json_path.read_text())
            meas = data.get("measurements", {})
            finds = [f"{f.get('severity')}:{f.get('code')}" for f in data.get("findings", [])]
            summary[name] = {
                "step": item["step"],
                "ok": data.get("ok"),
                "max_von_mises_MPa": meas.get("max_von_mises_MPa"),
                "safety_factor": meas.get("safety_factor"),
                "max_displacement_mm": meas.get("max_displacement_mm"),
                "findings": finds,
            }
            print(
                f"{name:15s} | ok={data.get('ok')} | "
                f"maxVM={meas.get('max_von_mises_MPa')} MPa | "
                f"SF={meas.get('safety_factor')} | disp={meas.get('max_displacement_mm')} mm | {finds}"
            )
            sp = out_dir / "stress.png"
            if sp.exists():
                shutil.copy2(sp, BRAIN_FIGS / f"fea_{name}_stress.png")
                if name == "front_bumper":
                    shutil.copy2(sp, BRAIN_FIGS / "fea_winch_bumper_stress.png")
        else:
            print(f"{name:15s} | FAILED | {res.stderr[-400:]}")
    (FEA_OUT / "summary.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
