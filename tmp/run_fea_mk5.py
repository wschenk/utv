"""CalculiX FEA study runner for SCHENK Mk 5 primary HRP-188 parts."""

import json
import shutil
import subprocess
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
FEA_OUT = PROJ / "tmp" / "fea_mk5"

MAT_A36 = {
    "name": "A36 Structural Steel",
    "E_MPa": 200000,
    "nu": 0.26,
    "density_t_per_mm3": 7.85e-9,
    "yield_MPa": 250,
}

STUDIES = [
    {
        "name": "mk5_bed_rail",
        "step": "STEP/scs_mk5/mk5_bed_rail.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk5_bed_rail/face 19",  # 9/16" dump hinge pivot
                        "mk5_bed_rail/face 26",  # X=-930 actuator crossmember bolt
                        "mk5_bed_rail/face 28",  # X=-268 front rest crossmember bolt
                    ],
                }
            ],
            "loads": [
                # 500 lb (2224 N) per rail half-bed static load on top flange + 3G dynamic
                {"type": "force", "faces": ["mk5_bed_rail/face 1"], "vector_N": [0, 0, -2224]},
                {"type": "gravity", "vector_g": [0, 0, -3]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "mk5_outrigger_bracket",
        "step": "STEP/scs_mk5/mk5_outrigger_bracket.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk5_outrigger_bracket/face 6",   # rail web (-24, 417.3)
                        "mk5_outrigger_bracket/face 7",   # rail web (0, 417.3)
                        "mk5_outrigger_bracket/face 8",   # rail web (-24, 457.3)
                        "mk5_outrigger_bracket/face 9",   # rail web (0, 457.3)
                        "mk5_outrigger_bracket/face 10",  # bolted inner lap face
                    ],
                }
            ],
            "loads": [
                {
                    "type": "force",
                    "faces": [
                        "mk5_outrigger_bracket/face 19",
                        "mk5_outrigger_bracket/face 20",
                        "mk5_outrigger_bracket/face 21",
                    ],
                    # 1,000 N vertical (225 lb) + 400 N lateral per outrigger (900 lb cab / 4 corners)
                    "vector_N": [0, 400, -1000],
                },
                {"type": "gravity", "vector_g": [0, 0, -3]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "mk5_actuator_clevis",
        "step": "STEP/scs_mk5/mk5_actuator_clevis.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk5_actuator_clevis/face 8",   # Z=4.78 bolt-clamped upper web
                        "mk5_actuator_clevis/face 14",  # Z=0.00 crossmember seat
                        "mk5_actuator_clevis/face 16",  # X=-10.1 Y=0 bolt bore
                        "mk5_actuator_clevis/face 17",  # X=+10.1 Y=0 bolt bore
                    ],
                }
            ],
            "loads": [
                # Double-shear 1,000 lbf (4,442 N) actuator load split across both pin ears along ACT_DIR (X-Z)
                {
                    "type": "force",
                    "faces": ["mk5_actuator_clevis/face 6", "mk5_actuator_clevis/face 18"],
                    "vector_N": [-3800, 0, 2300],
                },
                {"type": "gravity", "vector_g": [0, 0, -2]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "mk5_b_pillar",
        "step": "STEP/scs_mk5/mk5_b_pillar.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk5_b_pillar/face 20",  # outrigger Z=510
                        "mk5_b_pillar/face 21",  # outrigger Z=545
                        "mk5_b_pillar/face 6",   # rear bulkhead Z=580
                        "mk5_b_pillar/face 7",   # rear bulkhead Z=960
                        "mk5_b_pillar/face 8",   # harness bar Z=1146
                        "mk5_b_pillar/face 9",   # rear header bottom Z=1500
                    ],
                }
            ],
            "loads": [
                {
                    "type": "force",
                    "faces": ["mk5_b_pillar/face 22", "mk5_b_pillar/face 23"],
                    "vector_N": [0, 450, -1000],
                },
                {"type": "gravity", "vector_g": [0, 0, -1]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "mk5_spring_hanger",
        "step": "STEP/scs_mk5/mk5_spring_hanger.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk5_spring_hanger/face 8",   # rail saddle mounting face
                        "mk5_spring_hanger/face 16",  # -25.4 rail bolt bore
                        "mk5_spring_hanger/face 17",  # +25.4 rail bolt bore
                    ],
                }
            ],
            "loads": [
                # 5,880 N (~3g rear bump) split across both 9/16" leaf eye clevis bores
                {
                    "type": "force",
                    "faces": ["mk5_spring_hanger/face 6", "mk5_spring_hanger/face 18"],
                    "vector_N": [0, 0, 5880],
                },
                {"type": "gravity", "vector_g": [0, 0, -1]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
    {
        "name": "mk5_bed_gate_arm",
        "step": "STEP/scs_mk5/mk5_bed_gate_arm.step",
        "study": {
            "material": MAT_A36,
            "fixtures": [
                {
                    "type": "fixed",
                    "faces": [
                        "mk5_bed_gate_arm/face 6",   # upper 3/8" vertical hinge bore
                        "mk5_bed_gate_arm/face 16",  # lower 3/8" vertical hinge bore
                        "mk5_bed_gate_arm/face 3",   # -X heel bearing stop inside U-clevis
                    ],
                }
            ],
            "loads": [
                # 667 N (150 lb/arm = 300 lb/side workbench load) on top flange
                {
                    "type": "force",
                    "faces": ["mk5_bed_gate_arm/face 1"],
                    "vector_N": [0, 0, -667],
                },
                {"type": "gravity", "vector_g": [0, 0, -1]},
            ],
            "margin": 2.0,
            "checks": [{"kind": "stress"}],
        },
    },
]


def main():
    FEA_OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for item in STUDIES:
        name = item["name"]
        out_dir = FEA_OUT / name
        study_path = FEA_OUT / f"{name}_study.json"
        study_path.write_text(json.dumps(item["study"], indent=2))
        cmd = [
            "cad", "step", "solve", item["step"],
            "--study", str(study_path),
            "--out", str(out_dir),
            "--json",
        ]
        res = subprocess.run(cmd, cwd=str(PROJ), capture_output=True, text=True)
        res_json = out_dir / "result.json"
        if res_json.exists():
            data = json.loads(res_json.read_text())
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
                f"{name:22s} | ok={data.get('ok')} | "
                f"maxVM={meas.get('max_von_mises_MPa')} MPa | "
                f"SF={meas.get('safety_factor')} | disp={meas.get('max_displacement_mm')} mm | {finds}"
            )
        else:
            print(f"{name:22s} | FAILED | {res.stdout[-400:]} | {res.stderr[-400:]}")
    (FEA_OUT / "summary.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
