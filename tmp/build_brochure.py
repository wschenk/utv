"""Generate Schenk Light Industry CORP — SCHENK Mk 5 11-page shareable SALES_BROCHURE.html & SALES_BROCHURE.pdf."""

import base64
import re
import subprocess
from pathlib import Path

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
MAN_FIGS = PROJ / "tmp" / "manual_figs"
BRAIN_MAN_FIGS = Path(
    "/Users/wschenk/.gemini/antigravity/brain/761ba356-df64-4272-9489-39c305f51077/schenk_manual_figs"
)
RENDERS = PROJ / "tmp" / "brochure_renders"
REFS = PROJ / "tmp" / "brochure_refs"
FEA_FIGS = PROJ / "tmp" / "fea_mk5"

HTML_OUT = PROJ / "SALES_BROCHURE.html"
PDF_OUT = PROJ / "SALES_BROCHURE.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TOTAL_PAGES = 11


def data_uri(name: str, folder: str = "auto") -> str:
    candidates = []
    if folder == "renders":
        candidates.append(RENDERS / name)
    elif folder == "refs":
        candidates.append(REFS / name)
    elif folder == "fea":
        candidates.extend([MAN_FIGS / name, BRAIN_MAN_FIGS / name])
    elif folder == "manual":
        candidates.extend([MAN_FIGS / name, BRAIN_MAN_FIGS / name])
    else:
        candidates.extend(
            [RENDERS / name, REFS / name, MAN_FIGS / name, BRAIN_MAN_FIGS / name]
        )

    for p in candidates:
        if p.exists():
            mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f"data:{mime};base64,{b64}"
    raise FileNotFoundError(f"Missing brochure image: {name} (checked {candidates})")


GROUP_A = [
    ("A1", "mk5_rail_center.png", "Center Chassis Rail", "mk5_rail_center.step", "2×", "2 bends", "P1 · 29.9\" × 6.6\""),
    ("A2", "mk5_rail_end.png", "Sym End Rail (4 Corners)", "mk5_rail_end.step", "4×", "2 bends", "P1 · 37.8\" × 6.6\""),
    ("A3", "mk5_splice_sleeve.png", "154 mm 8-Bolt Splice", "mk5_splice_sleeve.step", "4×", "2 bends", "P1 · 35 ft-lb Lap"),
    ("A4", "mk5_front_bumper.png", "Flush Front Bumper", "mk5_front_bumper.step", "1×", "2 bends", "P1 · 33.9\" × 8.8\""),
    ("A5", "mk5_outrigger_bracket.png", "Cab Outrigger Bracket", "mk5_outrigger_bracket.step", "4×", "2 bends", "P1 · FEA SF 2.67"),
    ("A6", "mk5_b_pillar.png", "Vertical B-Pillar Portal", "mk5_b_pillar.step", "2×", "2 bends", "P2B · FEA SF 2.30"),
    ("A7", "mk5_harness_bar.png", "Harness Bar + Belt Ties", "mk5_harness_bar.step", "1×", "2 bends", "P2B · 7/16\"-20 Bores"),
    ("A8", "mk5_spring_hanger.png", "4-Corner Spring Hanger", "mk5_spring_hanger.step", "8×", "2 bends", "P1 · FEA SF 3.78"),
    ("A9", "mk5_shackle_strap.png", "4-Corner Shackle Strap", "mk5_shackle_strap.step", "8×", "Flat Cut", "P1 · 9/16\" Eye"),
    ("A10", "mk5_shock_tower.png", "4-Corner Shock Tower", "mk5_shock_tower.step", "4×", "Flat Cut", "P1 · Web Bolted"),
    ("A11", "mk5_dump_hinge.png", "40° Dump Hinge Clevis", "mk5_dump_hinge.step", "2×", "2 bends", "P2A · 9/16\" Pivot"),
    ("A12", "mk5_bed_rail.png", "Formed 76mm Bed Rail", "mk5_bed_rail.step", "2×", "2 bends", "P2A · FEA SF 2.17"),
    ("A13", "mk5_actuator_clevis.png", "1-Pc Actuator U-Clevis", "mk5_actuator_clevis.step", "2×", "2 bends", "P2A · Double Shear"),
]

GROUP_B = [
    ("B1", "mk5_crossmember.png", "Nested Crossmember", "mk5_crossmember.step", "7×", "2 bends", "P1 · 27.5\" × 6.5\""),
    ("B2", "mk5_cowl_brace.png", "Structural Cowl Brace", "mk5_cowl_brace.step", "1×", "2 bends", "P1 · 40.6\" × 6.5\""),
    ("B3", "mk5_steering_saddle.png", "55.8° Bearing Saddle", "mk5_steering_saddle.step", "2×", "2 bends", "P1 · Straight Col"),
    ("B4", "mk5_pedal_tray.png", "Pedal & Bearing Tray", "mk5_pedal_tray.step", "1×", "2 bends", "P1 · Master + MC"),
    ("B5", "mk5_seat_pedestal.png", "Cross Seat Pedestal", "mk5_seat_pedestal.step", "2×", "2 bends", "P1 · 39.4\" × 7.5\""),
    ("B6", "mk5_battery_tray.png", "105Ah Battery Cradle", "mk5_battery_tray.step", "1×", "4 bends", "P1 · Drop-In Bay"),
    ("B7", "mk5_electronics_tray.png", "Controller Elec Tray", "mk5_electronics_tray.step", "1×", "2 bends", "P1 · Protected Bay"),
    ("B8", "mk5_rocker_sill.png", "Bolted Cab Rocker Sill", "mk5_rocker_sill.step", "2×", "2 bends", "P2B · 34.4\" × 3.7\""),
    ("B9", "mk5_a_pillar.png", "1-Piece 10° A-Pillar", "mk5_a_pillar.step", "2×", "2 bends", "P2B · 43.6\" × 5.8\""),
    ("B10", "mk5_roof_side_rail.png", "Roof Canopy Drip Rail", "mk5_roof_side_rail.step", "2×", "2 bends", "P2B · 26.0\" × 6.1\""),
    ("B11", "mk5_nose_side_panel.png", "Nose Side Stanchion", "mk5_nose_side_panel.step", "2×", "2 bends", "P1 · Truss Slots"),
    ("B12", "mk5_bed_crossmember.png", "Bed Deck Crossmember", "mk5_bed_crossmember.step", "4×", "2 bends", "P2A · 0 Telespar"),
    ("B13", "mk5_bed_gate_pivot.png", "Under-Deck Gate Pivot", "mk5_bed_gate_pivot.step", "6×", "2 bends", "P2A · Flush U-Clevis"),
    ("B14", "mk5_bed_gate_arm.png", "Swing-Out Gate Arm", "mk5_bed_gate_arm.step", "6×", "2 bends", "P2A · FEA SF 2.39"),
]

GROUP_C = [
    ("C1", "mk5_dash_panel.png", "Folded Slotted Dash", "mk5_dash_panel.step", "1×", "3 bends", "P1 · Shelf+Display"),
    ("C2", "mk5_bed_headache_wall.png", "Clean Headache Wall", "mk5_bed_headache_wall.step", "1×", "3 bends", "P2A · 43.9\" × 15.4\""),
    ("C3", "mk5_bed_side_wall.png", "Bench Wall (2\" Pitch)", "mk5_bed_side_wall.step", "2×", "3 bends", "P2A · 43.3\" Closed"),
    ("C4", "mk5_schenk_tailgate.png", "Stencil SCHENK Tailgate", "mk5_schenk_tailgate.step", "1×", "3 bends", "P2A · 43.5\" Clean"),
    ("C5", "mk5_rear_bulkhead.png", "Solid Rear Bulkhead", "mk5_rear_bulkhead.step", "1×", "2 bends", "P2B · 43.7\" × 25.3\""),
    ("C6", "mk5_rear_header_schenk.png", "SCHENK Cutout Header", "mk5_rear_header_schenk.step", "1×", "2 bends", "P2B · 43.7\" × 7.8\""),
    ("C7", "mk5_roof_panel.png", "1-Piece Canopy Roof", "mk5_roof_panel.step", "1×", "2 bends", "P2B · 43.9\" × 27.8\""),
    ("C8", "mk5_sloped_hood.png", "5.4° Sloped Frunk Hood", "mk5_sloped_hood.step", "1×", "3 bends", "P2B · Over 12-Gal"),
    ("C9", "mk5_louvered_grille.png", "Louvered SCHENK Grille", "mk5_louvered_grille.step", "1×", "3 bends", "P2B · 4\" Headlights"),
]

FEA_ITEMS = [
    ("fea_mk5_bed_rail_stress.png", "Bed Tilt Rail (HRP-188)", "115.1 MPa", "SF 2.17 PASS", "0.50 mm", "2,224 N (500 lb) + 3g on 9/16\" pivot"),
    ("fea_mk5_outrigger_bracket_stress.png", "Outrigger Bracket (HRP-188)", "93.6 MPa", "SF 2.67 PASS", "1.07 mm", "1,000 N vert + 400 N lat + 3g; 0 warns"),
    ("fea_mk5_b_pillar_stress.png", "Vertical B-Pillar (HRP-188)", "108.6 MPa", "SF 2.30 PASS", "0.33 mm", "1,000 N vert + 450 N lat; portal tied"),
    ("fea_mk5_spring_hanger_stress.png", "Spring Hanger (HRP-188)", "66.1 MPa", "SF 3.78 PASS", "0.04 mm", "5,880 N (~3g) bump across 8× hangers"),
    ("fea_mk5_bed_gate_arm_stress.png", "Workbench Gate Arm (CRS-135)", "104.7 MPa", "SF 2.39 PASS", "0.40 mm", "667 N (150 lb/arm · 300 lb/side); 0 warns"),
    ("fea_mk5_actuator_clevis_stress.png", "Actuator Clevis (HRP-188)", "203.7 MPa*", "SF 1.23 OK*", "0.04 mm", "4,442 N pull; *edge peak, ear body ~40 MPa"),
]


def scs_card_html(item, badge_cls: str) -> str:
    code, png, name, step_name, qty, bends, note = item
    return f"""
    <div class="part-card">
      <div class="part-top">
        <span class="part-code {badge_cls}">{code}</span>
        <span class="part-qty">{qty}</span>
      </div>
      <div class="part-thumb"><img src="{data_uri(png, 'manual')}" alt="{name}"></div>
      <div class="part-name">{name}</div>
      <div class="part-file">{step_name}</div>
      <div class="part-meta"><span>{bends}</span><span class="part-phase">{note}</span></div>
    </div>"""


def page_header(section_tag: str, page_title: str) -> str:
    return f"""
  <div class="hdr-bar">
    <div class="hdr-left">
      <span class="brand-mini">SCHENK LIGHT INDUSTRY CORP</span>
      <span class="hdr-sep">/</span>
      <span class="sec-tag">{section_tag}</span>
    </div>
    <div class="hdr-right">{page_title}</div>
  </div>"""


def page_footer(num: int, label: str) -> str:
    return f"""
  <div class="ftr-bar">
    <span>SCHENK LIGHT INDUSTRY CORP  &middot;  SCHENK Mk 5 1-VENDOR UTILITY EV</span>
    <span>{label}  &nbsp;|&nbsp;  <b>{num:02d} / {TOTAL_PAGES:02d}</b></span>
  </div>"""


def build_html() -> str:
    fea_cards = []
    for png, title, stress, status, disp, desc in FEA_ITEMS:
        fea_cards.append(f"""
        <div class="fea-card">
          <div class="fea-img"><img src="{data_uri(png, 'fea')}" alt="{title}"></div>
          <div class="fea-body">
            <div class="fea-head">
              <span class="fea-title">{title}</span>
              <span class="fea-badge">{status}</span>
            </div>
            <div class="fea-stats">Peak: <b>{stress}</b> &nbsp;&middot;&nbsp; Disp: <b>{disp}</b></div>
            <div class="fea-desc">{desc}</div>
          </div>
        </div>""")

    group_a_cards = "".join(scs_card_html(x, "badge-a") for x in GROUP_A)
    group_b_cards = "".join(scs_card_html(x, "badge-b") for x in GROUP_B)
    group_c_cards = "".join(scs_card_html(x, "badge-c") for x in GROUP_C)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>SCHENK Mk 5 — Family Sales Brochure | Schenk Light Industry CORP</title>
<style>
  @page {{ size: letter portrait; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Helvetica Neue", Arial, sans-serif;
    color: #1A1D21; background: #141619;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  .page {{
    width: 8.5in; height: 11in; background: #FAF9F6; position: relative; overflow: hidden;
    padding: 0.40in 0.45in 0.44in 0.45in; display: flex; flex-direction: column;
    justify-content: space-between; page-break-after: always; break-after: page; margin: 0 auto 12px auto;
  }}
  @media print {{
    body {{ background: #FAF9F6; }}
    .page {{ margin: 0; box-shadow: none; }}
    .page:last-child {{ page-break-after: auto; break-after: auto; }}
  }}
  .cover-page {{ background: #15181C; color: #FAF9F6; padding: 0; justify-content: flex-start; }}
  .cover-top {{ padding: 0.40in 0.48in 0.22in 0.48in; background: linear-gradient(180deg, #101216 0%, #191D23 100%); border-bottom: 3px solid #FF6B00; }}
  .corp-lockup {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
  .corp-name {{ font-size: 11.5px; font-weight: 800; letter-spacing: 2.8px; color: #FF6B00; text-transform: uppercase; }}
  .corp-pill {{ font-size: 9.5px; font-weight: 700; letter-spacing: 1.2px; color: #E2E5E9; border: 1px solid #3C434D; padding: 4px 10px; border-radius: 3px; background: #20252C; }}
  .cover-title {{ font-size: 46px; font-weight: 900; letter-spacing: -1.1px; line-height: 0.98; color: #FFFFFF; margin-bottom: 8px; }}
  .cover-title span {{ color: #FF6B00; }}
  .cover-sub {{ font-size: 14px; font-weight: 400; line-height: 1.38; color: #CFD5DD; max-width: 7.0in; }}
  .cover-hero-wrap {{ position: relative; width: 100%; height: 6.18in; overflow: hidden; background: #0F1114; }}
  .cover-hero-wrap img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 52%; display: block; }}
  .cover-caption-tag {{ position: absolute; bottom: 14px; left: 24px; background: rgba(16, 18, 22, 0.86); border-left: 3px solid #FF6B00; padding: 6px 12px; font-size: 9.5px; color: #ECEFF3; }}
  .cover-bottom {{ flex: 1; padding: 0.20in 0.48in 0.22in 0.48in; display: flex; flex-direction: column; justify-content: space-between; background: #15181C; }}
  .cover-stats {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  .cstat {{ background: #1E232A; border: 1px solid #2F3640; border-top: 2.5px solid #FF6B00; padding: 8px 10px; border-radius: 3px; }}
  .cstat-val {{ font-size: 14.5px; font-weight: 800; color: #FFFFFF; margin-bottom: 2px; }}
  .cstat-lbl {{ font-size: 8.3px; color: #AAB3BF; text-transform: uppercase; letter-spacing: 0.5px; line-height: 1.25; }}
  .cover-foot {{ display: flex; justify-content: space-between; align-items: center; font-size: 8.8px; color: #8D96A3; border-top: 1px solid #2A3038; padding-top: 8px; }}

  .hdr-bar {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #1C2026; padding-bottom: 6px; margin-bottom: 9px; flex-shrink: 0; }}
  .hdr-left {{ display: flex; align-items: center; gap: 7px; }}
  .brand-mini {{ font-size: 8.5px; font-weight: 800; letter-spacing: 1.5px; color: #FF6B00; }}
  .hdr-sep {{ color: #B8B3A8; font-size: 10px; }}
  .sec-tag {{ font-size: 8.5px; font-weight: 700; letter-spacing: 1.1px; color: #4A515B; text-transform: uppercase; }}
  .hdr-right {{ font-size: 9px; font-weight: 700; color: #1C2026; letter-spacing: 0.5px; text-transform: uppercase; }}
  .ftr-bar {{ display: flex; justify-content: space-between; align-items: center; border-top: 1px solid #D9D5CC; padding-top: 6px; margin-top: 7px; font-size: 8px; color: #6B727D; flex-shrink: 0; }}
  .content-body {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: 8px; min-height: 0; }}

  h1.page-h1 {{ font-size: 22px; font-weight: 850; letter-spacing: -0.4px; color: #171A1F; line-height: 1.12; margin-bottom: 4px; }}
  .lead {{ font-size: 10.2px; line-height: 1.42; color: #424953; margin-bottom: 8px; }}

  .hero-band-photo {{ width: 100%; height: 3.40in; border-radius: 4px; overflow: hidden; border: 1px solid #D5D0C5; position: relative; margin-bottom: 9px; }}
  .hero-band-photo img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .photo-badge {{ position: absolute; bottom: 9px; left: 10px; background: rgba(20, 23, 28, 0.88); color: #FFFFFF; border-left: 3px solid #FF6B00; padding: 4px 10px; font-size: 8.5px; font-weight: 600; }}
  .pillars-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 9px; }}
  .pillar {{ background: #FFFFFF; border: 1px solid #E2DDD2; border-left: 3.5px solid #FF6B00; padding: 8px 10px; border-radius: 3px; }}
  .pillar h3 {{ font-size: 10.6px; font-weight: 800; color: #181B20; margin-bottom: 3px; }}
  .pillar p {{ font-size: 8.8px; line-height: 1.36; color: #49505A; }}
  .cad-profile-strip {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 8px 12px; display: grid; grid-template-columns: 3.40in 1fr; gap: 12px; align-items: center; }}
  .cad-profile-strip img {{ width: 100%; height: 1.98in; object-fit: contain; display: block; }}
  .dim-title {{ font-size: 9.2px; font-weight: 800; letter-spacing: 0.7px; color: #FF6B00; text-transform: uppercase; margin-bottom: 5px; }}
  .dim-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 5px 10px; }}
  .dim-cell {{ border-bottom: 1px solid #ECE8DF; padding-bottom: 3px; }}
  .dim-k {{ font-size: 7.6px; color: #6B727D; text-transform: uppercase; }}
  .dim-v {{ font-size: 9.8px; font-weight: 800; color: #1A1E24; }}

  .scene-wide {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; overflow: hidden; margin-bottom: 9px; }}
  .scene-wide-img {{ width: 100%; height: 3.35in; overflow: hidden; position: relative; }}
  .scene-wide-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .scene-caption-bar {{ padding: 8px 12px; display: flex; justify-content: space-between; align-items: center; gap: 12px; background: #1B1F25; color: #F4F5F7; }}
  .scene-caption-bar h3 {{ font-size: 11px; font-weight: 800; color: #FF6B00; margin-bottom: 2px; }}
  .scene-caption-bar p {{ font-size: 8.7px; line-height: 1.35; color: #D2D7DF; }}
  .scene-pill-stat {{ background: #282E37; border: 1px solid #3D4552; padding: 5px 10px; border-radius: 3px; text-align: right; flex-shrink: 0; }}
  .scene-pill-stat b {{ display: block; font-size: 10.8px; color: #FFFFFF; }}
  .scene-pill-stat span {{ font-size: 7.4px; color: #FF9F5A; text-transform: uppercase; }}

  .scenes-pair {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .scene-card {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; overflow: hidden; display: flex; flex-direction: column; }}
  .scene-card-img {{ width: 100%; height: 2.36in; overflow: hidden; }}
  .scene-card-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .scene-card-body {{ padding: 8px 10px; flex: 1; }}
  .scene-card-body h4 {{ font-size: 10.4px; font-weight: 800; color: #191D23; margin-bottom: 3px; }}
  .scene-card-body p {{ font-size: 8.6px; line-height: 1.35; color: #49505A; }}

  .safety-duo {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 8px; }}
  .sys-box {{ background: #1B1F25; color: #F4F5F7; border-radius: 4px; padding: 8px 11px; border-top: 3px solid #FF6B00; }}
  .sys-box h3 {{ font-size: 10.3px; font-weight: 800; color: #FFFFFF; margin-bottom: 4px; }}
  .sys-box ul {{ padding-left: 14px; font-size: 8.4px; line-height: 1.36; color: #D2D7DF; }}
  .fea-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px; }}
  .fea-card {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 7px 9px; display: grid; grid-template-columns: 1.72in 1fr; gap: 9px; align-items: center; }}
  .fea-img img {{ width: 100%; height: 1.52in; object-fit: contain; display: block; background: #F8F8F7; border-radius: 2px; }}
  .fea-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 4px; margin-bottom: 3px; }}
  .fea-title {{ font-size: 8.7px; font-weight: 800; color: #191D23; line-height: 1.2; }}
  .fea-badge {{ font-size: 7.2px; font-weight: 800; background: #E7F5EC; color: #0D6E3D; border: 1px solid #B7E1C7; padding: 1.5px 5px; border-radius: 2px; white-space: nowrap; }}
  .fea-stats {{ font-size: 8.1px; color: #252A32; margin-bottom: 2px; }}
  .fea-desc {{ font-size: 7.6px; line-height: 1.3; color: #575F6B; }}
  .disclaimer-strip {{ background: #FFF6ED; border: 1px solid #F4CBA4; border-left: 3.5px solid #FF6B00; padding: 6px 10px; font-size: 8px; line-height: 1.34; color: #4D3721; border-radius: 3px; }}

  .gate-banner {{ background: #1C2026; color: #FFFFFF; padding: 8px 12px; border-radius: 4px; display: flex; justify-content: space-between; align-items: center; border-left: 4px solid #FF6B00; margin-bottom: 8px; }}
  .gate-banner h2 {{ font-size: 12.5px; font-weight: 850; }}
  .gate-banner span {{ font-size: 8.8px; font-weight: 700; color: #FF9F5A; }}
  .steps-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 9px; }}
  .step-tile {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 7px; display: flex; flex-direction: column; }}
  .step-num {{ font-size: 7.8px; font-weight: 800; color: #FF6B00; margin-bottom: 4px; }}
  .step-tile img {{ width: 100%; height: 1.80in; object-fit: contain; display: block; margin-bottom: 5px; }}
  .step-tile h4 {{ font-size: 9px; font-weight: 800; color: #171A1F; margin-bottom: 3px; }}
  .step-tile p {{ font-size: 7.9px; line-height: 1.32; color: #545C66; }}
  .tools-strip {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 9px; }}
  .tool-pill {{ background: #FFFDF9; border: 1px solid #E2DDD2; border-left: 3px solid #1C2026; border-radius: 3px; padding: 7px 9px; }}
  .tool-pill b {{ display: block; font-size: 8.5px; color: #171A1F; margin-bottom: 2px; }}
  .tool-pill span {{ display: block; font-size: 7.7px; color: #575F6B; line-height: 1.28; }}
  .milestone-split {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 11px 13px; display: grid; grid-template-columns: 4.10in 1fr; gap: 13px; align-items: center; }}
  .milestone-split img {{ width: 100%; height: 3.10in; object-fit: contain; display: block; }}
  .check-list {{ list-style: none; font-size: 8.5px; line-height: 1.40; color: #2B313A; }}
  .check-list li {{ padding: 3px 0; border-bottom: 1px solid #EFECE4; }}
  .check-list li b {{ color: #FF6B00; }}

  .phase2-half {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 9px 11px; margin-bottom: 9px; }}
  .phase2-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 7px; padding-bottom: 4px; border-bottom: 1.5px solid #EAE6DC; }}
  .phase2-head h3 {{ font-size: 10.6px; font-weight: 850; color: #191D23; }}
  .phase2-head span {{ font-size: 8.1px; font-weight: 800; background: #FFF1E5; color: #C24D00; padding: 2px 8px; border-radius: 2px; }}
  .phase2-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 6px; }}
  .p2-card {{ background: #FAF9F6; border: 1px solid #E5E1D8; border-radius: 3px; padding: 6px; }}
  .p2-card img {{ width: 100%; height: 2.34in; object-fit: contain; display: block; background: #FFFFFF; margin-bottom: 5px; border-radius: 2px; }}
  .p2-card b {{ display: block; font-size: 8.5px; color: #171A1F; margin-bottom: 2px; }}
  .p2-card span {{ display: block; font-size: 7.6px; line-height: 1.28; color: #545C66; }}
  .p2-takeaway {{ background: #F4F2EC; border-left: 3px solid #FF6B00; padding: 5px 9px; font-size: 7.9px; color: #363C45; line-height: 1.34; }}

  .scs-summary-banner {{ background: #1B1F25; color: #FAF9F6; border-radius: 4px; padding: 8px 12px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 8px; }}
  .scs-stat b {{ display: block; font-size: 12.5px; color: #FF6B00; }}
  .scs-stat span {{ font-size: 7.7px; color: #CDD3DC; }}
  .group-head {{ display: flex; justify-content: space-between; align-items: center; padding: 5px 10px; border-radius: 3px; margin-bottom: 7px; font-size: 9.2px; font-weight: 800; }}
  .gh-a {{ background: #23272F; color: #FFFFFF; border-left: 4px solid #FF6B00; }}
  .gh-b {{ background: #2D3846; color: #FFFFFF; border-left: 4px solid #4DA6FF; }}
  .gh-c {{ background: #3D454F; color: #FFFFFF; border-left: 4px solid #35C48B; }}

  .catalog-grid-5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 7px; }}
  .catalog-grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; }}
  .part-card {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 3px; padding: 5px 6px; display: flex; flex-direction: column; }}
  .callout-card {{ background: #1B1F25; color: #FAF9F6; border: 1px solid #2F3640; border-top: 3px solid #FF6B00; justify-content: center; padding: 9px 10px; }}
  .callout-card b {{ font-size: 10px; color: #FF6B00; display: block; margin-bottom: 4px; }}
  .callout-card span {{ font-size: 7.8px; line-height: 1.35; color: #D4DAE3; }}
  .part-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; }}
  .part-code {{ font-size: 7.8px; font-weight: 850; padding: 1px 5px; border-radius: 2px; color: #FFFFFF; }}
  .badge-a {{ background: #FF6B00; }}
  .badge-b {{ background: #2563EB; }}
  .badge-c {{ background: #0D7A5F; }}
  .part-qty {{ font-size: 8.3px; font-weight: 850; color: #191D23; }}
  .part-thumb {{ width: 100%; height: 1.24in; background: #FFFFFF; display: flex; align-items: center; justify-content: center; margin-bottom: 3px; }}
  .catalog-grid-3 .part-thumb {{ height: 1.68in; }}
  .part-thumb img {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
  .part-name {{ font-size: 7.9px; font-weight: 800; color: #191D23; line-height: 1.12; margin-bottom: 1.5px; }}
  .part-file {{ font-size: 6.5px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #636B76; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-bottom: 2px; }}
  .part-meta {{ display: flex; justify-content: space-between; font-size: 6.8px; color: #4A515B; border-top: 1px solid #EEEAE2; padding-top: 2px; margin-top: auto; }}
  .part-phase {{ font-weight: 800; color: #1C2026; }}
  .dfm-note-box {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-left: 3.5px solid #FF6B00; border-radius: 3px; padding: 7px 10px; font-size: 8.4px; line-height: 1.38; color: #2B313A; }}

  .price-cards {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin-bottom: 9px; }}
  .p-card {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-top: 3.5px solid #1C2026; border-radius: 4px; padding: 8px 10px; }}
  .p-card.accent {{ border-top-color: #FF6B00; background: #FFFDF9; }}
  .p-card .p-tag {{ font-size: 7.5px; font-weight: 800; color: #FF6B00; text-transform: uppercase; letter-spacing: 0.6px; }}
  .p-card .p-amt {{ font-size: 19px; font-weight: 900; color: #171A1F; margin: 2px 0; }}
  .p-card .p-sub {{ font-size: 7.9px; line-height: 1.32; color: #525964; }}
  table.spec-tbl {{ width: 100%; border-collapse: collapse; background: #FFFFFF; border: 1px solid #DCD7CC; font-size: 8.4px; margin-bottom: 9px; }}
  table.spec-tbl th {{ background: #1C2026; color: #FFFFFF; text-align: left; padding: 6px 9px; font-weight: 700; font-size: 8px; }}
  table.spec-tbl td {{ padding: 6px 9px; border-bottom: 1px solid #ECE8DF; color: #252A32; vertical-align: top; }}
  table.spec-tbl tr:nth-child(even) td {{ background: #FAF9F6; }}
  .addons-band {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px; margin-bottom: 9px; }}
  .addon-card {{ background: #1B1F25; color: #F4F5F7; border-radius: 4px; border-left: 3.5px solid #FF6B00; padding: 8px 10px; }}
  .addon-card h4 {{ font-size: 9px; font-weight: 800; color: #FF9F5A; margin-bottom: 3px; }}
  .addon-card p {{ font-size: 8px; line-height: 1.34; color: #D2D7DF; }}
  .specs-cols {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px; }}
  .spec-box {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 8px 10px; }}
  .spec-box h4 {{ font-size: 8.8px; font-weight: 800; color: #FF6B00; text-transform: uppercase; margin-bottom: 4px; }}
  .spec-kv {{ display: flex; justify-content: space-between; font-size: 7.9px; padding: 2.5px 0; border-bottom: 1px solid #F0ECE3; }}
  .spec-kv span {{ color: #5C636E; }}
  .spec-kv b {{ color: #171A1F; text-align: right; }}

  .order-steps {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px; margin-bottom: 9px; }}
  .o-step {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 9px 11px; }}
  .o-num {{ display: inline-block; background: #FF6B00; color: #FFFFFF; font-size: 9px; font-weight: 900; padding: 2px 7px; border-radius: 2px; margin-bottom: 4px; }}
  .o-step h3 {{ font-size: 10.3px; font-weight: 800; color: #171A1F; margin-bottom: 3px; }}
  .o-step p {{ font-size: 8.4px; line-height: 1.36; color: #4A515B; }}
  .deliverables-box {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-left: 4px solid #1C2026; border-radius: 4px; padding: 9px 12px; margin-bottom: 9px; }}
  .deliverables-box h3 {{ font-size: 10.3px; font-weight: 850; color: #171A1F; margin-bottom: 5px; }}
  .deliv-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 5px 14px; font-size: 8.3px; color: #2B313A; }}
  .cad-duo-band {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 9px; }}
  .cad-mini-card {{ background: #FFFFFF; border: 1px solid #DCD7CC; border-radius: 4px; padding: 7px 9px; text-align: center; }}
  .cad-mini-card img {{ width: 100%; height: 1.52in; object-fit: contain; display: block; margin-bottom: 4px; }}
  .cad-mini-card span {{ font-size: 7.8px; font-weight: 700; color: #4A515B; }}
  .back-banner {{ background: #15181C; color: #FAF9F6; border-radius: 5px; overflow: hidden; display: grid; grid-template-columns: 3.45in 1fr; border-bottom: 4px solid #FF6B00; height: 2.80in; }}
  .back-banner img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .back-signoff {{ padding: 15px 17px; display: flex; flex-direction: column; justify-content: space-between; }}
  .back-signoff .b-corp {{ font-size: 10px; font-weight: 800; letter-spacing: 2.2px; color: #FF6B00; }}
  .back-signoff h2 {{ font-size: 17.5px; font-weight: 900; line-height: 1.15; color: #FFFFFF; }}
  .back-signoff p {{ font-size: 8.7px; line-height: 1.38; color: #CBD2DC; }}
  .back-meta {{ font-size: 7.8px; color: #8B95A3; border-top: 1px solid #2C323B; padding-top: 6px; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER ==================== -->
<section class="page cover-page">
  <div class="cover-top">
    <div class="corp-lockup">
      <div class="corp-name">SCHENK LIGHT INDUSTRY CORP</div>
      <div class="corp-pill">1-VENDOR FAMILY KIT BROCHURE &middot; Mk 5</div>
    </div>
    <h1 class="cover-title">SCHENK <span>Mk 5</span></h1>
    <p class="cover-sub">The Zero-Ghost-Part, Zero-Telespar Family Utility EV &mdash; 36 pre-punched Satin Charcoal SendCutSend parts, straight 1-U-joint steering, 4-corner trailer leaf suspension, 40&deg; electric dump bed, and a completely clear 3-side fold-out workbench.</p>
  </div>
  <div class="cover-hero-wrap">
    <img src="{data_uri('scene_01_homestead_hero.png', 'renders')}" alt="SCHENK Mk 5 on gravel homestead driveway">
    <div class="cover-caption-tag">SCHENK Mk 5 &middot; 1-Vendor Satin Charcoal Sheet-Metal Kit &middot; 48V 5 kW Electric &middot; 93 SendCutSend Parts</div>
  </div>
  <div class="cover-bottom">
    <div class="cover-stats">
      <div class="cstat"><div class="cstat-val">0 Telespar</div><div class="cstat-lbl">0 Saw Cuts on Steel &middot; 100% Bolted CNC</div></div>
      <div class="cstat"><div class="cstat-val">36 STEPs</div><div class="cstat-lbl">93 SendCutSend Parts &middot; 3 Gauges / 1 Color</div></div>
      <div class="cstat"><div class="cstat-val">1 U-Joint</div><div class="cstat-lbl">Straight 28.34" 3/4"-DD Column (0.00&deg; Yaw)</div></div>
      <div class="cstat"><div class="cstat-val">4-Whl Brakes</div><div class="cstat-lbl">Solid Front Disc Beam + Rear Drums</div></div>
      <div class="cstat"><div class="cstat-val">Clear Bench</div><div class="cstat-lbl">0 Posts/Cables &middot; 6 Under-Deck Gate Arms</div></div>
    </div>
    <div class="cover-foot">
      <span>ISSUED BY <b>SCHENK LIGHT INDUSTRY CORP</b> &middot; ARCHITECTURE EDITION Mk 5</span>
      <span>2,795 &times; 1,581 &times; 1,695 mm &middot; 186 VERIFIED PARTS &middot; 0 OVERLAPS (8 POSES + 7 SWEEPS)</span>
    </div>
  </div>
</section>

<!-- ==================== PAGE 2: THE FAMILY PITCH ==================== -->
<section class="page">
  {page_header("01 / FAMILY BUILD PITCH", "WHY SCHENK Mk 5 BUILT WITH YOUR FAMILY")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Zero Welding. Zero Steel Sawing. One Weekend-Ready Crate to Wrench Together.</h1>
      <p class="lead">Mk 5 eliminates every hard fabrication step from earlier DIY utility builds: every structural beam, suspension hanger, steering saddle, cab pillar, and dump-bed rail arrives cut, bent, and satin charcoal powder-coated by a single CNC vendor &mdash; SendCutSend.</p>
      <div class="hero-band-photo">
        <img src="{data_uri('scene_04_garage_build.png', 'renders')}" alt="Mk 5 Phase 1 Rolling Mule in bright garage">
        <div class="photo-badge">PHASE 1 GARAGE BUILD &middot; Straight 3/4"-DD Steering + Matched 4-Leaf / 12" Shock Corners</div>
      </div>
      <div class="pillars-grid">
        <div class="pillar">
          <h3>1. Zero Ghost Parts &amp; 1-Vendor Sheet Metal</h3>
          <p>All 93 steel and aluminum structural parts come from 36 verified SendCutSend STEP files (`HRP-188`, `CRS-135`, `ALU-125`). Every bolt hole aligns coaxially within `0.014 mm` across 22 bolted interfaces.</p>
        </div>
        <div class="pillar">
          <h3>2. Simplest Straight 1-U-Joint Steering</h3>
          <p>Mk 5 routes a straight `28.34"` `3/4"-DD` column (`0.00&deg;` lateral yaw) cleanly through two off-the-shelf `3/4"` 2-bolt flange bearings on `55.8&deg;` CNC saddles into a single `3/4"-DD` U-joint.</p>
        </div>
        <div class="pillar">
          <h3>3. Matched 4-Corner Leaf Suspension &amp; Discs</h3>
          <p>Front and rear share identical `25-1/4"` 4-leaf `1,000 lb` trailer springs (`620.0 mm` span) and `12"` shocks. A solid steel front beam axle pairs bolted twin hydraulic discs with the `48V 5 kW` rear drum e-axle.</p>
        </div>
        <div class="pillar">
          <h3>4. Clear-Deck Swing-Out Gate-Arm Workbench</h3>
          <p>Drop both white HDPE worktops and the stencil `SCHENK` tailgate horizontally onto 6 tucked under-deck `CRS-135` swing arms (`300 lb/side` verified `SF 2.39`) &mdash; with zero rear corner posts or cables in your way.</p>
        </div>
      </div>
    </div>
    <div class="cad-profile-strip">
      <img src="{data_uri('ref_side_profile.png', 'refs')}" alt="SCHENK Mk 5 Shaded CAD Side Profile">
      <div>
        <div class="dim-title">Verified Mk 5 CAD Stance &amp; Proportions</div>
        <div class="dim-grid">
          <div class="dim-cell"><div class="dim-k">Overall Bounds</div><div class="dim-v">110.0" L &times; 62.2" W &times; 66.7" H</div></div>
          <div class="dim-cell"><div class="dim-k">Wheelbase / Track</div><div class="dim-v">75.2" WB &middot; 52.0" Track</div></div>
          <div class="dim-cell"><div class="dim-k">Frame Deck / Clear.</div><div class="dim-v">19.0" Deck &middot; 15.26" Rail</div></div>
          <div class="dim-cell"><div class="dim-k">Straight Column</div><div class="dim-v">28.34" 3/4"-DD (0.00&deg; Yaw)</div></div>
          <div class="dim-cell"><div class="dim-k">Workbench / Dump</div><div class="dim-v">43.86"&times;43.86" &middot; 40&deg; Tilt</div></div>
          <div class="dim-cell"><div class="dim-k">Front Frunk Bin</div><div class="dim-v">12-Gal Waterproof Tote</div></div>
        </div>
      </div>
    </div>
  </div>
  {page_footer(2, "THE FAMILY PITCH")}
</section>

<!-- ==================== PAGE 3: IN ACTION ACROSS REAL PLACES ==================== -->
<section class="page">
  {page_header("02 / BUILT FOR REAL PLACES", "CLEAR WORKBENCH, GARDEN DUMP & TRAIL")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Unobstructed Mobile Workbench by Noon. 40&deg; Dump at 3 PM. Trail Rig at Dusk.</h1>
      <p class="lead">Every hinge line, ground clearance, and latch sits straight out of the verified 186-part SCHENK Mk 5 assembly &mdash; ready to work right out of a two-car garage.</p>
    </div>
    <div class="scene-wide">
      <div class="scene-wide-img">
        <img src="{data_uri('scene_02_backyard_workbench.png', 'renders')}" alt="SCHENK Mk 5 unobstructed 3-side workbench supported by under-deck gate arms">
      </div>
      <div class="scene-caption-bar">
        <div>
          <h3>Post-Free 3-Side Workbench Supported Underneath by 6 Steel Gate Arms</h3>
          <p>Unlatch the four corner spring catches, fold both `1/4"` white HDPE-topped side wings and the pierced `SCHENK` tailgate flat, and swing the 6 concealed `CRS-135` channel arms (`Z=620.5 mm`, clear above fenders) `90&deg;` underneath &mdash; leaving all three edges completely clear for plywood, trim, or long timber.</p>
        </div>
        <div class="scene-pill-stat"><b>300 lb / side</b><span>Gate Arms SF 2.39</span></div>
      </div>
    </div>
    <div class="scenes-pair">
      <div class="scene-card">
        <div class="scene-card-img">
          <img src="{data_uri('scene_03_garden_dump.png', 'renders')}" alt="SCHENK Mk 5 40-degree mulch dump">
        </div>
        <div class="scene-card-body">
          <h4>40&deg; Powered Linear Dump Bed</h4>
          <p>With all 6 gate arms tucked cleanly at `0&deg;` inside the bed shadow, a `12V 2,000 lb 8"` linear actuator (`7.66"` active stroke, double-shear `HRP-188` clevises) tilts the formed steel sub-frame smoothly to `40&deg;` over compost, gravel, or mulch tarps.</p>
        </div>
      </div>
      <div class="scene-card">
        <div class="scene-card-img">
          <img src="{data_uri('scene_05_dusk_trail_frunk.png', 'renders')}" alt="SCHENK Mk 5 dusk trail open 5.4-degree hood and 12-gal tote">
        </div>
        <div class="scene-card-body">
          <h4>LED Trail Rig &amp; 12-Gal Waterproof Frunk</h4>
          <p>Unhook the rubber front latches and swing the `5.4&deg;` aluminum hood `56&deg;` open to lift out the gasketed 12-gallon Husky gear tote beside the straight steering column. Twin `4"` headlights and a `20"` lightbar illuminate twilight trails.</p>
        </div>
      </div>
    </div>
  </div>
  {page_footer(3, "IN ACTION ACROSS REAL PLACES")}
</section>

<!-- ==================== PAGE 4: ENGINEERING, BRAKES & FEA ==================== -->
<section class="page">
  {page_header("03 / ENGINEERING & VERIFICATION", "4-WHEEL BRAKES, HV SAFETY & CALCULIX FEA")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Real 4-Wheel Braking, Coaxial Precision &amp; CalculiX 2.23 Structural Proof</h1>
      <p class="lead">All 186 assembly parts across 8 kinematic states plus 7 full joint sweeps (`0&deg;&ndash;90&deg;` bench arms, `0&deg;&ndash;40&deg;` dump) pass zero-interference checking, backed by 6 CalculiX A36 FEA checks.</p>
      <div class="safety-duo">
        <div class="sys-box">
          <h3>4-Wheel Dual Braking &amp; Solid Front Axle</h3>
          <ul>
            <li><b>Front Hydraulic Discs:</b> Golf-cart solid steel beam axle with kingpin clevises, ventilated rotors, dual calipers &amp; floor master cylinder (`Y=318`).</li>
            <li><b>Matched Suspension:</b> Four `25-1/4"` 4-leaf trailer springs (`620.0 mm` span) &amp; `12"` coil-over shocks (`304.5 mm`) on `HRP-188` hangers &amp; shackles.</li>
            <li><b>Rear Park &amp; Emergency:</b> Independent center handbrake lever pulling dual rear `48V 5 kW` e-axle mechanical drums + braided front AN-3 lines.</li>
          </ul>
        </div>
        <div class="sys-box">
          <h3>48V HV Safety &amp; Single-Batch Sheet Metal</h3>
          <ul>
            <li><b>HV Switchgear:</b> `48V 105Ah` LiFePO4 module safely cradled inside `286 mm` `mk5_battery_tray` with EPDM foam, main contactor, pre-charge &amp; dash E-stop.</li>
            <li><b>Simplest Column:</b> Straight `719.8 mm` `3/4"-DD` steel column through slotted `ALU-125` dash &amp; dual flange bearings on `55.8&deg;` `CRS-135` saddles.</li>
            <li><b>Coaxial Alignment:</b> All 22 inspected bolted joints align cleanly (`<= 0.014 mm` max transverse error) with zero field drilling.</li>
          </ul>
        </div>
      </div>
    </div>
    <div class="fea-grid">
      {''.join(fea_cards)}
    </div>
    <div class="disclaimer-strip">
      <b>HONEST ENGINEERING DISCLOSURE:</b> Linear-static elastic FEA (CalculiX 2.23, A36 yield `250 MPa`) confirms strong margins across `mk5_bed_rail` (`SF 2.17`), `mk5_outrigger_bracket` (`SF 2.67`), `mk5_b_pillar` (`SF 2.30`), `mk5_spring_hanger` (`SF 3.78`), and `mk5_bed_gate_arm` (`SF 2.39`). On `mk5_actuator_clevis` (`4,442 N`), `203.7 MPa` occurs at a sharp bend fixture edge (`ear/pin body ~30-50 MPa`; optional drop-in 1/4" COTS clevis available). Static FEA is not DOT/OSHA ROPS rollover certification.
    </div>
  </div>
  {page_footer(4, "ENGINEERING & FEA VERIFICATION")}
</section>

<!-- ==================== PAGE 5: BUILD CYCLE PHASE 1 ==================== -->
<section class="page">
  {page_header("04 / THE GATED BUILD CYCLE", "PHASE 1: DRIVEABLE, STOPPABLE MULE")}
  <div class="content-body">
    <div>
      <div class="gate-banner">
        <h2>PHASE 1 &middot; WEEKENDS 1&ndash;2 &middot; ZERO-TELESPAR ROLLING MULE</h2>
        <span>17 SCS STEPs (53 PCS) &nbsp;&middot;&nbsp; ZERO SAW CUTS ON STEEL &nbsp;&middot;&nbsp; GRADE-8 BOLTED</span>
      </div>
      <p class="lead">Your family bolts up, bleeds, steers, and test-drives the complete electric rolling chassis cleanly before installing the dump bed or canopy cab &mdash; locking in brakes and steering confidence early.</p>
      <div class="steps-4">
        <div class="step-tile">
          <div class="step-num">STEP 1 &middot; LADDER FRAME</div>
          <img src="{data_uri('w1_01_frame.png', 'manual')}" alt="Step 1 Mk 5 3-module frame">
          <h4>3-Module Rails + Bumper</h4>
          <p>Bolt `A1` center rails, `4× A2` end rails, `A3` splices, `7× B1` crossmembers, `4× A5` outriggers &amp; `A4` bumper.</p>
        </div>
        <div class="step-tile">
          <div class="step-num">STEP 2 &middot; REAR AXLE</div>
          <img src="{data_uri('w1_02_rear_axle.png', 'manual')}" alt="Step 2 Mk 5 rear e-axle and leaves">
          <h4>5 kW E-Axle &amp; 12" Shocks</h4>
          <p>Hang `25-1/4"` 4-leaf springs (`A8`/`A9`), U-bolt `5 kW` e-axle, mount `A10` towers &amp; `12"` shocks + drum cables.</p>
        </div>
        <div class="step-tile">
          <div class="step-num">STEP 3 &middot; FRONT BEAM</div>
          <img src="{data_uri('w1_03_front_clip.png', 'manual')}" alt="Step 3 Mk 5 solid front disc beam axle">
          <h4>Solid Beam &amp; Discs</h4>
          <p>Bolt matching front leaves &amp; `12"` shocks, U-bolt solid beam axle + front disc brakes, rack &amp; `B4` pedal tray.</p>
        </div>
        <div class="step-tile">
          <div class="step-num">STEP 4 &middot; STRAIGHT STEER</div>
          <img src="{data_uri('w1_04_power_drive_mule.png', 'manual')}" alt="Step 4 Mk 5 straight column and 105Ah pack">
          <h4>1-U-Joint &amp; 105Ah Mule</h4>
          <p>Bolt `B11` nose + `B2` cowl + `C1` dash, seat `28.34"` `3/4"-DD` column via `B3` saddles, drop `105Ah` pack &amp; seats.</p>
        </div>
      </div>
    </div>
    <div class="tools-strip">
      <div class="tool-pill"><b>Standard Home Sockets</b><span>Grade-8 `3/8"`, `9/16"` &amp; `1/4"` flanged/nyloc hardware torqued evenly with basic hand wrenches.</span></div>
      <div class="tool-pill"><b>Coaxial Sheet-Metal Jigs</b><span>SendCutSend laser patterns square ladder bays, `55.8&deg;` steering saddles &amp; axle hangers automatically.</span></div>
      <div class="tool-pill"><b>Zero Steel Sawing</b><span>Only simple `3/4"` marine plywood rips (`4'×8'` sheet) for floor, frunk tray, and bed deck later.</span></div>
    </div>
    <div class="milestone-split">
      <img src="{data_uri('w1_milestone_mule.png', 'manual')}" alt="Phase 1 Mk 5 Rolling Mule Shaded CAD">
      <div>
        <div class="dim-title">Gate 1 Family Shakedown Checklist</div>
        <ul class="check-list">
          <li><b>[ &checkmark; ] Chassis Torque:</b> All `32×` `3/8"-16` Grade-8 splice bolts torqued to `35 ft-lb` across `A3` sleeves.</li>
          <li><b>[ &checkmark; ] 1-U-Joint Steering:</b> Confirm smooth `±20&deg;` wheel lock-to-lock with zero bind along straight `0.00&deg;` column.</li>
          <li><b>[ &checkmark; ] 4-Wheel Braking:</b> Firm hydraulic front disc bite + rear drum handbrake holding cleanly on grade.</li>
          <li><b>[ &checkmark; ] HV Safety Lockout:</b> Key ON &rarr; pre-charge &rarr; main contactor pull-in; dash E-stop drops HV immediately.</li>
        </ul>
      </div>
    </div>
  </div>
  {page_footer(5, "BUILD CYCLE — PHASE 1 MULE")}
</section>

<!-- ==================== PAGE 6: BUILD CYCLE PHASE 2A & 2B ==================== -->
<section class="page">
  {page_header("05 / THE GATED BUILD CYCLE", "PHASE 2A GATE-ARM BED & PHASE 2B CAB")}
  <div class="content-body">
    <div class="phase2-half">
      <div class="phase2-head">
        <h3>PHASE 2A &middot; WEEKEND 3 &middot; ALL-SENDCUTSEND GATE-ARM WORKBENCH DUMP BED</h3>
        <span>9 SCS STEPs (26 PCS) &nbsp;&middot;&nbsp; ZERO TELESPAR &nbsp;&middot;&nbsp; ZERO REAR POSTS</span>
      </div>
      <div class="phase2-row">
        <div class="p2-card">
          <img src="{data_uri('w2_01_bed_stack.png', 'manual')}" alt="Mk 5 formed HRP-188 rails and CRS-135 crossmembers">
          <b>1. Formed Tilt Bed Frame</b>
          <span>Bolt `2× A12` `76 mm` rails, `4× B12` crossmembers, `A11` dump hinges &amp; `8"` actuator cleanly.</span>
        </div>
        <div class="p2-card">
          <img src="{data_uri('w2_03_workbench_open.png', 'manual')}" alt="Mk 5 open 3-side workbench supported from underneath">
          <b>2. 6× Under-Deck Gate Arms</b>
          <span>Mount `6× B13` pivots &amp; `6× B14` swing arms (`Z=620.5`), bolt HDPE worktops &amp; `2"` hinges.</span>
        </div>
        <div class="p2-card">
          <img src="{data_uri('w2_04_dump_live.png', 'manual')}" alt="Mk 5 40-degree live electric dump pose">
          <b>3. Test 40&deg; Live Dump</b>
          <span>Stow `6` arms flat (`0&deg;`), unlatch rear spring catches, flip rocker for `40&deg;` dump cycle.</span>
        </div>
        <div class="p2-card">
          <img src="{data_uri('w2_milestone_bed.png', 'manual')}" alt="Mk 5 Phase 2A clear-deck workbench milestone">
          <b>4. Unobstructed Bench</b>
          <span>Wide-open `3`-sided flat table with `300 lb/side` FEA rating and zero corner posts.</span>
        </div>
      </div>
      <div class="p2-takeaway"><b>Zero Corner Posts or Cables:</b> Concealed `CRS-135` channel arms swing `90&deg;` outward beneath the open leaves &mdash; giving full perimeter access for long sheets and lumber.</div>
    </div>

    <div class="phase2-half" style="margin-bottom:0;">
      <div class="phase2-head">
        <h3>PHASE 2B &middot; WEEKENDS 4&ndash;5 &middot; SHEET-METAL CAB, GRILLE &amp; 12-GAL FRUNK</h3>
        <span>10 SCS STEPs (14 PCS) &nbsp;&middot;&nbsp; COAXIAL OUTRIGGER POCKETS &nbsp;&middot;&nbsp; 5.4&deg; HOOD</span>
      </div>
      <div class="phase2-row">
        <div class="p2-card">
          <img src="{data_uri('w3_01_sheetmetal_cab.png', 'manual')}" alt="Mk 5 bolted cab portal and roof">
          <b>1. 1-Pc Cab &amp; Harness Bar</b>
          <span>Bolt `B8` sills, `B9` 1-pc `10&deg;` A-pillars, `A6` B-pillars, `A7` harness bar, `C5`/`C6` &amp; `C7` roof.</span>
        </div>
        <div class="p2-card">
          <img src="{data_uri('w3_02_hood_cheeks_winch.png', 'manual')}" alt="Mk 5 open 5.4-degree hood over 12-gal tote">
          <b>2. Grille, Hood &amp; 12-Gal Tote</b>
          <span>Bolt `C9` louvered SCHENK grille w/ LEDs, nest `12-gal` tote (`Y=-45`), hinge `C8` 5.4&deg; hood.</span>
        </div>
        <div class="p2-card">
          <img src="{data_uri('cover_hero.png', 'manual')}" alt="Finished SCHENK Mk 5 3/4 Front CAD">
          <b>3. Half Shield &amp; Arch Flares</b>
          <span>Clamp COTS half-windshield onto `B9`, bolt `20"` LED roof lightbar &amp; `4×` black fender flares.</span>
        </div>
        <div class="p2-card">
          <img src="{data_uri('w3_milestone_complete.png', 'manual')}" alt="Finished SCHENK Mk 5 3/4 Rear Workbench CAD">
          <b>4. Mk 5 Family Delivery</b>
          <span>Torque check all `93` SendCutSend pieces &mdash; keys turn over to the family!</span>
        </div>
      </div>
      <div class="p2-takeaway"><b>Single Satin Charcoal Batch:</b> From main chassis frame to canopy roof and stencil tailgate, all 36 designs share one durable powder-coat finish.</div>
    </div>
  </div>
  {page_footer(6, "BUILD CYCLE — PHASE 2A BED & PHASE 2B CAB")}
</section>

<!-- ==================== PAGE 7: SENDCUTSEND CATALOG (1 OF 3) ==================== -->
<section class="page">
  {page_header("06 / SENDCUTSEND CNC CATALOG", "36 CUSTOM STEPs (1 OF 3): GROUP A · HRP-188 STEEL")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Custom CNC Catalog (1 of 3): Group A Structural Steel (`HRP-188`)</h1>
      <p class="lead">Consolidated into <b>3 gauges</b> and <b>1 Satin Charcoal finish</b> across <b>36 STEP files (93 total parts)</b>. Every unfolded blank fits `<= 43.94" × 27.84"` (within SendCutSend's `44.0" × 30.0"` bend envelope) with `36 / 36` DFM pass.</p>
      <div class="scs-summary-banner">
        <div class="scs-stat"><b>36 STEPs / 93 Pcs</b><span>Zero Ghost Parts · 0 Telespar</span></div>
        <div class="scs-stat"><b>&le; 43.94" &times; 27.84"</b><span>All 36 Blanks Fit 44"&times;30" Box</span></div>
        <div class="scs-stat"><b>3 Clean Gauges</b><span>HRP-188 · CRS-135 · ALU-125</span></div>
        <div class="scs-stat"><b>1 Single Finish</b><span>Satin Charcoal Powder Coat</span></div>
      </div>
      <div class="group-head gh-a">
        <span>UPLOAD GROUP A &middot; HRP-188 (0.188" / 3/16" A36 STRUCTURAL STEEL &middot; SATIN CHARCOAL)</span>
        <span>13 STEPs &nbsp;&middot;&nbsp; 44 PIECES TOTAL</span>
      </div>
      <div class="catalog-grid-5">
        {group_a_cards}
        <div class="part-card callout-card" style="grid-column: span 2;">
          <b>GROUP A &middot; 44 STRUCTURAL PCS</b>
          <span>Upload all 13 Group A STEPs in <b>Millimeters (MM)</b> under `0.188" HRPO / A36 Steel` with `Satin Charcoal` powder coat. Covers all 3-module frame rails, 8-bolt splices, outriggers, B-pillars, harness bar, 4-corner spring/shock hardware, dump hinges &amp; formed bed tilt rails.</span>
        </div>
      </div>
    </div>
  </div>
  {page_footer(7, "CUSTOM SENDCUTSEND PARTS — GROUP A (HRP-188)")}
</section>

<!-- ==================== PAGE 8: SENDCUTSEND CATALOG (2 OF 3) ==================== -->
<section class="page">
  {page_header("07 / SENDCUTSEND CNC CATALOG", "36 CUSTOM STEPs (2 OF 3): GROUP B · CRS-135 STEEL")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Custom CNC Catalog (2 of 3): Group B Formed Steel (`CRS-135`)</h1>
      <p class="lead">Fourteen `0.135"` (`10 ga`) formed steel channels, steering saddles, battery &amp; electronics trays, cab pillars, and the all-new **under-deck workbench gate-arm mechanism** (`B13` pivots &amp; `B14` arms).</p>
      <div class="group-head gh-b">
        <span>UPLOAD GROUP B &middot; CRS-135 (0.135" / 10 GA COLD-ROLLED STEEL &middot; SATIN CHARCOAL)</span>
        <span>14 STEPs &nbsp;&middot;&nbsp; 39 PIECES TOTAL</span>
      </div>
      <div class="catalog-grid-5">
        {group_b_cards}
        <div class="part-card callout-card">
          <b>0% TELESPAR BED</b>
          <span>`B12`, `B13` &amp; `B14` replace 5 sticks of square tube + corner cables — zero saw cuts and clear workbench edges.</span>
        </div>
      </div>
    </div>
    <div class="dfm-note-box">
      <b>BATCH CONSOLIDATION BONUS:</b> Notice identical multi-part quantities across corners (`7× B1 crossmembers`, `4× B12 bed crossmembers`, `6× B13 gate pivots`, `6× B14 swing-out gate arms`, `8× A8 spring hangers`, `8× A9 shackle straps`, `4× A10 shock towers`) earn strong SendCutSend unit-price tier discounts automatically.
    </div>
  </div>
  {page_footer(8, "CUSTOM SENDCUTSEND PARTS — GROUP B (CRS-135)")}
</section>

<!-- ==================== PAGE 9: SENDCUTSEND CATALOG (3 OF 3) ==================== -->
<section class="page">
  {page_header("08 / SENDCUTSEND CNC CATALOG", "36 CUSTOM STEPs (3 OF 3): GROUP C · ALU-125 ALUMINUM")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Custom CNC Catalog (3 of 3): Group C 5052 Aluminum (`ALU-125`)</h1>
      <p class="lead">Nine crisp `0.125"` `5052-H32` aluminum body panels, workbench leaves, closed-corner stencil tailgate, canopy roof, and `5.4&deg;` sloped frunk hood &mdash; shaving weight up high while bolting dead flush.</p>
      <div class="group-head gh-c">
        <span>UPLOAD GROUP C &middot; ALU-125 (0.125" / 1/8" 5052-H32 ALUMINUM &middot; SATIN CHARCOAL)</span>
        <span>9 STEPs &nbsp;&middot;&nbsp; 10 PIECES TOTAL</span>
      </div>
      <div class="catalog-grid-3">
        {group_c_cards}
      </div>
    </div>
    <div class="dfm-note-box">
      <b>COMPLETE 36-STEP ORDER CHECK (`93` TOTAL PCS):</b> Group A (`44` pcs) + Group B (`39` pcs) + Group C (`10` pcs) = <b>93 custom SendCutSend pieces</b> in `1` Satin Charcoal finish (`<= 43.94" × 27.84"` max blank, `36/36` `cad step dfm --process sheet` PASS). Every hinge hole along `C3` side walls and `C4` tailgate matches `2.00"` (`50.8 mm`) standard stainless piano hinges.
    </div>
  </div>
  {page_footer(9, "CUSTOM SENDCUTSEND PARTS — GROUP C (ALU-125)")}
</section>

<!-- ==================== PAGE 10: VENDOR ROADMAP & SPECIFICATIONS ==================== -->
<section class="page">
  {page_header("09 / 4-VENDOR SOURCING & SPECS", "RECONCILED MK 5 BOM & TECH SPECS")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">Zero-Ghost-Part 4-Vendor Architecture &amp; Technical Specifications</h1>
      <p class="lead">Mk 5 replaces Mk 4's separate Telespar steel vendor completely &mdash; organizing every single physical component on the vehicle into four clean purchasing channels reconciled directly to CAD.</p>
      <div class="price-cards">
        <div class="p-card accent">
          <div class="p-tag">Vendor 1 &middot; SendCutSend</div>
          <div class="p-amt">36 STEPs / 93 Pcs</div>
          <div class="p-sub">All primary chassis, cab, bed &amp; gate-arm sheet metal (`HRP-188`, `CRS-135`, `ALU-125`), Satin Charcoal bent &amp; coated.</div>
        </div>
        <div class="p-card">
          <div class="p-tag">Vendors 2 &amp; 3 &middot; Drive &amp; Hardware</div>
          <div class="p-amt">100% COTS</div>
          <div class="p-sub">Golf-cart 5 kW e-axle, 105Ah pack, solid disc beam axle, straight 3/4"-DD column, 25-1/4" leaves, 12" shocks &amp; Grade-8 pack.</div>
        </div>
        <div class="p-card">
          <div class="p-tag">Vendor 4 &middot; Home / Plastics</div>
          <div class="p-amt">4 Simple Items</div>
          <div class="p-sub">1 sheet 3/4" marine ply (`bed/frunk/floor`), 1 sheet 1/4" white HDPE (`workbench`), 12-gal Husky tote, flares &amp; trim.</div>
        </div>
      </div>

      <table class="spec-tbl">
        <thead>
          <tr><th>Vendor Channel</th><th>Scope</th><th>Exact Reconciled Contents (CAD-to-BOM 1:1)</th></tr>
        </thead>
        <tbody>
          <tr><td><b>1. SendCutSend</b></td><td>`STEP/scs_mk5/`</td><td>`36` STEPs (`93` pcs): `13` HRP-188 (`44` pcs) + `14` CRS-135 (`39` pcs) + `9` ALU-125 (`10` pcs), Satin Charcoal, `0` DFM errors.</td></tr>
          <tr><td><b>2. EV Drive &amp; Axles</b></td><td>Running Gear</td><td>`48V 5 kW` diff e-axle w/ drums, `48V 105Ah` LiFePO4, solid golf-cart front beam axle w/ discs, rack &amp; pinion, `4× 25-1/4"` leaves, `4× 12"` shocks, `22×10-10` wheels, E-stop &amp; LEDs.</td></tr>
          <tr><td><b>3. Steering &amp; Bolts</b></td><td>McMaster / Speedway</td><td>`30"` `3/4"-DD` shaft (`28.34"` installed), `2× 3/4"` flange bearings, `1× 3/4"-DD` U-joint, `13"` wheel, `12V 2,000 lb 8"` actuator, `4×` corner draw latches, `6×` SS gate pivot bolts, Grade-8 bolt kit (`~195 pcs`).</td></tr>
          <tr><td><b>4. Local Plywood/Plastics</b></td><td>Home Improvement</td><td>`4'×8'` `3/4"` marine AB ply (deck + shelf + floor), `4'×4'` `1/4"` white HDPE (`2× 42.2"×11.6"`), `12-gal` Husky waterproof tote, hood latches, `4×` fender flares.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="specs-cols">
      <div class="spec-box">
        <h4>Drivetrain, Steering &amp; Braking</h4>
        <div class="spec-kv"><span>Motor / Battery</span><b>48V 5 kW Diff E-Axle &middot; 105Ah LiFePO4</b></div>
        <div class="spec-kv"><span>Steering System</span><b>Straight 719.8 mm 3/4"-DD Col &middot; 1 U-Joint (0.00&deg; Yaw)</b></div>
        <div class="spec-kv"><span>Steering Mounts</span><b>2&times; 3/4" 2-Bolt Flange Bearings on 55.8&deg; Saddles</b></div>
        <div class="spec-kv"><span>Front Axle &amp; Brakes</span><b>Solid Beam Axle w/ Twin Hydraulic Discs + AN-3</b></div>
        <div class="spec-kv"><span>Rear Brakes</span><b>Dual E-Axle Drums + Center Ratcheting Handbrake</b></div>
        <div class="spec-kv"><span>4-Corner Suspension</span><b>4&times; 25-1/4" 4-Leaf (620 mm) + 4&times; 12" (304.5 mm) Shocks</b></div>
      </div>
      <div class="spec-box">
        <h4>Chassis, Dump Bed &amp; Dimensions</h4>
        <div class="spec-kv"><span>Overall Bounds</span><b>2,795 &times; 1,581 &times; 1,695 mm (110.0"&times;62.2"&times;66.7")</b></div>
        <div class="spec-kv"><span>Wheelbase / Track</span><b>1,910.0 mm (75.2") &middot; 1,320.8 mm (52.0")</b></div>
        <div class="spec-kv"><span>Bed Deck &amp; Tilt</span><b>1,114&times;1,114 mm (43.86") &middot; 40&deg; (7.66" Act Stroke)</b></div>
        <div class="spec-kv"><span>Workbench Mode</span><b>6 Under-Deck CRS-135 Gate Arms &middot; 0 Corner Posts</b></div>
        <div class="spec-kv"><span>Frunk Cargo</span><b>12-Gal Waterproof Husky Tote under 5.4&deg; Hood</b></div>
        <div class="spec-kv"><span>Coaxial &amp; Interference</span><b>22/22 Coaxial (&le;0.014 mm) &middot; 0 Overlaps (8 Poses)</b></div>
      </div>
    </div>
  </div>
  {page_footer(10, "4-VENDOR SOURCING & TECHNICAL SPECIFICATIONS")}
</section>

<!-- ==================== PAGE 11: HOW TO ORDER & BACK COVER ==================== -->
<section class="page">
  {page_header("10 / ORDER & START BUILDING", "YOUR MK 5 FAMILY ORDERING ROADMAP")}
  <div class="content-body">
    <div>
      <h1 class="page-h1">How Your Family Orders, Bolts Up &amp; Drives SCHENK Mk 5</h1>
      <p class="lead">Every file, fastener size, hinge pitch, and assembly sequence is reconciled cleanly between CAD, FEA, BOM, Order List, and the 20-page illustrated Assembly Manual.</p>

      <div class="order-steps">
        <div class="o-step">
          <div class="o-num">STEP 01</div>
          <h3>Upload the 36-STEP SendCutSend Bundle</h3>
          <p>Drop Group A (`HRP-188`), Group B (`CRS-135`), and Group C (`ALU-125`) from `STEP/scs_mk5/` in <b>Millimeters (MM)</b> and finish `Satin Charcoal` &mdash; zero `Telespar` sticks or tube saws required.</p>
        </div>
        <div class="o-step">
          <div class="o-num">STEP 02</div>
          <h3>Order Powertrain, Axles &amp; Straight Column</h3>
          <p>Order the 48V 5 kW e-axle, 105Ah pack, solid front disc beam axle, 4 identical `25-1/4"` leaf springs + `12"` shocks, single `30"` `3/4"-DD` column + 2 flange bearings + 1 U-joint, and Grade-8 bolt kit.</p>
        </div>
        <div class="o-step">
          <div class="o-num">STEP 03</div>
          <h3>Build &amp; Test-Drive Phase 1 Mule</h3>
          <p>Bolt the 3-module ladder frame, hang all 4 corners symmetrically, bleed the hydraulic front discs, wire the 200A contactor &amp; E-stop, and enjoy your quiet first family test drive.</p>
        </div>
        <div class="o-step">
          <div class="o-num">STEP 04</div>
          <h3>Add Gate-Arm Dump Bed &amp; Sheet-Metal Cab</h3>
          <p>Assemble the formed `HRP-188` bed with `6` under-deck gate arms (`0` posts), fit the 40&deg; actuator, bolt the 1-piece cab cage, aluminum canopy roof, `12-gal` frunk tote &amp; `5.4&deg;` hood.</p>
        </div>
      </div>

      <div class="deliverables-box">
        <h3>Included in the SCHENK Mk 5 Complete Digital Release</h3>
        <div class="deliv-grid">
          <div><b>&checkmark; 36 Production STEP Files (`STEP/scs_mk5/`):</b> `36/36` DFM pass (`<= 43.94"&times;27.84"`).</div>
          <div><b>&checkmark; 20-Page Assembly Manual PDF:</b> Visual IKEA-style gated build guide.</div>
          <div><b>&checkmark; Reconciled BOM &amp; Order List (`BOM.md` / `ORDER_LIST.md`):</b> Exact quantities &amp; COTS links.</div>
          <div><b>&checkmark; 186-Part 3D CAD + CalculiX 2.23 FEA:</b> `0` overlaps across 8 poses &amp; 7 joint sweeps.</div>
        </div>
      </div>
      <div class="cad-duo-band">
        <div class="cad-mini-card">
          <img src="{data_uri('ref_front_elevation.png', 'refs')}" alt="Mk 5 CAD Front Elevation">
          <span>CAD Front Stance &middot; Solid Beam Axle, Louvered Grille &amp; 5.4&deg; Hood</span>
        </div>
        <div class="cad-mini-card">
          <img src="{data_uri('ref_dump_shaded.png', 'refs')}" alt="Mk 5 CAD 40-Degree Dump Elevation">
          <span>CAD Kinematics &middot; 40&deg; Dump Clearance &amp; Stowed Gate Arms</span>
        </div>
      </div>
    </div>

    <div class="back-banner">
      <img src="{data_uri('scene_05_dusk_trail_frunk.png', 'renders')}" alt="SCHENK Mk 5 Family Utility EV on Dusk Trail">
      <div class="back-signoff">
        <div>
          <div class="b-corp">SCHENK LIGHT INDUSTRY CORP</div>
          <h2>1 CNC Bundle. Straight Column.<br>Zero Posts in Your Way.</h2>
        </div>
        <p>Start with 36 precision sheet-metal files. Finish with a family-built electric utility truck that dumps mulch at 40&deg;, opens into an unobstructed 3-side workbench, and runs quiet trails for a decade.</p>
        <div class="back-meta">SCHENK LIGHT INDUSTRY CORP &nbsp;&middot;&nbsp; MODEL: SCHENK Mk 5 &nbsp;&middot;&nbsp; 48V 5 kW &middot; 0 TELESPAR</div>
      </div>
    </div>
  </div>
  {page_footer(11, "HOW TO ORDER — SCHENK LIGHT INDUSTRY CORP")}
</section>

</body>
</html>
"""
    html = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html)
    html = html.replace("`", "")
    HTML_OUT.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            CHROME,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF_OUT}",
            "--print-to-pdf-no-header",
            HTML_OUT.resolve().as_uri(),
        ],
        check=True,
    )
    print(f"Generated {HTML_OUT} ({HTML_OUT.stat().st_size // 1024} KB)")
    print(f"Generated {PDF_OUT} ({PDF_OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_html()
