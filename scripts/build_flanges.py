#!/usr/bin/env python3
"""
Deterministic generator for MAZELU Heat Exchange single-size flange blueprint pages:
- /flanges/index.html
- /flanges/dn25.html .. /flanges/dn300.html (12 nominal sizes)

Reads canonical SSOT dataset: data/global_flange_dimensions_dn25_dn300_5std.json
Strictly adheres to SPEC.md §2 & §4.1 and passes ssot_veto_guard.py (0 VETO)
and industrial_geo_audit.py (>= 95/100).
"""
from __future__ import annotations

import html
import json
import math
import textwrap
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
FLANGES_DIR = ROOT / "flanges"

SITE_ORIGIN = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
SURVEY_KIT = f"{SITE_ORIGIN}/industrial-heat-exchanger-flange-and-survey-kit"
GAUGE_SITE = f"{SITE_ORIGIN}/dn100-five-standard-flange-gauge"
RTD_SITE = "https://industrial-heat-exchanger-flange-and-survey-kit.readthedocs.io/en/latest/"
UPDATED_DATE = "2026-12-22"

BRAND_EN = "MAZELU Heat Exchange"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"
WORKSHOP_SHORT = "Wuxi Hudai, China (CN2026350XWG1S6)"
WORKSHOP_FULL = "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (Open Supply Hub ID: CN2026350XWG1S6)"

DN_ORDER = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]

STANDARD_ORDER = [
    "HG/T 20592-2009",
    "EN 1092-1",
    "ANSI/ASME B16.5",
    "JIS B2220",
    "GOST 33259-2015",
]

STD_STYLES: Dict[str, Dict[str, str]] = {
    "HG/T 20592-2009": {
        "short": "HG/T 20592 PN16",
        "color": "#0284c7",
        "od_stroke_w": "3.6",
        "od_opacity": "0.45",
        "od_dash": "",
        "hole_stroke_w": "3.0",
        "hole_opacity": "0.38",
    },
    "EN 1092-1": {
        "short": "EN 1092-1 PN16",
        "color": "#0c4a6e",
        "od_stroke_w": "2.0",
        "od_opacity": "0.95",
        "od_dash": "",
        "hole_stroke_w": "1.6",
        "hole_opacity": "0.95",
    },
    "ANSI/ASME B16.5": {
        "short": "ANSI B16.5 Cl.150",
        "color": "#b45309",
        "od_stroke_w": "2.0",
        "od_opacity": "0.95",
        "od_dash": "8 4",
        "hole_stroke_w": "1.6",
        "hole_opacity": "0.95",
    },
    "JIS B2220": {
        "short": "JIS B2220 10K",
        "color": "#0f766e",
        "od_stroke_w": "2.0",
        "od_opacity": "0.95",
        "od_dash": "4 3",
        "hole_stroke_w": "1.6",
        "hole_opacity": "0.95",
    },
    "GOST 33259-2015": {
        "short": "GOST 33259 Row 1",
        "color": "#dc2626",
        "od_stroke_w": "2.0",
        "od_opacity": "0.95",
        "od_dash": "6 3",
        "hole_stroke_w": "1.6",
        "hole_opacity": "0.95",
    },
}

# 经过工程校验的各口径螺栓螺纹、扳手对边、IBC 垫片尺寸与标准特异性陷阱
BOLT_WRENCH_GASKET_BY_DN: Dict[int, Dict[str, Dict[str, str]]] = {
    25: {
        "HG/T 20592-2009": {"bolt": "M12", "wrench": "18 / 19 mm", "gasket": "34 × 71 mm (IBC)", "face_note": "RF Type B (Ø68 mm raised face); mates directly with EN/GOST."},
        "EN 1092-1": {"bolt": "M12", "wrench": "18 / 19 mm", "gasket": "34 × 71 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø68 × 2 mm); shared 85 mm PCD with HG/T and GOST."},
        "ANSI/ASME B16.5": {"bolt": '1/2"-13 UNC', "wrench": '7/8" (22.2 mm)', "gasket": "33 × 67 mm (B16.21)", "face_note": "1/16 in (1.6 mm) RF (Ø50.8 mm); 79.4 mm PCD does NOT mate EN/JIS."},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "35 × 74 mm (JIS 10K)", "face_note": "RF (Ø67 mm) or FF; largest 125 mm OD and 90 mm PCD in DN25 class."},
        "GOST 33259-2015": {"bolt": "M12", "wrench": "18 / 19 mm", "gasket": "33 × 71 mm (GOST 15180)", "face_note": "Execution B (Type 01/11); DN25 shares 115 mm OD and 85 mm PCD with EN."},
    },
    32: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "43 × 82 mm (IBC)", "face_note": "RF Type B (Ø78 mm); 140 mm OD vs GOST 135 mm."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "43 × 82 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø78 × 2 mm); 140 mm OD, 100 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '1/2"-13 UNC', "wrench": '7/8" (22.2 mm)', "gasket": "42 × 76 mm (B16.21)", "face_note": "1/16 in RF (Ø63.5 mm); compact 88.9 mm PCD will not bolt to metric flanges."},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "43 × 84 mm (JIS 10K)", "face_note": "RF (Ø76 mm); shares 135 mm OD with GOST and 100 mm PCD with EN, but Ø19 holes."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "42 × 82 mm (GOST 15180)", "face_note": "Row 1 OD = 135 mm (-5 mm vs EN 140 mm); bolt pattern mates EN 1092-1."},
    },
    40: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "49 × 92 mm (IBC)", "face_note": "RF Type B (Ø88 mm); 150 mm OD, 110 mm PCD."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "49 × 92 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø88 × 3 mm); 150 mm OD, 110 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '1/2"-13 UNC', "wrench": '7/8" (22.2 mm)', "gasket": "48 × 86 mm (B16.21)", "face_note": "1/16 in RF (Ø73.0 mm); 98.4 mm PCD is 11.6 mm tighter than EN."},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "49 × 89 mm (JIS 10K)", "face_note": "RF (Ø81 mm); 105 mm PCD sits halfway between EN (110) and ANSI (98.4)."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "48 × 92 mm (GOST 15180)", "face_note": "Row 1 OD = 145 mm (-5 mm vs EN 150 mm); check OD before mislabeling."},
    },
    50: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "61 × 107 mm (IBC)", "face_note": "RF Type B (Ø102 mm); 165 mm OD, 125 mm PCD."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "61 × 107 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø102 × 3 mm); 165 mm OD, 125 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "60 × 105 mm (B16.21)", "face_note": "1/16 in RF (Ø92.1 mm); 120.7 mm PCD is only 0.7 mm larger than JIS 120 mm."},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "61 × 104 mm (JIS 10K)", "face_note": "RF (Ø96 mm); 120.0 mm PCD vs ANSI 120.7 mm requires caliper + hole check."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "60 × 107 mm (GOST 15180)", "face_note": "Row 1 OD = 160 mm (-5 mm vs EN 165 mm); 125 mm PCD mates EN/HG."},
    },
    65: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "77 × 127 mm (IBC)", "face_note": "RF Type B (Ø122 mm); 4-hole standard in HG/T 20592 PN16."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "77 × 127 mm (EN 1514-1)", "face_note": "CRITICAL: Legacy EN/DIN used 4 holes; modern EN 1092-1 PN16 uses 8 holes on 145 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "73 × 124 mm (B16.21)", "face_note": "1/16 in RF (Ø104.8 mm); 139.7 mm PCD is 0.3 mm from JIS 140 mm — verify OD!"},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "77 × 124 mm (JIS 10K)", "face_note": "RF (Ø116 mm); 140.0 mm PCD vs ANSI 139.7 mm, but OD 175 mm vs ANSI 177.8 mm."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "76 × 127 mm (GOST 15180)", "face_note": "Row 1 OD = 180 mm (-5 mm vs EN 185 mm); typically 4 holes (check 8-hole mating valves)."},
    },
    80: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "89 × 142 mm (IBC)", "face_note": "RF Type B (Ø138 mm); 8 bolts on 160 mm PCD."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "89 × 142 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø138 × 3 mm); 8 bolts on 160 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "89 × 137 mm (B16.21)", "face_note": "CRITICAL: Only 4 bolts (vs 8 on EN/HG/JIS/GOST) on 152.4 mm PCD."},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "90 × 134 mm (JIS 10K)", "face_note": "RF (Ø126 mm); 8 bolts on 150 mm PCD — 10 mm smaller than EN 160 mm PCD."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "89 × 142 mm (GOST 15180)", "face_note": "Row 1 OD = 195 mm (-5 mm vs EN 200 mm); 8 bolts (legacy GOST 12820 had 4-hole variants)."},
    },
    100: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "115 × 162 mm (IBC)", "face_note": "RF Type B (Ø158 mm); 220 mm OD, 180 mm PCD, 8 holes."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "115 × 162 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø158 × 3 mm); 220 mm OD, 180 mm PCD, 8 holes."},
        "ANSI/ASME B16.5": {"bolt": '5/8"-11 UNC', "wrench": '1-1/16" (27.0 mm)', "gasket": "114 × 175 mm (B16.21)", "face_note": "1/16 in RF (Ø157.2 mm); 190.5 mm PCD is 10.5 mm wider than EN."},
        "JIS B2220": {"bolt": "M16", "wrench": "24 mm", "gasket": "115 × 159 mm (JIS 10K)", "face_note": "RF (Ø151 mm); 175 mm PCD & 210 mm OD — looks close to GOST 215 mm OD but will not bolt."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "114 × 162 mm (GOST 15180)", "face_note": "Row 1 OD = 215 mm (-5 mm vs EN 220 mm); 180 mm PCD mates EN 1092-1 directly."},
    },
    125: {
        "HG/T 20592-2009": {"bolt": "M16", "wrench": "24 mm", "gasket": "141 × 192 mm (IBC)", "face_note": "RF Type B (Ø188 mm); 250 mm OD, 210 mm PCD, Ø18 mm holes."},
        "EN 1092-1": {"bolt": "M16", "wrench": "24 mm", "gasket": "141 × 192 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø188 × 3 mm); 250 mm OD, 210 mm PCD, Ø18 mm holes."},
        "ANSI/ASME B16.5": {"bolt": '3/4"-10 UNC', "wrench": '1-1/4" (31.8 mm)', "gasket": "141 × 197 mm (B16.21)", "face_note": "1/16 in RF (Ø185.7 mm); 215.9 mm PCD and 254 mm OD — incompatible with metric."},
        "JIS B2220": {"bolt": "M20", "wrench": "30 mm", "gasket": "141 × 190 mm (JIS 10K)", "face_note": "RF (Ø182 mm); shares 250 mm OD & 210 mm PCD with EN, but steps up to Ø23 mm holes (M20)."},
        "GOST 33259-2015": {"bolt": "M16", "wrench": "24 mm", "gasket": "140 × 192 mm (GOST 15180)", "face_note": "Row 1 OD = 245 mm (-5 mm vs EN 250 mm); 210 mm PCD mates EN/HG."},
    },
    150: {
        "HG/T 20592-2009": {"bolt": "M20", "wrench": "30 mm", "gasket": "169 × 218 mm (IBC)", "face_note": "RF Type B (Ø212 mm); 285 mm OD, 240 mm PCD."},
        "EN 1092-1": {"bolt": "M20", "wrench": "30 mm", "gasket": "169 × 218 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø212 × 3 mm); 285 mm OD, 240 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '3/4"-10 UNC', "wrench": '1-1/4" (31.8 mm)', "gasket": "168 × 222 mm (B16.21)", "face_note": "TRAP: 241.3 mm PCD is only 1.3 mm wider than EN/JIS/GOST 240 mm — causes severe stud binding!"},
        "JIS B2220": {"bolt": "M20", "wrench": "30 mm", "gasket": "166 × 220 mm (JIS 10K)", "face_note": "RF (Ø212 mm); 280 mm OD & 240 mm PCD with Ø23 mm holes (M20)."},
        "GOST 33259-2015": {"bolt": "M20", "wrench": "30 mm", "gasket": "168 × 218 mm (GOST 15180)", "face_note": "Row 1 OD = 280 mm (-5 mm vs EN 285 mm); 240 mm PCD mates EN/HG."},
    },
    200: {
        "HG/T 20592-2009": {"bolt": "M20", "wrench": "30 mm", "gasket": "220 × 273 mm (IBC)", "face_note": "RF Type B (Ø268 mm); 12 bolts on 295 mm PCD."},
        "EN 1092-1": {"bolt": "M20", "wrench": "30 mm", "gasket": "220 × 273 mm (EN 1514-1)", "face_note": "RF Type B1 (Ø268 × 3 mm); 12 bolts on 295 mm PCD."},
        "ANSI/ASME B16.5": {"bolt": '3/4"-10 UNC', "wrench": '1-1/4" (31.8 mm)', "gasket": "219 × 279 mm (B16.21)", "face_note": "CRITICAL: Only 8 bolts on 298.5 mm PCD vs 12 bolts on EN/HG/JIS/GOST."},
        "JIS B2220": {"bolt": "M20", "wrench": "30 mm", "gasket": "218 × 270 mm (JIS 10K)", "face_note": "RF (Ø262 mm); 12 bolts on 290 mm PCD (5 mm smaller than EN 295 mm)."},
        "GOST 33259-2015": {"bolt": "M20", "wrench": "30 mm", "gasket": "219 × 273 mm (GOST 15180)", "face_note": "Row 1 OD = 335 mm (-5 mm vs EN 340 mm); 12 bolts on 295 mm PCD."},
    },
    250: {
        "HG/T 20592-2009": {"bolt": "M24", "wrench": "36 mm", "gasket": "274 × 329 mm (IBC)", "face_note": "RF Type B (Ø320 mm); PN16 PCD = 355 mm (PN10 is 350 mm)."},
        "EN 1092-1": {"bolt": "M24", "wrench": "36 mm", "gasket": "274 × 329 mm (EN 1514-1)", "face_note": "CRITICAL: PN16 uses 355 mm PCD & Ø26 holes; PN10 uses 350 mm PCD & Ø22 holes."},
        "ANSI/ASME B16.5": {"bolt": '7/8"-9 UNC', "wrench": '1-7/16" (36.5 mm)', "gasket": "273 × 340 mm (B16.21)", "face_note": "1/16 in RF (Ø323.8 mm); 362.0 mm PCD (7 mm larger than EN/JIS)."},
        "JIS B2220": {"bolt": "M22", "wrench": "32 / 34 mm", "gasket": "269 × 332 mm (JIS 10K)", "face_note": "RF (Ø324 mm); shares 355 mm PCD & 12 bolts with EN PN16, but OD = 400 mm & M22 studs."},
        "GOST 33259-2015": {"bolt": "M24", "wrench": "36 mm", "gasket": "273 × 329 mm (GOST 15180)", "face_note": "At DN250, GOST Row 1 OD = 405 mm (matches EN 1092-1 PN16); verify PN16 vs PN10 350 mm PCD."},
    },
    300: {
        "HG/T 20592-2009": {"bolt": "M24", "wrench": "36 mm", "gasket": "325 × 384 mm (IBC)", "face_note": "RF Type B (Ø378 mm); 12 bolts on 410 mm PCD (PN16)."},
        "EN 1092-1": {"bolt": "M24", "wrench": "36 mm", "gasket": "325 × 384 mm (EN 1514-1)", "face_note": "CRITICAL: PN16 = 410 mm PCD (Ø26 mm, M24); PN10 = 400 mm PCD (Ø22 mm, M20)."},
        "ANSI/ASME B16.5": {"bolt": '7/8"-9 UNC', "wrench": '1-7/16" (36.5 mm)', "gasket": "324 × 410 mm (B16.21)", "face_note": "1/16 in RF (Ø381.0 mm); 482.6 mm OD & 431.8 mm PCD — unmistakable on tape measure."},
        "JIS B2220": {"bolt": "M22", "wrench": "32 / 34 mm", "gasket": "320 × 377 mm (JIS 10K)", "face_note": "CRITICAL: 300A 10K jumps to 16 bolts on 400 mm PCD (445 mm OD) vs 12 bolts on EN/ANSI."},
        "GOST 33259-2015": {"bolt": "M24", "wrench": "36 mm", "gasket": "324 × 384 mm (GOST 15180)", "face_note": "At DN300, GOST Row 1 OD = 460 mm (matches EN 1092-1 PN16); 12 bolts on 410 mm PCD."},
    },
}

TRAP_CALLOUT_BY_DN: Dict[int, Dict[str, str]] = {
    25: {
        "title": "DN25 (1\" / 25A) FIELD TRAP",
        "body": "EN/HG/GOST share 115 mm OD & 85 mm PCD (4×Ø14). ANSI 1\" shrinks to 79.4 mm PCD; JIS 25A widens to 125 mm OD / 90 mm PCD.",
        "verdict": "EN/HG/GOST mate cleanly; ANSI & JIS do NOT interchange.",
    },
    32: {
        "title": "DN32 (1-1/4\" / 32A) FIELD TRAP",
        "body": "GOST Row 1 OD is 135 mm (-5 mm vs EN 140 mm) while keeping 100 mm PCD. JIS 32A also has 135 mm OD / 100 mm PCD, but larger Ø19 holes.",
        "verdict": "Measure hole Ø (18 vs 19 mm) to separate GOST from JIS.",
    },
    40: {
        "title": "DN40 (1-1/2\" / 40A) FIELD TRAP",
        "body": "GOST Row 1 OD is 145 mm (-5 mm vs EN 150 mm) on 110 mm PCD. JIS 40A drops to 105 mm PCD; ANSI 1-1/2\" drops to 98.4 mm PCD.",
        "verdict": "5 mm OD step separates GOST from EN; PCD separates JIS/ANSI.",
    },
    50: {
        "title": "DN50 (2\" / 50A) FIELD TRAP",
        "body": "ANSI 2\" (120.7 mm PCD) and JIS 50A (120.0 mm PCD) sit only 0.7 mm apart, while GOST Row 1 OD (160 mm) is 5 mm below EN (165 mm).",
        "verdict": "Use OD (152.4 vs 155 vs 160 vs 165 mm) to lock standard.",
    },
    65: {
        "title": "DN65 (2-1/2\" / 65A) 4-VS-8 HOLE TRAP",
        "body": "Modern EN 1092-1 PN16 specifies 8 bolts on 145 mm PCD, whereas legacy DIN/HG/GOST use 4 bolts. ANSI (139.7 mm) & JIS (140 mm) differ by 0.3 mm PCD.",
        "verdict": "ALWAYS count 4 vs 8 holes physically on DN65 PN16 coils.",
    },
    80: {
        "title": "DN80 (3\" / 80A) 4-VS-8 BOLT TRAP",
        "body": "ANSI 3\" Class 150 has ONLY 4 bolts (152.4 mm PCD) vs 8 bolts on EN/HG/GOST (160 mm PCD) and JIS 80A (150 mm PCD). GOST OD = 195 mm (-5 mm).",
        "verdict": "4 vs 8 bolt count catches ANSI immediately; check 150 vs 160 PCD.",
    },
    100: {
        "title": "DN100 (4\" / 100A) CLASSIC 5-STD TRAP",
        "body": "All 5 standards use 8 bolts! GOST Row 1 OD = 215 mm (-5 mm vs EN 220 mm) on 180 mm PCD. JIS 100A = 175 mm PCD; ANSI 4\" = 190.5 mm PCD.",
        "verdict": "215 vs 220 mm OD proves GOST vs EN; 175/180/190.5 PCD never mix.",
    },
    125: {
        "title": "DN125 (5\" / 125A) HOLE-SIZE TRAP",
        "body": "JIS 125A shares 250 mm OD & 210 mm PCD with EN/HG, but uses Ø23 mm holes (M20) vs Ø18 mm (M16). GOST Row 1 OD = 245 mm (-5 mm vs EN).",
        "verdict": "Check hole Ø (18 vs 23 mm) and OD (245 vs 250 vs 254 mm).",
    },
    150: {
        "title": "DN150 (6\" / 150A) 1.3 MM PCD TRAP",
        "body": "ANSI 6\" PCD (241.3 mm) is only 1.3 mm wider than EN/HG/GOST/JIS (240.0 mm), causing stud binding if misordered. GOST/JIS OD = 280 mm vs EN 285 mm.",
        "verdict": "Measure PCD to 0.5 mm and OD (279.4 vs 280 vs 285 mm).",
    },
    200: {
        "title": "DN200 (8\" / 200A) 8-VS-12 BOLT TRAP",
        "body": "ANSI 8\" Class 150 has 8 bolts (298.5 mm PCD) vs 12 bolts on EN/HG/GOST (295 mm) and JIS (290 mm). GOST Row 1 OD = 335 mm (-5 mm vs EN 340 mm).",
        "verdict": "Count 8 vs 12 bolts first; then verify 290 vs 295 mm PCD.",
    },
    250: {
        "title": "DN250 (10\" / 250A) PN16-VS-PN10 TRAP",
        "body": "EN/HG/GOST PN16 use 355 mm PCD (Ø26 holes), NEVER PN10's 350 mm PCD (Ø22). JIS 250A shares 355 mm PCD on 400 mm OD; ANSI jumps to 362.0 mm PCD.",
        "verdict": "Confirm 355 vs 350 mm PCD and hole Ø (25 vs 25.4 vs 26 mm).",
    },
    300: {
        "title": "DN300 (12\" / 300A) JIS 16-BOLT TRAP",
        "body": "JIS 300A 10K jumps to 16 bolts on 400 mm PCD (445 mm OD), while EN/HG/GOST PN16 use 12 bolts on 410 mm PCD (PN10 is 400 mm) and ANSI uses 431.8 mm.",
        "verdict": "16 bolts = JIS 10K; 12 bolts on 400 PCD = EN PN10 (not PN16 410).",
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
  letter-spacing: 0.01em;
}
.brand-mark span { color: #7dd3fc; font-weight: 500; font-size: 0.9rem; margin-left: 6px; }
nav.top-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.88rem;
}
nav.top-nav a {
  color: #e0f2fe;
  text-decoration: none;
  padding: 4px 8px;
  border-radius: 5px;
}
nav.top-nav a:hover { background: rgba(255,255,255,0.12); color: #fff; }
main {
  padding: 26px 20px 56px;
}
.breadcrumb {
  font-size: 0.86rem;
  color: var(--muted);
  margin-bottom: 12px;
}
.breadcrumb a { color: var(--brand); text-decoration: none; }
.breadcrumb a:hover { text-decoration: underline; }
.hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 5px solid var(--brand);
  border-radius: 10px;
  padding: 24px 26px;
  margin-bottom: 22px;
}
.hero h1 { margin: 0 0 10px; font-size: 1.72rem; line-height: 1.3; color: #0b253a; }
.meta-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  font-size: 0.86rem;
  color: var(--muted);
  margin-bottom: 14px;
}
.bluf-box {
  background: #f0f9ff;
  border: 1px solid #bae6fd;
  border-radius: 8px;
  padding: 14px 16px;
  margin: 14px 0 0;
  font-size: 0.96rem;
}
.cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
}
.btn {
  display: inline-block;
  padding: 9px 15px;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.9rem;
  text-decoration: none;
  cursor: pointer;
  border: 1px solid transparent;
}
.btn-primary { background: var(--brand); color: #fff; }
.btn-primary:hover { background: #075985; }
.btn-wa { background: #15803d; color: #fff; }
.btn-wa:hover { background: #166534; }
.btn-outline { background: #fff; color: var(--brand); border-color: var(--brand); }
.btn-outline:hover { background: #f0f9ff; }
section.card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 22px 24px;
  margin-bottom: 20px;
}
section.card h2 {
  margin-top: 0;
  font-size: 1.28rem;
  color: #0b253a;
  border-bottom: 1px solid var(--line);
  padding-bottom: 8px;
}
section.card h3 { font-size: 1.05rem; color: var(--brand); margin: 16px 0 8px; }
.badge {
  display: inline-block;
  font-size: 0.76rem;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 4px;
  background: #e0f2fe;
  color: #0369a1;
  margin-right: 6px;
}
.badge-warn { background: #fef3c7; color: #92400e; }
.badge-ok { background: #dcfce7; color: #166534; }
.table-wrap { overflow-x: auto; margin: 12px 0; }
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
th, td {
  border: 1px solid var(--line);
  padding: 8px 10px;
  text-align: left;
  vertical-align: top;
}
th { background: #f1f5f9; font-weight: 700; color: #0f172a; }
tr:nth-child(even) td { background: #fbfdff; }
.callout {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-radius: 8px;
  padding: 13px 15px;
  margin: 14px 0;
  font-size: 0.92rem;
}
.svg-wrap {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 10px;
  overflow-x: auto;
}
.svg-wrap svg {
  width: 100%;
  height: auto;
  max-width: 780px;
  display: block;
  margin: 0 auto;
}
.tool-panel {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 18px;
  margin: 12px 0;
}
.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}
label.field { display: flex; flex-direction: column; gap: 4px; font-size: 0.86rem; font-weight: 600; color: #334155; }
input, select {
  padding: 8px 10px;
  border: 1px solid #94a3b8;
  border-radius: 6px;
  font-size: 0.94rem;
  background: #fff;
}
.dn-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 12px 0;
}
.dn-pill {
  display: inline-block;
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid var(--line);
  background: #f8fafc;
  color: var(--brand);
  text-decoration: none;
  font-size: 0.86rem;
  font-weight: 600;
}
.dn-pill.active, .dn-pill:hover {
  background: var(--brand);
  color: #fff;
  border-color: var(--brand);
}
.prev-next {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
  margin-top: 14px;
}
footer.site-footer {
  background: #0f172a;
  color: #cbd5e1;
  padding: 26px 20px;
  font-size: 0.88rem;
}
footer.site-footer a { color: #7dd3fc; text-decoration: none; }
footer.site-footer a:hover { text-decoration: underline; }
"""


def fmt_num(val: float) -> str:
    return f"{val:g}"


def wrap_svg_lines(text: str, max_chars: int = 38, max_lines: int = 5) -> List[str]:
    lines = textwrap.wrap(text, width=max_chars)
    if len(lines) > max_lines:
        lines = lines[: max_lines - 1] + [" ".join(lines[max_lines - 1 :])[: max_chars - 3] + "..."]
    return lines


def build_svg_blueprint(dn_mm: int, rows_by_std: Dict[str, Dict[str, Any]]) -> str:
    cx = 250.0
    cy = 260.0
    max_od = max(float(r["od_mm"]) for r in rows_by_std.values())
    scale = 370.0 / max_od
    r_bore = (dn_mm / 2.0) * scale

    en_row = rows_by_std["EN 1092-1"]
    gost_row = rows_by_std["GOST 33259-2015"]
    jis_row = rows_by_std["JIS B2220"]
    ansi_row = rows_by_std["ANSI/ASME B16.5"]

    en_od = float(en_row["od_mm"])
    gost_od = float(gost_row["od_mm"])
    has_gost_5mm = abs((en_od - gost_od) - 5.0) < 1e-6

    svg_parts: List[str] = []
    svg_parts.append(
        f'<svg viewBox="0 0 780 520" role="img" '
        f'aria-labelledby="svg-title-dn{dn_mm} svg-desc-dn{dn_mm}" '
        f'data-dn="DN{dn_mm}" data-dn-mm="{dn_mm}" '
        f'data-cx="250" data-cy="260" '
        f'data-max-od="{max_od:g}" data-scale="{scale:.6f}" '
        f'xmlns="http://www.w3.org/2000/svg">'
    )
    svg_parts.append(
        f'<title id="svg-title-dn{dn_mm}">DN{dn_mm} ({html.escape(ansi_row["nps_inch"])} / {html.escape(jis_row["nps_inch"])}) Five-Standard Flange True-to-Scale Overlay Blueprint | {BRAND_EN}</title>'
    )
    svg_parts.append(
        f'<desc id="svg-desc-dn{dn_mm}">Scaled concentric engineering drawing centered at (250, 260) with scale {scale:.6f} px/mm comparing HG/T 20592-2009, EN 1092-1, ANSI/ASME B16.5, JIS B2220, and GOST 33259-2015 OD, PCD, bolt count, and hole diameters.</desc>'
    )

    # Background canvas + drawing frame
    svg_parts.append('<rect x="0" y="0" width="780" height="520" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>')
    svg_parts.append('<rect x="14" y="14" width="462" height="492" rx="6" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>')
    # Crosshair centerlines
    svg_parts.append('<line x1="36" y1="260" x2="464" y2="260" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="6 4"/>')
    svg_parts.append('<line x1="250" y1="56" x2="250" y2="464" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="6 4"/>')

    # Nominal bore circle
    svg_parts.append(
        f'<circle class="bore-ring" cx="250" cy="260" r="{r_bore:.3f}" '
        f'data-dn-mm="{dn_mm}" fill="#f1f5f9" stroke="#475569" stroke-width="1.5"/>'
    )

    # 5 independent standard groups
    for std in STANDARD_ORDER:
        r = rows_by_std[std]
        st = STD_STYLES[std]
        od_mm = float(r["od_mm"])
        pcd_mm = float(r["pcd_mm"])
        bolt_count = int(r["bolt_count"])
        hole_mm = float(r["bolt_hole_mm"])

        r_od = (od_mm / 2.0) * scale
        r_pcd = (pcd_mm / 2.0) * scale
        r_hole = (hole_mm / 2.0) * scale

        od_dash_attr = f' stroke-dasharray="{st["od_dash"]}"' if st["od_dash"] else ""

        svg_parts.append(
            f'<g class="flange-std" data-std="{html.escape(std)}" '
            f'data-od-mm="{od_mm:g}" data-pcd-mm="{pcd_mm:g}" '
            f'data-bolt-count="{bolt_count}" data-hole-mm="{hole_mm:g}">'
        )
        svg_parts.append(
            f'  <circle class="od-ring" cx="250" cy="260" r="{r_od:.3f}" '
            f'fill="none" stroke="{st["color"]}" stroke-width="{st["od_stroke_w"]}" '
            f'stroke-opacity="{st["od_opacity"]}"{od_dash_attr}/>'
        )
        svg_parts.append(
            f'  <circle class="pcd-ring" cx="250" cy="260" r="{r_pcd:.3f}" '
            f'fill="none" stroke="{st["color"]}" stroke-width="1.2" '
            f'stroke-dasharray="7 3 2 3" stroke-opacity="0.78"/>'
        )
        for i in range(bolt_count):
            theta = (2.0 * math.pi * i / bolt_count) + (math.pi / bolt_count)
            bx = cx + r_pcd * math.cos(theta)
            by = cy + r_pcd * math.sin(theta)
            svg_parts.append(
                f'  <circle class="bolt-hole" cx="{bx:.3f}" cy="{by:.3f}" r="{r_hole:.3f}" '
                f'fill="{st["color"]}" fill-opacity="0.06" stroke="{st["color"]}" '
                f'stroke-width="{st["hole_stroke_w"]}" stroke-opacity="{st["hole_opacity"]}"/>'
            )
        svg_parts.append("</g>")

    # Bore label centered cleanly
    bore_font = "11" if dn_mm <= 32 else "12"
    svg_parts.append(
        f'<text x="250" y="256" text-anchor="middle" font-family="sans-serif" font-size="{bore_font}" font-weight="700" fill="#0f172a">DN{dn_mm}</text>'
    )
    svg_parts.append(
        f'<text x="250" y="272" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#475569">Bore {dn_mm} mm</text>'
    )

    # Top GOST 5 mm OD delta leader callout (or parity note on DN25/DN250/DN300)
    theta_leader = -math.pi / 4.0  # upper-right 45 deg
    if has_gost_5mm:
        r_g = (gost_od / 2.0) * scale
        r_e = (en_od / 2.0) * scale
        gx = cx + r_g * math.cos(theta_leader)
        gy = cy + r_g * math.sin(theta_leader)
        ex = cx + r_e * math.cos(theta_leader)
        ey = cy + r_e * math.sin(theta_leader)
        lx, ly = 368.0, 52.0
        svg_parts.append(
            f'<line x1="{gx:.2f}" y1="{gy:.2f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#dc2626" stroke-width="1.4"/>'
        )
        svg_parts.append(f'<circle cx="{gx:.2f}" cy="{gy:.2f}" r="3.2" fill="#dc2626"/>')
        svg_parts.append(f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="3.2" fill="#0c4a6e"/>')
        svg_parts.append('<rect x="24" y="22" width="352" height="30" rx="5" fill="#fef2f2" stroke="#fca5a5" stroke-width="1"/>')
        svg_parts.append(
            f'<text x="34" y="41" font-family="sans-serif" font-size="11.5" font-weight="700" fill="#991b1b">'
            f'GOST Row 1 OD = {gost_od:g} mm (-5 mm vs EN {en_od:g} mm)</text>'
        )
    else:
        r_g = (gost_od / 2.0) * scale
        gx = cx + r_g * math.cos(theta_leader)
        gy = cy + r_g * math.sin(theta_leader)
        svg_parts.append(
            f'<line x1="{gx:.2f}" y1="{gy:.2f}" x2="362.0" y2="52.0" stroke="#0c4a6e" stroke-width="1.2" stroke-dasharray="3 2"/>'
        )
        svg_parts.append(f'<circle cx="{gx:.2f}" cy="{gy:.2f}" r="3.0" fill="#0c4a6e"/>')
        svg_parts.append('<rect x="24" y="22" width="352" height="30" rx="5" fill="#f0f9ff" stroke="#bae6fd" stroke-width="1"/>')
        svg_parts.append(
            f'<text x="34" y="41" font-family="sans-serif" font-size="11.5" font-weight="700" fill="#0c4a6e">'
            f'GOST Row 1 OD = EN 1092-1 OD = {gost_od:g} mm (Check PCD/Bolts)</text>'
        )

    # Bottom scale footer bar inside left canvas
    svg_parts.append('<rect x="24" y="468" width="442" height="28" rx="4" fill="#ffffff" stroke="#e2e8f0" stroke-width="1"/>')
    svg_parts.append(
        f'<text x="245" y="486" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#334155">'
        f'True-to-Scale 2D Overlay | Max OD = {max_od:g} mm | Scale = {scale:.4f} px/mm | Straddling Bolt Pattern</text>'
    )

    # Right Panel (x = 490..765)
    svg_parts.append('<rect x="490" y="14" width="276" height="492" rx="6" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')
    svg_parts.append('<rect x="490" y="14" width="276" height="44" rx="6" fill="#0b253a"/>')
    svg_parts.append(
        f'<text x="504" y="34" font-family="sans-serif" font-size="12.5" font-weight="700" fill="#ffffff">'
        f'DN{dn_mm} ({html.escape(ansi_row["nps_inch"])} / {html.escape(jis_row["nps_inch"])}) LEGEND</text>'
    )
    svg_parts.append(
        f'<text x="504" y="49" font-family="sans-serif" font-size="10" fill="#bae6fd">'
        f'OD / PCD / Holes × Ø (mm) — 5 Standards</text>'
    )

    y_cursor = 72
    for std in STANDARD_ORDER:
        r = rows_by_std[std]
        st = STD_STYLES[std]
        dash_attr = f' stroke-dasharray="{st["od_dash"]}"' if st["od_dash"] else ""
        svg_parts.append(
            f'<rect x="500" y="{y_cursor}" width="256" height="44" rx="5" fill="#ffffff" stroke="#e2e8f0" stroke-width="1"/>'
        )
        svg_parts.append(
            f'<line x1="510" y1="{y_cursor + 16}" x2="534" y2="{y_cursor + 16}" '
            f'stroke="{st["color"]}" stroke-width="{st["od_stroke_w"]}" stroke-opacity="{st["od_opacity"]}"{dash_attr}/>'
        )
        svg_parts.append(
            f'<circle cx="522" cy="{y_cursor + 31}" r="4.5" fill="none" stroke="{st["color"]}" stroke-width="1.5"/>'
        )
        svg_parts.append(
            f'<text x="544" y="{y_cursor + 18}" font-family="sans-serif" font-size="11.5" font-weight="700" fill="#0f172a">'
            f'{html.escape(st["short"])}</text>'
        )
        svg_parts.append(
            f'<text x="544" y="{y_cursor + 35}" font-family="sans-serif" font-size="10.5" fill="#334155">'
            f'OD {float(r["od_mm"]):g} | PCD {float(r["pcd_mm"]):g} | {int(r["bolt_count"])}×Ø{float(r["bolt_hole_mm"]):g}</text>'
        )
        y_cursor += 50

    # Size-specific trap callout box in right panel (y = 328..496)
    trap = TRAP_CALLOUT_BY_DN[dn_mm]
    svg_parts.append('<rect x="500" y="328" width="256" height="168" rx="6" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.2"/>')
    svg_parts.append(
        f'<text x="512" y="348" font-family="sans-serif" font-size="11" font-weight="700" fill="#92400e">'
        f'{html.escape(trap["title"])}</text>'
    )
    body_lines = wrap_svg_lines(trap["body"], max_chars=38, max_lines=5)
    ty = 368
    for line in body_lines:
        svg_parts.append(
            f'<text x="512" y="{ty}" font-family="sans-serif" font-size="10.2" fill="#1e293b">{html.escape(line)}</text>'
        )
        ty += 16
    verdict_lines = wrap_svg_lines("Rule: " + trap["verdict"], max_chars=37, max_lines=2)
    ty = max(ty + 6, 458)
    for vline in verdict_lines:
        svg_parts.append(
            f'<text x="512" y="{ty}" font-family="sans-serif" font-size="10.2" font-weight="700" fill="#0c4a6e">{html.escape(vline)}</text>'
        )
        ty += 15

    svg_parts.append("</svg>")
    return "\n".join(svg_parts)


def build_jsonld_dn(dn_mm: int, nps: str, jis_a: str, description: str) -> str:
    page_url = f"{SITE_ORIGIN}/flanges/dn{dn_mm}.html"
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
                "headline": f"DN{dn_mm} ({nps} / {jis_a}) Five-Standard Heat Exchanger Flange Dimensions & True-to-Scale SVG Blueprint — Wuxi | {BRAND_EN}",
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
                "name": f"DN{dn_mm} ({nps} / {jis_a}) Five-Standard Heat Exchanger Flange Dimension Dataset",
                "description": f"Verified OD, PCD, bolt count, and bolt-hole dimensions for DN{dn_mm} across HG/T 20592-2009 PN16, EN 1092-1 PN16, ANSI/ASME B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1.",
                "url": page_url,
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "distribution": [
                    {
                        "@type": "DataDownload",
                        "encodingFormat": "text/csv",
                        "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv",
                    },
                    {
                        "@type": "DataDownload",
                        "encodingFormat": "application/json",
                        "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.json",
                    },
                ],
            },
        ],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def build_jsonld_index() -> str:
    page_url = f"{SITE_ORIGIN}/flanges/"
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
                "headline": f"DN25–DN300 (1\"–12\") Five-Standard Heat Exchanger Flange Blueprint Index — Wuxi | {BRAND_EN}",
                "description": "Index of 12 single-size true-to-scale SVG flange blueprint pages comparing HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220, and GOST 33259-2015.",
                "datePublished": UPDATED_DATE,
                "dateModified": UPDATED_DATE,
                "author": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "mainEntityOfPage": page_url,
                "url": page_url,
            },
            {
                "@type": "Dataset",
                "name": "Global DN25–DN300 Five-Standard Heat Exchanger Flange Dimensions (60 Records)",
                "description": "60 verified dimensional records across 12 nominal sizes (DN25 to DN300) comparing HG/T 20592-2009 PN16, EN 1092-1 PN16, ANSI/ASME B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1.",
                "url": page_url,
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "distribution": [
                    {
                        "@type": "DataDownload",
                        "encodingFormat": "text/csv",
                        "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv",
                    },
                    {
                        "@type": "DataDownload",
                        "encodingFormat": "application/json",
                        "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.json",
                    },
                ],
            },
        ],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def render_shell(
    title: str,
    description: str,
    canonical_url: str,
    jsonld_str: str,
    body_html: str,
    extra_js: str = "",
) -> str:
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
      <a class="brand-mark" href="{SITE_ORIGIN}/">{BRAND_EN} <span>Open Thermal Engineering Hub</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="{SITE_ORIGIN}/">Hub</a>
        <a href="{SITE_ORIGIN}/flanges/">DN25–DN300 Blueprints</a>
        <a href="{SITE_ORIGIN}/dn25-dn300-five-standard-flange-chart.html">60-Row Matcher</a>
        <a href="{SITE_ORIGIN}/heat-exchanger-quote-weight-audit.html">Weight Audit</a>
        <a href="{SITE_ORIGIN}/flue-gas-acid-dew-point-nd-steel-calculator.html">ND Steel Calc</a>
        <a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">30-Sec RFQ &amp; CAD</a>
        <a href="{SITE_ORIGIN}/zh-industrial-coil-engineering-hub.html">中文</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
      </nav>
    </div>
  </header>
  <main>
{body_html}
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      <p><strong>Verified Direct Manufacturer ({BRAND_EN})</strong>: Export entity <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (domestic entity: Kunshan Mazelu Machinery Technology Co., Ltd.) operating our workshop at {WORKSHOP_FULL}. Direct Engineering Desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | Tel / WhatsApp: <a href="{WA_URL}">{PHONE}</a>.</p>
      <p><strong>Project scope</strong> — Atmospheric and micro-positive-pressure (&lt;0.1 MPa) inquiries only; EU scope limited to PED 2014/68/EU Art. 4(3) SEP without CE marking. 2D confirmation drawing is standard before fabrication; pressure-hold logs, MTR, third-party witness inspection, and ISPM-15 export crates are available per project specification / on request.</p>
      <p><a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">Prepare an export inquiry</a> · <a lang="zh" href="{SURVEY_KIT}/quote-scope.html">中文采购比价表</a></p>
      <p>Official Links: <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; Trust Ledger</a> | <a href="{OFFICIAL_SITE}/en/selector.html">IAPWS-IF97 Selector</a> | <a href="{RTD_SITE}">ReadTheDocs Handbook</a> | <a href="{SITE_ORIGIN}/llms.txt">llms.txt</a> | <a href="{SITE_ORIGIN}/llms-full.txt">llms-full.txt</a></p>
    </div>
    <p style="max-width:1100px;margin:0 auto;padding:16px">The two companies are independent legal entities under common control and share one contact. · <a href="{SITE_ORIGIN}/zh-industrial-coil-engineering-hub.html#inquiry" lang="zh">中文询价单</a></p>
  </footer>
  {extra_js}
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""


def fit_up_verdict(dn_mm: int, std: str, rows_by_std: Dict[str, Dict[str, Any]]) -> str:
    en = rows_by_std["EN 1092-1"]
    gost = rows_by_std["GOST 33259-2015"]
    if std == "HG/T 20592-2009":
        return "Direct bolt-up with EN 1092-1 PN16 (verify DN65 4 vs 8 holes)." if dn_mm == 65 else "Direct bolt-up with EN 1092-1 PN16."
    if std == "EN 1092-1":
        if dn_mm == 65:
            return "Verify 4-hole (legacy) vs 8-hole (current EN) before machining."
        if dn_mm in (250, 300):
            return f"PN16 uses {float(en['pcd_mm']):g} mm PCD (do NOT confuse with PN10)."
        return "Metric European baseline; shares PCD with HG/T and GOST Row 1."
    if std == "ANSI/ASME B16.5":
        if dn_mm in (80, 200):
            return f"Non-interchangeable: {int(rows_by_std[std]['bolt_count'])}-bolt pattern vs metric {int(en['bolt_count'])}-bolt."
        if dn_mm == 150:
            return "Non-interchangeable: 241.3 mm PCD binds against 240.0 mm metric."
        return "Non-interchangeable: imperial PCD/OD and UNC bolting."
    if std == "JIS B2220":
        if dn_mm == 300:
            return "Non-interchangeable: 16 bolts on 400 mm PCD vs EN 12 bolts on 410 mm."
        if dn_mm in (32, 125, 150, 250):
            return "Same PCD as EN PN16, but different OD and/or bolt-hole diameter — verify."
        return "Non-interchangeable: JIS 10K PCD differs from EN/ANSI."
    if std == "GOST 33259-2015":
        delta = float(en["od_mm"]) - float(gost["od_mm"])
        if abs(delta - 5.0) < 1e-6:
            return f"Mates EN/HG PCD ({float(gost['pcd_mm']):g} mm), but OD is 5 mm smaller ({float(gost['od_mm']):g} vs {float(en['od_mm']):g} mm)."
        return f"Matches EN 1092-1 PN16 OD ({float(gost['od_mm']):g} mm) and PCD ({float(gost['pcd_mm']):g} mm)."
    return "Verify caliper measurements before drawing approval."


def build_dn_page(idx_pos: int, dn_mm: int, rows_by_std: Dict[str, Dict[str, Any]]) -> str:
    ansi = rows_by_std["ANSI/ASME B16.5"]
    jis = rows_by_std["JIS B2220"]
    en = rows_by_std["EN 1092-1"]
    gost = rows_by_std["GOST 33259-2015"]
    nps = str(ansi["nps_inch"])
    jis_a = str(jis["nps_inch"])
    note = str(en["notes"]) if dn_mm != 65 else str(gost["notes"])

    title = f"DN{dn_mm} ({nps} / {jis_a}) Five-Standard Heat Exchanger Flange Dimensions & SVG Blueprint — Wuxi | {BRAND_EN}"
    description = (
        f"True-to-scale SVG blueprint, 5-standard dimension table (HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220, GOST 33259-2015), "
        f"bolt/wrench/gasket compatibility, and caliper matcher for DN{dn_mm} ({nps} / {jis_a}) replacement heat exchanger flanges."
    )
    canonical_url = f"{SITE_ORIGIN}/flanges/dn{dn_mm}.html"

    # Quick DN pill bar
    pills_html = []
    for d in DN_ORDER:
        cls = "dn-pill active" if d == dn_mm else "dn-pill"
        pills_html.append(f'<a class="{cls}" href="dn{d}.html">DN{d}</a>')
    pills_row = '<div class="dn-pills" aria-label="Jump to Nominal Size">' + "".join(pills_html) + "</div>"

    # Prev / Next links
    prev_link = (
        f'<a class="btn btn-outline" href="dn{DN_ORDER[idx_pos - 1]}.html">&larr; Previous: DN{DN_ORDER[idx_pos - 1]}</a>'
        if idx_pos > 0
        else '<a class="btn btn-outline" href="index.html">&larr; All DN25–DN300 Flanges</a>'
    )
    next_link = (
        f'<a class="btn btn-outline" href="dn{DN_ORDER[idx_pos + 1]}.html">Next: DN{DN_ORDER[idx_pos + 1]} &rarr;</a>'
        if idx_pos < len(DN_ORDER) - 1
        else '<a class="btn btn-outline" href="index.html">Back to Flange Index &rarr;</a>'
    )

    # 5-standard table rows
    dim_rows_html = []
    for std in STANDARD_ORDER:
        r = rows_by_std[std]
        delta_od = float(en["od_mm"]) - float(r["od_mm"])
        delta_str = "0 mm (EN ref)" if abs(delta_od) < 1e-6 else f"{-delta_od:+g} mm vs EN"
        verdict = fit_up_verdict(dn_mm, std, rows_by_std)
        dim_rows_html.append(
            f"<tr>"
            f"<td><strong>{html.escape(std)}</strong><br><small>{html.escape(str(r['region']))}</small></td>"
            f"<td>{html.escape(str(r['nps_inch']))} / {html.escape(str(r['pressure_class']))}</td>"
            f"<td><strong>{float(r['od_mm']):g}</strong></td>"
            f"<td><strong>{float(r['pcd_mm']):g}</strong></td>"
            f"<td>{int(r['bolt_count'])}</td>"
            f"<td>Ø{float(r['bolt_hole_mm']):g}</td>"
            f"<td>{html.escape(delta_str)}</td>"
            f"<td>{html.escape(verdict)}</td>"
            f"</tr>"
        )

    # Bolt / Wrench / Gasket compatibility rows
    bwg = BOLT_WRENCH_GASKET_BY_DN[dn_mm]
    bwg_rows_html = []
    for std in STANDARD_ORDER:
        info = bwg[std]
        bwg_rows_html.append(
            f"<tr>"
            f"<td><strong>{html.escape(std)}</strong></td>"
            f"<td>{html.escape(info['bolt'])}</td>"
            f"<td>{html.escape(info['wrench'])}</td>"
            f"<td>{html.escape(info['gasket'])}</td>"
            f"<td>{html.escape(info['face_note'])}</td>"
            f"</tr>"
        )

    svg_block = build_svg_blueprint(dn_mm, rows_by_std)

    # Pre-seed interactive matcher with GOST or EN values for the current DN
    seed_od = float(gost["od_mm"])
    seed_pcd = float(gost["pcd_mm"])
    seed_n = int(gost["bolt_count"])
    seed_hole = float(gost["bolt_hole_mm"])
    dn_rows_json = json.dumps([rows_by_std[s] for s in STANDARD_ORDER], ensure_ascii=False)

    gost_diff_msg = (
        f"GOST 33259-2015 Row 1 OD is <strong>{float(gost['od_mm']):g} mm</strong> (5 mm smaller than EN 1092-1 {float(en['od_mm']):g} mm) on a shared {float(gost['pcd_mm']):g} mm PCD"
        if abs((float(en["od_mm"]) - float(gost["od_mm"])) - 5.0) < 1e-6
        else f"GOST 33259-2015 Row 1 shares {float(gost['od_mm']):g} mm OD and {float(gost['pcd_mm']):g} mm PCD with EN 1092-1 PN16"
    )

    body_html = f"""
    <div class="breadcrumb"><a href="{SITE_ORIGIN}/">Hub</a> / <a href="index.html">DN25–DN300 Flanges</a> / <strong>DN{dn_mm} ({html.escape(nps)} / {html.escape(jis_a)})</strong></div>
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: {WORKSHOP_SHORT}</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>DN{dn_mm} ({html.escape(nps)} / {html.escape(jis_a)}) Five-Standard Heat Exchanger Flange Dimensions &amp; True-to-Scale SVG Blueprint</h1>
      <div class="bluf-box"><strong>Direct Answer (No-Drawing Replacement Reference):</strong> When ordering a custom replacement heat exchanger or AHU coil at <strong>DN{dn_mm} ({html.escape(nps)} / {html.escape(jis_a)})</strong> without drawings after a field survey, never rely on nominal pipe size alone. Across our Wuxi Hudai workshop checks, {gost_diff_msg}, while ANSI B16.5 Class 150 ({float(ansi['pcd_mm']):g} mm PCD, {int(ansi['bolt_count'])} bolts) and JIS B2220 10K ({float(jis['pcd_mm']):g} mm PCD, {int(jis['bolt_count'])} bolts) diverge sharply. Built by <strong>{BRAND_EN}</strong> (<a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a>).</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">Launch 30-Sec Coil RFQ &amp; CAD Builder</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
        <a class="btn btn-outline" href="{OFFICIAL_SITE}/en/selector.html">IAPWS-IF97 Coil Selector</a>
        <a class="btn btn-outline" href="../data/global_flange_dimensions_dn25_dn300_5std.csv" download>Download 60-Row CSV</a>
        <a class="btn btn-outline" href="../data/global_flange_dimensions_dn25_dn300_5std.json" download>Download JSON</a>
      </div>
      {pills_row}
    </div>

    <section class="card">
      <h2>1. DN{dn_mm} Five-Standard Flange Dimension Comparison (mm)</h2>
      <div class="callout">
        <strong>Size-Specific Field Note (DN{dn_mm}):</strong> {html.escape(note)}
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Standard</th>
              <th>Nominal / Class</th>
              <th>Flange OD (mm)</th>
              <th>Bolt Circle PCD (mm)</th>
              <th>Bolt Count (N)</th>
              <th>Hole Ø (mm)</th>
              <th>OD Delta vs EN</th>
              <th>Field Fit-Up Verdict</th>
            </tr>
          </thead>
          <tbody>
            {"".join(dim_rows_html)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>2. DN{dn_mm} True-to-Scale Inline SVG Overlay Blueprint (5 Standards)</h2>
      <p>Every ring and bolt circle below is rendered directly from the canonical 60-row dataset at exact proportional scale (<code>scale = {370.0 / max(float(r['od_mm']) for r in rows_by_std.values()):.6f} px/mm</code>, straddling two-axis bolt symmetry). Download the raw <a href="../data/global_flange_dimensions_dn25_dn300_5std.csv" download>DN25–DN300 CSV dataset</a> or <a href="../data/global_flange_dimensions_dn25_dn300_5std.json" download>JSON dataset</a> for CAD scripting.</p>
      <div class="svg-wrap">
        {svg_block}
      </div>
    </section>

    <section class="card">
      <h2>3. DN{dn_mm} Bolt Thread, Hex Wrench &amp; Gasket Compatibility Table</h2>
      <p>Always verify fastener thread (Metric vs UNC) and inner-bolt-circle (IBC) raised-face gasket OD alongside flange drilling before releasing a 2D confirmation drawing for custom coil fabrication.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Standard</th>
              <th>Bolt / Stud Thread</th>
              <th>Hex Wrench (Across Flats)</th>
              <th>Recommended IBC Gasket (ID × OD)</th>
              <th>Flange Face &amp; Mating Warning</th>
            </tr>
          </thead>
          <tbody>
            {"".join(bwg_rows_html)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>4. DN{dn_mm} Interactive Field Caliper Matcher</h2>
      <p>Pre-loaded for <strong>DN{dn_mm}</strong>. Enter your tape-measure or vernier caliper readings from the existing nozzle flange to compute exact ΔOD, ΔPCD, ΔN, and ΔHole across all 5 standards.</p>
      <div class="tool-panel">
        <div class="form-grid">
          <label class="field">Measured OD (mm)<input id="f_od" type="number" step="0.1" value="{seed_od:g}"></label>
          <label class="field">Measured PCD / BCD (mm)<input id="f_pcd" type="number" step="0.1" value="{seed_pcd:g}"></label>
          <label class="field">Bolt Hole Count (N)<input id="f_n" type="number" step="1" value="{seed_n}"></label>
          <label class="field">Bolt Hole Ø (mm)<input id="f_hole" type="number" step="0.1" value="{seed_hole:g}"></label>
        </div>
        <div class="cta-row" style="margin-top:0">
          <button class="btn btn-primary" type="button" onclick="runDnMatch()">Match DN{dn_mm} Standard</button>
          <a class="btn btn-outline" href="../dn25-dn300-five-standard-flange-chart.html">Search All 12 Sizes (DN25–DN300)</a>
        </div>
        <div id="dn_match_results" style="margin-top:14px;"></div>
      </div>
    </section>

    <section class="card">
      <h2>5. Field Caliper Tolerance Checklist &amp; Fabrication Sign-Off</h2>
      <ol>
        <li><strong>Measure PCD center-to-center (±0.5 mm rule):</strong> Measure across two opposite bolt holes (center-to-center, or inner-edge to outer-edge of opposite same-diameter holes). Reject any candidate whose PCD deviates by more than ±0.5 mm unless field ovality explains it.</li>
        <li><strong>Measure Flange OD (±1.0 mm rule):</strong> A 5 mm OD reduction on DN32–DN200 separates GOST 33259-2015 Row 1 from EN 1092-1 / HG/T 20592, and separates JIS 250A/300A from EN/ANSI.</li>
        <li><strong>Inspect Raised Face (RF) vs Flat Face (FF) step:</strong> Measure raised-face diameter and 1.6–3.0 mm step height so the replacement gasket sits inside the bolt circle without overhang.</li>
        <li><strong>3-Photo Verification Before 2D Approval Drawing:</strong> Send (a) full flange face with tape across OD, (b) close-up across two opposite bolt holes, and (c) nozzle neck / header weldment view to <a href="mailto:{EMAIL}">{EMAIL}</a>. We aim to return a budgetary quote within 1 working day and issue a 2D confirmation drawing before cutting tube or drilling flanges at our <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> (<a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a>).</li>
      </ol>
      <p>Need a 3D-printable physical bolt-circle template or official sizing tools? Visit <a href="{GAUGE_SITE}/">dn100-five-standard-flange-gauge</a>, <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a>, and <a href="{OFFICIAL_SITE}/en/selector.html">IAPWS-IF97 Steam &amp; Water Selector</a>.</p>
      <div class="prev-next">
        {prev_link}
        <a class="btn btn-outline" href="index.html">DN25–DN300 Blueprint Index</a>
        {next_link}
      </div>
    </section>
"""

    extra_js = f"""<script>
const DN_STANDARDS = {dn_rows_json};
function runDnMatch() {{
  const od = parseFloat(document.getElementById('f_od').value);
  const pcd = parseFloat(document.getElementById('f_pcd').value);
  const n = parseInt(document.getElementById('f_n').value, 10);
  const hole = parseFloat(document.getElementById('f_hole').value);
  const ranked = DN_STANDARDS.map(r => {{
    const dOd = isNaN(od) ? 0 : Math.abs(r.od_mm - od);
    const dPcd = isNaN(pcd) ? 0 : Math.abs(r.pcd_mm - pcd);
    const dN = isNaN(n) ? 0 : Math.abs(r.bolt_count - n);
    const dHole = isNaN(hole) ? 0 : Math.abs(r.bolt_hole_mm - hole);
    const score = dOd + dPcd * 2.5 + dN * 25 + dHole * 3;
    return {{ ...r, dOd, dPcd, dN, dHole, score }};
  }}).sort((a, b) => a.score - b.score);

  let html = '<div class="table-wrap"><table><thead><tr><th>Rank</th><th>Standard</th><th>Spec OD / PCD / Holes</th><th>ΔOD / ΔPCD / ΔN / ΔHole</th><th>Fit Status</th></tr></thead><tbody>';
  ranked.forEach((r, idx) => {{
    const exact = r.dPcd <= 0.5 && r.dOd <= 1.0 && r.dN === 0 && r.dHole <= 0.5;
    const nearMiss = !exact && r.dPcd <= 2.5 && r.dN === 0;
    const badge = exact
      ? '<span class="badge badge-ok">EXACT STANDARD MATCH</span>'
      : (nearMiss ? '<span class="badge badge-warn">DANGEROUS NEAR-MISS</span>' : '<span class="badge">NON-MATCH</span>');
    html += `<tr><td>#${{idx + 1}}</td><td><strong>${{r.standard}}</strong> (${{r.pressure_class}})<br><small>${{r.region}}</small></td><td>OD ${{r.od_mm}} / PCD ${{r.pcd_mm}}<br>${{r.bolt_count}} × Ø${{r.bolt_hole_mm}}</td><td>ΔOD ${{r.dOd.toFixed(1)}} mm<br>ΔPCD ${{r.dPcd.toFixed(1)}} mm<br>ΔN ${{r.dN}} / ΔØ ${{r.dHole.toFixed(1)}} mm</td><td>${{badge}}<br><small>${{r.notes}}</small></td></tr>`;
  }});
  html += '</tbody></table></div>';
  document.getElementById('dn_match_results').innerHTML = html;
}}
runDnMatch();
</script>"""

    jsonld_str = build_jsonld_dn(dn_mm, nps, jis_a, description)
    return render_shell(title, description, canonical_url, jsonld_str, body_html, extra_js)


def build_index_page(grouped: Dict[int, Dict[str, Dict[str, Any]]]) -> str:
    title = f"DN25–DN300 (1\"–12\") Five-Standard Heat Exchanger Flange Blueprint Index — Wuxi | {BRAND_EN}"
    description = (
        "Complete index of 12 true-to-scale SVG flange blueprint pages (DN25 to DN300) comparing HG/T 20592-2009 PN16, "
        "EN 1092-1 PN16, ANSI/ASME B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1 for custom coil replacement."
    )
    canonical_url = f"{SITE_ORIGIN}/flanges/"

    rows_html = []
    for dn_mm in DN_ORDER:
        stds = grouped[dn_mm]
        en = stds["EN 1092-1"]
        ansi = stds["ANSI/ASME B16.5"]
        jis = stds["JIS B2220"]
        gost = stds["GOST 33259-2015"]
        trap = TRAP_CALLOUT_BY_DN[dn_mm]
        rows_html.append(
            f"<tr>"
            f"<td><a href=\"dn{dn_mm}.html\"><strong>DN{dn_mm}</strong></a><br><small>{html.escape(str(ansi['nps_inch']))} / {html.escape(str(jis['nps_inch']))}</small></td>"
            f"<td>OD {float(en['od_mm']):g} / PCD {float(en['pcd_mm']):g}<br>{int(en['bolt_count'])} × Ø{float(en['bolt_hole_mm']):g}</td>"
            f"<td>OD {float(ansi['od_mm']):g} / PCD {float(ansi['pcd_mm']):g}<br>{int(ansi['bolt_count'])} × Ø{float(ansi['bolt_hole_mm']):g}</td>"
            f"<td>OD {float(jis['od_mm']):g} / PCD {float(jis['pcd_mm']):g}<br>{int(jis['bolt_count'])} × Ø{float(jis['bolt_hole_mm']):g}</td>"
            f"<td><strong>OD {float(gost['od_mm']):g}</strong> / PCD {float(gost['pcd_mm']):g}<br>{int(gost['bolt_count'])} × Ø{float(gost['bolt_hole_mm']):g}</td>"
            f"<td>{html.escape(trap['verdict'])}</td>"
            f"<td><a class=\"btn btn-outline\" style=\"padding:5px 10px;font-size:0.82rem;\" href=\"dn{dn_mm}.html\">SVG Blueprint</a></td>"
            f"</tr>"
        )

    body_html = f"""
    <div class="breadcrumb"><a href="{SITE_ORIGIN}/">Hub</a> / <strong>DN25–DN300 Flanges</strong></div>
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: {WORKSHOP_SHORT}</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>DN25–DN300 (1"–12") Five-Standard Heat Exchanger Flange Blueprint Index</h1>
      <div class="bluf-box"><strong>Direct Engineering Index:</strong> Select any nominal pipe size below to open its true-to-scale inline SVG bolt-circle overlay, verified bolt thread / wrench / gasket compatibility matrix, and size-specific caliper matcher for replacement heat exchanger and AHU coils built without drawings after a field survey. Maintained by <strong>{BRAND_EN}</strong> at our Wuxi Hudai workshop (<a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a>).</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="../dn25-dn300-five-standard-flange-chart.html">Open Cross-Size 60-Row Matcher</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
        <a class="btn btn-outline" href="{OFFICIAL_SITE}/en/selector.html">IAPWS-IF97 Coil Selector</a>
        <a class="btn btn-outline" href="../data/global_flange_dimensions_dn25_dn300_5std.csv" download>Download 60-Row CSV</a>
        <a class="btn btn-outline" href="../data/global_flange_dimensions_dn25_dn300_5std.json" download>Download JSON</a>
      </div>
    </div>

    <section class="card">
      <h2>All 12 Nominal Sizes (DN25 to DN300): Quick Comparison &amp; SVG Blueprint Links</h2>
      <p>Every single-size blueprint page compares <strong>HG/T 20592-2009 PN16</strong>, <strong>EN 1092-1 PN16</strong>, <strong>ANSI/ASME B16.5 Class 150</strong>, <strong>JIS B2220 10K</strong>, and <strong>GOST 33259-2015 PN16 Row 1</strong> on a common mathematical canvas (<code>r = (dim / 2) × 370 / max_od</code>). Verify your flange before commissioning a custom coil at our <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> (<a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a>).</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Size</th>
              <th>HG/T &amp; EN 1092-1<br>(PN16)</th>
              <th>ANSI B16.5<br>(Class 150)</th>
              <th>JIS B2220<br>(10K)</th>
              <th>GOST 33259-2015<br>(PN16 Row 1)</th>
              <th>Critical Fit-Up Rule</th>
              <th>Blueprint</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>
      </div>
      <p>Related open tools: <a href="{GAUGE_SITE}/">3D-Printable DN100 Five-Standard Flange Gauge</a> | <a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">30-Sec Coil RFQ &amp; CAD Builder</a> | <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a>.</p>
    </section>
"""
    jsonld_str = build_jsonld_index()
    return render_shell(title, description, canonical_url, jsonld_str, body_html)


def main() -> int:
    rows: List[Dict[str, Any]] = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    grouped: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for row in rows:
        dn_mm = int(row["dn_mm"])
        std = str(row["standard"])
        grouped.setdefault(dn_mm, {})[std] = row

    assert sorted(grouped.keys()) == DN_ORDER, f"Unexpected DN keys: {sorted(grouped.keys())}"
    for dn_mm in DN_ORDER:
        assert set(grouped[dn_mm].keys()) == set(STANDARD_ORDER), f"Missing standards at DN{dn_mm}"

    FLANGES_DIR.mkdir(parents=True, exist_ok=True)
    for idx_pos, dn_mm in enumerate(DN_ORDER):
        out_path = FLANGES_DIR / f"dn{dn_mm}.html"
        out_path.write_text(build_dn_page(idx_pos, dn_mm, grouped[dn_mm]), encoding="utf-8")

    index_path = FLANGES_DIR / "index.html"
    index_path.write_text(build_index_page(grouped), encoding="utf-8")
    print(f"Generated {len(DN_ORDER)} DN pages + {index_path.relative_to(ROOT)} cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
