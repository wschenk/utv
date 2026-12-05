# SCHENK Mk 5 — Weld-Free Bolt-Together Electric UTV

> **Schenk Light Industry CORP** · Full parametric `build123d` CAD assembly, 36 SendCutSend-ready STEP files, CalculiX FEA verification, 38-page flat-pattern cut sheets, IKEA-style assembly manual, and brochure.

![SCHENK Mk 5 Homestead Hero](docs/renders/scene_01_homestead_hero.png)

---

## Architecture Highlights

- **Zero Welds, Zero Telespar, Zero Shop Drilling:** Every structural member, bracket, pillar, tray, and body panel comes laser-cut, CNC-bent, and powder-coated in one finish (**Satin Charcoal**) from **SendCutSend** (`36` unique STEPs, `93` pieces across `3` gauges, max flat blank `43.94" × 27.88"`).
- **Clear-Deck Fold-Down Workbench Dump Bed:** Zero rear corner posts or overhead cables. Both `1,100 mm` aluminum side leaves and the `SCHENK` tailgate fold flat onto `6×` under-deck `CRS-135` swing-out steel gate arms (`mk5_bed_gate_arm`) and `4×` exterior spring draw latches, with a `40°` electric dump bed (`2,000 lb` `8"`-stroke linear actuator).
- **Simplest Straight 1-U-Joint Steering (`0.00°` yaw):** `719.8 mm` (`28.34"`) straight `3/4"-DD` column running through `2×` flush `3/4"` 2-bolt flange bearings on `55.8°` `mk5_steering_saddle` mounts directly into a single `3/4"-DD` U-joint at the golf-cart rack & pinion.
- **4-Corner Leaf-Sprung Solid Axles & True Brakes:** Matched `25-1/4"` 4-leaf trailer springs (`620.0 mm` span) and `12"` coil-over shocks on all 4 corners; solid front beam axle with hydraulic dual disc brakes + foot master cylinder, paired with a `48V 5 kW` BLDC golf-cart rear differential e-axle with mechanical drums + center handbrake lever.
- **Frunk Utility Storage:** Hinged `5.4°` aluminum hood covering a removable `12-gal` waterproof Husky tote on a ripped `3/4"` marine plywood shelf.

---

## Key Specifications

| Metric | Mk 5 Verified Value |
| --- | --- |
| Overall Envelope (`L × W × H`) | `2,795 × 1,581 × 1,695 mm` (`110.0" × 62.2" × 66.7"`) |
| Wheelbase / Track Width | `1,910.0 mm` (`75.2"`) / `1,320.8 mm` (`52.0"`) |
| Tires & Wheels | `22×10-10` off-road tires on `10×7` (`4×4"`) wheels |
| Frame Deck / Ground Clearance | `482.6 mm` (`19.0"`) deck / `387.6 mm` (`15.26"`) lowest rail |
| Powertrain & Battery | `48V 5 kW` BLDC rear e-axle + `48V 105Ah` LiFePO4 pack |
| SendCutSend Sheet-Metal Kit | `36` unique STEPs · `93` pieces · `160` bends · `530.7 lb` (`240.7 kg`) |
| Material Gauges | `HRP-188` (`0.188"` A36 steel) · `CRS-135` (`0.135"` 10 ga steel) · `ALU-125` (`0.125"` 5052-H32) |
| Interference Check | `0` overlaps across `186` parts (`8` poses + `7` articulation sweeps) |
| DFM & Joint Alignment | `36 / 36` `cad step dfm --process sheet` PASS · `22 / 22` bolted joints coaxial (`<= 0.014 mm`) |

---

## Gallery (Blender Cycles Renders)

| Clear-Deck Fold-Down Workbench | 40° Electric Dump Mode |
| :---: | :---: |
| ![Backyard Workbench](docs/renders/scene_02_backyard_workbench.png) | ![Garden Dump](docs/renders/scene_03_garden_dump.png) |
| **Phase 1 Rolling Chassis** | **Front Frunk Tote & Hood** |
| ![Garage Phase 1 Build](docs/renders/scene_04_garage_build.png) | ![Dusk Trail Frunk](docs/renders/scene_05_dusk_trail_frunk.png) |

---

## Deliverables & Documentation

- **[`SCS_CUT_SHEETS.pdf`](SCS_CUT_SHEETS.pdf)** ([`SCS_CUT_SHEETS.html`](SCS_CUT_SHEETS.html)) — **38-page SendCutSend Flat-Pattern Cut Sheet Packet** with vector unfolded drawings, bend centerlines & angles, overall & station dimensions (`mm`/`in`), 3D thumbnails, and hole callouts for all `36` STEPs.
- **[`ASSEMBLY_MANUAL.pdf`](ASSEMBLY_MANUAL.pdf)** ([`ASSEMBLY_MANUAL.html`](ASSEMBLY_MANUAL.html)) — **20-page IKEA-Style 3-Phase Assembly Manual** (`Phase 1` rolling mule -> `Phase 2` dump workbench bed -> `Phase 3` cab/frunk/roof) with part inventories, fastener callouts, torque specs, and FEA tables.
- **[`SALES_BROCHURE.pdf`](SALES_BROCHURE.pdf)** ([`SALES_BROCHURE.html`](SALES_BROCHURE.html)) — **11-page Spec & Visual Overview Brochure**.
- **[`BOM.md`](BOM.md)** & **[`ORDER_LIST.md`](ORDER_LIST.md)** — Complete 4-vendor Bill of Materials and checkout checklists.
- **[`STEP/scs_mk5/`](STEP/scs_mk5/)** — All `36` production SendCutSend STEP files (`A1`–`C9`).

---

## Structural FEA Verification (CalculiX, A36 Yield = 250 MPa)

Results saved in [`tmp/fea_mk5/summary.json`](tmp/fea_mk5/summary.json):

| Component (`HRP-188` / `CRS-135`) | Max von Mises | Max Displacement | Safety Factor | Verdict |
| --- | :---: | :---: | :---: | --- |
| `mk5_bed_rail` | `115.06 MPa` | `0.50 mm` | `2.17` | PASS |
| `mk5_outrigger_bracket` | `93.63 MPa` | `1.07 mm` | `2.67` | PASS |
| `mk5_b_pillar` | `108.60 MPa` | `0.33 mm` | `2.30` | PASS |
| `mk5_spring_hanger` | `66.14 MPa` | `0.04 mm` | `3.78` | PASS |
| `mk5_bed_gate_arm` | `104.73 MPa` | `0.40 mm` | `2.39` | PASS |
| `mk5_actuator_clevis` | `203.67 MPa` | `0.04 mm` | `1.23` | PASS (`peak_at_fixture`) |

---

## Repository Structure

```text
.
├── src/
│   ├── schenk_utv_mk5.py       # Top-level Mk 5 full assembly & articulation poses
│   ├── chassis_mk5.py          # 3-module bolted ladder frame, outriggers & trays
│   ├── running_gear_mk5.py     # Leaf-sprung solid axles, 12" shocks & straight 1-U-joint steering
│   ├── bed_mk5.py              # 40° electric dump bed & clear-deck gate-arm workbench
│   ├── cab_mk5.py              # A/B pillars, folded dash, frunk hood, roof & SCHENK grille
│   ├── scs_mk5_parts.py        # Parametric generators & STEP exporter for all 36 SCS parts
│   └── lib/                    # Shared sheet-metal unfolder/benders & Mk 5 specs
├── STEP/
│   ├── scs_mk5/                # 36 current production SendCutSend STEP files (Mk 5)
│   ├── scs_mk4/                # Archived Mk 4 STEPs
│   └── scs/                    # Archived Mk 3 STEPs
├── tmp/
│   ├── build_scs_cut_sheets.py # Unfolds all 36 STEPs -> SCS_CUT_SHEETS.html/.pdf
│   ├── build_manual.py         # Builds ASSEMBLY_MANUAL.html/.pdf
│   ├── build_brochure.py       # Builds SALES_BROCHURE.html/.pdf
│   ├── run_fea_mk5.py          # Runs 6 CalculiX FEA studies
│   ├── verify_mk5_audit.py     # Runs interference sweeps, DFM checks & coaxial bolt audit
│   └── fea_mk5/summary.json    # Recorded CalculiX FEA metrics
├── docs/renders/               # 5 Blender Cycles hero renders
├── SCS_CUT_SHEETS.pdf          # 38-page flat-pattern cut sheet packet
├── ASSEMBLY_MANUAL.pdf         # 20-page assembly manual
├── SALES_BROCHURE.pdf          # 11-page brochure
├── BOM.md                      # Complete 4-vendor Bill of Materials
└── ORDER_LIST.md               # Vendor checkout checklist
```

---

## Reproducing STEP Exports, Audits & PDFs

Using the `cad` CLI (`build123d` + `calculix` + Chromium):

```bash
# Regenerate all 36 SendCutSend STEP files
cad run src/scs_mk5_parts.py

# Run full interference sweeps, 36/36 sheet-metal DFM, and coaxial bolt audit
cad run tmp/verify_mk5_audit.py

# Run CalculiX FEA studies
cad run tmp/run_fea_mk5.py

# Regenerate the 38-page SendCutSend cut sheet packet
cad run tmp/build_scs_cut_sheets.py
```
