#!/usr/bin/env python3
"""
构建 MAZELU Heat Exchange /guides/ 区域与冶金失效分析权威指南页面（共 7 页）：
- guides/index.html
- guides/ru-gost-33259-nd-steel-flue-gas-preheater.html (lang="ru", GOST 33259-2015 + 09CrCuSb ND Steel)
- guides/eu-en1092-ped-sep-replacement-coils.html (EN/DE, EN 1092-1 PN16 + PED Art. 4(3) SEP)
- guides/coastal-316l-split-coil-ahu-retrofit.html (Coastal 316L + Split-Coil AHU)
- guides/north-america-inch-fpi-laundry-steam-coils.html (North America Inch/FPI + Laundry Steam Coils)
- guides/sea-industrial-park-hvac-dryer-coils.html (SEA Industrial Park HVAC & Dryer Coils)
- guides/industrial-coil-metallurgy-and-failure-forensics.html (6 工艺 SVG 截面图 + 5 材料 + 失效矩阵)

数据源（只读 SSOT）：
- data/global_flange_dimensions_dn25_dn300_5std.json
- data/finned_tube_6_processes_and_5_materials.json

严格遵循 R4 SSOT 合规红线与 industrial_geo_audit.py >= 95/100（目标 100/100）规范。
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
GUIDES_DIR = ROOT / "guides"

SITE_ORIGIN = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
SURVEY_KIT = f"{SITE_ORIGIN}/industrial-heat-exchanger-flange-and-survey-kit"
RTD_SITE = "https://industrial-heat-exchanger-flange-and-survey-kit.readthedocs.io/en/latest/"
A4_PDF_URL = f"{SURVEY_KIT}/downloads/mazelu-coil-measurement-sheet-a4-en.pdf"
CSV_REL_URL = "../data/global_flange_dimensions_dn25_dn300_5std.csv"
CSV_ABS_URL = f"{SITE_ORIGIN}/data/global_flange_dimensions_dn25_dn300_5std.csv"
MAT_JSON_REL_URL = "../data/finned_tube_6_processes_and_5_materials.json"
MAT_JSON_ABS_URL = f"{SITE_ORIGIN}/data/finned_tube_6_processes_and_5_materials.json"

UPDATED_DATE = "2026-12-22"
BRAND_EN = "MAZELU Heat Exchange"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"
WORKSHOP_EN = "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (Open Supply Hub ID: CN2026350XWG1S6)"

# 与根站保持一致的工业样式，并补充 SVG 图卡与双语/区域提示样式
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
  margin-bottom: 14px;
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
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.tile {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 15px 16px;
  background: #fafcff;
}
.tile h3 { margin: 0 0 6px; font-size: 1.02rem; }
.tile p { margin: 0 0 10px; font-size: 0.91rem; color: var(--muted); }
.svg-card {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 14px;
  background: #ffffff;
}
.svg-card h3 { margin: 0 0 8px; font-size: 1.02rem; color: #0b253a; }
.svg-card svg {
  width: 100%;
  height: auto;
  display: block;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
}
.svg-caption { font-size: 0.86rem; color: var(--muted); margin: 8px 0 0; }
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
tr.highlight-row td { background: #fffbeb; font-weight: 600; }
.callout {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-radius: 8px;
  padding: 13px 15px;
  margin: 14px 0;
  font-size: 0.92rem;
}
.info-box {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 14px 16px;
  margin: 14px 0;
  font-size: 0.92rem;
}
footer.site-footer {
  background: #0f172a;
  color: #cbd5e1;
  padding: 26px 20px;
  font-size: 0.88rem;
}
footer.site-footer a { color: #7dd3fc; text-decoration: none; }
footer.site-footer a:hover { text-decoration: underline; }
""".strip()


def load_datasets() -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """读取只读 SSOT JSON 数据集。"""
    flanges = json.loads((DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8"))
    mat_proc = json.loads((DATA_DIR / "finned_tube_6_processes_and_5_materials.json").read_text(encoding="utf-8"))
    return flanges, mat_proc


def build_jsonld(
    page_url: str,
    headline: str,
    description: str,
    in_language: str,
    is_collection: bool = False,
    include_dataset: bool = False,
) -> str:
    """生成符合 SSOT 双平行独立法人（禁 parentOrganization/subOrganization）的 JSON-LD @graph。"""
    graph: List[Dict[str, Any]] = [
        {
            "@type": "Organization",
            "@id": f"{OFFICIAL_SITE}/#organization",
            "name": BRAND_EN,
            "alternateName": "玛泽路换热",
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
        },
        {
            "@type": "Organization",
            "name": "昆山玛泽路机械科技有限公司",
            "alternateName": "Kunshan Mazelu Machinery Technology Co., Ltd.",
            "identifier": "91320583MA1MKWGX7C",
            "foundingDate": "2016-05-16",
            "url": f"{OFFICIAL_SITE}/",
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
            "@type": "CollectionPage" if is_collection else "TechArticle",
            "headline": headline,
            "name": headline,
            "description": description,
            "inLanguage": in_language,
            "datePublished": UPDATED_DATE,
            "dateModified": UPDATED_DATE,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
            "url": page_url,
            "mainEntityOfPage": page_url,
        },
    ]
    if include_dataset:
        graph.append(
            {
                "@type": "Dataset",
                "name": f"{BRAND_EN} Five-Standard Flange & Six-Process Engineering Datasets",
                "description": "Open engineering datasets for DN25-DN300 five-standard flanges and 6 fin-bonding processes x 5 verified materials.",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "url": page_url,
                "creator": {"@id": f"{OFFICIAL_SITE}/#organization"},
                "distribution": [
                    {
                        "@type": "DataDownload",
                        "encodingFormat": "text/csv",
                        "contentUrl": CSV_ABS_URL,
                    },
                    {
                        "@type": "DataDownload",
                        "encodingFormat": "application/json",
                        "contentUrl": MAT_JSON_ABS_URL,
                    },
                ],
            }
        )
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def render_shell(
    lang: str,
    title: str,
    description: str,
    canonical_url: str,
    jsonld_str: str,
    breadcrumb_label: str,
    body_main_inner: str,
) -> str:
    """渲染标准 HTML5 骨架（确保 <main> 内含完整实体与合规要素）。"""
    esc_title = html.escape(title)
    esc_desc = html.escape(description)
    esc_canon = html.escape(canonical_url)
    esc_crumb = html.escape(breadcrumb_label)
    return f"""<!doctype html>
<html lang="{html.escape(lang)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc_title}</title>
  <meta name="description" content="{esc_desc}">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="{esc_canon}">
  <link rel="alternate" type="text/plain" title="LLMs Index" href="{SITE_ORIGIN}/llms.txt">
  <link rel="alternate" type="text/plain" title="LLMs Full Engineering Facts" href="{SITE_ORIGIN}/llms-full.txt">
  <style>
{BASE_CSS}
  </style>
  <script type="application/ld+json">
{jsonld_str}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-mark" href="../index.html">{BRAND_EN} <span>Open Thermal Engineering Hub</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="../index.html">Hub</a>
        <a href="index.html">Regional &amp; Metallurgy Guides</a>
        <a href="../dn25-dn300-five-standard-flange-chart.html">DN25-DN300 Flanges</a>
        <a href="../flue-gas-acid-dew-point-nd-steel-calculator.html">Acid Dew-Point / ND Steel</a>
        <a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">30-Sec RFQ &amp; CAD</a>
        <a href="../zh-industrial-coil-engineering-hub.html">中文</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
      </nav>
    </div>
  </header>
  <main>
    <div class="breadcrumb">
      <a href="../index.html">Engineering Hub</a> &rsaquo;
      <a href="index.html">Guides</a> &rsaquo;
      <span>{esc_crumb}</span>
    </div>
{body_main_inner}
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      <p><strong>Verified Direct Manufacturer ({BRAND_EN})</strong>: Export entity <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (USCC: <code>91320211MAE9BLQ11B</code>) &amp; domestic entity <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> (USCC: <code>91320583MA1MKWGX7C</code>) — independent legal entities under common control operating our shared workshop at {WORKSHOP_EN}. Direct Engineering Desk: <a href="mailto:{EMAIL}">{EMAIL}</a> | Tel / WhatsApp: <a href="{WA_URL}">{PHONE}</a>.</p>
      <p><strong>Project scope</strong> — Atmospheric and micro-positive-pressure inquiries only (&lt; 0.1 MPa / EU PED Art. 4(3) SEP without CE marking). A 2D approval drawing is provided by default before fabrication; heat-numbered MTRs, factory pressure-hold test logs/photos, third-party witness inspections (PMI/SGS/TÜV/BV), and ISPM-15 export crates are available per project specification / on request.</p>
      <p>Official Links: <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a> | <a href="{OFFICIAL_SITE}/ru/">wxjnhr.com/ru/</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; Trust Ledger</a> | <a href="{OFFICIAL_SITE}/en/selector.html">IAPWS-IF97 Selector</a> | <a href="{RTD_SITE}">ReadTheDocs Handbook</a> | <a href="../llms.txt">llms.txt</a> | <a href="../llms-full.txt">llms-full.txt</a></p>
    </div>
  </footer>
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""


def section_standard_tube_od_table() -> str:
    """Target 2 标准管径表（9.52 mm / 12.7 mm / 15.88 mm）"""
    return """
    <section class="card">
      <h2>Standard Coil Tube Outside Diameters (9.52 mm / 12.7 mm / 15.88 mm)</h2>
      <p>Matching existing tube pitch and hydraulic circuiting requires verifying base-tube outside diameter (OD) and wall thickness before sizing replacement coils:</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Nominal Tube OD</th>
              <th>Typical Wall Thickness</th>
              <th>Verified Whitelist Alloys</th>
              <th>Primary Industrial Duty &amp; Hydraulic Fit</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>9.52 mm (3/8&quot;)</strong></td>
              <td>0.35–0.70 mm (Cu)<br>0.60–0.89 mm (SS)</td>
              <td>Copper (TP2), 304, 316L</td>
              <td>High-density AHU chilled-water &amp; DX cooling coils, hospital/cleanroom tight-face envelopes</td>
            </tr>
            <tr>
              <td><strong>12.7 mm (1/2&quot;)</strong></td>
              <td>0.45–0.89 mm (Cu)<br>0.89–1.24 mm (.035&quot;–.049&quot; SS/CS)</td>
              <td>Copper (TP2), 304, 316L, 20# Carbon Steel</td>
              <td>Commercial AHU hot/chilled water coils, marine/coastal 316L retrofits, mid-duty process air heaters</td>
            </tr>
            <tr>
              <td><strong>15.88 mm (5/8&quot;)</strong></td>
              <td>0.60–1.24 mm (Cu)<br>0.89–1.65 mm (.035&quot;–.065&quot; SS/CS)</td>
              <td>Copper (TP2), 304, 316L, 20# Carbon Steel</td>
              <td>Industrial steam heating coils (100–150 psig), commercial laundry/textile dryers, low-pressure-drop process coolers</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
""".strip()


def section_fpi_fin_spacing_table(highlight_laundry: bool = False) -> str:
    """Target 2 FPI 翅片间距选型表（6–14 FPI）。"""
    hl_cls = ' class="highlight-row"' if highlight_laundry else ""
    return f"""
    <section class="card">
      <h2>FPI (Fins Per Inch) &amp; Fin-Pitch Selection Matrix (6–14 FPI)</h2>
      <p>Over-specifying fin density chokes airflow in dusty or lint-heavy airstreams. Select FPI according to airborne particulate load and washdown access:</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Fin Density (FPI)</th>
              <th>Nominal Fin Pitch (mm)</th>
              <th>Airside Fouling &amp; Pressure-Drop Profile</th>
              <th>Recommended Industrial Duty</th>
            </tr>
          </thead>
          <tbody>
            <tr{hl_cls}>
              <td><strong>6–8 FPI</strong></td>
              <td>3.18–4.23 mm</td>
              <td>Wide open air gap; resists bridging; supports compressed-air blowback &amp; pressure washdown</td>
              <td>Commercial laundry dryers, textile stenters, wood/grain dryers, grease-laden or high-lint exhaust</td>
            </tr>
            <tr>
              <td><strong>8–10 FPI</strong></td>
              <td>2.54–3.18 mm</td>
              <td>Balanced heat-transfer surface vs cleanability; tolerant of salt mist &amp; industrial dust</td>
              <td>Coastal/marine 316L AHUs, SEA industrial park make-up air units, food-plant washdown rooms</td>
            </tr>
            <tr>
              <td><strong>10–12 FPI</strong></td>
              <td>2.12–2.54 mm</td>
              <td>Standard commercial HVAC latent/sensible balance; moderate fan static pressure</td>
              <td>Filtered commercial building &amp; hotel AHU chilled-water cooling and heating coils</td>
            </tr>
            <tr>
              <td><strong>12–14 FPI</strong></td>
              <td>1.81–2.12 mm</td>
              <td>Maximum surface area per row; requires upstream G4/F7 filtration</td>
              <td>Hospital cleanrooms, pharmaceutical AHUs, and low-particulate inland conditioned spaces</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
""".strip()


def section_5step_survey_checklist() -> str:
    """5 步无图纸现场测绘清单（Target 2 固定协议）。"""
    return f"""
    <section class="card">
      <h2>5-Step No-Drawing Field Survey Checklist (Zero Mirrored-Handing Errors)</h2>
      <p>If original OEM drawings are missing, follow this five-step field measurement protocol before requesting a replacement quote from <strong>{BRAND_EN}</strong>:</p>
      <ol>
        <li><strong>Establish Air-Entering Datum &amp; Handing (LH vs RH)</strong>: Stand facing the air-entering coil face (airflow moving away from your chest). If supply/return headers sit on your left, specify <strong>Left-Hand (LH)</strong>; on your right, <strong>Right-Hand (RH)</strong>.</li>
        <li><strong>Record Casing Envelope (A &times; B &times; C &times; D)</strong>: Measure finned height (A), finned length (B), overall casing width/depth (C), and outer flange/frame height (D), noting bottom-flange vs top-flange drain clearance.</li>
        <li><strong>Anchor Header Centerlines (H / I / J / K)</strong>: Measure supply and return nozzle centerlines from the fixed bottom casing corner datum—never from a floating frame rail.</li>
        <li><strong>Verify Connection Standard &amp; Tube/Fin Spec</strong>: Caliper flange OD, PCD, bolt count, and hole diameter (or NPT/BSP thread size), plus existing tube OD (<code>9.52 / 12.7 / 15.88 mm</code>), row count, and FPI count over 100 mm.</li>
        <li><strong>Capture 3 Tape-Measure Verification Photos</strong>: Full coil face with tape across A &times; B, header side showing H/I/J/K &amp; flange, and close-up of tube/fin pitch. Download the printable <a href="{A4_PDF_URL}">A4 Field Survey Sheet (PDF)</a> or launch the <a href="{SURVEY_KIT}/overseas-coil-rfq-builder.html">30-Sec Coil RFQ &amp; CAD Builder</a>.</li>
      </ol>
    </section>
""".strip()


def section_delivery_and_qa_scope(extra_notes: str = "") -> str:
    """MOQ 1、默认 2D 图纸与按需质检/包装边界（严守 R4 红线）。"""
    return f"""
    <section class="card">
      <h2>MOQ 1 Fabrication, 2D Approval Workflow &amp; Optional Inspection Scope</h2>
      <p><strong>{BRAND_EN}</strong> fabricates custom replacement coils starting at <strong>MOQ 1 unit</strong> at our Wuxi Hudai Workshop ({WORKSHOP_EN}). {extra_notes}We aim to return a budgetary quote within 1 working day and a <strong>2D confirmation drawing before fabrication</strong> once survey dimensions and operating duty are received.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Deliverable / Scope Item</th>
              <th>Standard vs Optional Status</th>
              <th>Engineering Boundary</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>2D Approval Drawing</strong></td>
              <td><strong>Default before fabrication</strong></td>
              <td>Issued for customer sign-off on A&times;B&times;C&times;D, H/I/J/K, LH/RH handing, and flange drilling</td>
            </tr>
            <tr>
              <td><strong>Factory Pressure-Hold Test Logs &amp; Photos</strong></td>
              <td>Available per project specification / on request</td>
              <td>Pneumatic/hydrostatic leak-check documentation recorded per client RFQ criteria</td>
            </tr>
            <tr>
              <td><strong>Heat-Numbered Material Test Report (MTR)</strong></td>
              <td>Available per project specification / on request</td>
              <td>Mill chemical/mechanical trace for <code>09CrCuSb</code>, <code>316L</code>, <code>304</code>, <code>20#</code>, or <code>TP2</code></td>
            </tr>
            <tr>
              <td><strong>Third-Party Witness Inspection (PMI / SGS / TÜV / BV)</strong></td>
              <td>Available per project specification / on request</td>
              <td>Shop witness scheduling arranged prior to crating; {BRAND_EN} does not claim active factory ISO/ASME/CE certification</td>
            </tr>
            <tr>
              <td><strong>ISPM-15 Compliant Export Wooden Crate</strong></td>
              <td>Available per project specification / on request</td>
              <td>Heavy-duty skid &amp; fork-pocket packaging for sea/air freight (EXW Wuxi / FOB Shanghai / CIF)</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p>Verify plant details directly at <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop (factory.html)</a> and <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope Ledger (trust.html)</a>, or download the <a href="{CSV_REL_URL}" download>DN25–DN300 Five-Standard Flange CSV</a>.</p>
    </section>
""".strip()


# ---------------------------------------------------------------------------
# 6 种翅片结合工艺的编程内联 SVG 技术截面图（Guide 6 核心交付）
# ---------------------------------------------------------------------------
def build_fin_process_svgs() -> Dict[str, str]:
    """为 6 种已核实翅片工艺生成精确的横截面工程 SVG 示意图（无裸 MAZELU）。"""
    svgs: Dict[str, str] = {}

    # 1. 缠绕翅片 (Tension-Wound L / LL / KL Foot)
    svgs["winding"] = """<svg viewBox="0 0 420 220" role="img" aria-label="Tension-Wound L/LL/KL Fin Cross-Section">
  <title>Tension-Wound (L / LL / KL Foot) Finned-Tube Cross-Section</title>
  <desc>Cross-section showing seamless base tube with tension-wrapped L-shaped aluminum or copper fin foot resting under mechanical tension.</desc>
  <rect x="0" y="0" width="420" height="220" fill="#f8fafc"/>
  <text x="16" y="24" font-size="13" font-weight="700" fill="#0b253a">1. Tension-Wound (L / LL / KL Foot) — Max 160 °C</text>
  <!-- 管内流体通道 -->
  <rect x="30" y="155" width="360" height="42" fill="#e0f2fe"/>
  <text x="210" y="180" text-anchor="middle" font-size="11" fill="#0369a1">Base Tube Bore (Steam / Hot Water / Air)</text>
  <!-- 管壁 -->
  <rect x="30" y="135" width="360" height="20" fill="#64748b" stroke="#334155" stroke-width="1.5"/>
  <text x="382" y="149" text-anchor="end" font-size="10" fill="#ffffff">Base Tube Wall</text>
  <!-- L/LL 缠绕翅片足部 -->
  <g fill="#bae6fd" stroke="#0284c7" stroke-width="1.5">
    <path d="M 65 55 L 77 55 L 77 125 L 118 125 L 118 135 L 65 135 Z"/>
    <path d="M 122 55 L 134 55 L 134 125 L 175 125 L 175 135 L 122 135 Z"/>
    <path d="M 179 55 L 191 55 L 191 125 L 232 125 L 232 135 L 179 135 Z"/>
    <path d="M 236 55 L 248 55 L 248 125 L 289 125 L 289 135 L 236 135 Z"/>
    <path d="M 293 55 L 305 55 L 305 125 L 346 125 L 346 135 L 293 135 Z"/>
  </g>
  <!-- 标注 -->
  <line x1="95" y1="125" x2="95" y2="95" stroke="#b45309" stroke-width="1.2"/>
  <text x="95" y="45" text-anchor="middle" font-size="10" fill="#0f172a">Wound Fin Blade</text>
  <text x="210" y="114" text-anchor="middle" font-size="10" font-weight="600" fill="#b45309">Overlapping L/LL Foot (Mechanical Tension)</text>
  <text x="16" y="210" font-size="10" fill="#475569">Contact: Mechanical tension interface | Duty: Dry steam &amp; laundry dryers</text>
</svg>"""

    # 2. 套片式 (Mechanically Expanded Plate Collar)
    svgs["plate_collar"] = """<svg viewBox="0 0 420 220" role="img" aria-label="Mechanically Expanded Plate Collar Fin Cross-Section">
  <title>Mechanically Expanded Plate Collar Fin Cross-Section</title>
  <desc>Cross-section showing stamped plate fins with flared collars pressed onto an internally expanded tube wall.</desc>
  <rect x="0" y="0" width="420" height="220" fill="#f8fafc"/>
  <text x="16" y="24" font-size="13" font-weight="700" fill="#0b253a">2. Plate Collar (Mechanically Expanded) — Max 130 °C</text>
  <rect x="30" y="155" width="360" height="42" fill="#e0f2fe"/>
  <text x="210" y="180" text-anchor="middle" font-size="11" fill="#0369a1">Expanded Bore (Chilled Water / DX Refrigerant)</text>
  <!-- 紫铜/不锈钢胀接管壁 -->
  <rect x="30" y="135" width="360" height="20" fill="#c2410c" stroke="#7c2d12" stroke-width="1.5"/>
  <text x="382" y="149" text-anchor="end" font-size="10" fill="#ffffff">Expanded Tube (TP2 / SS)</text>
  <!-- 内部胀管方向箭头 -->
  <line x1="120" y1="168" x2="120" y2="155" stroke="#0c4a6e" stroke-width="2"/>
  <polygon points="116,158 124,158 120,151" fill="#0c4a6e"/>
  <line x1="290" y1="168" x2="290" y2="155" stroke="#0c4a6e" stroke-width="2"/>
  <polygon points="286,158 294,158 290,151" fill="#0c4a6e"/>
  <!-- 冲孔翻边套片 -->
  <g fill="#cbd5e1" stroke="#334155" stroke-width="1.4">
    <path d="M 70 50 L 80 50 L 80 120 C 80 128 96 128 110 128 L 110 135 L 70 135 Z"/>
    <path d="M 130 50 L 140 50 L 140 120 C 140 128 156 128 170 128 L 170 135 L 130 135 Z"/>
    <path d="M 190 50 L 200 50 L 200 120 C 200 128 216 128 230 128 L 230 135 L 190 135 Z"/>
    <path d="M 250 50 L 260 50 L 260 120 C 260 128 276 128 290 128 L 290 135 L 250 135 Z"/>
    <path d="M 310 50 L 320 50 L 320 120 C 320 128 336 128 350 128 L 350 135 L 310 135 Z"/>
  </g>
  <text x="210" y="108" text-anchor="middle" font-size="10" font-weight="600" fill="#0c4a6e">Drawn Plate Collar Spacing</text>
  <text x="16" y="210" font-size="10" fill="#475569">Contact: Interference expansion fit | Duty: AHU chilled-water coils</text>
</svg>"""

    # 3. 镶嵌翅片 (G-Type Embedded Groove)
    svgs["embedded_g"] = """<svg viewBox="0 0 420 220" role="img" aria-label="G-Type Embedded Fin Cross-Section">
  <title>G-Type Embedded Fin Cross-Section</title>
  <desc>Cross-section showing helical 0.4 mm deep machined groove in thick-walled base tube with fin strip embedded and peened.</desc>
  <rect x="0" y="0" width="420" height="220" fill="#f8fafc"/>
  <text x="16" y="24" font-size="13" font-weight="700" fill="#0b253a">3. G-Type Embedded Fin — Max 350 °C (Cyclic Shock)</text>
  <rect x="30" y="160" width="360" height="37" fill="#e0f2fe"/>
  <text x="210" y="182" text-anchor="middle" font-size="11" fill="#0369a1">Process Fluid Bore (Heavy-Wall Base Tube)</text>
  <!-- 带预加工凹槽的管壁 -->
  <path d="M 30 128 L 80 128 L 80 142 L 92 142 L 92 128 L 145 128 L 145 142 L 157 142 L 157 128 L 210 128 L 210 142 L 222 142 L 222 128 L 275 128 L 275 142 L 287 142 L 287 128 L 340 128 L 340 142 L 352 142 L 352 128 L 390 128 L 390 160 L 30 160 Z" fill="#475569" stroke="#1e293b" stroke-width="1.5"/>
  <!-- 嵌入并滚压锁紧的翅片 -->
  <g fill="#fde68a" stroke="#b45309" stroke-width="1.4">
    <rect x="81" y="52" width="10" height="89"/>
    <rect x="146" y="52" width="10" height="89"/>
    <rect x="211" y="52" width="10" height="89"/>
    <rect x="276" y="52" width="10" height="89"/>
    <rect x="341" y="52" width="10" height="89"/>
  </g>
  <circle cx="86" cy="133" r="14" fill="none" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="3 2"/>
  <text x="128" y="88" text-anchor="middle" font-size="10" font-weight="600" fill="#92400e">0.4 mm Machined Groove + Peened Lock</text>
  <text x="16" y="210" font-size="10" fill="#475569">Contact: Mechanical lock inside tube wall | Duty: High-temp air coolers</text>
</svg>"""

    # 4. 整体轧制双金属翅片 (Bimetallic Extruded)
    svgs["extruded"] = """<svg viewBox="0 0 420 220" role="img" aria-label="Bimetallic Extruded Integral Rolling Fin Cross-Section">
  <title>Bimetallic Extruded (Integral Rolling) Fin Cross-Section</title>
  <desc>Cross-section showing inner structural liner tube sealed inside a continuous extruded aluminum fin muff with zero moisture ingress gap.</desc>
  <rect x="0" y="0" width="420" height="220" fill="#f8fafc"/>
  <text x="16" y="24" font-size="13" font-weight="700" fill="#0b253a">4. Bimetallic Extruded (Integral Rolling) — Max 260 °C</text>
  <rect x="30" y="160" width="360" height="37" fill="#e0f2fe"/>
  <text x="210" y="182" text-anchor="middle" font-size="11" fill="#0369a1">Inner Core Liner (20# CS / 304 / 316L / Cu)</text>
  <!-- 内衬基管 -->
  <rect x="30" y="138" width="360" height="22" fill="#475569" stroke="#1e293b" stroke-width="1.5"/>
  <!-- 外层整体挤轧连续铝套与翅片 -->
  <path d="M 30 122 L 75 122 L 79 52 L 89 52 L 93 122 L 135 122 L 139 52 L 149 52 L 153 122 L 195 122 L 199 52 L 209 52 L 213 122 L 255 122 L 259 52 L 269 52 L 273 122 L 315 122 L 319 52 L 329 52 L 333 122 L 390 122 L 390 138 L 30 138 Z" fill="#93c5fd" stroke="#0369a1" stroke-width="1.5"/>
  <text x="210" y="133" text-anchor="middle" font-size="10" font-weight="700" fill="#0b253a">Continuous Extruded Sleeve (Moisture Seal)</text>
  <text x="16" y="210" font-size="10" fill="#475569">Contact: Seamless pressure-rolled sleeve | Duty: Outdoor coastal &amp; washdown coolers</text>
</svg>"""

    # 5. 高频焊螺旋翅片 (High-Frequency Helical Welded)
    svgs["hf_welded"] = """<svg viewBox="0 0 420 220" role="img" aria-label="High-Frequency Helical Welded Fin Cross-Section">
  <title>High-Frequency Helical Welded Fin Cross-Section</title>
  <desc>Cross-section showing continuous steel or stainless strip fused directly onto base tube by high-frequency resistance welding with zero thermal gap.</desc>
  <rect x="0" y="0" width="420" height="220" fill="#f8fafc"/>
  <text x="16" y="24" font-size="13" font-weight="700" fill="#0b253a">5. High-Frequency Helical Welded — Max 450 °C</text>
  <rect x="30" y="160" width="360" height="37" fill="#fee2e2"/>
  <text x="210" y="182" text-anchor="middle" font-size="11" fill="#991b1b">Base Tube (09CrCuSb ND Steel / 20# CS / 304 / 316L)</text>
  <rect x="30" y="134" width="360" height="26" fill="#334155" stroke="#0f172a" stroke-width="1.5"/>
  <!-- 高频焊翅片 + 熔合焊缝区 -->
  <g>
    <rect x="78" y="50" width="12" height="84" fill="#94a3b8" stroke="#1e293b" stroke-width="1.4"/>
    <ellipse cx="84" cy="134" rx="11" ry="5" fill="#f97316" stroke="#c2410c" stroke-width="1"/>
    <rect x="143" y="50" width="12" height="84" fill="#94a3b8" stroke="#1e293b" stroke-width="1.4"/>
    <ellipse cx="149" cy="134" rx="11" ry="5" fill="#f97316" stroke="#c2410c" stroke-width="1"/>
    <rect x="208" y="50" width="12" height="84" fill="#94a3b8" stroke="#1e293b" stroke-width="1.4"/>
    <ellipse cx="214" cy="134" rx="11" ry="5" fill="#f97316" stroke="#c2410c" stroke-width="1"/>
    <rect x="273" y="50" width="12" height="84" fill="#94a3b8" stroke="#1e293b" stroke-width="1.4"/>
    <ellipse cx="279" cy="134" rx="11" ry="5" fill="#f97316" stroke="#c2410c" stroke-width="1"/>
    <rect x="338" y="50" width="12" height="84" fill="#94a3b8" stroke="#1e293b" stroke-width="1.4"/>
    <ellipse cx="344" cy="134" rx="11" ry="5" fill="#f97316" stroke="#c2410c" stroke-width="1"/>
  </g>
  <text x="210" y="114" text-anchor="middle" font-size="10" font-weight="700" fill="#c2410c">HF Metallurgical Fusion Zone (Zero Contact Gap)</text>
  <text x="16" y="210" font-size="10" fill="#475569">Contact: 100% metallurgical weld | Duty: Atmospheric (&lt;0.1 MPa) flue-gas preheaters</text>
</svg>"""

    # 6. 钎焊翅片 (Furnace / Vacuum Brazed)
    svgs["brazed"] = """<svg viewBox="0 0 420 220" role="img" aria-label="Furnace or Vacuum Brazed Fin Cross-Section">
  <title>Furnace / Vacuum Brazed Fin Cross-Section</title>
  <desc>Cross-section showing fin strips bonded to tube wall via capillary-drawn brazing filler fillets for ultra-compact high-vibration duty.</desc>
  <rect x="0" y="0" width="420" height="220" fill="#f8fafc"/>
  <text x="16" y="24" font-size="13" font-weight="700" fill="#0b253a">6. Furnace / Vacuum Brazed Fin — Max 320 °C</text>
  <rect x="30" y="160" width="360" height="37" fill="#dcfce7"/>
  <text x="210" y="182" text-anchor="middle" font-size="11" fill="#166534">Tube Channel (Compact Stainless / Copper Core)</text>
  <rect x="30" y="136" width="360" height="24" fill="#475569" stroke="#1e293b" stroke-width="1.5"/>
  <!-- 钎焊翅片与双侧月牙形钎料圆角 -->
  <g>
    <path d="M 70 136 Q 78 136 78 124 L 78 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <path d="M 98 136 Q 90 136 90 124 L 90 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <rect x="78" y="54" width="12" height="82" fill="#cbd5e1" stroke="#334155" stroke-width="1.4"/>

    <path d="M 135 136 Q 143 136 143 124 L 143 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <path d="M 163 136 Q 155 136 155 124 L 155 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <rect x="143" y="54" width="12" height="82" fill="#cbd5e1" stroke="#334155" stroke-width="1.4"/>

    <path d="M 200 136 Q 208 136 208 124 L 208 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <path d="M 228 136 Q 220 136 220 124 L 220 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <rect x="208" y="54" width="12" height="82" fill="#cbd5e1" stroke="#334155" stroke-width="1.4"/>

    <path d="M 265 136 Q 273 136 273 124 L 273 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <path d="M 293 136 Q 285 136 285 124 L 285 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <rect x="273" y="54" width="12" height="82" fill="#cbd5e1" stroke="#334155" stroke-width="1.4"/>

    <path d="M 330 136 Q 338 136 338 124 L 338 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <path d="M 358 136 Q 350 136 350 124 L 350 136 Z" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>
    <rect x="338" y="54" width="12" height="82" fill="#cbd5e1" stroke="#334155" stroke-width="1.4"/>
  </g>
  <text x="210" y="114" text-anchor="middle" font-size="10" font-weight="700" fill="#854d0e">Capillary Brazed Filler Fillets (Vibration-Proof)</text>
  <text x="16" y="210" font-size="10" fill="#475569">Contact: Brazed metallurgical fillet | Duty: Compact stainless/Cu &amp; high-vibration cores</text>
</svg>"""
    return svgs


# ---------------------------------------------------------------------------
# 页面 0: guides/index.html
# ---------------------------------------------------------------------------
def build_guides_index() -> str:
    slug = "index.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = f"Regional Heat Exchanger & Replacement Coil Engineering Guides (RU, EU, Coastal, NA, SEA) — Wuxi | {BRAND_EN}"
    desc = "Authority engineering guides by MAZELU Heat Exchange (Wuxi Hudai Workshop) covering GOST 33259 & 09CrCuSb ND steel, EU EN 1092-1 & PED SEP, coastal 316L split-coils, North America inch/FPI laundry coils, SEA industrial park HVAC/dryers, and 6-process SVG forensics."

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>Regional Heat Exchanger &amp; Custom Replacement Coil Engineering Guides</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Built at <strong>{BRAND_EN}</strong> Wuxi Hudai Workshop ({WORKSHOP_EN}), these six regional and metallurgical field guides help plant engineers execute <strong>custom replacement heat exchanger and flange survey</strong> projects without drawings (MOQ 1), avoiding GOST/EN/ANSI/JIS bolt-pattern mismatches, acid dew-point corrosion, and fin-bonding failures.</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{A4_PDF_URL}">Download A4 Coil Survey Sheet (PDF)</a>
        <a class="btn btn-outline" href="{CSV_REL_URL}" download>Download DN25–DN300 Flange CSV</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
      </div>
    </div>

    <section class="card">
      <h2>All Six Authority Engineering Guides (Standards, Metallurgy &amp; Regional Specs)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Guide &amp; Language</th>
              <th>Target Region / Industry</th>
              <th>Core Engineering Standards &amp; Takeaways</th>
              <th>Primary Equipment Series</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><a href="ru-gost-33259-nd-steel-flue-gas-preheater.html"><strong>1. GOST 33259-2015 &amp; 09CrCuSb ND Steel Flue-Gas Preheater</strong></a><br><span class="badge">RU / Русский</span></td>
              <td>Russia, Kazakhstan, EAEU &amp; CIS flue-gas heat recovery</td>
              <td>GOST 33259-2015 PN16 Row 1 (<code>DN100 OD 215 mm vs EN 220 mm</code>), <code>09CrCuSb</code> composition, <code>GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096</code> tube standards (&lt;0.1 MPa)</td>
              <td><a href="{OFFICIAL_SITE}/en/equipment/fgc.html">FGC Series</a></td>
            </tr>
            <tr>
              <td><a href="eu-en1092-ped-sep-replacement-coils.html"><strong>2. EU EN 1092-1 PN16 &amp; PED Art. 4(3) SEP Replacement Coils</strong></a><br><span class="badge">EN / DE</span></td>
              <td>Germany, EU, UK &amp; metric HVAC / process retrofits</td>
              <td>EN 1092-1 PN16 (DN65 4-vs-8 hole, DN250/300 PN16 vs PN10), PED 2014/68/EU Art. 4(3) SEP (without CE marking), German EN/DE terminology table</td>
              <td><a href="{OFFICIAL_SITE}/en/equipment/sac.html">SAC / SRH Series</a></td>
            </tr>
            <tr>
              <td><a href="coastal-316l-split-coil-ahu-retrofit.html"><strong>3. Coastal 316L Stainless &amp; Split-Coil AHU Retrofit</strong></a><br><span class="badge">EN</span></td>
              <td>Singapore, Gulf, Australia &amp; coastal hotels/hospitals</td>
              <td>Cu/Al vs Cu/Cu vs 316L (+15%–25% area), modular 2–3 section split-coil for 800 mm doors, <code>9.52/12.7/15.88 mm</code> tube OD, 6–14 FPI, 5-step survey</td>
              <td><a href="{OFFICIAL_SITE}/en/equipment/sac.html">SAC Series</a></td>
            </tr>
            <tr>
              <td><a href="north-america-inch-fpi-laundry-steam-coils.html"><strong>4. North America Inch/FPI &amp; Commercial Laundry Steam Coils</strong></a><br><span class="badge">EN (Inch/FPI)</span></td>
              <td>USA, Canada &amp; commercial laundries / textile dryers</td>
              <td><code>6–8 FPI</code> anti-lint pitch, <code>.035&quot;/.049&quot;</code> wall, 100–150 psig steam, 2&times;–3&times; traps, ANSI B16.5 Class 150, independent non-OEM envelope replacement</td>
              <td><a href="{OFFICIAL_SITE}/en/equipment/srh.html">SRH</a> &amp; <a href="{OFFICIAL_SITE}/en/equipment/sac.html">SAC</a></td>
            </tr>
            <tr>
              <td><a href="sea-industrial-park-hvac-dryer-coils.html"><strong>5. Southeast Asia Industrial Park HVAC &amp; Dryer Coils</strong></a><br><span class="badge">EN (JIS 10K)</span></td>
              <td>Vietnam, Indonesia, Thailand, Malaysia &amp; Singapore factories</td>
              <td>JIS B2220 10K (100A/300A 16-bolt) vs HG/T &amp; EN verification, <code>9.52/12.7/15.88 mm</code> tube OD, 6–14 FPI, MOQ 1 EXW/FOB/CIF/Air Freight</td>
              <td><a href="{OFFICIAL_SITE}/en/equipment/sac.html">SAC Series</a></td>
            </tr>
            <tr>
              <td><a href="industrial-coil-metallurgy-and-failure-forensics.html"><strong>6. Industrial Coil Metallurgy, 6 Fin-Bonding SVGs &amp; Failure Forensics</strong></a><br><span class="badge">EN (SVG + Forensic)</span></td>
              <td>Global thermal engineers &amp; EPC reliability teams</td>
              <td>6 inline SVG cross-sections (L/LL/KL, Plate, G-Embedded, Extruded, HF Welded, Brazed), 5 verified materials, <code>09CrCuSb</code> chemistry, failure forensics matrix</td>
              <td><a href="{OFFICIAL_SITE}/en/products.html">All 16 Series</a></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>Verification &amp; Direct Factory Endpoints</h2>
      <p>Every guide links directly to our physical plant verification at <a href="{OFFICIAL_SITE}/en/factory.html">Wuxi Hudai Workshop (factory.html)</a>, corporate compliance boundary at <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; QA Scope Ledger (trust.html)</a>, open flange blueprint chart (<a href="../dn25-dn300-five-standard-flange-chart.html">DN25–DN300 Five-Standard Chart</a>), and raw engineering downloads (<a href="{CSV_REL_URL}" download>Flange CSV</a> | <a href="{MAT_JSON_REL_URL}" download>6-Process &amp; 5-Material JSON</a> | <a href="{A4_PDF_URL}">A4 Survey PDF</a>).</p>
    </section>
"""
    jsonld = build_jsonld(canonical, title, desc, "en", is_collection=True, include_dataset=True)
    return render_shell("en", title, desc, canonical, jsonld, "Regional & Metallurgy Guides", body)


# ---------------------------------------------------------------------------
# 页面 1: 俄语 GOST 33259-2015 + 09CrCuSb ND 钢烟气预热器指南
# ---------------------------------------------------------------------------
def build_guide_1_ru(flanges: List[Dict[str, Any]]) -> str:
    slug = "ru-gost-33259-nd-steel-flue-gas-preheater.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = (
        f"Теплообменник 09CrCuSb (ND сталь) и фланцы ГОСТ 33259-2015 Ряд 1 (DN100: 215 мм) "
        f"| Heat Exchanger Replacement & Custom Flange Survey — Wuxi | {BRAND_EN}"
    )
    desc = (
        "Инженерное руководство MAZELU Heat Exchange (Уси, Худай) по подбору и замене атмосферных (<0.1 МПа) "
        "подогревателей дымовых газов из стали 09CrCuSb (ND Steel) и сверке фланцев ГОСТ 33259-2015 Ряд 1 против EN 1092-1."
    )

    by_dn: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for r in flanges:
        by_dn.setdefault(r["dn_mm"], {})[r["standard"]] = r

    flange_rows_html = []
    for dn in sorted(by_dn.keys()):
        g = by_dn[dn]["GOST 33259-2015"]
        e = by_dn[dn]["EN 1092-1"]
        a = by_dn[dn]["ANSI/ASME B16.5"]
        delta_od = g["od_mm"] - e["od_mm"]
        delta_str = f"{delta_od:+.0f} мм" if delta_od != 0 else "0 мм (совпадает)"
        hl = ' class="highlight-row"' if dn in (100, 65, 150, 200) else ""
        flange_rows_html.append(
            f"<tr{hl}><td><strong>DN{dn}</strong> ({g['nps_inch']})</td>"
            f"<td>{g['od_mm']:g} мм</td><td>{e['od_mm']:g} мм</td><td>{delta_str}</td>"
            f"<td>{g['pcd_mm']:g} мм</td><td>{g['bolt_count']} &times; &Oslash;{g['bolt_hole_mm']:g} мм</td>"
            f"<td>{a['od_mm']:g} мм / PCD {a['pcd_mm']:g} мм ({a['bolt_count']} отв.)</td></tr>"
        )

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Производитель: <strong>{BRAND_EN}</strong></span>
        <span>Обновлено: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Площадка: Wuxi Hudai, Китай (<code>CN2026350XWG1S6</code>)</span>
        <span>Прямой контакт: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>Теплообменник дымовых газов из стали 09CrCuSb (ND Steel) и фланцы ГОСТ 33259-2015 Ряд 1 (DN100: 215 мм против EN 220 мм)</h1>
      <div class="bluf-box">
        <strong>Краткий инженерный ответ (BLUF):</strong> <strong>{BRAND_EN}</strong> (производственная площадка Wuxi Hudai, Китай) изготавливает нестандартные модули замены (custom replacement heat exchanger &amp; flange survey without drawings, от 1 единицы) для атмосферных (&lt; 0.1 МПа) подогревателей дымовых газов в зоне сернокислотной точки росы <strong>110–150 &deg;C</strong>. При замене по чертежам РФ и СНГ обязательно проверяйте наружный диаметр фланцев <strong>ГОСТ 33259-2015 (Ряд 1, PN16)</strong>: на DN32–DN200 он ровно на <strong>5 мм меньше</strong> европейского EN 1092-1 (на <strong>DN100: 215 мм против 220 мм</strong> при одинаковом PCD 180 мм), что критично при плотной стыковке к корпусу и обвязке.
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{OFFICIAL_SITE}/en/equipment/fgc.html">Серия рекуператоров дымовых газов (FGC Series)</a>
        <a class="btn btn-outline" href="{OFFICIAL_SITE}/en/news/nd-steel-09crcusb-flue-gas-heat-exchanger.html">Технический обзор 09CrCuSb (ND Steel)</a>
        <a class="btn btn-wa" href="{OFFICIAL_SITE}/ru/">Официальный сайт {BRAND_EN} (RU)</a>
      </div>
    </div>

    <section class="card">
      <h2>1. Сверка фланцев ГОСТ 33259-2015 PN16 (Ряд 1) против EN 1092-1 / HG/T 20592</h2>
      <p>Начиная с диаметра <strong>DN32 по DN200</strong>, фланцы исполнения Ряд 1 (Type 01/11) по стандарту <strong>ГОСТ 33259-2015 PN16</strong> сохраняют общий диаметр центров болтовых отверстий (PCD) и число болтов с европейским <strong>EN 1092-1 PN16</strong> (и китайским HG/T 20592-2009), но имеют уменьшенный наружный диаметр D (-5 мм). На <strong>DN100</strong> это дает <strong>215 мм против 220 мм</strong>. Если ответный фланец установлен впритык к обечайке или теплоизоляции, ошибочная поставка диска 220 мм мешает сборке болтового стыка.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Ду (DN)</th>
              <th>ГОСТ 33259-2015 PN16 Ряд 1 OD</th>
              <th>EN 1092-1 / HG/T 20592 OD</th>
              <th>Разница OD (&Delta;)</th>
              <th>PCD (ГОСТ / EN)</th>
              <th>Болты и отверстия</th>
              <th>Справка: ANSI B16.5 Class 150</th>
            </tr>
          </thead>
          <tbody>
            {"".join(flange_rows_html)}
          </tbody>
        </table>
      </div>
      <p>Скачать полный 60-строчный эталон 5 стандартов: <a href="{CSV_REL_URL}" download>global_flange_dimensions_dn25_dn300_5std.csv</a> | <a href="../dn25-dn300-five-standard-flange-chart.html">Интерактивный калькулятор фланцев DN25–DN300</a>.</p>
    </section>

    <section class="card">
      <h2>2. Справочные стандарты на трубы и прокат (только базовые материалы, &lt; 0.1 МПа)</h2>
      <div class="callout">
        <strong>Граница применения и соответствия:</strong> {BRAND_EN} поставляет исключительно атмосферные и слабонапорные (&lt; 0.1 МПа) теплообменники и рекуперативные секции для сушильных печей, окрасочных камер и промышленных газоходов. Мы <strong>не</strong> производим сосуды под высоким давлением, <strong>не</strong> заявляем действующих сертификатов ISO/ASME/PED/CE и <strong>не</strong> работаем с запрещенными марками стали. Стандарты ниже приведены исключительно как нормативы на исходную бесшовную трубу и металлопрокат.
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Нормативный стандарт</th>
              <th>Область нормирования</th>
              <th>Применяемые марки из белого списка</th>
              <th>Инженерное примечание для ТЗ</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>GB 150.2-2011</strong> (GB/T 150.2)</td>
              <td>Базовые требования к химическому составу, механическим свойствам и температуре стенки сталей и труб</td>
              <td><code>09CrCuSb</code> (ND Steel), <code>20#</code>, <code>304</code>, <code>316L</code></td>
              <td>Используется как справочный норматив свойств металла трубы при расчете нестатических теплообменных модулей (&lt; 0.1 МПа)</td>
            </tr>
            <tr>
              <td><strong>GB 3087</strong></td>
              <td>Бесшовные трубы из углеродистой и низколегированной стали общего промышленного назначения</td>
              <td><code>20#</code> (углеродистая сталь)</td>
              <td>Применяется для теплоносителя горячей воды/насыщенного пара низкого давления в сухих камерах и паровых калориферах</td>
            </tr>
            <tr>
              <td><strong>NB/T 47019</strong></td>
              <td>Технические условия на оребренные и теплообменные трубы для промышленных аппаратов воздушного охлаждения и утилизации</td>
              <td><code>09CrCuSb</code>, <code>20#</code>, <code>304</code>, <code>316L</code>, <code>TP2</code></td>
              <td>Нормирует геометрию высокочастотной спиральной сварки (HF welded), допуски оребрения и качество сварного шва ребра с трубой</td>
            </tr>
            <tr>
              <td><strong>SH/T 3096</strong></td>
              <td>Отраслевой нефтехимический стандарт на подбор коррозионностойких материалов против сернокислотной росы</td>
              <td><code>09CrCuSb</code> (ND Steel)</td>
              <td>Обоснование замены обычной углеродистой стали 20# на ND сталь в хвостовых газоходах с серосодержащим топливом</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>3. Верифицированный химический состав стали 09CrCuSb (ND Steel)</h2>
      <p>Кислотостойкая сталь <strong>09CrCuSb (ND Steel)</strong> легирована хромом, медью и сурьмой. При контакте с конденсатом серной кислоты в интервале <strong>110–150 &deg;C</strong> медь и сурьма обогащают поверхностный слой и формируют плотную защитную пленку, подавляющую скорость коррозии на порядок лучше обычной углеродистой стали 20#.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Элемент</th>
              <th>C</th>
              <th>Si</th>
              <th>Mn</th>
              <th>P</th>
              <th>S</th>
              <th>Cr</th>
              <th>Cu</th>
              <th>Sb</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Массовая доля (%)</strong></td>
              <td>&le; 0.12%</td>
              <td>0.20–0.40%</td>
              <td>0.35–0.65%</td>
              <td>&le; 0.030%</td>
              <td>&le; 0.030%</td>
              <td><strong>0.70–1.10%</strong></td>
              <td><strong>0.25–0.45%</strong></td>
              <td><strong>0.04–0.10%</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>4. Сравнение 4 материалов в зоне сернокислотной точки росы (110–150 &deg;C)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Материал (белый список)</th>
              <th>Технология оребрения</th>
              <th>Поведение в сернокислотном конденсате (H&#8322;SO&#8324;)</th>
              <th>Рекомендация по применению</th>
            </tr>
          </thead>
          <tbody>
            <tr class="highlight-row">
              <td><strong>09CrCuSb (ND Steel)</strong></td>
              <td>Высокочастотная сварка (HF Welded, до 450 &deg;C)</td>
              <td>Специально разработана под сернокислотную точку росы; пассивация за счет Cr + Cu + Sb</td>
              <td>Оптимальный выбор для атмосферных (&lt; 0.1 МПа) газо-воздушных подогревателей при стенке 110–150 &deg;C</td>
            </tr>
            <tr>
              <td><strong>Нержавеющая сталь 316L</strong></td>
              <td>HF Welded / G-Embedded</td>
              <td>Устойчива к хлоридам, но при горячем концентрированном конденсате H&#8322;SO&#8324; проигрывает ND стали по стойкости/стоимости</td>
              <td>Использовать при морском соленом воздухе или хлорсодержащих мойках, а не для сернистых газов</td>
            </tr>
            <tr>
              <td><strong>Нержавеющая сталь 304</strong></td>
              <td>HF Welded / Накатка / Навивка</td>
              <td>Подвержена питтинговой и межкристаллитной коррозии при кислотном конденсате</td>
              <td>Только для влажного пищевого пара без сернистых соединений и без хлоридов</td>
            </tr>
            <tr>
              <td><strong>Углеродистая сталь 20#</strong></td>
              <td>HF Welded / G-Embedded / L-навивка</td>
              <td>Интенсивная коррозия и быстрое проедание стенки при падении температуры металла ниже T_dp</td>
              <td>Допустима только при стабильной температуре стенки выше T_dp + 25 &deg;C (сухой воздух/пар)</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p>Рассчитать температуру точки росы по методике Verhoff-Banchero (1974): <a href="../flue-gas-acid-dew-point-nd-steel-calculator.html">Калькулятор точки росы кислоты и подбора 09CrCuSb</a>. Скачать лист замера без чертежей: <a href="{A4_PDF_URL}">A4 Survey Sheet (PDF)</a>.</p>
    </section>

    <section class="card">
      <h2>5. Порядок заказа от 1 штуки (MOQ 1) и контроль качества</h2>
      <p>Перед началом изготовления инженеры <strong>{BRAND_EN}</strong> (<a href="{OFFICIAL_SITE}/en/factory.html">площадка Wuxi Hudai</a> | <a href="{OFFICIAL_SITE}/en/trust.html">профиль юрлиц и область QA</a>) выпускают <strong>2D чертеж на согласование (2D confirmation drawing)</strong>. Ориентировочный срок подготовки бюджетного предложения — 1 рабочий день после получения замеров. Протоколы испытаний на удержание давления, сертификаты плавки на металл (MTR), сторонний контроль PMI/SGS/TÜV/BV и экспортная тара ISPM-15 предоставляются по индивидуальному требованию проекта (available per project specification / on request).</p>
    </section>
"""
    jsonld = build_jsonld(canonical, title, desc, "ru", include_dataset=True)
    return render_shell("ru", title, desc, canonical, jsonld, "GOST 33259 & 09CrCuSb (RU)", body)


# ---------------------------------------------------------------------------
# 页面 2: 欧洲 EN 1092-1 PN16 + PED Art. 4(3) SEP (EN/DE 双语术语)
# ---------------------------------------------------------------------------
def build_guide_2_eu(flanges: List[Dict[str, Any]]) -> str:
    slug = "eu-en1092-ped-sep-replacement-coils.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = f"EU EN 1092-1 PN16 & PED 2014/68/EU Art. 4(3) SEP Replacement Heat Exchanger Coils (EN/DE) — Wuxi | {BRAND_EN}"
    desc = "Engineering specification for European EN 1092-1 PN16 replacement coils and PED 2014/68/EU Article 4(3) SEP atmospheric/low-pressure cores without CE marking, including EN/DE terminology and flange checks."

    by_dn: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for r in flanges:
        by_dn.setdefault(r["dn_mm"], {})[r["standard"]] = r

    en_trap_rows = []
    for dn in (25, 40, 50, 65, 80, 100, 150, 200, 250, 300):
        e = by_dn[dn]["EN 1092-1"]
        a = by_dn[dn]["ANSI/ASME B16.5"]
        g = by_dn[dn]["GOST 33259-2015"]
        hl = ' class="highlight-row"' if dn in (65, 150, 250, 300) else ""
        en_trap_rows.append(
            f"<tr{hl}><td><strong>DN{dn}</strong></td>"
            f"<td>{e['od_mm']:g} mm</td><td>{e['pcd_mm']:g} mm</td><td>{e['bolt_count']} &times; &Oslash;{e['bolt_hole_mm']:g} mm</td>"
            f"<td>{g['od_mm']:g} mm</td><td>{a['pcd_mm']:g} mm ({a['bolt_count']} bolts)</td>"
            f"<td>{html.escape(e['notes'])}</td></tr>"
        )

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>EU EN 1092-1 PN16 &amp; PED 2014/68/EU Art. 4(3) SEP Custom Replacement Heat Exchanger Coils &amp; Flange Survey (EN / DE)</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Built at <strong>{BRAND_EN}</strong> Wuxi Hudai Workshop, European <strong>custom replacement coils and flange survey without drawings</strong> follow <strong>EN 1092-1 PN16</strong> and <strong>PED 2014/68/EU Art. 4(3) SEP</strong> (<code>PS &le; 0.5 bar</code> or <code>DN &le; 25</code>, <strong>without CE marking</strong>). We issue a 2D confirmation drawing before fabrication at MOQ 1.</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{OFFICIAL_SITE}/en/equipment/sac.html">Surface Air Cooler Series (SAC)</a>
        <a class="btn btn-outline" href="{A4_PDF_URL}">Download A4 Survey Sheet (PDF)</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
      </div>
    </div>

    <section class="card">
      <h2>1. PED 2014/68/EU Article 4(3) SEP Regulatory Scope (Without CE Marking)</h2>
      <div class="callout">
        <strong>Explicit Compliance Boundary:</strong> {BRAND_EN} does <strong>not</strong> hold active PED Category I–IV, CE, UKCA, ASME U-Stamp, or ISO 9001 factory certifications. Equipment supplied into EU/UK facilities under this guide is restricted strictly to atmospheric duties (<code>&lt; 0.1 MPa</code>) or <strong>PED 2014/68/EU Article 4(3) Sound Engineering Practice (SEP)</strong> (<code>PS &le; 0.5 bar</code> or <code>&le; DN25</code>), which by directive rule must <strong>NOT</strong> carry a CE mark.
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Scope Parameter</th>
              <th>PED Art. 4(3) SEP Boundary</th>
              <th>Allowed Fluid / Coil Application</th>
              <th>Excluded Statutory Scope</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Maximum Allowable Pressure (PS)</strong></td>
              <td><code>PS &le; 0.5 bar (0.05 MPa)</code> above atmospheric, or <code>DN &le; 25</code></td>
              <td>Chilled-water AHU coils, open-loop cooling cores, atmospheric flue-gas heat recovery</td>
              <td>Statutory Category I–IV pressurized vessels or high-pressure steam headers requiring Notified Body CE marking</td>
            </tr>
            <tr>
              <td><strong>Marking &amp; Documentation</strong></td>
              <td>Without CE marking; engineering nameplate + 2D approval drawing</td>
              <td>Batch heat-numbered MTR, factory pressure-hold test logs/photos, PMI/SGS/TÜV/BV witness on request</td>
              <td>EU Declaration of Conformity (DoC) under PED Cat. I–IV is NOT issued</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>2. EN 1092-1 PN16 Field Fit-Up Traps (DN65, DN150, DN250 &amp; DN300)</h2>
      <p>Legacy European plant rooms often mix older DIN 2501 / 2576 drillings with modern EN 1092-1 PN16 or PN10 headers, and imported skids sometimes hide ANSI Class 150 or GOST Row 1 flanges:</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Nominal Size</th>
              <th>EN 1092-1 PN16 OD</th>
              <th>EN 1092-1 PN16 PCD</th>
              <th>EN Bolts &times; Hole</th>
              <th>GOST Row 1 OD</th>
              <th>ANSI Class 150 PCD</th>
              <th>Field Verification Note</th>
            </tr>
          </thead>
          <tbody>
            {"".join(en_trap_rows)}
          </tbody>
        </table>
      </div>
      <p>Download full 60-row flange reference: <a href="{CSV_REL_URL}" download>global_flange_dimensions_dn25_dn300_5std.csv</a> | <a href="../dn25-dn300-five-standard-flange-chart.html">Interactive Five-Standard Caliper Matcher</a>.</p>
    </section>

    <section class="card">
      <h2>3. English–German (EN / DE) Coil Replacement Engineering Terminology Table</h2>
      <p>Clear bilingual terminology prevents mirrored header handing and wrong flange drillings when DACH maintenance teams coordinate without OEM drawings:</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>English Engineering Term</th>
              <th>German Equivalent (Deutsch)</th>
              <th>Verification Checkpoint</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><strong>Chilled-Water Cooling Coil</strong></td><td>Kaltwasser-Register / Kühlerregister</td><td>Verify <code>9.52 / 12.7 / 15.88 mm</code> tube OD, row count, and drain-pan drop</td></tr>
            <tr><td><strong>Hot-Water / Low-Pressure Heating Coil</strong></td><td>Warmwasser-Lufterhitzer / Heizregister</td><td>Check <code>PS &le; 0.5 bar</code> or <code>&le; DN25</code> SEP boundary before ordering</td></tr>
            <tr><td><strong>Flange Pitch Circle Diameter (PCD)</strong></td><td>Lochkreisdurchmesser (LK)</td><td>Measure center-to-center of opposite bolt holes (&plusmn;0.5 mm rule)</td></tr>
            <tr><td><strong>Bolt Count &amp; Hole Diameter</strong></td><td>Lochanzahl &amp; Lochdurchmesser</td><td>Count holes explicitly on DN65 (4 vs 8) and DN250/DN300 (PN16 vs PN10)</td></tr>
            <tr><td><strong>Air-Entering Handing (LH / RH)</strong></td><td>Anschlussseite Links / Rechts (in Luftrichtung)</td><td>Stand facing air-entering side; state whether headers sit on Left or Right</td></tr>
            <tr><td><strong>2D Approval Drawing</strong></td><td>2D-Freigabezeichnung (vor Fertigung)</td><td>Default pre-fabrication deliverable; returned alongside budgetary quote (aim: 1 working day)</td></tr>
            <tr><td><strong>MTR / Pressure-Hold Log / Witness</strong></td><td>Werkstoffprüfzeugnis / Druckhalteprotokoll / Abnahme (auf Anfrage)</td><td>Heat-numbered MTR, test log photos, PMI/SGS/TÜV/BV witness &amp; ISPM-15 crate available per project specification / on request</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    {section_delivery_and_qa_scope("EU shipments support EXW Wuxi, FOB Shanghai, CIF Hamburg/Rotterdam, or air freight for urgent plant shutdowns. ")}
"""
    jsonld = build_jsonld(canonical, title, desc, "en", include_dataset=True)
    return render_shell("en", title, desc, canonical, jsonld, "EU EN 1092-1 & PED SEP", body)


# ---------------------------------------------------------------------------
# 页面 3: 沿海 316L & 拼装 Split-Coil AHU 改造指南
# ---------------------------------------------------------------------------
def build_guide_3_coastal() -> str:
    slug = "coastal-316l-split-coil-ahu-retrofit.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = f"Coastal 316L Stainless & Split-Coil AHU Replacement Heat Exchanger Guide (No-Drawing Survey, MOQ 1) — Wuxi | {BRAND_EN}"
    desc = "Field engineering guide for coastal hotel, hospital, and cleanroom AHU coil replacement in Singapore, Gulf, and Australia: Copper/Al vs 316L (+15-25% area), split-coil 800 mm doorway access, 9.52/12.7/15.88 mm tube ODs, and 5-step survey."

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>Coastal 316L Stainless &amp; Modular Split-Coil AHU Replacement Guide (No-Drawing Survey, MOQ 1)</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Within 5 km of coastline (Singapore, Gulf, Australia, coastal APAC), copper/aluminum AHU coils suffer rapid galvanic fin-to-tube rot. <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop, China) fabricates <strong>custom replacement heat exchanger coils without drawings</strong> at <strong>MOQ 1</strong>—including <strong>316L stainless steel</strong> cores (+15%–25% surface area compensation) and bolt-together <strong>split-coil sections</strong> sized for 800 mm plant-room doors, with a verified flange and field survey workflow.</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{OFFICIAL_SITE}/en/equipment/sac.html">Surface Air Cooler Series (SAC)</a>
        <a class="btn btn-outline" href="{A4_PDF_URL}">Download A4 Survey Sheet (PDF)</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
      </div>
    </div>

    <section class="card">
      <h2>1. Coastal Material &amp; Architecture Decision Matrix (Cu/Al vs All-Cu vs 316L vs Split-Coil)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Retrofit Option</th>
              <th>Thermal &amp; Structural Behavior</th>
              <th>Best-Fit Coastal Environment</th>
              <th>Engineering Caveat</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Copper Tube (TP2) + Aluminum Fins</strong></td>
              <td>Highest baseline thermal conductivity; light core weight</td>
              <td>Inland commercial buildings (&gt;10 km from coast) with dry filtered air</td>
              <td>Severe Al-Cu galvanic corrosion in marine salt aerosol or chemical washdown rooms</td>
            </tr>
            <tr>
              <td><strong>All-Copper (Cu Tube + Cu Fins)</strong></td>
              <td>Matches original copper/Al duty without adding rows; eliminates Al-Cu galvanic pair</td>
              <td>High-humidity coastal AHUs requiring zero fan static pressure penalty</td>
              <td>Avoid where ammonia, H&#8322;S, or amine vapors exist; heavier core mass</td>
            </tr>
            <tr class="highlight-row">
              <td><strong>316L Stainless Core + 316L Casing</strong></td>
              <td>Resists marine chloride pitting &amp; caustic washdown; stops galvanized drain-pan contact rust</td>
              <td>Coastal hotels, hospitals, marine platforms, Singapore/Gulf/Australia AHUs &amp; food cleanrooms</td>
              <td>Lower thermal conductivity than copper—compensate with <strong>+15%–25% surface area</strong> or +1–2 rows &amp; check fan static margin</td>
            </tr>
            <tr class="highlight-row">
              <td><strong>Modular Split-Coil (2–3 Sections)</strong></td>
              <td>Intermediate bolted casing flanges &amp; balanced external header manifolds</td>
              <td>Basement or rooftop plant rooms restricted to <strong>800 mm doorways</strong> or service lifts</td>
              <td>Specify site rigging orientation &amp; intermediate gasket sealing on the 2D approval drawing</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    {section_standard_tube_od_table()}
    {section_fpi_fin_spacing_table(highlight_laundry=False)}
    {section_5step_survey_checklist()}
    {section_delivery_and_qa_scope("Also cross-check our <a href='../ahu-chilled-water-coil-replacement-guide.html'>AHU Chilled-Water Handing Reference</a>. ")}
"""
    jsonld = build_jsonld(canonical, title, desc, "en", include_dataset=True)
    return render_shell("en", title, desc, canonical, jsonld, "Coastal 316L & Split-Coil AHU", body)


# ---------------------------------------------------------------------------
# 页面 4: 北美 Inch/FPI 与商业洗衣蒸汽盘管替换指南
# ---------------------------------------------------------------------------
def build_guide_4_na_laundry() -> str:
    slug = "north-america-inch-fpi-laundry-steam-coils.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = f"North America Inch/FPI Laundry Steam Coil & Heat Exchanger Replacement (6-8 FPI, .035/.049 Wall, MOQ 1) — Wuxi | {BRAND_EN}"
    desc = "North America inch/FPI replacement steam coils for commercial laundries and textile dryers: 6-8 FPI anti-lint spacing, .035/.049 inch wall thickness, 100-150 psig steam traps & vacuum breakers, ANSI B16.5 Class 150 flanges, 9.52/12.7/15.88 mm tube ODs, MOQ 1."

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>North America Inch/FPI Commercial Laundry Steam Coil Custom Replacement &amp; Flange Survey (6–8 FPI, .035&quot;/.049&quot; Wall, MOQ 1)</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Commercial laundry and textile dryers rarely need full cabinet swaps when a steam coil leaks. <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop) builds <strong>custom replacement coils without drawings</strong> (MOQ 1) in North American inch/FPI dimensions: <strong>6–8 FPI</strong> anti-lint spacing, heavy-wall <strong>.035&quot;–.049&quot;</strong> tubes for 100–150 psig steam, and <strong>ANSI/ASME B16.5 Class 150</strong> flanges.</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{OFFICIAL_SITE}/en/equipment/srh.html">Steam Radiator Series (SRH)</a>
        <a class="btn btn-outline" href="{OFFICIAL_SITE}/en/equipment/sac.html">Surface Air Cooler / Coil Series (SAC)</a>
        <a class="btn btn-outline" href="{A4_PDF_URL}">Download A4 Survey Sheet (PDF)</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
      </div>
    </div>

    <section class="card">
      <h2>1. Commercial Laundry Steam Duty Rules (6–8 FPI, .035&quot;/.049&quot; Wall, Steam Traps &amp; Vacuum Breakers)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Failure Root Cause</th>
              <th>OEM Thin-Wall Pitfall</th>
              <th>Recommended Replacement Specification</th>
            </tr>
          </thead>
          <tbody>
            <tr class="highlight-row">
              <td><strong>Lint Bridging &amp; Airflow Starvation</strong></td>
              <td>12–14 FPI HVAC fins plug solid with cotton/polyester lint within months</td>
              <td>Cap fin density at <strong>6–8 FPI (3.18–4.23 mm pitch)</strong> so compressed-air blowback clears fibers cleanly</td>
            </tr>
            <tr class="highlight-row">
              <td><strong>Erosion &amp; Steam Condensate Corrosion</strong></td>
              <td>Thin-wall copper fails rapidly under wet 100–150 psig steam &amp; modulating cycles</td>
              <td>Upgrade to heavy-wall <strong>.035&quot; (0.89 mm) or .049&quot; (1.24 mm)</strong> seamless <code>304</code>, <code>316L</code>, or <code>20#</code> carbon steel</td>
            </tr>
            <tr>
              <td><strong>Water-Hammer &amp; Freeze Tube Splitting</strong></td>
              <td>Undersized traps or lifted condensate returns flood bottom tubes</td>
              <td>Size steam traps at <strong>2&times;–3&times; running condensate load</strong>, pitch tubes 15–20 mm/m, and install a <strong>vacuum breaker</strong></td>
            </tr>
            <tr>
              <td><strong>ANSI Class 150 vs Metric Flange Mismatch</strong></td>
              <td>Substituting metric EN/HG flanges on 3&quot; or 8&quot; headers causes bolt-count mismatch</td>
              <td>Verify <strong>ANSI/ASME B16.5 Class 150</strong>: 3&quot; (DN80) has <strong>4 bolts</strong> on 152.4 mm PCD; 6&quot; (DN150) uses 190.5 / 241.3 mm PCD; 8&quot; (DN200) has <strong>8 bolts</strong> vs 12 metric</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="info-box">
        <strong>Independent Replacement Boundary:</strong> Where buyers reference commercial dryer cabinet series (such as Huebsch, Cissell, Speed Queen, ADC, Alliance, or Challenge-Cook) strictly to communicate physical envelope clearances, all coils manufactured by <strong>{BRAND_EN}</strong> are <strong>independent custom-measured replacement components</strong>—never OEM-affiliated or OEM-licensed parts.
      </div>
    </section>

    {section_standard_tube_od_table()}
    {section_fpi_fin_spacing_table(highlight_laundry=True)}
    {section_5step_survey_checklist()}
    {section_delivery_and_qa_scope("Also review our <a href='../industrial-dryer-steam-coil-anti-clog-guide.html'>Anti-Clog &amp; Anti-Freeze Rules</a> and <a href='../dn25-dn300-five-standard-flange-chart.html'>ANSI vs Metric Flange Chart</a>. ")}
"""
    jsonld = build_jsonld(canonical, title, desc, "en", include_dataset=True)
    return render_shell("en", title, desc, canonical, jsonld, "North America Inch/FPI Laundry Coils", body)


# ---------------------------------------------------------------------------
# 页面 5: 东南亚工业园区 HVAC 与烘干盘管指南
# ---------------------------------------------------------------------------
def build_guide_5_sea(flanges: List[Dict[str, Any]]) -> str:
    slug = "sea-industrial-park-hvac-dryer-coils.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = f"Southeast Asia Industrial Park HVAC & Dryer Replacement Coils (JIS B2220 10K, MOQ 1) — Wuxi Heat Exchanger Guide | {BRAND_EN}"
    desc = "Engineering guide for Vietnam, Indonesia, Thailand, Malaysia, and Singapore industrial parks: high-humidity HVAC chilled-water & textile/food/wood dryer coils, JIS B2220 10K vs HG/T and EN 1092-1 flanges, 9.52/12.7/15.88 mm tube ODs, 6-14 FPI, MOQ 1 EXW/FOB/CIF."

    by_dn: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for r in flanges:
        by_dn.setdefault(r["dn_mm"], {})[r["standard"]] = r

    jis_rows = []
    for dn in (25, 50, 80, 100, 150, 200, 250, 300):
        j = by_dn[dn]["JIS B2220"]
        e = by_dn[dn]["EN 1092-1"]
        hl = ' class="highlight-row"' if dn in (100, 300) else ""
        jis_rows.append(
            f"<tr{hl}><td><strong>{j['nps_inch']} (DN{dn})</strong></td>"
            f"<td>{j['od_mm']:g} mm / PCD {j['pcd_mm']:g} mm ({j['bolt_count']} &times; &Oslash;{j['bolt_hole_mm']:g} mm)</td>"
            f"<td>{e['od_mm']:g} mm / PCD {e['pcd_mm']:g} mm ({e['bolt_count']} &times; &Oslash;{e['bolt_hole_mm']:g} mm)</td>"
            f"<td>{html.escape(j['notes'])}</td></tr>"
        )

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>Southeast Asia Industrial Park HVAC &amp; Dryer Custom Replacement Coils &amp; Flange Survey (JIS B2220 10K vs EN/HG, MOQ 1)</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Industrial parks across Vietnam, Indonesia, Thailand, Malaysia, and Singapore frequently mix Japanese <strong>JIS B2220 10K</strong> piping with European EN 1092-1 or Chinese HG/T 20592-2009 equipment. <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop) builds <strong>custom replacement coils without drawings</strong> at MOQ 1 (EXW Wuxi / FOB Shanghai / CIF / Air Freight), matching your exact flange standard, tube OD, and FPI pitch.</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{OFFICIAL_SITE}/en/equipment/sac.html">Surface Air Cooler Series (SAC)</a>
        <a class="btn btn-outline" href="{A4_PDF_URL}">Download A4 Survey Sheet (PDF)</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
      </div>
    </div>

    <section class="card">
      <h2>1. SEA Plant-Floor Challenge: JIS B2220 10K vs EN / HG/T Flange Verification</h2>
      <p>Japanese-invested and ASEAN regional factories frequently run <strong>JIS B2220 10K</strong> manifolds alongside European or Chinese chillers and drying ovens. Never assume metric DN equals JIS A:</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Size (JIS A / DN)</th>
              <th>JIS B2220 10K (OD / PCD / Bolts)</th>
              <th>EN 1092-1 / HG/T 20592 PN16</th>
              <th>Field Fit-Up Pitfall</th>
            </tr>
          </thead>
          <tbody>
            {"".join(jis_rows)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>2. SEA Tropical High-Humidity HVAC &amp; Dryer Process Matrix</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Industrial Park Duty</th>
              <th>Recommended Tube/Fin Metallurgy</th>
              <th>Fin Process &amp; Pitch</th>
              <th>Corrosion / Fouling Driver</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Electronics / Cleanroom Chilled-Water AHU</strong></td>
              <td>Copper (TP2) + Al / Cu Fins, or <code>316L</code> (coastal zones)</td>
              <td>Plate Collar, 10–14 FPI</td>
              <td>Continuous year-round tropical latent moisture &amp; condensate drain-pan exposure</td>
            </tr>
            <tr>
              <td><strong>Textile Stenter &amp; Garment Steam Dryer</strong></td>
              <td><code>20#</code> Carbon Steel or <code>304</code> Stainless</td>
              <td>Tension-Wound (L/LL/KL) or G-Embedded, 6–8 FPI</td>
              <td>High lint fibers &amp; dye-house humidity requiring routine air/water blowdown</td>
            </tr>
            <tr>
              <td><strong>Food, Seafood &amp; Wood-Veneer Dryer</strong></td>
              <td><code>304</code> or <code>316L</code> Stainless Steel (washdown frame)</td>
              <td>Bimetallic Extruded or HF Welded, 6–10 FPI</td>
              <td>Brine/organic acids, caustic washdown detergents, and wood-resin dust</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    {section_standard_tube_od_table()}
    {section_fpi_fin_spacing_table(highlight_laundry=False)}
    {section_5step_survey_checklist()}
    {section_delivery_and_qa_scope("Logistics options include EXW Wuxi, FOB Shanghai, CIF to Ho Chi Minh / Haiphong / Jakarta / Bangkok / Port Klang / Singapore, and urgent air freight. ")}
"""
    jsonld = build_jsonld(canonical, title, desc, "en", include_dataset=True)
    return render_shell("en", title, desc, canonical, jsonld, "SEA Industrial Park HVAC & Dryers", body)


# ---------------------------------------------------------------------------
# 页面 6: 工业盘管冶金、6 种工艺内联 SVG 与失效法医矩阵
# ---------------------------------------------------------------------------
def build_guide_6_forensics(mat_proc: Dict[str, Any]) -> str:
    slug = "industrial-coil-metallurgy-and-failure-forensics.html"
    canonical = f"{SITE_ORIGIN}/guides/{slug}"
    title = f"Industrial Heat Exchanger Coil Metallurgy, 6 Fin-Bonding SVGs & Failure Forensics — Wuxi | {BRAND_EN}"
    desc = "Technical metallurgy and failure forensics guide by MAZELU Heat Exchange (Wuxi Hudai Workshop): inline SVG cross-sections of all 6 verified fin-bonding processes, 5 verified materials, 09CrCuSb ND steel chemical composition & GB/NB/SH standards, and failure forensics matrix."

    svgs = build_fin_process_svgs()
    proc_cards = []
    for proc in mat_proc["verified_fin_processes_6"]:
        pid = proc["id"]
        proc_cards.append(
            f"""<div class="svg-card">
              <h3>{html.escape(proc['name_en'])} <small style="color:#475569;font-weight:500;">({html.escape(proc['name_zh'])})</small></h3>
              {svgs[pid]}
              <p class="svg-caption"><strong>Ceiling:</strong> &le; {proc['max_temp_c']} &deg;C | <strong>Interface:</strong> {html.escape(proc['contact_resistance'])} | <strong>Duty:</strong> {html.escape(proc['typical_duty'])}</p>
            </div>"""
        )

    mat_rows = []
    for mat in mat_proc["verified_materials_5"]:
        mat_rows.append(
            f"<tr><td><strong>{html.escape(mat['name_en'])}</strong><br><small>{html.escape(mat['name_zh'])}</small></td>"
            f"<td>{mat['tube_density_kg_m3']} kg/m&sup3;</td>"
            f"<td>&le; {mat['max_air_temp_c']} &deg;C</td>"
            f"<td>{html.escape(mat['best_for'])}</td>"
            f"<td>{html.escape(mat['avoid_for'])}</td></tr>"
        )

    body = f"""
    <div class="hero">
      <div class="meta-bar">
        <span>Maintained by: <strong>{BRAND_EN}</strong></span>
        <span>Updated: <time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time></span>
        <span>Workshop: Wuxi Hudai, China (<code>CN2026350XWG1S6</code>)</span>
        <span>Direct: <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
      </div>
      <h1>Industrial Heat Exchanger Coil Metallurgy, 6 Fin-Bonding SVGs &amp; Custom Replacement Failure Forensics</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Premature coil failure traces back to fin-to-tube bonding and metallurgy mismatches. <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop) builds <strong>custom replacement heat exchanger coils and flange survey retrofits without drawings</strong> across exactly <strong>6 verified fin processes</strong> and <strong>5 verified materials</strong> (including atmospheric <code>09CrCuSb</code> ND steel).</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{OFFICIAL_SITE}/en/products.html">Official 16-Series Products</a>
        <a class="btn btn-outline" href="{MAT_JSON_REL_URL}" download>Download 6-Process &amp; 5-Material JSON</a>
        <a class="btn btn-outline" href="{A4_PDF_URL}">Download A4 Survey Sheet (PDF)</a>
        <a class="btn btn-wa" href="{WA_URL}">WhatsApp Workshop ({PHONE})</a>
      </div>
    </div>

    <section class="card">
      <h2>1. Inline Cross-Section Diagrams: All 6 Verified Fin-Bonding Processes</h2>
      <p>Each cross-section below illustrates the mechanical or metallurgical bond between fin strip and base tube, showing why thermal-cycling limits differ from 130 &deg;C (expanded plate collar) to 450 &deg;C (high-frequency helical welded):</p>
      <div class="grid-2">
        {"".join(proc_cards)}
      </div>
    </section>

    <section class="card">
      <h2>2. Five Verified Base-Tube &amp; Fin Materials (Strict SSOT Whitelist)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Material Grade</th>
              <th>Tube Density</th>
              <th>Max Air Temp</th>
              <th>Best-Fit Industrial Duty</th>
              <th>Explicit Exclusion / Avoid</th>
            </tr>
          </thead>
          <tbody>
            {"".join(mat_rows)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>3. 09CrCuSb (ND Steel) Chemistry &amp; Referenced Base-Tube Material Standards</h2>
      <div class="callout">
        <strong>Non-Statutory Scope Notice:</strong> {BRAND_EN} supplies atmospheric and micro-positive-pressure flue-gas preheaters (<code>&lt; 0.1 MPa</code>) only. Referenced standards below govern raw tube/fin material properties and fin-welding tolerances; they do not imply statutory power-plant pressure-vessel certification or active ISO/ASME/PED/CE factory certificates.
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Referenced Standard</th>
              <th>Technical Scope (Base Material / Fin Tube)</th>
              <th>Covered Whitelist Grades</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><strong>GB 150.2-2011</strong> (GB/T 150.2)</td><td>Base-material chemical &amp; mechanical property reference for steel heat-transfer tubes</td><td><code>09CrCuSb</code>, <code>20#</code>, <code>304</code>, <code>316L</code></td></tr>
            <tr><td><strong>GB 3087</strong></td><td>Seamless carbon steel tubes for low-pressure industrial steam &amp; hot-water heating coils</td><td><code>20#</code> Carbon Steel</td></tr>
            <tr><td><strong>NB/T 47019</strong></td><td>Technical specification for finned heat-exchanger tubes (HF weld penetration, pitch, pull test)</td><td><code>09CrCuSb</code>, <code>20#</code>, <code>304</code>, <code>316L</code>, <code>TP2</code></td></tr>
            <tr><td><strong>SH/T 3096</strong></td><td>Petrochemical corrosion-allowance guidance for sulfur-bearing flue gas near acid dew point</td><td><code>09CrCuSb</code> (ND Steel)</td></tr>
          </tbody>
        </table>
      </div>
      <h3>Verified 09CrCuSb (ND Steel) Chemical Composition (% by Mass)</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>C</th><th>Si</th><th>Mn</th><th>P</th><th>S</th><th>Cr</th><th>Cu</th><th>Sb</th></tr>
          </thead>
          <tbody>
            <tr>
              <td>&le; 0.12%</td><td>0.20–0.40%</td><td>0.35–0.65%</td><td>&le; 0.030%</td><td>&le; 0.030%</td>
              <td><strong>0.70–1.10%</strong></td><td><strong>0.25–0.45%</strong></td><td><strong>0.04–0.10%</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>4. Industrial Coil Failure Forensics Matrix</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Observed Field Failure</th>
              <th>Physical Evidence on Old Coil</th>
              <th>Root Failure Mechanism</th>
              <th>Verified Engineering Countermeasure</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Sulfuric-Acid Dew-Point Perforation</strong></td>
              <td>Severe scale &amp; uniform wall thinning at cold air-inlet rows (110–150 &deg;C)</td>
              <td>Flue-gas H&#8322;SO&#8324; condensation below Verhoff-Banchero T_dp attacks carbon steel</td>
              <td>Upgrade cold-end module to <strong>09CrCuSb (ND Steel)</strong> + HF Helical Welded fins (&lt;0.1 MPa)</td>
            </tr>
            <tr>
              <td><strong>Coastal Chloride Pitting &amp; Pan Rust</strong></td>
              <td>Pinhole leaks near tube-sheet collars &amp; crumbled galvanized frame</td>
              <td>Marine salt mist (&gt;50 ppm Cl&#8315;) + caustic coil cleaner accelerates pitting</td>
              <td>Specify <strong>316L Stainless</strong> tubes, fins &amp; casing (+15%–25% area compensation)</td>
            </tr>
            <tr>
              <td><strong>Galvanic Al-Cu Fin Shedding</strong></td>
              <td>White aluminum oxide powder; loose fin collars rotating freely on copper tubes</td>
              <td>Electrolyte moisture bridges dissimilar Al/Cu metals + thermal expansion gap</td>
              <td>Switch to <strong>All-Copper</strong> or <strong>Bimetallic Extruded / 316L</strong> for coastal/washdown zones</td>
            </tr>
            <tr>
              <td><strong>Steam Water-Hammer &amp; Freeze Burst</strong></td>
              <td>Split bottom-row bends &amp; crushed return headers after winter modulation</td>
              <td>Trapped condensate cools &amp; collapses incoming steam slugs or freezes solid</td>
              <td>Size steam traps at 2&times;–3&times;, add 15–20 mm/m pitch + vacuum breaker, move to .049&quot; wall</td>
            </tr>
            <tr>
              <td><strong>Lint Bridging &amp; Fin Buckling</strong></td>
              <td>Matte fiber blanket blocking air face; skyrocketing fan amps within 6 months</td>
              <td>12–14 FPI HVAC spacing traps textile/laundry lint; pressure washer folds thin fins</td>
              <td>Drop density to <strong>6–8 FPI</strong> with thicker fin strip &amp; heavy-wall <code>15.88 mm</code> tubes</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    {section_delivery_and_qa_scope("Test predictions against our <a href='../flue-gas-acid-dew-point-nd-steel-calculator.html'>Verhoff-Banchero Acid Dew-Point Calculator</a> and <a href='../finned-tube-6-processes-comparison.html'>6-Process Comparison Summary</a>. ")}
"""
    jsonld = build_jsonld(canonical, title, desc, "en", include_dataset=True)
    return render_shell("en", title, desc, canonical, jsonld, "Metallurgy & Failure Forensics", body)


def main() -> None:
    GUIDES_DIR.mkdir(parents=True, exist_ok=True)
    flanges, mat_proc = load_datasets()

    outputs = {
        "index.html": build_guides_index(),
        "ru-gost-33259-nd-steel-flue-gas-preheater.html": build_guide_1_ru(flanges),
        "eu-en1092-ped-sep-replacement-coils.html": build_guide_2_eu(flanges),
        "coastal-316l-split-coil-ahu-retrofit.html": build_guide_3_coastal(),
        "north-america-inch-fpi-laundry-steam-coils.html": build_guide_4_na_laundry(),
        "sea-industrial-park-hvac-dryer-coils.html": build_guide_5_sea(flanges),
        "industrial-coil-metallurgy-and-failure-forensics.html": build_guide_6_forensics(mat_proc),
    }

    for fname, content in outputs.items():
        out_path = GUIDES_DIR / fname
        out_path.write_text(content, encoding="utf-8")
        print(f"Wrote {out_path} ({len(content):,} chars)")


if __name__ == "__main__":
    main()
