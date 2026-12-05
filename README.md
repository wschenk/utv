<div align="center">

# SCHENK Mk 5 — Weld-Free Bolt-Together Electric UTV

**Schenk Light Industry CORP** · Full parametric `build123d` CAD assembly, 36 SendCutSend STEP files, CalculiX FEA verification, 38-page flat-pattern cut sheets, IKEA-style assembly manual, and brochure.

![SendCutSend STEPs](https://img.shields.io/badge/SendCutSend-36_STEPs_%C2%B7_93_Pcs-EA580C?style=flat-square)
![Zero Welds](https://img.shields.io/badge/Fabrication-Zero_Welds_%C2%B7_Zero_Telespar-0F172A?style=flat-square)
![Powertrain](https://img.shields.io/badge/Powertrain-48V_5_kW_EV_%C2%B7_105Ah-0369A1?style=flat-square)
![FEA Verified](https://img.shields.io/badge/CalculiX_FEA-6%2F6_PASS-047857?style=flat-square)
![Interference](https://img.shields.io/badge/Interference-0_Overlaps_(186_Parts)-1E293B?style=flat-square)

![SCHENK Mk 5 Homestead Hero](docs/renders/scene_01_homestead_hero.png)

**[Sales Brochure (PDF)](SALES_BROCHURE.pdf)** · **[Assembly Manual (PDF)](ASSEMBLY_MANUAL.pdf)** · **[38-Page SCS Cut Sheets (PDF)](SCS_CUT_SHEETS.pdf)** · **[Bill of Materials](BOM.md)** · **[Order Checklist](ORDER_LIST.md)** · **[36 STEP Files](STEP/scs_mk5/)**

</div>

---

## Architecture Highlights

- **Zero Welds, Zero Telespar, Zero Shop Drilling:** Every structural member, bracket, pillar, tray, and body panel arrives laser-cut, CNC-bent, and Satin Charcoal powder-coated from **SendCutSend** (36 unique STEPs, 93 total pieces across 3 gauges, max flat blank 43.94" × 27.88"). Coaxial hole grids align within `<= 0.014 mm` across 22 bolted joints.
- **Clear-Deck Fold-Down Workbench Dump Bed:** Zero rear corner posts or overhead cables. Both 1,100 mm aluminum side leaves and the `SCHENK` tailgate fold flat onto 6 under-deck `CRS-135` swing-out steel gate arms (`mk5_bed_gate_arm`) and lock upright with 4 exterior stainless spring draw latches. A 2,000 lb 8"-stroke electric linear actuator tilts the bed up to 40°.
- **Simplest Straight 1-U-Joint Steering (`0.00°` yaw):** A 28.34" (719.8 mm) straight `3/4"-DD` column passes cleanly through 2 flush `3/4"` 2-bolt flange bearings bolted to 55.8° `mk5_steering_saddle` mounts directly into a single `3/4"-DD` U-joint on the golf-cart rack & pinion.
- **4-Corner Leaf-Sprung Solid Axles & True Brakes:** Four identical 25-1/4" 4-leaf trailer springs (620.0 mm hanger span) and four 12" coil-over shocks suspend a solid golf-cart front beam axle with hydraulic dual disc brakes + foot master cylinder, paired with a 48V 5 kW BLDC rear differential e-axle with mechanical drums + center handbrake lever.
- **Frunk Utility Storage:** A hinged 5.4° sloped aluminum hood clears both nose panels and opens to a removable 12-gal waterproof Husky tote resting on a ripped 3/4" marine plywood shelf.

---

## Key Specifications

| Metric | Mk 5 Verified Value |
| --- | --- |
| Overall Envelope (L × W × H) | 2,795 × 1,581 × 1,695 mm (110.0" × 62.2" × 66.7") |
| Wheelbase / Track Width | 1,910.0 mm (75.2") / 1,320.8 mm (52.0") |
| Tires & Wheels | 22×10-10 off-road tires on 10×7 wheels (4×4" bolt pattern) |
| Frame Deck / Ground Clearance | 482.6 mm (19.0") top deck / 387.6 mm (15.26") lowest rail |
| Powertrain & Battery | 48V 5 kW BLDC rear e-axle + 48V 105Ah LiFePO4 pack |
| SendCutSend Sheet-Metal Kit | 36 unique STEPs · 93 pieces · 160 bends · 530.7 lb (240.7 kg) |
| Material Gauges | `HRP-188` (0.188" A36 steel) · `CRS-135` (0.135" 10 ga steel) · `ALU-125` (0.125" 5052-H32) |
| Kinematics & Clearance | 0 overlaps across 186 parts (8 poses + 7 articulation sweeps) |
| Sheet-Metal DFM | 36 / 36 PASS (`cad step dfm --process sheet`) |

---

## Gallery (Blender Cycles Renders)

| Clear-Deck Fold-Down Workbench | 40° Electric Dump Mode |
| :---: | :---: |
| ![Backyard Workbench](docs/renders/scene_02_backyard_workbench.png) | ![Garden Dump](docs/renders/scene_03_garden_dump.png) |
| **Phase 1 Rolling Chassis** | **Front Frunk Tote & Hood** |
| ![Garage Phase 1 Build](docs/renders/scene_04_garage_build.png) | ![Dusk Trail Frunk](docs/renders/scene_05_dusk_trail_frunk.png) |

---

## How It Builds (4 Vendors · 3 Phases · Zero Welding)

All components come ready to bolt together with standard SAE/metric sockets, hex keys, and a torque wrench — no welder, tube notcher, or drill press required.

| Vendor | What You Order | Notes |
| --- | --- | --- |
| **1. SendCutSend** | All 36 STEPs in [`STEP/scs_mk5/`](STEP/scs_mk5/) (93 pieces total) | Order laser-cut + CNC-bent + Satin Charcoal powder coat across `HRP-188`, `CRS-135`, and `ALU-125`; see [`SCS_CUT_SHEETS.pdf`](SCS_CUT_SHEETS.pdf) |
| **2. EV / Golf-Cart Running Gear** | 48V 5 kW rear e-axle + controller, 48V 105Ah LiFePO4, solid front disc beam axle, 4× leaf springs, 4× 12" shocks, rack & pinion, 22×10-10 wheels, LEDs | Bolt-on 4×4" hubs, matched 620.0 mm spring spans, front hydraulic discs + rear mechanical drums |
| **3. Steering, Actuator & Hardware** | 30" `3/4"-DD` column + 2 flange bearings + 1 U-joint, steering wheel/hub, hydraulic pedal/master cyl, 12V 2,000 lb 8" dump actuator, piano hinges, Grade 8 & SS fasteners | Straight 0.00° yaw steering column, exterior corner spring latches, and shoulder-bolt gate pivots |
| **4. Home Depot / Local Plastics** | 1 sheet 3/4" marine AB plywood, 1 sheet 1/4" white HDPE, 12-gal Husky tote, rubber T-latches, EPDM foam | Straight rip cuts only (dump bed floor, frunk tote shelf, cab floor) |

**3-Phase Assembly Sequence** (step-by-step diagrams in [`ASSEMBLY_MANUAL.pdf`](ASSEMBLY_MANUAL.pdf)):
1. **Phase 1 — Driveable Rolling Mule:** Bolt the 3-module `HRP-188` ladder chassis, crossmembers, outriggers, 4-corner leaf springs/shocks, solid axles, straight steering column, brakes, and 48V powertrain.
2. **Phase 2 — Dump Bed & Gate-Arm Workbench:** Mount rear dump hinges, electric actuator, tilt rails, marine plywood deck, 6 under-deck `CRS-135` swing-out gate arms, fold-down aluminum side leaves, and `SCHENK` tailgate.
3. **Phase 3 — Cab Enclosure, Roof & Frunk:** Bolt `HRP-188` B-pillars, harness bar, 1-piece swept A-pillars, rear bulkhead/header, aluminum canopy roof, 5.4° sloped hood, and louvered `SCHENK` front grille.

---

## Engineering Verification & Cut Sheet Previews

Every SendCutSend STEP file is unfolded directly from B-rep geometry into the 38-page flat-pattern packet ([`SCS_CUT_SHEETS.pdf`](SCS_CUT_SHEETS.pdf)), and high-load chassis, bed, and suspension brackets are verified with CalculiX linear static FEA (`tmp/fea_mk5/summary.json`, A36 yield = 250 MPa):

| Sample Cut Sheet (`C9` Louvered Grille) | Outrigger FEA (`SF 2.67`) | Workbench Gate Arm FEA (`SF 2.39`) |
| :---: | :---: | :---: |
| ![Cut Sheet C9](docs/previews/cutsheet_louvered_grille.png) | ![Outrigger FEA](docs/previews/fea_outrigger_stress.png) | ![Gate Arm FEA](docs/previews/fea_bed_gate_arm_stress.png) |

| Component (`HRP-188` / `CRS-135`) | Max von Mises | Max Displacement | Safety Factor | Verdict |
| --- | :---: | :---: | :---: | --- |
| `mk5_bed_rail` | 115.06 MPa | 0.50 mm | 2.17 | PASS |
| `mk5_outrigger_bracket` | 93.63 MPa | 1.07 mm | 2.67 | PASS |
| `mk5_b_pillar` | 108.60 MPa | 0.33 mm | 2.30 | PASS |
| `mk5_spring_hanger` | 66.14 MPa | 0.04 mm | 3.78 | PASS |
| `mk5_bed_gate_arm` | 104.73 MPa | 0.40 mm | 2.39 | PASS |
| `mk5_actuator_clevis` | 203.67 MPa | 0.04 mm | 1.23 | PASS (`peak_at_fixture`) |

---

## Deliverables & Documentation

- **[`SCS_CUT_SHEETS.pdf`](SCS_CUT_SHEETS.pdf)** ([HTML](SCS_CUT_SHEETS.html)) — 38-page SendCutSend Flat-Pattern Cut Sheet Packet (Master 36-part upload index + individual sheets `S3`–`S38` with vector unfolded drawings, bend centerlines & angles, blank/station dimensions, and hole callouts)
- **[`ASSEMBLY_MANUAL.pdf`](ASSEMBLY_MANUAL.pdf)** ([HTML](ASSEMBLY_MANUAL.html)) — 20-page IKEA-Style 3-Phase Assembly Manual with part inventories, fastener callouts, torque specs, and FEA tables
- **[`SALES_BROCHURE.pdf`](SALES_BROCHURE.pdf)** ([HTML](SALES_BROCHURE.html)) — 11-page Spec & Visual Overview Brochure
- **[`BOM.md`](BOM.md)** & **[`ORDER_LIST.md`](ORDER_LIST.md)** — Complete 4-vendor Bill of Materials and vendor checkout checklists
- **[`DESIGN_REVIEW.md`](DESIGN_REVIEW.md)** — Engineering design review & component analysis notes
- **[`STEP/scs_mk5/`](STEP/scs_mk5/)** — All 36 production SendCutSend STEP files (`A1`–`C9`)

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
│   └── lib/                    # Shared sheet-metal benders & Mk 5 specs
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
├── docs/
│   ├── renders/                # 5 Blender Cycles hero renders
│   └── previews/               # Cut sheet & FEA preview images for README
├── SCS_CUT_SHEETS.pdf          # 38-page flat-pattern cut sheet packet
├── ASSEMBLY_MANUAL.pdf         # 20-page assembly manual
├── SALES_BROCHURE.pdf          # 11-page brochure
├── BOM.md                      # Complete 4-vendor Bill of Materials
└── ORDER_LIST.md               # Vendor checkout checklist
```

---

## Viewing in 3D & Reproducing Builds (`text-to-cad`)

All CAD models, STEP exporters, DFM audits, CalculiX FEA studies, and cut-sheet generators run on **[text-to-cad](https://github.com/earthtojake/text-to-cad)** ([texttocad.dev](https://www.texttocad.dev) · [install docs](https://github.com/earthtojake/text-to-cad/blob/main/docs/install.md)), built and verified with `cad 0.11.22` (`build123d` + `OpenCASCADE` + `CalculiX`).

### Install `text-to-cad` (`cad`)

**macOS & Linux:**

```bash
curl -fsSL https://texttocad.dev/install.sh | sh
```

**Windows (PowerShell):**

```powershell
irm https://www.texttocad.dev/install.ps1 | iex
```

**CLI-only via `uv`:**

```bash
uv tool install cad
```

### View the 3D Assembly & Rebuild Outputs

```bash
# Start the local text-to-cad build & 3D viewer server once
cad server start

# Build and open the full Mk 5 UTV assembly in the interactive 3D viewer
cad run src/schenk_utv_mk5.py

# Regenerate all 36 SendCutSend STEP files
cad run src/scs_mk5_parts.py

# Run full interference sweeps, 36/36 sheet-metal DFM, and coaxial bolt audit
cad run tmp/verify_mk5_audit.py

# Run CalculiX FEA studies
cad run tmp/run_fea_mk5.py

# Regenerate the 38-page SendCutSend flat-pattern cut sheet packet
cad run tmp/build_scs_cut_sheets.py
```

---

## Safety & Experimental Vehicle Notice

This repository documents an experimental DIY off-road utility vehicle design. Builders are independently responsible for verifying fastener torque, hydraulic brake integrity, mechanical parking-brake function, 48V high-current fusing/contactor/E-stop wiring, and suitability for intended terrain and loads before operation. Not designed or certified for public-road use.
