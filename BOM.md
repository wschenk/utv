# SCHENK Mk 5 — Zero-Ghost-Part Bill of Materials (1-Vendor Sheet-Metal Build)

> **Architecture Summary:** SCHENK Mk 5 eliminates every CAD-vs-BOM disconnect from Mk 4.1 (`0` Telespar, `0` saw cuts, `0` unbought ghost brackets). All primary structural steel and aluminum comes cut, bent, and Satin Charcoal powder-coated from **SendCutSend (`36` unique STEPs, `93` total parts across `3` gauges, max flat blank `43.94" × 27.84"`)**, assembled exclusively with off-the-shelf running gear, a straight 1-U-joint steering column, 4-corner trailer leaf springs + 12" shocks, a clear-deck under-bed swing-out gate-arm workbench dump bed, and local plywood/HDPE/tote panels.

---

## 1. Vehicle Overview & Verified Dimensions

| Metric | Mk 5 Value | Notes |
| --- | --- | --- |
| Overall Bounding Box (`L × W × H`) | `2,795 × 1,581 × 1,695 mm` (`110.0" × 62.2" × 66.7"`) | `186` assembly parts (`0` overlaps across `8` poses + `7` articulation sweeps) |
| Wheelbase / Track Width | `1,910.0 mm` (`75.2"`) / `1,320.8 mm` (`52.0"`) | `22×10-10` off-road tires (`OD 558.8 mm / 22.0"`) |
| Frame Deck / Ground Clearance | `Z_FRAME_TOP = 482.6 mm` (`19.0"`) / `Z_RAIL_BOT = 387.6 mm` (`15.26"`) | `3-module` bolted `HRP-188` ladder rails |
| Steering Column (Option 1 — Simplest) | `719.8 mm` (`28.34"`) straight `3/4"-DD` shaft, `0.00°` lateral yaw | `Y = +250.0 mm`, `2×` `3/4"` 2-bolt flange bearings on saddles, `1×` `3/4"-DD` U-joint |
| Front & Rear Suspension (Option 2A) | `4×` `25-1/4"` 4-leaf springs (`620.0 mm` hanger span) + `4×` `12"` (`304.5 mm`) shocks | Solid golf-cart front beam axle + hydraulic discs; 5 kW rear e-axle w/ drums |
| Workbench Dump Bed (Option 3B — Gate Arms) | `1,114 × 1,114 mm` (`43.86" × 43.86"`) deck, `Z_DECK = 682.9 mm` (`26.9"`) | Closed corners (`0` posts/cables), `6×` under-deck `CRS-135` swing-out gate arms, `40°` electric dump (`194.7 mm / 7.66"` stroke <= `8.0"`) |
| Frunk Storage | `12-gal` low-profile waterproof Husky tote | Supported on plywood shelf under hinged `5.4°` aluminum hood |

---

## 2. Custom Sheet Metal — Vendor 1: SendCutSend (`STEP/scs_mk5/`)

- **Gauges (`3` total):** `HRP-188` (`0.188"` / `4.775 mm` A36 Steel), `CRS-135` (`0.135"` / `10 ga` / `3.429 mm` Mild Steel), `ALU-125` (`0.125"` / `3.175 mm` 5052-H32 Aluminum).
- **Finish (`1` single finish):** **Satin Charcoal** powder coat (`#2E3238`) across all `93` pieces.
- **DFM & Envelope Verification:** **`36 / 36` PASS** `cad step dfm --process sheet`; every unfolded blank is `<= 43.94" × 27.84"` (under the `44.0" × 30.0"` SendCutSend bend/finish box). Coaxial hole alignment measured across `22` bolted joints: `<= 0.014 mm` max transverse error.

### Group A — `HRP-188` (`0.188"` A36 Structural Steel, `13` STEPs, `44` pcs)

| STEP File (`STEP/scs_mk5/`) | Qty | Unfolded Blank (`mm` / `in`) | Role |
| --- | :---: | --- | --- |
| [`mk5_rail_center.step`](STEP/scs_mk5/mk5_rail_center.step) | 2 | `760.0 × 167.9` (`29.92" × 6.61"`) | Center L/R main ladder C-rails (`2×2` splice + outrigger grid) |
| [`mk5_rail_end.step`](STEP/scs_mk5/mk5_rail_end.step) | 4 | `960.0 × 167.9` (`37.80" × 6.61"`) | Symmetric FL/FR/RL/RR modular end C-rails |
| [`mk5_splice_sleeve.step`](STEP/scs_mk5/mk5_splice_sleeve.step) | 4 | `154.0 × 123.9` (`6.06" × 4.88"`) | Nested inner rail splice sleeves (`8× 3/8"` Grade 8 bolts ea) |
| [`mk5_front_bumper.step`](STEP/scs_mk5/mk5_front_bumper.step) | 1 | `860.0 × 223.4` (`33.86" × 8.80"`) | Flush front recovery bumper w/ winch/fairlead slot |
| [`mk5_outrigger_bracket.step`](STEP/scs_mk5/mk5_outrigger_bracket.step) | 4 | `296.7 × 177.4` (`11.68" × 6.98"`) | Full-rail-depth (`Z=387.6..565.0`) `2×2` 4-bolt cab outriggers |
| [`mk5_b_pillar.step`](STEP/scs_mk5/mk5_b_pillar.step) | 2 | `1112.0 × 168.9` (`43.78" × 6.65"`) | L/R vertical B-pillars overlapping outriggers & roof rails |
| [`mk5_harness_bar.step`](STEP/scs_mk5/mk5_harness_bar.step) | 1 | `1106.0 × 103.9` (`43.54" × 4.09"`) | Bolted rear harness/seatbelt portal (`7/16"-20` SAE bores) |
| [`mk5_spring_hanger.step`](STEP/scs_mk5/mk5_spring_hanger.step) | 8 | `173.4 × 74.0` (`6.83" × 2.91"`) | 4-corner identical leaf-spring hangers (`9/16"` eye bores) |
| [`mk5_shackle_strap.step`](STEP/scs_mk5/mk5_shackle_strap.step) | 8 | `68.0 × 29.0` (`2.68" × 1.14"`) | 4-corner swinging leaf shackle links (`2` per shackle) |
| [`mk5_shock_tower.step`](STEP/scs_mk5/mk5_shock_tower.step) | 4 | `175.0 × 152.4` (`6.89" × 6.00"`) | 4-corner bolted shock gusset towers |
| [`mk5_dump_hinge.step`](STEP/scs_mk5/mk5_dump_hinge.step) | 2 | `293.4 × 74.0` (`11.55" × 2.91"`) | Rear dump pivot clevises (`X=-1265, Z=580`, `9/16"` pin) |
| [`mk5_bed_rail.step`](STEP/scs_mk5/mk5_bed_rail.step) | 2 | `1114.0 × 151.9` (`43.86" × 5.98"`) | Formed `76 mm` main dump tilt rails w/ integral pivot bore |
| [`mk5_actuator_clevis.step`](STEP/scs_mk5/mk5_actuator_clevis.step) | 2 | `147.4 × 52.0` (`5.80" × 2.05"`) | Single-piece double-shear U-clevises (`1` chassis, `1` bed) |

### Group B — `CRS-135` (`0.135"` / 10 ga Mild Steel, `14` STEPs, `39` pcs)

| STEP File (`STEP/scs_mk5/`) | Qty | Unfolded Blank (`mm` / `in`) | Role |
| --- | :---: | --- | --- |
| [`mk5_crossmember.step`](STEP/scs_mk5/mk5_crossmember.step) | 7 | `698.0 × 166.2` (`27.48" × 6.54"`) | Nested ladder crossmembers (`-1320..-1140, -560..-276, +276..+1320`) |
| [`mk5_cowl_brace.step`](STEP/scs_mk5/mk5_cowl_brace.step) | 1 | `1032.0 × 164.2` (`40.63" × 6.46"`) | Cross-cab structural cowl & hood-hinge brace |
| [`mk5_steering_saddle.step`](STEP/scs_mk5/mk5_steering_saddle.step) | 2 | `100.5 × 86.0` (`3.96" × 3.39"`) | `55.8°` bearing saddles (upper dash shelf + lower pedal tray) |
| [`mk5_pedal_tray.step`](STEP/scs_mk5/mk5_pedal_tray.step) | 1 | `299.6 × 216.0` (`11.80" × 8.50"`) | Steel brake master cyl, throttle pedal & lower bearing mount tray |
| [`mk5_seat_pedestal.step`](STEP/scs_mk5/mk5_seat_pedestal.step) | 2 | `1000.0 × 191.2` (`39.37" × 7.53"`) | Cross-cab `115 mm` seat pedestal C-channels (`X=-85, +115`) |
| [`mk5_battery_tray.step`](STEP/scs_mk5/mk5_battery_tray.step) | 1 | `1112.7 × 504.0` (`43.81" × 19.84"`) | Narrowed `286 mm` drop-in cradle for 48V 105Ah LiFePO4 battery |
| [`mk5_electronics_tray.step`](STEP/scs_mk5/mk5_electronics_tray.step) | 1 | `580.0 × 359.6` (`22.83" × 14.16"`) | Protective tray spanning `-560` to `-276` crossmembers |
| [`mk5_rocker_sill.step`](STEP/scs_mk5/mk5_rocker_sill.step) | 2 | `873.0 × 94.4` (`34.37" × 3.72"`) | Cab rocker sills w/ outward step lip (`Z=422.0..482.6`) |
| [`mk5_a_pillar.step`](STEP/scs_mk5/mk5_a_pillar.step) | 2 | `1107.4 × 148.2` (`43.60" × 5.83"`) | 1-pc `10°`-raked A-pillars overlapping outriggers & roof rails |
| [`mk5_roof_side_rail.step`](STEP/scs_mk5/mk5_roof_side_rail.step) | 2 | `660.0 × 155.8` (`25.98" × 6.13"`) | Canopy L-channels tying A-pillars & B-pillars to roof panel |
| [`mk5_nose_side_panel.step`](STEP/scs_mk5/mk5_nose_side_panel.step) | 2 | `678.0 × 412.8` (`26.69" × 16.25"`) | Structural front nose stanchions w/ truss slots |
| [`mk5_bed_crossmember.step`](STEP/scs_mk5/mk5_bed_crossmember.step) | 4 | `1114.0 × 129.2` (`43.86" × 5.09"`) | Dump bed deck crossmembers (`0` Telespar) |
| [`mk5_bed_gate_pivot.step`](STEP/scs_mk5/mk5_bed_gate_pivot.step) | 6 | `147.0 × 64.0` (`5.79" × 2.52"`) | Under-deck U-clevis pivot brackets for swing-out workbench arms |
| [`mk5_bed_gate_arm.step`](STEP/scs_mk5/mk5_bed_gate_arm.step) | 6 | `205.0 × 100.2` (`8.07" × 3.94"`) | Under-deck 205 mm swing-out C-channel workbench support gate arms |

### Group C — `ALU-125` (`0.125"` 5052-H32 Aluminum, `9` STEPs, `10` pcs)

| STEP File (`STEP/scs_mk5/`) | Qty | Unfolded Blank (`mm` / `in`) | Role |
| --- | :---: | --- | --- |
| [`mk5_dash_panel.step`](STEP/scs_mk5/mk5_dash_panel.step) | 1 | `1020.0 × 285.2` (`40.16" × 11.23"`) | Folded instrument dash w/ slotted `3/4"-DD` column pass-through & bottom shelf |
| [`mk5_bed_headache_wall.step`](STEP/scs_mk5/mk5_bed_headache_wall.step) | 1 | `1114.0 × 391.9` (`43.86" × 15.43"`) | Clean front dump bed headache wall (`4×` deck flange mounts) |
| [`mk5_bed_side_wall.step`](STEP/scs_mk5/mk5_bed_side_wall.step) | 2 | `1100.0 × 382.2` (`43.31" × 15.05"`) | Flush closed-corner gate-arm workbench side shells (`2"` hinge pitch) |
| [`mk5_schenk_tailgate.step`](STEP/scs_mk5/mk5_schenk_tailgate.step) | 1 | `1104.0 × 382.2` (`43.46" × 15.05"`) | Pierced `SCHENK` closed-corner tailgate supported under deck (`2"` hinge pitch) |
| [`mk5_rear_bulkhead.step`](STEP/scs_mk5/mk5_rear_bulkhead.step) | 1 | `1110.0 × 641.9` (`43.70" × 25.27"`) | Lower cab rear bulkhead lapping B-pillars behind `X=-205` |
| [`mk5_rear_header_schenk.step`](STEP/scs_mk5/mk5_rear_header_schenk.step) | 1 | `1110.0 × 197.9` (`43.70" × 7.79"`) | Upper `SCHENK` cab structural header lapping B-pillars |
| [`mk5_roof_panel.step`](STEP/scs_mk5/mk5_roof_panel.step) | 1 | `1116.0 × 707.0` (`43.94" × 27.84"`) | Canopy roof cap overlapping roof side rails |
| [`mk5_sloped_hood.step`](STEP/scs_mk5/mk5_sloped_hood.step) | 1 | `815.5 × 624.0` (`32.11" × 24.57"`) | `5.4°` sloped frunk hood clearing nose panels & `12-gal` tote |
| [`mk5_louvered_grille.step`](STEP/scs_mk5/mk5_louvered_grille.step) | 1 | `696.0 × 306.9` (`27.40" × 12.08"`) | Front `SCHENK` louvered nose grille w/ `4"` headlight cutouts |

---

## 3. Structural Verification — CalculiX FEA (`STEP/scs_mk5/`, A36 Yield = 250 MPa)

| Component (`HRP-188`) | Boundary Conditions & Rated Load | Max von Mises | Max Disp | Safety Factor | Status |
| --- | --- | :---: | :---: | :---: | --- |
| `mk5_bed_rail` | Pinned at `9/16"` dump pivot + `X=-930`/`-268` crossmembers; `2,224 N` (`500 lb`) half-bed + `3G` | `114.34 MPa` | `0.499 mm` | **`2.19`** | `ok=True` (`>= 2.0`) |
| `mk5_outrigger_bracket` | Fixed at `2×2` rail web bores + inner lap face; `[0, 400, -1000] N` + `3G` cab quarter-load | `93.63 MPa` | `1.070 mm` | **`2.67`** | `ok=True` (`>= 2.0`, 0 warnings) |
| `mk5_b_pillar` | Fixed at outrigger (`510/545`), rear bulkhead (`580/960`), harness (`1146`), header (`1500`); `[0, 450, -1000] N` roof load | `108.60 MPa` | `0.329 mm` | **`2.30`** | `ok=True` (`>= 2.0`) |
| `mk5_actuator_clevis` | 1-pc U-clevis fixed at base bolts + clamped flange (`face 8/14`); `4,442 N` (`1,000 lbf`) double-shear pull along `ACT_DIR` | `203.67 MPa` | `0.039 mm` | **`1.23`** | `ok=True` (`warning:peak_at_fixture` at bend tangent edge; ear/pin body `~30–50 MPa`, inner bend `~90–110 MPa`; optional drop-in upgrade: COTS `1/4"` stamped clevis) |

---

## 4. COTS Running Gear, Steering, Electrical & Local Materials

### Vendor 2 — Golf-Cart / EV Running Gear & Front Solid Disc Axle
- **Rear Powertrain:** `48V 5 kW` BLDC golf-cart rear differential crate e-axle w/ integrated mechanical drum brakes (`4×4"` hubs) + `48V 5 kW` programmable controller, main contactor, precharge resistor kit, and hall-effect throttle pedal.
- **Battery:** `48V 105Ah` LiFePO4 battery module (`~500 × 268 × 195 mm`, seated cleanly w/ `9 mm/side` EPDM foam inside the `286 mm` `mk5_battery_tray`).
- **Front Solid Beam Axle & Brakes (Option 2A):** Golf-cart (Club Car / EZGO style) solid steel front beam axle w/ kingpin clevises, steerable spindle uprights, `4×4"` hubs, bolted caliper brackets, hydraulic twin disc rotors & front brake calipers.
- **4-Corner Identical Suspension:** `4×` `25-1/4"` 4-leaf `1,000 lb` trailer springs (`620.0 mm` hanger span), `4×` `12"` (`305 mm` eye-to-eye) hydraulic/coil-over shocks (`304.5 mm` installed), `2×` U-bolt/shock plates + `4×` axle bump stops.
- **Wheels & Tires:** `4×` `22×10-10` off-road tires mounted on `10×7` steel/alloy wheels (`4×4"` bolt pattern).
- **Lighting & Safety Controls:** `1×` `20"` LED roof lightbar, `2×` `4"` round LED headlights w/ bezels, `2×` flush LED tail/brake lights, `1×` 48V digital dash display, `1×` latching red E-stop mushroom switch.

### Vendor 3 — Straight Steering, Hydraulic Brakes, Dump Actuator & Hardware
- **Simplest Straight 1-U-Joint Steering (`0.00°` yaw):**
  - `1×` `30"` length `3/4"-DD` steel steering shaft (trimmed or positioned `28.34"` / `719.8 mm` installed between wheel hub & U-joint)
  - `2×` `3/4"` 2-bolt cast/stamped flange bearings (bolted flush onto upper & lower `mk5_steering_saddle`s)
  - `1×` `3/4"-DD` to rack-splined single steering U-joint
  - `1×` Golf-cart steering rack & pinion w/ pitman drop, drag link & tie rod
  - `1×` `13"` off-road steering wheel + `3/4"-DD` hub adapter
- **Hydraulic Brake Plumbing:** `1×` single-circuit hydraulic brake pedal & master cylinder assembly (`Y=318`), `1×` braided stainless front brake line tee & caliper flex hoses, `1×` center mechanical handbrake lever & dual rear drum cables.
- **Electric Dump System:** `1×` `12V` `2,000 lb` `8"`-stroke linear actuator (`432.7 mm` / `17.03"` closed, `194.7 mm` / `7.66"` stroke at `40°` dump) + momentary rocker switch & DC-DC `48V->12V` converter.
- **Workbench, Latches & Hinges:** `4×` exterior stainless spring draw latches (front headache wall + rear side wall corners), `6×` `3/8"-16 × 2.0"` stainless pivot shoulder bolts w/ nylon thrust washers & nyloc nuts (swing-out workbench gate arm pivots); `24"` continuous piano hinges (rear hood hinge, tailgate & both workbench walls, pre-punched on `2"` centers).
- **Seating & Belts:** `2×` contoured UTV bucket seats w/ sliders + `2×` 3-point SAE seatbelts (`7/16"-20` anchor hardware).
- **Fastener Pack (Zero-Weld Bolted Assembly):**
  - **Grade 8 `3/8"-16` flanged bolts + nyloc nuts (`~110 pcs`):** Rail splices (`32`), crossmembers (`28`), outriggers (`28`), shock towers & hangers (`24`), actuator clevises (`4`), seat pedestals/saddles/trays/bed rails (`~30`).
  - **`9/16"` Grade 8 pivot pins & nylocs (`14 pcs`):** `12×` leaf spring eyes & shackles, `2×` dump bed pivot hinges.
  - **`1/4"-20` SS button-head bolts + nylocs (`~65 pcs`):** `ALU-125` panels, dash, cowl, grille, roof, corners, and hinges.

### Vendor 4 — Local Home Improvement / Plastics Store (`0` CNC needed)
- **Plywood (`3/4"` Marine Grade AB, `1` sheet `4'×8'` ripped to 3 simple straight panels):**
  - Dump bed deck: `43.86" × 43.86"` (`1,114 × 1,114 mm`)
  - Frunk tote shelf: `15.1" × 19.8"` (`384 × 504 mm`)
  - Cab floor & toe-board pieces (`19.05 mm` thick, jigsaw notch around lower steering pass-through).
- **Worktop Liner (`1/4"` White HDPE sheet `4'×4'`):**
  - Left & right workbench inner worktops (`42.2" × 11.6"` / `1,072 × 294 mm` × 2).
- **Frunk Bin:** `1×` Husky `12-gal` low-profile waterproof latching tote (`~380 × 500 × 246 mm`) + `2×` rubber hood draw latches.
- **Trim:** Edge trim, EVA battery pad strips, molded UTV fender flares (`4×` w/ L-brackets).
