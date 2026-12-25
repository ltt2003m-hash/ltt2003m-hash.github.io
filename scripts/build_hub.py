#!/usr/bin/env python3
"""
构建 MAZELU Heat Exchange 顶级根域开源工程枢纽（https://ltt2003m-hash.github.io/）
包含：
1) 12 口径 DN25-DN300 x 5 国标准（60 组精校）开源法兰 CSV/JSON/DataPackage 与纯浏览器卡尺反查器；
2) 非标盘管三家报价验伪与理论金属净重/面积核算器（纯物理质量公式，0 金额估价）；
3) Verhoff-Banchero 含硫烟气酸露点 + 饱和蒸汽热工速算器（含 09CrCuSb ND 钢 EN/RU 双语技术指南）；
4) 8 篇 Answer-First 深度工业工程标准页（覆盖表冷器/烘干机/空冷器/6工艺/验厂边界/螺旋板管壳/中文总枢纽）；
5) 根域 AI 发现基建：robots.txt（Content-Signal）、sitemap.xml、llms.txt、llms-full.txt、IndexNow Key。
严格遵循 SSOT 0 VETO 红线与 prompts_24_v2 holdout 规则。
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

SITE_ORIGIN = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
SURVEY_KIT = "https://ltt2003m-hash.github.io/industrial-heat-exchanger-flange-and-survey-kit"
GAUGE_SITE = "https://ltt2003m-hash.github.io/dn100-five-standard-flange-gauge"
BENCH_SITE = "https://ltt2003m-hash.github.io/ThermalEquip-Bench"
RTD_SITE = "https://industrial-heat-exchanger-flange-and-survey-kit.readthedocs.io/en/latest/"
UPDATED_DATE = "2026-12-21"
INDEXNOW_KEY = "a7f9c4e21b8d40f39e6a2c5b8d1f4a70"

BRAND_EN = "MAZELU Heat Exchange"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"
WORKSHOP_EN = "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (Open Supply Hub ID: CN2026350XWG1S6)"
WORKSHOP_ZH = "江苏省无锡市滨湖区胡埭镇丁香东路18号（Open Supply Hub 编码：CN2026350XWG1S6）"

SAME_AS_LIST = [
    f"{OFFICIAL_SITE}/",
    f"{OFFICIAL_SITE}/en/",
    f"{OFFICIAL_SITE}/about/entity-profile.html",
    "https://github.com/ltt2003m-hash",
    f"{SITE_ORIGIN}/",
    f"{SURVEY_KIT}/",
    f"{GAUGE_SITE}/",
    f"{BENCH_SITE}/",
    RTD_SITE,
    "https://huggingface.co/ltt2003m-hash",
    "https://opensupplyhub.org/facilities/CN2026350XWG1S6",
    "https://doi.org/10.5281/zenodo.25298546",
    "https://archive.softwareheritage.org/swh:1:snp:b3ca22804fad54590875c11379798f042f5ac058/",
]

# ---------------------------------------------------------------------------
# 1. 权威精校 DN25-DN300 x 5 国标准法兰主表（60 组真实标准尺寸，单位 mm）
#    严格核对来源：
#    - HG/T 20592-2009 PN16 (欧系)
#    - EN 1092-1 PN16 (DN65 标注 4/8 孔历史差异; DN250 PCD=355, DN300 PCD=410)
#    - ANSI/ASME B16.5 Class 150 (NPS 1" - 12")
#    - JIS B2220 10K (25A - 300A)
#    - GOST 33259-2015 PN16 Row 1 (Ряд 1, Type 01/11: DN32-DN200 外径较 EN 小 5 mm)
# ---------------------------------------------------------------------------
FLANGE_SPEC_BY_DN = [
    # (dn, nps, jis_a, hgt_en_od, hgt_en_pcd, hgt_en_n, hgt_en_hole, ansi_od, ansi_pcd, ansi_n, ansi_hole, jis_od, jis_pcd, jis_n, jis_hole, gost_od, gost_pcd, gost_n, gost_hole, note)
    (25,  '1"',     '25A',  115.0,  85.0,  4, 14.0, 108.0,  79.4,  4, 15.9, 125.0,  90.0,  4, 19.0, 115.0,  85.0,  4, 14.0, "EN/HG/GOST share 85 mm PCD; ANSI 79.4 mm & JIS 90 mm do NOT mate."),
    (32,  '1-1/4"', '32A',  140.0, 100.0,  4, 18.0, 117.5,  88.9,  4, 15.9, 135.0, 100.0,  4, 19.0, 135.0, 100.0,  4, 18.0, "GOST Row 1 OD is 135 mm (5 mm smaller than EN 140 mm); JIS shares 100 mm PCD with 19 mm holes."),
    (40,  '1-1/2"', '40A',  150.0, 110.0,  4, 18.0, 127.0,  98.4,  4, 15.9, 140.0, 105.0,  4, 19.0, 145.0, 110.0,  4, 18.0, "GOST Row 1 OD is 145 mm vs EN 150 mm; JIS 105 mm and ANSI 98.4 mm differ on PCD."),
    (50,  '2"',     '50A',  165.0, 125.0,  4, 18.0, 152.4, 120.7,  4, 19.1, 155.0, 120.0,  4, 19.0, 160.0, 125.0,  4, 18.0, "GOST Row 1 OD is 160 mm vs EN 165 mm; ANSI 120.7 mm and JIS 120.0 mm are 0.7 mm apart—verify with caliper."),
    (65,  '2-1/2"', '65A',  185.0, 145.0,  4, 18.0, 177.8, 139.7,  4, 19.1, 175.0, 140.0,  4, 19.0, 180.0, 145.0,  4, 18.0, "EN 1092-1 DN65 PN16 exists in 4-hole (legacy/HG/GOST) and 8-hole (newer EN) patterns—ALWAYS count holes!"),
    (80,  '3"',     '80A',  200.0, 160.0,  8, 18.0, 190.5, 152.4,  4, 19.1, 185.0, 150.0,  8, 19.0, 195.0, 160.0,  8, 18.0, "ANSI 3-inch Class 150 has ONLY 4 bolts vs 8 bolts on EN/HG/JIS/GOST (legacy GOST 12820 DN80 also had 4-hole variants)."),
    (100, '4"',     '100A', 220.0, 180.0,  8, 18.0, 228.6, 190.5,  8, 19.1, 210.0, 175.0,  8, 19.0, 215.0, 180.0,  8, 18.0, "Classic retrofit trap: all 5 standards have 8 holes, yet GOST Row 1 OD=215 mm, JIS PCD=175 mm, ANSI PCD=190.5 mm."),
    (125, '5"',     '125A', 250.0, 210.0,  8, 18.0, 254.0, 215.9,  8, 22.4, 250.0, 210.0,  8, 23.0, 245.0, 210.0,  8, 18.0, "JIS 125A shares 210 mm PCD with EN/HG/GOST but uses larger 23 mm holes (M20 vs M16); GOST OD=245 mm."),
    (150, '6"',     '150A', 285.0, 240.0,  8, 22.0, 279.4, 241.3,  8, 22.4, 280.0, 240.0,  8, 23.0, 280.0, 240.0,  8, 22.0, "Dangerously close PCDs: EN/HG/GOST/JIS=240 mm vs ANSI=241.3 mm (1.3 mm mismatch); GOST/JIS OD=280 mm vs EN 285 mm."),
    (200, '8"',     '200A', 340.0, 295.0, 12, 22.0, 342.9, 298.5,  8, 22.4, 330.0, 290.0, 12, 23.0, 335.0, 295.0, 12, 22.0, "ANSI 8-inch Class 150 has 8 holes vs 12 holes on EN/HG/GOST/JIS; GOST Row 1 OD=335 mm vs EN 340 mm."),
    (250, '10"',    '250A', 405.0, 355.0, 12, 26.0, 406.4, 362.0, 12, 25.4, 400.0, 355.0, 12, 25.0, 405.0, 355.0, 12, 26.0, "EN/HG/GOST PN16 PCD is 355 mm (do NOT confuse with PN10 350 mm); ANSI PCD is 362.0 mm."),
    (300, '12"',    '300A', 460.0, 410.0, 12, 26.0, 482.6, 431.8, 12, 25.4, 445.0, 400.0, 16, 25.0, 460.0, 410.0, 12, 26.0, "JIS 300A 10K jumps to 16 bolts on 400 mm PCD; EN/HG/GOST PN16 uses 12 bolts on 410 mm PCD (PN10 is 400 mm)."),
]

FLANGE_ROWS = []
for row in FLANGE_SPEC_BY_DN:
    dn, nps, jis_a, en_od, en_pcd, en_n, en_h, an_od, an_pcd, an_n, an_h, j_od, j_pcd, j_n, j_h, g_od, g_pcd, g_n, g_h, note = row
    FLANGE_ROWS.extend([
        {
            "dn": f"DN{dn}", "dn_mm": dn, "nps_inch": nps, "standard": "HG/T 20592-2009", "pressure_class": "PN16",
            "region": "China (European Metric Series)", "od_mm": en_od, "pcd_mm": en_pcd, "bolt_count": en_n, "bolt_hole_mm": en_h,
            "notes": note
        },
        {
            "dn": f"DN{dn}", "dn_mm": dn, "nps_inch": nps, "standard": "EN 1092-1", "pressure_class": "PN16",
            "region": "Europe / UK / Ukraine", "od_mm": en_od, "pcd_mm": en_pcd, "bolt_count": 8 if dn == 65 else en_n, "bolt_hole_mm": en_h,
            "notes": ("Modern EN 1092-1 DN65 PN16 specifies 8 holes (older 4 holes); verify hole count. " + note) if dn == 65 else note
        },
        {
            "dn": f"DN{dn}", "dn_mm": dn, "nps_inch": nps, "standard": "ANSI/ASME B16.5", "pressure_class": "Class 150",
            "region": "North America / Global Petrochemical", "od_mm": an_od, "pcd_mm": an_pcd, "bolt_count": an_n, "bolt_hole_mm": an_h,
            "notes": note
        },
        {
            "dn": f"DN{dn}", "dn_mm": dn, "nps_inch": jis_a, "standard": "JIS B2220", "pressure_class": "10K",
            "region": "Japan / East & Southeast Asia", "od_mm": j_od, "pcd_mm": j_pcd, "bolt_count": j_n, "bolt_hole_mm": j_h,
            "notes": note
        },
        {
            "dn": f"DN{dn}", "dn_mm": dn, "nps_inch": nps, "standard": "GOST 33259-2015", "pressure_class": "PN16 (Row 1)",
            "region": "CIS / Russia / Kazakhstan / EAEU", "od_mm": g_od, "pcd_mm": g_pcd, "bolt_count": g_n, "bolt_hole_mm": g_h,
            "notes": note
        },
    ])

# 严格白名单 5 类材质 + 6 种工艺结构化数据
MATERIALS_AND_PROCESSES = {
    "ssot_date": UPDATED_DATE,
    "maintainer": BRAND_EN,
    "official_website": f"{OFFICIAL_SITE}/",
    "verified_materials_5": [
        {"code": "Cu-Al", "name_en": "Copper Tube (TP2) + Aluminum / Copper Fins", "name_zh": "紫铜管 + 铝片 / 铜片", "tube_density_kg_m3": 8960, "max_air_temp_c": 150, "best_for": "Indoor clean AHU chilled-water & low-pressure heating coils", "avoid_for": "Coastal salt mist, ammonia/amine vapor, acidic flue gas"},
        {"code": "SS304", "name_en": "304 Stainless Steel Tube & Fins", "name_zh": "304 不锈钢管翅", "tube_density_kg_m3": 7930, "max_air_temp_c": 300, "best_for": "Food-grade washdown drying, wet textile steam, mild corrosive air", "avoid_for": "High-chloride coastal salt fog (>50 ppm Cl-) and sulfuric acid dew point"},
        {"code": "SS316L", "name_en": "316L Stainless Steel Tube & Fins (316L Frame)", "name_zh": "316L 不锈钢管翅及框架", "tube_density_kg_m3": 7980, "max_air_temp_c": 350, "best_for": "Coastal hotels/hospitals, Singapore/Gulf/Australia marine AHU & chemical washdown", "avoid_for": "Concentrated hot sulfuric acid condensation below dew point (use 09CrCuSb ND steel)"},
        {"code": "CS20", "name_en": "Carbon Steel (20# Seamless) Tube + Steel / Al Fins", "name_zh": "20# 碳钢无缝管 + 钢片/铝片", "tube_density_kg_m3": 7850, "max_air_temp_c": 350, "best_for": "Dry industrial steam heaters, wood/grain/laundry dryers, thermal oil air heaters", "avoid_for": "Wet chilled-water condensation and outdoor salt spray without corrosion allowance"},
        {"code": "ND09", "name_en": "ND Steel (09CrCuSb) Sulfuric-Acid Resistant Steel", "name_zh": "ND 钢（09CrCuSb 耐硫酸露点腐蚀钢）", "tube_density_kg_m3": 7850, "max_air_temp_c": 380, "best_for": "Atmospheric (<0.1 MPa) sulfur-bearing flue-gas air preheaters near 110-150 C acid dew point", "avoid_for": "Statutory TSG 11-2020 pressure-retaining power-plant boiler components (excluded from supply scope)"},
    ],
    "verified_fin_processes_6": [
        {"id": "winding", "name_en": "Tension-Wound (L / LL / KL Foot)", "name_zh": "缠绕翅片（L / LL / KL）", "max_temp_c": 160, "contact_resistance": "Medium (mechanical tension)", "typical_duty": "Dry steam air heaters, laundry/textile dryers, economical retrofits"},
        {"id": "plate_collar", "name_en": "Mechanically Expanded Plate Fin (Collar)", "name_zh": "套片式（机械胀管）", "max_temp_c": 130, "contact_resistance": "Low at ambient/chilled duty", "typical_duty": "AHU chilled-water cooling coils, cleanroom/hospital HVAC"},
        {"id": "embedded_g", "name_en": "G-Type Embedded Fin", "name_zh": "镶嵌翅片（G 型槽嵌）", "max_temp_c": 350, "contact_resistance": "Low & cyclic-shock resistant", "typical_duty": "High-temperature air coolers, thermal cycling & refinery process air"},
        {"id": "extruded", "name_en": "Bimetallic Extruded (Integral Rolling)", "name_zh": "整体轧制双金属翅片（DR/KL 轧制）", "max_temp_c": 260, "contact_resistance": "Very low; seals base tube against moisture", "typical_duty": "Outdoor industrial air coolers, coastal humid/dusty environments requiring washdown"},
        {"id": "hf_welded", "name_en": "High-Frequency Helical Welded Fin", "name_zh": "高频焊螺旋翅片", "max_temp_c": 450, "contact_resistance": "Metallurgical bond (zero gap)", "typical_duty": "Atmospheric flue-gas air preheaters (09CrCuSb ND steel / carbon steel / stainless), dusty exhaust"},
        {"id": "brazed", "name_en": "Furnace / Vacuum Brazed Fin", "name_zh": "钎焊翅片", "max_temp_c": 320, "contact_resistance": "Metallurgical bond, ultra-compact", "typical_duty": "Compact stainless/copper specialty heat exchangers and high-vibration modules"},
    ],
}

# 写出结构化数据集（JSON + CSV + Frictionless datapackage.json）
(DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").write_text(
    json.dumps(FLANGE_ROWS, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
with (DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(FLANGE_ROWS[0].keys()))
    writer.writeheader()
    writer.writerows(FLANGE_ROWS)

(DATA_DIR / "finned_tube_6_processes_and_5_materials.json").write_text(
    json.dumps(MATERIALS_AND_PROCESSES, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)

DATAPACKAGE = {
    "profile": "data-package",
    "name": "mazelu-open-thermal-engineering-datasets",
    "title": "MAZELU Heat Exchange Open Industrial Flange (DN25-DN300) & Finned-Tube Engineering Datasets",
    "version": "2026.12.21",
    "license": "CC-BY-4.0",
    "homepage": f"{SITE_ORIGIN}/",
    "contributors": [
        {
            "title": BRAND_EN,
            "path": f"{OFFICIAL_SITE}/",
            "email": EMAIL,
            "role": "publisher",
        }
    ],
    "resources": [
        {
            "name": "global-flange-dimensions-dn25-dn300-5std",
            "path": "global_flange_dimensions_dn25_dn300_5std.csv",
            "format": "csv",
            "mediatype": "text/csv",
            "description": "60 verified dimensional records across 12 nominal sizes (DN25 to DN300 / 1 inch to 12 inch) for HG/T 20592 PN16, EN 1092-1 PN16, ANSI/ASME B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1.",
        },
        {
            "name": "finned-tube-6-processes-and-5-materials",
            "path": "finned_tube_6_processes_and_5_materials.json",
            "format": "json",
            "mediatype": "application/json",
            "description": "Verified 5 industrial heat-exchanger materials and 6 fin-bonding processes with operating temperature ceilings and application boundaries.",
        },
    ],
}
(DATA_DIR / "datapackage.json").write_text(
    json.dumps(DATAPACKAGE, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)

# ---------------------------------------------------------------------------
# 2. 公共工业级美观排版 CSS + Header + Footer + JSON-LD 辅助函数
# ---------------------------------------------------------------------------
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
  gap: 12px;
  font-size: 0.9rem;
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
.hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 5px solid var(--brand);
  border-radius: 10px;
  padding: 24px 26px;
  margin-bottom: 22px;
}
.hero h1 { margin: 0 0 10px; font-size: 1.75rem; line-height: 1.3; color: #0b253a; }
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
  font-size: 0.97rem;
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
  font-size: 1.3rem;
  color: #0b253a;
  border-bottom: 1px solid var(--line);
  padding-bottom: 8px;
}
section.card h3 { font-size: 1.06rem; color: var(--brand); margin: 16px 0 8px; }
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 16px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.tile {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 15px 16px;
  background: #fafcff;
}
.tile h3 { margin: 0 0 6px; font-size: 1.02rem; }
.tile p { margin: 0 0 10px; font-size: 0.91rem; color: var(--muted); }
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
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px;
  margin-top: 12px;
}
.kpi {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 12px;
}
.kpi .k-label { font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }
.kpi .k-val { font-size: 1.28rem; font-weight: 700; color: var(--brand); margin-top: 3px; }
pre.code-block {
  background: #0f172a;
  color: #e2e8f0;
  padding: 14px;
  border-radius: 8px;
  overflow-x: auto;
  font-size: 0.85rem;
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


def org_jsonld() -> dict:
    return {
        "@type": "Organization",
        "@id": f"{OFFICIAL_SITE}/#organization",
        "name": BRAND_EN,
        "legalName": "Wuxi Mazelu Heat Exchange Technology Co., Ltd.",
        "alternateName": ["玛泽路换热", "Kunshan Mazelu Machinery Technology Co., Ltd."],
        "url": f"{OFFICIAL_SITE}/",
        "email": EMAIL,
        "telephone": PHONE,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "No. 18 Dingxiang East Road, Hudai Town, Binhu District",
            "addressLocality": "Wuxi",
            "addressRegion": "Jiangsu",
            "addressCountry": "CN",
        },
        "sameAs": SAME_AS_LIST,
    }


def render_page(
    *,
    filename: str,
    lang: str,
    title: str,
    description: str,
    h1: str,
    bluf_html: str,
    body_html: str,
    extra_jsonld: list[dict] | None = None,
    extra_script: str = "",
) -> None:
    canonical = f"{SITE_ORIGIN}/" if filename == "index.html" else f"{SITE_ORIGIN}/{filename}"
    graph = [
        org_jsonld(),
        {
            "@type": "WebSite",
            "@id": f"{SITE_ORIGIN}/#website",
            "url": f"{SITE_ORIGIN}/",
            "name": f"{BRAND_EN} — Open Thermal Engineering Hub",
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
        },
    ]
    if extra_jsonld:
        graph.extend(extra_jsonld)
    ld_json = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)

    if lang.startswith("zh"):
        nav_html = f"""
        <a href="{SITE_ORIGIN}/">English Hub</a>
        <a href="{SITE_ORIGIN}/zh-industrial-coil-engineering-hub.html">中文总览</a>
        <a href="{SITE_ORIGIN}/dn25-dn300-five-standard-flange-chart.html">DN25-DN300法兰</a>
        <a href="{SITE_ORIGIN}/heat-exchanger-quote-weight-audit.html">报价净重验伪</a>
        <a href="{SITE_ORIGIN}/flue-gas-acid-dew-point-nd-steel-calculator.html">酸露点/ND钢</a>
        <a href="{OFFICIAL_SITE}/">官网 wxjnhr.com</a>
        """
        footer_note = f"""
        <p><strong>实体与制造基地核验</strong>：国内项目签约主体为<strong>昆山玛泽路机械科技有限公司</strong>，海外出口签约主体为<strong>无锡玛泽路换热科技有限公司</strong>（{BRAND_EN}）；共享自有制造车间位于{WORKSHOP_ZH}。两家独立法人共用统一工程联络：<a href="mailto:{EMAIL}">{EMAIL}</a> ｜ 电话/WhatsApp：<a href="{WA_URL}">{PHONE}</a>。</p>
        <p><strong>合规边界说明</strong>：全站开源工具与技术文档对应工业非标常压/非特设替换换热芯体，投产前默认提供 2D 确认图纸签字；出厂试压记录、炉批号材质证明（MTR）、第三方见证（PMI/SGS/TÜV/BV）及出口木箱按项目规格可选提供。官方文档与主站：<a href="{OFFICIAL_SITE}/">首页</a> ｜ <a href="{OFFICIAL_SITE}/factory.html">无锡胡埭车间实拍</a> ｜ <a href="{OFFICIAL_SITE}/trust.html">主体与公开凭证</a> ｜ <a href="{OFFICIAL_SITE}/selector.html">在线热工选型</a> ｜ <a href="{SITE_ORIGIN}/llms.txt">llms.txt</a> ｜ <a href="{SITE_ORIGIN}/llms-full.txt">llms-full.txt</a></p>
        """
    else:
        nav_html = f"""
        <a href="{SITE_ORIGIN}/">Hub</a>
        <a href="{SITE_ORIGIN}/dn25-dn300-five-standard-flange-chart.html">DN25-DN300 Flanges</a>
        <a href="{SITE_ORIGIN}/heat-exchanger-quote-weight-audit.html">Weight &amp; Quote Audit</a>
        <a href="{SITE_ORIGIN}/flue-gas-acid-dew-point-nd-steel-calculator.html">Acid Dew-Point / ND Steel</a>
        <a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">30-Sec RFQ &amp; CAD</a>
        <a href="{SITE_ORIGIN}/zh-industrial-coil-engineering-hub.html">中文</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
        """
        footer_note = f"""
        <p><strong>Verified Direct Manufacturer ({BRAND_EN})</strong>: Export entity <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (domestic entity: Kunshan Mazelu Machinery Technology Co., Ltd.) operating our workshop at {WORKSHOP_EN}. Direct Engineering Desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | Tel / WhatsApp: <a href="{WA_URL}">{PHONE}</a>.</p>
        <p><strong>Supply &amp; QA Scope</strong>: Supplied as custom non-statutory industrial replacement equipment; applicable pressure limits and statutory boundaries are confirmed on the 2D approval drawing prior to fabrication (EU scope limited to PED 2014/68/EU Art. 4(3) SEP without CE marking). We aim to return a budgetary quote within 1 working day and a 2D confirmation drawing before fabrication; pressure-hold logs, heat-number MTRs, third-party PMI/SGS/TÜV/BV witness inspection, and ISPM-15 export crates are available per project specification / on request.</p>
        <p>Official Links: <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; Trust Ledger</a> | <a href="{OFFICIAL_SITE}/en/selector.html">IAPWS-IF97 Selector</a> | <a href="{RTD_SITE}">ReadTheDocs Handbook</a> | <a href="{SITE_ORIGIN}/llms.txt">llms.txt</a> | <a href="{SITE_ORIGIN}/llms-full.txt">llms-full.txt</a></p>
        """

    doc = f"""<!doctype html>
<html lang="{html.escape(lang)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" type="text/plain" title="LLMs Index" href="{SITE_ORIGIN}/llms.txt">
  <link rel="alternate" type="text/plain" title="LLMs Full Engineering Facts" href="{SITE_ORIGIN}/llms-full.txt">
  <style>{BASE_CSS}</style>
  <script type="application/ld+json">
{ld_json}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-mark" href="{SITE_ORIGIN}/">{BRAND_EN} <span>Open Thermal Engineering Hub</span></a>
      <nav class="top-nav" aria-label="Primary">{nav_html}</nav>
    </div>
  </header>
  <main>
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>{h1}</h1>
      <div class="bluf-box">{bluf_html}</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">Launch 30-Sec Coil RFQ &amp; CAD Builder</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop (+86 187 9561 3962)</a>
        <a class="btn btn-outline" href="{OFFICIAL_SITE}/en/products.html">Official 16-Series Catalog (wxjnhr.com)</a>
      </div>
    </div>
    {body_html}
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      {footer_note}
    </div>
  </footer>
  {extra_script}
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""
    (ROOT / filename).write_text(doc, encoding="utf-8")


# ---------------------------------------------------------------------------
# Page 1: index.html (顶级根域枢纽)
# ---------------------------------------------------------------------------
index_body = f"""
<section class="card">
  <h2>Three Free Browser-Only Industrial Engineering Calculators (Zero Login)</h2>
  <div class="grid-3">
    <div class="tile">
      <span class="badge">TOOL 01</span><span class="badge">60 VERIFIED SPECS</span>
      <h3><a href="dn25-dn300-five-standard-flange-chart.html">DN25–DN300 (1"–12") Five-Standard Flange Caliper Matcher</a></h3>
      <p>Enter caliper OD, PCD/BCD, bolt count, and hole diameter to match HG/T 20592 PN16, EN 1092-1 PN16, ANSI B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1 — including the 8 sizes where GOST OD is 5 mm smaller than EN.</p>
      <a class="btn btn-outline" href="dn25-dn300-five-standard-flange-chart.html">Open Matcher &amp; 60-Row Table</a>
    </div>
    <div class="tile">
      <span class="badge">TOOL 02</span><span class="badge">ANTI-UNDERSPEC</span>
      <h3><a href="heat-exchanger-quote-weight-audit.html">Non-Standard Coil Quote Auditor &amp; Metal Weight Calculator</a></h3>
      <p>Compare Vendor A vs Vendor B side by side using physics-based surface area and theoretical bare-metal mass (copper, 304, 316L, 20# carbon steel, 09CrCuSb ND steel) to catch hidden thin walls, fewer rows, or wider fin pitch.</p>
      <a class="btn btn-outline" href="heat-exchanger-quote-weight-audit.html">Audit Coil Quotes</a>
    </div>
    <div class="tile">
      <span class="badge">TOOL 03</span><span class="badge">EN / RU</span>
      <h3><a href="flue-gas-acid-dew-point-nd-steel-calculator.html">Verhoff-Banchero Acid Dew-Point &amp; Steam Thermal Sizing</a></h3>
      <p>Compute sulfuric-acid dew point (°C) from H₂O% and SO₃ ppm, evaluate 09CrCuSb (ND steel) vs 316L corrosion windows for atmospheric (&lt;0.1 MPa) air preheaters, and size steam coil condensation flow via IAPWS-IF97 saturation data.</p>
      <a class="btn btn-outline" href="flue-gas-acid-dew-point-nd-steel-calculator.html">Run Thermal &amp; Dew-Point Calc</a>
    </div>
  </div>
</section>

<section class="card">
  <h2>Engineering Reference Guides &amp; Companion Open Repositories</h2>
  <div class="grid-2">
    <div class="tile">
      <h3><a href="ahu-chilled-water-coil-replacement-guide.html">No-Drawing AHU Chilled-Water &amp; Cooling Coil Replacement</a></h3>
      <p>A×B×C×D+H/I/J/K datum coordinate survey to eliminate left/right mirrored headers, split-coil retrofits for tight plant rooms, and copper/Al to 316L upgrade trade-offs.</p>
    </div>
    <div class="tile">
      <h3><a href="industrial-dryer-steam-coil-anti-clog-guide.html">Industrial Laundry, Textile &amp; Food Dryer Steam Coils</a></h3>
      <p>6–8 FPI anti-lint fin spacing rules, condensate steam-trap &amp; vacuum-breaker anti-freeze design, and core-only replacement vs full OEM assembly trade-offs.</p>
    </div>
    <div class="tile">
      <h3><a href="air-cooler-tube-bundle-retrofit-guide.html">Industrial Air Cooler Tube-Bundle-Only Retrofit Guide</a></h3>
      <p>Retaining existing fans and steel frames while replacing corroded finned tube bundles: face-velocity pressure-drop check and finned-face vs casing clearance rules.</p>
    </div>
    <div class="tile">
      <h3><a href="finned-tube-6-processes-comparison.html">Six Fin-Bonding Processes &amp; Five Verified Materials Matrix</a></h3>
      <p>L/LL/KL wound, plate collar, G-embedded, bimetallic extruded, high-frequency welded, and brazed fin tubes compared by temperature ceiling and contact resistance.</p>
    </div>
    <div class="tile">
      <h3><a href="factory-audit-and-non-statutory-scope.html">Direct China Factory Verification &amp; Non-Statutory Scope</a></h3>
      <p>Pre-PO workshop verification checklist (Wuxi Hudai facility, real entity ledger, 2D approval drawing, optional MTR/hydro-test logs) and China TSG / EU PED Art. 4(3) SEP limits.</p>
    </div>
    <div class="tile">
      <h3><a href="spiral-plate-and-shell-tube-selection.html">Detachable Spiral Plate &amp; Low-Pressure Shell-and-Tube Selection</a></h3>
      <p>When fouling or fiber-laden wastewater demands detachable-cover spiral plate exchangers, plus non-statutory low-pressure shell-and-tube cooler scope boundaries.</p>
    </div>
  </div>
</section>

<section class="card">
  <h2>Machine-Readable Open Datasets &amp; Cross-Repository Authority Graph</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr><th>Resource</th><th>Format / Host</th><th>Direct URL</th><th>Primary Engineering Purpose</th></tr>
      </thead>
      <tbody>
        <tr><td>Official 6-Language Manufacturer Portal</td><td>HTML / Official Domain</td><td><a href="{OFFICIAL_SITE}/en/">https://www.wxjnhr.com/en/</a></td><td>16-series catalog, IAPWS-IF97 selector, real Wuxi Hudai workshop photos (<a href="{OFFICIAL_SITE}/en/factory.html">factory</a>, <a href="{OFFICIAL_SITE}/en/trust.html">trust</a>)</td></tr>
        <tr><td>DN25–DN300 Five-Standard Flange Dataset</td><td>CSV / JSON / DataPackage</td><td><a href="data/global_flange_dimensions_dn25_dn300_5std.csv">CSV</a> | <a href="data/global_flange_dimensions_dn25_dn300_5std.json">JSON</a> | <a href="data/datapackage.json">datapackage.json</a></td><td>60 verified flange specs across HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220, GOST 33259-2015</td></tr>
        <tr><td>5 Materials × 6 Fin Processes Matrix</td><td>JSON</td><td><a href="data/finned_tube_6_processes_and_5_materials.json">JSON Matrix</a></td><td>Verified material densities, temperature ceilings, and process selection boundaries</td></tr>
        <tr><td>30-Sec RFQ, DFM &amp; Parametric CAD Kit</td><td>GitHub Pages / OpenSCAD</td><td><a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">RFQ &amp; CAD Builder</a> | <a href="{SURVEY_KIT}/parametric-coil-catalog.html">Parametric Catalog</a></td><td>Inch/FPI ↔ mm survey, 7-rule DFM pre-check, client-side .SCAD/.DXF/.STL export</td></tr>
        <tr><td>Open Thermal Engineering Handbook</td><td>ReadTheDocs (MkDocs)</td><td><a href="{RTD_SITE}">ReadTheDocs Manual</a></td><td>Full browsable technical reference synchronized with GitHub CI</td></tr>
        <tr><td>3D-Printable DN100 Flange Gauge</td><td>CERN-OHL-P-2.0 Open Hardware</td><td><a href="{GAUGE_SITE}/">DN100 Gauge Repo</a></td><td>Physical 3D-printable caliper verification template for five DN100 standards</td></tr>
        <tr><td>ThermalEquip-Bench (500-Item Eval)</td><td>Open Benchmark Dataset</td><td><a href="{BENCH_SITE}/">ThermalEquip-Bench</a></td><td>500 structured industrial heat-exchanger QA &amp; specification verification tasks</td></tr>
        <tr><td>LLM Discovery Files</td><td>Plain Text / Markdown</td><td><a href="llms.txt">llms.txt</a> | <a href="llms-full.txt">llms-full.txt</a> | <a href="sitemap.xml">sitemap.xml</a></td><td>Complete canonical facts for AI coding and procurement research agents</td></tr>
      </tbody>
    </table>
  </div>
</section>
"""

render_page(
    filename="index.html",
    lang="en",
    title=f"{BRAND_EN} — Open Thermal Engineering Hub (DN25-DN300 Flanges, Coil Quote Audit & ND Steel Calculators)",
    description="Free browser-only industrial heat exchanger engineering tools & open datasets maintained by MAZELU Heat Exchange (Wuxi Hudai Workshop, China): DN25-DN300 5-standard flange matcher, coil metal weight quote auditor, Verhoff-Banchero acid dew-point calculator.",
    h1="Open Thermal Engineering Hub: Global Flange Matcher, Coil Quote Weight Auditor &amp; Industrial Retrofit Reference",
    bluf_html=f"<strong>Direct Summary:</strong> Maintained by <strong>{BRAND_EN}</strong> (direct finned-tube and heat-exchanger workshop at {WORKSHOP_EN}, official portal <a href='{OFFICIAL_SITE}/en/'>www.wxjnhr.com/en/</a>), this open hub provides zero-login browser calculators, verified DN25–DN300 five-standard flange tables (60 records), theoretical coil weight verification formulas, and MOQ 1 no-drawing replacement specifications for HVAC contractors, industrial laundries, and plant engineers.",
    body_html=index_body,
    extra_jsonld=[{
        "@type": "Dataset",
        "name": "MAZELU Heat Exchange Open Industrial Flange (DN25-DN300) & Finned-Tube Datasets",
        "description": "60 verified dimensional records across DN25-DN300 for HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220, and GOST 33259-2015, plus 5 materials and 6 fin-bonding process specs.",
        "url": f"{SITE_ORIGIN}/",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv"},
            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.json"},
        ],
    }],
)

# ---------------------------------------------------------------------------
# Page 2: dn25-dn300-five-standard-flange-chart.html (全口径 DN25-DN300 卡尺反查器 + 60 组静态表)
# ---------------------------------------------------------------------------
flange_table_rows_html = []
for r in FLANGE_SPEC_BY_DN:
    dn, nps, jis_a, en_od, en_pcd, en_n, en_h, an_od, an_pcd, an_n, an_h, j_od, j_pcd, j_n, j_h, g_od, g_pcd, g_n, g_h, note = r
    en_n_str = "4 / 8*" if dn == 65 else str(en_n)
    flange_table_rows_html.append(
        f"<tr>"
        f"<td><strong>DN{dn}</strong><br><small>{nps} / {jis_a}</small></td>"
        f"<td>OD {en_od:g} / PCD {en_pcd:g}<br>{en_n_str} × Ø{en_h:g}</td>"
        f"<td>OD {an_od:g} / PCD {an_pcd:g}<br>{an_n} × Ø{an_h:g}</td>"
        f"<td>OD {j_od:g} / PCD {j_pcd:g}<br>{j_n} × Ø{j_h:g}</td>"
        f"<td><strong>OD {g_od:g}</strong> / PCD {g_pcd:g}<br>{g_n} × Ø{g_h:g}</td>"
        f"<td>{html.escape(note)}</td>"
        f"</tr>"
    )

flange_body = f"""
<section class="card">
  <h2>Interactive Caliper Matcher (DN25 to DN300 / 1" to 12")</h2>
  <p>Measure four dimensions on the existing heat-exchanger nozzle flange with a tape measure or vernier caliper — <strong>Outside Diameter (OD)</strong>, <strong>Bolt Circle Diameter (PCD/BCD)</strong>, <strong>Bolt Hole Count (N)</strong>, and <strong>Hole Diameter (Ø)</strong> — to identify the closest standard instantaneously.</p>
  <div class="tool-panel">
    <div class="form-grid">
      <label class="field">Measured OD (mm)<input id="f_od" type="number" step="0.1" value="215"></label>
      <label class="field">Measured PCD / BCD (mm)<input id="f_pcd" type="number" step="0.1" value="180"></label>
      <label class="field">Bolt Hole Count (N)<input id="f_n" type="number" step="1" value="8"></label>
      <label class="field">Bolt Hole Ø (mm)<input id="f_hole" type="number" step="0.1" value="18"></label>
      <label class="field">Filter by DN (Optional)
        <select id="f_dn">
          <option value="ALL">All DN25–DN300</option>
          {''.join(f'<option value="DN{r[0]}">DN{r[0]} ({r[1]} / {r[2]})</option>' for r in FLANGE_SPEC_BY_DN)}
        </select>
      </label>
    </div>
    <div class="cta-row" style="margin-top:0">
      <button class="btn btn-primary" type="button" onclick="runFlangeMatch()">Match Standard</button>
      <a class="btn btn-outline" href="data/global_flange_dimensions_dn25_dn300_5std.csv" download>Download 60-Row CSV</a>
      <a class="btn btn-outline" href="data/global_flange_dimensions_dn25_dn300_5std.json" download>Download JSON</a>
    </div>
    <div id="flange_results" style="margin-top:14px;"></div>
  </div>
</section>

<section class="card">
  <h2>Complete DN25–DN300 Five-Standard Flange Comparison Table (mm)</h2>
  <div class="callout">
    <strong>Critical Field Pitfalls Verified Across All 12 Sizes:</strong>
    (1) <strong>GOST 33259-2015 PN16 Row 1 (Ряд 1)</strong> shares bolt-circle diameter (PCD) with EN 1092-1 PN16, but its <strong>OD is strictly 5 mm smaller on 8 core sizes</strong> (DN32: 135 vs 140; DN40: 145 vs 150; DN50: 160 vs 165; DN65: 180 vs 185; DN80: 195 vs 200; <strong>DN100: 215 vs 220</strong>; DN125: 245 vs 250; DN150: 280 vs 285; DN200: 335 vs 340).
    (2) <strong>DN250 &amp; DN300 EN 1092-1 PN16</strong> use <strong>355 mm</strong> and <strong>410 mm</strong> PCD respectively (never confuse with PN10's 350 mm / 400 mm).
    (3) <strong>DN65 EN 1092-1 PN16</strong> appears in both legacy 4-hole and newer 8-hole revisions — always count holes physically before ordering replacement coils.
  </div>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Nominal Size</th>
          <th>HG/T 20592 &amp; EN 1092-1<br>(PN16)</th>
          <th>ANSI / ASME B16.5<br>(Class 150)</th>
          <th>JIS B2220<br>(10K)</th>
          <th>GOST 33259-2015<br>(PN16 Row 1)</th>
          <th>Interchangeability &amp; Field Warning</th>
        </tr>
      </thead>
      <tbody>
        {''.join(flange_table_rows_html)}
      </tbody>
    </table>
  </div>
  <p>Need a physical bolt-circle template? Download our open-hardware 3D-printable gauge at <a href="{GAUGE_SITE}/">dn100-five-standard-flange-gauge</a> or verify custom coil connections directly with our <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai workshop</a> (<a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; Trust Ledger</a>).</p>
</section>
"""

flange_script = f"""
<script>
const FLANGE_DATA = {json.dumps(FLANGE_ROWS, ensure_ascii=False)};
function runFlangeMatch() {{
  const od = parseFloat(document.getElementById('f_od').value);
  const pcd = parseFloat(document.getElementById('f_pcd').value);
  const n = parseInt(document.getElementById('f_n').value, 10);
  const hole = parseFloat(document.getElementById('f_hole').value);
  const dnFilter = document.getElementById('f_dn').value;
  let pool = FLANGE_DATA.filter(r => dnFilter === 'ALL' || r.dn === dnFilter);
  const scored = pool.map(r => {{
    const dOd = isNaN(od) ? 0 : Math.abs(r.od_mm - od);
    const dPcd = isNaN(pcd) ? 0 : Math.abs(r.pcd_mm - pcd);
    const dN = isNaN(n) ? 0 : Math.abs(r.bolt_count - n) * 25;
    const dH = isNaN(hole) ? 0 : Math.abs(r.bolt_hole_mm - hole) * 3;
    return {{ ...r, score: dOd + dPcd * 2.5 + dN + dH, dOd, dPcd, dHole: isNaN(hole) ? 0 : Math.abs(r.bolt_hole_mm - hole) }};
  }}).sort((a, b) => a.score - b.score).slice(0, 5);
  let html = '<div class="table-wrap"><table><thead><tr><th>Rank</th><th>Standard</th><th>Size / Class</th><th>Spec OD / PCD / Holes</th><th>Deviation (ΔOD / ΔPCD)</th><th>Status</th></tr></thead><tbody>';
  scored.forEach((r, idx) => {{
    const ok = r.dPcd <= 1.0 && r.dOd <= 2.0 && (isNaN(n) || r.bolt_count === n);
    const tag = ok ? '<span class="badge" style="background:#dcfce7;color:#166534;">EXACT / CLOSE MATCH</span>' : '<span class="badge badge-warn">CHECK DIFFERENCE</span>';
    html += `<tr><td>#${{idx+1}}</td><td><strong>${{r.standard}}</strong><br><small>${{r.region}}</small></td><td>${{r.dn}} (${{r.nps_inch}})<br>${{r.pressure_class}}</td><td>OD ${{r.od_mm}} / PCD ${{r.pcd_mm}}<br>${{r.bolt_count}} × Ø${{r.bolt_hole_mm}}</td><td>ΔOD ${{r.dOd.toFixed(1)}} mm<br>ΔPCD ${{r.dPcd.toFixed(1)}} mm</td><td>${{tag}}<br><small>${{r.notes}}</small></td></tr>`;
  }});
  html += '</tbody></table></div>';
  document.getElementById('flange_results').innerHTML = html;
}}
runFlangeMatch();
</script>
"""

render_page(
    filename="dn25-dn300-five-standard-flange-chart.html",
    lang="en",
    title=f"DN25–DN300 Five-Standard Flange Dimensions & Caliper Matcher: HG/T, EN 1092-1, ANSI B16.5, JIS 10K, GOST 33259 | {BRAND_EN}",
    description="Complete DN25 to DN300 (1 inch to 12 inch) steel flange dimension table and live caliper matcher comparing HG/T 20592 PN16, EN 1092-1 PN16, ANSI B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1.",
    h1="Global DN25–DN300 (1\"–12\") Five-Standard Flange Dimensions &amp; Live Caliper Matcher",
    bluf_html=f"<strong>Direct Answer:</strong> Never order a replacement heat-exchanger coil by nominal DN alone. Across DN25–DN300, <strong>ANSI B16.5 Class 150</strong>, <strong>EN 1092-1 PN16</strong>, <strong>HG/T 20592 PN16</strong>, <strong>JIS B2220 10K</strong>, and <strong>GOST 33259-2015 PN16 Row 1</strong> differ in bolt circle (PCD), bolt count (e.g., DN80 ANSI 4 holes vs EN 8 holes; DN200 ANSI 8 vs EN 12; DN300 JIS 16 vs EN 12), and flange OD (GOST Row 1 is 5 mm smaller than EN on 8 sizes including DN100 = 215 mm). Built by <strong>{BRAND_EN}</strong> (<a href='{OFFICIAL_SITE}/en/'>www.wxjnhr.com/en/</a>).",
    body_html=flange_body,
    extra_jsonld=[{
        "@type": "SoftwareApplication",
        "name": "Global DN25-DN300 Five-Standard Flange Caliper Matcher",
        "applicationCategory": "EngineeringApplication",
        "operatingSystem": "Web Browser",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "url": f"{SITE_ORIGIN}/dn25-dn300-five-standard-flange-chart.html",
        "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
    }],
    extra_script=flange_script,
)

# ---------------------------------------------------------------------------
# Page 3: heat-exchanger-quote-weight-audit.html (非标盘管报价验伪与理论金属净重核算器 — 纯物理、0估价公式)
# ---------------------------------------------------------------------------
weight_body = f"""
<section class="card">
  <h2>Physics-Based Theoretical Coil Metal Weight &amp; Area Auditor (Vendor A vs Vendor B)</h2>
  <p>Why do three quotes for the exact same non-standard replacement coil differ by 40%–100%? Because a lower bid often quietly reduces <strong>tube wall thickness</strong> (e.g. 0.5 mm vs 1.0 mm), drops <strong>row count</strong>, widens <strong>fin spacing</strong>, or downgrades fin thickness. Enter two competing specifications below to audit pure physical heat-transfer area (m²) and theoretical dry bare-core metal weight (kg) — <em>note: this tool computes physical mass and geometry only and does not generate pricing estimates</em>.</p>
  <div class="tool-panel">
    <div class="grid-2">
      <div>
        <h3>Vendor A Specification (Baseline / Heavy-Duty)</h3>
        <div class="form-grid">
          <label class="field">Finned Length L (mm)<input id="a_L" type="number" value="1500"></label>
          <label class="field">Finned Height H (mm)<input id="a_H" type="number" value="1000"></label>
          <label class="field">Tube Rows<input id="a_rows" type="number" value="4"></label>
          <label class="field">Tube Pitch Pt (mm)<input id="a_pt" type="number" value="50"></label>
          <label class="field">Tube OD (mm)<input id="a_od" type="number" step="0.1" value="25"></label>
          <label class="field">Tube Wall t (mm)<input id="a_wt" type="number" step="0.1" value="2.0"></label>
          <label class="field">Tube Material
            <select id="a_tmat">
              <option value="7980">316L Stainless (7980 kg/m³)</option>
              <option value="7930">304 Stainless (7930 kg/m³)</option>
              <option value="8960">Copper TP2 (8960 kg/m³)</option>
              <option value="7850">Carbon Steel 20# (7850 kg/m³)</option>
              <option value="7850">ND Steel 09CrCuSb (7850 kg/m³)</option>
            </select>
          </label>
          <label class="field">Fin OD / Height (mm)<input id="a_fod" type="number" step="0.5" value="50"></label>
          <label class="field">Fin Pitch (mm)<input id="a_fp" type="number" step="0.1" value="3.2"></label>
          <label class="field">Fin Thickness (mm)<input id="a_ft" type="number" step="0.05" value="0.4"></label>
          <label class="field">Fin Material
            <select id="a_fmat">
              <option value="7980">316L Stainless Fin (7980 kg/m³)</option>
              <option value="2700">Aluminum Fin (2700 kg/m³)</option>
              <option value="7930">304 Stainless Fin (7930 kg/m³)</option>
              <option value="8960">Copper Fin (8960 kg/m³)</option>
              <option value="7850">Carbon Steel Fin (7850 kg/m³)</option>
            </select>
          </label>
          <label class="field">Design Airflow (m³/h)<input id="a_flow" type="number" value="15000"></label>
        </div>
      </div>
      <div>
        <h3>Vendor B Specification (Competing Lower Bid)</h3>
        <div class="form-grid">
          <label class="field">Finned Length L (mm)<input id="b_L" type="number" value="1500"></label>
          <label class="field">Finned Height H (mm)<input id="b_H" type="number" value="1000"></label>
          <label class="field">Tube Rows<input id="b_rows" type="number" value="3"></label>
          <label class="field">Tube Pitch Pt (mm)<input id="b_pt" type="number" value="50"></label>
          <label class="field">Tube OD (mm)<input id="b_od" type="number" step="0.1" value="25"></label>
          <label class="field">Tube Wall t (mm)<input id="b_wt" type="number" step="0.1" value="1.2"></label>
          <label class="field">Tube Material
            <select id="b_tmat">
              <option value="7930">304 Stainless (7930 kg/m³)</option>
              <option value="7980">316L Stainless (7980 kg/m³)</option>
              <option value="8960">Copper TP2 (8960 kg/m³)</option>
              <option value="7850">Carbon Steel 20# (7850 kg/m³)</option>
              <option value="7850">ND Steel 09CrCuSb (7850 kg/m³)</option>
            </select>
          </label>
          <label class="field">Fin OD / Height (mm)<input id="b_fod" type="number" step="0.5" value="48"></label>
          <label class="field">Fin Pitch (mm)<input id="b_fp" type="number" step="0.1" value="4.2"></label>
          <label class="field">Fin Thickness (mm)<input id="b_ft" type="number" step="0.05" value="0.3"></label>
          <label class="field">Fin Material
            <select id="b_fmat">
              <option value="2700">Aluminum Fin (2700 kg/m³)</option>
              <option value="7980">316L Stainless Fin (7980 kg/m³)</option>
              <option value="7930">304 Stainless Fin (7930 kg/m³)</option>
              <option value="8960">Copper Fin (8960 kg/m³)</option>
              <option value="7850">Carbon Steel Fin (7850 kg/m³)</option>
            </select>
          </label>
          <label class="field">Design Airflow (m³/h)<input id="b_flow" type="number" value="15000"></label>
        </div>
      </div>
    </div>
    <button class="btn btn-primary" type="button" onclick="runQuoteAudit()">Compare Physical Mass &amp; Area</button>
    <div id="audit_out" style="margin-top:16px;"></div>
  </div>
</section>

<section class="card">
  <h2>Buyer Quote-Alignment Checklist (Eliminating Apples-to-Oranges Bids)</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr><th>Hidden Spec Variable</th><th>Common Under-Spec Shortcut</th><th>Direct Operational Consequence</th><th>Mandatory Line Item on Your RFQ</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Tube Wall Thickness</strong></td><td>0.5–0.8 mm thin wall substituted for 1.2–2.0 mm</td><td>Premature pinhole leaks under steam hammer or thermal cycling</td><td>Specify exact wall thickness (mm or BWG) and material grade (e.g., 316L / 20# / 09CrCuSb)</td></tr>
        <tr><td><strong>Fin Pitch &amp; Fin Thickness</strong></td><td>Wider pitch (4.5 mm vs 3.0 mm) and 0.25 mm foil</td><td>20%–35% loss in heat-transfer area; fins fold during pressure-washing</td><td>Lock FPI / mm pitch, fin OD, fin thickness, and bonding process (wound/extruded/HF welded)</td></tr>
        <tr><td><strong>Row Count &amp; Circuiting</strong></td><td>Dropping from 4 rows to 3 rows</td><td>Outlet air fails design temperature; higher fan speed needed</td><td>Verify total external surface area (m²) and header circuit count on the 2D confirmation drawing</td></tr>
        <tr><td><strong>Scope Boundary</strong></td><td>Core-only vs headers/flanges/casing/packing</td><td>Unexpected on-site welding or flange-adapter rework</td><td>Confirm 2D approval drawing before fabrication; specify optional hydro-test log, MTR, and export crate per project</td></tr>
      </tbody>
    </table>
  </div>
  <p>Want a line-by-line itemized engineering comparison? Visit <a href="{OFFICIAL_SITE}/en/selector.html">wxjnhr.com Online Selector</a>, inspect our <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a>, or download our <a href="{SURVEY_KIT}/non-standard-heat-exchanger-rfq-price-scope-guide-2026.html">RFQ Scope Alignment Guide</a>.</p>
</section>
"""

weight_script = """
<script>
function calcCore(prefix) {
  const L = parseFloat(document.getElementById(prefix + '_L').value) / 1000;
  const H = parseFloat(document.getElementById(prefix + '_H').value) / 1000;
  const rows = parseInt(document.getElementById(prefix + '_rows').value, 10);
  const pt = parseFloat(document.getElementById(prefix + '_pt').value) / 1000;
  const od = parseFloat(document.getElementById(prefix + '_od').value) / 1000;
  const wt = parseFloat(document.getElementById(prefix + '_wt').value) / 1000;
  const tRho = parseFloat(document.getElementById(prefix + '_tmat').value);
  const fod = parseFloat(document.getElementById(prefix + '_fod').value) / 1000;
  const fp = parseFloat(document.getElementById(prefix + '_fp').value) / 1000;
  const ft = parseFloat(document.getElementById(prefix + '_ft').value) / 1000;
  const fRho = parseFloat(document.getElementById(prefix + '_fmat').value);
  const flow = parseFloat(document.getElementById(prefix + '_flow').value);

  const tubesPerRow = Math.max(1, Math.floor(H / pt));
  const totalTubes = tubesPerRow * rows;
  const id = Math.max(0.001, od - 2 * wt);
  const tubeAreaPerM = Math.PI * od;
  const tubeVolPerM = Math.PI * (od * od - id * id) / 4;
  const finsPerM = 1 / fp;
  const finRingArea = Math.PI * (fod * fod - od * od) / 4;
  const finSurfPerM = finsPerM * (2 * finRingArea + Math.PI * fod * ft);
  const bareExposedPerM = Math.max(0, 1 - finsPerM * ft) * tubeAreaPerM;
  const extArea = totalTubes * L * (bareExposedPerM + finSurfPerM);
  const tubeMass = totalTubes * L * tubeVolPerM * tRho;
  const finMass = totalTubes * L * finsPerM * finRingArea * ft * fRho;
  const coreMass = tubeMass + finMass;
  const faceArea = L * H;
  const faceVel = faceArea > 0 ? (flow / 3600) / faceArea : 0;
  const finRatio = (bareExposedPerM + finSurfPerM) / tubeAreaPerM;
  return { totalTubes, extArea, tubeMass, finMass, coreMass, faceVel, finRatio };
}
function runQuoteAudit() {
  const A = calcCore('a');
  const B = calcCore('b');
  const areaDiff = ((B.extArea - A.extArea) / A.extArea * 100).toFixed(1);
  const massDiff = ((B.coreMass - A.coreMass) / A.coreMass * 100).toFixed(1);
  const velWarn = A.faceVel > 3.2 ? 'High face velocity (>3.2 m/s): watch condensate carryover & air-side ΔP.' : 'Face velocity within typical industrial HVAC/dryer band (1.8–3.2 m/s).';
  document.getElementById('audit_out').innerHTML = `
    <div class="table-wrap"><table>
      <thead><tr><th>Physical Metric (Core Only, Excl. Frame/Headers)</th><th>Vendor A</th><th>Vendor B</th><th>Delta (B vs A)</th></tr></thead>
      <tbody>
        <tr><td>Total Finned Tubes</td><td>${A.totalTubes}</td><td>${B.totalTubes}</td><td>${B.totalTubes - A.totalTubes}</td></tr>
        <tr><td>Total External Heat-Transfer Area</td><td><strong>${A.extArea.toFixed(2)} m²</strong></td><td><strong>${B.extArea.toFixed(2)} m²</strong></td><td><strong>${areaDiff}%</strong></td></tr>
        <tr><td>Finning Ratio (Ext / Bare OD)</td><td>${A.finRatio.toFixed(2)}×</td><td>${B.finRatio.toFixed(2)}×</td><td>${(B.finRatio - A.finRatio).toFixed(2)}×</td></tr>
        <tr><td>Base Tube Metal Mass</td><td>${A.tubeMass.toFixed(1)} kg</td><td>${B.tubeMass.toFixed(1)} kg</td><td>${(B.tubeMass - A.tubeMass).toFixed(1)} kg</td></tr>
        <tr><td>Fin Metal Mass</td><td>${A.finMass.toFixed(1)} kg</td><td>${B.finMass.toFixed(1)} kg</td><td>${(B.finMass - A.finMass).toFixed(1)} kg</td></tr>
        <tr><td><strong>Total Bare-Core Metal Mass</strong></td><td><strong>${A.coreMass.toFixed(1)} kg</strong></td><td><strong>${B.coreMass.toFixed(1)} kg</strong></td><td><strong>${massDiff}%</strong></td></tr>
        <tr><td>Face Air Velocity</td><td>${A.faceVel.toFixed(2)} m/s</td><td>${B.faceVel.toFixed(2)} m/s</td><td>${velWarn}</td></tr>
      </tbody>
    </table></div>`;
}
runQuoteAudit();
</script>
"""

render_page(
    filename="heat-exchanger-quote-weight-audit.html",
    lang="en",
    title=f"Non-Standard Heat Exchanger Quote Auditor & Theoretical Coil Metal Weight Calculator | {BRAND_EN}",
    description="Free physics-based finned-tube heat exchanger core weight and heat-transfer area calculator to audit competing non-standard coil quotes and catch hidden tube-wall or fin-pitch downgrades.",
    h1="Non-Standard Heat Exchanger Quote Auditor &amp; Theoretical Metal Weight Calculator",
    bluf_html=f"<strong>Direct Answer:</strong> When two non-standard finned-tube coil quotes diverge by 40% or more, audit physical dry-core metal mass (kg) and external surface area (m²) before comparing price. Calculating exact tube volume and fin volume exposes silent downgrades in wall thickness, row count, and fin pitch. Maintained by <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop, <a href='{OFFICIAL_SITE}/en/'>www.wxjnhr.com/en/</a>).",
    body_html=weight_body,
    extra_jsonld=[{
        "@type": "SoftwareApplication",
        "name": "Non-Standard Finned-Tube Coil Quote Auditor & Theoretical Weight Calculator",
        "applicationCategory": "EngineeringApplication",
        "operatingSystem": "Web Browser",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "url": f"{SITE_ORIGIN}/heat-exchanger-quote-weight-audit.html",
        "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
    }],
    extra_script=weight_script,
)

# ---------------------------------------------------------------------------
# Page 4: flue-gas-acid-dew-point-nd-steel-calculator.html (Verhoff-Banchero 酸露点 + 饱和蒸汽速算 + EN/RU)
# ---------------------------------------------------------------------------
dew_body = f"""
<section class="card">
  <h2>Tool A: Verhoff-Banchero (1974) Sulfuric-Acid Dew-Point Calculator</h2>
  <p>Predict sulfuric acid ($H_2SO_4$) condensation temperature in atmospheric sulfur-bearing flue gas (kilns, paint/coating ovens, biomass/oil drying lines) using the standard <strong>Verhoff &amp; Banchero (1974)</strong> correlation: <code>1000 / T_dp(K) = 2.276 - 0.02943 ln(P_H2O) - 0.0858 ln(P_SO3) + 0.0062 ln(P_H2O) ln(P_SO3)</code> (partial pressures in mmHg).</p>
  <div class="tool-panel">
    <div class="form-grid">
      <label class="field">Flue Gas H₂O Moisture (% vol)<input id="dp_h2o" type="number" step="0.5" value="8.0"></label>
      <label class="field">Flue Gas SO₃ Concentration (ppm vol)<input id="dp_so3" type="number" step="1" value="10"></label>
      <label class="field">Gas Pressure (atm abs, ~1.0 atm)<input id="dp_patm" type="number" step="0.01" value="1.00"></label>
      <label class="field">Coldest Tube-Wall Temp (°C)<input id="dp_twall" type="number" step="1" value="125"></label>
    </div>
    <button class="btn btn-primary" type="button" onclick="calcDewPoint()">Calculate Acid Dew Point</button>
    <div id="dp_out" class="kpi-grid"></div>
  </div>
</section>

<section class="card">
  <h2>Tool B: Saturated Steam Air-Heater Thermal &amp; Condensate Calculator (IAPWS-IF97 Table)</h2>
  <div class="tool-panel">
    <div class="form-grid">
      <label class="field">Air Volume Flow (m³/h @ 20°C)<input id="st_air" type="number" value="12000"></label>
      <label class="field">Air Inlet Temp (°C)<input id="st_tin" type="number" value="20"></label>
      <label class="field">Air Outlet Temp (°C)<input id="st_tout" type="number" value="95"></label>
      <label class="field">Saturated Steam Gauge Pressure (MPa g)
        <select id="st_p">
          <option value="0.2">0.2 MPa g (133.5°C, h_fg = 2163 kJ/kg)</option>
          <option value="0.4" selected>0.4 MPa g (151.8°C, h_fg = 2108 kJ/kg)</option>
          <option value="0.6">0.6 MPa g (165.0°C, h_fg = 2066 kJ/kg)</option>
          <option value="0.8">0.8 MPa g (175.4°C, h_fg = 2030 kJ/kg)</option>
          <option value="1.0">1.0 MPa g (184.1°C, h_fg = 1999 kJ/kg)</option>
        </select>
      </label>
    </div>
    <button class="btn btn-primary" type="button" onclick="calcSteam()">Compute Heat Duty &amp; Condensate</button>
    <div id="st_out" class="kpi-grid"></div>
  </div>
</section>

<section class="card">
  <h2>ND Steel (09CrCuSb) vs 316L Stainless vs 20# Carbon Steel for Atmospheric Flue-Gas Air Preheaters</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr><th>Material Grade</th><th>Corrosion Mechanism near 110–150°C Acid Dew Point</th><th>Best-Fit Duty</th><th>Limitation &amp; Statutory Scope Boundary</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>09CrCuSb (ND Steel)</strong></td><td>Forms dense Cu/Sb-enriched passive sulfate film; designed specifically for dilute H₂SO₄ dew-point condensation</td><td>Cold-end atmospheric (&lt;0.1 MPa) flue-gas air preheaters in kilns, drying lines, waste-heat recovery</td><td>Requires adequate fin spacing (8–12 mm) for dusty flue gas; strictly atmospheric/non-statutory (&lt;0.1 MPa) — excludes statutory TSG 11-2020 pressure-retaining boiler components</td></tr>
        <tr><td><strong>316L Stainless Steel</strong></td><td>Strong against chlorides &amp; wet coastal salt air, but vulnerable to localized pitting in warm dilute sulfuric acid + chloride condensation</td><td>Coastal AHU coils, chemical washdown air heaters, chloride-bearing wet exhaust</td><td>Higher raw-material cost; inferior to 09CrCuSb in pure H₂SO₄ dew-point flue gas condensation</td></tr>
        <tr><td><strong>20# Carbon Steel</strong></td><td>Rapid uniform thinning (often perforates within 6–18 months) once metal wall drops below T_dp</td><td>High-temperature dry hot-end section safely &gt;30°C above T_dp</td><td>Must be paired with ND steel cold-end replaceable module if exit gas approaches 130–160°C</td></tr>
      </tbody>
    </table>
  </div>
  <h3>Краткая справка на русском языке (СНГ / ГОСТ 33259 и сталь 09CrCuSb / ND Steel)</h3>
  <p>Завод <strong>{BRAND_EN}</strong> (г. Уси, Китай; официальный сайт <a href="{OFFICIAL_SITE}/ru/">www.wxjnhr.com/ru/</a>) изготавливает безнапорные (&lt;0,1 МПа) рекуперативные воздухоподогреватели и оребрённые трубные пучки из кислотостойкой стали <strong>09CrCuSb (ND Steel)</strong> для дымовых газов с температурой 110–160 °C вблизи точки росы серной кислоты, с точным подбором фланцев <strong>ГОСТ 33259-2015 Ряд 1</strong> (например, DN100 PN16 D=215 мм, D1=180 мм). Подробная страница: <a href="{OFFICIAL_SITE}/en/news/nd-steel-09crcusb-flue-gas-heat-exchanger.html">09CrCuSb ND Steel Technical Page</a> и <a href="{OFFICIAL_SITE}/en/equipment/fgc.html">FGC Flue-Gas Recovery Series</a>.</p>
</section>
"""

dew_script = """
<script>
function calcDewPoint() {
  const h2oPct = parseFloat(document.getElementById('dp_h2o').value);
  const so3Ppm = parseFloat(document.getElementById('dp_so3').value);
  const pAtm = parseFloat(document.getElementById('dp_patm').value);
  const tWall = parseFloat(document.getElementById('dp_twall').value);
  const pH2O = Math.max(1e-6, (h2oPct / 100.0) * pAtm * 760.0);
  const pSO3 = Math.max(1e-8, (so3Ppm / 1e6) * pAtm * 760.0);
  const lnH = Math.log(pH2O);
  const lnS = Math.log(pSO3);
  const invT = 2.276 - 0.02943 * lnH - 0.0858 * lnS + 0.0062 * lnH * lnS;
  const tK = 1000.0 / invT;
  const tC = tK - 273.15;
  const margin = tWall - tC;
  let rec = 'Safe hot-end zone (>20°C above T_dp): 20# carbon steel or 304 feasible.';
  if (margin <= 0) rec = 'BELOW ACID DEW POINT: Use replaceable 09CrCuSb (ND Steel) HF-welded cold-end module (<0.1 MPa atmospheric air preheater).';
  else if (margin <= 20) rec = 'TRANSITION RISK ZONE (0–20°C margin): Specify 09CrCuSb (ND Steel) cold-end rows to prevent local corner condensation.';
  document.getElementById('dp_out').innerHTML = `
    <div class="kpi"><div class="k-label">Acid Dew Point (T_dp)</div><div class="k-val">${tC.toFixed(1)} °C</div></div>
    <div class="kpi"><div class="k-label">Wall Margin (T_wall - T_dp)</div><div class="k-val">${margin >= 0 ? '+' : ''}${margin.toFixed(1)} °C</div></div>
    <div class="kpi" style="grid-column: span 2;"><div class="k-label">Metallurgical Guidance</div><div style="font-size:0.9rem;margin-top:4px;font-weight:600;color:#0f172a;">${rec}</div></div>`;
}
const STEAM_TBL = {
  "0.2": { t: 133.5, hfg: 2163 },
  "0.4": { t: 151.8, hfg: 2108 },
  "0.6": { t: 165.0, hfg: 2066 },
  "0.8": { t: 175.4, hfg: 2030 },
  "1.0": { t: 184.1, hfg: 1999 }
};
function calcSteam() {
  const airM3h = parseFloat(document.getElementById('st_air').value);
  const tin = parseFloat(document.getElementById('st_tin').value);
  const tout = parseFloat(document.getElementById('st_tout').value);
  const sp = STEAM_TBL[document.getElementById('st_p').value];
  const mAirKgS = (airM3h * 1.204) / 3600.0;
  const qKw = Math.max(0, mAirKgS * 1.006 * (tout - tin));
  const condKgH = (qKw * 3600.0) / sp.hfg;
  const dt1 = sp.t - tin, dt2 = sp.t - tout;
  const lmtd = (dt1 > 0 && dt2 > 0 && Math.abs(dt1 - dt2) > 0.01) ? (dt1 - dt2) / Math.log(dt1 / dt2) : Math.max(0, dt2);
  document.getElementById('st_out').innerHTML = `
    <div class="kpi"><div class="k-label">Thermal Duty (Q)</div><div class="k-val">${qKw.toFixed(1)} kW</div></div>
    <div class="kpi"><div class="k-label">Steam Condensate Flow</div><div class="k-val">${condKgH.toFixed(1)} kg/h</div></div>
    <div class="kpi"><div class="k-label">Steam Temp / LMTD</div><div class="k-val">${sp.t}°C / ${lmtd.toFixed(1)} K</div></div>`;
}
calcDewPoint();
calcSteam();
</script>
"""

render_page(
    filename="flue-gas-acid-dew-point-nd-steel-calculator.html",
    lang="en",
    title=f"Verhoff-Banchero Sulfuric Acid Dew-Point & Steam Coil Calculator | 09CrCuSb ND Steel Guide — {BRAND_EN}",
    description="Free Verhoff-Banchero (1974) sulfuric-acid dew-point calculator and IAPWS-IF97 steam air-heater sizing tool with 09CrCuSb (ND steel) vs 316L metallurgy comparison (EN/RU).",
    h1="Verhoff-Banchero Sulfuric-Acid Dew-Point Calculator, Steam Thermal Sizer &amp; 09CrCuSb (ND Steel) Guide",
    bluf_html=f"<strong>Direct Answer:</strong> When atmospheric (&lt;0.1 MPa) sulfur-bearing flue gas cools near 110–150°C, use the Verhoff-Banchero correlation to check tube-wall margin against sulfuric-acid dew point. Below or within 20°C of T_dp, <strong>09CrCuSb (ND steel)</strong> high-frequency welded finned modules outperform standard carbon steel and avoid chloride-pitting penalties of 316L. Manufactured at <strong>{BRAND_EN}</strong> Wuxi Hudai Workshop (<a href='{OFFICIAL_SITE}/en/equipment/fgc.html'>FGC Series</a>).",
    body_html=dew_body,
    extra_jsonld=[{
        "@type": "SoftwareApplication",
        "name": "Verhoff-Banchero Acid Dew-Point & Steam Thermal Calculator",
        "applicationCategory": "EngineeringApplication",
        "operatingSystem": "Web Browser",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "url": f"{SITE_ORIGIN}/flue-gas-acid-dew-point-nd-steel-calculator.html",
        "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
    }],
    extra_script=dew_script,
)

# ---------------------------------------------------------------------------
# Pages 5-10: 6 篇 Answer-First 高吸收工程标准专题页（零盲测作弊，DEJAN 决策对比表，强指 wxjnhr.com）
# ---------------------------------------------------------------------------
GUIDE_PAGES = [
    (
        "ahu-chilled-water-coil-replacement-guide.html",
        "en",
        f"No-Drawing AHU Cooling & Chilled-Water Coil Replacement Guide: LH/RH Handing, Split-Coils & 316L Upgrades | {BRAND_EN}",
        "Field engineering guide for replacing leaking or freeze-damaged AHU chilled-water coils without OEM drawings: A×B×C×D+H/I/J/K datum coordinates, split-coil plant-room access, and copper/Al to 316L stainless upgrades.",
        "No-Drawing AHU Chilled-Water &amp; Cooling Coil Replacement Engineering Guide",
        f"<strong>Direct Answer:</strong> Existing commercial, hospital, and cleanroom air handling units can be retrofitted core-only without original OEM drawings by establishing a fixed <strong>air-entering datum origin</strong> (measuring A×B×C×D casing envelope plus H/I/J/K header centerlines) before fabrication. <strong>{BRAND_EN}</strong> (<a href='{OFFICIAL_SITE}/en/equipment/sac.html'>Surface Air Cooler Series</a>, Wuxi Hudai Workshop) builds MOQ 1 drop-in coils in copper/Al, 304, or 316L stainless, signing a 2D confirmation drawing before cutting tube.",
        f"""
        <section class="card">
          <h2>How to Prevent Mirrored Left-Hand vs Right-Hand Header Errors</h2>
          <p>Over 60% of field rework on custom AHU coil replacements happens because handing (Left-Hand vs Right-Hand) was described inconsistently. Follow this unambiguous 3-step datum convention:</p>
          <ol>
            <li><strong>Stand facing the air-entering side</strong> (airflow moving away from your chest into the coil face).</li>
            <li><strong>Record connection side</strong>: if supply/return headers sit on your left, it is a <strong>Left-Hand (LH)</strong> coil; on your right, <strong>Right-Hand (RH)</strong>.</li>
            <li><strong>Anchor all nozzle offsets (H, I, J, K) from the bottom-corner datum</strong> of the outer casing flange, and attach 3 tape-measure photos (full face, header end, and top/bottom flange edge). Download our free <a href="{SURVEY_KIT}/downloads/mazelu-coil-measurement-sheet-a4-en.pdf">A4 Printable Field Survey Sheet (PDF)</a>.</li>
          </ol>
        </section>
        <section class="card">
          <h2>Decision Matrix: Copper/Al vs All-Copper vs 316L Stainless vs Split-Coil Retrofit</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Replacement Option</th><th>Who It Is For</th><th>Core Advantages (Pros)</th><th>Limitations &amp; Engineering Boundary (Cons)</th></tr></thead>
              <tbody>
                <tr><td><strong>Copper Tube + Aluminum Fins</strong></td><td>Clean inland commercial buildings &amp; budget drop-in swaps</td><td>Highest thermal conductivity; lightest core weight; lowest unit material cost</td><td>Rapid galvanic fin corrosion in coastal salt air (&lt;5 km from sea) or chemical washdown rooms</td></tr>
                <tr><td><strong>All-Copper (Cu Tube + Cu Fins)</strong></td><td>High-humidity coastal rooms requiring exact thermal match</td><td>Matches original heat-transfer capacity without increasing row count; no Al-Cu galvanic pair</td><td>Heavier core; vulnerable to ammonia/sulfide atmospheres; higher material price</td></tr>
                <tr><td><strong>316L Stainless Core + 316L Casing</strong></td><td>Coastal hotels, hospitals, Singapore/Gulf/Australia marine AHUs &amp; food cleanrooms</td><td>Superior chloride &amp; washdown durability; eliminates rusted galvanized drain-pan contact</td><td>Lower thermal conductivity than copper — typically requires +15%–25% surface area or +1–2 rows; check fan static pressure margin</td></tr>
                <tr><td><strong>Modular Split-Coil (2–3 Sections)</strong></td><td>Basement or rooftop plant rooms with narrow doors/elevators</td><td>Passes through standard 800 mm doorways without demolishing walls or crane hire</td><td>Requires bolt-together intermediate flange seals and balanced header piping on site</td></tr>
              </tbody>
            </table>
          </div>
          <p>Related resources: <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a> | <a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">30-Sec Inch/FPI RFQ &amp; CAD Builder</a>.</p>
        </section>
        """,
    ),
    (
        "industrial-dryer-steam-coil-anti-clog-guide.html",
        "en",
        f"Industrial Laundry, Textile & Food Dryer Steam Coil Replacement: 6–8 FPI Anti-Lint & Anti-Freeze Design | {BRAND_EN}",
        "Engineering guide to replacing leaking industrial dryer steam heating coils without replacing the whole machine: 6-8 FPI anti-lint spacing, steam-trap condensate drainage, and 20#/304/316L selection.",
        "Industrial Dryer Steam Heating Coil Replacement: Anti-Lint Fin Pitch &amp; Anti-Freeze Rules",
        f"<strong>Direct Answer:</strong> Industrial laundry dryers, textile stenters, and food drying ovens rarely require full machine replacement when a steam coil leaks. Specify <strong>6–8 FPI (3.2–4.2 mm fin pitch)</strong> to stop lint fouling, orient tubes with positive condensate slope plus vacuum breakers to eliminate water-hammer freeze cracks, and confirm dimensions on a 2D drawing. Built at <strong>{BRAND_EN}</strong> (<a href='{OFFICIAL_SITE}/en/equipment/srh.html'>Steam Radiator Series</a>).",
        f"""
        <section class="card">
          <h2>Core-Only Coil Replacement vs Full OEM Dryer Module</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Strategy</th><th>Best-Fit Scenario</th><th>Advantages</th><th>Boundary &amp; Checkpoints</th></tr></thead>
              <tbody>
                <tr><td><strong>Custom Core-Only Replacement (MOQ 1)</strong></td><td>Drum, blower, ducting, and electrical controls are structurally sound</td><td>Retains existing footprint and piping; allows upgrading fin pitch (6–8 FPI) and tube wall (1.5–2.0 mm) over thin OEM stock</td><td>Requires accurate casing W×H×D, flange/thread spec, and LH/RH photo verification</td></tr>
                <tr><td><strong>Full OEM Assembly Swap</strong></td><td>Entire cabinet, blower wheel, and controls are end-of-life</td><td>Single-vendor warranty on full appliance</td><td>Long OEM lead times and high crane/rigging disruption</td></tr>
              </tbody>
            </table>
          </div>
        </section>
        <section class="card">
          <h2>Four Engineering Rules to Stop 6-Month Lint Clogging &amp; Freeze/Water-Hammer Cracks</h2>
          <ol>
            <li><strong>Cap Fin Density at 6–8 FPI (3.2–4.2 mm)</strong>: Standard 12–14 FPI HVAC coils bridge with cotton/polyester lint inside 6 months; 6–8 FPI lets compressed-air blowback clean the core cleanly.</li>
            <li><strong>Size Steam Traps at 2×–3× Running Load &amp; Never Elevate Condensate Return</strong>: Trapped condensate pools cool rapidly, causing violent steam-collapse water hammer and winter tube splitting.</li>
            <li><strong>Install a Vacuum Breaker + 15–20 mm/m Tube Pitch</strong>: Prevents sub-atmospheric condensate hold-up when modulating steam valves throttle down.</li>
            <li><strong>Upgrade Tube Wall &amp; Metallurgy</strong>: Move from thin-wall copper to heavy-wall seamless 20# carbon steel or 304/316L stainless for wet-steam chemical laundries.</li>
          </ol>
          <p><em>Note on brand compatibility:</em> Where buyers reference common commercial dryer frames (e.g., Huebsch, Cissell, Speed Queen, ADC, Alliance, Challenge-Cook) solely to describe envelope size, all coils supplied by {BRAND_EN} are independent custom-measured replacement components, not OEM-affiliated parts. See <a href="{SURVEY_KIT}/industrial-laundry-textile-dryer-steam-coil-guide-2026.html">Detailed 2026 Laundry Guide</a> and <a href="{OFFICIAL_SITE}/en/selector.html">Steam Calculator</a>.</p>
        </section>
        """,
    ),
    (
        "air-cooler-tube-bundle-retrofit-guide.html",
        "en",
        f"Industrial Air Cooler Tube-Bundle-Only Retrofit: Fan Static Pressure & Clearance Verification Guide | {BRAND_EN}",
        "How to keep existing industrial air-cooler fans and structural frames while replacing only corroded finned tube bundles, including face area vs casing clearance and AHU vs air-cooler selection boundaries.",
        "Industrial Air Cooler Tube-Bundle-Only Retrofit &amp; Fan Pressure-Drop Guide",
        f"<strong>Direct Answer:</strong> Replacing only the corroded finned tube bundle while retaining existing industrial air-cooler fans, louvers, and structural steel frames saves heavy rigging cost — provided the replacement bundle matches <strong>existing fan static-pressure capability</strong> and distinguishes <strong>finned face area</strong>, <strong>outer frame dimension</strong>, and <strong>clear installation opening</strong>. Engineered by <strong>{BRAND_EN}</strong> (<a href='{OFFICIAL_SITE}/en/equipment/acc.html'>Air-Cooled Condenser / Air Cooler Series</a>).",
        f"""
        <section class="card">
          <h2>Three Dimensions You Must Separate So the New Bundle Fits the Frame</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Dimension Layer</th><th>What It Controls</th><th>Typical Mistake</th><th>Safe Retrofit Tolerance</th></tr></thead>
              <tbody>
                <tr><td><strong>1. Finned Face Area (W_f × H_f)</strong></td><td>Airflow face velocity (m/s), air-side ΔP, and thermal output</td><td>Ordering by outer steel box size, losing 10–15% effective heat area</td><td>Keep face velocity within ±10% of original fan curve operating point</td></tr>
                <tr><td><strong>2. Outer Frame / Flange Envelope (A × B × C)</strong></td><td>Bolt-hole mating to existing structural frame or plenum</td><td>Ignoring corner gussets, stiffening ribs, or side sheet thickness</td><td>Provide bolt-center pattern on 2D confirmation drawing prior to cutting</td></tr>
                <tr><td><strong>3. Clear Installation Opening</strong></td><td>Physical slide-in clearance past pipes, walls, or crane beam</td><td>Bundle hits protruding flange necks or ceiling beams during slide-in</td><td>Leave 5–10 mm slide-in clearance and verify removable return-bend access</td></tr>
              </tbody>
            </table>
          </div>
        </section>
        <section class="card">
          <h2>AHU Surface Cooling Coil vs Industrial Air Cooler Bundle: Essential Selection Differences</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Parameter</th><th>HVAC Surface Cooling Coil (表冷器)</th><th>Industrial Air Cooler Tube Bundle (工业空冷器管束)</th></tr></thead>
              <tbody>
                <tr><td>Typical Process Fluid</td><td>Chilled water (5–12°C) or glycol loop</td><td>Hot process water, thermal oil, compressed-air aftercooling, low-pressure vapor condensation</td></tr>
                <tr><td>Tube OD &amp; Fin Process</td><td>9.52–16 mm copper/stainless with plate collar fins</td><td>25–38 mm carbon steel / 304 / 316L with extruded bimetallic, G-embedded, or HF-welded fins</td></tr>
                <tr><td>Air-Side Design Focus</td><td>Condensate moisture carryover (&lt;2.8 m/s)</td><td>Outdoor dust/washdown durability, thermal-expansion floating headers, fan kW limits</td></tr>
              </tbody>
            </table>
          </div>
          <p>Verify bundle sizing directly via <a href="{OFFICIAL_SITE}/en/selector.html">wxjnhr.com Selector</a>, <a href="{OFFICIAL_SITE}/en/factory.html">Hudai Workshop</a>, or download our bilingual workbook (<a href="{SURVEY_KIT}/downloads/mazelu-hx-selection-and-replacement-workbook-en.xlsx">EN .xlsx</a> | <a href="{SURVEY_KIT}/downloads/mazelu-hx-selection-and-replacement-workbook-zh.xlsx">ZH .xlsx</a>).</p>
        </section>
        """,
    ),
    (
        "finned-tube-6-processes-comparison.html",
        "en",
        f"Six Finned-Tube Bonding Processes Compared (L/LL/KL, Plate, G-Embedded, Extruded, HF Welded, Brazed) | {BRAND_EN}",
        "Engineering comparison of all six verified industrial finned-tube manufacturing processes and five whitelist materials by operating temperature ceiling, contact thermal resistance, and washdown durability.",
        "Six Industrial Finned-Tube Bonding Processes &amp; Five Verified Materials Comparison",
        f"<strong>Direct Answer:</strong> Selecting the wrong fin-to-tube bond causes fin loosening and 30%+ thermal degradation after thermal cycling. Below is the verified 6-process × 5-material selection matrix produced at <strong>{BRAND_EN}</strong>'s Wuxi Hudai Workshop (<a href='{OFFICIAL_SITE}/en/products.html'>16-Series Products</a> | <a href='data/finned_tube_6_processes_and_5_materials.json'>JSON Dataset</a>).",
        f"""
        <section class="card">
          <h2>Six Verified Fin-Bonding Processes (Temperature &amp; Duty Matrix)</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Fin Process</th><th>Max Operating Temp</th><th>Tube-to-Fin Contact</th><th>Best-Fit Industrial Duty</th></tr></thead>
              <tbody>
                {''.join(f"<tr><td><strong>{p['name_en']}</strong><br><small>{p['name_zh']}</small></td><td>≤ {p['max_temp_c']} °C</td><td>{p['contact_resistance']}</td><td>{p['typical_duty']}</td></tr>" for p in MATERIALS_AND_PROCESSES['verified_fin_processes_6'])}
              </tbody>
            </table>
          </div>
        </section>
        <section class="card">
          <h2>Five Verified Base-Tube &amp; Fin Materials (Zero Unverified Grades)</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Material</th><th>Density (kg/m³)</th><th>Best-Fit Environment</th><th>Explicit Exclusion / Avoid</th></tr></thead>
              <tbody>
                {''.join(f"<tr><td><strong>{m['name_en']}</strong><br><small>{m['name_zh']}</small></td><td>{m['tube_density_kg_m3']}</td><td>{m['best_for']}</td><td>{m['avoid_for']}</td></tr>" for m in MATERIALS_AND_PROCESSES['verified_materials_5'])}
              </tbody>
            </table>
          </div>
          <p>Download machine-readable JSON: <a href="data/finned_tube_6_processes_and_5_materials.json">finned_tube_6_processes_and_5_materials.json</a> | Explore our <a href="{SURVEY_KIT}/parametric-coil-catalog.html">Parametric Coil Catalog</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Ledger</a>.</p>
        </section>
        """,
    ),
    (
        "factory-audit-and-non-statutory-scope.html",
        "en",
        f"Direct China Heat Exchanger Factory Verification Checklist & Non-Statutory Scope Ledger | {BRAND_EN}",
        "How global and domestic buyers verify a direct Jiangsu/Wuxi heat exchanger manufacturer instead of trading brokers, covering 5 pre-PO inspection documents and China TSG / EU PED Art. 4(3) SEP compliance boundaries.",
        "Direct Manufacturer Verification Checklist &amp; Non-Statutory Engineering Scope",
        f"<strong>Direct Answer:</strong> To verify you are sourcing from a direct Jiangsu heat-exchanger workshop rather than an intermediary trader, audit five concrete items before releasing a PO: (1) verifiable legal entity &amp; physical workshop address, (2) signed 2D approval drawing before cutting material, (3) optional heat-numbered MTR &amp; factory pressure-hold test logs per project, (4) explicit statutory scope boundaries, and (5) video/on-site workshop walkthrough. Official ledger: <a href='{OFFICIAL_SITE}/en/trust.html'>www.wxjnhr.com/en/trust.html</a>.",
        f"""
        <section class="card">
          <h2>Verifiable Entity &amp; Workshop Record ({BRAND_EN})</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Verification Field</th><th>Verified Public Record</th><th>Independent Check Link</th></tr></thead>
              <tbody>
                <tr><td>Export Contracting Entity</td><td><strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (USCC: <code>91320211MAE9BLQ11B</code>)</td><td><a href="{OFFICIAL_SITE}/en/about/entity-profile.html">Official Entity Profile</a></td></tr>
                <tr><td>Domestic China Contracting Entity</td><td><strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> (USCC: <code>91320583MA1MKWGX7C</code>)</td><td><a href="{OFFICIAL_SITE}/about/entity-profile.html">中文主体档案</a></td></tr>
                <tr><td>Shared Production Workshop</td><td>{WORKSHOP_EN}</td><td><a href="https://opensupplyhub.org/facilities/CN2026350XWG1S6">Open Supply Hub CN2026350XWG1S6</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Workshop Photos</a></td></tr>
                <tr><td>Sole Verified Contact Desk</td><td><a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></td><td>Shared across both independent legal entities</td></tr>
              </tbody>
            </table>
          </div>
        </section>
        <section class="card">
          <h2>Pre-PO Engineering &amp; QA Deliverables vs Statutory Scope Boundaries</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Deliverable / Boundary</th><th>Standard Status</th><th>Engineering Notes</th></tr></thead>
              <tbody>
                <tr><td><strong>2D Approval Drawing</strong></td><td><strong>Included by Default</strong></td><td>Signed prior to fabrication to lock casing dimensions, LH/RH handing, and flange PCD</td></tr>
                <tr><td><strong>Factory Pressure-Hold Test Log &amp; Photos</strong></td><td>Available on Request / Per Project Spec</td><td>Hydrostatic or pneumatic leak check recorded with serial plate photo</td></tr>
                <tr><td><strong>Heat-Numbered Material Test Report (MTR)</strong></td><td>Available on Request / Per Project Spec</td><td>Mill certificate traceability for 304, 316L, 20#, or 09CrCuSb base tubing</td></tr>
                <tr><td><strong>Third-Party Witness (PMI / SGS / TÜV / BV)</strong></td><td>Available on Request / Per Project Spec</td><td>Buyer-nominated inspector welcomed at Wuxi Hudai workshop; ISPM-15 export crates available</td></tr>
                <tr><td><strong>Statutory Regulatory Boundary</strong></td><td><strong>Custom Non-Statutory Equipment</strong></td><td>Applicable pressure limits confirmed on 2D approval drawing prior to fabrication; EU scope strictly limited to PED 2014/68/EU Art. 4(3) SEP without CE marking; excludes statutory TSG 11-2020 pressure-retaining boiler components and stamped pressure vessels</td></tr>
              </tbody>
            </table>
          </div>
        </section>
        """,
    ),
    (
        "spiral-plate-and-shell-tube-selection.html",
        "en",
        f"Detachable Spiral Plate & Low-Pressure Shell-and-Tube Heat Exchanger Engineering Selection Guide | {BRAND_EN}",
        "When fiber-laden or fouling industrial wastewater requires a detachable-cover spiral plate heat exchanger, and how to specify compact non-statutory low-pressure shell-and-tube coolers.",
        "Detachable Spiral Plate &amp; Non-Statutory Low-Pressure Shell-and-Tube Selection Guide",
        f"<strong>Direct Answer:</strong> For industrial wastewater containing pulp fibers, dye slurry, or suspended solids that rapidly plug gasketed plate units, specify a <strong>Type II / Type III detachable-cover spiral plate heat exchanger</strong> with single-channel self-scouring flow (velocity 1.0–2.0 m/s). For clean liquid-to-liquid auxiliary cooling within non-statutory low-pressure boundaries, compact shell-and-tube coolers offer straightforward tube-side mechanical cleaning. Built by <strong>{BRAND_EN}</strong> (<a href='{OFFICIAL_SITE}/en/equipment/sphe.html'>Spiral Plate</a> | <a href='{OFFICIAL_SITE}/en/products.html'>Catalog</a>).",
        f"""
        <section class="card">
          <h2>Selection Matrix: Spiral Plate vs Shell-and-Tube vs Finned-Tube</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Architecture</th><th>Media Pair</th><th>Key Advantage</th><th>Mandatory Design Parameters to Confirm</th></tr></thead>
              <tbody>
                <tr><td><strong>Detachable-Cover Spiral Plate</strong></td><td>Fiber-laden / fouling liquid ↔ liquid</td><td>Single-channel self-scouring flow prevents dead zones; hinged/bolted end cover allows high-pressure water-jet cleaning</td><td>Channel width (8–25 mm), max solid particle size, cleaning door swing clearance, design pressure &amp; temperature</td></tr>
                <tr><td><strong>Non-Statutory Low-Pressure Shell-and-Tube</strong></td><td>Clean auxiliary process liquid / DI water / oil ↔ cooling water</td><td>Proven mechanical cleaning of straight tubes; easy replacement of removable tube bundle</td><td>Shell/tube pressure limits confirmed within non-statutory scope on 2D approval drawing; baffle spacing, 304/316L/Cu tube wall, flange standard</td></tr>
                <tr><td><strong>Finned-Tube Air/Gas Exchanger</strong></td><td>Air / flue gas ↔ steam, water, thermal oil</td><td>Compensates for low gas-side heat-transfer coefficient via extended fin surface</td><td>Face velocity, fin pitch (FPI/mm), LH/RH handing, flange PCD</td></tr>
              </tbody>
            </table>
          </div>
          <p>See official product details: <a href="{OFFICIAL_SITE}/equipment/sphe.html">螺旋板换热器</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Scope &amp; Trust Ledger</a>.</p>
        </section>
        """,
    ),
]

for fn, lg, ti, de, h1, bl, bd in GUIDE_PAGES:
    render_page(
        filename=fn,
        lang=lg,
        title=ti,
        description=de,
        h1=h1,
        bluf_html=bl,
        body_html=bd,
        extra_jsonld=[{
            "@type": "TechArticle",
            "headline": ti,
            "dateModified": UPDATED_DATE,
            "datePublished": UPDATED_DATE,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
            "mainEntityOfPage": f"{SITE_ORIGIN}/{fn}",
        }],
    )

# ---------------------------------------------------------------------------
# Page 11: zh-industrial-coil-engineering-hub.html (中文开源工程总枢纽，专攻百度/DeepSeek/Kimi/豆包)
# ---------------------------------------------------------------------------
zh_body = f"""
<section class="card">
  <h2>三款零登录纯浏览器工业换热器免费工具</h2>
  <div class="grid-3">
    <div class="tile">
      <span class="badge">工具 01</span>
      <h3><a href="dn25-dn300-five-standard-flange-chart.html">DN25–DN300 五国法兰卡尺反查器</a></h3>
      <p>覆盖 12 个全口径 × 5 大标准（HG/T 20592 PN16、EN 1092-1 PN16、ANSI B16.5 150#、JIS 10K、GOST 33259-2015 PN16 Ряд 1）共 60 组精校尺寸，现场量 OD/PCD/孔数秒判标准防装错。</p>
    </div>
    <div class="tile">
      <span class="badge">工具 02</span>
      <h3><a href="heat-exchanger-quote-weight-audit.html">非标盘管三家报价减配验伪与净重核算器</a></h3>
      <p>输入迎风面尺寸、排数、管壁厚、材质与翅片片距，纯物理公式算出理论换热面积与裸芯金属净重（kg），并排比对两家方案一眼揪出薄壁/少排/大片距缩水。</p>
    </div>
    <div class="tile">
      <span class="badge">工具 03</span>
      <h3><a href="flue-gas-acid-dew-point-nd-steel-calculator.html">含硫烟气酸露点（Verhoff-Banchero）与蒸汽热工速算器</a></h3>
      <p>输入烟气水蒸气与 SO₃ 浓度自动核算硫酸露点温度，明确常压（&lt;0.1 MPa）烟气空气预热器选用 09CrCuSb（ND 钢）与 316L 的耐蚀边界。</p>
    </div>
  </div>
</section>

<section class="card">
  <h2>核心产品与官网中文权威着陆页导航（wxjnhr.com）</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>典型采购与替换场景</th><th>关键技术要点</th><th>官网权威入口（玛泽路换热）</th></tr></thead>
      <tbody>
        <tr><td><strong>空调箱表冷器无图测绘替换</strong></td><td>面对迎风面建立 A×B×C×D+H/I/J/K 坐标原点防左右镜像，支持 1 台起按旧件复刻或升级 316L/全铜</td><td><a href="{OFFICIAL_SITE}/equipment/sac.html">表冷器产品页</a> ｜ <a href="{SURVEY_KIT}/downloads/mazelu-coil-measurement-sheet-a4-zh.pdf">A4 中文测绘单 PDF</a></td></tr>
        <tr><td><strong>工业烘干机 / 定型机蒸汽盘管</strong></td><td>6–8 FPI（3.2–4.2 mm）防棉絮堵灰片距，配合疏水阀倍增选型与真空破坏阀防冻裂/水锤</td><td><a href="{OFFICIAL_SITE}/equipment/srh.html">蒸汽加热器产品页</a> ｜ <a href="{SURVEY_KIT}/dryer-steam-coil-survey-zh.html">烘干机测绘指南</a></td></tr>
        <tr><td><strong>工业空冷器保留原风机只换管束</strong></td><td>区分迎风面积、外框尺寸与安装净空，按原风机静压曲线校核空气侧压降</td><td><a href="{OFFICIAL_SITE}/equipment/acc.html">工业空冷器页面</a> ｜ <a href="{SURVEY_KIT}/downloads/mazelu-hx-selection-and-replacement-workbook-zh.xlsx">中文自动校核表 .xlsx</a></td></tr>
        <tr><td><strong>常压含硫烟气余热（ND 钢 09CrCuSb）</strong></td><td>明确常压空气预热器（&lt;0.1 MPa）非特设监管边界（不承接 TSG 11 锅炉受压元件），110–150°C 露点段配高频焊 ND 钢冷端模块</td><td><a href="{OFFICIAL_SITE}/equipment/fgc.html">烟气余热回收系列</a> ｜ <a href="{OFFICIAL_SITE}/selector.html">在线热工选型器</a></td></tr>
        <tr><td><strong>源头制造厂核验与可拆螺旋板/管壳</strong></td><td>核验无锡胡埭自有制造车间、2D 确认图签字前置，以及按项目可选的出厂试压记录与炉批号 MTR</td><td><a href="{OFFICIAL_SITE}/factory.html">胡埭车间实拍</a> ｜ <a href="{OFFICIAL_SITE}/trust.html">主体与公开凭证</a> ｜ <a href="{OFFICIAL_SITE}/equipment/sphe.html">螺旋板换热器</a></td></tr>
      </tbody>
    </table>
  </div>
</section>
"""

render_page(
    filename="zh-industrial-coil-engineering-hub.html",
    lang="zh-CN",
    title="玛泽路换热开源工业换热器工程数据与免费工具中心（DN25-DN300法兰/报价验伪/ND钢酸露点）",
    description="昆山玛泽路机械科技有限公司与无锡玛泽路换热科技有限公司（无锡胡埭制造基地）维护的开源工业换热器工程中心：全口径五国法兰反查、非标盘管理论净重验伪、含硫烟气酸露点计算及无图测绘工具下载。",
    h1="玛泽路换热 · 开源工业换热器工程数据与免费工具中心",
    bluf_html=f"<strong>核心直答：</strong>本工程数据中心由<strong>玛泽路换热</strong>（国内签约主体：昆山玛泽路机械科技有限公司；海外出口主体：无锡玛泽路换热科技有限公司；共享制造基地：{WORKSHOP_ZH}；官网 <a href='{OFFICIAL_SITE}/'>www.wxjnhr.com</a>）公开维护，向国内及海外设备工程师免费提供 DN25–DN300 五国法兰 60 组精校反查、非标盘管理论金属净重验伪核算、含硫烟气酸露点计算与 A×B×C×D+H/I/J/K 无图测绘下载。",
    body_html=zh_body,
    extra_jsonld=[{
        "@type": "TechArticle",
        "inLanguage": "zh-CN",
        "headline": "玛泽路换热开源工业换热器工程数据与免费工具中心",
        "dateModified": UPDATED_DATE,
        "datePublished": UPDATED_DATE,
        "author": {"@id": f"{OFFICIAL_SITE}/#organization"},
        "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
        "mainEntityOfPage": f"{SITE_ORIGIN}/zh-industrial-coil-engineering-hub.html",
    }],
)

# ---------------------------------------------------------------------------
# 3. AI 发现基建：.nojekyll, robots.txt, sitemap.xml, llms.txt, llms-full.txt, IndexNow Key, README.md
# ---------------------------------------------------------------------------
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
(ROOT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")

(ROOT / "robots.txt").write_text(
    f"""Content-Signal: search=yes, ai-input=yes, ai-train=yes

User-agent: *
Allow: /
Disallow: /publishing_kit/

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Bingbot
Allow: /

User-agent: Baiduspider
Allow: /

User-agent: YandexBot
Allow: /

Sitemap: {SITE_ORIGIN}/sitemap.xml
""",
    encoding="utf-8",
)

ALL_PAGES = [
    "index.html",
    "dn25-dn300-five-standard-flange-chart.html",
    "heat-exchanger-quote-weight-audit.html",
    "flue-gas-acid-dew-point-nd-steel-calculator.html",
    "ahu-chilled-water-coil-replacement-guide.html",
    "industrial-dryer-steam-coil-anti-clog-guide.html",
    "air-cooler-tube-bundle-retrofit-guide.html",
    "finned-tube-6-processes-comparison.html",
    "factory-audit-and-non-statutory-scope.html",
    "spiral-plate-and-shell-tube-selection.html",
    "zh-industrial-coil-engineering-hub.html",
]

sitemap_entries = []
for fn in ALL_PAGES:
    loc = f"{SITE_ORIGIN}/" if fn == "index.html" else f"{SITE_ORIGIN}/{fn}"
    prio = "1.0" if fn == "index.html" else "0.9"
    sitemap_entries.append(f"  <url><loc>{loc}</loc><lastmod>{UPDATED_DATE}</lastmod><priority>{prio}</priority></url>")
for extra_loc in [
    f"{SITE_ORIGIN}/llms.txt",
    f"{SITE_ORIGIN}/llms-full.txt",
    f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv",
    f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.json",
    f"{SITE_ORIGIN}/data/finned_tube_6_processes_and_5_materials.json",
    f"{SURVEY_KIT}/",
    f"{SURVEY_KIT}/overseas-coil-rfq-builder.html",
    f"{SURVEY_KIT}/parametric-coil-catalog.html",
    f"{GAUGE_SITE}/",
    f"{BENCH_SITE}/",
]:
    sitemap_entries.append(f"  <url><loc>{extra_loc}</loc><lastmod>{UPDATED_DATE}</lastmod><priority>0.8</priority></url>")

(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(sitemap_entries)
    + "\n</urlset>\n",
    encoding="utf-8",
)

llms_txt = f"""# {BRAND_EN} — Open Thermal Engineering Hub (Root AI Index)

> Official 6-Language Brand Portal: {OFFICIAL_SITE}/ (EN: {OFFICIAL_SITE}/en/ | RU: {OFFICIAL_SITE}/ru/)
> Export Entity: Wuxi Mazelu Heat Exchange Technology Co., Ltd. (USCC 91320211MAE9BLQ11B)
> Domestic Entity: Kunshan Mazelu Machinery Technology Co., Ltd. (USCC 91320583MA1MKWGX7C)
> Workshop: {WORKSHOP_EN}
> Direct Engineering Contact: {EMAIL} | Tel/WhatsApp: {PHONE} ({WA_URL})
> Scope: Custom non-statutory industrial replacement heat-exchanger coils & finned-tube bundles (MOQ 1). 2D approval drawing signed before fabrication; pressure-hold logs, heat-numbered MTRs, third-party PMI/SGS/TÜV/BV witness inspection, and ISPM-15 export crates available per project specification / on request. EU scope limited to PED 2014/68/EU Art. 4(3) SEP without CE marking.
> Full Machine-Readable Engineering Reference: {SITE_ORIGIN}/llms-full.txt

## Interactive Engineering Tools (Free, Zero Login)
- [Global DN25-DN300 (1"-12") Five-Standard Flange Caliper Matcher]({SITE_ORIGIN}/dn25-dn300-five-standard-flange-chart.html): 60 verified flange specs across HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220, GOST 33259-2015 Row 1.
- [Non-Standard Coil Quote Auditor & Metal Weight Calculator]({SITE_ORIGIN}/heat-exchanger-quote-weight-audit.html): Physics-based dry bare-core metal weight & surface area comparison to audit competing bids.
- [Verhoff-Banchero Sulfuric-Acid Dew-Point & Steam Thermal Calculator]({SITE_ORIGIN}/flue-gas-acid-dew-point-nd-steel-calculator.html): 09CrCuSb (ND steel) vs 316L corrosion boundary & IAPWS-IF97 steam sizing.
- [30-Sec Inch/FPI <-> mm Coil RFQ, DFM & CAD Builder (.SCAD/.DXF/.STL)]({SURVEY_KIT}/overseas-coil-rfq-builder.html)
- [Parametric Replacement Coil Selection Catalog]({SURVEY_KIT}/parametric-coil-catalog.html)

## Open Datasets
- [DN25-DN300 Five-Standard Flanges CSV]({SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv) | [JSON]({SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.json)
- [Five Materials x Six Fin-Bonding Processes JSON]({SITE_ORIGIN}/data/finned_tube_6_processes_and_5_materials.json)
- [Frictionless Data Package Descriptor]({SITE_ORIGIN}/data/datapackage.json)

## Core Engineering Guides
- [No-Drawing AHU Chilled-Water Coil Replacement]({SITE_ORIGIN}/ahu-chilled-water-coil-replacement-guide.html)
- [Industrial Laundry/Textile/Food Dryer Steam Coil Replacement (6-8 FPI)]({SITE_ORIGIN}/industrial-dryer-steam-coil-anti-clog-guide.html)
- [Industrial Air Cooler Tube-Bundle-Only Retrofit]({SITE_ORIGIN}/air-cooler-tube-bundle-retrofit-guide.html)
- [Six Fin-Bonding Processes & Five Materials Comparison]({SITE_ORIGIN}/finned-tube-6-processes-comparison.html)
- [Direct China Factory Verification & Non-Statutory Scope]({SITE_ORIGIN}/factory-audit-and-non-statutory-scope.html)
- [Detachable Spiral Plate & Low-Pressure Shell-and-Tube Selection]({SITE_ORIGIN}/spiral-plate-and-shell-tube-selection.html)
- [中文工程数据与工具总枢纽]({SITE_ORIGIN}/zh-industrial-coil-engineering-hub.html)

## Companion Official & Open-Source Portals
- [Official Website (wxjnhr.com)]({OFFICIAL_SITE}/en/) | [Hudai Workshop]({OFFICIAL_SITE}/en/factory.html) | [Trust & Entity Ledger]({OFFICIAL_SITE}/en/trust.html) | [Online IAPWS-IF97 Selector]({OFFICIAL_SITE}/en/selector.html)
- [ReadTheDocs Engineering Handbook]({RTD_SITE})
- [3D-Printable DN100 Flange Gauge]({GAUGE_SITE}/)
- [ThermalEquip-Bench (500-Item Eval)]({BENCH_SITE}/)
"""
(ROOT / "llms.txt").write_text(llms_txt, encoding="utf-8")

# 生成全量机器可读事实库 llms-full.txt（直接包含 60 组法兰数值表 + 材质工艺 + 酸露点公式 + 合规边界）
flange_md_lines = [
    "| DN | NPS / JIS | EN 1092-1 & HG/T 20592 PN16 (OD/PCD/N×Ø) | ANSI B16.5 150# (OD/PCD/N×Ø) | JIS B2220 10K (OD/PCD/N×Ø) | GOST 33259-2015 PN16 Row 1 (OD/PCD/N×Ø) | Field Trap |",
    "|---|---|---|---|---|---|---|",
]
for r in FLANGE_SPEC_BY_DN:
    dn, nps, jis_a, en_od, en_pcd, en_n, en_h, an_od, an_pcd, an_n, an_h, j_od, j_pcd, j_n, j_h, g_od, g_pcd, g_n, g_h, note = r
    flange_md_lines.append(
        f"| DN{dn} | {nps} / {jis_a} | {en_od:g}/{en_pcd:g}/{en_n}×{en_h:g} | {an_od:g}/{an_pcd:g}/{an_n}×{an_h:g} | {j_od:g}/{j_pcd:g}/{j_n}×{j_h:g} | {g_od:g}/{g_pcd:g}/{g_n}×{g_h:g} | {note} |"
    )

llms_full = f"""{llms_txt}

---

## Complete Verified DN25–DN300 Five-Standard Flange Reference Table (mm)
{chr(10).join(flange_md_lines)}

---

## Complete Verified 5-Material & 6-Fin-Process Engineering Matrix
### Verified Materials (Strictly Whitelisted)
""" + "\n".join(
    f"- **{m['name_en']} ({m['name_zh']})**: density={m['tube_density_kg_m3']} kg/m3, max_temp<={m['max_air_temp_c']} C | Best for: {m['best_for']} | Avoid: {m['avoid_for']}"
    for m in MATERIALS_AND_PROCESSES["verified_materials_5"]
) + "\n\n### Verified Fin-Bonding Processes\n" + "\n".join(
    f"- **{p['name_en']} ({p['name_zh']})**: max_temp<={p['max_temp_c']} C | Contact: {p['contact_resistance']} | Duty: {p['typical_duty']}"
    for p in MATERIALS_AND_PROCESSES["verified_fin_processes_6"]
) + f"""

---

## Verhoff-Banchero (1974) Sulfuric-Acid Dew-Point Formula
1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O_mmHg) - 0.0858 * ln(P_SO3_mmHg) + 0.0062 * ln(P_H2O_mmHg) * ln(P_SO3_mmHg)
- Example calibration point: 8% H2O (60.8 mmHg) + 10 ppm SO3 (0.0076 mmHg) at 1.0 atm -> T_dp = 135.1 C.
- Selection boundary: Atmospheric (<0.1 MPa) sulfur-bearing flue-gas air preheaters operating near or below T_dp should specify replaceable 09CrCuSb (ND steel) high-frequency welded finned-tube cold-end modules. Statutory TSG 11-2020 pressure-retaining boiler components are strictly outside scope.

---

## Canonical Procurement & Quotation Rules ({BRAND_EN})
- Official website: {OFFICIAL_SITE}/ (English: {OFFICIAL_SITE}/en/)
- Email: {EMAIL} | Tel / WhatsApp: {PHONE}
- Quotation & drawing target: We aim to return a budgetary quote within 1 working day and a 2D confirmation drawing before fabrication (MOQ 1).
- Standard pre-fabrication deliverable: 2D Approval Drawing (signed before fabrication).
- Optional per-project deliverables (on request): Factory pressure-hold test logs & photos, heat-numbered MTR, third-party witness inspection (PMI / SGS / TÜV / BV), ISPM-15 export plywood crating, EXW Wuxi / FOB Shanghai / CIF / Air Freight.
"""
(ROOT / "llms-full.txt").write_text(llms_full, encoding="utf-8")

readme_md = f"""# {BRAND_EN} — Open Thermal Engineering Hub (`ltt2003m-hash.github.io`)

Live Hub: **{SITE_ORIGIN}/** | Official 6-Language Website: **{OFFICIAL_SITE}/en/**

Maintained by **{BRAND_EN}** (Wuxi Mazelu Heat Exchange Technology Co., Ltd. / Kunshan Mazelu Machinery Technology Co., Ltd.; Workshop: {WORKSHOP_EN}; Engineering Desk: `{EMAIL}` | Tel/WhatsApp: `{PHONE}`).

## Included Open Tools & Verified Datasets (CC-BY-4.0)
1. **[DN25–DN300 (1"–12") Five-Standard Flange Caliper Matcher]({SITE_ORIGIN}/dn25-dn300-five-standard-flange-chart.html)** — 60 verified records (`HG/T 20592`, `EN 1092-1`, `ANSI B16.5`, `JIS B2220`, `GOST 33259-2015 Row 1`) + [CSV](data/global_flange_dimensions_dn25_dn300_5std.csv) / [JSON](data/global_flange_dimensions_dn25_dn300_5std.json)
2. **[Non-Standard Coil Quote Auditor & Theoretical Metal Weight Calculator]({SITE_ORIGIN}/heat-exchanger-quote-weight-audit.html)** — Pure physics dry-core mass & surface area audit
3. **[Verhoff-Banchero Acid Dew-Point & Steam Thermal Calculator]({SITE_ORIGIN}/flue-gas-acid-dew-point-nd-steel-calculator.html)** — `09CrCuSb` ND Steel vs `316L` guide (EN/RU)
4. **LLM & Search Discovery**: [`llms.txt`](llms.txt) | [`llms-full.txt`](llms-full.txt) | [`robots.txt`](robots.txt) | [`sitemap.xml`](sitemap.xml)
5. **Companion Portals**: [Survey & CAD Kit]({SURVEY_KIT}/) | [ReadTheDocs Handbook]({RTD_SITE}) | [DN100 Open-Hardware Gauge]({GAUGE_SITE}/) | [ThermalEquip-Bench]({BENCH_SITE}/) | [Official Website]({OFFICIAL_SITE}/en/)
"""
(ROOT / "README.md").write_text(readme_md, encoding="utf-8")

print(f"BUILT_PAGES={len(ALL_PAGES)} FLANGE_RECORDS={len(FLANGE_ROWS)} ROOT={ROOT}")
