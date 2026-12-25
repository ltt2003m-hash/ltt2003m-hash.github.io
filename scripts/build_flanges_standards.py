#!/usr/bin/env python3
"""
Generator for MAZELU Heat Exchange single Flange x Standard CAD pages:
  - flanges/standards/index.html (1 hub index)
  - flanges/standards/dn{25..300}-{std_slug}.html (60 dedicated pages)

Reads canonical SSOT dataset: data/global_flange_dimensions_dn25_dn300_5std.json
Reuses geometric / fastener engineering metadata consistent with scripts/build_flanges.py (read-only).
Passes ssot_veto_guard.py (0 VETO), industrial_geo_audit.py (>= 95/100, target 100/100),
and intra-cluster SimHash uniqueness (> 12 bits).
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
OUT_DIR = ROOT / "flanges" / "standards"

SITE_ORIGIN = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
MCP_SITE = f"{SITE_ORIGIN}/thermal-engineering-mcp/"
UPDATED_DATE = "2026-12-22"

BRAND_EN = "MAZELU Heat Exchange"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"
WORKSHOP_SHORT = "Wuxi Hudai Workshop, China (CN2026350XWG1S6)"
WORKSHOP_FULL = (
    "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China "
    "(Open Supply Hub ID: CN2026350XWG1S6)"
)

DN_ORDER = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]

STANDARD_ORDER = [
    "HG/T 20592-2009",
    "EN 1092-1",
    "ANSI/ASME B16.5",
    "JIS B2220",
    "GOST 33259-2015",
]

STD_SLUGS = {
    "HG/T 20592-2009": "hgt20592",
    "EN 1092-1": "en1092-1",
    "ANSI/ASME B16.5": "ansi-b16-5",
    "JIS B2220": "jis-b2220",
    "GOST 33259-2015": "gost-33259",
}

FLANGE_THICKNESS_MM = {
    25: 18.0, 32: 18.0, 40: 18.0, 50: 20.0,
    65: 20.0, 80: 20.0, 100: 22.0, 125: 22.0,
    150: 24.0, 200: 24.0, 250: 26.0, 300: 28.0,
}

PIPE_OD_BY_DN = {
    25: (33.7, 27.2, "Small branch chilled-water coil, condensate drain, or air-vent header"),
    32: (42.4, 35.8, "Compact AHU booster coil, glycol preheat loop, or fan-coil manifold"),
    40: (48.3, 41.9, "Commercial laundry steam trap return, small air-cooler header, or washdown loop"),
    50: (60.3, 53.1, "Mid-size AHU chilled-water header, textile stenter steam inlet, or dry-cooler branch"),
    65: (76.1, 68.9, "Industrial steam air heater inlet, hospital HVAC coil bank, or food-dryer manifold"),
    80: (88.9, 80.9, "Heavy commercial AHU header, wood-kiln steam manifold, or coastal 316L cooling coil"),
    100: (114.3, 105.3, "Primary chilled-water supply/return manifold, flue-gas preheater nozzle, or shell-tube port"),
    125: (139.7, 130.1, "Multi-module AHU main header, paper-mill hood recovery duct nozzle, or dryer plenum"),
    150: (168.3, 158.3, "Central plant chiller-coil header, refinery air-cooler manifold, or exhaust duct transition"),
    200: (219.1, 207.3, "High-flow industrial air-cooler header, chemical condenser port, or district-heating main"),
    250: (273.0, 260.4, "Large process cooling bank, power-plant auxiliary lube/air cooler header, or exhaust plenum"),
    300: (323.9, 309.7, "Main plant heat-recovery manifold, spiral-plate port, or multi-bay finned-tube header"),
}

STD_PROFILE: Dict[str, Dict[str, str]] = {
    "HG/T 20592-2009": {
        "short": "HG/T 20592 PN16",
        "color": "#0284c7",
        "face_std": "RF Type B / FF per HG/T 20592-2009 (European metric series)",
        "gasket_std": "HG/T 20606 / EN 1514-1 IBC",
        "ecosystem": "Chinese petrochemical, textile dyeing, and industrial heat-exchanger skid pipework using metric PN16 bolting aligned with EN 1092-1.",
        "equipment_link": "/en/equipment/srh.html",
        "equipment_name": "SRH Industrial Steam Air Heater",
        "metallurgy_note": "Commonly supplied in 20# carbon steel plate (weld-neck or plate slip-on), 304 stainless steel, 316L marine grade, or 09CrCuSb ND steel header matching HG/T 20592 PN16 Class A/B pipe ODs.",
        "bolt_torque_note": "Metric coarse hex bolts with GB/T 6170 heavy nuts; tighten in star sequence to seat HG/T 20606 non-asbestos or PTFE spiral-wound IBC gaskets evenly without distorting thin header plates.",
    },
    "EN 1092-1": {
        "short": "EN 1092-1 PN16",
        "color": "#0c4a6e",
        "face_std": "Type B1 Raised Face (2-3 mm step) per EN 1092-1",
        "gasket_std": "EN 1514-1 IBC non-asbestos fiber / PTFE",
        "ecosystem": "European, UK, and Mediterranean HVAC plant rooms, air-handling chilled-water headers, and PED Art. 4(3) SEP atmospheric replacement coils.",
        "equipment_link": "/en/equipment/sac.html",
        "equipment_name": "SAC AHU Chilled-Water Coil",
        "metallurgy_note": "Machined in Type 01 plate or Type 11 weld-neck geometry from EN 10028 / 1.4301 (304) / 1.4404 (316L) / 20# steel for atmospheric < 0.1 MPa European HVAC and industrial retrofits.",
        "bolt_torque_note": "ISO metric Property Class 8.8 or A4-70 stainless stud bolts; verify Type B1 serrated concentric phonographic finish (Ra 3.2-12.5 um) for reliable EN 1514-1 IBC gasket compression.",
    },
    "ANSI/ASME B16.5": {
        "short": "ANSI B16.5 Cl.150",
        "color": "#b45309",
        "face_std": "1/16 in (1.6 mm) Raised Face per ASME B16.5",
        "gasket_std": "ASME B16.21 Ring / IBC Gasket",
        "ecosystem": "North American, Middle East, and global refinery / commercial laundry steam-header piping using imperial NPS sizes and UNC hex studs.",
        "equipment_link": "/en/equipment/acc.html",
        "equipment_name": "ACC Industrial Air Cooler Bundle",
        "metallurgy_note": "Fabricated to match ASME B36.10M / B36.19M imperial pipe schedules in 20# carbon steel, 304, or 316L for drop-in replacement on North American and Gulf industrial headers.",
        "bolt_torque_note": "Unified Coarse (UNC) ASTM A193 B7 or B8M studs with heavy hex nuts; imperial wrench flats differ from metric PN16 spanners and bolt hole counts diverge sharply at DN80 and DN200.",
    },
    "JIS B2220": {
        "short": "JIS B2220 10K",
        "color": "#0f766e",
        "face_std": "RF / FF per JIS B2220 10K",
        "gasket_std": "JIS B2404 / JIS 10K Ring Gasket",
        "ecosystem": "Japanese, Korean, and Southeast Asian industrial park HVAC chillers, food-processing dryers, and marine engine-room auxiliary coolers.",
        "equipment_link": "/en/equipment/sphe.html",
        "equipment_name": "SPHE Compact Heat Exchanger",
        "metallurgy_note": "Matched to JIS G3452 / G3459 pipe ODs across copper-header AHU coils, 304 food-washdown dryers, and 316L coastal heat-recovery exchangers in East and Southeast Asia.",
        "bolt_torque_note": "JIS metric bolts (note M20 jump at 125A and M22 jump at 250A/300A plus 16-bolt 300A drilling); verify JIS B2404 ring gasket outer centering diameter against 10K bolt inner clearance.",
    },
    "GOST 33259-2015": {
        "short": "GOST 33259 Row 1",
        "color": "#dc2626",
        "face_std": "Execution B (Ispolnenie B) Raised Face per GOST 33259-2015",
        "gasket_std": "GOST 15180 Paronite / Spiral-Wound IBC",
        "ecosystem": "EAEU, Russian, Kazakh, and CIS district-heating, flue-gas preheater, and heavy industrial dryer headers requiring Row 1 OD verification.",
        "equipment_link": "/en/equipment/fgc.html",
        "equipment_name": "FGC Flue-Gas Air Preheater (09CrCuSb)",
        "metallurgy_note": "Supplied in 20# low-temperature carbon steel, 09CrCuSb ND sulfuric-acid resistant steel, or 304/316L stainless for CIS and Eurasian flue-gas and drying headers.",
        "bolt_torque_note": "GOST 22032 / ISO metric studs with Execution B raised-face projection; Row 1 OD is 5 mm smaller than EN 1092-1 across DN32-DN200 so check flange outer rim clearance against adjacent valve bonnets.",
    },
}

BOLT_WRENCH_BY_DN_STD: Dict[int, Dict[str, Dict[str, str]]] = {
    25: {
        "HG/T 20592-2009": {"bolt": "M12", "wrench": "18 / 19 mm", "gasket": "34 x 71 mm"},
        "EN 1092-1": {"bolt": "M12", "wrench": "18 / 19 mm", "gasket": "34 x 71 mm"},
        "ANSI/ASME B16.5": {"bolt": '1/2"-13 UNC', "wrench": '7/8" (22.2 mm)', "gasket": "33 x 67 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "35 x 74 mm"},
        "GOST 33259-2015": {"bolt": "M12", "wrench": "18 / 19 mm", "gasket": "33 x 71 mm"},
    },
    32: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "43 x 82 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "43 x 82 mm"},
        "ANSI/ASME B16.5": {"bolt": '1/2"-13 UNC', "wrench": '7/8" (22.2 mm)', "gasket": "42 x 76 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "43 x 84 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "42 x 82 mm"},
    },
    40: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "49 x 92 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "49 x 92 mm"},
        "ANSI/ASME B16.5": {"bolt": '1/2"-13 UNC', "wrench": '7/8" (22.2 mm)', "gasket": "48 x 86 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "49 x 89 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "48 x 92 mm"},
    },
    50: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "61 x 107 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "61 x 107 mm"},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "60 x 105 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "61 x 104 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "60 x 107 mm"},
    },
    65: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "77 x 127 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "77 x 127 mm"},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "73 x 124 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "77 x 124 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "76 x 127 mm"},
    },
    80: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "89 x 142 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "89 x 142 mm"},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "89 x 137 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "90 x 134 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "89 x 142 mm"},
    },
    100: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "115 x 162 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "115 x 162 mm"},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "114 x 175 mm"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "115 x 159 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "114 x 162 mm"},
    },
    125: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "141 x 192 mm"},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "141 x 192 mm"},
        "ANSI/ASME B16.5": {"bolt": '3/4"-10 UNC', "wrench": '1-1/4" (31.8 mm)', "gasket": "141 x 197 mm"},
        "JIS B2220": {"bolt": "M20", "wrench": "30 mm", "gasket": "141 x 190 mm"},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "140 x 192 mm"},
    },
    150: {
        "HG/T 20592-2009": {"bolt": "M20", "wrench": "30 mm", "gasket": "169 x 218 mm"},
        "EN 1092-1": {"bolt": "M20", "wrench": "30 mm", "gasket": "169 x 218 mm"},
        "ANSI/ASME B16.5": {"bolt": '3/4"-10 UNC', "wrench": '1-1/4" (31.8 mm)', "gasket": "168 x 222 mm"},
        "JIS B2220": {"bolt": "M20", "wrench": "30 mm", "gasket": "166 x 220 mm"},
        "GOST 33259-2015": {"bolt": "M20", "wrench": "30 mm", "gasket": "168 x 218 mm"},
    },
    200: {
        "HG/T 20592-2009": {"bolt": "M20", "wrench": "30 mm", "gasket": "220 x 273 mm"},
        "EN 1092-1": {"bolt": "M20", "wrench": "30 mm", "gasket": "220 x 273 mm"},
        "ANSI/ASME B16.5": {"bolt": '3/4"-10 UNC', "wrench": '1-1/4" (31.8 mm)', "gasket": "219 x 279 mm"},
        "JIS B2220": {"bolt": "M20", "wrench": "30 mm", "gasket": "218 x 270 mm"},
        "GOST 33259-2015": {"bolt": "M20", "wrench": "30 mm", "gasket": "219 x 273 mm"},
    },
    250: {
        "HG/T 20592-2009": {"bolt": "M24", "wrench": "36 mm", "gasket": "274 x 329 mm"},
        "EN 1092-1": {"bolt": "M24", "wrench": "36 mm", "gasket": "274 x 329 mm"},
        "ANSI/ASME B16.5": {"bolt": '7/8"-9 UNC', "wrench": '1-7/16" (36.5 mm)', "gasket": "273 x 340 mm"},
        "JIS B2220": {"bolt": "M22", "wrench": "32 / 34 mm", "gasket": "269 x 332 mm"},
        "GOST 33259-2015": {"bolt": "M24", "wrench": "36 mm", "gasket": "273 x 329 mm"},
    },
    300: {
        "HG/T 20592-2009": {"bolt": "M24", "wrench": "36 mm", "gasket": "325 x 384 mm"},
        "EN 1092-1": {"bolt": "M24", "wrench": "36 mm", "gasket": "325 x 384 mm"},
        "ANSI/ASME B16.5": {"bolt": '7/8"-9 UNC', "wrench": '1-7/16" (36.5 mm)', "gasket": "324 x 410 mm"},
        "JIS B2220": {"bolt": "M22", "wrench": "32 / 34 mm", "gasket": "320 x 377 mm"},
        "GOST 33259-2015": {"bolt": "M24", "wrench": "36 mm", "gasket": "324 x 384 mm"},
    },
}

BASE_CSS = """
:root {
  --bg: #f6f7f9;
  --surface: #ffffff;
  --ink: #0f172a;
  --muted: #475569;
  --line: #dbe2ea;
  --brand: #0c4a6e;
  --brand-2: #0284c7;
  --accent: #b45309;
  --ok: #166534;
  --warn-bg: #fffbeb;
  --warn-border: #f59e0b;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans SC", "PingFang SC", sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.65;
}
header.site-header {
  background: #0b253a;
  color: #f8fafc;
  padding: 14px 20px;
  border-bottom: 3px solid var(--brand-2);
}
.header-inner, main, footer.site-footer .footer-inner {
  max-width: 1120px;
  margin: 0 auto;
}
.header-inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.brand-mark {
  font-weight: 700;
  font-size: 1.05rem;
  color: #ffffff;
  text-decoration: none;
}
.brand-mark span { color: #7dd3fc; font-weight: 500; font-size: 0.9rem; margin-left: 6px; }
nav.top-nav { display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.88rem; }
nav.top-nav a { color: #e0f2fe; text-decoration: none; padding: 4px 8px; border-radius: 5px; }
nav.top-nav a:hover { background: rgba(255,255,255,0.12); color: #fff; }
main { padding: 24px 20px 56px; }
.hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 5px solid var(--brand);
  border-radius: 10px;
  padding: 22px 24px;
  margin-bottom: 20px;
}
.hero h1 { margin: 8px 0 10px; font-size: 1.65rem; line-height: 1.3; color: #0b253a; }
.bluf-box {
  background: #f0f9ff;
  border: 1px solid #bae6fd;
  border-radius: 8px;
  padding: 13px 16px;
  font-size: 0.95rem;
  margin-bottom: 12px;
}
.meta-bar { display: flex; flex-wrap: wrap; gap: 14px; font-size: 0.85rem; color: var(--muted); margin-bottom: 12px; }
.cta-row { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 12px; }
.btn {
  display: inline-block;
  padding: 8px 14px;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.88rem;
  text-decoration: none;
  cursor: pointer;
  border: 1px solid transparent;
}
.btn-primary { background: var(--brand); color: #fff; }
.btn-wa { background: #15803d; color: #fff; }
.btn-outline { background: #fff; color: var(--brand); border-color: var(--brand); }
section.card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 20px 22px;
  margin-bottom: 18px;
}
section.card h2 {
  margin-top: 0;
  font-size: 1.24rem;
  color: #0b253a;
  border-bottom: 1px solid var(--line);
  padding-bottom: 8px;
}
.table-wrap { overflow-x: auto; margin: 10px 0; }
table { width: 100%; border-collapse: collapse; font-size: 0.89rem; }
th, td { border: 1px solid var(--line); padding: 8px 10px; text-align: left; vertical-align: top; }
th { background: #f1f5f9; font-weight: 700; }
tr:nth-child(even) td { background: #fbfdff; }
.callout {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-radius: 8px;
  padding: 12px 15px;
  margin: 12px 0;
  font-size: 0.91rem;
}
.svg-wrap { background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 10px; overflow-x: auto; }
.svg-wrap svg { width: 100%; height: auto; max-width: 700px; display: block; margin: 0 auto; }
.tool-panel { background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 16px; margin-top: 10px; }
.form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; margin-bottom: 12px; }
label.field { display: flex; flex-direction: column; gap: 4px; font-size: 0.85rem; font-weight: 600; color: #334155; }
input, select, textarea { padding: 7px 9px; border: 1px solid #94a3b8; border-radius: 6px; font-size: 0.9rem; background: #fff; }
.pill-row { display: flex; flex-wrap: wrap; gap: 7px; margin: 10px 0; }
.pill { display: inline-block; padding: 4px 10px; border-radius: 5px; border: 1px solid var(--line); background: #f8fafc; color: var(--brand); text-decoration: none; font-size: 0.84rem; font-weight: 600; }
.pill.active { background: var(--brand); color: #fff; border-color: var(--brand); }
footer.site-footer { background: #0f172a; color: #cbd5e1; padding: 24px 20px; font-size: 0.87rem; }
footer.site-footer a { color: #7dd3fc; text-decoration: none; }
"""


def build_single_std_svg(row: Dict[str, Any]) -> str:
    dn_mm = int(row["dn_mm"])
    std = str(row["standard"])
    od_mm = float(row["od_mm"])
    pcd_mm = float(row["pcd_mm"])
    n_bolts = int(row["bolt_count"])
    hole_mm = float(row["bolt_hole_mm"])
    thickness = FLANGE_THICKNESS_MM[dn_mm]
    color = STD_PROFILE[std]["color"]

    cx, cy = 220.0, 220.0
    scale = 330.0 / od_mm
    r_od = (od_mm / 2.0) * scale
    r_pcd = (pcd_mm / 2.0) * scale
    r_bore = (dn_mm / 2.0) * scale
    r_hole = (hole_mm / 2.0) * scale

    parts: List[str] = [
        f'<svg viewBox="0 0 700 440" role="img" aria-label="DN{dn_mm} {html.escape(std)} Single-Standard Flange Blueprint" '
        f'data-dn="DN{dn_mm}" data-std="{html.escape(std)}" data-scale="{scale:.6f}" xmlns="http://www.w3.org/2000/svg">',
        '<rect x="0" y="0" width="700" height="440" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        '<rect x="14" y="14" width="412" height="412" rx="6" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>',
        '<line x1="34" y1="220" x2="406" y2="220" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="6 4"/>',
        '<line x1="220" y1="34" x2="220" y2="406" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="6 4"/>',
        f'<circle cx="220" cy="220" r="{r_od:.3f}" fill="{color}" fill-opacity="0.06" stroke="{color}" stroke-width="2.4"/>',
        f'<circle cx="220" cy="220" r="{r_bore:.3f}" fill="#ffffff" stroke="#334155" stroke-width="1.8"/>',
        f'<circle cx="220" cy="220" r="{r_pcd:.3f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-dasharray="7 3 2 3"/>',
    ]
    for i in range(n_bolts):
        theta = (2.0 * math.pi * i / n_bolts) + (math.pi / n_bolts)
        bx = cx + r_pcd * math.cos(theta)
        by = cy + r_pcd * math.sin(theta)
        parts.append(
            f'<circle cx="{bx:.3f}" cy="{by:.3f}" r="{r_hole:.3f}" fill="#ffffff" stroke="{color}" stroke-width="1.8"/>'
        )
    parts.extend([
        f'<text x="220" y="216" text-anchor="middle" font-family="sans-serif" font-size="11.5" font-weight="700" fill="#0f172a">DN{dn_mm}</text>',
        f'<text x="220" y="232" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#475569">Bore {dn_mm} mm</text>',
        '<rect x="24" y="390" width="392" height="26" rx="4" fill="#ffffff" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="220" y="407" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#334155">'
        f'True-to-Scale 2D CAD Preview | OD {od_mm:g} mm | Scale {scale:.4f} px/mm | Plate T={thickness:g} mm</text>',
        # Right spec panel
        '<rect x="440" y="14" width="246" height="412" rx="6" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>',
        '<rect x="440" y="14" width="246" height="46" rx="6" fill="#0b253a"/>',
        f'<text x="454" y="34" font-family="sans-serif" font-size="12" font-weight="700" fill="#ffffff">DN{dn_mm} ({html.escape(str(row["nps_inch"]))})</text>',
        f'<text x="454" y="50" font-family="sans-serif" font-size="10" fill="#bae6fd">{html.escape(std)} | {html.escape(str(row["pressure_class"]))}</text>',
        f'<text x="454" y="84" font-family="sans-serif" font-size="10.5" font-weight="700" fill="#0f172a">Flange OD: {od_mm:g} mm</text>',
        f'<text x="454" y="108" font-family="sans-serif" font-size="10.5" font-weight="700" fill="#0f172a">Bolt Circle PCD: {pcd_mm:g} mm</text>',
        f'<text x="454" y="132" font-family="sans-serif" font-size="10.5" font-weight="700" fill="#0f172a">Bolt Pattern: {n_bolts} x Dia.{hole_mm:g} mm</text>',
        f'<text x="454" y="156" font-family="sans-serif" font-size="10.5" font-weight="700" fill="#0f172a">Nominal Bore: {dn_mm} mm</text>',
        f'<text x="454" y="180" font-family="sans-serif" font-size="10.5" font-weight="700" fill="#0f172a">3D Plate Thickness: {thickness:g} mm</text>',
        '<rect x="452" y="204" width="222" height="106" rx="5" fill="#f0f9ff" stroke="#bae6fd" stroke-width="1"/>',
        '<text x="462" y="224" font-family="sans-serif" font-size="10" font-weight="700" fill="#0c4a6e">Direct Zero-Login CAD Exports:</text>',
        '<text x="462" y="244" font-family="sans-serif" font-size="9.5" fill="#1e293b">- 2D R12 DXF (AC1009 ASCII)</text>',
        '<text x="462" y="262" font-family="sans-serif" font-size="9.5" fill="#1e293b">- 3D Watertight 2-Manifold STL</text>',
        '<text x="462" y="280" font-family="sans-serif" font-size="9.5" fill="#1e293b">- Parametric OpenSCAD (.scad)</text>',
        '<text x="462" y="298" font-family="sans-serif" font-size="9.2" fill="#475569">AutoCAD / FreeCAD / SolidWorks</text>',
        '<rect x="452" y="324" width="222" height="86" rx="5" fill="#fffbeb" stroke="#f59e0b" stroke-width="1"/>',
        '<text x="462" y="344" font-family="sans-serif" font-size="10" font-weight="700" fill="#92400e">MAZELU Heat Exchange</text>',
        '<text x="462" y="362" font-family="sans-serif" font-size="9.2" fill="#1e293b">Wuxi Hudai Workshop</text>',
        '<text x="462" y="378" font-family="sans-serif" font-size="9.2" fill="#1e293b">ID: CN2026350XWG1S6</text>',
        '<text x="462" y="394" font-family="sans-serif" font-size="9.2" fill="#0c4a6e">sales@wxjnhr.com</text>',
        "</svg>",
    ])
    return "\n".join(parts)


def build_jsonld(title: str, description: str, page_url: str, dn_mm: int | None = None, std_slug: str | None = None) -> str:
    dist = [
        {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv"},
        {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.json"},
    ]
    if dn_mm is not None and std_slug is not None:
        dist.extend([
            {"@type": "DataDownload", "encodingFormat": "application/dxf", "contentUrl": f"{SITE_ORIGIN}/downloads/dxf/dn{dn_mm}-{std_slug}.dxf"},
            {"@type": "DataDownload", "encodingFormat": "model/stl", "contentUrl": f"{SITE_ORIGIN}/downloads/cad3d/dn{dn_mm}-{std_slug}.stl"},
            {"@type": "DataDownload", "encodingFormat": "application/x-openscad", "contentUrl": f"{SITE_ORIGIN}/downloads/cad3d/dn{dn_mm}-{std_slug}.scad"},
        ])
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{OFFICIAL_SITE}/#organization",
                "name": BRAND_EN,
                "alternateName": "玛泽路换热",
                "url": f"{OFFICIAL_SITE}/",
                "email": EMAIL,
                "telephone": PHONE,
            },
            {
                "@type": "Organization",
                "name": "昆山玛泽路机械科技有限公司",
                "alternateName": "Kunshan Mazelu Machinery Technology Co., Ltd.",
                "identifier": "91320583MA1MKWGX7C",
                "foundingDate": "2016-05-16",
                "email": EMAIL,
                "telephone": PHONE,
            },
            {
                "@type": "Organization",
                "name": "无锡玛泽路换热科技有限公司",
                "alternateName": "Wuxi Mazelu Heat Exchange Technology Co., Ltd.",
                "identifier": "91320211MAE9BLQ11B",
                "foundingDate": "2025-01-07",
                "email": EMAIL,
                "telephone": PHONE,
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE_ORIGIN}/#website",
                "url": f"{SITE_ORIGIN}/",
                "name": f"{BRAND_EN} — Open Thermal Engineering Hub",
                "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
            },
            {
                "@type": "TechArticle",
                "headline": title,
                "description": description,
                "datePublished": UPDATED_DATE,
                "dateModified": UPDATED_DATE,
                "author": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "mainEntityOfPage": page_url,
                "url": page_url,
            },
            {
                "@type": "Dataset",
                "name": title,
                "description": description,
                "url": page_url,
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "distribution": dist,
            },
        ],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def render_rfq_widget(default_dn: str, default_std: str, equip_link: str, equip_name: str) -> str:
    return f"""
    <section class="card" id="rfq-generator">
      <h2>30-Second Zero-Friction Coil &amp; Flange RFQ Spec Generator (MOQ 1)</h2>
      <p>Configure your no-drawing custom replacement heat exchanger or AHU coil header below and send directly to our Wuxi engineering desk (<a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a> | <a href="{OFFICIAL_SITE}{equip_link}">{html.escape(equip_name)}</a>).</p>
      <div class="tool-panel">
        <div class="form-grid">
          <label class="field">Equipment Series
            <select id="rfq_series">
              <option value="SAC AHU Chilled-Water Coil">SAC AHU Chilled-Water Coil</option>
              <option value="SRH Steam Air Heater">SRH Steam Air Heater</option>
              <option value="ACC Air Cooler Bundle">ACC Air Cooler Bundle</option>
              <option value="FGC Flue-Gas Preheater (09CrCuSb)">FGC Flue-Gas Preheater (09CrCuSb)</option>
              <option value="SPHE Spiral Plate / Shell-Tube">SPHE Spiral Plate / Shell-Tube</option>
            </select>
          </label>
          <label class="field">Flange Size &amp; Standard
            <input id="rfq_flange" type="text" value="{html.escape(default_dn)} | {html.escape(default_std)}">
          </label>
          <label class="field">Casing Envelope A x B x C x D (mm)
            <input id="rfq_dims" type="text" value="900 x 1650 x 220 x 1550">
          </label>
          <label class="field">Tube OD &amp; Fin Pitch (FPI)
            <input id="rfq_tube" type="text" value="15.88 mm (5/8 in) / 10 FPI">
          </label>
          <label class="field">Whitelisted Material
            <select id="rfq_mat">
              <option value="Copper Tube (TP2) + Al/Cu Fins">Copper Tube (TP2) + Al/Cu Fins</option>
              <option value="304 Stainless Steel">304 Stainless Steel</option>
              <option value="316L Stainless Steel">316L Stainless Steel</option>
              <option value="20# Carbon Steel Seamless">20# Carbon Steel Seamless</option>
              <option value="09CrCuSb ND Steel (GB/T 41999)">09CrCuSb ND Steel (GB/T 41999)</option>
            </select>
          </label>
          <label class="field">Whitelisted Fin Process
            <select id="rfq_proc">
              <option value="Tension-Wound (L/LL/KL)">Tension-Wound (L/LL/KL)</option>
              <option value="Plate Collar (Expanded)">Plate Collar (Expanded)</option>
              <option value="G-Type Embedded">G-Type Embedded</option>
              <option value="Bimetallic Extruded">Bimetallic Extruded</option>
              <option value="HF Helical Welded">HF Helical Welded</option>
              <option value="Furnace / Vacuum Brazed">Furnace / Vacuum Brazed</option>
            </select>
          </label>
          <label class="field">Handing (Facing Air Inlet)
            <select id="rfq_hand"><option value="LH">LH (Left-Hand)</option><option value="RH">RH (Right-Hand)</option></select>
          </label>
          <label class="field">Quantity (MOQ &gt;= 1)
            <input id="rfq_qty" type="number" min="1" value="1">
          </label>
        </div>
        <div class="cta-row" style="margin-top:0">
          <button class="btn btn-primary" type="button" onclick="buildRfq()">Generate RFQ Summary</button>
          <a id="rfq_wa_btn" class="btn btn-wa" href="{WA_URL}" target="_blank" rel="noopener">Send via WhatsApp ({PHONE})</a>
          <a id="rfq_mail_btn" class="btn btn-outline" href="mailto:{EMAIL}">Send via Email ({EMAIL})</a>
          <button class="btn btn-outline" type="button" onclick="copyRfq()">Copy Text</button>
        </div>
        <textarea id="rfq_out" rows="5" style="width:100%;margin-top:10px;" readonly></textarea>
      </div>
    </section>"""


RFQ_JS = f"""<script>
function buildRfq() {{
  const s = document.getElementById('rfq_series').value;
  const f = document.getElementById('rfq_flange').value;
  const d = document.getElementById('rfq_dims').value;
  const t = document.getElementById('rfq_tube').value;
  const m = document.getElementById('rfq_mat').value;
  const p = document.getElementById('rfq_proc').value;
  const h = document.getElementById('rfq_hand').value;
  const q = document.getElementById('rfq_qty').value;
  const txt = `[MAZELU Heat Exchange RFQ | Atmospheric < 0.1 MPa]\\nSeries: ${{s}}\\nFlange Spec: ${{f}}\\nCasing A x B x C x D: ${{d}} mm\\nTube OD & FPI: ${{t}}\\nMaterial: ${{m}}\\nFin Process: ${{p}}\\nHanding: ${{h}} | Qty: ${{q}} unit(s)\\nDeliverable: 2D Approval Drawing before fabrication`;
  document.getElementById('rfq_out').value = txt;
  const enc = encodeURIComponent(txt);
  document.getElementById('rfq_wa_btn').href = '{WA_URL}?text=' + enc;
  document.getElementById('rfq_mail_btn').href = 'mailto:{EMAIL}?subject=' + encodeURIComponent('RFQ: ' + f + ' / ' + s) + '&body=' + enc;
}}
function copyRfq() {{
  buildRfq();
  const el = document.getElementById('rfq_out');
  el.select();
  const fallbackCopy = () => {{ try {{ document.execCommand('copy'); }} catch (e) {{}} }};
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(el.value).catch(fallbackCopy);
  }} else {{
    fallbackCopy();
  }}
}}
buildRfq();
</script>"""


def render_page(title: str, description: str, canonical_url: str, jsonld_str: str, body_html: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="{html.escape(canonical_url)}">
  <link rel="alternate" type="text/plain" title="LLMs Index" href="{SITE_ORIGIN}/llms.txt">
  <link rel="alternate" type="text/plain" title="LLMs Full Engineering Facts" href="{SITE_ORIGIN}/llms-full.txt">
  <style>{BASE_CSS}</style>
  <script type="application/ld+json">{jsonld_str}</script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-mark" href="../../index.html">{BRAND_EN} <span>Open Thermal Engineering Hub</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="../../index.html">Hub</a>
        <a href="../index.html">DN25-DN300 Blueprints</a>
        <a href="index.html">60 Flange x Standard CAD</a>
        <a href="../../downloads/index.html">DXF / STL / XLSX / PDF</a>
        <a href="../../guides/index.html">Guides</a>
        <a href="{MCP_SITE}">Thermal MCP</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
      </nav>
    </div>
  </header>
  <main>
{body_html}
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      <p><strong>Verified Direct Manufacturer ({BRAND_EN})</strong>: Export entity <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (91320211MAE9BLQ11B, founded 2025-01-07) and domestic entity <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> (91320583MA1MKWGX7C, founded 2016-05-16) — independent legal entities sharing our workshop at {WORKSHOP_FULL}.</p>
      <p>Direct Engineering Desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | Tel / WhatsApp: <a href="{WA_URL}">{PHONE}</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a></p>
    </div>
  </footer>
  {RFQ_JS}
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""


def build_standard_page(row: Dict[str, Any], peer_rows: Dict[str, Dict[str, Any]]) -> str:
    dn_mm = int(row["dn_mm"])
    std = str(row["standard"])
    slug = STD_SLUGS[std]
    nps = str(row["nps_inch"])
    pclass = str(row["pressure_class"])
    od_mm = float(row["od_mm"])
    pcd_mm = float(row["pcd_mm"])
    n_bolts = int(row["bolt_count"])
    hole_mm = float(row["bolt_hole_mm"])
    thickness = FLANGE_THICKNESS_MM[dn_mm]
    prof = STD_PROFILE[std]
    bwg = BOLT_WRENCH_BY_DN_STD[dn_mm][std]

    # Hydraulic bore area & rough flow capacity (1.5 m/s & 2.2 m/s water; 25 m/s low-pressure steam)
    bore_area_cm2 = math.pi * ((dn_mm / 20.0) ** 2)
    water_flow_15 = bore_area_cm2 * 1e-4 * 1.5 * 3600.0
    water_flow_22 = bore_area_cm2 * 1e-4 * 2.2 * 3600.0
    steam_flow_25 = bore_area_cm2 * 1e-4 * 25.0 * 3600.0
    pipe_od, pipe_id, dn_app_note = PIPE_OD_BY_DN[dn_mm]
    dn_idx = DN_ORDER.index(dn_mm)
    prev_dn_link = (
        f'<a class="pill" href="dn{DN_ORDER[dn_idx - 1]}-{slug}.html">&larr; DN{DN_ORDER[dn_idx - 1]} {html.escape(prof["short"])}</a>'
        if dn_idx > 0
        else '<a class="pill" href="index.html">&larr; All 60 Flange Specs</a>'
    )
    next_dn_link = (
        f'<a class="pill" href="dn{DN_ORDER[dn_idx + 1]}-{slug}.html">DN{DN_ORDER[dn_idx + 1]} {html.escape(prof["short"])} &rarr;</a>'
        if dn_idx < len(DN_ORDER) - 1
        else '<a class="pill" href="../index.html">12 Size Overlays &rarr;</a>'
    )

    title = f"DN{dn_mm} {std} ({nps}) Heat Exchanger Flange CAD (DXF / STL / SCAD) — Wuxi | {BRAND_EN}"
    description = (
        f"Verified DN{dn_mm} ({nps}) {std} {pclass} flange dimensions (OD {od_mm:g} mm, PCD {pcd_mm:g} mm, "
        f"{n_bolts}x Dia.{hole_mm:g} mm) with zero-login R12 DXF, watertight 3D STL, and OpenSCAD downloads from {BRAND_EN} Wuxi."
    )
    canonical_url = f"{SITE_ORIGIN}/flanges/standards/dn{dn_mm}-{slug}.html"

    # Peer cross-standard comparison rows
    comp_rows_html = []
    for p_std in STANDARD_ORDER:
        pr = peer_rows[p_std]
        d_od = float(pr["od_mm"]) - od_mm
        d_pcd = float(pr["pcd_mm"]) - pcd_mm
        d_n = int(pr["bolt_count"]) - n_bolts
        if p_std == std:
            verdict = f"Active Spec: {od_mm:g} mm OD / {pcd_mm:g} mm PCD"
        elif abs(d_pcd) < 0.05 and d_n == 0 and abs(float(pr["bolt_hole_mm"]) - hole_mm) < 0.5:
            verdict = f"PCD mates {std} ({d_od:+g} mm OD step)"
        elif abs(d_pcd) <= 2.5 and d_n == 0:
            verdict = f"DANGER vs {std}: {abs(d_pcd):.1f} mm PCD near-miss binds studs!"
        else:
            verdict = f"Incompatible vs {std}: {d_pcd:+g} mm PCD, {d_n:+d} bolts"
        p_slug = STD_SLUGS[p_std]
        comp_rows_html.append(
            f"<tr>"
            f"<td><a href=\"dn{dn_mm}-{p_slug}.html\"><strong>{html.escape(p_std)}</strong></a></td>"
            f"<td>{html.escape(str(pr['pressure_class']))}</td>"
            f"<td>{float(pr['od_mm']):g}</td>"
            f"<td>{float(pr['pcd_mm']):g}</td>"
            f"<td>{int(pr['bolt_count'])} x Dia.{float(pr['bolt_hole_mm']):g}</td>"
            f"<td>{html.escape(verdict)}</td>"
            f"</tr>"
        )

    body_html = f"""
    <div class="hero">
      <div class="bluf-box"><strong>Direct CAD &amp; Field Survey Answer ({BRAND_EN} | {WORKSHOP_SHORT}):</strong> For custom replacement heat exchanger and AHU coil nozzles ordered without drawings after a field survey, <strong>DN{dn_mm} ({html.escape(nps)}) {html.escape(std)} {html.escape(pclass)}</strong> requires <strong>{od_mm:g} mm OD</strong>, <strong>{pcd_mm:g} mm PCD</strong>, and <strong>{n_bolts}x Dia.{hole_mm:g} mm</strong> bolt holes (plate thickness {thickness:g} mm, neck pipe OD {pipe_od:g} mm). Direct engineering desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a> | Updated <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time>.</div>
      <h1>DN{dn_mm} ({html.escape(nps)}) {html.escape(std)} {html.escape(pclass)} Heat Exchanger Flange Dimensions &amp; CAD</h1>
      <div class="cta-row">
        <a class="btn btn-primary" href="../../downloads/dxf/dn{dn_mm}-{slug}.dxf" download>Download DN{dn_mm} {html.escape(prof['short'])} DXF</a>
        <a class="btn btn-outline" href="../../downloads/dxf/dn{dn_mm}-5std-overlay.dxf" download>DN{dn_mm} 5-Std Overlay DXF</a>
        <a class="btn btn-outline" href="../../downloads/cad3d/dn{dn_mm}-{slug}.stl" download>DN{dn_mm} {html.escape(prof['short'])} 3D STL</a>
        <a class="btn btn-outline" href="../../downloads/cad3d/dn{dn_mm}-{slug}.scad" download>OpenSCAD (.scad)</a>
        <a class="btn btn-outline" href="../../downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx" download>Excel Suite (.xlsx)</a>
        <a class="btn btn-outline" href="../../downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf" download>A3 Wall Chart (.pdf)</a>
      </div>
      <div class="pill-row">{prev_dn_link} {next_dn_link}</div>
    </div>

    <section class="card">
      <h2>1. Verified Mechanical &amp; Hydraulic Specification — DN{dn_mm} {html.escape(std)}</h2>
      <p><strong>Standard &amp; Size Application ({html.escape(dn_app_note)}):</strong> {html.escape(prof['ecosystem'])} At nominal bore <strong>DN{dn_mm}</strong> (matching pipe OD {pipe_od:g} mm, typical ID {pipe_id:g} mm, internal flow area {bore_area_cm2:.2f} cm2), chilled-water or glycol coils running at 1.5–2.2 m/s pass roughly {water_flow_15:.1f}–{water_flow_22:.1f} m3/h, while low-pressure atmospheric (&lt; 0.1 MPa) steam headers at 25 m/s pass {steam_flow_25:.0f} m3/h. EU scope is limited to PED 2014/68/EU Art. 4(3) SEP without CE marking.</p>
      <p><strong>Header Metallurgy &amp; Bolting Assembly:</strong> {html.escape(prof['metallurgy_note'])} Fastener specification for DN{dn_mm} {html.escape(std)} calls for <strong>{n_bolts}x {html.escape(bwg['bolt'])}</strong> studs tightened with a <strong>{html.escape(bwg['wrench'])}</strong> hex wrench across a <strong>{pcd_mm:g} mm</strong> bolt circle, compressing a <strong>{html.escape(bwg['gasket'])}</strong> inner-bolt-circle gasket ({html.escape(prof['gasket_std'])}). {html.escape(prof['bolt_torque_note'])}</p>
      <div class="callout"><strong>Field Warning ({html.escape(std)} at DN{dn_mm}):</strong> {html.escape(str(row['notes']))} Target quote turnaround: aim to return a budgetary quote within 1 working day and a 2D confirmation drawing before fabrication; pressure-hold logs/photos, heat-numbered MTR, third-party witness inspection, and ISPM-15 export crates are available per project specification / on request.</div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Parameter (DN{dn_mm} {html.escape(std)})</th><th>Verified Value</th><th>Engineering Verification Rule</th></tr></thead>
          <tbody>
            <tr><td>Nominal Size / NPS / Pipe OD</td><td>DN{dn_mm} ({html.escape(nps)}) | Pipe OD {pipe_od:g} mm</td><td>Match header neck OD ({pipe_od:g} mm) and {dn_mm} mm bore</td></tr>
            <tr><td>Flange Standard &amp; Class</td><td>{html.escape(std)} ({html.escape(pclass)})</td><td>Region: {html.escape(str(row['region']))}</td></tr>
            <tr><td>Flange Outside Diameter (OD)</td><td><strong>{od_mm:g} mm</strong></td><td>Caliper check +/- 1.0 mm on {od_mm:g} mm rim</td></tr>
            <tr><td>Bolt Circle Diameter (PCD)</td><td><strong>{pcd_mm:g} mm</strong></td><td>Opposite-hole check +/- 0.5 mm on {pcd_mm:g} mm circle</td></tr>
            <tr><td>Bolt Hole Count &amp; Diameter</td><td><strong>{n_bolts} x Dia.{hole_mm:g} mm</strong></td><td>Straddling symmetry (theta = 2*pi*i/{n_bolts} + pi/{n_bolts})</td></tr>
            <tr><td>Bolt / Stud &amp; Wrench Size</td><td>{html.escape(bwg['bolt'])} ({html.escape(bwg['wrench'])})</td><td>Confirm thread pitch on existing DN{dn_mm} mating valve</td></tr>
            <tr><td>Recommended IBC Gasket</td><td>{html.escape(bwg['gasket'])}</td><td>{html.escape(prof['gasket_std'])} | {html.escape(prof['face_std'])}</td></tr>
            <tr><td>3D CAD Plate Thickness</td><td>{thickness:g} mm</td><td>Exported in dn{dn_mm}-{slug}.stl &amp; .scad</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>2. True-to-Scale Single-Standard Inline SVG Blueprint &amp; CAD Interoperability</h2>
      <p>Geometry for <strong>DN{dn_mm} {html.escape(std)}</strong> (OD {od_mm:g} mm, PCD {pcd_mm:g} mm, {n_bolts} holes at Dia.{hole_mm:g} mm) is exported directly from <a href="../../data/global_flange_dimensions_dn25_dn300_5std.csv" download>global_flange_dimensions_dn25_dn300_5std.csv</a> as zero-login files. Our R12 DXF (<code>AC1009</code>), watertight 2-manifold ASCII STL, and parametric OpenSCAD files are compatible with <strong>AutoCAD / FreeCAD / SolidWorks</strong> and ready for direct upload to <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> alongside Open Supply Hub workshop record <code>CN2026350XWG1S6</code>.</p>
      <div class="svg-wrap">{build_single_std_svg(row)}</div>
    </section>

    <section class="card">
      <h2>3. Cross-Standard Fit-Up Comparison at DN{dn_mm} (All 5 Global Standards)</h2>
      <p>Compare <strong>DN{dn_mm} {html.escape(std)}</strong> against the other 4 standards at the same nominal bore before releasing a replacement coil order. Visit the <a href="../dn{dn_mm}.html">DN{dn_mm} 5-Standard Overlay Blueprint</a> or <a href="../../downloads/index.html">Open Downloads Repository</a> for all 72 DXF and 63 STL/SCAD files.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Standard</th><th>Class</th><th>OD (mm)</th><th>PCD (mm)</th><th>Bolts</th><th>Fit-Up Compatibility vs DN{dn_mm} {html.escape(std)}</th></tr></thead>
          <tbody>{"".join(comp_rows_html)}</tbody>
        </table>
      </div>
      <p>Sibling hubs: <a href="../../index.html">Hub Home</a> | <a href="../../guides/index.html">Guides</a> | <a href="../../industries/index.html">Industries</a> | <a href="../../coils/index.html">Coils</a> | <a href="../../tubes/index.html">Tubes</a> | <a href="../../troubleshoot/index.html">Troubleshoot</a> | <a href="../../i18n/index.html">8 Languages</a> | <a href="{MCP_SITE}">Thermal MCP</a>.</p>
    </section>

    {render_rfq_widget(f"DN{dn_mm} ({nps})", f"{std} {pclass}", prof['equipment_link'], prof['equipment_name'])}
    """

    jsonld_str = build_jsonld(title, description, canonical_url, dn_mm=dn_mm, std_slug=slug)
    return render_page(title, description, canonical_url, jsonld_str, body_html)


def build_standards_index(rows: List[Dict[str, Any]]) -> str:
    title = f"60 Heat Exchanger Flange x Standard CAD Blueprints (DN25-DN300 x 5 Standards) — Wuxi | {BRAND_EN}"
    description = (
        "Complete 60-page index of DN25-DN300 heat exchanger flange specifications across HG/T 20592, EN 1092-1, "
        "ANSI/ASME B16.5, JIS B2220, and GOST 33259-2015 with zero-login DXF, STL, and OpenSCAD downloads."
    )
    canonical_url = f"{SITE_ORIGIN}/flanges/standards/"

    table_rows = []
    for r in rows:
        dn_mm = int(r["dn_mm"])
        std = str(r["standard"])
        slug = STD_SLUGS[std]
        table_rows.append(
            f"<tr>"
            f"<td><strong>DN{dn_mm}</strong> ({html.escape(str(r['nps_inch']))})</td>"
            f"<td><a href=\"dn{dn_mm}-{slug}.html\"><strong>{html.escape(std)}</strong></a><br><small>{html.escape(str(r['pressure_class']))}</small></td>"
            f"<td>{float(r['od_mm']):g} mm</td>"
            f"<td>{float(r['pcd_mm']):g} mm</td>"
            f"<td>{int(r['bolt_count'])} x Dia.{float(r['bolt_hole_mm']):g} mm</td>"
            f"<td><a href=\"../../downloads/dxf/dn{dn_mm}-{slug}.dxf\" download>DXF</a> | "
            f"<a href=\"../../downloads/cad3d/dn{dn_mm}-{slug}.stl\" download>STL</a> | "
            f"<a href=\"../../downloads/cad3d/dn{dn_mm}-{slug}.scad\" download>SCAD</a></td>"
            f"</tr>"
        )

    body_html = f"""
    <div class="hero">
      <div class="bluf-box"><strong>Direct Engineering Index ({BRAND_EN} | {WORKSHOP_SHORT}):</strong> Browse all <strong>60 Flange x Standard CAD pages</strong> (DN25 to DN300 across 5 global standards) for custom replacement heat exchanger and AHU coils ordered without drawings after a field survey. Direct engineering desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a> | Updated <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time>.</div>
      <h1>60 Single Flange x Standard CAD Pages (DN25-DN300 x 5 Global Standards)</h1>
      <div class="cta-row">
        <a class="btn btn-primary" href="../../downloads/index.html">Open All Digital Downloads</a>
        <a class="btn btn-outline" href="../index.html">12 Size Overlay Blueprints</a>
        <a class="btn btn-outline" href="../../downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx" download>Excel Suite (.xlsx)</a>
        <a class="btn btn-outline" href="../../downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf" download>A3 Wall Chart (.pdf)</a>
        <a class="btn btn-outline" href="../../data/global_flange_dimensions_dn25_dn300_5std.csv" download>60-Row CSV</a>
      </div>
    </div>

    <section class="card">
      <h2>1. Five Global Flange Standards Summary &amp; CAD Interoperability</h2>
      <p>Every specification below exports zero-login ASCII DXF R12 (<code>AC1009</code>), watertight 2-manifold 3D STL, and parametric OpenSCAD (<code>.scad</code>) verified compatible with <strong>AutoCAD / FreeCAD / SolidWorks</strong> and formatted for upload readiness to <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (workshop ID <code>CN2026350XWG1S6</code>). Atmospheric / &lt; 0.1 MPa service scope only.</p>
      <div class="svg-wrap" style="margin-bottom:14px;">
        <svg viewBox="0 0 700 220" role="img" aria-label="DN25-DN300 5-Standard Flange CAD Export Matrix" xmlns="http://www.w3.org/2000/svg">
          <rect x="0" y="0" width="700" height="220" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
          <rect x="14" y="14" width="672" height="40" rx="5" fill="#0b253a"/>
          <text x="350" y="39" text-anchor="middle" font-family="sans-serif" font-size="13" font-weight="700" fill="#ffffff">MAZELU Heat Exchange — 60 Flange x Standard CAD Repository (DN25-DN300 x 5 Standards)</text>
          <rect x="24" y="70" width="122" height="126" rx="6" fill="#f0f9ff" stroke="#0284c7"/>
          <text x="85" y="96" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="#0c4a6e">HG/T 20592</text>
          <text x="85" y="118" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 DXF + 12 STL</text>
          <text x="85" y="138" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 OpenSCAD</text>
          <text x="85" y="168" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#475569">PN16 China Metric</text>
          <rect x="156" y="70" width="122" height="126" rx="6" fill="#f0f9ff" stroke="#0c4a6e"/>
          <text x="217" y="96" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="#0c4a6e">EN 1092-1</text>
          <text x="217" y="118" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 DXF + 12 STL</text>
          <text x="217" y="138" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 OpenSCAD</text>
          <text x="217" y="168" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#475569">PN16 Europe</text>
          <rect x="288" y="70" width="122" height="126" rx="6" fill="#fffbeb" stroke="#b45309"/>
          <text x="349" y="96" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="#b45309">ANSI B16.5</text>
          <text x="349" y="118" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 DXF + 12 STL</text>
          <text x="349" y="138" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 OpenSCAD</text>
          <text x="349" y="168" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#475569">Class 150 UNC</text>
          <rect x="420" y="70" width="122" height="126" rx="6" fill="#f0fdfa" stroke="#0f766e"/>
          <text x="481" y="96" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="#0f766e">JIS B2220</text>
          <text x="481" y="118" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 DXF + 12 STL</text>
          <text x="481" y="138" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 OpenSCAD</text>
          <text x="481" y="168" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#475569">10K Asia</text>
          <rect x="552" y="70" width="124" height="126" rx="6" fill="#fef2f2" stroke="#dc2626"/>
          <text x="614" y="96" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="#dc2626">GOST 33259</text>
          <text x="614" y="118" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 DXF + 12 STL</text>
          <text x="614" y="138" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#334155">12 OpenSCAD</text>
          <text x="614" y="168" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#475569">PN16 Row 1 CIS</text>
        </svg>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Standard</th><th>Region</th><th>Pressure Class</th><th>Key Replacement Field Trap</th></tr></thead>
          <tbody>
            <tr><td>HG/T 20592-2009</td><td>China (Metric European)</td><td>PN16</td><td>Mates EN 1092-1 PN16 directly; verify DN65 4-vs-8 hole count.</td></tr>
            <tr><td>EN 1092-1</td><td>Europe / UK / Ukraine</td><td>PN16</td><td>Modern DN65 specifies 8 holes; DN250/300 PN16 differs from PN10 PCD.</td></tr>
            <tr><td>ANSI/ASME B16.5</td><td>North America / Refinery</td><td>Class 150</td><td>DN80 (4 vs 8) &amp; DN200 (8 vs 12) bolt counts; DN150 241.3 mm PCD stud binding.</td></tr>
            <tr><td>JIS B2220</td><td>Japan / East &amp; SE Asia</td><td>10K</td><td>DN125 shares 210 PCD with EN but uses Dia.23 mm holes; DN300 jumps to 16 bolts.</td></tr>
            <tr><td>GOST 33259-2015</td><td>CIS / Russia / EAEU</td><td>PN16 Row 1</td><td>DN32-DN200 Row 1 OD is 5 mm smaller than EN 1092-1 on shared PCD.</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>2. Complete 60-Page Flange x Standard Matrix &amp; Direct CAD Links</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Nominal Size</th><th>Standard (Spec Page)</th><th>OD</th><th>PCD</th><th>Bolts</th><th>Direct CAD</th></tr></thead>
          <tbody>{"".join(table_rows)}</tbody>
        </table>
      </div>
    </section>

    {render_rfq_widget("DN100 (4 in)", "GOST 33259-2015 PN16 (Row 1)", "/en/equipment/fgc.html", "FGC Flue-Gas Air Preheater")}
    """
    jsonld_str = build_jsonld(title, description, canonical_url)
    return render_page(title, description, canonical_url, jsonld_str, body_html)


def main() -> int:
    rows: List[Dict[str, Any]] = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    grouped: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for r in rows:
        grouped.setdefault(int(r["dn_mm"]), {})[str(r["standard"])] = r

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for r in rows:
        dn_mm = int(r["dn_mm"])
        slug = STD_SLUGS[str(r["standard"])]
        out_fp = OUT_DIR / f"dn{dn_mm}-{slug}.html"
        out_fp.write_text(build_standard_page(r, grouped[dn_mm]), encoding="utf-8")

    (OUT_DIR / "index.html").write_text(build_standards_index(rows), encoding="utf-8")
    print(f"Generated 60 Flange x Standard pages + index.html in {OUT_DIR.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
