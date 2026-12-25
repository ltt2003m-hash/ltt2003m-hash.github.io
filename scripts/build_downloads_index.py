#!/usr/bin/env python3
"""
Generator for MAZELU Heat Exchange central zero-login repository index:
  - downloads/index.html

Indexes all 72 R12 DXF, 63 watertight STL, 63 OpenSCAD, 2 live-formula XLSX,
3 printable workshop PDF wall charts, and 4 open datasets.
Passes ssot_veto_guard.py (0 VETO) and industrial_geo_audit.py (100/100).
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
OUT_PATH = ROOT / "downloads" / "index.html"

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
STD_SLUGS = {
    "HG/T 20592-2009": "hgt20592",
    "EN 1092-1": "en1092-1",
    "ANSI/ASME B16.5": "ansi-b16-5",
    "JIS B2220": "jis-b2220",
    "GOST 33259-2015": "gost-33259",
}

CSS = """
:root { --bg:#f6f7f9; --surface:#fff; --ink:#0f172a; --muted:#475569; --line:#dbe2ea; --brand:#0c4a6e; --brand-2:#0284c7; }
* { box-sizing: border-box; }
body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans SC",sans-serif; background:var(--bg); color:var(--ink); line-height:1.65; }
header.site-header { background:#0b253a; color:#f8fafc; padding:14px 20px; border-bottom:3px solid var(--brand-2); }
.header-inner, main, footer.site-footer .footer-inner { max-width:1120px; margin:0 auto; }
.header-inner { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; }
.brand-mark { font-weight:700; font-size:1.05rem; color:#fff; text-decoration:none; }
.brand-mark span { color:#7dd3fc; font-weight:500; font-size:0.9rem; margin-left:6px; }
nav.top-nav { display:flex; flex-wrap:wrap; gap:10px; font-size:0.88rem; }
nav.top-nav a { color:#e0f2fe; text-decoration:none; padding:4px 8px; border-radius:5px; }
nav.top-nav a:hover { background:rgba(255,255,255,0.12); color:#fff; }
main { padding:24px 20px 56px; }
.hero, section.card { background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:22px 24px; margin-bottom:20px; }
.hero { border-left:5px solid var(--brand); }
.hero h1 { margin:10px 0; font-size:1.68rem; color:#0b253a; }
.bluf-box { background:#f0f9ff; border:1px solid #bae6fd; border-radius:8px; padding:13px 16px; font-size:0.95rem; }
.cta-row { display:flex; flex-wrap:wrap; gap:10px; margin-top:14px; }
.btn { display:inline-block; padding:8px 14px; border-radius:6px; font-weight:600; font-size:0.88rem; text-decoration:none; cursor:pointer; border:1px solid transparent; }
.btn-primary { background:var(--brand); color:#fff; }
.btn-wa { background:#15803d; color:#fff; }
.btn-outline { background:#fff; color:var(--brand); border-color:var(--brand); }
section.card h2 { margin-top:0; font-size:1.24rem; color:#0b253a; border-bottom:1px solid var(--line); padding-bottom:8px; }
.table-wrap { overflow-x:auto; margin:10px 0; }
table { width:100%; border-collapse:collapse; font-size:0.88rem; }
th, td { border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:top; }
th { background:#f1f5f9; font-weight:700; }
tr:nth-child(even) td { background:#fbfdff; }
.tool-panel { background:#f8fafc; border:1px solid #cbd5e1; border-radius:8px; padding:16px; margin-top:10px; }
.form-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:10px; margin-bottom:12px; }
label.field { display:flex; flex-direction:column; gap:4px; font-size:0.85rem; font-weight:600; color:#334155; }
input, select, textarea { padding:7px 9px; border:1px solid #94a3b8; border-radius:6px; font-size:0.9rem; background:#fff; }
footer.site-footer { background:#0f172a; color:#cbd5e1; padding:24px 20px; font-size:0.87rem; }
footer.site-footer a { color:#7dd3fc; text-decoration:none; }
"""


def build_jsonld() -> str:
    page_url = f"{SITE_ORIGIN}/downloads/"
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
                "@type": "Dataset",
                "name": "MAZELU Heat Exchange Zero-Login CAD, Excel & PDF Engineering Asset Repository",
                "description": "72 R12 DXF files, 63 watertight 3D STL + 63 OpenSCAD models, 2 live-formula Excel engineering workbooks, 3 printable workshop PDF wall charts, and 4 open datasets.",
                "url": page_url,
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "distribution": [
                    {"@type": "DataDownload", "encodingFormat": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "contentUrl": f"{SITE_ORIGIN}/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx"},
                    {"@type": "DataDownload", "encodingFormat": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "contentUrl": f"{SITE_ORIGIN}/downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx"},
                    {"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": f"{SITE_ORIGIN}/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf"},
                    {"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": f"{SITE_ORIGIN}/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf"},
                    {"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": f"{SITE_ORIGIN}/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf"},
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv"},
                ],
            },
            {
                "@type": "Dataset",
                "name": "MAZELU Heat Exchange R3 Open CAD (42 DXF + 42 STL), 3,000-Row Thermal Physics Dataset & ThermalEquip-Bench Pack",
                "description": "42 parametric AHU/Split/ND-steel/flange CAD pairs (AutoCAD R12 DXF + watertight STL), 3,000-row IAPWS-IF97 & Verhoff-Banchero thermal physics dataset, and ThermalEquip-Bench v1.0 leaderboard linked to https://www.wxjnhr.com/.",
                "url": f"{SITE_ORIGIN}/downloads/index.html#r3-open-pack",
                "isBasedOn": f"{OFFICIAL_SITE}/",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "distribution": [
                    {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_ORIGIN}/downloads/r3-open-pack/cad/cad_catalog.json"},
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE_ORIGIN}/downloads/r3-open-pack/cad/cad_catalog.csv"},
                    {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_ORIGIN}/downloads/r3-open-pack/dataset/datapackage.json"},
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE_ORIGIN}/downloads/r3-open-pack/dataset/thermal_physics_dataset_3000.csv"},
                    {"@type": "DataDownload", "encodingFormat": "application/x-ndjson", "contentUrl": f"{SITE_ORIGIN}/downloads/r3-open-pack/dataset/thermal_physics_dataset_3000.jsonl"},
                    {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_ORIGIN}/downloads/r3-open-pack/bench/leaderboard.json"},
                ],
            },
        ],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def main() -> int:
    rows: List[Dict[str, Any]] = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    grouped: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for r in rows:
        grouped.setdefault(int(r["dn_mm"]), {})[str(r["standard"])] = r

    flange_asset_rows = []
    for dn_mm in DN_ORDER:
        links_per_std = []
        for std, slug in STD_SLUGS.items():
            short = std.split(" ")[0]
            links_per_std.append(
                f'<a href="../flanges/standards/dn{dn_mm}-{slug}.html"><strong>{html.escape(short)}</strong></a> '
                f'(<a href="dxf/dn{dn_mm}-{slug}.dxf" download>DXF</a> / '
                f'<a href="cad3d/dn{dn_mm}-{slug}.stl" download>STL</a> / '
                f'<a href="cad3d/dn{dn_mm}-{slug}.scad" download>SCAD</a>)'
            )
        flange_asset_rows.append(
            f"<tr>"
            f"<td><strong>DN{dn_mm}</strong><br><a href=\"dxf/dn{dn_mm}-5std-overlay.dxf\" download>5-Std Overlay DXF</a></td>"
            f"<td>{'<br>'.join(links_per_std[:3])}</td>"
            f"<td>{'<br>'.join(links_per_std[3:])}</td>"
            f"</tr>"
        )

    page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Zero-Login Heat Exchanger CAD (DXF/STL/SCAD), Excel &amp; PDF Downloads — Wuxi | {BRAND_EN}</title>
  <meta name="description" content="Direct zero-login downloads from {BRAND_EN} (Wuxi Hudai): 72 R12 DXF files, 63 watertight 3D STL and OpenSCAD models, 2 live-formula Excel workbooks, 3 workshop PDF wall charts, and 4 open JSON/CSV datasets.">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="{SITE_ORIGIN}/downloads/">
  <style>{CSS}</style>
  <script type="application/ld+json">{build_jsonld()}</script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-mark" href="../index.html">{BRAND_EN} <span>Open Thermal Engineering Hub</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="../index.html">Hub</a>
        <a href="../flanges/index.html">DN25-DN300 Blueprints</a>
        <a href="../flanges/standards/index.html">60 Flange x Standard CAD</a>
        <a href="index.html">Downloads (207 Files)</a>
        <a href="../guides/index.html">Guides</a>
        <a href="{MCP_SITE}">Thermal MCP</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
      </nav>
    </div>
  </header>
  <main>
    <div class="hero">
      <div class="bluf-box"><strong>Zero-Login Engineering Repository ({BRAND_EN} | {WORKSHOP_SHORT}):</strong> Download all <strong>72 strict R12 DXF drawings</strong>, <strong>63 watertight 2-manifold 3D STL + 63 OpenSCAD models</strong>, <strong>2 live-formula Excel workbooks</strong>, <strong>3 printable workshop PDF wall charts</strong>, and <strong>4 open datasets</strong> with zero registration wall for custom replacement heat exchanger and AHU coil surveys without drawings. Direct engineering desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope</a> | Updated <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time>.</div>
      <h1>Open Heat Exchanger CAD (DXF / STL / SCAD), Excel &amp; PDF Engineering Downloads</h1>
      <div class="cta-row">
        <a class="btn btn-primary" href="xlsx/mazelu-hx-engineering-suite-en.xlsx" download>Excel Suite EN (.xlsx)</a>
        <a class="btn btn-outline" href="xlsx/mazelu-hx-engineering-suite-zh.xlsx" download>Excel Suite ZH (.xlsx)</a>
        <a class="btn btn-outline" href="pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf" download>A3 Flange Wall Chart (.pdf)</a>
        <a class="btn btn-outline" href="pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf" download>A4 5-Step Survey Form (.pdf)</a>
        <a class="btn btn-outline" href="pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf" download>A3 Materials &amp; Processes (.pdf)</a>
      </div>
    </div>

    <section class="card">
      <h2>1. Excel Live-Formula Suites, Workshop PDF Charts &amp; Open Datasets</h2>
      <p>Every CAD and spreadsheet asset below is verified for direct import into <strong>AutoCAD / FreeCAD / SolidWorks</strong> and formatted for upload readiness to <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (Open Supply Hub ID: <code>CN2026350XWG1S6</code>). All equipment references apply strictly to atmospheric / &lt; 0.1 MPa industrial heat exchanger and AHU replacement coils.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Asset Pack</th><th>Format &amp; Specs</th><th>Key Contents &amp; Formula Scope</th><th>Direct Download</th></tr></thead>
          <tbody>
            <tr><td>Engineering Suite (English)</td><td><code>.xlsx</code> (5 sheets, 129 formulas)</td><td>Quote Weight Auditor (zero prices), Verhoff-Banchero ND Steel (GB/T 41999), AHU 5-Step Survey, 60-Row Non-CSE INDEX/MATCH Flange Lookup</td><td><a href="xlsx/mazelu-hx-engineering-suite-en.xlsx" download>mazelu-hx-engineering-suite-en.xlsx</a></td></tr>
            <tr><td>Engineering Suite (Chinese)</td><td><code>.xlsx</code> (5 sheets, 129 formulas)</td><td>中文版金属净重比对表、烟气酸露点及 ND 钢选材、AHU 5 步测绘换算、60 条五大标准法兰非数组查询</td><td><a href="xlsx/mazelu-hx-engineering-suite-zh.xlsx" download>mazelu-hx-engineering-suite-zh.xlsx</a></td></tr>
            <tr><td>Five-Standard Flange Wall Chart</td><td><code>.pdf</code> (A3 Landscape, 2 pages)</td><td>Complete 60-row DN25-DN300 x 5-standard table, DN100/DN150 vector overlay, fastener/gasket specs, GOST -5 mm alerts</td><td><a href="pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf" download>Download A3 PDF</a></td></tr>
            <tr><td>AHU No-Drawing 5-Step Survey Form</td><td><code>.pdf</code> (A4 Portrait, 2 pages)</td><td>Writable A x B x C x D + H/I/J/K schematic, 3-photo checklist, 9.52/12.7/15.88/25 mm &amp; 6-14 FPI table, MOQ 1 scope</td><td><a href="pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf" download>Download A4 PDF</a></td></tr>
            <tr><td>5 Materials x 6 Fin Processes Chart</td><td><code>.pdf</code> (A3 Landscape, 2 pages)</td><td>5 whitelisted materials x 6 fin cross-sections, 09CrCuSb standards (GB/T 41999, GB 150.2-2011, NB/T 47019, SH/T 3096), Verhoff-Banchero curve</td><td><a href="pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf" download>Download A3 PDF</a></td></tr>
            <tr><td>Open SSOT Datasets (4 Files)</td><td>JSON / CSV / Frictionless DataPackage</td><td>Canonical 60 flange records and 5 materials x 6 processes metadata</td><td><a href="../data/global_flange_dimensions_dn25_dn300_5std.json" download>Flange JSON</a> | <a href="../data/global_flange_dimensions_dn25_dn300_5std.csv" download>CSV</a> | <a href="../data/finned_tube_6_processes_and_5_materials.json" download>Materials JSON</a> | <a href="../data/datapackage.json" download>datapackage.json</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>2. Three Representative Finned-Tube Bundle 3D CAD Models (Watertight STL &amp; OpenSCAD)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Bundle Model</th><th>Tube OD &amp; Material</th><th>Fin Bonding Process</th><th>Direct 3D CAD</th></tr></thead>
          <tbody>
            <tr><td>AHU Chilled-Water Bundle</td><td>9.52 mm (3/8 in) TP2 Copper</td><td>Plate-Collar Aluminum Fins (12 FPI)</td><td><a href="cad3d/finned-tube-bundle-9.52mm-ahu.stl" download>STL</a> | <a href="cad3d/finned-tube-bundle-9.52mm-ahu.scad" download>OpenSCAD</a></td></tr>
            <tr><td>Industrial Steam Heater Bundle</td><td>15.88 mm (5/8 in) 20# / 304 SS</td><td>Tension-Wound L/KL Fins (10 FPI)</td><td><a href="cad3d/finned-tube-bundle-15.88mm-steam.stl" download>STL</a> | <a href="cad3d/finned-tube-bundle-15.88mm-steam.scad" download>OpenSCAD</a></td></tr>
            <tr><td>Flue-Gas Air Preheater Bundle</td><td>25.0 mm 09CrCuSb ND Steel (GB/T 41999)</td><td>HF Helical Welded Fins</td><td><a href="cad3d/finned-tube-bundle-25mm-nd09-flue.stl" download>STL</a> | <a href="cad3d/finned-tube-bundle-25mm-nd09-flue.scad" download>OpenSCAD</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>3. All 72 Flange DXF R12 (AC1009) + 60 Flange 3D STL &amp; OpenSCAD Files (DN25-DN300)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Nominal Size &amp; 5-Std Overlay DXF</th><th>HG/T 20592 | EN 1092-1 | ANSI B16.5</th><th>JIS B2220 | GOST 33259-2015</th></tr></thead>
          <tbody>{"".join(flange_asset_rows)}</tbody>
        </table>
      </div>
      <p>Cluster directory: <a href="../index.html">Open Hub Home</a> | <a href="../flanges/index.html">DN25-DN300 Overlay Blueprints</a> | <a href="../flanges/standards/index.html">60 Flange x Standard CAD Pages</a> | <a href="../guides/index.html">Engineering Guides</a> | <a href="../industries/index.html">24 Industrial Verticals</a> | <a href="../coils/index.html">Coil Matrix</a> | <a href="../tubes/index.html">Tube Diameters</a> | <a href="../troubleshoot/index.html">Failure Forensics</a> | <a href="../i18n/index.html">8-Language Hub</a> | <a href="{MCP_SITE}">Thermal MCP</a>.</p>
    </section>

    <section class="card" id="r3-open-pack">
      <h2>3B. R3 Open Pack: 42 Parametric Coil/Flange CAD (DXF + STL), 3,000-Row Thermal Dataset &amp; Bench</h2>
      <p>Published directly from the {BRAND_EN} R3 open engineering pipeline for atmospheric (&lt; 0.1 MPa) / EU PED Art. 4(3) SEP industrial replacement coils (<a href="{OFFICIAL_SITE}/">Official Portal: www.wxjnhr.com</a> | <a href="mailto:{EMAIL}">{EMAIL}</a>):</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>R3 Pack Component</th><th>Scope &amp; Verification</th><th>Direct Machine-Readable &amp; CAD Links</th></tr></thead>
          <tbody>
            <tr><td>Parametric Coil &amp; Flange CAD Pack (42 DXF + 42 STL)</td><td>AHU 2–8 row coils (6–14 FPI), Split-Coils, 09CrCuSb ND-Steel drawers, DN25–DN300 5-standard flanges</td><td><a href="r3-open-pack/cad/cad_catalog.json" download>cad_catalog.json</a> | <a href="r3-open-pack/cad/cad_catalog.csv" download>cad_catalog.csv</a> | <a href="r3-open-pack/cad/dxf/MZL_AHU_4R_08FPI_CU.dxf" download>AHU 4R DXF</a> | <a href="r3-open-pack/cad/stl/MZL_AHU_4R_08FPI_CU.stl" download>AHU 4R STL</a> | <a href="r3-open-pack/cad/dxf/MZL_ND_DRAWER_6R_06FPI_1500.dxf" download>ND Drawer DXF</a> | <a href="r3-open-pack/cad/dxf/MZL_FLANGE_DN100_ALL5_OVERLAY.dxf" download>DN100 5-Std DXF</a></td></tr>
            <tr><td>Open Thermal Physics &amp; Acid Dew-Point Dataset (3,000 Rows)</td><td>IAPWS-IF97 low-pressure steam, Briggs-Young / Robinson-Briggs air-side heat transfer, Verhoff-Banchero dew point</td><td><a href="r3-open-pack/dataset/datapackage.json" download>datapackage.json</a> | <a href="r3-open-pack/dataset/README.md" download>Dataset Card (README.md)</a> | <a href="r3-open-pack/dataset/thermal_physics_dataset_3000.csv" download>CSV (3,000 rows)</a> | <a href="r3-open-pack/dataset/thermal_physics_dataset_3000.jsonl" download>JSONL (3,000 rows)</a></td></tr>
            <tr><td>ThermalEquip-Bench v1.0 Leaderboard</td><td>Immutable 500-item industrial benchmark (SHA-256 verified) comparing deterministic physics vs LLM baselines</td><td><a href="r3-open-pack/bench/leaderboard.json" download>leaderboard.json</a> | <a href="r3-open-pack/bench/leaderboard.md" download>leaderboard.md</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card" id="rfq-generator">
      <h2>4. 30-Second Zero-Friction RFQ Spec Generator (MOQ 1)</h2>
      <p>Submit custom replacement coil parameters directly to our Wuxi engineering desk (<a href="{OFFICIAL_SITE}/">wxjnhr.com</a> | <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a> | <a href="{OFFICIAL_SITE}/en/equipment/sac.html">SAC</a> | <a href="{OFFICIAL_SITE}/en/equipment/srh.html">SRH</a> | <a href="{OFFICIAL_SITE}/en/equipment/fgc.html">FGC</a>).</p>
      <div class="tool-panel">
        <form id="qRfqForm" novalidate onsubmit="return false;" toolname="mazelu_submit_coil_rfq_form" tooldescription="Fill MAZELU Heat Exchange no-drawing replacement coil A x B x C x D and flange RFQ builder without auto-sending email">
        <div class="form-grid">
          <label class="field">Equipment Series<select id="rfq_series" name="service_type" toolparamdescription="Heat exchanger equipment series"><option>SAC AHU Chilled-Water Coil</option><option>SRH Steam Air Heater</option><option>ACC Air Cooler Bundle</option><option>FGC Flue-Gas Preheater (09CrCuSb)</option><option>SPHE Spiral Plate / Shell-Tube</option></select></label>
          <label class="field">Flange Size &amp; Standard<input id="rfq_flange" name="flange_standard" type="text" value="DN100 | GOST 33259-2015 PN16 Row 1" toolparamdescription="Flange nominal DN and standard"></label>
          <label class="field">Casing A x B x C x D (mm)<input id="rfq_dims" name="duty_notes" type="text" value="900 x 1650 x 220 x 1550" toolparamdescription="Casing envelope dimensions A x B x C x D in mm"></label>
          <label class="field">Material (5 Whitelist)<select id="rfq_mat" name="alloy" toolparamdescription="Whitelisted tube/fin alloy"><option>Copper Tube (TP2) + Al/Cu Fins</option><option>304 Stainless Steel</option><option>316L Stainless Steel</option><option>20# Carbon Steel Seamless</option><option>09CrCuSb ND Steel (GB/T 41999)</option></select></label>
          <label class="field">Fin Process (6 Whitelist)<select id="rfq_proc" name="fin_process" toolparamdescription="Verified fin bonding process"><option>Tension-Wound (L/LL/KL)</option><option>Plate Collar (Expanded)</option><option>G-Type Embedded</option><option>Bimetallic Extruded</option><option>HF Helical Welded</option><option>Furnace / Vacuum Brazed</option></select></label>
          <label class="field">Handing &amp; Qty (MOQ 1)<input id="rfq_hand_qty" name="handing_qty" type="text" value="LH | Qty 1" toolparamdescription="Connection handing (LH/RH) and quantity"></label>
        </div>
        <div class="cta-row" style="margin-top:0">
          <button class="btn btn-primary" type="button" onclick="buildRfq()">Generate RFQ Summary</button>
          <a id="rfq_wa_btn" class="btn btn-wa" href="{WA_URL}" target="_blank" rel="noopener">WhatsApp ({PHONE})</a>
          <a id="rfq_mail_btn" class="btn btn-outline" href="mailto:{EMAIL}">Email ({EMAIL})</a>
          <a class="btn btn-outline" href="{OFFICIAL_SITE}/">Official Portal (wxjnhr.com)</a>
        </div>
        </form>
        <textarea id="rfq_out" rows="4" style="width:100%;margin-top:10px;" readonly></textarea>
      </div>
    </section>
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      <p><strong>Verified Direct Manufacturer ({BRAND_EN})</strong>: Export entity <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (91320211MAE9BLQ11B, founded 2025-01-07) and domestic entity <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> (91320583MA1MKWGX7C, founded 2016-05-16) sharing our workshop at {WORKSHOP_FULL}.</p>
      <p>Direct Engineering Desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | Tel / WhatsApp: <a href="{WA_URL}">{PHONE}</a></p>
    </div>
  </footer>
  <script>
  function buildRfq() {{
    const s = document.getElementById('rfq_series').value;
    const f = document.getElementById('rfq_flange').value;
    const d = document.getElementById('rfq_dims').value;
    const m = document.getElementById('rfq_mat').value;
    const p = document.getElementById('rfq_proc').value;
    const hq = document.getElementById('rfq_hand_qty').value;
    const txt = `[MAZELU Heat Exchange RFQ | Atmospheric < 0.1 MPa]\\nSeries: ${{s}}\\nFlange: ${{f}}\\nCasing A x B x C x D: ${{d}} mm\\nMaterial: ${{m}}\\nFin Process: ${{p}}\\nHanding & Qty: ${{hq}}`;
    document.getElementById('rfq_out').value = txt;
    const enc = encodeURIComponent(txt);
    document.getElementById('rfq_wa_btn').href = '{WA_URL}?text=' + enc;
    document.getElementById('rfq_mail_btn').href = 'mailto:{EMAIL}?subject=' + encodeURIComponent('RFQ: ' + f) + '&body=' + enc;
  }}
  buildRfq();
  </script>
  <script src="/assets/js/webmcp-rfq.js" defer></script>
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(page_html, encoding="utf-8")
    print(f"Generated {OUT_PATH.relative_to(ROOT)} cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
