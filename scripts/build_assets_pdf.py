#!/usr/bin/env python3
"""
Printable Workshop Wall Chart PDF Generator for MAZELU Heat Exchange (reportlab).
Generates 3 workshop-ready vector PDFs under downloads/pdf/:
  1. mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf (A3 Landscape, 2 pages)
  2. mazelu-ahu-no-drawing-5step-survey-form-a4.pdf (A4 Portrait, 2 pages)
  3. mazelu-5materials-6processes-selection-wall-chart-a3.pdf (A3 Landscape, 2 pages)

Uses strictly WinAnsi-safe ASCII engineering notation (deg C, Dia., <=, >=, +/-, H2SO4, H2O, SO3, x)
so pypdf.PdfReader extracts crisp text with zero glyph boxes or replacement characters.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, A4, landscape
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
FLANGE_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
MAT_JSON = ROOT / "data" / "finned_tube_6_processes_and_5_materials.json"
OUT_DIR = ROOT / "downloads" / "pdf"

BRAND = "MAZELU Heat Exchange"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WORKSHOP = "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)"
SCOPE_LINE = "Scope: Atmospheric / < 0.1 MPa service | EU PED Art. 4(3) SEP (no CE mark) | 2D Approval Drawing before fabrication"

DARK_NAVY = colors.HexColor("#0B253A")
BRAND_BLUE = colors.HexColor("#0C4A6E")
LIGHT_BLUE = colors.HexColor("#F0F9FF")
BORDER_GRAY = colors.HexColor("#CBD5E1")
ROW_ALT = colors.HexColor("#F8FAFC")
WARN_BG = colors.HexColor("#FFFBEB")
WARN_RED = colors.HexColor("#DC2626")
TEAL = colors.HexColor("#0F766E")
AMBER = colors.HexColor("#B45309")
INK = colors.HexColor("#0F172A")
MUTED = colors.HexColor("#475569")


def to_winansi_ascii(text: str) -> str:
    repls = {
        "°": " deg ",
        "Ø": "Dia.",
        "≤": "<=",
        "≥": ">=",
        "×": "x",
        "—": "-",
        "–": "-",
        "−": "-",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "㎡": "m2",
        "²": "2",
        "₀": "0",
        "₁": "1",
        "₂": "2",
        "₃": "3",
        "₄": "4",
        "·": "|",
    }
    out = text
    for k, v in repls.items():
        out = out.replace(k, v)
    return out.encode("ascii", "replace").decode("ascii")


def draw_header_bar(c: canvas.Canvas, width: float, height: float, title: str, subtitle: str) -> None:
    c.setFillColor(DARK_NAVY)
    c.rect(0, height - 48, width, 48, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(24, height - 22, to_winansi_ascii(title))
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor("#BAE6FD"))
    c.drawString(24, height - 38, to_winansi_ascii(subtitle))
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawRightString(width - 24, height - 22, f"{BRAND} | Wuxi Hudai Workshop")
    c.setFont("Helvetica", 8.0)
    c.drawRightString(width - 24, height - 38, f"{EMAIL} | {PHONE}")


def draw_footer_bar(c: canvas.Canvas, width: float, page_num: int, total_pages: int) -> None:
    c.setStrokeColor(BORDER_GRAY)
    c.setLineWidth(0.7)
    c.line(24, 34, width - 24, 34)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7.3)
    c.drawString(24, 22, to_winansi_ascii(f"{BRAND} | {WORKSHOP} | {EMAIL} | {PHONE}"))
    c.drawString(24, 12, to_winansi_ascii(SCOPE_LINE))
    c.setFont("Helvetica-Bold", 8.0)
    c.drawRightString(width - 24, 18, f"Page {page_num} / {total_pages} | 2026-12-22")


def draw_concentric_flange_diagram(
    c: canvas.Canvas,
    cx: float,
    cy: float,
    radius_px: float,
    dn_mm: int,
    rows_by_std: Dict[str, Dict[str, Any]],
    title: str,
) -> None:
    max_od = max(float(r["od_mm"]) for r in rows_by_std.values())
    scale = (radius_px * 2.0) / max_od

    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 9.0)
    c.drawCentredString(cx, cy + radius_px + 14, to_winansi_ascii(title))

    # Crosshairs
    c.setStrokeColor(BORDER_GRAY)
    c.setDash(4, 3)
    c.setLineWidth(0.6)
    c.line(cx - radius_px - 10, cy, cx + radius_px + 10, cy)
    c.line(cx, cy - radius_px - 10, cx, cy + radius_px + 10)
    c.setDash()

    # Bore
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(MUTED)
    c.setLineWidth(1.0)
    c.circle(cx, cy, (dn_mm / 2.0) * scale, stroke=1, fill=1)

    std_styles = [
        ("EN 1092-1", BRAND_BLUE, 1.3, []),
        ("GOST 33259-2015", WARN_RED, 1.2, [4, 2]),
        ("ANSI/ASME B16.5", AMBER, 1.1, [6, 3]),
        ("JIS B2220", TEAL, 1.0, [2, 2]),
    ]
    for std, col, lw, dash in std_styles:
        r = rows_by_std[std]
        r_od = (float(r["od_mm"]) / 2.0) * scale
        r_pcd = (float(r["pcd_mm"]) / 2.0) * scale
        r_hole = (float(r["bolt_hole_mm"]) / 2.0) * scale
        n = int(r["bolt_count"])

        c.setStrokeColor(col)
        c.setLineWidth(lw)
        if dash:
            c.setDash(*dash)
        else:
            c.setDash()
        c.circle(cx, cy, r_od, stroke=1, fill=0)
        c.setLineWidth(0.6)
        c.setDash(3, 2)
        c.circle(cx, cy, r_pcd, stroke=1, fill=0)
        c.setDash()

        c.setLineWidth(0.9)
        for i in range(n):
            theta = (2.0 * math.pi * i / n) + (math.pi / n)
            bx = cx + r_pcd * math.cos(theta)
            by = cy + r_pcd * math.sin(theta)
            c.circle(bx, by, r_hole, stroke=1, fill=0)

    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 8.0)
    c.drawCentredString(cx, cy - 3, f"DN{dn_mm}")


# ---------------------------------------------------------------------------
# PDF 1: A3 Landscape 5-Standard Flange Wall Chart
# ---------------------------------------------------------------------------


def build_pdf_flange_chart(flange_rows: List[Dict[str, Any]], out_path: Path) -> None:
    w, h = landscape(A3)  # 1190.55 x 841.89 pt
    c = canvas.Canvas(str(out_path), pagesize=(w, h))
    c.setTitle("DN25-DN300 Five-Standard Flange Engineering Wall Chart - MAZELU Heat Exchange")
    c.setAuthor(BRAND)

    grouped: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for row in flange_rows:
        grouped.setdefault(int(row["dn_mm"]), {})[str(row["standard"])] = row

    def draw_flange_table(rows_subset: List[Dict[str, Any]], start_x: float, start_y: float, col_widths: List[float]) -> float:
        headers = ["DN", "NPS / A", "Standard", "Class", "OD (mm)", "PCD (mm)", "Bolts (N)", "Hole Dia.", "Region / Field Trap Note"]
        row_h = 17.5
        # Header
        c.setFillColor(BRAND_BLUE)
        c.rect(start_x, start_y - row_h, sum(col_widths), row_h, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 7.8)
        cur_x = start_x
        for hdr, cw in zip(headers, col_widths):
            c.drawString(cur_x + 4, start_y - 12, hdr)
            cur_x += cw

        y = start_y - row_h
        for idx, r in enumerate(rows_subset):
            y -= row_h
            bg = ROW_ALT if idx % 2 == 1 else colors.white
            c.setFillColor(bg)
            c.setStrokeColor(BORDER_GRAY)
            c.setLineWidth(0.4)
            c.rect(start_x, y, sum(col_widths), row_h, stroke=1, fill=1)

            vals = [
                str(r["dn"]),
                to_winansi_ascii(str(r["nps_inch"])),
                to_winansi_ascii(str(r["standard"])),
                to_winansi_ascii(str(r["pressure_class"])),
                f"{float(r['od_mm']):g}",
                f"{float(r['pcd_mm']):g}",
                str(int(r["bolt_count"])),
                f"{float(r['bolt_hole_mm']):g} mm",
                to_winansi_ascii(f"{r['region']} | {r['notes']}")[:76],
            ]
            c.setFillColor(INK)
            c.setFont("Helvetica", 7.2)
            cur_x = start_x
            for v_i, (val, cw) in enumerate(zip(vals, col_widths)):
                if v_i in (0, 4, 5):
                    c.setFont("Helvetica-Bold", 7.3)
                else:
                    c.setFont("Helvetica", 7.1)
                c.drawString(cur_x + 4, y + 5, val)
                cur_x += cw
        return y

    # Page 1: DN25-DN100 (30 rows) + Diagrams + Key Field Traps
    draw_header_bar(
        c, w, h,
        "DN25-DN300 (1 in - 12 in) Five-Standard Heat Exchanger Flange Wall Chart (Part 1/2: DN25-DN100)",
        "HG/T 20592-2009 PN16 | EN 1092-1 PN16 | ANSI/ASME B16.5 Cl.150 | JIS B2220 10K | GOST 33259-2015 PN16 Row 1",
    )
    col_w = [42, 52, 108, 72, 50, 52, 48, 52, 404]  # sum = 880 pt
    first_30 = [r for r in flange_rows if int(r["dn_mm"]) <= 100]
    draw_flange_table(first_30, 24, h - 72, col_w)

    # Right sidebar diagrams on Page 1
    sb_x = 924
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(BORDER_GRAY)
    c.roundRect(sb_x, 54, w - sb_x - 24, h - 126, 6, stroke=1, fill=1)
    draw_concentric_flange_diagram(c, sb_x + 121, h - 185, 76, 100, grouped[100], "DN100 Overlay: GOST 215 vs EN 220 mm")
    draw_concentric_flange_diagram(c, sb_x + 121, h - 415, 76, 150, grouped[150], "DN150 Trap: ANSI 241.3 vs EN 240 mm")

    # Legend & Trap Summary Box
    c.setFillColor(WARN_BG)
    c.setStrokeColor(AMBER)
    c.roundRect(sb_x + 10, 68, w - sb_x - 44, 155, 5, stroke=1, fill=1)
    c.setFillColor(AMBER)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(sb_x + 18, 206, "CRITICAL 5-STANDARD TRAP ALERTS:")
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.4)
    alerts = [
        "1. GOST -5 mm OD (DN32-DN200): GOST Row 1 OD is",
        "   5 mm smaller than EN/HG on the same PCD.",
        "2. DN65 4-vs-8 Hole: Legacy DIN/HG/GOST use 4 bolts;",
        "   modern EN 1092-1 PN16 uses 8 bolts on 145 PCD.",
        "3. DN80 & DN200: ANSI Class 150 uses 4 & 8 bolts",
        "   vs 8 & 12 bolts on metric standards.",
        "4. DN150: ANSI 241.3 mm PCD binds on 240 mm metric.",
        "5. DN250/300: Verify PN16 (355/410) vs PN10 (350/400).",
    ]
    ay = 192
    for line in alerts:
        c.drawString(sb_x + 18, ay, line)
        ay -= 13.5

    draw_footer_bar(c, w, 1, 2)
    c.showPage()

    # Page 2: DN125-DN300 (30 rows) + Bolt/Wrench/Gasket Reference
    draw_header_bar(
        c, w, h,
        "DN25-DN300 (1 in - 12 in) Five-Standard Heat Exchanger Flange Wall Chart (Part 2/2: DN125-DN300)",
        "Bolt Thread (Metric vs UNC), Hex Wrench Across-Flats & IBC Gasket Selection Reference",
    )
    second_30 = [r for r in flange_rows if int(r["dn_mm"]) >= 125]
    bottom_y = draw_flange_table(second_30, 24, h - 72, col_w)

    # Right sidebar on Page 2: Quick Bolt/Wrench/Gasket Reference + CAD Download Links
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(BORDER_GRAY)
    c.roundRect(sb_x, 54, w - sb_x - 24, h - 126, 6, stroke=1, fill=1)
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 9.0)
    c.drawString(sb_x + 12, h - 88, "Fastener & Gasket Quick Guide")
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.6)
    fastener_lines = [
        "DN25: M12 (18/19 mm) | ANSI 1/2-13 UNC | JIS M16",
        "DN32-DN65: M16 (24 mm) | ANSI 1/2 or 5/8 UNC",
        "DN80-DN100: M16 (24 mm) | ANSI 5/8-11 UNC (27 mm)",
        "DN125: M16 (24 mm) | JIS M20 (30 mm) | ANSI 3/4 UNC",
        "DN150-DN200: M20 (30 mm) | ANSI 3/4-10 UNC",
        "DN250-DN300: M24 (36 mm) | JIS M22 | ANSI 7/8 UNC",
        "",
        "3-Photo Verification for Custom Coils:",
        "- Full flange face with tape across OD",
        "- Opposite bolt-hole center-to-center PCD",
        "- Nozzle neck & header weldment orientation",
        "",
        "Open Digital CAD Assets (Zero Login):",
        "https://ltt2003m-hash.github.io/downloads/",
        "- 72 Strict ASCII DXF R12 (AC1009) files",
        "- 63 Watertight 3D STL + 63 OpenSCAD (.scad)",
        "- AutoCAD / FreeCAD / SolidWorks compatible",
        "- GrabCAD / TraceParts / 3D ContentCentral ready",
    ]
    fy = h - 108
    for line in fastener_lines:
        c.drawString(sb_x + 12, fy, to_winansi_ascii(line))
        fy -= 15.0

    # Bottom verification checklist strip under table
    c.setFillColor(WARN_BG)
    c.setStrokeColor(BORDER_GRAY)
    c.roundRect(24, 54, 880, max(60, bottom_y - 68), 5, stroke=1, fill=1)
    c.setFillColor(BRAND_BLUE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(34, bottom_y - 26, "Field Caliper Verification Rule (Before Releasing 2D Approval Drawing):")
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.8)
    c.drawString(34, bottom_y - 42, "1. Measure PCD within +/-0.5 mm across opposite holes.  2. Measure Flange OD within +/-1.0 mm (catches GOST -5 mm step).  3. Count bolts physically on DN65/DN80/DN200/DN300.")
    c.drawString(34, bottom_y - 56, f"4. Send photos + survey sheet to {EMAIL} or WhatsApp {PHONE}. Aim to return budgetary quote within 1 working day and 2D confirmation drawing before fabrication.")

    draw_footer_bar(c, w, 2, 2)
    c.save()


# ---------------------------------------------------------------------------
# PDF 2: A4 Portrait No-Drawing 5-Step AHU Survey Form
# ---------------------------------------------------------------------------


def build_pdf_ahu_survey(out_path: Path) -> None:
    w, h = A4  # 595.27 x 841.89 pt
    c = canvas.Canvas(str(out_path), pagesize=(w, h))
    c.setTitle("AHU No-Drawing 5-Step Coil Field Survey Form (A x B x C x D + H/I/J/K) - MAZELU Heat Exchange")
    c.setAuthor(BRAND)

    # Page 1: Header + Vector Schematic + Step 1-5 Fillable Table
    draw_header_bar(
        c, w, h,
        "AHU Coil No-Drawing 5-Step Field Survey Form (MOQ 1 Custom Replacement)",
        "A x B x C x D Casing Envelope + O(0,0) LH/RH Handing + H/I/J/K Nozzle Offsets",
    )

    # Vector Coil Survey Schematic (top half)
    sx, sy, sw, sh = 24, h - 305, w - 48, 240
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER_GRAY)
    c.roundRect(sx, sy, sw, sh, 6, stroke=1, fill=1)

    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(sx + 12, sy + sh - 18, "Vector Survey Schematic: Facing Airflow Inlet (Mark O(0,0) Datum Corner)")

    # Outer frame A x B
    fx, fy, fw, fh = sx + 70, sy + 42, 240, 145
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(BRAND_BLUE)
    c.setLineWidth(1.5)
    c.rect(fx, fy, fw, fh, stroke=1, fill=1)

    # Finned core D
    c.setFillColor(colors.white)
    c.setStrokeColor(TEAL)
    c.setLineWidth(1.0)
    c.rect(fx + 28, fy + 14, fw - 44, fh - 28, stroke=1, fill=1)
    for gx in range(int(fx + 38), int(fx + fw - 22), 14):
        c.setStrokeColor(BORDER_GRAY)
        c.line(gx, fy + 14, gx, fy + fh - 14)

    # Header box & nozzles (LH example)
    c.setFillColor(colors.HexColor("#E2E8F0"))
    c.setStrokeColor(INK)
    c.rect(fx + 4, fy + 8, 20, fh - 16, stroke=1, fill=1)
    c.setFillColor(WARN_RED)
    c.circle(fx - 12, fy + fh - 28, 5, stroke=1, fill=1)  # Inlet/Outlet top
    c.circle(fx - 12, fy + 28, 5, stroke=1, fill=1)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(fx - 46, fy + fh - 30, "Nozzle 1")
    c.drawString(fx - 46, fy + 25, "Nozzle 2")

    # O(0,0) Datum marker
    c.setFillColor(WARN_RED)
    c.circle(fx, fy, 4, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 8.0)
    c.drawString(fx - 16, fy - 14, "O(0,0) Datum")

    # Dimension lines A, B, D, H, I
    c.setStrokeColor(AMBER)
    c.setLineWidth(0.9)
    # B (total length)
    c.line(fx, fy - 24, fx + fw, fy - 24)
    c.setFillColor(AMBER)
    c.drawCentredString(fx + fw / 2, fy - 35, "B = Total Casing Length (mm)")
    # A (total height)
    c.line(fx + fw + 14, fy, fx + fw + 14, fy + fh)
    c.drawString(fx + fw + 20, fy + fh / 2, "A = Height (mm)")
    # D (finned length)
    c.setStrokeColor(TEAL)
    c.setFillColor(TEAL)
    c.line(fx + 28, fy + fh + 12, fx + fw - 16, fy + fh + 12)
    c.drawCentredString(fx + fw / 2 + 6, fy + fh + 16, "D = Active Finned Length (mm)")

    # Side Depth C mini box
    cx0, cy0, cw0, ch0 = fx + fw + 95, fy + 35, 42, 95
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(BRAND_BLUE)
    c.rect(cx0, cy0, cw0, ch0, stroke=1, fill=1)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 7.8)
    c.drawCentredString(cx0 + cw0 / 2, cy0 + ch0 + 8, "Side View")
    c.drawCentredString(cx0 + cw0 / 2, cy0 - 14, "C = Depth (mm)")

    # Writable 5-Step Survey Table
    ty = sy - 22
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.0)
    c.drawString(24, ty, "5-Step Field Measurement Grid (Fill & Email / WhatsApp with 3 Photos)")
    ty -= 12

    grid_rows = [
        ("Step 1: Casing Envelope", "A (Height mm): ________   B (Length mm): ________   C (Depth mm): ________"),
        ("Step 2: Finned Core", "D (Finned Length mm): ________   Rows Deep: ________   Tube Pattern: Staggered / In-line"),
        ("Step 3: Tube & Fin Spec", "Tube OD: 9.52 / 12.7 / 15.88 / 25 mm   FPI (fins per 25.4 mm): ________   Mat: Cu/304/316L/20#"),
        ("Step 4: Handing & Offsets", "Facing Air Inlet -> Headers on: [ ] LH  [ ] RH   |   H=____  I=____  J=____  K=____ (mm)"),
        ("Step 5: Nozzles & Access", "Thread/Flange (DN____ Std________)   |   Doorway Clear Width (mm): ________ (Split needed? Y/N)"),
        ("Service Duty (< 0.1 MPa)", "Fluid: Chilled Water / Steam / Glycol / Air   Temp In/Out (deg C): ____ / ____   MOQ: ____ unit(s)"),
    ]
    rh = 36
    for idx, (step_lbl, fields) in enumerate(grid_rows):
        ry = ty - (idx + 1) * rh
        c.setFillColor(ROW_ALT if idx % 2 == 0 else colors.white)
        c.setStrokeColor(BORDER_GRAY)
        c.rect(24, ry, w - 48, rh, stroke=1, fill=1)
        c.setFillColor(BRAND_BLUE)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(32, ry + 22, step_lbl)
        c.setFillColor(INK)
        c.setFont("Helvetica", 8.2)
        c.drawString(32, ry + 8, to_winansi_ascii(fields))

    # 3-Photo Checklist Box
    py = ty - len(grid_rows) * rh - 24
    c.setFillColor(WARN_BG)
    c.setStrokeColor(AMBER)
    c.roundRect(24, py - 90, w - 48, 95, 5, stroke=1, fill=1)
    c.setFillColor(AMBER)
    c.setFont("Helvetica-Bold", 9.0)
    c.drawString(34, py - 14, "3-Photo Verification Checklist (Send to sales@wxjnhr.com or +86 187 9561 3962):")
    c.setFillColor(INK)
    c.setFont("Helvetica", 8.0)
    c.drawString(34, py - 32, "[ ] Photo 1: Full coil face with tape measure across A (Height) and B (Length) from air-inlet side.")
    c.drawString(34, py - 48, "[ ] Photo 2: Header / connection side showing LH/RH handing and flange or thread offsets H/I/J/K.")
    c.drawString(34, py - 64, "[ ] Photo 3: Ruler across 25.4 mm (1 inch) of fins (to verify FPI) and close-up of tube OD / flange.")
    c.drawString(34, py - 80, "Deliverable: We aim to return a budgetary quote within 1 working day and a 2D confirmation drawing before fabrication.")

    draw_footer_bar(c, w, 1, 2)
    c.showPage()

    # Page 2: Tube OD & FPI Quick Conversion Table + Split-Coil Retrofit Guide
    draw_header_bar(
        c, w, h,
        "AHU Tube Diameter, FPI Conversion & Modular Split-Coil Reference (Page 2/2)",
        "9.52 mm (3/8 in) / 12.7 mm (1/2 in) / 15.88 mm (5/8 in) / 25 mm | 6-14 FPI Selection",
    )

    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.0)
    c.drawString(24, h - 75, "1. Standard Inch-to-Metric Tube OD & Fin Density (FPI) Quick Reference")

    od_rows = [
        ["Nominal Tube OD", "Inch Equiv.", "Common Wall (mm)", "Typical Fin Process", "Typical Duty (< 0.1 MPa)"],
        ["9.52 mm", "3/8 in", "0.35 - 0.60 mm", "Plate Collar (Expanded)", "Compact AHU chilled-water coils, cleanroom HVAC"],
        ["12.70 mm", "1/2 in", "0.45 - 0.80 mm", "Plate Collar / Tension-Wound", "Commercial AHU water & DX replacement coils"],
        ["15.88 mm", "5/8 in", "0.60 - 1.25 mm", "Plate Collar / Tension-Wound / Extruded", "Industrial AHU, laundry steam & hot-water coils"],
        ["19.05 mm", "3/4 in", "1.00 - 1.65 mm", "Tension-Wound / Extruded / Embedded", "Process air coolers, heavy steam heaters"],
        ["25.00 mm", "1 in", "1.50 - 2.50 mm", "HF Helical Welded / Embedded", "Dusty exhaust, 09CrCuSb ND steel flue-gas preheaters"],
    ]
    cw_od = [85, 65, 95, 130, 172]
    y_cur = h - 90
    for r_i, r_vals in enumerate(od_rows):
        rh_od = 22
        y_cur -= rh_od
        c.setFillColor(BRAND_BLUE if r_i == 0 else (ROW_ALT if r_i % 2 == 1 else colors.white))
        c.setStrokeColor(BORDER_GRAY)
        c.rect(24, y_cur, sum(cw_od), rh_od, stroke=1, fill=1)
        c.setFillColor(colors.white if r_i == 0 else INK)
        c.setFont("Helvetica-Bold" if r_i == 0 else "Helvetica", 7.8)
        cx_t = 24
        for val, cw_v in zip(r_vals, cw_od):
            c.drawString(cx_t + 4, y_cur + 7, to_winansi_ascii(val))
            cx_t += cw_v

    # FPI Table
    y_cur -= 28
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.0)
    c.drawString(24, y_cur, "2. Fin Density (FPI) to Metric Fin Pitch (mm) & Fouling Limits")
    y_cur -= 12
    fpi_rows = [
        ["Fin Density", "Metric Pitch", "Airside Fouling Margin", "Recommended Application"],
        ["6 FPI", "4.23 mm", "High dust/lint tolerance", "Commercial laundry dryers, textile stenter exhaust, dusty air"],
        ["8 FPI", "3.18 mm", "Moderate fouling tolerance", "Industrial unit heaters, steam dryer coils, wood kilns"],
        ["10 FPI", "2.54 mm", "Balanced heat/pressure drop", "Industrial AHU heating/cooling, coastal 316L extruded coils"],
        ["12 FPI", "2.12 mm", "Clean filtered air only", "Standard commercial/hospital AHU chilled-water coils"],
        ["14 FPI", "1.81 mm", "HEPA/bag filtered air only", "High-capacity cleanroom cooling (monitor moisture carryover)"],
    ]
    cw_fpi = [75, 80, 130, 262]
    for r_i, r_vals in enumerate(fpi_rows):
        rh_f = 22
        y_cur -= rh_f
        c.setFillColor(BRAND_BLUE if r_i == 0 else (ROW_ALT if r_i % 2 == 1 else colors.white))
        c.setStrokeColor(BORDER_GRAY)
        c.rect(24, y_cur, sum(cw_fpi), rh_f, stroke=1, fill=1)
        c.setFillColor(colors.white if r_i == 0 else INK)
        c.setFont("Helvetica-Bold" if r_i == 0 else "Helvetica", 7.8)
        cx_t = 24
        for val, cw_v in zip(r_vals, cw_fpi):
            c.drawString(cx_t + 4, y_cur + 7, to_winansi_ascii(val))
            cx_t += cw_v

    # Doorway Split-Coil Rules
    y_cur -= 30
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(BRAND_BLUE)
    c.roundRect(24, y_cur - 155, w - 48, 160, 6, stroke=1, fill=1)
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(34, y_cur - 16, "3. Modular Split-Coil Retrofit Rules (When Doorway Width < Coil Height/Depth)")
    c.setFillColor(INK)
    c.setFont("Helvetica", 8.2)
    split_notes = [
        "- Measure minimum doorway, corridor turn, and service-elevator clear width before ordering (keep >= 30 mm margin).",
        "- Tall AHU coils can be split horizontally into stacked 2-section or 3-section modules bolted on-site inside the plenum.",
        "- Each sub-module receives independent drain/vent headers or mating flange jumpers per 2D Approval Drawing.",
        "- Casing compatibility: Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference (never OEM-authorized).",
        "- Available QA on request / per project specification: pressure-hold log/photos, heat-numbered MTR, PMI witness, ISPM-15 crate.",
        f"- Direct Engineering Desk: {BRAND} | {EMAIL} | WhatsApp {PHONE} | https://ltt2003m-hash.github.io/",
    ]
    sy_n = y_cur - 38
    for line in split_notes:
        c.drawString(34, sy_n, to_winansi_ascii(line))
        sy_n -= 20

    draw_footer_bar(c, w, 2, 2)
    c.save()


# ---------------------------------------------------------------------------
# PDF 3: A3 Landscape 5 Materials x 6 Fin Processes Wall Chart
# ---------------------------------------------------------------------------


def build_pdf_materials_processes(mat_data: Dict[str, Any], out_path: Path) -> None:
    w, h = landscape(A3)
    c = canvas.Canvas(str(out_path), pagesize=(w, h))
    c.setTitle("5 Materials x 6 Fin Processes & 09CrCuSb ND Steel Selection Wall Chart - MAZELU Heat Exchange")
    c.setAuthor(BRAND)

    # Page 1: 5 Materials Table + 6 Fin Processes Table + Vector Fin-Bonding Cross-Sections
    draw_header_bar(
        c, w, h,
        "5 Verified Materials x 6 Fin-Bonding Processes Selection Wall Chart (Part 1/2)",
        "Strict Whitelist: TP2 Copper | 304 | 316L | 20# Carbon Steel | 09CrCuSb ND Steel (< 0.1 MPa Scope)",
    )

    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.0)
    c.drawString(24, h - 72, "1. Five Verified Heat Exchanger Materials (Zero Banned Alloys)")

    mats = mat_data["verified_materials_5"]
    cw_m = [72, 210, 82, 85, 340, 353]  # sum = 1142
    ym = h - 86
    m_hdrs = ["Code", "Material Specification", "Density (kg/m3)", "Max Air (deg C)", "Best Industrial Application", "Avoid / Operating Boundary"]
    c.setFillColor(BRAND_BLUE)
    c.rect(24, ym - 20, sum(cw_m), 20, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.0)
    cx = 24
    for hdr, cw in zip(m_hdrs, cw_m):
        c.drawString(cx + 4, ym - 13, hdr)
        cx += cw
    ym -= 20

    for idx, m in enumerate(mats):
        rh = 26
        ym -= rh
        c.setFillColor(ROW_ALT if idx % 2 == 1 else colors.white)
        c.setStrokeColor(BORDER_GRAY)
        c.rect(24, ym, sum(cw_m), rh, stroke=1, fill=1)
        vals = [
            m["code"],
            m["name_en"],
            str(m["tube_density_kg_m3"]),
            f"{m['max_air_temp_c']} deg C",
            m["best_for"],
            m["avoid_for"],
        ]
        c.setFillColor(INK)
        c.setFont("Helvetica", 7.5)
        cx = 24
        for v_i, (val, cw) in enumerate(zip(vals, cw_m)):
            c.setFont("Helvetica-Bold" if v_i == 0 else "Helvetica", 7.4)
            c.drawString(cx + 4, ym + 9, to_winansi_ascii(val)[:85])
            cx += cw

    # 6 Fin Processes Table
    ym -= 26
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.0)
    c.drawString(24, ym, "2. Six Verified Fin-Bonding Processes (Contact Resistance & Ceiling Temperature)")
    ym -= 12
    procs = mat_data["verified_fin_processes_6"]
    cw_p = [95, 210, 90, 210, 537]
    p_hdrs = ["Process ID", "Fin-Bonding Method", "Ceiling (deg C)", "Thermal Contact Bond", "Typical Industrial Duty"]
    c.setFillColor(BRAND_BLUE)
    c.rect(24, ym - 20, sum(cw_p), 20, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.0)
    cx = 24
    for hdr, cw in zip(p_hdrs, cw_p):
        c.drawString(cx + 4, ym - 13, hdr)
        cx += cw
    ym -= 20

    for idx, p in enumerate(procs):
        rh = 24
        ym -= rh
        c.setFillColor(ROW_ALT if idx % 2 == 1 else colors.white)
        c.setStrokeColor(BORDER_GRAY)
        c.rect(24, ym, sum(cw_p), rh, stroke=1, fill=1)
        vals = [p["id"], p["name_en"], f"{p['max_temp_c']} deg C", p["contact_resistance"], p["typical_duty"]]
        c.setFillColor(INK)
        cx = 24
        for v_i, (val, cw) in enumerate(zip(vals, cw_p)):
            c.setFont("Helvetica-Bold" if v_i == 0 else "Helvetica", 7.4)
            c.drawString(cx + 4, ym + 8, to_winansi_ascii(val)[:98])
            cx += cw

    # Vector Fin-Bonding Cross-Sections (6 cards at bottom of Page 1)
    ym -= 24
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.0)
    c.drawString(24, ym, "3. Vector Fin-to-Tube Bond Cross-Sections (Airside Contact & Thermal Cycling Behavior)")
    card_w = 182
    card_h = 155
    gap = 10
    cy_card = ym - 14 - card_h

    fin_notes = [
        ("Tension-Wound (L/LL/KL)", "<= 160 deg C | Mechanical foot", "Dry steam heaters, laundry dryers"),
        ("Plate Collar (Expanded)", "<= 130 deg C | Expanded tube", "AHU chilled water, cleanrooms"),
        ("G-Type Embedded", "<= 350 deg C | Grooved tube", "High-temp thermal cycling"),
        ("Bimetallic Extruded", "<= 260 deg C | Sealed Al sleeve", "Coastal washdown air coolers"),
        ("HF Helical Welded", "<= 450 deg C | Weld fusion", "09CrCuSb ND steel flue gas"),
        ("Furnace / Vacuum Brazed", "<= 320 deg C | Brazed fillet", "Compact high-vibration cores"),
    ]
    for idx, (ftitle, fsub, fduty) in enumerate(fin_notes):
        cx_c = 24 + idx * (card_w + gap)
        c.setFillColor(LIGHT_BLUE)
        c.setStrokeColor(BORDER_GRAY)
        c.roundRect(cx_c, cy_card, card_w, card_h, 5, stroke=1, fill=1)
        c.setFillColor(BRAND_BLUE)
        c.setFont("Helvetica-Bold", 8.2)
        c.drawCentredString(cx_c + card_w / 2, cy_card + card_h - 16, ftitle)

        # Draw stylized base tube + fin profile
        tube_y = cy_card + 62
        c.setFillColor(colors.HexColor("#94A3B8"))
        c.setStrokeColor(INK)
        c.rect(cx_c + 22, tube_y, card_w - 44, 24, stroke=1, fill=1)
        c.setFillColor(AMBER if idx in (2, 4, 5) else TEAL)
        for fx_off in range(34, card_w - 34, 22):
            if idx == 0:  # L-foot
                c.rect(cx_c + fx_off, tube_y + 24, 3, 28, stroke=0, fill=1)
                c.rect(cx_c + fx_off, tube_y + 24, 9, 3, stroke=0, fill=1)
            elif idx == 1:  # Plate collar
                c.rect(cx_c + fx_off, tube_y + 24, 2.5, 30, stroke=0, fill=1)
                c.rect(cx_c + fx_off - 2, tube_y + 24, 6.5, 2, stroke=0, fill=1)
            elif idx == 2:  # G-embedded groove
                c.rect(cx_c + fx_off, tube_y + 19, 3, 34, stroke=0, fill=1)
            elif idx == 3:  # Extruded sleeve
                c.rect(cx_c + fx_off, tube_y + 24, 4, 28, stroke=0, fill=1)
                c.rect(cx_c + fx_off - 4, tube_y + 24, 14, 3.5, stroke=0, fill=1)
            elif idx == 4:  # HF welded base
                c.rect(cx_c + fx_off, tube_y + 23, 3.5, 30, stroke=0, fill=1)
                c.circle(cx_c + fx_off + 1.75, tube_y + 24, 2.5, stroke=0, fill=1)
            else:  # Brazed fillet
                c.rect(cx_c + fx_off, tube_y + 24, 3, 28, stroke=0, fill=1)
                c.rect(cx_c + fx_off - 2, tube_y + 24, 7, 2.5, stroke=0, fill=1)

        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 7.4)
        c.drawCentredString(cx_c + card_w / 2, cy_card + 34, fsub)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 7.2)
        c.drawCentredString(cx_c + card_w / 2, cy_card + 18, fduty)

    draw_footer_bar(c, w, 1, 2)
    c.showPage()

    # Page 2: 09CrCuSb ND Steel Public Standards & Verhoff-Banchero Acid Dew-Point Chart
    draw_header_bar(
        c, w, h,
        "09CrCuSb (ND Steel) Public Standards & Verhoff-Banchero Acid Dew-Point Chart (Part 2/2)",
        "GB/T 41999 | GB 150.2-2011 | GB 3087 | NB/T 47019 | SH/T 3096 | Atmospheric < 0.1 MPa Exhaust Recovery",
    )

    # Left: Vector Verhoff-Banchero Curve (H2O = 8%, SO3 = 1..50 ppm)
    px, py, pw, ph = 36, 130, 560, 580
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER_GRAY)
    c.roundRect(px, py, pw, ph, 6, stroke=1, fill=1)
    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(px + 18, py + ph - 24, "Verhoff-Banchero Sulfuric Acid Dew Point Tdp vs SO3 (at P = 760 mmHg)")

    # Plot axes
    ax0, ay0, ax_w, ay_h = px + 65, py + 70, 455, 430
    c.setStrokeColor(INK)
    c.setLineWidth(1.2)
    c.line(ax0, ay0, ax0 + ax_w, ay0)
    c.line(ax0, ay0, ax0, ay0 + ay_h)

    # Y-axis ticks: 100 to 170 deg C
    c.setFont("Helvetica", 8.0)
    for t_tick in range(100, 175, 10):
        yy = ay0 + ((t_tick - 100.0) / 70.0) * ay_h
        c.setStrokeColor(BORDER_GRAY)
        c.setLineWidth(0.5)
        c.line(ax0, yy, ax0 + ax_w, yy)
        c.setFillColor(INK)
        c.drawRightString(ax0 - 8, yy - 3, f"{t_tick} deg C")

    # X-axis ticks: 2 to 50 ppmv SO3
    for so3_tick in [2, 5, 10, 20, 30, 40, 50]:
        xx = ax0 + (so3_tick / 50.0) * ax_w
        c.setStrokeColor(BORDER_GRAY)
        c.line(xx, ay0, xx, ay0 + ay_h)
        c.setFillColor(INK)
        c.drawCentredString(xx, ay0 - 15, f"{so3_tick} ppm")
    c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(ax0 + ax_w / 2, ay0 - 34, "Flue Gas SO3 Concentration (ppmv)")

    # Plot curves for H2O = 5%, 8%, 12%
    curves = [
        (5.0, TEAL, "5% H2O"),
        (8.0, BRAND_BLUE, "8% H2O (8%/10ppm = 135.2 deg C)"),
        (12.0, WARN_RED, "12% H2O"),
    ]
    for idx_c, (h2o_pct, col, clabel) in enumerate(curves):
        c.setStrokeColor(col)
        c.setLineWidth(1.8)
        prev_pt = None
        for so3_ppm in range(1, 51):
            p_h2o = (h2o_pct / 100.0) * 760.0
            p_so3 = (so3_ppm / 1e6) * 760.0
            inv_t = 2.276 - 0.02943 * math.log(p_h2o) - 0.0858 * math.log(p_so3) + 0.0062 * math.log(p_h2o) * math.log(p_so3)
            tdp = 1000.0 / inv_t - 273.15
            xx = ax0 + (so3_ppm / 50.0) * ax_w
            yy = ay0 + ((tdp - 100.0) / 70.0) * ay_h
            if prev_pt is not None:
                c.line(prev_pt[0], prev_pt[1], xx, yy)
            prev_pt = (xx, yy)
            if so3_ppm == 10 and h2o_pct == 8.0:
                c.setFillColor(WARN_RED)
                c.circle(xx, yy, 3.5, stroke=0, fill=1)
                c.setFont("Helvetica-Bold", 7.8)
                c.drawString(xx + 6, yy - 8, f"8% H2O, 10 ppm -> {tdp:.1f} deg C")

        # Legend
        c.setFillColor(col)
        c.rect(ax0 + 18, ay0 + ay_h - 24 - idx_c * 18, 18, 3, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 8.0)
        c.drawString(ax0 + 42, ay0 + ay_h - 26 - idx_c * 18, clabel)

    # Right: Public Standard Reference & Compliance Boundaries
    rx = 620
    rw = w - rx - 24
    c.setFillColor(LIGHT_BLUE)
    c.setStrokeColor(BORDER_GRAY)
    c.roundRect(rx, 130, rw, 580, 6, stroke=1, fill=1)

    c.setFillColor(DARK_NAVY)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(rx + 18, h - 154, "09CrCuSb (ND Steel) Public Material Standard Background")

    std_notes = [
        "1. Public Chinese Material & Heat-Exchanger Standards:",
        "   - GB/T 41999: Technical specification for sulfuric-acid dew-point",
        "     corrosion resistant seamless steel tubes (09CrCuSb).",
        "   - GB 150.2-2011 / NB/T 47019 / SH/T 3096: Material, heat-exchanger",
        "     tube, and petrochemical fired-heater reference rules.",
        "   - GB 3087: Seamless steel base-tube specification reference.",
        "   - Evaluation benchmark defined in public GB/NB standards:",
        "     50% H2SO4 at 70 deg C immersion corrosion method (reference only;",
        "     not a fabricated factory lab coupon certificate).",
        "",
        "2. Alloying Mechanism & Material Boundary:",
        "   - Cr + Cu + Sb alloying forms a dense passive barrier against",
        "     condensing sulfuric acid film when wall temperature drops near Tdp.",
        "   - Use 09CrCuSb ND steel with HF Helical Welded fins for",
        "     atmospheric (< 0.1 MPa) sulfur-bearing flue-gas air preheaters.",
        "   - Strictly limited to the 5 whitelisted materials (TP2, 304, 316L, 20#, 09CrCuSb).",
        "",
        "3. Non-Statutory Compliance & QA Deliverables:",
        "   - Atmospheric / < 0.1 MPa service only; EU PED Art. 4(3) SEP.",
        "   - Standard deliverable: 2D Approval Drawing before fabrication.",
        "   - Pressure-hold logs/photos, heat-numbered MTR, third-party",
        "     PMI/SGS/TUV/BV witness, and ISPM-15 crates: available on request.",
        f"   - Inquiries: {EMAIL} | WhatsApp {PHONE}",
    ]
    ny = h - 180
    c.setFillColor(INK)
    for line in std_notes:
        c.setFont("Helvetica-Bold" if line.startswith(("1.", "2.", "3.")) else "Helvetica", 8.3)
        c.drawString(rx + 18, ny, to_winansi_ascii(line))
        ny -= 21.5

    draw_footer_bar(c, w, 2, 2)
    c.save()


def main() -> int:
    flange_rows = json.loads(FLANGE_JSON.read_text(encoding="utf-8"))
    mat_data = json.loads(MAT_JSON.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    p1 = OUT_DIR / "mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf"
    p2 = OUT_DIR / "mazelu-ahu-no-drawing-5step-survey-form-a4.pdf"
    p3 = OUT_DIR / "mazelu-5materials-6processes-selection-wall-chart-a3.pdf"

    build_pdf_flange_chart(flange_rows, p1)
    build_pdf_ahu_survey(p2)
    build_pdf_materials_processes(mat_data, p3)
    print(f"Generated 3 printable workshop wall chart PDFs in {OUT_DIR.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
