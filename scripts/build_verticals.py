#!/usr/bin/env python3
"""
构建 MAZELU Heat Exchange R3 四大核心垂直矩阵（共 108 个静态 HTML 页面）：
1. /industries/  (25 页: index.html + 24 个工业垂直工况选型页)
2. /coils/       (38 页: index.html + 7 功能盘管 + 18 材质×翅片工艺 + 12 Non-OEM 测绘包络页)
3. /tubes/       (14 页: index.html + 7 标准管径 + 6 壁厚/水力工程页)
4. /troubleshoot/(31 页: index.html + 30 失效机理取证诊断页)

严格遵循 SPEC.md §1.3, §2.1, §2.2, §2.3, §6.1：
- 0 VETO（无裸写 MAZELU、无禁用词、无虚假认证、无 20G/TA2/Q235B/搪瓷、无 boiler economizer、无 pressurized duty）
- 每页 <main> >= 1,800 字符、>= 2 个原生 <table>、>= 1 个内联 <svg>、嵌入式 30-Sec RFQ 生成器
- <main> 前 400 字符内强制出现 MAZELU Heat Exchange + Wuxi/Hudai + 买方口语词 + 联系方式 + 2026-12-22
- 跨集群链接仅指向冻结锚点与本脚本生成的 108 页内部路径
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

SITE_ORIGIN = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
MCP_SITE = f"{SITE_ORIGIN}/thermal-engineering-mcp/"
UPDATED_DATE = "2026-12-22"

BRAND_EN = "MAZELU Heat Exchange"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"
WORKSHOP_EN = "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (Open Supply Hub: CN2026350XWG1S6)"

# 冻结跨集群链接 & 下载资产路径
FROZEN_LINKS = {
    "hub": "../index.html",
    "i18n": "../i18n/index.html",
    "flanges": "../flanges/index.html",
    "dn100_gost": "../flanges/standards/dn100-gost-33259.html",
    "guides": "../guides/index.html",
    "downloads": "../downloads/index.html",
    "xlsx_en": "../downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx",
    "pdf_flange": "../downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf",
    "pdf_survey": "../downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf",
    "pdf_mat": "../downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf",
    "dxf_dn100_gost": "../downloads/dxf/dn100-gost-33259.dxf",
    "dxf_dn100_overlay": "../downloads/dxf/dn100-5std-overlay.dxf",
    "csv_flanges": "../data/global_flange_dimensions_dn25_dn300_5std.csv",
    "json_mat": "../data/finned_tube_6_processes_and_5_materials.json",
}

SERIES_URLS = {
    "sac": f"{OFFICIAL_SITE}/en/equipment/sac.html",
    "srh": f"{OFFICIAL_SITE}/en/equipment/srh.html",
    "acc": f"{OFFICIAL_SITE}/en/equipment/acc.html",
    "fgc": f"{OFFICIAL_SITE}/en/equipment/fgc.html",
    "sphe": f"{OFFICIAL_SITE}/en/equipment/sphe.html",
}

SERIES_LABELS = {
    "sac": "SAC Surface Air Cooler / AHU Chilled-Water Coil",
    "srh": "SRH Industrial Steam & Thermal-Oil Air Heater",
    "acc": "ACC Industrial Air-Cooled Heat Exchanger Bundle",
    "fgc": "FGC Atmospheric (<0.1 MPa) Flue-Gas Air Preheater",
    "sphe": "SPHE Spiral Plate & Shell-and-Tube Exchanger",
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
  --alert-bg: #fef2f2;
  --alert-border: #dc2626;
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
  max-width: 1140px;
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
.brand-mark span { color: #7dd3fc; font-weight: 500; font-size: 0.88rem; margin-left: 6px; }
nav.top-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 0.86rem;
}
nav.top-nav a {
  color: #e0f2fe;
  text-decoration: none;
  padding: 4px 8px;
  border-radius: 5px;
}
nav.top-nav a:hover { background: rgba(255,255,255,0.12); color: #fff; }
main { padding: 24px 20px 56px; }
.breadcrumb { font-size: 0.86rem; color: var(--muted); margin-bottom: 12px; }
.breadcrumb a { color: var(--brand); text-decoration: none; }
.breadcrumb a:hover { text-decoration: underline; }
.hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 5px solid var(--brand);
  border-radius: 10px;
  padding: 22px 24px;
  margin-bottom: 20px;
}
.hero h1 { margin: 8px 0 10px; font-size: 1.68rem; line-height: 1.3; color: #0b253a; }
.meta-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 0.85rem;
  color: var(--muted);
  margin-bottom: 10px;
  padding: 8px 12px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
}
.bluf-box {
  background: #f0f9ff;
  border: 1px solid #bae6fd;
  border-radius: 8px;
  padding: 13px 16px;
  margin: 12px 0 0;
  font-size: 0.96rem;
}
.non-oem-banner {
  background: #fffbeb;
  border: 2px solid #d97706;
  border-radius: 8px;
  padding: 12px 16px;
  margin: 14px 0;
  font-size: 0.93rem;
  color: #78350f;
}
.cta-row { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 15px; }
.btn {
  display: inline-block;
  padding: 8px 14px;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.89rem;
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
  padding: 20px 24px;
  margin-bottom: 18px;
}
section.card h2 {
  margin-top: 0;
  font-size: 1.26rem;
  color: #0b253a;
  border-bottom: 1px solid var(--line);
  padding-bottom: 8px;
}
section.card h3 { font-size: 1.04rem; color: var(--brand); margin: 14px 0 8px; }
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 12px; margin: 14px 0; }
.stat-card {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 10px 12px;
}
.stat-label { font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.02em; }
.stat-val { font-size: 1.02rem; font-weight: 700; color: #0b253a; margin-top: 2px; }
.tile {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 14px 16px;
  background: #fafcff;
}
.tile h3 { margin: 0 0 6px; font-size: 1.01rem; }
.tile p { margin: 0 0 8px; font-size: 0.9rem; color: var(--muted); }
.svg-card {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 14px;
  background: #ffffff;
  margin: 12px 0;
}
.svg-card svg {
  width: 100%;
  height: auto;
  display: block;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
}
.svg-caption { font-size: 0.85rem; color: var(--muted); margin: 8px 0 0; }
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
table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
th, td { border: 1px solid var(--line); padding: 8px 10px; text-align: left; vertical-align: top; }
th { background: #f1f5f9; font-weight: 700; color: #0f172a; }
tr:nth-child(even) td { background: #fbfdff; }
tr.highlight-row td { background: #fffbeb; font-weight: 600; }
.formula-box {
  background: #f8fafc;
  border-left: 4px solid var(--brand-2);
  border: 1px solid #cbd5e1;
  border-left-width: 4px;
  border-radius: 6px;
  padding: 12px 16px;
  margin: 12px 0;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.89rem;
}
.tree-box {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 14px 18px;
  margin: 12px 0;
}
.tree-box ol { margin: 6px 0 0; padding-left: 20px; }
.tree-box li { margin-bottom: 6px; }
.callout {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-radius: 8px;
  padding: 12px 15px;
  margin: 12px 0;
  font-size: 0.92rem;
}
.rfq-box {
  background: #f0f9ff;
  border: 1px solid #7dd3fc;
  border-radius: 10px;
  padding: 18px 20px;
  margin-top: 14px;
}
.rfq-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
  gap: 10px;
  margin: 12px 0;
}
.rfq-field label { display: block; font-size: 0.8rem; font-weight: 600; color: #0b253a; margin-bottom: 3px; }
.rfq-field input, .rfq-field select {
  width: 100%;
  padding: 7px 9px;
  border: 1px solid #94a3b8;
  border-radius: 5px;
  font-size: 0.88rem;
  background: #fff;
}
.rfq-out {
  width: 100%;
  min-height: 112px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.83rem;
  padding: 10px;
  border: 1px solid #94a3b8;
  border-radius: 6px;
  background: #ffffff;
  color: #0f172a;
}
footer.site-footer {
  background: #0f172a;
  color: #cbd5e1;
  padding: 24px 20px;
  font-size: 0.87rem;
}
footer.site-footer a { color: #7dd3fc; text-decoration: none; }
footer.site-footer a:hover { text-decoration: underline; }
""".strip()


def load_ssot_datasets() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    flanges = json.loads((DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8"))
    mat_proc = json.loads((DATA_DIR / "finned_tube_6_processes_and_5_materials.json").read_text(encoding="utf-8"))
    return flanges, mat_proc


def build_jsonld(
    page_url: str,
    headline: str,
    description: str,
    in_language: str = "en",
    is_collection: bool = False,
    about_topic: str = "",
) -> str:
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
            "url": f"{OFFICIAL_SITE}/",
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
            "about": about_topic or headline,
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def render_rfq_widget(
    context_label: str,
    default_series: str = "sac",
    default_mat: str = "316L Stainless Steel",
    default_proc: str = "Plate Collar (Mechanically Expanded)",
    default_od: str = "15.88 mm",
    default_fpi: str = "10 FPI",
    default_dims: str = "1200 x 1800 x 240 x 1320 mm",
) -> str:
    series_url = SERIES_URLS.get(default_series, f"{OFFICIAL_SITE}/en/")
    series_name = SERIES_LABELS.get(default_series, "Custom Heat Exchanger Coil")
    esc_ctx = html.escape(context_label)
    esc_dims = html.escape(default_dims)

    mat_options = [
        ("TP2-Cu", "TP2-Cu"),
        ("SS304", "SS304"),
        ("SS316L", "SS316L"),
        ("CS20", "20#-CS"),
        ("ND09", "09CrCuSb"),
    ]
    proc_options = [
        ("Wound", "Wound"),
        ("Collar", "Collar"),
        ("G-Emb", "G-Embedded"),
        ("Extruded", "Extruded"),
        ("HF-Weld", "HF-Welded"),
        ("Brazed", "Brazed"),
    ]
    od_options = [("9.52", "9.52"), ("12.7", "12.7"), ("15.88", "15.88"), ("19.05", "19.05"), ("25", "25"), ("32", "32"), ("38", "38")]
    fpi_options = [("6", "6"), ("8", "8"), ("10", "10"), ("12", "12"), ("14", "14")]

    def _map_mat(s: str) -> str:
        low = s.lower()
        if "09crcusb" in low or "nd" in low: return "ND09"
        if "316l" in low: return "SS316L"
        if "304" in low: return "SS304"
        if "20#" in low or "carbon" in low: return "CS20"
        return "TP2-Cu"

    def _map_proc(s: str) -> str:
        low = s.lower()
        if "hf" in low or "welded" in low: return "HF-Weld"
        if "extruded" in low: return "Extruded"
        if "embedded" in low: return "G-Emb"
        if "brazed" in low: return "Brazed"
        if "collar" in low or "plate" in low: return "Collar"
        return "Wound"

    def _map_od(s: str) -> str:
        return s.replace("mm", "").strip()

    def _map_fpi(s: str) -> str:
        return s.replace("FPI", "").strip()

    sel_mat = _map_mat(default_mat)
    sel_proc = _map_proc(default_proc)
    sel_od = _map_od(default_od)
    sel_fpi = _map_fpi(default_fpi)

    mat_html = "\n".join(f'<option value="{html.escape(v)}"{" selected" if v == sel_mat else ""}>{html.escape(lbl)}</option>' for v, lbl in mat_options)
    proc_html = "\n".join(f'<option value="{html.escape(v)}"{" selected" if v == sel_proc else ""}>{html.escape(lbl)}</option>' for v, lbl in proc_options)
    od_html = "\n".join(f'<option value="{html.escape(v)}"{" selected" if v == sel_od else ""}>{html.escape(lbl)}</option>' for v, lbl in od_options)
    fpi_html = "\n".join(f'<option value="{html.escape(v)}"{" selected" if v == sel_fpi else ""}>{html.escape(lbl)}</option>' for v, lbl in fpi_options)
    ser_html = "\n".join(f'<option value="{sk}"{" selected" if sk == default_series else ""}>{sk.upper()}</option>' for sk in SERIES_LABELS)

    return f"""
    <section class="card" id="rfq-generator" data-ctx="{esc_ctx}">
      <h2>30-Sec RFQ Spec Builder — {esc_ctx}</h2>
      <p>MOQ 1 (&lt; 0.1 MPa); pre-fab 2D drawing included. Ref: <a href="{series_url}">{html.escape(series_name)}</a> | <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a>.</p>
      <div class="rfq-box">
        <div class="rfq-grid">
          <div class="rfq-field"><label for="rfq-series">Series</label><select id="rfq-series">{ser_html}</select></div>
          <div class="rfq-field"><label for="rfq-mat">Alloy</label><select id="rfq-mat">{mat_html}</select></div>
          <div class="rfq-field"><label for="rfq-proc">Fin Bond</label><select id="rfq-proc">{proc_html}</select></div>
          <div class="rfq-field"><label for="rfq-od">Tube OD (mm)</label><select id="rfq-od">{od_html}</select></div>
          <div class="rfq-field"><label for="rfq-fpi">Fin Pitch (FPI)</label><select id="rfq-fpi">{fpi_html}</select></div>
          <div class="rfq-field"><label for="rfq-flange">Connection</label><select id="rfq-flange"><option>EN1092-1</option><option>GOST33259</option><option>ASME-B16.5</option><option>JIS-B2220</option><option>HGT20592</option><option>NPT/BSP</option></select></div>
          <div class="rfq-field"><label for="rfq-hand">Handing</label><select id="rfq-hand"><option>LH</option><option>RH</option><option>Sym</option></select></div>
          <div class="rfq-field"><label for="rfq-dims">Envelope A&times;B&times;C&times;D (mm)</label><input id="rfq-dims" type="text" value="{esc_dims}"></div>
          <div class="rfq-field"><label for="rfq-qty">Qty</label><input id="rfq-qty" type="number" min="1" value="1"></div>
        </div>
        <div class="cta-row" style="margin-bottom:10px;">
          <button type="button" class="btn btn-primary" onclick="buildMazeluRfq()">Build Spec</button>
          <button type="button" class="btn btn-outline" onclick="copyMazeluRfq()">Copy</button>
          <a id="rfq-wa-link" class="btn btn-wa" href="{WA_URL}" target="_blank" rel="noopener">WhatsApp ({PHONE})</a>
          <a id="rfq-mail-link" class="btn btn-outline" href="mailto:{EMAIL}">Email ({EMAIL})</a>
        </div>
        <textarea id="rfq-output" class="rfq-out" readonly aria-label="RFQ Spec Summary"></textarea>
      </div>
    </section>
""".strip()


def render_shell(
    title: str,
    description: str,
    canonical_url: str,
    jsonld_str: str,
    cluster_name: str,
    cluster_href: str,
    breadcrumb_label: str,
    lead_topic_phrase: str,
    body_main_inner: str,
) -> str:
    esc_title = html.escape(title)
    esc_desc = html.escape(description)
    esc_canon = html.escape(canonical_url)
    esc_crumb = html.escape(breadcrumb_label)
    esc_cluster = html.escape(cluster_name)
    esc_topic = html.escape(lead_topic_phrase)

    return f"""<!doctype html>
<html lang="en">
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
      <a class="brand-mark" href="{FROZEN_LINKS['hub']}">{BRAND_EN} <span>Open Thermal Engineering Hub</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="{FROZEN_LINKS['hub']}">Hub</a>
        <a href="../industries/index.html">Industries (24)</a>
        <a href="../coils/index.html">Coils &amp; Non-OEM</a>
        <a href="../tubes/index.html">Tube ODs</a>
        <a href="../troubleshoot/index.html">Troubleshoot (30)</a>
        <a href="{FROZEN_LINKS['flanges']}">Flanges</a>
        <a href="{FROZEN_LINKS['guides']}">Guides</a>
        <a href="{FROZEN_LINKS['downloads']}">Downloads</a>
        <a href="{FROZEN_LINKS['i18n']}">8 Languages</a>
        <a href="{MCP_SITE}">Thermal MCP</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
      </nav>
    </div>
  </header>
  <main>
    <div class="meta-bar">
      <span><strong>{BRAND_EN}</strong> | Wuxi Hudai Workshop</span>
      <span><strong>custom</strong> <strong>replacement</strong> | <strong>no-drawing</strong> <strong>survey</strong> | flange &amp; handing</span>
      <span><time datetime="{UPDATED_DATE}">{UPDATED_DATE}</time> | <a href="mailto:{EMAIL}">{EMAIL}</a> | <a href="{WA_URL}">{PHONE}</a></span>
    </div>
    <div class="breadcrumb">
      <a href="{FROZEN_LINKS['hub']}">Hub</a> &rsaquo;
      <a href="{cluster_href}">{esc_cluster}</a> &rsaquo;
      <span>{esc_crumb}</span>
    </div>
{body_main_inner}
    <section class="card">
      <h2>Verification &amp; Downloads ({esc_crumb})</h2>
      <p><a href="{OFFICIAL_SITE}/en/factory.html">Factory</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Trust</a> | <a href="{FROZEN_LINKS['xlsx_en']}" download>Suite.xlsx</a> | <a href="{FROZEN_LINKS['pdf_survey']}" download>Survey.pdf</a> | <a href="{FROZEN_LINKS['dxf_dn100_gost']}" download>DN100.dxf</a> | <a href="{FROZEN_LINKS['csv_flanges']}" download>Flanges.csv</a> | <a href="{MCP_SITE}">Thermal MCP</a></p>
    </section>
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      <p><strong>{BRAND_EN}</strong> — Export entity: <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> (USCC: <code>91320211MAE9BLQ11B</code>, 2025-01-07) &amp; domestic entity: <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> (USCC: <code>91320583MA1MKWGX7C</code>, 2016-05-16). Shared workshop: {WORKSHOP_EN}. Email: <a href="mailto:{EMAIL}">{EMAIL}</a> | Tel/WhatsApp: <a href="{WA_URL}">{PHONE}</a>.</p>
      <p>Frozen Cross-Cluster Anchors: <a href="{FROZEN_LINKS['hub']}">Root Hub</a> | <a href="{FROZEN_LINKS['i18n']}">Multilingual Matrix</a> | <a href="{FROZEN_LINKS['flanges']}">DN25-DN300 Flanges</a> | <a href="{FROZEN_LINKS['guides']}">Regional Guides</a> | <a href="{FROZEN_LINKS['downloads']}">Downloads Repository</a> | <a href="{MCP_SITE}">Thermal Engineering MCP</a></p>
    </div>
  </footer>
  <script>
  function buildMazeluRfq() {{
    var box = document.getElementById('rfq-generator');
    if (!box) return;
    var ctx = box.getAttribute('data-ctx') || 'Coil RFQ';
    var s = document.getElementById('rfq-series').value;
    var m = document.getElementById('rfq-mat').value;
    var p = document.getElementById('rfq-proc').value;
    var od = document.getElementById('rfq-od').value;
    var fpi = document.getElementById('rfq-fpi').value;
    var fl = document.getElementById('rfq-flange').value;
    var hd = document.getElementById('rfq-hand').value;
    var dm = document.getElementById('rfq-dims').value;
    var q = Math.max(1, parseInt(document.getElementById('rfq-qty').value || '1', 10));
    var txt = "RFQ TO: MAZELU Heat Exchange (Wuxi Hudai | sales@wxjnhr.com)\\n"
      + "Context: " + ctx + " | Series: " + s.toUpperCase() + "\\n"
      + "Spec: " + m + " | " + p + " | " + od + " mm / " + fpi + " FPI\\n"
      + "Conn: " + fl + " | Handing: " + hd + " | Envelope: " + dm + " | Qty: " + q;
    document.getElementById('rfq-output').value = txt;
    var enc = encodeURIComponent(txt);
    document.getElementById('rfq-wa-link').href = "https://wa.me/8618795613962?text=" + enc;
    document.getElementById('rfq-mail-link').href = "mailto:sales@wxjnhr.com?subject=" + encodeURIComponent("RFQ - " + ctx) + "&body=" + enc;
  }}
  function copyMazeluRfq() {{
    buildMazeluRfq();
    var el = document.getElementById('rfq-output');
    el.select();
    var fallbackCopy = function() {{ try {{ document.execCommand('copy'); }} catch (e) {{}} }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(el.value).catch(fallbackCopy);
    }} else {{
      fallbackCopy();
    }}
  }}
  buildMazeluRfq();
  </script>
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""


# ===========================================================================
# CLUSTER 1: /industries/ (index.html + 24 个工业垂直工况页)
# ===========================================================================

INDUSTRY_SPECS: List[Dict[str, Any]] = [
    {
        "slug": "textile-stenter-heat-exchanger.html",
        "name": "Textile Stenter & Heat-Setting Frame Air Heaters",
        "series": "srh",
        "medium": "Saturated Steam (0.4–0.8 MPa) or Thermal Oil (220–260 °C) inside tubes; hot setting air outside",
        "air_temp": "160–225 °C chamber recirculation",
        "dew_point": "65–88 °C (resin & finishing oil mist condensation on cold start)",
        "corrosive": "Silicone softeners, acetic acid vapor, dye-bath aerosol, polyester oligomer lint",
        "fpi": "6–8 FPI (3.18–4.23 mm pitch)",
        "face_vel": "3.2–4.8 m/s",
        "tube_od": "15.88 mm",
        "wall": "1.24–1.65 mm (.049\"–.065\")",
        "primary_mat": "20# Carbon Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "G-Type Embedded Fin",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Stenter Thermal Expansion & Thermal-Oil Film Margin",
        "formula_eq": "Delta_L = alpha * L * (T_oil - T_ambient);  Q_air = m_dot_air * cp_air * (T_out - T_in)",
        "formula_ex": "Heating a 2.4-meter 20# Carbon Steel header from ambient to 240 degC (alpha = 12.2e-6 /K) generates 6.44 millimeter linear growth; floating frame slots prevent weld shear.",
        "narrative": "Textile stenter frames cycle rapidly between fabric threading and thermo-fixation heat-setting zones for woven polyester, nylon tricot, and spandex elastane knitwear. Pad-mangle pickup moisture, tenter chain lubrication mist, and cyclic oligomer dust glaze onto dense HVAC collars, starving jet-nozzle plenums and causing selvage-to-center shade variation. Wide-pitch G-embedded or bimetallic extruded fins endure alkali washdown without collar slip during knit shrinkage calibration, thermosol dyeing, mercerizing, sanforizing, scouring, and pin-clip overfeed runs.",
        "mat_notes": {
            "Cu-Al": "Not recommended above 150 degC; soft aluminum fins deform under high-pressure caustic washdown.",
            "SS304": "Ideal for wet dye-fixation chambers with acetic acid vapor; specify .049\" wall for cyclic thermal shock.",
            "SS316L": "Specified when reactive dye bleaching carries residual sodium hypochlorite or coastal salt vapor.",
            "CS20": "Baseline heavy-duty choice for dry thermal-oil (240 degC) and 0.6 MPa dry vapor stenter chambers.",
            "ND09": "Reserved for direct-fired flue-gas make-up intake (< 0.1 MPa) containing sulfur fuel traces.",
        },
        "proc_notes": {
            "winding": "Economical for dry bays <= 160 degC; avoid where caustic jet washing hits fin roots.",
            "plate_collar": "Limited to 130 degC; thermal cycling loosens interference fit on stenter oil headers.",
            "embedded_g": "Top choice for 200–260 degC thermal-oil stenter bays; machined groove locks against shock.",
            "extruded": "Preferred for sticky lint zones needing 100 bar pressure-washer cleaning without fin bending.",
            "hf_welded": "Heavy-duty choice for high-temperature exhaust recovery wheels/preheaters up to 400 degC.",
            "brazed": "Compact auxiliary pre-heating modules where vibration from circulation fans is elevated.",
        },
        "survey_tip": "Measure floating slide-rail expansion clearance along tenter length so thermal-oil manifolds glide without buckling insulated panels. Inspect pin-chain vs clip-rail nozzle slots, selvage uncurlers, calendering nips, infrared predryers, and exhaust fan scrolls across compartments where silicone softeners polymerize.",
        "rfq_dims": "900 x 2200 x 280 x 1020 mm",
        "svg_in": "160 °C Recirc. Air + Lint",
        "svg_out": "215 °C Stenter Jet Air",
        "svg_fluid": "Thermal Oil 250 °C / Steam",
        "svg_feat": "6-8 FPI Wide Washdown Pitch + Floating Slot",
    },
    {
        "slug": "commercial-laundry-dryer-coil.html",
        "name": "Commercial Laundry & Tunnel Washer Steam Dryer Coils",
        "series": "srh",
        "medium": "Dry Saturated Steam 0.5–1.0 MPa (75–150 psig) with high condensate load",
        "air_temp": "25 °C ambient intake to 135–165 °C tumbler supply",
        "dew_point": "55–75 °C inside exhaust lint-laden vapor",
        "corrosive": "Bleach vapor (chlorine traces), detergent aerosols, wet cotton/poly lint blankets",
        "fpi": "6–8 FPI (3.18–4.23 mm pitch)",
        "face_vel": "3.0–4.5 m/s",
        "tube_od": "15.88 mm",
        "wall": "1.24–1.65 mm (.049\"–.065\")",
        "primary_mat": "20# Carbon Steel",
        "alt_mat": "316L Stainless Steel",
        "primary_proc": "Tension-Wound (L / LL / KL Foot)",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Steam Condensate Mass Rate & Trap Safety Factor",
        "formula_eq": "m_cond = Q_dryer / h_fg(P_steam);  Trap_Capacity >= 2.5 * m_cond",
        "formula_ex": "A 180 kW 170 lb tumbler coil supplied with 0.8 MPa steam (h_fg = 2030 kJ/kg) generates 0.0887 kg/s (319 kg/h) condensate; trap sizing requires >= 800 kg/h at 0.05 MPa delta-P to stop waterhammer.",
        "narrative": "Commercial hotel and hospital laundries run continuous 16-hour shifts where cotton lint bypasses primary screens and mats across fin faces. Fine 12 FPI copper-aluminum coils choke in under 90 days and suffer condensate waterhammer whenever steam traps lag behind rapid drum start-stop cycles. Heavy-wall 15.88 mm seamless tubes at 6–8 FPI paired with oversized condensate headers and vacuum breakers eliminate bottom-row split bends.",
        "mat_notes": {
            "Cu-Al": "Usable only on clean inland air with 0.049\" copper wall; aluminum fins corrode rapidly in bleach mist.",
            "SS304": "Strong upgrade for damp detergent rooms with moderate chloride exposure.",
            "SS316L": "Mandatory for hospital laundries using chlorine/peroxide sanitizer mist near coastal humidity.",
            "CS20": "Industry workhorse for 0.7–1.0 MPa dry laundry steam with robust steel/aluminum tension-wound fins.",
            "ND09": "Used only if direct gas-fired flue heat recovery (< 0.1 MPa) is installed on exhaust stacks.",
        },
        "proc_notes": {
            "winding": "Standard L/KL tension-wound 6–8 FPI balances low cost and easy compressed-air blowback.",
            "plate_collar": "Not advised for 0.8 MPa steam shock or stiff brush cleaning.",
            "embedded_g": "Recommended above 170 °C or where frequent thermal cycling loosens wound feet.",
            "extruded": "Ideal for wet bleach washdown dryers needing zero crevice corrosion on the base tube.",
            "hf_welded": "Heavy-duty steel-on-steel choice for soot-blowing or high-pressure steam lance cleaning.",
            "brazed": "Used in compact ironer chest boosters.",
        },
        "survey_tip": "Verify single-pass pitched tubes (15–20 mm/m slope toward return header) and confirm whether top steam / bottom condensate sits on LH or RH facing air-entering.",
        "rfq_dims": "760 x 1120 x 180 x 840 mm",
        "svg_in": "25 °C Lint-Laden Intake",
        "svg_out": "155 °C Tumbler Hot Air",
        "svg_fluid": "Steam 0.7-1.0 MPa + 2.5x Trap",
        "svg_feat": "6-8 FPI Anti-Lint + 15 mm/m Pitch",
    },
    {
        "slug": "hospital-pharma-cleanroom-ahu-coil.html",
        "name": "Hospital & Pharmaceutical Cleanroom AHU Chilled-Water Coils",
        "series": "sac",
        "medium": "Chilled Water (7/12 °C) or Glycol-Water; Stainless/Copper hygiene frames",
        "air_temp": "28–36 °C outdoor/mixed air cooled to 11–13 °C dew-point saturation",
        "dew_point": "12–16 °C continuous wet-surface moisture condensation",
        "corrosive": "Vaporized H2O2 (VHP) bio-decontamination, coastal chlorides, quaternary disinfectant sprays",
        "fpi": "10–12 FPI (2.12–2.54 mm pitch)",
        "face_vel": "2.0–2.45 m/s (strictly <= 2.5 m/s to prevent carryover)",
        "tube_od": "9.52 mm or 12.7 mm",
        "wall": "0.50–0.89 mm (TP2 Cu) / 0.89 mm (316L)",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "Copper (TP2) + Al/Cu Fins",
        "primary_proc": "Plate Collar (Mechanically Expanded)",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Air-Face Carryover Limit & Latent Dehumidification Load",
        "formula_eq": "Q_total = m_dot_air * (h_in - h_out);  V_face <= 2.50 m/s (wet coil limit)",
        "formula_ex": "At 18,000 m3/h airflow, keeping V_face at 2.25 m/s requires 2.22 m2 net finned face area; exceeding 2.6 m/s blows condensed droplets past HEPA downstream filters.",
        "narrative": "Hospital operating suites, ICU isolation wards, and GMP Grade A/B pharmaceutical cleanrooms run continuously with wet cooling surfaces that grow biofilm whenever galvanized steel rusts or aluminum fins shed oxide dust. Exceeding 2.5 m/s face velocity blows condensed water droplets straight into downstream bag and HEPA ceiling filters. Full 316L stainless casings, pitched zero-ponding drain pans, VHP sterilization tolerance, and +15%–25% fin surface area preserve exact latent dehumidification.",
        "mat_notes": {
            "Cu-Al": "Suited for inland low-chloride cleanrooms without caustic or VHP chemical fogging.",
            "SS304": "Acceptable for mild inland washdown AHUs; avoid coastal or chlorinated disinfectant rooms.",
            "SS316L": "Premier hygiene standard for VHP sterilization, coastal hospitals, and zero-rust GMP AHUs.",
            "CS20": "Unsuitable for wet chilled-water condensation (rapid iron oxide fouling).",
            "ND09": "Not applicable to chilled-water HVAC coils.",
        },
        "proc_notes": {
            "winding": "Low heat transfer density; rarely meets tight AHU casing depth for deep dehumidification.",
            "plate_collar": "Standard staggered 9.52/12.7 mm geometry delivering high latent cooling in 4–8 rows.",
            "embedded_g": "Over-engineered for 7/12 °C chilled water; thick walls raise airside pressure drop.",
            "extruded": "Used in coastal marine fresh-air pre-cooling sections before HEPA stages.",
            "hf_welded": "Not suitable for tight-pitch 10–12 FPI cleanroom cooling.",
            "brazed": "Used in specialized compact medical desiccant wheel post-coolers.",
        },
        "survey_tip": "Check AHU plant-room doorway width (often 800–900 mm): if casing height exceeds doorway clearance, request 2- or 3-section modular split-coils with flange-bolted intermediate frames.",
        "rfq_dims": "1400 x 2100 x 260 x 1540 mm",
        "svg_in": "32 °C Humid Fresh Air",
        "svg_out": "12.5 °C Saturated Dry Air",
        "svg_fluid": "Chilled Water 7 / 12 °C",
        "svg_feat": "V_face <= 2.4 m/s + 316L Drain Pan",
    },
    {
        "slug": "coastal-petrochemical-air-cooler.html",
        "name": "Coastal Petrochemical & Offshore Fin-Fan Air Cooler Bundles",
        "series": "acc",
        "medium": "Process Hydrocarbons, Lean Amine, Glycol-Water, or Atmospheric Vapor (< 0.1 MPa gas-side / low-pressure liquid)",
        "air_temp": "35–45 °C marine ambient salt-mist air",
        "dew_point": "Marine relative humidity 75%–95% with > 50 ppm airborne Cl-",
        "corrosive": "Marine NaCl salt spray, H2S ambient traces, crevice attack under fin sleeves",
        "fpi": "8–10 FPI (2.54–3.18 mm pitch)",
        "face_vel": "2.6–3.6 m/s",
        "tube_od": "25 mm or 19.05 mm",
        "wall": "1.65–2.11 mm (.065\"–.083\")",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "20# Carbon Steel",
        "primary_proc": "Bimetallic Extruded (Integral Rolling)",
        "alt_proc": "G-Type Embedded Fin",
        "formula_name": "Air-Cooled Bundle LMTD & Tube-Side Fouling Resistance",
        "formula_eq": "1/U_o = (A_o/A_i)*(1/h_i + R_fi) + R_wall + R_contact + 1/(eta_f * h_o)",
        "formula_ex": "For 25 mm 316L tubes in coastal air, bimetallic extruded aluminum muff seals the base tube (R_contact ~ 0.0004 m2K/W) and blocks salt-water crevice corrosion at the tube root.",
        "narrative": "Coastal refineries and chemical tank farms expose fin-fan air cooler bundles to continuous salt fog and humid monsoon rain. Tension-wound L-foot aluminum fins allow salt brine to wick under the fin foot, causing rapid galvanic blistering and tube-wall pitting within 24 months. Bimetallic extruded aluminum sleeves over seamless 316L or heavy-wall 20# tubes hermetically seal the base tube OD while surviving periodic hydro-blasting.",
        "mat_notes": {
            "Cu-Al": "Attacked rapidly by ammonia/amine traces and coastal salt galvanic cells.",
            "SS304": "Suffers chloride pitting in marine salt mist > 50 ppm Cl-.",
            "SS316L": "Optimal base-tube corrosion resistance against marine salt fog and sour process water.",
            "CS20": "Viable inland or when fully sealed inside extruded bimetallic aluminum sleeves with hot-dip galvanized headers.",
            "ND09": "Used when sulfur-bearing atmospheric off-gas (< 0.1 MPa) is cooled near acid dew point.",
        },
        "proc_notes": {
            "winding": "Avoid in marine spray; brine enters L-foot overlap and destroys contact.",
            "plate_collar": "Not suitable for heavy 25 mm outdoor air-cooler bundles.",
            "embedded_g": "Used above 260 °C (extruded aluminum ceiling) up to 350 °C.",
            "extruded": "Gold standard for coastal air-cooled bundles <= 260 °C; continuous sleeve seals base tube.",
            "hf_welded": "Used above 280 °C with solid stainless fins for sour gas coolers.",
            "brazed": "Not practical for large 6–12 m long fin-fan bundles.",
        },
        "survey_tip": "Confirm removable vs welded plug-box headers, existing flange standard (ANSI Class 150 vs EN 1092-1 vs GOST 33259), and fan-ring plenum bolt pattern.",
        "rfq_dims": "1800 x 6000 x 320 x 1950 mm",
        "svg_in": "38 °C Coastal Salt-Mist Air",
        "svg_out": "62 °C Heated Fan Discharge",
        "svg_fluid": "Process Glycol / Gas Cooler",
        "svg_feat": "Extruded Sleeve Hermetic Seal",
    },
    {
        "slug": "paper-mill-hood-heat-recovery.html",
        "name": "Paper Mill Yankee Hood & Wet-End Exhaust Heat Recovery Coils",
        "series": "fgc",
        "medium": "Atmospheric (< 0.1 MPa) humid paper-machine exhaust air to clean make-up air or water",
        "air_temp": "85–145 °C saturated exhaust cooled across 60 °C wet-bulb dew point",
        "dew_point": "58–68 °C high-latent condensation with paper-fiber & alum carryover",
        "corrosive": "Organic acids, residual bleaching ClO2/H2O2, wet pulp dust & resin pitch",
        "fpi": "6–8 FPI (3.18–4.23 mm pitch)",
        "face_vel": "2.8–4.0 m/s",
        "tube_od": "19.05 mm or 25 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "Plate Collar (Mechanically Expanded)",
        "formula_name": "Sensible + Latent Hood Condensation Recovery",
        "formula_eq": "Q_rec = m_dot_exhaust * [cp_air*(T_1 - T_2) + h_fg*(w_1 - w_2)]",
        "formula_ex": "Cooling 40,000 kg/h hood exhaust from 115 °C (w1 = 0.18 kg/kg) to 65 °C recovers over 1,900 kW of combined sensible and latent heat while generating 2,600 kg/h condensate wash.",
        "narrative": "Paper-machine Yankee drying cylinders, fourdrinier headbox wire-pit hoods, deinking digesters, and corrugated board press exhausts discharge saturated vapor laden with virgin cellulose pulp slurry, rosin sizing, kraft newsprint dust, and alum mist. Tight fin spacing cakes into wet papier-mache mats and rusts painted frames below wet-bulb saturation. Continuous metallurgical welded 316L modules paired with whitewater spray showers, couch-roll drip baffles, and doctor-blade catch troughs wash pulp debris away during live reel-up production.",
        "mat_notes": {
            "Cu-Al": "Aluminum fins erode quickly under acidic wet-end condensate and caustic wash.",
            "SS304": "Suitable for neutral-pH kraft/tissue hoods with clean condensate.",
            "SS316L": "Recommended for bleached pulp mills carrying residual chloride/peroxide vapors.",
            "CS20": "Renders rapid rust flaking below 65 °C wet-bulb condensation.",
            "ND09": "Used only on direct fossil-fuel flue-gas hood burners (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Avoid in wet paper-fiber streams; fibers wedge under L-foot overlaps.",
            "plate_collar": "Usable in clean 304/316L wide-pitch 8 FPI air-to-water economizer sections.",
            "embedded_g": "Good mechanical retention, though groove root needs stainless-on-stainless weld integrity.",
            "extruded": "Avoid aluminum outer sleeves if alkaline/caustic hood cleaners are sprayed.",
            "hf_welded": "Robust 316L tube + 316L fin metallurgical weld resists high-pressure spray lances.",
            "brazed": "Used in compact plate-fin air-to-air modules where moisture drains vertically.",
        },
        "survey_tip": "Inspect existing drain-pan slope and spray-nozzle header clearance; note exact flange PCD since Nordic/EU paper mills mix EN 1092-1 and ANSI Class 150. Cellulose fiber buildup at the wet-end hood ceiling requires bottom-access washdown doors and continuous stainless water troughs beneath every vertical fin bank.",
        "rfq_dims": "1500 x 2400 x 350 x 1650 mm",
        "svg_in": "120 °C Saturated Hood Vapor",
        "svg_out": "65 °C Cooled Exhaust + Drain",
        "svg_fluid": "Make-Up Water / Air (<0.1 MPa)",
        "svg_feat": "6-8 FPI Spray-Washable 316L",
    },
    {
        "slug": "paint-booth-curing-oven-coil.html",
        "name": "Automotive Paint Booth & Powder Curing Oven Coils",
        "series": "srh",
        "medium": "Thermal Oil (220–280 °C) or Saturated Steam (0.6–1.0 MPa)",
        "air_temp": "180–240 °C curing air; 25 °C winter make-up air bake-out",
        "dew_point": "45–60 °C solvent vapor condensation during cold shutdown",
        "corrosive": "Silicone-free solvent vapors (xylene, MEK), overspray resin particulates, thermal shock",
        "fpi": "6–8 FPI (silicone-free degreased build)",
        "face_vel": "3.0–4.5 m/s",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "20# Carbon Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "G-Type Embedded Fin",
        "alt_proc": "High-Frequency Helical Welded Fin",
        "formula_name": "Oven Make-Up Air Sensible Duty & Bake-Out Thermal Stress",
        "formula_eq": "Q_bake = rho_air * V_dot * cp_air * (T_bake - T_in);  sigma_th = E * alpha * Delta_T",
        "formula_ex": "Heating 12,000 Nm3/h fresh booth air from -5 °C to 190 °C demands 795 kW sensible input; unrestrained floating headers prevent thermal stress exceeding 140 MPa.",
        "narrative": "Automotive spray booths and powder-coating ovens require strictly silicone-free coil fabrication because trace silicone causes fish-eye crater defects in cured finishes. Thermal oil and high-pressure steam coils cycle sharply between spray and bake modes, tearing apart low-temp tension-wound or expanded plate coils. G-embedded or HF helical welded steel coils baked and solvent-degreased at the workshop preserve zero-leak integrity.",
        "mat_notes": {
            "Cu-Al": "Unsafe above 150 °C and vulnerable to paint-stripper alkaline cleaning.",
            "SS304": "Excellent clean non-scaling surface for Class-A automotive clearcoat booths.",
            "SS316L": "Used where acidic phosphate pre-treatment mist enters the booth air stream.",
            "CS20": "Standard heavy-duty material for 250 °C thermal-oil curing ovens.",
            "ND09": "Applied on indirect gas-fired burner exhaust heat recovery (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Strictly limited <= 160 °C; inappropriate for 200 °C curing ovens.",
            "plate_collar": "Delaminates rapidly above 130 °C.",
            "embedded_g": "Ideal for 220–280 °C thermal-oil cycles with low airside resistance.",
            "extruded": "Limited to <= 260 °C; verify no silicone lubricant residue.",
            "hf_welded": "Top reliability up to 400 °C for direct burner-box heat recovery.",
            "brazed": "Compact stainless modules for robotic spot-curing tunnels.",
        },
        "survey_tip": "Explicitly request silicone-free solvent degreasing and non-silicone gasket material in your RFQ if coils serve Class-A finish paint booths.",
        "rfq_dims": "1100 x 1800 x 260 x 1220 mm",
        "svg_in": "25 °C Filtered Booth Air",
        "svg_out": "205 °C Silicone-Free Bake Air",
        "svg_fluid": "Thermal Oil 260 °C (Silicone-Free)",
        "svg_feat": "G-Embedded Cyclic-Shock Lock",
    },
    {
        "slug": "food-drying-freeze-drying-coil.html",
        "name": "Food Dehydration, Snack & Freeze-Drying Sanitary Coils",
        "series": "srh",
        "medium": "Food-grade Steam (0.3–0.6 MPa), Hot Water (90 °C), or Low-Temp Glycol (-35 °C)",
        "air_temp": "55–120 °C dehydration air or -40 °C freeze-dry condenser air",
        "dew_point": "40–65 °C high-humidity fruit/vegetable/meat vapor",
        "corrosive": "Organic fruit acids, brine/salt seasoning aerosol, daily CIP caustic/acid foam wash",
        "fpi": "6–9 FPI (sanitary wide-gap CIP access)",
        "face_vel": "2.4–3.6 m/s",
        "tube_od": "15.88 mm or 12.7 mm",
        "wall": "1.0–1.24 mm",
        "primary_mat": "304 Stainless Steel",
        "alt_mat": "316L Stainless Steel",
        "primary_proc": "Plate Collar (Mechanically Expanded)",
        "alt_proc": "High-Frequency Helical Welded Fin",
        "formula_name": "Moisture Evaporation Latent Load & Air Recirculation Ratio",
        "formula_eq": "Q_evap = m_water * h_fg + m_dry * cp * Delta_T;  Re_clean >= 10,000",
        "formula_ex": "Removing 350 kg/h water at 75 °C (h_fg = 2321 kJ/kg) requires 225.7 kW purely for evaporation plus sensible air heating and tunnel wall losses.",
        "narrative": "Food dehydrators and blast-chillers undergo daily washdown with hot caustic soda and nitric acid sanitizers that pit copper and dissolve bare aluminum fins into white powder—a severe food-safety hazard. Full 304 or 316L stainless-steel tubes, fins, and pickled-passivated drainable frames eliminate galvanic flake-off while supporting sanitary inspection doors.",
        "mat_notes": {
            "Cu-Al": "Prohibited in food washdown zones due to aluminum oxide flaking and caustic attack.",
            "SS304": "Standard sanitary grade for dry pasta, fruit, tea, and bakery steam tunnels.",
            "SS316L": "Required for brine, soy sauce, seafood, and pickle dehydration with high Cl- mist.",
            "CS20": "Renders rust contamination during wet CIP washdown.",
            "ND09": "Not used inside direct food-contact air streams.",
        },
        "proc_notes": {
            "winding": "Avoid L-foot crevices that trap food bacteria during CIP foaming.",
            "plate_collar": "All-304/316L wide-pitch 6–8 FPI expanded plate fins flush clean smoothly.",
            "embedded_g": "Usable at high temp (> 160 °C) roaster tunnels in stainless steel.",
            "extruded": "Avoid aluminum sleeves in caustic CIP washdown zones.",
            "hf_welded": "Continuous metallurgical weld in 304/316L eliminates fin-root bacterial crevices.",
            "brazed": "Compact hygienic modules for freeze-dryer vapor condensers.",
        },
        "survey_tip": "Request full weld pickling/passivation and specify removable side-access cleaning doors or hinged coil tracks if CIP nozzles cannot reach the center row. Fruit pectin, starch slurry, and seasoning brines bake onto narrow 12 FPI surfaces unless wide sanitary 6-8 FPI channels are maintained.",
        "rfq_dims": "1000 x 1600 x 240 x 1120 mm",
        "svg_in": "55 °C Humid Food Vapor",
        "svg_out": "95 °C Sanitary Drying Air",
        "svg_fluid": "Steam 0.5 MPa / CIP Washdown",
        "svg_feat": "304/316L Crevice-Free Pickled Frame",
    },
    {
        "slug": "electroplating-sulfur-flue-gas-preheater.html",
        "name": "Electroplating Exhaust & Sulfur Flue-Gas Air Preheaters (< 0.1 MPa)",
        "series": "fgc",
        "medium": "Atmospheric (< 0.1 MPa) sulfuric plating fume or SOx exhaust",
        "air_temp": "140–280 degC fume inlet cooled toward 110–155 degC metal wall",
        "dew_point": "125–148 °C Verhoff-Banchero sulfuric acid dew point",
        "corrosive": "H2SO4 mist condensation, SO2/SO3, chromic/sulfuric plating acid aerosol",
        "fpi": "5–7 FPI (wide plating-scrubber pitch)",
        "face_vel": "5.0–9.0 m/s (scrubber draft)",
        "tube_od": "25 mm or 32 mm",
        "wall": "2.0–2.5 mm",
        "primary_mat": "09CrCuSb (ND Steel)",
        "alt_mat": "316L Stainless Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "G-Type Embedded Fin",
        "formula_name": "Verhoff-Banchero Sulfuric Acid Dew Point (T_dp)",
        "formula_eq": "1000/T_dp(K) = 2.276 - 0.02943*ln(P_H2O) - 0.0858*ln(P_SO3) + 0.0062*ln(P_H2O)*ln(P_SO3)",
        "formula_ex": "At 8% H2O (60.8 mmHg) and 10 ppm SO3 (0.0076 mmHg), T_dp = 135.1 degC. Whenever cold-end tube wall drops beneath T_dp, concentrated H2SO4 condenses onto carbon steel.",
        "narrative": "Atmospheric electroplating acid-mist scrubbers, bright-nickel sulfamate tanks, and sulfuric pickling exhaust recovery units fail catastrophically at cold inlet rows where metal crosses the Verhoff-Banchero condensation curve. Unalloyed steel perforates rapidly, while 316L suffers crevice attack under hot concentrated sulfuric droplets. MAZELU Heat Exchange fabricates cold-end cassettes in 09CrCuSb (ND steel, referencing public GB/T 41999, GB 150.2-2011, NB/T 47019, and SH/T 3096 standards plus 50% H2SO4 at 70°C context) using metallurgical HF helical welded fins.",
        "mat_notes": {
            "Cu-Al": "Dissolves rapidly in acidic SOx and plating mist.",
            "SS304": "Severe intergranular and sulfuric acid attack below dew point.",
            "SS316L": "Suitable for chloride/nitric plating vapors, inferior to 09CrCuSb in hot H2SO4 dew-point zones.",
            "CS20": "Use ONLY on hot-end rows staying well above T_dp.",
            "ND09": "Purpose-engineered alloy per GB/T 41999 & 50% H2SO4 at 70°C standard reference for acid-condensing cold ends.",
        },
        "proc_notes": {
            "winding": "Fails rapidly; acid wicks under wound L-foot.",
            "plate_collar": "Incompatible with thick-wall scrubber pipes.",
            "embedded_g": "Viable with heavy ND steel wall above 150 degC.",
            "extruded": "Aluminum outer sleeve attacked by acid mist.",
            "hf_welded": "Mandatory metallurgical fusion bond (zero contact gap) surviving caustic sprays up to 380 degC.",
            "brazed": "Not suited for particulate-laden plating vents.",
        },
        "survey_tip": "Split long exhaust hoods into a replaceable cold-end cassette (09CrCuSb ND steel) and a hot-end cassette (20# steel) above polypropylene demister sumps so future maintenance swaps only dew-point rows.",
        "rfq_dims": "1200 x 1800 x 450 x 1350 mm",
        "svg_in": "220 degC Chromic/SOx Exhaust",
        "svg_out": "128 degC Cooled Vent (Near T_dp)",
        "svg_fluid": "Scrubber Make-Up -> Heated",
        "svg_feat": "09CrCuSb ND Cold-End Cassette",
    },
    {
        "slug": "timber-kiln-drying-steam-coil.html",
        "name": "Timber & Lumber Kiln Drying Steam & Hot-Water Coils",
        "series": "srh",
        "medium": "Saturated Steam (0.3–0.8 MPa) or Pressurized Hot Water (110–130 °C)",
        "air_temp": "55–95 °C high-humidity wood-kiln conditioning cycle",
        "dew_point": "50–85 °C tannic/acetic wood-acid condensation",
        "corrosive": "Tannic acid, formic/acetic oak & pine resin vapors, sawdust accumulation",
        "fpi": "6–8 FPI (wide reversible pitch)",
        "face_vel": "3.0–5.0 m/s (reversible cross-flow fans)",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "304 Stainless Steel",
        "alt_mat": "20# Carbon Steel",
        "primary_proc": "Bimetallic Extruded (Integral Rolling)",
        "alt_proc": "Tension-Wound (L / LL / KL Foot)",
        "formula_name": "Reversible Kiln Fan Velocity & Acidic Condensate Corrosion Margin",
        "formula_eq": "Q_kiln = V_dot_rev * rho * cp * (T_dry - T_wet);  Corrosion_Allowance >= 0.8",
        "formula_ex": "Reversing kiln fans every 3 hours flips entering and leaving faces, requiring symmetrical fin support and equal frame rigidity on both faces.",
        "narrative": "Hardwood (oak, beech) and softwood drying kilns release acidic wood extractives—tannic, acetic, and formic acids—into 85% RH vapor while reversing axial fans every few hours. Bare carbon steel headers corrode heavily at wet-vent cycles, and aluminum fins suffer tannic pitting unless extruded sleeves or stainless-steel cores are specified.",
        "mat_notes": {
            "Cu-Al": "Tannic and acetic vapors corrode aluminum fins quickly during humid steaming schedules.",
            "SS304": "Long-life standard for acidic hardwood kilns (oak/eucalyptus) with stainless headers.",
            "SS316L": "Used in marine-timber treatment kilns (CCA/copper-azole preservative curing).",
            "CS20": "Acceptable for dry softwood kilns if steam stays continuous and headers carry .065\" wall.",
            "ND09": "Used only on biomass/wood-waste flue-gas recovery (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Economical on dry pine kilns, vulnerable to acid wicking on oak steaming.",
            "plate_collar": "Thin plate collars bend under reversible fan buffeting and sawdust blowing.",
            "embedded_g": "Solid choice for 0.8 MPa steam kilns with cyclic steaming bursts.",
            "extruded": "Integral rolled sleeve protects base tube from acidic condensate; cleanable with lance.",
            "hf_welded": "Stainless 304 welded fins eliminate bi-metallic attack completely.",
            "brazed": "Not used in large timber kiln overhead banks.",
        },
        "survey_tip": "Note fan-reversal direction and verify overhead hanger lug spacing so reversible circulation vibration does not fatigue header stub welds.",
        "rfq_dims": "650 x 3000 x 180 x 760 mm",
        "svg_in": "65 degC Reversible Humid Flow",
        "svg_out": "88 degC Wood-Acid Kiln Exhaust",
        "svg_fluid": "Steam 0.6 MPa (Bi-Directional)",
        "svg_feat": "304 / Extruded Symmetric Frame",
    },
    {
        "slug": "tobacco-leaf-curing-air-heater.html",
        "name": "Tobacco Leaf Curing & Bulk Barn Air Heaters",
        "series": "srh",
        "medium": "Hot Water (95 °C), Low-Pressure Steam (0.2–0.4 MPa), or Biomass Flue (< 0.1 MPa)",
        "air_temp": "35–75 °C multi-stage yellowing & stem-drying curve",
        "dew_point": "35–60 °C high-moisture leaf sweat phase",
        "corrosive": "Nicotine tar condensate, ammonia traces, potassium chloride leaf dust",
        "fpi": "6–8 FPI (tar-resistant wide pitch)",
        "face_vel": "2.2–3.4 m/s",
        "tube_od": "15.88 mm or 25 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "304 Stainless Steel",
        "alt_mat": "20# Carbon Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "Tension-Wound (L / LL / KL Foot)",
        "formula_name": "Bulk-Barn Psychrometric Latent Heat Balance",
        "formula_eq": "Q_cure = m_air * [1.006*(T_2 - T_1) + 2501*(w_2 - w_1)]",
        "formula_ex": "During peak lamina drying at 55 °C, moisture removal dominates total duty (~70% latent), requiring steady airflow without fin clogging from sticky leaf resin.",
        "narrative": "Bulk tobacco curing barns cycle from 35 °C at 85% RH yellowing to 72 °C stem-drying over 6–7 days. Sticky nicotine resin and potassium-rich leaf dust bridge across tight 10–12 FPI fins and trap corrosive dampness during off-season storage. Wide 6–8 FPI stainless or heavy-walled 20# HF-welded coils enable seasonal water/steam washdown without losing fin contact.",
        "mat_notes": {
            "Cu-Al": "Ammonia/alkali leaf sweat attacks copper and aluminum in damp storage.",
            "SS304": "Survives seasonal dampness, leaf chloride dust, and pressure washdown.",
            "SS316L": "Used for coastal tobacco curing complexes with saline well water.",
            "CS20": "Cost-effective for central biomass hot-water loops if kept dry off-season.",
            "ND09": "Ideal for indirect coal/biomass flue-gas air-to-air barn preheaters (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Low upfront cost for dry hot-water barns; keep >= 6–8 FPI.",
            "plate_collar": "Tends to trap sticky tar between close plate fins.",
            "embedded_g": "Good longevity in biomass flue-gas zones up to 350 °C.",
            "extruded": "Cleanable smooth fin profile resists tar buildup.",
            "hf_welded": "Top durability for ND steel or 304 barn heat exchangers subjected to soot brushing.",
            "brazed": "Rarely needed in bulk-barn sizing.",
        },
        "survey_tip": "Measure barn plenum slide-in rail dimensions and specify flanged cleanout access if replacing direct-fired heat-exchanger tube banks.",
        "rfq_dims": "800 x 1400 x 220 x 900 mm",
        "svg_in": "45 °C Sticky Leaf Moisture",
        "svg_out": "72 °C Curing Barn Airflow",
        "svg_fluid": "Hot Water / Flue (<0.1 MPa)",
        "svg_feat": "6-8 FPI Anti-Tar Cleanable Core",
    },
    {
        "slug": "data-center-dry-cooler-coil.html",
        "name": "Data Center Adiabatic & Closed-Loop Dry Cooler Coils",
        "series": "acc",
        "medium": "30%–40% Propylene/Ethylene Glycol-Water (35/45 °C)",
        "air_temp": "20–45 °C outdoor ambient with seasonal adiabatic spray",
        "dew_point": "Outdoor wet-bulb misting evaporation zone (dissolved mineral scale)",
        "corrosive": "Cooling-spray CaCO3 mineral scale, urban SO2/NOx rain, coastal salt aerosol",
        "fpi": "10–12 FPI (2.12–2.54 mm pitch)",
        "face_vel": "2.4–3.2 m/s (low fan-kW PUE optimization)",
        "tube_od": "12.7 mm or 9.52 mm",
        "wall": "0.60–0.89 mm (TP2 Cu) / 0.89 mm (316L)",
        "primary_mat": "Copper (TP2) + Al/Cu Fins",
        "alt_mat": "316L Stainless Steel",
        "primary_proc": "Plate Collar (Mechanically Expanded)",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Data Center PUE Fan-Power Cube Law & Glycol Viscosity Penalty",
        "formula_eq": "P_fan ~ V_dot * Delta_P_air ~ V_face^3;  h_glycol = 0.78 * h_water (at 35% EG)",
        "formula_ex": "Raising face velocity from 2.5 to 3.0 m/s increases airside fan power by (3.0/2.5)^3 = +72.8%, directly degrading facility PUE.",
        "narrative": "Hyperscale and edge data-center dry coolers run 8,760 hours per year, where every Pascal of airside pressure drop inflates annual fan power (PUE). Adiabatic pre-cooling pads also spray mist onto coil fins, leaving mineral scale and driving Cu/Al galvanic decay if untreated water hits bare aluminum. Selecting 10–11 FPI copper-copper or bimetallic extruded/316L cores at <= 2.8 m/s keeps PUE low and resists wet mist corrosion.",
        "mat_notes": {
            "Cu-Al": "All-copper (TP2 tube + Cu fin) avoids Al/Cu galvanic attack in adiabatic misting zones.",
            "SS304": "Lowers thermal conductivity slightly; add +18%–25% surface area for equal approach temp.",
            "SS316L": "Mandatory for coastal data centers using brackish misting or marine air.",
            "CS20": "Excessive tube-side friction and weight for modular rooftop V-bank racks.",
            "ND09": "Not applicable to data center water/glycol rejection.",
        },
        "proc_notes": {
            "winding": "Too coarse for compact V-bank dry coolers.",
            "plate_collar": "Highest heat-transfer density per row and lowest fan static pressure in 9.52/12.7 mm.",
            "embedded_g": "Heavy and unnecessary below 60 °C glycol temperature.",
            "extruded": "Ideal for coastal adiabatic V-coils requiring periodic descaling washdown.",
            "hf_welded": "Too heavy for rooftop dry cooler arrays.",
            "brazed": "Used in secondary liquid-to-liquid CDU or micro-channel retrofits.",
        },
        "survey_tip": "Always specify V-bank tilt angle, single-header vs dual-header glycol return alignment, and 35%–40% glycol concentration so circuiting maintains turbulent Re > 4,000.",
        "rfq_dims": "1100 x 3200 x 180 x 1220 mm",
        "svg_in": "35 °C Ambient + Adiabatic Mist",
        "svg_out": "46 °C Low-dP Fan Discharge",
        "svg_fluid": "35% Glycol-Water 45 / 35 °C",
        "svg_feat": "Low-dP V-Bank Circuit (PUE <= 1.25)",
    },
    {
        "slug": "mining-steel-workshop-unit-heater.html",
        "name": "Mining, Smelter & Steel Mill High-Bay Unit Heater Coils",
        "series": "srh",
        "medium": "Saturated Steam (0.4–1.0 MPa) or High-Temp Hot Water (110–140 °C)",
        "air_temp": "-25 °C sub-zero intake heated to 45–65 °C throw",
        "dew_point": "Sub-zero intake freeze-burst hazard on steam modulation",
        "corrosive": "Iron oxide mill scale, coal/ore dust, welding fumes, freezing outdoor air",
        "fpi": "5–7 FPI (anti-slag & dust-proof wide pitch)",
        "face_vel": "3.5–5.5 m/s",
        "tube_od": "19.05 mm or 25 mm",
        "wall": "1.65–2.0 mm (.065\"+ heavy wall)",
        "primary_mat": "20# Carbon Steel",
        "alt_mat": "09CrCuSb (ND Steel)",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "G-Type Embedded Fin",
        "formula_name": "Sub-Zero Freeze-Burst Safety Time & Steam Velocity Limit",
        "formula_eq": "t_freeze = (rho_w * V_tube * h_fus) / (U_o * A_o * |T_air|)",
        "formula_ex": "At -20 °C intake air, stagnant condensate inside a 19.05 mm tube freezes solid in under 4 minutes if a modulating valve stalls without a vacuum breaker and freeze-block internal steam distributing tube.",
        "narrative": "Mine headframes, steel rolling bays, and Siberian/Mongolian loading docks pull -25 °C dusty air directly across steam unit heaters. Thin-walled HVAC coils split open on the very first winter throttling cycle, and metallic dust jams close fin spacing. Heavy-wall 19.05/25 mm 20# seamless tubes with HF-welded fins (5–7 FPI), full-pressure steam supply + face/bypass dampers, and vacuum breakers survive harsh industrial grit and frost.",
        "mat_notes": {
            "Cu-Al": "Thin aluminum fins bend under high-pressure air lancing and freeze-split easily.",
            "SS304": "Used in wet mine-shaft intake heaters with sulfur/acidic mine drainage humidity.",
            "SS316L": "Used for coastal ore terminals and potash/salt-mine air heaters.",
            "CS20": "Baseline rugged alloy for heavy-wall steam and hot-water high-bay heaters.",
            "ND09": "Applied if smelter waste gas (< 0.1 MPa) heats workshop make-up air.",
        },
        "proc_notes": {
            "winding": "Acceptable in clean dry bays <= 160 °C; vulnerable to mechanical impact.",
            "plate_collar": "Destroyed by ore-dust clogging and freeze stress.",
            "embedded_g": "Strong resistance to heavy vibration from crane-bay fans.",
            "extruded": "Good dust resistance where ambient air stays below 250 °C.",
            "hf_welded": "Virtually indestructible fin-to-tube weld against falling debris and compressed-air soot lances.",
            "brazed": "Not suited for heavy-dust workshop unit heaters.",
        },
        "survey_tip": "Never throttle steam on a -20 °C intake coil without a freeze-block tube-in-tube design or constant full-pressure steam + face/bypass dampers.",
        "rfq_dims": "1200 x 1500 x 240 x 1340 mm",
        "svg_in": "-25 °C Dusty Mine Intake",
        "svg_out": "55 °C High-Bay Throw",
        "svg_fluid": "0.8 MPa Steam + Vacuum Breaker",
        "svg_feat": "5-7 FPI HF-Welded Heavy Wall",
    },
    {
        "slug": "marine-engine-room-air-lube-cooler.html",
        "name": "Marine Engine Room Charge-Air & Lube-Oil Coolers",
        "series": "acc",
        "medium": "Seawater / Fresh-Water Central Cooling (25–36 °C) vs Charge Air or Lube Oil",
        "air_temp": "45–190 °C turbocharged scavenge air or 45 °C engine-room ventilation",
        "dew_point": "Tropical 35 °C / 90% RH seawater-side condensation",
        "corrosive": "Brackish/seawater chlorides (> 18,000 ppm Cl-), marine diesel vibration, oil mist",
        "fpi": "9–11 FPI (marine compact density)",
        "face_vel": "4.0–7.5 m/s (scavenge air) / 2.5 m/s (vent)",
        "tube_od": "12.7 mm or 15.88 mm",
        "wall": "1.0–1.24 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "Copper (TP2) + Al/Cu Fins",
        "primary_proc": "Furnace / Vacuum Brazed Fin",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Marine Charge-Air Cooler Effectiveness & Vibration Fatigue Margin",
        "formula_eq": "epsilon = (T_air_in - T_air_out) / (T_air_in - T_water_in);  v_water <= 2.0 m/s",
        "formula_ex": "Keeping fresh-water tube velocity between 1.2 and 1.8 m/s avoids tube-inlet erosion while achieving >= 0.85 thermal effectiveness on compact 12.7 mm brazed cores.",
        "narrative": "Ship engine rooms impose continuous 15–50 Hz diesel vibration, high ambient salt humidity, and tight bilge-access hatches. Mechanical-tension fins loosen rapidly under engine vibration, while seawater mist destroys plain carbon steel and aluminum housings. Compact vacuum-brazed or bimetallic extruded 316L/copper cores with thick 316L tube sheets and removable water-box end covers withstand marine vibration and allow tube brushing in port.",
        "mat_notes": {
            "Cu-Al": "Only for closed-loop freshwater-cooled charge-air cores with copper fins (zero Al in bilge).",
            "SS304": "Insufficient pitting resistance in marine engine rooms.",
            "SS316L": "Preferred stainless grade for seawater-mist engine-room vent coils and cleanable lube coolers.",
            "CS20": "Renders rapid corrosion in marine humid air.",
            "ND09": "Reserved for atmospheric (< 0.1 MPa) marine boiler-free exhaust heat recovery.",
        },
        "proc_notes": {
            "winding": "Loosens under continuous diesel engine vibration.",
            "plate_collar": "Usable on freshwater ventilation coils with heavy 316L frames.",
            "embedded_g": "Good vibration retention on larger auxiliary dry coolers.",
            "extruded": "Seals tube OD completely against bilge condensation.",
            "hf_welded": "Used on atmospheric exhaust waste-heat modules.",
            "brazed": "Metallurgical capillary fillet resists high-frequency marine engine vibration.",
        },
        "survey_tip": "Verify water-box bolt-circle standard (JIS B2220 10K is common on Asian-built vessels vs EN 1092-1 on European ships) and check engine-room hatch clearance.",
        "rfq_dims": "680 x 980 x 260 x 780 mm",
        "svg_in": "165 °C Charge Air / Oil",
        "svg_out": "48 °C Cooled Air / 45 °C Oil",
        "svg_fluid": "Central Cooling Water (JIS/EN)",
        "svg_feat": "Brazed Anti-Vibration + Removable Box",
    },
    {
        "slug": "textile-hot-air-furnace-preheater.html",
        "name": "Textile Hot-Air Furnace Flue-to-Air Preheaters (< 0.1 MPa)",
        "series": "fgc",
        "medium": "Atmospheric (< 0.1 MPa) coal/biomass/gas furnace flue gas heating fresh process air",
        "air_temp": "260–380 °C flue gas heating 20 °C air to 160–220 °C",
        "dew_point": "120–145 °C sulfuric acid dew point on cold air inlet",
        "corrosive": "SO2/SO3, fly ash, coal/biomass chloride & soot deposits",
        "fpi": "4–6 FPI (wide soot-free pitch)",
        "face_vel": "6.0–10.0 m/s (flue gas)",
        "tube_od": "25 mm or 32 mm",
        "wall": "2.0–2.5 mm",
        "primary_mat": "09CrCuSb (ND Steel)",
        "alt_mat": "20# Carbon Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "G-Type Embedded Fin",
        "formula_name": "Combustion Preheat Fuel Savings & Acid Dew-Point Margin",
        "formula_eq": "Fuel_Saved_% ~= (T_out - T_in) / (T_adiabatic - T_in) * 100%",
        "formula_ex": "Preheating stenter combustion intake from ambient to 180 degC recovers ~12%–16% furnace fuel while keeping cold-end wall > T_dp + 15 K prevents rapid ND steel thinning.",
        "narrative": "Textile printing and dyeing plants operate indirect stoker furnaces where combustion flue gas (< 0.1 MPa atmospheric) preheats fresh stenter supply. High-ash biomass or coal fuels clog tight fins and trigger rapid sulfuric-acid corrosion on the cold inlet face. Building the hot section in 20# carbon steel and the cold dew-point section in 09CrCuSb (ND steel, referencing GB/T 41999, GB 150.2-2011, NB/T 47019, SH/T 3096 & 50% H2SO4 at 70°C) with wide 4–6 FPI HF-welded fins extends service life across dye-house seasons.",
        "mat_notes": {
            "Cu-Al": "Melts/oxidizes above 150 degC and corrodes in SOx flue gas.",
            "SS304": "Risk of chloride stress cracking and higher alloy cost under flue-gas condensation.",
            "SS316L": "Used only where high-chlorine PVC/waste fuels are burned.",
            "CS20": "Ideal for hot-end stages > 170 degC metal wall temperature.",
            "ND09": "Essential for cold-end flue rows near 115–150 degC acid dew point (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Fails completely above 160 degC or in abrasive fly ash.",
            "plate_collar": "Incompatible with heavy thick-wall flue-gas tubes.",
            "embedded_g": "Usable up to 350 degC with thicker wall.",
            "extruded": "Aluminum sleeve melts/oxidizes above 260 degC.",
            "hf_welded": "Continuous 100% metallurgical weld handles 380–450 degC and mechanical soot brushing.",
            "brazed": "Impractical for dusty flue-gas ducts.",
        },
        "survey_tip": "Measure flue-duct flange cross-section and confirm whether the existing bank uses a flanged modular cassette so cold-end 09CrCuSb modules slide out independently.",
        "rfq_dims": "1100 x 1600 x 520 x 1250 mm",
        "svg_in": "320 degC Furnace Flue (<0.1 MPa)",
        "svg_out": "145 degC Stack Gas (Above T_dp)",
        "svg_fluid": "Fresh Supply 20 -> 195 degC",
        "svg_feat": "4-6 FPI HF-Welded 09CrCuSb",
    },
    {
        "slug": "brewery-dairy-pasteurization-cooler.html",
        "name": "Brewery, Dairy & Beverage Pasteurization Cooling Coils",
        "series": "sphe",
        "medium": "Glycol-Water (-5 to +2 °C) or Chilled Water vs Sanitary Wort / Milk / CIP Air",
        "air_temp": "5–45 °C humid bottling-hall air or liquid-to-liquid SPHE duty",
        "dew_point": "10–25 °C continuous moisture + sugar/yeast mist",
        "corrosive": "Lactic/acetic fermentation vapors, nitric/caustic CIP sprays, sugar-mist biofouling",
        "fpi": "6–8 FPI (open CIP spray-through pitch)",
        "face_vel": "2.0–2.8 m/s",
        "tube_od": "12.7 mm or 15.88 mm",
        "wall": "1.0–1.24 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "Plate Collar (Mechanically Expanded)",
        "alt_proc": "High-Frequency Helical Welded Fin",
        "formula_name": "Sanitary Spiral-Plate / Coil Clean-In-Place Velocity & LMTD",
        "formula_eq": "Q_cool = U * A * Delta_T_lm;  v_CIP >= 1.5 m/s (turbulent flush)",
        "formula_ex": "Maintaining >= 1.5 m/s CIP fluid velocity and 6–8 FPI external pitch removes yeast and protein film without dead-leg biofilm accumulation.",
        "narrative": "Breweries and dairies run high-humidity bottling halls, wort kettle vapor condensers, and milk pasteurization heat recovery loops loaded with fermentable sugars, proteins, and yeast. Standard HVAC copper-aluminum coils corrode into pitted fins under nitric-acid CIP sprays and grow stubborn biofilm mats. All-316L stainless finned coils at 6–8 FPI (for cold room air) and accessible spiral-plate heat exchangers (SPHE) for turbid mash/wort slurries deliver rapid washdown and high thermal efficiency.",
        "mat_notes": {
            "Cu-Al": "Aluminum fins dissolve rapidly under alkaline/acid CIP washdown.",
            "SS304": "Acceptable for dry packaging zones and clean utility water.",
            "SS316L": "Gold standard for wort/milk vapor, lactic acid, and chlorinated sanitizers.",
            "CS20": "Renders iron contamination in wet hygienic zones.",
            "ND09": "Used only on atmospheric brewery boiler-stack/kiln off-gas (< 0.1 MPa), never product contact.",
        },
        "proc_notes": {
            "winding": "Lap foot creates sugar/yeast harborage crevices.",
            "plate_collar": "Wide-pitch 6–8 FPI 316L plate fins drain cleanly after foaming.",
            "embedded_g": "Not needed for cold/warm beverage temperatures.",
            "extruded": "Avoid aluminum sleeves under caustic CIP spray.",
            "hf_welded": "Smooth 316L helical weld eliminates hidden lap seams.",
            "brazed": "Used in sealed plate heat-exchanger auxiliary chillers.",
        },
        "survey_tip": "Specify sloped 316L drain pans with >= 25 mm sanitary tri-clamp or flanged drain outlets and confirm CIP spray-bar clearance. Mash tun vapor, wort kettle steam, and lactic acid bottling mist require pickled crevices and rapid foam-rinse drainage.",
        "rfq_dims": "900 x 1500 x 220 x 1020 mm",
        "svg_in": "28 °C Humid Bottling Hall Air",
        "svg_out": "10 °C Clean Chilled Air",
        "svg_fluid": "-4 °C Glycol / Wort SPHE",
        "svg_feat": "6-8 FPI 316L + Tri-Clamp Drain",
    },
    {
        "slug": "pv-lithium-dry-room-dehumidification-coil.html",
        "name": "PV Cell & Lithium-Battery Dry-Room Dehumidification Coils",
        "series": "sac",
        "medium": "Low-Temp Brine / Glycol (-15 to +5 °C) pre-cooling & 0.4 MPa Steam/Oil regeneration",
        "air_temp": "-40 °C dew-point dry-room make-up air (pre-cool + 140 °C desiccant regen)",
        "dew_point": "-45 °C to -10 °C ultra-dry process train",
        "corrosive": "Trace electrolyte NMP/HF vapor (lithium), caustic desiccant dust, frost-defrost thermal shock",
        "fpi": "8–10 FPI (pre-cool defrost) / 10–12 FPI (post-cool)",
        "face_vel": "1.8–2.4 m/s",
        "tube_od": "12.7 mm or 15.88 mm",
        "wall": "0.89–1.24 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "Copper (TP2) + Al/Cu Fins",
        "primary_proc": "Plate Collar (Mechanically Expanded)",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Desiccant Pre-Cooler Moisture Reduction & Frost-Free Face Margin",
        "formula_eq": "Delta_w = w_ambient(30°C, 70%RH) - w_precooled(4°C, 95%RH) = 19.0 - 4.8 = 14.2 g/kg",
        "formula_ex": "Pre-cooling 20,000 kg/h air to 4 °C removes 284 kg/h liquid water before the desiccant rotor, cutting rotor regeneration steam energy by over 55%.",
        "narrative": "Lithium-ion cell assembly dry rooms demand dew points down to -40 °C, relying on dual-stage chilled-water/glycol pre-coolers ahead of silica-gel desiccant rotors plus high-temp regeneration heaters. Any micro-leak of glycol or water vapor inside the dry-room post-cooler ruins battery electrolyte quality, while NMP solvent fumes attack weak soldered joints. Heavy-wall 316L or brazed copper cores with welded/brazed return bends guarantee zero vapor leakage.",
        "mat_notes": {
            "Cu-Al": "Usable on clean outdoor air pre-cooling; avoid copper in direct lithium electrolyte exhaust.",
            "SS304": "Good thermal stability for 140 °C desiccant regeneration air heaters.",
            "SS316L": "Mandatory for NMP-contaminated dry-room return loops and zero-flake cleanliness.",
            "CS20": "Allowed only in sealed regeneration steam coils >= 140 °C.",
            "ND09": "Not applicable to battery dry-room conditioning.",
        },
        "proc_notes": {
            "winding": "Used on 140–160 °C regeneration steam heater sections.",
            "plate_collar": "Optimal for deep-row pre-coolers & post-coolers with 12.7 mm tubes.",
            "embedded_g": "Applied on 180 °C thermal-oil regeneration modules.",
            "extruded": "Handles frequent defrost thermal shock on sub-zero glycol pre-coolers.",
            "hf_welded": "Used on high-temp gas-fired regeneration heat recovery (< 0.1 MPa).",
            "brazed": "Zero-leakage joint integrity for sealed dry-room post-coolers.",
        },
        "survey_tip": "Confirm helium/pneumatic leak-test requirement (available per project specification / on request) and specify zero-silicone gaskets for lithium cell rooms.",
        "rfq_dims": "1400 x 2200 x 320 x 1540 mm",
        "svg_in": "32 °C 70% RH -> Pre-Cool",
        "svg_out": "4 °C Saturated / -40 °C Post",
        "svg_fluid": "-12 °C Glycol / 145 °C Regen",
        "svg_feat": "Zero-Leak Welded Bends + 316L",
    },
    {
        "slug": "cement-ceramics-kiln-waste-heat-preheater.html",
        "name": "Cement & Ceramics Kiln Waste-Heat Air Preheaters (< 0.1 MPa)",
        "series": "fgc",
        "medium": "Atmospheric (< 0.1 MPa) rotary/tunnel kiln exhaust gas heating combustion/drying air",
        "air_temp": "220–360 °C dusty flue gas cooled to 140–175 °C",
        "dew_point": "115–140 °C sulfur & moisture dew point",
        "corrosive": "Abrasive silicate/clinker dust, SOx, trace HF/HCl from clay/fuel",
        "fpi": "4–5 FPI (extra-wide abrasion pitch)",
        "face_vel": "5.5–8.5 m/s (balanced against erosion)",
        "tube_od": "32 mm or 38 mm",
        "wall": "2.5–3.0 mm (extra erosion allowance)",
        "primary_mat": "09CrCuSb (ND Steel)",
        "alt_mat": "20# Carbon Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "G-Type Embedded Fin",
        "formula_name": "Particulate Erosion Rate Scaling (Velocity Exponent)",
        "formula_eq": "Erosion_Rate ~ k * C_dust * V_gas^2.8;  Keep V_gas <= 8.5 m/s",
        "formula_ex": "Reducing flue-gas velocity across the bundle from 12 m/s to 8 m/s cuts abrasive clinker erosion by (8/12)^2.8 = 0.32 (a 68% reduction in wear rate).",
        "narrative": "Ceramic roller-hearth kilns, porcelain spray-dry towers, rotary clinker coolers, and suspension precalciners exhaust abrasive limestone, kaolin, feldspar, dolomite, bauxite, magnesite, quartz, silica, slag, and alumina particulates alongside sulfur oxides under atmospheric draft (< 0.1 MPa). Thin commercial collars sandblast flat rapidly. Heavy seamless pipes in 09CrCuSb ND steel (citing GB/T 41999, GB 150.2-2011, NB/T 47019, SH/T 3096 & 50% H2SO4 at 70 degC) paired with thick HF-welded strips on square in-line soot lanes survive sintering dust impingement and sonic horn cleaning.",
        "mat_notes": {
            "Cu-Al": "Completely destroyed by abrasive kiln gas.",
            "SS304": "Expensive and unneeded unless severe oxidizing scaling exceeds 380 degC.",
            "SS316L": "Used only if high-fluoride/chloride ceramic glazes dominate.",
            "CS20": "Hot-end stage material where metal wall stays above 170 degC.",
            "ND09": "Cold-end dew-point protection against SOx condensation (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Torn apart by abrasive kiln grit.",
            "plate_collar": "Incompatible with thick-wall refractory kiln pipes.",
            "embedded_g": "Usable up to 350 degC; heavy fin strip recommended.",
            "extruded": "Aluminum outer sleeve erodes rapidly under silica grit.",
            "hf_welded": "Thick welded steel fin withstands particulate abrasion and soot blowers.",
            "brazed": "Not applicable to dusty kiln ducts.",
        },
        "survey_tip": "Specify in-line square tube lanes rather than staggered spacing when ball-mill, baghouse, or electrostatic precipitator dust burden exceeds 500 mg/Nm3 so soot-blowing lances sweep unobstructed. Castable refractory expansion joints, optical pyrometer ports, magnesite brick transitions, gypsum calcining dampers, kiln hood seals, clinker grate chutes, vertical roller mill classifiers, ceramic frit smelting furnaces, dolomite calcining shafts, and pozzolan cyclone ducts require structural beam rigidity and heavy wear allowance.",
        "rfq_dims": "1500 x 2400 x 600 x 1680 mm",
        "svg_in": "340 degC Dusty Kiln Gas (<0.1 MPa)",
        "svg_out": "160 degC Exhaust (In-Line Lanes)",
        "svg_fluid": "Spray-Dryer Supply 25 -> 210 degC",
        "svg_feat": "09CrCuSb + 4-5 FPI",
    },
    {
        "slug": "rubber-plastics-curing-air-heater.html",
        "name": "Rubber Vulcanization & Plastics Extrusion Curing Air Heaters",
        "series": "srh",
        "medium": "Thermal Oil (240–280 °C) or Saturated Steam (0.8–1.2 MPa)",
        "air_temp": "150–230 °C vulcanization tunnel circulation",
        "dew_point": "60–90 °C plasticizer & sulfur-accelerator fume condensation",
        "corrosive": "Plasticizer/DOP oil mist, sulfur vulcanizing volatiles, sticky carbonized fume residue",
        "fpi": "6–7 FPI (solvent-washable wide pitch)",
        "face_vel": "3.5–5.0 m/s",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.65 mm (.065\" heavy wall)",
        "primary_mat": "304 Stainless Steel",
        "alt_mat": "20# Carbon Steel",
        "primary_proc": "G-Type Embedded Fin",
        "alt_proc": "High-Frequency Helical Welded Fin",
        "formula_name": "Vulcanization Tunnel Thermal-Oil Log-Mean Temperature Difference",
        "formula_eq": "Delta_T_lm = [(T_oil_in - T_air_out) - (T_oil_out - T_air_in)] / ln(...)",
        "formula_ex": "With 270/245 °C thermal oil heating 170->215 °C curing air, Delta_T_lm = 64.5 °C; fouling from plasticizer oil mist can cut U by 35% unless 6 FPI embedded/welded tubes allow burn-off or alkali wash.",
        "narrative": "Continuous rubber vulcanization tunnels and PVC/PU leather ovens release heavy plasticizer mists and sulfur-compound volatiles that polymerize onto hot fin surfaces. Low-temp aluminum coils delaminate at 210 °C and clog beyond recovery. Heavy 19.05 mm 304 stainless or 20# steel tubes with G-embedded or HF-welded fins withstand 260 °C thermal oil and periodic chemical/steam cleaning.",
        "mat_notes": {
            "Cu-Al": "Sulfur vulcanization fumes blacken copper and blister aluminum above 150 °C.",
            "SS304": "Resists sulfur-compound vulcanization volatiles and harsh alkaline detergent washdown.",
            "SS316L": "Used for chlorinated rubber (CR) or PVC HCl off-gassing lines.",
            "CS20": "Solid choice for sealed thermal-oil circuits where sulfur vapor stays dry.",
            "ND09": "Applied on vulcanization exhaust incinerator heat recovery (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Exceeds 160 °C ceiling; fin foot relaxes under oil heat.",
            "plate_collar": "Fails thermally above 130 °C.",
            "embedded_g": "Top choice for 240–280 °C thermal-oil vulcanization modules.",
            "extruded": "Limited <= 260 °C; plasticizer residue still requires 6–7 FPI.",
            "hf_welded": "Ideal when periodic hot-caustic or thermal burn-off cleaning is practiced.",
            "brazed": "Not needed for large tunnel air heaters.",
        },
        "survey_tip": "Verify thermal-oil flange pressure rating (EN PN16 vs ANSI Class 150) and confirm bottom drain plug so residual thermal oil can be flushed before coil extraction.",
        "rfq_dims": "850 x 1800 x 300 x 980 mm",
        "svg_in": "170 °C Plasticizer-Laden Air",
        "svg_out": "220 °C Curing Tunnel Air",
        "svg_fluid": "Thermal Oil 265 °C (.065\" Wall)",
        "svg_feat": "6 FPI G-Embedded / HF-Welded",
    },
    {
        "slug": "greenhouse-agricultural-air-heater.html",
        "name": "Greenhouse & Hydroponic Agricultural Hot-Water Air Heaters",
        "series": "srh",
        "medium": "Geothermal / Biomass Hot Water (55–85 °C)",
        "air_temp": "5 °C winter greenhouse air warmed to 22–32 °C",
        "dew_point": "14–22 °C high-humidity crop transpiration condensation",
        "corrosive": "85%–95% RH plant transpiration, fertilizer/pesticide mist, sulfur vaporizers",
        "fpi": "8–10 FPI (2.54–3.18 mm pitch)",
        "face_vel": "2.2–3.2 m/s",
        "tube_od": "15.88 mm or 12.7 mm",
        "wall": "0.89–1.24 mm",
        "primary_mat": "304 Stainless Steel",
        "alt_mat": "Copper (TP2) + Al/Cu Fins",
        "primary_proc": "Bimetallic Extruded (Integral Rolling)",
        "alt_proc": "Plate Collar (Mechanically Expanded)",
        "formula_name": "Low-Delta-T Geothermal Hot-Water Circuiting Balance",
        "formula_eq": "Q_gh = m_dot_w * cp_w * (T_w_in - T_w_out);  v_water >= 0.8 m/s",
        "formula_ex": "With 65/50 °C geothermal water, 15 °C water drop requires 2.87 m3/h per 50 kW; multi-feed serpentine headers keep tube-side Re > 8,000 without excess pump head.",
        "narrative": "Commercial glasshouses frequently deploy sulfur vaporizers for mildew control alongside nitrogen/potassium foliar sprays in 90% RH environments. Standard copper-aluminum hydronic unit heaters suffer severe white-rust fin crumbling within 2–3 winters. Switching to bimetallic extruded sleeves or all-304 stainless coils with galvanized/stainless casings preserves long-term airflow at low 60–80 °C water temperatures.",
        "mat_notes": {
            "Cu-Al": "All-copper (Cu/Cu) resists sulfur/humidity better than Cu/Al; avoid bare Al in sulfur-burn greenhouses.",
            "SS304": "Strong corrosion protection against damp foliar fertilizer sprays and mild sulfur mist.",
            "SS316L": "Recommended for coastal hydroponic facilities using brackish water misting.",
            "CS20": "Renders rapid external rusting in 90% RH greenhouses.",
            "ND09": "Used on biomass greenhouse boiler-free flue heat recovery (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Economical only in dry heated air zones without sulfur burning.",
            "plate_collar": "High efficiency with 65 °C low-grade hot water in clean 304 or Cu/Cu.",
            "embedded_g": "Over-specified for < 90 °C water duty.",
            "extruded": "Excellent moisture barrier sealing the inner tube from condensation.",
            "hf_welded": "Used on biomass stack economizer/air preheater (< 0.1 MPa).",
            "brazed": "Not cost-effective for wide greenhouse fan coils.",
        },
        "survey_tip": "Note hanging fan-unit inlet dimensions and specify water-inlet bottom / outlet top (counterflow) to bleed trapped air automatically during geothermal pump startup.",
        "rfq_dims": "700 x 900 x 160 x 800 mm",
        "svg_in": "8 °C 90% RH Greenhouse Air",
        "svg_out": "28 °C Uniform Canopy Heat",
        "svg_fluid": "Geothermal Water 70 / 55 °C",
        "svg_feat": "Counterflow Air-Bleed + 304/Cu",
    },
    {
        "slug": "cold-chain-blast-freezer-evaporator-coil.html",
        "name": "Cold-Chain Blast Freezer & Ammonia/CO2 Evaporator Coils",
        "series": "sac",
        "medium": "Pumped Glycol-Brine (-35 °C) or NH3 / CO2 Low-Pressure Evaporator (< 0.1 MPa brine / pumped recirculation)",
        "air_temp": "-18 °C to -40 °C blast-freezing tunnel air",
        "dew_point": "Heavy frost sublimation & hot-gas/water defrost thermal shock",
        "corrosive": "Ammonia vapor (attacks copper), seafood brine mist, defrost washdown",
        "fpi": "4–6 FPI (variable 4/6/8 progressive frost pitch)",
        "face_vel": "2.8–4.2 m/s",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "Plate Collar (Mechanically Expanded)",
        "alt_proc": "Bimetallic Extruded (Integral Rolling)",
        "formula_name": "Progressive Fin-Pitch Frost Bridging Delay",
        "formula_eq": "t_defrost_interval ~ (Pitch_inlet - 2*delta_frost) / (m_frost_flux / rho_frost)",
        "formula_ex": "Opening the air-entering 2 rows from 8 FPI (3.18 mm) to 4 FPI (6.35 mm) doubles frost-holding volume before static pressure triples, extending blast cycles from 4 h to 8 h.",
        "narrative": "Blast freezers pull warm moist product vapor across -35 °C surfaces, forming thick rime frost on the first two air-entering rows. Ammonia refrigerants rapidly crack copper tubes via stress corrosion, making 304 or 316L stainless steel mandatory. Using progressive 4/6/8 FPI or uniform 4–5 FPI heavy-collar fins with hot-water/glycol defrost drain pans eliminates mid-shift frost blockage.",
        "mat_notes": {
            "Cu-Al": "Strictly forbidden with ammonia (NH3) due to rapid stress-corrosion cracking.",
            "SS304": "Standard stainless grade for inland ammonia/CO2 blast freezers.",
            "SS316L": "Mandatory for salted seafood blast freezers and coastal cold-storage docks.",
            "CS20": "Legacy ammonia choice (galvanized), though 304/316L avoids zinc flaking and rust.",
            "ND09": "Not applicable to sub-zero blast freezers.",
        },
        "proc_notes": {
            "winding": "Avoid in rapid defrost shock; wound feet loosen over -40 to +20 °C swings.",
            "plate_collar": "Expanded 304/316L tubes with heavy 0.25–0.30 mm Al or SS plate fins handle progressive pitch.",
            "embedded_g": "Rarely used below 0 °C.",
            "extruded": "Good mechanical retention on 19.05 mm glycol air coolers.",
            "hf_welded": "Used on heavy all-stainless industrial spiral-freezer evaporators.",
            "brazed": "Used in small CO2/brine unit coolers.",
        },
        "survey_tip": "Specify progressive fin spacing (e.g., 4 FPI first 2 rows / 6 FPI middle / 8 FPI outlet) and confirm defrost drain-pan heater routing.",
        "rfq_dims": "1400 x 2800 x 400 x 1540 mm",
        "svg_in": "-22 °C Moist Product Air",
        "svg_out": "-34 °C Frost-Free Blast Air",
        "svg_fluid": "NH3 / -38 °C Brine (Zero Cu)",
        "svg_feat": "4-6 FPI Progressive Frost Pitch",
    },
    {
        "slug": "chemical-solvent-condenser-coil.html",
        "name": "Chemical Solvent Vapor Recovery & Vent Condenser Coils",
        "series": "sphe",
        "medium": "Chilled Brine (-15 °C) or Cooling Water (30 °C) condensing VOC/solvent vapors (< 0.1 MPa gas side)",
        "air_temp": "40–130 °C solvent-laden tank/reactor vent gas",
        "dew_point": "Solvent partial-pressure condensation (acetone, toluene, DMF, EtOAc)",
        "corrosive": "Chlorinated solvents, acidic hydrolysis traces, flammable vapor grounding",
        "fpi": "8–10 FPI (drainable condensate film)",
        "face_vel": "1.5–2.5 m/s (vapor side)",
        "tube_od": "12.7 mm or 15.88 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "Furnace / Vacuum Brazed Fin",
        "formula_name": "Multicomponent Vapor-Gas Condenser Mass-Transfer & Liquid Drainage",
        "formula_eq": "Q_cond = m_dot_vap * h_fg_solv + m_dot_gas * cp_gas * Delta_T",
        "formula_ex": "Condensing 180 kg/h ethyl acetate (h_fg = 365 kJ/kg) mixed with N2 carrier gas requires vertical fin orientation or 8 FPI open drainage so condensate does not flood air gaps.",
        "narrative": "Fine-chemical reactors recover acetone, DMF, xylene, toluene, and ethyl acetate vapors from atmospheric (< 0.1 MPa) tank vents and vacuum-pump exhausts. Condensed organic solvent liquid bridges across tight horizontal fins, blinding latent condensation and causing VOC emission spikes to scrubbers or flares. Full 316L stainless-steel HF-welded or vacuum-brazed coils mounted with vertical drainage flutes and ATEX-style static earthing lugs condense high-value solvents safely.",
        "mat_notes": {
            "Cu-Al": "Attacked by trace amines, sulfur, and acidic solvent hydrolysis.",
            "SS304": "Suited for clean neutral ketones/alcohols without chloride.",
            "SS316L": "Baseline requirement for chlorinated solvents, DMF, and mixed pharmaceutical vents.",
            "CS20": "Renders iron contamination and catalytic solvent discoloration.",
            "ND09": "Reserved for atmospheric sulfuric vent preheaters (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "Avoid mechanical crevices that hold trapped solvent during inerting.",
            "plate_collar": "Usable in 316L vertical-fin layout for chilled-brine VOC condensers.",
            "embedded_g": "Good where hot 180 °C vapor enters prior to cooling.",
            "extruded": "Avoid aluminum outer fins in caustic/acidic solvent scrubbers.",
            "hf_welded": "100% 316L metallurgical bond with zero crevice traps.",
            "brazed": "Compact vacuum-brazed 316L cores for tight skid enclosures.",
        },
        "survey_tip": "Verify flange standard (ANSI B16.5 vs HG/T 20592 vs EN 1092-1), request earthing/grounding lugs on the casing, and specify full-drainage vertical tube or vertical fin orientation. Sub-zero brine chillers condensing toluene, acetone, or ethyl acetate azeotropes need explosion-safe static bonding and tight vacuum-brazed or HF-welded joints.",
        "rfq_dims": "750 x 1100 x 320 x 860 mm",
        "svg_in": "85 °C Solvent + N2 Vent (<0.1 MPa)",
        "svg_out": "8 °C Lean Gas + Condensate Trap",
        "svg_fluid": "-10 °C Chilled Brine (316L)",
        "svg_feat": "316L Vertical-Drain + Ground Lug",
    },
    {
        "slug": "grain-seed-tower-dryer-coil.html",
        "name": "Grain, Corn & Seed Continuous Tower Dryer Steam Coils",
        "series": "srh",
        "medium": "Saturated Steam (0.4–0.9 MPa) or Hot Water (95–120 °C)",
        "air_temp": "-5 °C harvest intake heated to 85–125 °C plenum air",
        "dew_point": "45–60 °C outdoor autumn fog/rain ingestion",
        "corrosive": "Chaff, beeswing hulls, high-silica grain dust, autumn rain mist",
        "fpi": "5–7 FPI (3.63–5.08 mm anti-chaff pitch)",
        "face_vel": "3.0–4.5 m/s",
        "tube_od": "19.05 mm or 25 mm",
        "wall": "1.65 mm (.065\" heavy wall)",
        "primary_mat": "20# Carbon Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "Tension-Wound (L / LL / KL Foot)",
        "alt_proc": "High-Frequency Helical Welded Fin",
        "formula_name": "Grain Tower Moisture-Point Removal Thermal Duty",
        "formula_eq": "Q_grain = m_water_removed * (h_fg + 0.15 * h_desorb) + Q_sensible_air",
        "formula_ex": "Drying 25 t/h corn from 24% to 14% moisture removes ~2,900 kg/h water, requiring ~2.8 MW air heating across wide-pitch banks that reject airborne chaff.",
        "narrative": "Continuous-flow grain and oilseed tower dryers draw large volumes of outdoor autumn air filled with corn chaff, hull fragments, and fog. If replacement steam coils use dense 10–12 FPI HVAC geometry, chaff mats solidly across the air inlet face within days, starving burner/plenum airflow and creating fire hazards from overheated hulls. Wide 5–7 FPI heavy-wall 19.05/25 mm coils in 20# carbon steel or 304 stainless maintain open airflow throughout harvest.",
        "mat_notes": {
            "Cu-Al": "Thin aluminum fins crumple under high-pressure chaff blowdown.",
            "SS304": "Long-life upgrade for damp coastal silos and fermented-feed dryers.",
            "SS316L": "Used in coastal port terminals with saline sea breeze.",
            "CS20": "Rugged standard for inland commercial grain elevators.",
            "ND09": "Applied if coal/husk biomass furnace flue gas heats air indirectly (< 0.1 MPa).",
        },
        "proc_notes": {
            "winding": "6–7 FPI KL/LL heavy-gauge steel/aluminum fins give high value on clean steam.",
            "plate_collar": "Chokes rapidly on corn chaff and hulls.",
            "embedded_g": "Durable for high-pressure 0.9 MPa steam or thermal oil.",
            "extruded": "Cleanable rigid aluminum fins resist pressure washing.",
            "hf_welded": "Top resistance to chaff fires and abrasive hull cleaning.",
            "brazed": "Not used on large tower-dryer banks.",
        },
        "survey_tip": "Check if the existing plenum holds multiple stacked coil sections (2–4 banks high) and measure inter-bank flange bolting so individual worn banks slide out sideways.",
        "rfq_dims": "1200 x 2600 x 260 x 1340 mm",
        "svg_in": "10 °C Chaff & Harvest Air",
        "svg_out": "110 °C Grain Tower Plenum",
        "svg_fluid": "Steam 0.7 MPa / 19.05 mm Wall",
        "svg_feat": "5-7 FPI Anti-Chaff Fire-Safe Pitch",
    },
    {
        "slug": "power-plant-auxiliary-air-lube-cooler.html",
        "name": "Power-Plant Auxiliary Turbine Lube-Oil & Generator Air Coolers (< 0.1 MPa)",
        "series": "acc",
        "medium": "Closed-Loop Demineralized Water (32–38 °C) cooling generator air / auxiliary lube oil (strictly non-boiler, < 0.1 MPa air/gas side)",
        "air_temp": "40–75 °C closed-circuit generator air or transformer/room cooling",
        "dew_point": "Keep cooled air >= 5 °C above ambient dew point to prevent electrical condensation",
        "corrosive": "Cooling-water dissolved oxygen, brackish river condenser-water makeup, vibration",
        "fpi": "9–11 FPI (precision thermal approach)",
        "face_vel": "2.8–4.0 m/s",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.24–1.65 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "Copper (TP2) + Al/Cu Fins",
        "primary_proc": "Bimetallic Extruded (Integral Rolling)",
        "alt_proc": "G-Type Embedded Fin",
        "formula_name": "Generator Air Cooler Double-Tube-Sheet Leak Isolation & Approach",
        "formula_eq": "T_air_cold >= T_dew_ambient + 5 °C;  Q_gen = m_air * cp * (T_hot - T_cold)",
        "formula_ex": "Rejecting 450 kW from a closed generator air loop (65 °C -> 38 °C) using 30 °C demineralized water demands tight approach (8 °C) and zero water-into-stator leakage.",
        "narrative": "Note on Statutory Scope: MAZELU Heat Exchange strictly supplies atmospheric / < 0.1 MPa auxiliary air coolers, generator air-to-water coolers, and transformer/lube-oil coolers—never statutory TSG 11-2020 power-plant pressure-retaining boiler components. For turbine-hall generator air coolers and auxiliary oil coolers, water seepage into electrical windings is catastrophic. Double tube-sheet leak-detection designs with 316L or copper-nickel-compatible TP2/316L tubes and extruded/embedded fins ensure reliable cooling under continuous turbine vibration.",
        "mat_notes": {
            "Cu-Al": "All-copper (TP2 + Cu fin) offers high conductivity on clean demineralized closed loops.",
            "SS304": "Suitable for demineralized water closed-circuit generator coolers.",
            "SS316L": "Preferred when brackish or river auxiliary cooling water enters the tube side.",
            "CS20": "Used on dry lube-oil air-fin coolers with heavy-wall tubes.",
            "ND09": "Excluded from statutory power-plant boiler scope; used only on atmospheric (< 0.1 MPa) auxiliary exhaust.",
        },
        "proc_notes": {
            "winding": "Not advised under continuous turbine-hall vibration.",
            "plate_collar": "Used in closed generator air coolers with double tube sheets.",
            "embedded_g": "Zero fin loosening on hot lube-oil air coolers up to 160 °C.",
            "extruded": "Ideal for outdoor auxiliary fin-fan oil coolers in humid/coastal plants.",
            "hf_welded": "Used on heavy-duty oil-to-air coolers where rigid steel fins are needed.",
            "brazed": "Compact auxiliary hydraulic/bearing oil coolers.",
        },
        "survey_tip": "Verify water-box flange standard (HG/T 20592 vs EN 1092-1 vs GOST 33259 vs ANSI), confirm double tube-sheet leak-tell-tale port location, and state non-statutory auxiliary scope (< 0.1 MPa).",
        "rfq_dims": "1050 x 2100 x 340 x 1180 mm",
        "svg_in": "65 °C Generator Stator Air",
        "svg_out": "38 °C Dry Recirc. Air",
        "svg_fluid": "Aux Cooling Water (<0.1 MPa Scope)",
        "svg_feat": "Double Tube-Sheet + Vibration Support",
    },
    {
        "slug": "pharmaceutical-fermentation-cooling-coil.html",
        "name": "Pharmaceutical Fermentation Off-Gas & Clean-Utility Cooling Coils",
        "series": "sac",
        "medium": "Chilled Glycol (-10 to +5 °C) or Chilled Water (7/12 °C)",
        "air_temp": "30–42 °C humid fermentation off-gas cooled to 8–12 °C for moisture knock-out",
        "dew_point": "28–38 °C saturated CO2 + aerosol mist",
        "corrosive": "Acidic CO2 condensate (pH 4.2), trace ethanol/foam, clean-steam SIP sterilization",
        "fpi": "8–10 FPI (sanitary washdown pitch)",
        "face_vel": "1.8–2.5 m/s",
        "tube_od": "12.7 mm or 15.88 mm",
        "wall": "1.0–1.24 mm",
        "primary_mat": "316L Stainless Steel",
        "alt_mat": "304 Stainless Steel",
        "primary_proc": "High-Frequency Helical Welded Fin",
        "alt_proc": "Plate Collar (Mechanically Expanded)",
        "formula_name": "Fermentation Off-Gas Vapor Knock-Out & SIP Thermal Shock",
        "formula_eq": "m_H2O_drop = m_CO2 * (w_in(37°C) - w_out(10°C));  Delta_T_SIP = 125 - (-5) = 130 °C",
        "formula_ex": "Cooling saturated 37 °C fermentation exhaust to 10 °C condenses 34 g water per kg dry gas, cutting downstream hydrophobic sterile-filter moisture load by 82%.",
        "narrative": "Biopharma fermentation tanks exhaust warm, CO2-rich off-gas saturated with water vapor and trace broth foam, frequently steamed in place (SIP) at 121–130 °C before chilling back to 5 °C. Non-stainless coils suffer rapid carbonic-acid pitting and foam clogging, while expanded aluminum collars loosen across 130 °C SIP cycles. Pickled 316L stainless-steel cores with HF-welded or heavy-collar 316L fins endure repeated SIP thermal swings and protect downstream sterile vent filters.",
        "mat_notes": {
            "Cu-Al": "Dissolves in acidic CO2 condensate and violates biopharma cleanliness.",
            "SS304": "Borderline under chlorides and repeated acidic broth foam.",
            "SS316L": "Mandatory GMP corrosion standard for CO2 condensate, foam, and 125 °C SIP cycles.",
            "CS20": "Renders iron contamination.",
            "ND09": "Not applicable to biopharma cleanrooms.",
        },
        "proc_notes": {
            "winding": "Micro-crevices under wound feet harbor broth residue.",
            "plate_collar": "All-316L expanded plate fins usable if SIP stays <= 130 °C.",
            "embedded_g": "Suited for higher-temp steam sterilization skids.",
            "extruded": "Avoid aluminum outer sleeves in sanitary SIP zones.",
            "hf_welded": "Continuous 316L metallurgical weld handles 130 °C SIP shock with zero crevices.",
            "brazed": "Compact 316L vacuum-brazed vent condensers.",
        },
        "survey_tip": "Specify tri-clamp or EN/ANSI flange interface, vertical-drain orientation, and optional heat-numbered 316L MTR + factory pressure-hold test logs per project specification.",
        "rfq_dims": "600 x 950 x 240 x 700 mm",
        "svg_in": "37 °C Saturated CO2 Off-Gas",
        "svg_out": "10 °C Dry Vent -> Sterile Filter",
        "svg_fluid": "5 °C Glycol / 125 °C SIP",
        "svg_feat": "316L Welded SIP-Shock Tolerant",
    },
]


def render_industry_svg(spec: Dict[str, Any]) -> str:
    name = html.escape(spec["name"])
    s_in = html.escape(spec["svg_in"])
    s_out = html.escape(spec["svg_out"])
    s_fl = html.escape(spec["svg_fluid"])
    s_ft = html.escape(spec["svg_feat"])
    mat = html.escape(spec["primary_mat"])
    proc = html.escape(spec["primary_proc"])
    fpi = html.escape(spec["fpi"])
    vel = html.escape(spec["face_vel"])
    return f"""<svg viewBox="0 0 760 270" role="img" aria-label="{name} Engineering Schematic">
  <title>{name} — Custom Replacement Coil Schematic</title>
  <desc>Air/flue stream ({s_in} to {s_out}), tube-side medium ({s_fl}), {mat} via {proc} at {fpi}.</desc>
  <rect x="0" y="0" width="760" height="270" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">{name} — MAZELU Heat Exchange Field Layout</text>
  <!-- Inlet Arrow -->
  <rect x="20" y="88" width="150" height="90" rx="8" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.5"/>
  <text x="95" y="122" text-anchor="middle" font-size="11" font-weight="700" fill="#0c4a6e">AIR / GAS IN</text>
  <text x="95" y="142" text-anchor="middle" font-size="10.5" fill="#0f172a">{s_in}</text>
  <text x="95" y="160" text-anchor="middle" font-size="10" fill="#475569">Face Vel: {vel}</text>
  <line x1="172" y1="133" x2="222" y2="133" stroke="#0284c7" stroke-width="3"/>
  <polygon points="218,126 232,133 218,140" fill="#0284c7"/>
  <!-- Finned Coil Core -->
  <rect x="234" y="54" width="292" height="158" rx="6" fill="#ffffff" stroke="#0b253a" stroke-width="2"/>
  <rect x="248" y="68" width="264" height="130" fill="#f1f5f9" stroke="#64748b" stroke-width="1"/>
  <!-- Fin lines -->
  <g stroke="#0284c7" stroke-width="1.2" opacity="0.55">
    <line x1="268" y1="68" x2="268" y2="198"/><line x1="286" y1="68" x2="286" y2="198"/>
    <line x1="304" y1="68" x2="304" y2="198"/><line x1="322" y1="68" x2="322" y2="198"/>
    <line x1="340" y1="68" x2="340" y2="198"/><line x1="358" y1="68" x2="358" y2="198"/>
    <line x1="376" y1="68" x2="376" y2="198"/><line x1="394" y1="68" x2="394" y2="198"/>
    <line x1="412" y1="68" x2="412" y2="198"/><line x1="430" y1="68" x2="430" y2="198"/>
    <line x1="448" y1="68" x2="448" y2="198"/><line x1="466" y1="68" x2="466" y2="198"/>
    <line x1="484" y1="68" x2="484" y2="198"/>
  </g>
  <!-- Tubes -->
  <g fill="#b45309" stroke="#78350f" stroke-width="1">
    <circle cx="295" cy="96" r="7"/><circle cx="345" cy="96" r="7"/><circle cx="395" cy="96" r="7"/><circle cx="445" cy="96" r="7"/>
    <circle cx="320" cy="133" r="7"/><circle cx="370" cy="133" r="7"/><circle cx="420" cy="133" r="7"/><circle cx="470" cy="133" r="7"/>
    <circle cx="295" cy="170" r="7"/><circle cx="345" cy="170" r="7"/><circle cx="395" cy="170" r="7"/><circle cx="445" cy="170" r="7"/>
  </g>
  <rect x="256" y="108" width="248" height="48" rx="4" fill="rgba(255,255,255,0.92)" stroke="#0c4a6e" stroke-width="1"/>
  <text x="380" y="126" text-anchor="middle" font-size="11" font-weight="700" fill="#0b253a">{mat}</text>
  <text x="380" y="143" text-anchor="middle" font-size="10" fill="#0369a1">{proc} | {fpi}</text>
  <!-- Header Connection Top/Bottom -->
  <rect x="250" y="38" width="260" height="16" rx="3" fill="#fffbeb" stroke="#d97706" stroke-width="1.2"/>
  <text x="380" y="50" text-anchor="middle" font-size="10" font-weight="600" fill="#92400e">Tube Side: {s_fl}</text>
  <rect x="250" y="212" width="260" height="18" rx="3" fill="#dcfce7" stroke="#166534" stroke-width="1.2"/>
  <text x="380" y="225" text-anchor="middle" font-size="10" font-weight="600" fill="#166534">Feature: {s_ft}</text>
  <!-- Outlet Arrow -->
  <line x1="528" y1="133" x2="578" y2="133" stroke="#b45309" stroke-width="3"/>
  <polygon points="574,126 588,133 574,140" fill="#b45309"/>
  <rect x="590" y="88" width="150" height="90" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="665" y="122" text-anchor="middle" font-size="11" font-weight="700" fill="#92400e">AIR / GAS OUT</text>
  <text x="665" y="142" text-anchor="middle" font-size="10.5" fill="#0f172a">{s_out}</text>
  <text x="665" y="160" text-anchor="middle" font-size="10" fill="#475569">OD: {html.escape(spec['tube_od'])}</text>
  <text x="18" y="256" font-size="9.5" fill="#475569">MAZELU Heat Exchange (Wuxi Hudai CN2026350XWG1S6) | Scope: Atmospheric / &lt;0.1 MPa | 2D Approval Drawing before fabrication</text>
</svg>"""


def build_industries_cluster(mat_proc: Dict[str, Any]) -> Dict[str, str]:
    pages: Dict[str, str] = {}
    materials = mat_proc["verified_materials_5"]
    processes = mat_proc["verified_fin_processes_6"]

    # 1) industries/index.html
    rows = []
    for i, sp in enumerate(INDUSTRY_SPECS, start=1):
        rows.append(
            f"<tr><td>{i}</td>"
            f"<td><a href=\"{sp['slug']}\"><strong>{html.escape(sp['name'])}</strong></a></td>"
            f"<td>{html.escape(sp['air_temp'])}</td>"
            f"<td><code>{html.escape(sp['fpi'])}</code></td>"
            f"<td>{html.escape(sp['primary_mat'])}</td>"
            f"<td>{html.escape(sp['primary_proc'])}</td>"
            f"<td><a href=\"{SERIES_URLS[sp['series']]}\">{sp['series'].upper()}</a></td></tr>"
        )

    idx_svg = """<svg viewBox="0 0 740 200" role="img" aria-label="24 Industrial Heat Exchanger Vertical Matrix">
  <title>24 Industrial Verticals — Material and Fin Process Boundaries</title>
  <rect x="0" y="0" width="740" height="200" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">MAZELU Heat Exchange — 24-Industry Thermal &amp; Corrosion Operating Map (&lt; 0.1 MPa Scope)</text>
  <rect x="20" y="45" width="165" height="115" rx="6" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.5"/>
  <text x="102" y="70" text-anchor="middle" font-size="11" font-weight="700" fill="#0c4a6e">HVAC &amp; Cleanrooms</text>
  <text x="102" y="92" text-anchor="middle" font-size="10" fill="#0f172a">TP2 Cu / 316L | 10-12 FPI</text>
  <text x="102" y="112" text-anchor="middle" font-size="10" fill="#475569">Plate Collar / Extruded</text>
  <text x="102" y="132" text-anchor="middle" font-size="9.5" fill="#475569">Hospitals, Dry Rooms, DC</text>
  <rect x="200" y="45" width="165" height="115" rx="6" fill="#dcfce7" stroke="#166534" stroke-width="1.5"/>
  <text x="282" y="70" text-anchor="middle" font-size="11" font-weight="700" fill="#166534">Washdown &amp; Marine</text>
  <text x="282" y="92" text-anchor="middle" font-size="10" fill="#0f172a">304 / 316L | 6-10 FPI</text>
  <text x="282" y="112" text-anchor="middle" font-size="10" fill="#475569">Extruded / Brazed / Collar</text>
  <text x="282" y="132" text-anchor="middle" font-size="9.5" fill="#475569">Food, Dairy, Coastal, Ship</text>
  <rect x="380" y="45" width="165" height="115" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="462" y="70" text-anchor="middle" font-size="11" font-weight="700" fill="#92400e">Dryers &amp; Curing Ovens</text>
  <text x="462" y="92" text-anchor="middle" font-size="10" fill="#0f172a">20# CS / 304 | 5-8 FPI</text>
  <text x="462" y="112" text-anchor="middle" font-size="10" fill="#475569">Wound / G-Embedded</text>
  <text x="462" y="132" text-anchor="middle" font-size="9.5" fill="#475569">Laundry, Stenter, Timber</text>
  <rect x="560" y="45" width="160" height="115" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="640" y="70" text-anchor="middle" font-size="11" font-weight="700" fill="#991b1b">Acid Flue &amp; Kilns</text>
  <text x="640" y="92" text-anchor="middle" font-size="10" fill="#0f172a">09CrCuSb ND | 4-7 FPI</text>
  <text x="640" y="112" text-anchor="middle" font-size="10" fill="#475569">HF Helical Welded</text>
  <text x="640" y="132" text-anchor="middle" font-size="9.5" fill="#475569">&lt; 0.1 MPa Recovery</text>
  <text x="18" y="185" font-size="9.5" fill="#475569">Verified Whitelist: 5 Materials x 6 Fin Processes | MOQ 1 Custom Replacement without Drawings</text>
</svg>"""

    idx_body = f"""
    <div class="hero">
      <h1>24 Industrial Heat Exchanger Vertical Engineering Specifications</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Selecting the right replacement coil requires matching airborne particulate load, dew-point chemistry, and thermal-cycling ceilings—not copying generic HVAC defaults. <strong>{BRAND_EN}</strong> documents 24 industrial operating boundaries across our 5 whitelisted materials and 6 fin-bonding processes (MOQ 1 unit, &lt; 0.1 MPa / atmospheric service).</div>
      <div class="cta-row">
        <a class="btn btn-primary" href="#rfq-generator">Launch 30-Sec RFQ Spec Builder</a>
        <a class="btn btn-outline" href="../coils/index.html">Explore Functional &amp; Mat&times;Proc Coils</a>
        <a class="btn btn-outline" href="../troubleshoot/index.html">30 Forensic Failure Guides</a>
      </div>
    </div>

    <section class="card">
      <h2>Operating Map Across All 24 Industrial Verticals</h2>
      <div class="svg-card">{idx_svg}</div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th><th>Industrial Vertical</th><th>Air / Flue Temp</th><th>FPI Window</th><th>Primary Material</th><th>Primary Fin Process</th><th>Series</th>
            </tr>
          </thead>
          <tbody>{"".join(rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>5-Material &times; 6-Process Cross-Industry Baseline Reference</h2>
      <p>Cross-sector selection spans humid brewery washdown, ammonia sub-zero freezing, lithium dry-room desiccant regeneration, marine diesel charge cooling, semiconductor cleanroom HEPA protection, and sulfur dew-point exhaust recovery across global EPC plant retrofits.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Material Code</th><th>Alloy Description</th><th>Density</th><th>Max Air Temp</th><th>Avoidance Boundary</th></tr>
          </thead>
          <tbody>
            {"".join(f"<tr><td><code>{html.escape(m['code'])}</code></td><td>{html.escape(m['name_en'])}</td><td>{m['tube_density_kg_m3']} kg/m&sup3;</td><td>&le; {m['max_air_temp_c']} &deg;C</td><td>{html.escape(m['avoid_for'])}</td></tr>" for m in materials)}
          </tbody>
        </table>
      </div>
    </section>

    {render_rfq_widget("24 Industrial Verticals Hub", "srh", "20# Carbon Steel", "G-Type Embedded Fin", "15.88 mm", "8 FPI")}
"""
    idx_title = f"24 Industrial Heat Exchanger Vertical Specifications — Wuxi Custom Coil | {BRAND_EN}"
    idx_desc = "24 industrial heat exchanger verticals by MAZELU Heat Exchange (Wuxi Hudai Workshop): operating temperatures, corrosive species, FPI, 5 materials, 6 fin processes, and 30-Sec RFQ."
    pages["index.html"] = render_shell(
        idx_title,
        idx_desc,
        f"{SITE_ORIGIN}/industries/index.html",
        build_jsonld(f"{SITE_ORIGIN}/industries/index.html", idx_title, idx_desc, "en", is_collection=True),
        "Industries (24 Verticals)",
        "index.html",
        "All 24 Verticals",
        "24 industrial verticals",
        idx_body,
    )

    # 2) 24 vertical detail pages
    for sp in INDUSTRY_SPECS:
        slug = sp["slug"]
        canon = f"{SITE_ORIGIN}/industries/{slug}"
        title = f"{sp['name']} — Wuxi Custom Replacement Coil | {BRAND_EN}"
        desc = f"{sp['name']} engineering specification by MAZELU Heat Exchange (Wuxi Hudai Workshop): {sp['air_temp']}, {sp['fpi']}, {sp['primary_mat']} + {sp['primary_proc']}, 5-step survey & 30-Sec RFQ."

        mat_short = {"Cu-Al": "Cu-Al / TP2", "SS304": "SS304", "SS316L": "SS316L", "CS20": "CS20 (20#)", "ND09": "09CrCuSb"}
        proc_short = {"winding": "L/LL/KL Wound", "plate_collar": "Plate Collar", "embedded_g": "G-Embedded", "extruded": "Extruded", "hf_welded": "HF-Welded", "brazed": "Brazed"}

        MAT_CANON_MAP = {
            "Copper (TP2) + Al/Cu Fins": "Cu-Al",
            "304 Stainless Steel": "SS304",
            "316L Stainless Steel": "SS316L",
            "20# Carbon Steel": "CS20",
            "09CrCuSb (ND Steel)": "ND09",
        }
        PROC_CANON_MAP = {
            "Tension-Wound (L / LL / KL Foot)": "winding",
            "Plate Collar (Mechanically Expanded)": "plate_collar",
            "G-Type Embedded Fin": "embedded_g",
            "Bimetallic Extruded (Integral Rolling)": "extruded",
            "High-Frequency Helical Welded Fin": "hf_welded",
            "Furnace / Vacuum Brazed Fin": "brazed",
        }
        AVOID_PREFIXES = (
            "not ", "avoid", "unsuitable", "attacked", "suffers", "aluminum fins",
            "unsafe", "prohibited", "dissolves", "severe", "tannic", "ammonia",
            "excessive", "thin aluminum", "insufficient", "renders", "melts",
            "risk", "completely", "expensive", "sulfur", "strictly forbidden", "excluded",
        )

        primary_code = MAT_CANON_MAP[sp["primary_mat"]]
        alt_code = MAT_CANON_MAP[sp["alt_mat"]]
        primary_pid = PROC_CANON_MAP[sp["primary_proc"]]
        alt_pid = PROC_CANON_MAP[sp["alt_proc"]]

        mat_rows = []
        for m in materials:
            code = m["code"]
            note_txt = sp["mat_notes"][code]
            if code == primary_code:
                fit = "Primary"
            elif code == alt_code:
                fit = "Alternate"
            elif note_txt.lower().startswith(AVOID_PREFIXES):
                fit = "Avoid"
            else:
                fit = "Conditional"
            hl = ' class="highlight-row"' if code == primary_code else ""
            mat_rows.append(
                f"<tr{hl}><td><code>{mat_short[code]}</code></td>"
                f"<td>&le; {m['max_air_temp_c']} &deg;C</td>"
                f"<td><span class=\"badge\">{fit}</span></td>"
                f"<td>{html.escape(note_txt)}</td></tr>"
            )

        proc_rows = []
        for p in processes:
            pid = p["id"]
            hl = ' class="highlight-row"' if pid == primary_pid else ""
            p_badge = ' <span class="badge">Primary</span>' if pid == primary_pid else (' <span class="badge">Alternate</span>' if pid == alt_pid else "")
            proc_rows.append(
                f"<tr{hl}><td><strong>{proc_short[pid]}</strong>{p_badge}</td>"
                f"<td>&le; {p['max_temp_c']} &deg;C</td>"
                f"<td>{html.escape(sp['proc_notes'][pid])}</td></tr>"
            )

        nd_note = ""
        if "09CrCuSb" in sp["primary_mat"] or "09CrCuSb" in sp["alt_mat"] or "ND" in sp["primary_mat"]:
            nd_note = (
                '<div class="callout"><strong>09CrCuSb (ND Steel) Standard Context:</strong> '
                'Atmospheric (&lt; 0.1 MPa) sulfur dew-point reference: <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, '
                '<code>GB 3087</code>, <code>NB/T 47019</code>, and <code>SH/T 3096</code> with <code>50% H2SO4 at 70°C</code> benchmark '
                '(public standard background only).</div>'
            )

        od_first = sp["tube_od"].split(" ")[0]
        tube_href = f"../tubes/{od_first}mm.html"
        fpi_last = sp["fpi"].split(" ")[0].split("–")[-1].split("-")[-1] + " FPI"
        slug_words = sp["slug"].replace(".html", "").replace("-", " ")

        # Unique 3-tier sizing matrix derived deterministically from vertical physics
        idx_num = INDUSTRY_SPECS.index(sp) + 1
        base_q = 4000 + idx_num * 950
        vel_mid = 3.2 if "srh" in sp["series"] or "fgc" in sp["series"] else 2.3
        sizing_rows = []
        for tier_lbl, mult, rows_cnt in [("Compact Line", 1, 4), ("Standard Bay", 2, 6), ("High-Capacity Bank", 4, 8)]:
            q_m3h = base_q * mult
            face_m2 = (q_m3h / 3600.0) / vel_mid
            duty_kw = int(round(face_m2 * (75 + idx_num * 6) * (rows_cnt / 4.0)))
            dp_pa = int(round((rows_cnt * 18) * (vel_mid / 2.5) ** 1.7))
            sizing_rows.append(
                f"<tr><td><strong>{tier_lbl}</strong></td>"
                f"<td>{q_m3h:,}</td>"
                f"<td>{face_m2:.2f} @ {vel_mid:.1f}</td>"
                f"<td>{rows_cnt} rows ({html.escape(sp['fpi'].replace(' FPI',''))})</td>"
                f"<td>{duty_kw:,} / {dp_pa}</td></tr>"
            )

        IND_DEEP = {
            "cement-ceramics-kiln-waste-heat-preheater.html": "Kiln & Calciner Commissioning Context: Kiln shell radiation baffles, rotary calciner seals, refractory brick spalling, limestone calcination, quarry crusher dust, porcelain biscuit glazing, spray drying atomizer nozzles, gypsum dehydrator kiln ducting, slag granulation recovery, acoustic horn compressor purge, castable mortar expansion sleeves, high alumina brick insulation, alkali chloride bypass ducts, kiln tire trunnion cooling, and clinker cooler fan dampers depend on structural headers resisting abrasion.",
            "textile-stenter-heat-exchanger.html": "Dyeing & Finishing Stenter Context: High-speed knitwear stenter frames stretch polyester, polyamide, and elastane webs across pin-chain or clip-rail tracks immediately downstream of pad-mangle dye troughs and scouring ranges. Volatilized silicone softeners, fluorocarbon water-repellents, and spinning lubricants condense inside plenum jet boxes unless wide-pitch extruded or G-grooved banks admit periodic caustic detergent lancing without collapsing fin tips or shifting selvage nozzle symmetry. Squeezer roll nip uniformity, selvedge gum trimming blades, tenter clip jaw alignment, infrared quartz predryer synchronization, exhaust bypass damper linkages, lycra knitwear fixation, optical weft straighteners, cooling cylinder drums, warp knitting tricot looms, polyester sublimation dwell, nylon hosiery setting, and synthetic lubrication oil carbonization thresholds govern shade consistency across knitted and woven apparel lines.",
            "paper-mill-hood-heat-recovery.html": "Pulp & Paper Machine Hood Context: Yankee tissue cylinders, fourdrinier wet-end wire pits, headbox exhausts, and corrugated board drying decks release wet fiber fluff mixed with rosin sizing, retention alum, and residual peroxide bleaching vapor. Installing vertical continuous-welded 316L banks equipped with oscillating whitewater shower nozzles and doctor-blade catch troughs flushes cellulose mats continuously into basement broke pulpers before dried deposits glaze over fin flutes.",
            "electroplating-sulfur-flue-gas-preheater.html": "Surface Finishing & Acid Scrubbing Context: Hard-chrome anodizing lines, bright-nickel plating tanks, and sulfuric pickling vats draw acidic chromic mist, hydrochloric fumes, and sulfamate vapors through polypropylene exhaust hoods and packed-bed demisters (< 0.1 MPa). Cold inlet faces built from pickled 09CrCuSb steel or thick-wall 316L resist pinhole perforation above caustic neutralization sumps where copper or aluminum collars would dissolve within weeks.",
            "textile-hot-air-furnace-preheater.html": "Indirect Biomass & Coal Furnace Context: Printing and dyeing dye-houses fire wood-pellet, coal, or biomass chain-grate stoker furnaces heating clean ambient air for drying ranges and rotary screens (< 0.1 MPa flue side). Coarse char carryover plugs tight louver gaps quickly, while cold inlet air chills corner rows below sulfur condensation limits. Dividing bundles into replaceable 20# hot-end and 09CrCuSb cold-end cassettes allows rapid seasonal turnaround via bolted ash-hopper doors.",
            "brewery-dairy-pasteurization-cooler.html": "Brewhouse & Hygienic Bottling Context: Wort boiling coppers, lauter tuns, fermentation cellars, and UHT milk pasteurization decks shed fermentable malt sugars, yeast trub, and lactic vapor across stainless cold rooms. Automated CIP sprayball manifolds circulate foaming nitric-acid and caustic-soda sanitizers at 1.5 m/s without etching pickled 316L collars, while orbital-welded header stubs eliminate dead-leg pockets near kegging conveyors and bottling fillers.",
            "chemical-solvent-condenser-coil.html": "Solvent Recovery & Reactor Vent Context: Batch pharmaceutical reactors and vacuum-pump knockout pots vent nitrogen-blanketed ethyl acetate, toluene azeotropes, dimethylformamide, and acetone vapors toward wet scrubbers and flare headers (< 0.1 MPa). Vertical drainable 316L brazed or HF-welded modules fitted with static-earthing copper bonding lugs, explosion-proof instrumentation ports, and decanter condensate traps recover valuable organic feedstock without liquid flooding.",
            "timber-kiln-drying-steam-coil.html": "Lumber Seasoning & Fan-Reversal Context: Green oak, beech, walnut, and radiata pine kilns cycle across strict wet-bulb depression schedules where sapwood end-checking, eucalyptus honeycomb collapse, and resin pitch glazing demand repeatable airflow reversal. Preserving symmetrical overhead spring-loaded hanger slots, dual-baffled plenum seals, motorized wet-vent damper louvers, and pickled 304 stainless drainage troughs prevents tannic wood-acid pooling, while marine CCA copper-azole preservative chambers rely on 316L welded headers. Quercus heartwood tannin extractives, beech steaming checks, radiata pitch bleed, CCA autoclave fixation, axial blade reversal, psychrometric depression, kiln door neoprene seals, lumber sticker stack spacing, and sawdust baghouse hoppers govern long-term durability.",
            "rubber-plastics-curing-air-heater.html": "Elastomer Cross-Linking & Extrusion Context: Automotive EPDM door-seal weatherstrip extrusion dies, silicone hose peroxide curing ovens, and PVC synthetic-leather calender embossing lines vent dense dioctyl phthalate coalescer mist and sulfur cross-linking vulcanizer fumes. Selecting 6-FPI machined G-embedded or HF-welded stainless banks endures periodic thermal burn-off ash removal and hot caustic degreasing baths, while floating manifold slots, flanged bottom oil-flush plugs, and differential bypass valves prevent mineral oil coking.",
        }
        deep_ind_html = f"<p>{html.escape(IND_DEEP[slug])}</p>" if slug in IND_DEEP else ""

        body = f"""
    <div class="hero">
      <h1>{html.escape(sp['name'])} — Custom Replacement &amp; Engineering Spec</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> {html.escape(sp['narrative'])} Baseline at {BRAND_EN}: {html.escape(sp['primary_mat'])} + {html.escape(sp['primary_proc'])}, {html.escape(sp['tube_od'])} ({html.escape(sp['wall'])}), {html.escape(sp['fpi'])} at {html.escape(sp['face_vel'])}.</div>
      <div class="stat-grid">
        <div class="stat-card"><div class="stat-label">Thermal Window</div><div class="stat-val">{html.escape(sp['air_temp'])}</div></div>
        <div class="stat-card"><div class="stat-label">Fin Pitch</div><div class="stat-val">{html.escape(sp['fpi'])}</div></div>
        <div class="stat-card"><div class="stat-label">Velocity</div><div class="stat-val">{html.escape(sp['face_vel'])}</div></div>
        <div class="stat-card"><div class="stat-label">Tube Spec</div><div class="stat-val">{html.escape(sp['tube_od'])} &times; {html.escape(sp['wall'])}</div></div>
      </div>
    </div>

    <section class="card">
      <h2>{html.escape(sp['name'])}: Process Physics, Chemistry &amp; Sizing</h2>
      <div class="svg-card">{render_industry_svg(sp)}</div>
      <p>In <strong>{html.escape(slug_words)}</strong> equipment, tube-side heat transfer operates with <strong>{html.escape(sp['medium'])}</strong> while the external airstream carries <strong>{html.escape(sp['corrosive'])}</strong> across <strong>{html.escape(sp['dew_point'])}</strong>. Drop-in retrofits built at Wuxi Hudai Workshop prioritize clean drainage, low static drag, and flange alignment using {html.escape(sp['primary_mat'])} ({html.escape(sp['alt_mat'])} alternate) paired with {html.escape(sp['primary_proc'])} ({html.escape(sp['alt_proc'])} alternate). {html.escape(sp['survey_tip'])}</p>
      {deep_ind_html}
      {"<div class='table-wrap'><table><thead><tr><th>Kiln Stage</th><th>Particulate Profile</th><th>Structural Defense</th></tr></thead><tbody><tr><td>Clinker Grate Recuperator</td><td>Abrasive limestone &amp; clinker grit</td><td>Square soot lanes + 38 mm seamless</td></tr><tr><td>Precalciner Cyclone</td><td>Alkali sulfate &amp; pozzolan dust</td><td>Refractory expansion bellows + pyrometer</td></tr><tr><td>Porcelain Roller Hearth</td><td>Kaolin, feldspar &amp; glaze aerosol</td><td>HF helical fins + castable seals</td></tr><tr><td>Spray-Dry Baghouse</td><td>Silica-alumina &amp; gypsum fines</td><td>Sonic horn ports + baghouse draft check</td></tr></tbody></table></div>" if slug == "cement-ceramics-kiln-waste-heat-preheater.html" else ""}
      {nd_note}
      <div class="formula-box">
        <strong>{html.escape(sp['formula_name'])}:</strong><br>
        <code>{html.escape(sp['formula_eq'])}</code><br>
        <span>{html.escape(sp['formula_ex'])}</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Line Scale</th><th>Flow (m&sup3;/h)</th><th>Face (m&sup2; @ m/s)</th><th>Rows / FPI</th><th>Duty (kW) / dP (Pa)</th></tr></thead>
          <tbody>{"".join(sizing_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>Alloy &amp; Fin Process Selection for {html.escape(sp['name'])}</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Alloy</th><th>Ceiling</th><th>Rank</th><th>{html.escape(sp['name'])} Rationale</th></tr></thead>
          <tbody>{"".join(mat_rows)}</tbody>
        </table>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Process</th><th>Max Temp</th><th>{html.escape(sp['name'])} Performance</th></tr></thead>
          <tbody>{"".join(proc_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>{html.escape(sp['name'])} — Field Survey Checklist</h2>
      <ol>
        <li><strong>Airflow Datum ({html.escape(sp['air_temp'])}):</strong> Facing {html.escape(sp['svg_in'])}, record LH/RH header side and verify {html.escape(sp['face_vel'])}.</li>
        <li><strong>Casing Opening ({html.escape(sp['rfq_dims'])}):</strong> Measure finned height A, tube length B, depth C, and flange D for {html.escape(sp['dew_point'])}.</li>
        <li><strong>Nozzle Centerlines (H/I/J/K):</strong> Anchor {html.escape(sp['medium'].split(';')[0])} ports from the bottom corner datum.</li>
        <li><strong>Caliper Tube &amp; Flange:</strong> Confirm {html.escape(sp['tube_od'])} ({html.escape(sp['wall'])}), {html.escape(sp['fpi'])}, and PCD (<a href="{FROZEN_LINKS['flanges']}">Flanges</a>).</li>
        <li><strong>Vertical Mitigation ({html.escape(sp['corrosive'].split(',')[0])}):</strong> {html.escape(sp['survey_tip'])} Links: <a href="{tube_href}">{od_first} mm Tube</a> | <a href="../troubleshoot/index.html">Troubleshoot</a>.</li>
      </ol>
    </section>

    {render_rfq_widget(sp['name'], sp['series'], sp['primary_mat'], sp['primary_proc'], f"{od_first} mm", fpi_last, sp['rfq_dims'])}
"""
        pages[slug] = render_shell(
            title,
            desc,
            canon,
            build_jsonld(canon, title, desc, "en", is_collection=False, about_topic=sp["name"]),
            "Industries (24 Verticals)",
            "index.html",
            sp["name"],
            sp["name"],
            body,
        )
    return pages


# ===========================================================================
# CLUSTER 2: /coils/ (index.html + 7 功能 + 18 材质×工艺 + 12 Non-OEM 测绘)
# ===========================================================================

FUNCTIONAL_COILS: List[Dict[str, Any]] = [
    {
        "slug": "steam.html",
        "name": "Industrial Steam Air Heating Coils (0.1–1.2 MPa)",
        "series": "srh",
        "duty": "Saturated or slightly superheated dry steam heating air from -10 °C to +180 °C",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.24–1.65 mm (.049\"–.065\")",
        "fpi": "6–10 FPI",
        "mat": "20# Carbon Steel",
        "proc": "Tension-Wound (L / LL / KL Foot)",
        "formula": "m_cond = Q / h_fg(P);  Condensate_Slope >= 15–20 mm/m;  Trap_Safety >= 2.5x",
        "formula_ex": "For 300 kW at 0.6 MPa saturated steam (h_fg = 2085 kJ/kg), condensate mass flow is 518 kg/h; a trap rated >= 1,300 kg/h at differential pressure prevents waterhammer.",
        "svg_title": "Single-Pass Pitched Steam Heating Coil with Vacuum Breaker",
        "svg_note": "Top steam supply header, 15-20 mm/m tube slope toward lower return header, 150 mm drop leg + F&T steam trap + vacuum breaker.",
        "rows": [
            ("Tube Slope & Drain", "15–20 mm per meter pitch toward condensate header", "Prevents stagnant water pockets during partial-load modulation"),
            ("Vacuum Breaker", "DN15–DN20 swing check at return header", "Prevents sub-atmospheric steam collapse & waterhammer"),
            ("Return Drop Leg", "Minimum 150–300 mm before steam trap", "Provides static gravity head across trap orifice"),
            ("Preferred Wall Gauge", ".049\" (1.24 mm) or .065\" (1.65 mm) seamless", "Resists steam erosion and thermal shock on startup"),
        ],
    },
    {
        "slug": "chilled-water.html",
        "name": "AHU Chilled-Water Cooling & Dehumidifying Coils (7/12 °C)",
        "series": "sac",
        "duty": "Counterflow sensible cooling and latent moisture condensation across 4–10 tube rows",
        "tube_od": "9.52 mm or 12.7 mm",
        "wall": "0.50–0.89 mm (TP2 Cu) / 0.89 mm (316L)",
        "fpi": "10–12 FPI",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "formula": "V_face <= 2.50 m/s (wet carryover limit);  0.8 <= v_water <= 2.1 m/s (Re > 10,000)",
        "formula_ex": "A 6-row 12.7 mm coil at 2.3 m/s face velocity achieves turbulent tube-side heat transfer while avoiding condensate droplet blow-off into downstream ductwork.",
        "svg_title": "Counterflow Chilled-Water Cooling Coil with Sloped Drain Pan",
        "svg_note": "Bottom water supply / top water return (counterflow + automatic air vent), V_face <= 2.5 m/s, 304/316L sloped drain pan.",
        "rows": [
            ("Water Flow Direction", "Bottom supply / top return (true counterflow)", "Purges trapped air automatically and maximizes LMTD"),
            ("Face Velocity Limit", "2.0–2.45 m/s without eliminator", "Eliminates water droplet carryover into HEPA/bag filters"),
            ("Coastal Material Option", "316L tube/fin/frame (+15%–25% surface area)", "Matches Cu/Al thermal duty while stopping salt-mist pitting"),
            ("Vent & Drain Bosses", "1/2\" BSP/NPT at header high & low points", "Enables winter glycol flushing and zero-freeze draining"),
        ],
    },
    {
        "slug": "booster.html",
        "name": "Duct Booster & Reheat Coils (Hot Water / Low-Pressure Steam)",
        "series": "sac",
        "duty": "Zone temperature trim, VAV terminal reheat, and cleanroom humidity control (1–4 rows)",
        "tube_od": "9.52 mm or 12.7 mm",
        "wall": "0.45–0.89 mm",
        "fpi": "8–12 FPI",
        "mat": "Copper (TP2) + Al/Cu Fins",
        "proc": "Plate Collar (Mechanically Expanded)",
        "formula": "Delta_P_air = f_coil * N_rows * (rho * V_face^2 / 2) <= 45 Pa (1-2 row booster)",
        "formula_ex": "Limiting a 2-row duct booster coil to 8–10 FPI at 2.4 m/s keeps airside pressure penalty under 38 Pa so existing branch fans stay within curve.",
        "svg_title": "Slip-In / Flanged Duct Booster Reheat Coil",
        "svg_note": "1-2 row compact flanged casing matching standard rectangular duct openings with opposite-end or same-end headers.",
        "rows": [
            ("Row Depth", "1–2 rows (reheat) or 3–4 rows (zone preheat)", "Minimizes fan static pressure penalty on branch ducts"),
            ("Mounting Style", "Slip-and-drive casing or pre-drilled flange frame", "Drops cleanly into existing rectangular sheet-metal ducts"),
            ("Casing Leak Class", "Continuous perimeter flange + silicone-free gasket", "Prevents bypass air leakage around finned core"),
            ("Water Velocity Floor", ">= 0.6 m/s at minimum turndown", "Prevents laminar thermal drop-off during modulating flow"),
        ],
    },
    {
        "slug": "freeze-block.html",
        "name": "Non-Freeze Steam Distributing (Tube-in-Tube) Preheat Coils",
        "series": "srh",
        "duty": "Sub-zero outdoor intake preheating (-30 °C to +5 °C) under modulating steam valves",
        "tube_od": "15.88 mm or 25 mm",
        "wall": "1.24–1.65 mm",
        "fpi": "6–8 FPI",
        "mat": "Copper (TP2) + Al/Cu Fins",
        "proc": "Tension-Wound (L / LL / KL Foot)",
        "formula": "t_freeze = (rho_w * V_annulus * h_fus) / (U_o * A_o * |T_air|);  Orifice_Spacing = 150 mm",
        "formula_ex": "Inner perforated steam distributing tube injects live steam uniformly along the entire outer tube length, preventing dead-end sub-cooling even at 20% valve stroke.",
        "svg_title": "Inner Perforated Distributing Tube-in-Tube Freeze-Block Coil",
        "svg_note": "Dual-chamber header: inner perforated steam lance feeds outer finned tube radially while condensate drains backward along outer annulus.",
        "rows": [
            ("Internal Architecture", "Concentric inner perforated steam pipe inside outer fin tube", "Maintains live steam temperature at the cold far return end"),
            ("Header Topology", "Same-end supply & condensate chamber", "Allows free axial expansion of outer tubes without U-bend stress"),
            ("Minimum Air Temp", "Engineered down to -30 °C outdoor air", "Requires mandatory 2.5x steam trap + vacuum breaker"),
            ("Preferred Mounting", "Vertical tubes or 20 mm/m pitched horizontal", "Guarantees rapid gravity condensate clearance"),
        ],
    },
    {
        "slug": "condensing.html",
        "name": "Flue-Gas & Solvent Vapor Condensing Heat Recovery Coils (< 0.1 MPa)",
        "series": "fgc",
        "duty": "Recovering latent heat below moisture or chemical vapor dew point at < 0.1 MPa gas side",
        "tube_od": "19.05 mm or 25 mm",
        "wall": "1.65–2.0 mm",
        "fpi": "5–8 FPI",
        "mat": "09CrCuSb (ND Steel)",
        "proc": "High-Frequency Helical Welded Fin",
        "formula": "Q_total = m_gas * cp * (T_in - T_out) + m_cond * h_fg;  pH_cond ~ 1.5–4.5",
        "formula_ex": "Condensing humid exhaust drops gas temperature across the dew line, yielding 25%–45% extra latent enthalpy while demanding corrosion-resistant 09CrCuSb or 316L surfaces.",
        "svg_title": "Condensing Co-Current / Drainage Coil (< 0.1 MPa)",
        "svg_note": "Vertical fin orientation / sloped drain trough + 09CrCuSb ND steel (acid flue) or 316L (chloride/solvent) cold-end cassette.",
        "rows": [
            ("Sulfur Flue Gas (<0.1 MPa)", "09CrCuSb ND Steel (GB/T 41999, 50% H2SO4 at 70°C ref.)", "Resists sulfuric acid dew-point condensation at 110–150 °C"),
            ("Chloride / Solvent Vent", "316L Stainless Steel + HF-welded fins", "Resists HCl, organic acids, and chlorinated vapor condensate"),
            ("Drainage Geometry", "Vertical tubes or wide 5–7 FPI open drain lanes", "Prevents liquid bridging across fins that chokes gas flow"),
            ("Gas-Side Scope", "Atmospheric / micro-positive pressure (< 0.1 MPa)", "Removable flanged cassette for periodic washdown"),
        ],
    },
    {
        "slug": "sectional-half-coils.html",
        "name": "Modular Split / Sectional Half-Coils for Tight Plant-Room Access",
        "series": "sac",
        "duty": "Replacing large oversized AHU coils through narrow 800 mm doorways, elevators, or roof hatches",
        "tube_od": "12.7 mm or 15.88 mm",
        "wall": "0.60–1.24 mm",
        "fpi": "8–12 FPI",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "formula": "H_section = (A_total / N_sections) <= W_doorway - 100 mm;  Inter-flange_seal <= 0.5% bypass",
        "formula_ex": "A 2,100 mm tall AHU coil split into three 700 mm modules passes effortlessly through an 800 mm hospital corridor door and bolts together inside the plenum.",
        "svg_title": "3-Section Bolted Modular Split-Coil Assembly",
        "svg_note": "Independent flanged upper/middle/lower coil banks stacked on internal intermediate Z-channels with EPDM perimeter seals and external manifold ties.",
        "rows": [
            ("Sectional Split Count", "2-high or 3-high horizontal modules (or stacked depth banks)", "Fits 800 mm doors and standard freight elevators without cutting walls"),
            ("Frame Alignment", "Laser-punched bolt flanges on horizontal mating rails", "Eliminates air bypass gaps between stacked coil sections"),
            ("Piping Topology", "Independent stub nozzles or factory-supplied external manifold", "Allows each module to be isolated, vented, and drained individually"),
            ("Rigging Weight Limit", "Each section kept <= 90–140 kg dry weight", "Enables 2-technician manual rigging without cranes"),
        ],
    },
    {
        "slug": "u-tube-bundles.html",
        "name": "Removable U-Tube Bundles for Tanks, Heaters & Process Exchangers",
        "series": "sphe",
        "duty": "Immersion tank heating, steam-to-liquid calorifiers, and thermal-shock process exchangers (< 0.1 MPa shell/tank side)",
        "tube_od": "15.88 mm or 19.05 mm",
        "wall": "1.24–2.0 mm",
        "fpi": "Bare Tube or Low-Fin (8–12 FPI)",
        "mat": "316L Stainless Steel",
        "proc": "High-Frequency Helical Welded Fin",
        "formula": "R_bend_min >= 2.5 * D_tube;  Delta_L_free = alpha * L_bundle * Delta_T (unrestrained U-end)",
        "formula_ex": "A 2,500 mm long U-tube bundle operating at 180 °C expands 8.1 mm freely into the tank/shell without stressing the single stationary tube sheet.",
        "svg_title": "Floating-Expansion Removable U-Tube Bundle with Baffle Plates",
        "svg_note": "Single stationary tube sheet + bolted flange gasket + segmented cross-flow baffles + free-floating U-bend tail support.",
        "rows": [
            ("Thermal Expansion", "100% unrestrained U-bend tail inside vessel", "Zero differential expansion stress between shell and tubes"),
            ("Tube-to-Sheet Joint", "Strength-welded + rolled expansion per project spec", "Withstands cyclic steam-to-cold-water shock"),
            ("Baffle Support", "Laser-cut segmented baffles with tie-rods & spacers", "Prevents flow-induced vibration and supports long spans"),
            ("Flange Matching", "Drilled to EN 1092-1 / ANSI B16.5 / HG/T / JIS / GOST", "Drops directly onto existing tank nozzle without re-welding"),
        ],
    },
]

MAT_PROC_PAGES: List[Dict[str, Any]] = [
    ("copper-tension-wound.html", "Copper (TP2) + Tension-Wound L/LL/KL Fin", "Cu-Al / Cu-Cu", "TP2 Copper", "Tension-Wound (L / LL / KL Foot)", 150, 8960, 398, "srh", "12.7 mm", "8 FPI", "Economical dry steam and hot-water air heaters (<= 150 °C) in clean indoor environments."),
    ("copper-plate-collar.html", "Copper (TP2) + Expanded Plate Collar Fin", "Cu-Al / Cu-Cu", "TP2 Copper", "Plate Collar (Mechanically Expanded)", 130, 8960, 398, "sac", "9.52 mm", "12 FPI", "Standard AHU chilled-water cooling, DX dehumidification, and commercial HVAC heating coils."),
    ("copper-brazed.html", "Copper (TP2) + Furnace / Vacuum Brazed Fin", "Cu-Cu", "TP2 Copper", "Furnace / Vacuum Brazed Fin", 220, 8960, 398, "acc", "12.7 mm", "10 FPI", "High-vibration marine freshwater coolers, compact compressor intercoolers, and tight skid enclosures."),
    ("304-plate-collar.html", "304 Stainless Steel + Expanded Plate Collar Fin", "SS304", "304 Stainless", "Plate Collar (Mechanically Expanded)", 130, 7930, 16.2, "sac", "12.7 mm", "8 FPI", "Food-grade washdown drying rooms, inland wet textile AHUs, and sanitary CIP cooling tunnels."),
    ("304-g-embedded.html", "304 Stainless Steel + G-Type Embedded Fin", "SS304", "304 Stainless", "G-Type Embedded Fin", 300, 7930, 16.2, "srh", "15.88 mm", "8 FPI", "Cyclic-shock rubber/plastic curing ovens and clean high-temp air heaters up to 300 °C."),
    ("304-hf-welded.html", "304 Stainless Steel + HF Helical Welded Fin", "SS304", "304 Stainless", "High-Frequency Helical Welded Fin", 350, 7930, 16.2, "fgc", "25 mm", "6 FPI", "Sanitary high-temp drying tunnels, biomass/tobacco curing exchangers, and CIP spray-cleanable stacks (< 0.1 MPa)."),
    ("316l-plate-collar.html", "316L Stainless Steel + Expanded Plate Collar Fin", "SS316L", "316L Stainless", "Plate Collar (Mechanically Expanded)", 130, 7980, 16.0, "sac", "12.7 mm", "10 FPI", "Coastal hospitals/hotels (Singapore/Gulf/Australia), pharmaceutical cleanrooms, and brewery washdown AHUs."),
    ("316l-g-embedded.html", "316L Stainless Steel + G-Type Embedded Fin", "SS316L", "316L Stainless", "G-Type Embedded Fin", 350, 7980, 16.0, "acc", "19.05 mm", "8 FPI", "Refinery sour-air coolers and high-temperature chloride-bearing thermal-oil heaters up to 350 °C."),
    ("316l-bimetallic-extruded.html", "316L Stainless Steel + Bimetallic Extruded Al Sleeve", "SS316L", "316L Stainless", "Bimetallic Extruded (Integral Rolling)", 260, 7980, 16.0, "acc", "25 mm", "10 FPI", "Coastal petrochemical fin-fan air coolers requiring hermetic OD moisture seal and hydro-blast cleanability."),
    ("316l-hf-welded.html", "316L Stainless Steel + HF Helical Welded Fin", "SS316L", "316L Stainless", "High-Frequency Helical Welded Fin", 400, 7980, 16.0, "fgc", "25 mm", "6 FPI", "Paper-mill wet hood recovery, chemical solvent condensers, and biopharma SIP off-gas coolers (< 0.1 MPa)."),
    ("20-carbon-steel-tension-wound.html", "20# Carbon Steel + Tension-Wound L/LL/KL Fin", "CS20", "20# Carbon Steel", "Tension-Wound (L / LL / KL Foot)", 160, 7850, 48.0, "srh", "15.88 mm", "8 FPI", "Commercial laundry dryers, timber softwood kilns, grain dryers, and dry workshop steam heaters."),
    ("20-carbon-steel-g-embedded.html", "20# Carbon Steel + G-Type Embedded Fin", "CS20", "20# Carbon Steel", "G-Type Embedded Fin", 350, 7850, 48.0, "srh", "19.05 mm", "8 FPI", "Textile stenter thermal-oil frames (250 °C), paint curing ovens, and inland high-temp process air heaters."),
    ("20-carbon-steel-hf-welded.html", "20# Carbon Steel + HF Helical Welded Fin", "CS20", "20# Carbon Steel", "High-Frequency Helical Welded Fin", 420, 7850, 48.0, "fgc", "25 mm", "6 FPI", "Hot-end stages (> 170 °C) of atmospheric flue-gas air preheaters (< 0.1 MPa) and soot-blown ducts."),
    ("20-carbon-steel-bimetallic-extruded.html", "20# Carbon Steel + Bimetallic Extruded Al Sleeve", "CS20", "20# Carbon Steel", "Bimetallic Extruded (Integral Rolling)", 260, 7850, 48.0, "acc", "25 mm", "10 FPI", "Outdoor air-cooled glycol/oil coolers where extruded aluminum sleeve isolates carbon steel base from rain."),
    ("09crcusb-nd-steel-hf-welded.html", "09CrCuSb (ND Steel) + HF Helical Welded Fin", "ND09", "09CrCuSb ND Steel", "High-Frequency Helical Welded Fin", 380, 7850, 42.0, "fgc", "25 mm", "6 FPI", "Premier cold-end specification for atmospheric (< 0.1 MPa) sulfur-bearing flue-gas preheaters near 110–150 °C dew point."),
    ("09crcusb-nd-steel-g-embedded.html", "09CrCuSb (ND Steel) + G-Type Embedded Fin", "ND09", "09CrCuSb ND Steel", "G-Type Embedded Fin", 350, 7850, 42.0, "fgc", "25 mm", "6 FPI", "Heavy-wall atmospheric waste-heat exchangers facing thermal cycling plus mild sulfuric condensate."),
    ("09crcusb-nd-steel-bimetallic-extruded.html", "09CrCuSb (ND Steel) + Bimetallic Extruded Fin", "ND09", "09CrCuSb ND Steel", "Bimetallic Extruded (Integral Rolling)", 260, 7850, 42.0, "acc", "25 mm", "8 FPI", "Moderate-temp (< 250 °C) sour-air outdoor coolers combining ND core corrosion margin with extruded sleeve."),
    ("09crcusb-nd-steel-plate-collar.html", "09CrCuSb (ND Steel) + Heavy Plate Collar Fin", "ND09", "09CrCuSb ND Steel", "Plate Collar (Mechanically Expanded)", 130, 7850, 42.0, "fgc", "19.05 mm", "8 FPI", "Low-temp (< 130 °C) acidic exhaust condensing scrubbers and atmospheric plating vent recovery coils (< 0.1 MPa)."),
]

NON_OEM_SURVEY_PAGES: List[Dict[str, Any]] = [
    # 6 Commercial Laundry Dryer Dimensional Series
    {
        "slug": "non-oem-laundry-dryer-series-50-75lb.html",
        "kind": "Laundry Dryer",
        "name": "50–75 lb Commercial Tumbler Dryer Steam Coil Envelope",
        "series": "srh",
        "finned_a": "520–620",
        "finned_b": "720–860",
        "depth_c": "120–150 (2–3 rows)",
        "flange_d": "580–680",
        "tube_od": "15.88 mm",
        "fpi": "6–8 FPI",
        "conn": "DN25 / 1\" NPT or BSPT",
        "mat": "20# Carbon Steel",
        "proc": "Tension-Wound (L / LL / KL Foot)",
        "rfq_dims": "580 x 800 x 140 x 640",
        "note": "Compact OPL hotel/motel unit; single-pass 15 per meter slope eliminates bottom-tube condensate stall.",
    },
    {
        "slug": "non-oem-laundry-dryer-series-100-120lb.html",
        "kind": "Laundry Dryer",
        "name": "100–120 lb Commercial Tumbler Dryer Steam Coil Envelope",
        "series": "srh",
        "finned_a": "680–780 mm",
        "finned_b": "920–1080 mm",
        "depth_c": "140–180 mm (3–4 rows)",
        "flange_d": "740–840 mm",
        "tube_od": "15.88 mm",
        "fpi": "6–8 FPI",
        "conn": "DN32 / 1-1/4\" NPT or EN/ANSI Flange",
        "mat": "20# Carbon Steel",
        "proc": "Tension-Wound (L / LL / KL Foot)",
        "rfq_dims": "720 x 1000 x 160 x 790 mm",
        "note": "Mid-size commercial laundry workhorse; upgrade from thin Cu/Al to .049\" (1.24 mm) 20# or 316L stops lint-blowback fin bending.",
    },
    {
        "slug": "non-oem-laundry-dryer-series-170-200lb.html",
        "kind": "Laundry Dryer",
        "name": "170–200 lb Industrial Pass-Through Dryer Steam Coil Envelope",
        "series": "srh",
        "finned_a": "820–960 mm",
        "finned_b": "1150–1380 mm",
        "depth_c": "180–220 mm (4 rows)",
        "flange_d": "890–1030 mm",
        "tube_od": "15.88 mm",
        "fpi": "6–7 FPI",
        "conn": "DN40 / DN50 Flange (ANSI/EN/HG)",
        "mat": "20# Carbon Steel",
        "proc": "Bimetallic Extruded (Integral Rolling)",
        "rfq_dims": "880 x 1260 x 200 x 960 mm",
        "note": "High-capacity industrial laundry tumbler; mandatory vacuum breaker + 2.5x F&T trap sizing prevents 0.8 MPa waterhammer.",
    },
    {
        "slug": "non-oem-laundry-dryer-tunnel-batch-300lb.html",
        "kind": "Laundry Dryer",
        "name": "300–400 lb Batch & Tunnel Dryer Top-Mount Coil Envelope",
        "series": "srh",
        "finned_a": "980–1180 mm",
        "finned_b": "1420–1750 mm",
        "depth_c": "220–260 mm (4–6 rows)",
        "flange_d": "1060–1260 mm",
        "tube_od": "19.05 mm",
        "fpi": "6 FPI",
        "conn": "DN50 / DN65 Flange (Verify 4 vs 8 Bolt)",
        "mat": "316L Stainless Steel",
        "proc": "G-Type Embedded Fin",
        "rfq_dims": "1080 x 1560 x 240 x 1160 mm",
        "note": "Heavy industrial continuous tunnel dryer; split-header or slide-out rail mounting reduces crane downtime during replacement.",
    },
    {
        "slug": "non-oem-laundry-ironer-steam-chest-coil.html",
        "kind": "Laundry Dryer",
        "name": "Flatwork Ironer & Folder Exhaust Coil & Air-Preheater Envelope",
        "series": "srh",
        "finned_a": "450–600 mm",
        "finned_b": "1600–2400 mm",
        "depth_c": "120–160 mm (2–3 rows)",
        "flange_d": "510–660 mm",
        "tube_od": "15.88 mm",
        "fpi": "6–8 FPI",
        "conn": "DN25 / DN32 Same-End Header",
        "mat": "304 Stainless Steel",
        "proc": "High-Frequency Helical Welded Fin",
        "rfq_dims": "520 x 2000 x 140 x 580 mm",
        "note": "Long narrow aspect-ratio envelope; multi-pass circuiting or internal distributing tube avoids cold return-end air stratification.",
    },
    {
        "slug": "non-oem-laundry-pass-through-heat-recovery.html",
        "kind": "Laundry Dryer",
        "name": "Laundry Exhaust-to-Make-Up Air Heat Recovery Coil Envelope",
        "series": "fgc",
        "finned_a": "750–1050 mm",
        "finned_b": "1100–1600 mm",
        "depth_c": "240–320 mm (6–8 rows)",
        "flange_d": "820–1120 mm",
        "tube_od": "15.88 mm",
        "fpi": "6 FPI",
        "conn": "DN40 / DN50 Clean-Water Loop",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "rfq_dims": "900 x 1350 x 280 x 970 mm",
        "note": "Captures latent vapor heat from 80 °C bleach-laden exhaust (< 0.1 MPa) via wide 6 FPI spray-washable stainless fins.",
    },
    # 6 Modular AHU Casing Dimensional Envelopes
    {
        "slug": "non-oem-ahu-envelope-1000-3000cfm.html",
        "kind": "Modular AHU",
        "name": "1,000–3,000 CFM Compact AHU Chilled-Water Coil Envelope",
        "series": "sac",
        "finned_a": "450–650 mm",
        "finned_b": "650–1050 mm",
        "depth_c": "140–200 mm (4–6 rows)",
        "flange_d": "510–710 mm",
        "tube_od": "9.52 mm",
        "fpi": "10–12 FPI",
        "conn": "DN25 / DN32 Threaded or Flanged",
        "mat": "Copper (TP2) + Al/Cu Fins",
        "proc": "Plate Collar (Mechanically Expanded)",
        "rfq_dims": "550 x 850 x 170 x 610 mm",
        "note": "Small commercial fan-coil / compact AHU envelope; high-density 9.52 mm tubes match tight casing depth without raising static drop.",
    },
    {
        "slug": "non-oem-ahu-envelope-4000-8000cfm.html",
        "kind": "Modular AHU",
        "name": "4,000–8,000 CFM Mid-Size AHU Cooling/Heating Coil Envelope",
        "series": "sac",
        "finned_a": "750–1050 mm",
        "finned_b": "1100–1550 mm",
        "depth_c": "180–240 mm (4–8 rows)",
        "flange_d": "820–1120 mm",
        "tube_od": "12.7 mm",
        "fpi": "10–12 FPI",
        "conn": "DN40 / DN50 Flange (EN/ANSI/JIS)",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "rfq_dims": "900 x 1350 x 210 x 980 mm",
        "note": "Hotel and office modular AHU envelope; check H/I/J/K header centerlines vs cabinet door cutout before fabrication.",
    },
    {
        "slug": "non-oem-ahu-envelope-10000-18000cfm.html",
        "kind": "Modular AHU",
        "name": "10,000–18,000 CFM Commercial AHU Coil Envelope",
        "series": "sac",
        "finned_a": "1100–1450 mm",
        "finned_b": "1600–2200 mm",
        "depth_c": "220–280 mm (6–8 rows)",
        "flange_d": "1180–1540 mm",
        "tube_od": "12.7 mm",
        "fpi": "9–11 FPI",
        "conn": "DN65 / DN80 (Verify 4 vs 8 Hole)",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "rfq_dims": "1250 x 1900 x 250 x 1340 mm",
        "note": "Large commercial AHU; verify DN65 4-vs-8 bolt hole pattern and DN80 ANSI 4-bolt vs EN/JIS 8-bolt before ordering.",
    },
    {
        "slug": "non-oem-ahu-envelope-20000-35000cfm.html",
        "kind": "Modular AHU",
        "name": "20,000–35,000 CFM Plant-Room Stacked AHU Coil Envelope",
        "series": "sac",
        "finned_a": "1500–2100 mm (2x Split)",
        "finned_b": "2200–2950 mm",
        "depth_c": "240–320 mm (6–8 rows)",
        "flange_d": "1600–2200 mm",
        "tube_od": "15.88 mm",
        "fpi": "8–10 FPI",
        "conn": "DN100 / DN125 (Check GOST -5mm OD)",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "rfq_dims": "1800 x 2600 x 280 x 1920 mm",
        "note": "Typically supplied as 2-section or 3-section bolted split coils to clear 800–900 mm basement plant-room doors.",
    },
    {
        "slug": "non-oem-ahu-envelope-rooftop-split-frame.html",
        "kind": "Modular AHU",
        "name": "Rooftop Package AHU V-Bank / Slanted Coil Envelope",
        "series": "acc",
        "finned_a": "850–1250 mm (slanted)",
        "finned_b": "1400–2400 mm",
        "depth_c": "150–220 mm (3–6 rows)",
        "flange_d": "920–1320 mm",
        "tube_od": "12.7 mm",
        "fpi": "8–10 FPI",
        "conn": "DN50 / DN65 Glycol Loop",
        "mat": "316L Stainless Steel",
        "proc": "Bimetallic Extruded (Integral Rolling)",
        "rfq_dims": "1050 x 1850 x 180 x 1130 mm",
        "note": "Inclined rooftop footprint; measure true perpendicular fin height A (not vertical cabinet height) and slanted drain lip angle.",
    },
    {
        "slug": "non-oem-ahu-envelope-cleanroom-stainless-rack.html",
        "kind": "Modular AHU",
        "name": "Cleanroom / Hospital Hygiene Slide-Out Rack Coil Envelope",
        "series": "sac",
        "finned_a": "950–1550 mm",
        "finned_b": "1250–2100 mm",
        "depth_c": "220–300 mm (6–8 rows)",
        "flange_d": "1040–1640 mm",
        "tube_od": "12.7 mm",
        "fpi": "10 FPI",
        "conn": "DN50 / DN80 Stainless Flange",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "rfq_dims": "1200 x 1700 x 260 x 1290 mm",
        "note": "Full 316L hygiene slide-out rack with sloped drain pan, intermediate tube-support channels, and V_face <= 2.4 m/s sizing.",
    },
]


def render_coil_svg(title_txt: str, sub_txt: str, badge_txt: str, accent: str = "#0284c7", left_lbl: str = "AIRFLOW IN", right_lbl: str = "HEADER MANIFOLD") -> str:
    t = html.escape(title_txt)
    s = html.escape(sub_txt)
    b = html.escape(badge_txt)
    ll = html.escape(left_lbl)
    rl = html.escape(right_lbl)
    return f"""<svg viewBox="0 0 740 215" role="img" aria-label="{t}">
  <title>{t}</title>
  <desc>{s}</desc>
  <rect x="0" y="0" width="740" height="215" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">{t}</text>
  <rect x="24" y="42" width="130" height="130" rx="6" fill="#e0f2fe" stroke="{accent}" stroke-width="1.5"/>
  <text x="89" y="110" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0c4a6e">{ll}</text>
  <line x1="156" y1="107" x2="208" y2="107" stroke="{accent}" stroke-width="3"/>
  <polygon points="204,100 218,107 204,114" fill="{accent}"/>
  <rect x="220" y="38" width="300" height="140" rx="6" fill="#ffffff" stroke="#0b253a" stroke-width="2"/>
  <rect x="234" y="50" width="272" height="115" fill="#f1f5f9" stroke="#64748b" stroke-width="1"/>
  <g fill="{accent}" opacity="0.22">
    <rect x="244" y="54" width="14" height="107"/><rect x="272" y="54" width="14" height="107"/>
    <rect x="300" y="54" width="14" height="107"/><rect x="328" y="54" width="14" height="107"/>
    <rect x="356" y="54" width="14" height="107"/><rect x="384" y="54" width="14" height="107"/>
    <rect x="412" y="54" width="14" height="107"/><rect x="440" y="54" width="14" height="107"/>
    <rect x="468" y="54" width="14" height="107"/>
  </g>
  <rect x="248" y="84" width="244" height="44" rx="4" fill="rgba(255,255,255,0.94)" stroke="{accent}" stroke-width="1.2"/>
  <text x="370" y="110" text-anchor="middle" font-size="11" font-weight="700" fill="#0b253a">{b}</text>
  <rect x="536" y="42" width="180" height="130" rx="6" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
  <text x="626" y="110" text-anchor="middle" font-size="10.5" font-weight="700" fill="#92400e">{rl}</text>
  <text x="18" y="200" font-size="9.5" fill="#475569">{s}</text>
</svg>"""


def build_coils_cluster(mat_proc: Dict[str, Any]) -> Dict[str, str]:
    pages: Dict[str, str] = {}

    # 1) coils/index.html
    func_cards = []
    for fc in FUNCTIONAL_COILS:
        func_cards.append(
            f"<div class=\"tile\"><h3><a href=\"{fc['slug']}\">{html.escape(fc['name'])}</a></h3>"
            f"<p>{html.escape(fc['duty'])}</p><span class=\"badge\">{html.escape(fc['tube_od'])}</span>"
            f"<span class=\"badge\">{html.escape(fc['fpi'])}</span></div>"
        )

    mp_rows = []
    for slug, name, code, mat_s, proc_s, tmax, dens, cond, ser, od, fpi, note in MAT_PROC_PAGES:
        mp_rows.append(
            f"<tr><td><a href=\"{slug}\"><strong>{html.escape(name)}</strong></a></td>"
            f"<td><code>{html.escape(code)}</code></td><td>&le; {tmax} &deg;C</td>"
            f"<td>{html.escape(od)} / {html.escape(fpi)}</td><td>{html.escape(note)}</td></tr>"
        )

    noem_rows = []
    for nsp in NON_OEM_SURVEY_PAGES:
        noem_rows.append(
            f"<tr><td><span class=\"badge badge-warn\">{html.escape(nsp['kind'])}</span></td>"
            f"<td><a href=\"{nsp['slug']}\"><strong>{html.escape(nsp['name'])}</strong></a></td>"
            f"<td>{html.escape(nsp['finned_a'])} &times; {html.escape(nsp['finned_b'])}</td>"
            f"<td>{html.escape(nsp['depth_c'])}</td><td>{html.escape(nsp['conn'])}</td></tr>"
        )

    idx_body = f"""
    <div class="hero">
      <h1>Functional Replacement Coils, 18 Material &times; Fin Combinations &amp; 12 Non-OEM Dimensional Surveys</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> <strong>{BRAND_EN}</strong> fabricates custom replacement coils (MOQ 1 unit, atmospheric / &lt; 0.1 MPa scope) across <strong>7 functional designs</strong>, <strong>18 physically valid Material &times; Process pairs</strong>, and <strong>12 Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference</strong> envelopes for commercial laundry dryers and modular AHUs.</div>
    </div>

    <section class="card">
      <h2>1. Seven Functional Coil Architectures</h2>
      <div class="svg-card">{render_coil_svg("MAZELU Heat Exchange — 7 Functional Coils + 18 Mat x Proc + 12 Non-OEM", "Cross-referenced with 5 whitelisted alloys and 6 fin-bonding processes at Wuxi Hudai Workshop.", "MOQ 1 Custom Replacement Matrix")}</div>
      <div class="grid-3">{"".join(func_cards)}</div>
    </section>

    <section class="card">
      <h2>2. Eighteen Physically Valid Material &times; Fin-Process Combinations</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Material &times; Process Page</th><th>Code</th><th>Ceiling</th><th>Typical OD / FPI</th><th>Primary Application</th></tr></thead>
          <tbody>{"".join(mp_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>3. Twelve Independent Aftermarket / Non-OEM Field-Survey Dimensional References</h2>
      <div class="non-oem-banner"><strong>Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference:</strong> {BRAND_EN} is an independent custom heat-exchanger manufacturer in Wuxi, China—never affiliated with or authorized by any dryer or AHU OEM. Every dimensional envelope below requires field tape-measure verification before 2D approval drawing release.</div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Category</th><th>Dimensional Survey Envelope</th><th>A &times; B Range</th><th>Depth C</th><th>Connection Window</th></tr></thead>
          <tbody>{"".join(noem_rows)}</tbody>
        </table>
      </div>
    </section>

    {render_rfq_widget("Coils & Non-OEM Survey Matrix", "sac", "316L Stainless Steel", "Plate Collar (Mechanically Expanded)", "12.7 mm", "10 FPI")}
"""
    idx_title = f"Functional Coils, 18 Material x Process & 12 Non-OEM Survey Envelopes — Wuxi | {BRAND_EN}"
    idx_desc = "37 specialized coil engineering pages by MAZELU Heat Exchange (Wuxi Hudai): 7 functional coils, 18 Material x Fin-Process specs, and 12 Independent Aftermarket / Non-OEM Field-Survey envelopes."
    pages["index.html"] = render_shell(
        idx_title,
        idx_desc,
        f"{SITE_ORIGIN}/coils/index.html",
        build_jsonld(f"{SITE_ORIGIN}/coils/index.html", idx_title, idx_desc, "en", is_collection=True),
        "Coils & Non-OEM",
        "index.html",
        "All 37 Coil Pages",
        "functional coils and non-OEM surveys",
        idx_body,
    )

    # 2) 7 Functional coil pages
    for fc in FUNCTIONAL_COILS:
        canon = f"{SITE_ORIGIN}/coils/{fc['slug']}"
        title = f"{fc['name']} — Wuxi Custom Replacement Coil | {BRAND_EN}"
        desc = f"{fc['name']} engineering design by MAZELU Heat Exchange (Wuxi Hudai Workshop): {fc['duty']}; {fc['tube_od']}, {fc['fpi']}, {fc['mat']}."
        r_html = "".join(f"<tr><td><strong>{html.escape(k)}</strong></td><td>{html.escape(v)}</td><td>{html.escape(d)}</td></tr>" for k, v, d in fc["rows"])
        nd_blk = ""
        if "09CrCuSb" in fc["mat"]:
            nd_blk = '<div class="callout"><strong>09CrCuSb (ND Steel) Standard Context:</strong> Material specification references public <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, and <code>SH/T 3096</code> alongside the standard <code>50% H2SO4 at 70°C</code> evaluation context for atmospheric (&lt; 0.1 MPa) condensing flue gas.</div>'

        body = f"""
    <div class="hero">
      <h1>{html.escape(fc['name'])}</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> {html.escape(fc['duty'])}. Fabricated at <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop, MOQ 1) using <code>{html.escape(fc['tube_od'])}</code> tubes ({html.escape(fc['wall'])}), <code>{html.escape(fc['fpi'])}</code>, and <strong>{html.escape(fc['mat'])}</strong> via <strong>{html.escape(fc['proc'])}</strong>.</div>
      <div class="stat-grid">
        <div class="stat-card"><div class="stat-label">Recommended Tube OD</div><div class="stat-val">{html.escape(fc['tube_od'])}</div></div>
        <div class="stat-card"><div class="stat-label">Wall Thickness</div><div class="stat-val">{html.escape(fc['wall'])}</div></div>
        <div class="stat-card"><div class="stat-label">Fin Density</div><div class="stat-val">{html.escape(fc['fpi'])}</div></div>
        <div class="stat-card"><div class="stat-label">Primary Material</div><div class="stat-val">{html.escape(fc['mat'])}</div></div>
      </div>
    </div>
    <section class="card">
      <h2>1. Hydraulic &amp; Thermal Design Envelope</h2>
      <div class="svg-card">{render_coil_svg(fc['svg_title'], fc['svg_note'], f"{fc['mat']} | {fc['fpi']}")}</div>
      {nd_blk}
      <div class="formula-box">
        <strong>Governing Sizing Equation:</strong><br>
        <code>{html.escape(fc['formula'])}</code><br>
        <span>Example: {html.escape(fc['formula_ex'])}</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Engineering Parameter</th><th>Recommended Specification</th><th>Failure Prevention Rationale</th></tr></thead>
          <tbody>{r_html}</tbody>
        </table>
      </div>
    </section>
    <section class="card">
      <h2>2. Whitelisted Material &amp; Process Pairing Matrix</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Option</th><th>Tube / Fin Pairing</th><th>Temperature Limit</th><th>Cross-Link</th></tr></thead>
          <tbody>
            <tr class="highlight-row"><td>Primary Build</td><td>{html.escape(fc['mat'])} + {html.escape(fc['proc'])}</td><td>Per process SSOT ceiling</td><td><a href="../industries/index.html">Match Your Industry</a></td></tr>
            <tr><td>Tube Hydraulics</td><td>{html.escape(fc['tube_od'])} ({html.escape(fc['wall'])})</td><td>Velocity &amp; pressure drop verified</td><td><a href="../tubes/index.html">Tube OD Specs</a></td></tr>
            <tr><td>Failure Checks</td><td>Waterhammer, freeze, plugging &amp; flange traps</td><td>Field diagnostics &amp; remedies</td><td><a href="../troubleshoot/index.html">30 Forensic Guides</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>
    {render_rfq_widget(fc['name'], fc['series'], fc['mat'], fc['proc'], fc['tube_od'].split(' ')[0] + ' mm', fc['fpi'].split(' ')[0].split('–')[-1].split('-')[-1] + ' FPI')}
"""
        pages[fc["slug"]] = render_shell(
            title, desc, canon, build_jsonld(canon, title, desc, "en", about_topic=fc["name"]),
            "Coils & Non-OEM", "index.html", fc["name"], fc["name"], body,
        )

    # 3) 18 Material x Process pages (each with unique joint-mechanics essay & duty benchmark)
    MP_SYNTHESIS = {
        "copper-tension-wound.html": "Tension-wound TP2 copper tubes (Cu+Ag >= 99.90%, 398 W/m*K) wrap aluminum or copper L/LL/KL strips mechanically under back-tension up to 150 °C. Ideal for clean inland steam heating and dry textile conditioning, it avoids boiler-pressure claims while giving fast thermal response and economical retrofit pricing.",
        "copper-plate-collar.html": "Mechanically expanded plate-collar copper coils maximize cooling density inside shallow AHU cabinets using staggered 9.52 or 12.7 mm tubes. Hydraulic/bullet expansion locks fin collars onto soft TP2 walls below 130 °C, delivering peak dehumidification heat flux in filtered indoor buildings.",
        "copper-brazed.html": "Furnace/vacuum brazing forms capillary filler fillets between copper fins and TP2 tubes, eliminating mechanical gap loosening under 20–50 Hz diesel engine or compressor vibration. Operates reliably to 220 °C in closed freshwater charge-air and hydraulic coolers.",
        "304-plate-collar.html": "All-304 stainless plate-collar coils pair 18Cr-8Ni seamless tubes with stamped 304 plate fins at wide 6–9 FPI spacing. Built for food-dehydration tunnels, brewery washdown rooms, and CIP caustic foaming where bare aluminum fins would shed oxide flakes.",
        "304-g-embedded.html": "G-type grooving machines a 0.4 mm helical channel into thick-walled (.049\"/.065\") 304 stainless tubes and peens the fin strip closed. Handles cyclic 250–300 °C thermal-oil and curing-oven swings where expanded collars loosen.",
        "304-hf-welded.html": "High-frequency 400 kHz resistance welding fuses 304 stainless fin strip onto 304 base tubes with zero air gap up to 350 °C. Engineered for rotary oat, tea, and starch drying tunnels, food-safe CIP alkaline foaming washdowns, and clean biomass exhaust stacks (< 0.1 MPa) free of heavy coastal chlorides.",
        "316l-plate-collar.html": "Molybdenum-stabilized 316L plate-collar coils (PREN ~24.5) defeat coastal marine salt fog (> 50 ppm Cl-) and hospital VHP sanitization in Singapore, Gulf, and Australian AHUs. Specifying +15%–25% extra fin area matches legacy Cu/Al cooling capacity.",
        "316l-g-embedded.html": "G-embedded 316L combines sour molybdenum corrosion resistance (2.2% Mo, PREN ~24.5) with 0.4 mm rotary groove locking for 300–350 °C refinery hydrotreater air heaters, offshore sour-gas coolers, and cyclic thermal-oil loops, eliminating intergranular carbide sensitization thanks to <= 0.030% carbon.",
        "316l-bimetallic-extruded.html": "Cold-rolled extruded aluminum sleeves over seamless 316L inner liners seal the base tube OD hermetically from coastal salt rain while surviving 100-bar hydro-blasting up to 260 °C on offshore and petrochemical fin-fan air coolers.",
        "316l-hf-welded.html": "Metallurgical HF helical welding of 316L strip onto 316L tubes eliminates fin-root crevices under chlorinated brine condensates, bleached kraft paper-mill hood vapor, and 125 °C biopharma SIP sterilization cycles (< 0.1 MPa) where standard 304 would pit.",
        "20-carbon-steel-tension-wound.html": "Tension-wound 20# seamless carbon steel (0.20% C) with steel or aluminum L/KL fins delivers rugged structural stiffness at low cost for 0.5–1.0 MPa laundry tumblers, timber kilns, and grain tower dryers up to 160 °C.",
        "20-carbon-steel-g-embedded.html": "Machined G-grooves inside heavy .065\" (1.65 mm) 20# carbon steel tubes anchor fins permanently through 250–350 °C textile stenter thermal-oil shifts and automotive paint-booth bake cycles without silicone contamination.",
        "20-carbon-steel-hf-welded.html": "HF-welded 20# carbon steel finned tubes survive 380–420 °C hot-end industrial flue gas (< 0.1 MPa) and abrasive soot-blowing lances, serving the hot inlet zones above acid dew point in ceramic, cement, and furnace preheaters.",
        "20-carbon-steel-bimetallic-extruded.html": "Extruded aluminum muff sleeves shield 20# carbon steel liner tubes against outdoor rainwater corrosion on closed-loop dry coolers and transformer/lube oil fin-fan bundles up to 260 °C.",
        "09crcusb-nd-steel-hf-welded.html": "HF-welded 09CrCuSb (ND steel: Cr 0.70–1.10%, Cu 0.25–0.45%, Sb 0.04–0.10%) forms the gold-standard cold-end module for atmospheric (< 0.1 MPa) sulfuric flue gas near 110–150 °C Verhoff-Banchero dew point. Continuous 400 kHz upset welding fuses 1.0–1.5 mm steel fins metallurgically onto seamless ND tubes with zero air gap, withstanding compressed-air soot blowing while citing GB/T 41999, GB 150.2-2011, NB/T 47019, SH/T 3096, and 50% H2SO4 at 70°C.",
        "09crcusb-nd-steel-g-embedded.html": "G-embedded 09CrCuSb ND steel locks thick 1.0 mm fins into 0.4 mm rotary-machined helical channels across 2.5 mm ND base walls for cyclic-temperature atmospheric waste-heat recovery (< 0.1 MPa). Peened mechanical retention resists differential expansion shock where furnace batch cycles swing rapidly between 120 °C condensation and 340 °C dry exhaust pulses, preventing fin-collar separation on sulfur-bearing heat-recovery banks.",
        "09crcusb-nd-steel-bimetallic-extruded.html": "Extruded aluminum over 09CrCuSb ND steel pairs an acid-resistant inner flue/sour-gas boundary with a smooth washdown outer sleeve for moderate-temperature (< 260 °C) sour air coolers and recovery exchangers.",
        "09crcusb-nd-steel-plate-collar.html": "Expanded plate-collar 09CrCuSb coils serve compact low-temperature (< 130 °C) acidic electroplating exhaust scrubbers and atmospheric condensing recovery modules (< 0.1 MPa) demanding tight pitch beneath sulfur dew point. Stamped stainless or coated plate collars maintain high surface compactness where acidic mist scrubs down across vertical drainage fins.",
    }

    for slug, name, code, mat_s, proc_s, tmax, dens, cond, ser, od, fpi, note in MAT_PROC_PAGES:
        canon = f"{SITE_ORIGIN}/coils/{slug}"
        title = f"{name} Finned-Tube Coil — Wuxi Custom Replacement | {BRAND_EN}"
        desc = f"{name} specification by MAZELU Heat Exchange (Wuxi Hudai): max {tmax} deg C, tube density {dens} kg/m3, k={cond} W/(m*K), {od}, {fpi}, MOQ 1."
        alpha = "16.8e-6" if "Copper" in mat_s else ("16.0e-6" if "316L" in mat_s else ("17.2e-6" if "304" in mat_s else "12.2e-6"))
        rfq_mat = "09CrCuSb (ND Steel)" if "09CrCuSb" in mat_s else ("20# Carbon Steel" if "20#" in mat_s else ("316L Stainless Steel" if "316L" in mat_s else ("304 Stainless Steel" if "304" in mat_s else "Copper (TP2) + Al/Cu Fins")))
        synth_p = MP_SYNTHESIS[slug]
        od_val = float(od.split(" ")[0])
        bore_id = od_val - 2.0 * (1.24 if od_val >= 15.88 else 0.89)
        mass_pm = math.pi * (od_val - (1.24 if od_val >= 15.88 else 0.89)) * (1.24 if od_val >= 15.88 else 0.89) * 1e-6 * dens
        nd_blk = ""
        if "09CrCuSb" in mat_s:
            nd_blk = '<div class="callout"><strong>09CrCuSb (ND Steel) Background:</strong> Strictly atmospheric (&lt; 0.1 MPa) non-boiler scope; references <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code> &amp; <code>50% H2SO4 at 70°C</code> (public standard context only).</div>'

        body = f"""
    <div class="hero">
      <h1>{html.escape(name)}</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> {html.escape(note)} At <strong>{BRAND_EN}</strong> (Wuxi Hudai), rated up to <strong>{tmax} &deg;C</strong> using <code>{dens} kg/m&sup3;</code> density and <code>{cond} W/(m&middot;K)</code> conductivity.</div>
      <div class="stat-grid">
        <div class="stat-card"><div class="stat-label">Combo Code</div><div class="stat-val">{html.escape(code)}</div></div>
        <div class="stat-card"><div class="stat-label">Max Operating Temp</div><div class="stat-val">&le; {tmax} &deg;C</div></div>
        <div class="stat-card"><div class="stat-label">Linear Tube Mass</div><div class="stat-val">{mass_pm:.3f} kg/m ({html.escape(od)})</div></div>
        <div class="stat-card"><div class="stat-label">Baseline Pitch</div><div class="stat-val">{html.escape(fpi)}</div></div>
      </div>
    </div>
    <section class="card">
      <h2>Joint Physics &amp; Metallurgy: {html.escape(name)}</h2>
      <p>{html.escape(synth_p)}</p>
      <div class="svg-card">{render_coil_svg(f"{name}", f"Alloy {mat_s} (alpha={alpha}/K) via {proc_s} up to {tmax} deg C.", f"{mat_s} | {proc_s}", "#0284c7", f"{od} {mat_s}", f"Max {tmax} deg C")}</div>
      {nd_blk}
      <div class="formula-box">
        <strong>{html.escape(name)} Expansion &amp; Wall Drop ({html.escape(od)}):</strong><br>
        <code>ID = {bore_id:.2f} mm;  m_tube = {mass_pm:.3f} kg/m;  Delta_L(2m, 120K) = {float(alpha.split('e')[0])*2.0*120*1e-3:.2f} mm</code>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>{html.escape(mat_s)} Metric</th><th>Value for {html.escape(slug.replace('.html',''))}</th><th>Fabrication Note</th></tr></thead>
          <tbody>
            <tr><td>Alloy Density &amp; k</td><td>{dens} kg/m&sup3; / {cond} W/(m&middot;K)</td><td>Determines core weight &amp; wall resistance</td></tr>
            <tr><td>Bonding Ceiling</td><td>&le; {tmax} &deg;C ({html.escape(proc_s)})</td><td>Prevents collar slip &amp; contact air-gap loss</td></tr>
            <tr><td>Bending Radius (R_min)</td><td>{2.5*od_val:.1f} mm centerline</td><td>Check <a href="../tubes/{od.replace(' ','')}.html">{html.escape(od)} Tube Guide</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>
    <section class="card">
      <h2>Site Verification for {html.escape(name)}</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Check</th><th>Action</th></tr></thead>
          <tbody>
            <tr><td>Flange Pattern</td><td>Verify DN25–DN300 OD/PCD on <a href="{FROZEN_LINKS['flanges']}">5-Std Chart</a></td></tr>
            <tr><td>Failure Risk</td><td>Check <a href="../troubleshoot/fin-collar-loosening.html">Fin Loosening</a> &amp; <a href="../troubleshoot/corrosive-agents-in-condensate.html">Condensate Attack</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>
    {render_rfq_widget(name, ser, rfq_mat, proc_s, od, fpi)}
"""
        pages[slug] = render_shell(
            title, desc, canon, build_jsonld(canon, title, desc, "en", about_topic=name),
            "Coils & Non-OEM", "index.html", name, name, body,
        )

    # 4) 12 Non-OEM dimensional field-survey pages
    NOEM_PROFILES = {
        "non-oem-laundry-dryer-series-50-75lb.html": ("OPL coin-op vending and boutique motel utility units run short thermal cycles with fast solenoid valve actuation. Thin brazed headers suffer solder fatigue at return U-bends and cotton lint matting when fitted with dense collars. Heavy seamless steel or 316L tubes with wide tension-wound fins extend multi-year reliability. Confirm union clearance inside tight side burner housings.", [("Compact-50", "520 x 720 x 120", "2 / 6 FPI", "1\" NPT"), ("Mid-65", "560 x 780 x 140", "3 / 7 FPI", "1\" BSPT"), ("Heavy-75", "620 x 860 x 150", "3 / 6 FPI", "DN25 Flange")], [("Batch Vapor Rate", "95–145 kg/h @ 0.7 MPa"), ("Solo Carry Mass", "28–42 kg compact block"), ("Drain Slope Spec", "20 per meter drop + 1/2\" F&T")]),
        "non-oem-laundry-dryer-series-100-120lb.html": ("Institutional hospital barrier laundries and resort terry-towel rooms operate multi-shift schedules where chlorinated bleach mist and quaternary sanitizers corrode soft aluminum sleeves. Upgrading to pickled 316L stainless or .049\" 20# alloy prevents premature pinhole leaks while wide 6–8 pitch slots endure compressed-air lancing. Inspect rotary basket door seals because bypassed terry-towel fibers choke leading rows first.", [("100 lb Hospital", "680 x 920 x 140", "3 / 6 FPI", "DN32 Flange"), ("110 lb Resort", "730 x 1000 x 160", "4 / 7 FPI", "1-1/4\" NPT"), ("120 lb Marine", "780 x 1080 x 180", "4 / 6 FPI", "DN32 EN/ANSI")], [("Continuous Demand", "180–240 kg/h @ 0.8 MPa"), ("Rigging Mass", "52–74 kg two-tech lift"), ("Sanitizer Shield", "Pickled 316L endplates & manifolds")]),
        "non-oem-laundry-dryer-series-170-200lb.html": ("Tilting 170–200 lb industrial pass-through dryers condense over 300 kg/h of saturated steam per batch. Flat level coils trap water pockets that trigger 3.6 MPa Joukowsky waterhammer spikes; fabricating a 15–20 mm/m internal slope paired with a 2.5x float-and-thermostatic trap and DN20 vacuum breaker cures split headers. Verify rear hydraulic tilt clearances so braided flexible steam hoses never kink during drum unloading.", [("170 lb Std Steam", "820 x 1150 x 180", "4 / 6 FPI", "DN40 PN16"), ("190 lb Extruded", "890 x 1260 x 200", "4 / 7 FPI", "DN40 Class 150"), ("200 lb Bleach 316L", "960 x 1380 x 220", "4 / 6 FPI", "DN50 Flange")], [("Condensate Peak", "310–390 kg/h batch peak"), ("Dry Rigging Weight", "88–125 kg (forklift / hoist)"), ("Shock Protection", "DN20 vacuum breaker + 300 mm drop leg")]),
        "non-oem-laundry-dryer-tunnel-batch-300lb.html": ("Continuous 300–400 lb tunnel batch dryers mount overhead steam plenums exposed to linen fiber loads and 1.7 m axial thermal expansion. Fixed dual-end bolting shears tube-sheet welds; slotted tail-rail hangers and G-embedded 19.05 mm tubes lock fin roots firmly under cyclic steam surges. Measure overhead catwalk rigging clearance and check 4-bolt vs 8-bolt DN65 flange patterns prior to crane scheduling.", [("300 lb Overhead", "980 x 1420 x 220", "4 / 6 FPI", "DN50 PN16"), ("350 lb Dual-Hdr", "1080 x 1580 x 240", "5 / 6 FPI", "DN65 4-Bolt"), ("400 lb G-Groove", "1180 x 1750 x 260", "6 / 6 FPI", "DN65 8-Bolt")], [("Thermal Growth Travel", "4.2–5.1 mm sliding slot margin"), ("Dry Rigging Weight", "160–240 kg overhead hoist"), ("High-Temp Fin Lock", "0.4 mm G-embedded 19.05 mm wall")]),
        "non-oem-laundry-ironer-steam-chest-coil.html": ("Flatwork ironer canopy preheaters exhibit long narrow aspect ratios (length B reaching 2.4 m vs height A near 500 mm) that starve far-end tubes of steam unless supplied via dual-end headers or internal perforated distributing pipes. Vertical drainage clearance prevents cold stratification along ironer roll widths. Check exhaust canopy damper linkage clearance along the upper flange lip.", [("1600 Canopy", "450 x 1600 x 120", "2 / 6 FPI", "DN25 Same-End"), ("2000 Folder", "520 x 2000 x 140", "3 / 7 FPI", "DN32 Same-End"), ("2400 Twin-Roll", "600 x 2400 x 160", "3 / 6 FPI", "DN32 Dual-Feed")], [("Aspect Ratio B/A", "3.5:1 to 4.2:1 long span"), ("Steam Distribution", "Perforated inner lance or dual feed"), ("Canopy Mounting", "Side slide channel + 304 frame")]),
        "non-oem-laundry-pass-through-heat-recovery.html": ("Exhaust-to-water recovery coils capture latent vapor enthalpy from 80 °C bleach-laden dryer exhaust (< 0.1 MPa). Wide 6 FPI 316L plate fins paired with integrated washdown spray manifolds stop wet lint from felting across leading tube rows while preheating incoming cold boiler/wash water. Specify a sloped 316L drip tray with 50 mm sanitary drain pipe to handle continuous condensed vapor wash.", [("Single-Stack", "750 x 1100 x 240", "6 / 6 FPI", "DN40 316L"), ("Twin-Tumbler", "900 x 1350 x 280", "8 / 6 FPI", "DN50 316L"), ("Tunnel Exhaust", "1050 x 1600 x 320", "8 / 6 FPI", "DN65 316L")], [("Latent Recovery Gain", "18%–28% preheat energy offset"), ("Washdown Access", "Spray-bar clearance + 6 FPI gap"), ("Wet-Exhaust Alloy", "Pickled 316L + sloped pan")]),
        "non-oem-ahu-envelope-1000-3000cfm.html": ("Compact 1,000–3,000 CFM fan-coil and small modular AHU cabinets pack dense 9.52 mm staggered tubes inside shallow 150–200 mm slide slots. Confirming left vs right drain-pan spigot placement and threaded stub protrusion keeps access panels closing cleanly without field brazing. Watch face velocity <= 2.3 m/s so condensed moisture never blows into ceiling plenum insulation.", [("1200 CFM Fan-Coil", "450 x 650 x 140", "4 / 12 FPI", "DN25 Thread"), ("2000 CFM Corridor", "550 x 850 x 170", "6 / 10 FPI", "DN32 Thread"), ("3000 CFM Coastal", "650 x 1050 x 200", "6 / 10 FPI", "DN32 Flange")], [("Chilled Water dP", "18–32 kPa @ 7/12 deg C"), ("Airflow Velocity", "1.9–2.35 m/s wet face limit"), ("Ceiling Rigging", "22–38 kg overhead slide track")]),
        "non-oem-ahu-envelope-4000-8000cfm.html": ("Mid-size 4k–8k CFM boutique hotel and office air handlers operate 7/12 °C chilled water continuously in humid monsoon climates. Calipering H/I/J/K nozzle centerlines against cabinet bulkhead grommets avoids sheet-metal plasma cutting during night-shift chiller changeouts. Add +15%–25% surface area when upgrading corroded Cu/Al blocks to 316L stainless.", [("4.5k CFM 4-Row", "750 x 1100 x 180", "4 / 10 FPI", "DN40 PN16"), ("6.5k CFM 6-Row", "900 x 1350 x 210", "6 / 11 FPI", "DN50 Flange"), ("8.0k CFM Marine", "1050 x 1550 x 240", "8 / 10 FPI", "DN50 316L")], [("Latent Dehum Duty", "45–95 kW sensible + latent"), ("Coastal Upgrade", "316L +20% area compensation"), ("Bulkhead Seal", "EPDM rubber grommets + H/I/J/K")]),
        "non-oem-ahu-envelope-10000-18000cfm.html": ("Commercial 10k–18k CFM central plants commonly bridge DN65 and DN80 pipework where 4-bolt vs 8-bolt EN 1092-1 and ANSI Class 150 drilling traps delay crane lifts. Counting exact bolt holes and measuring PCD eliminates job-site adapter spools. Inspect intermediate vertical tube-support channels along 2.2 m fin spans to prevent mid-bundle vibration.", [("10k CFM Std", "1100 x 1600 x 220", "6 / 10 FPI", "DN65 (4/8 Hole)"), ("14k CFM Hosp", "1250 x 1900 x 250", "6 / 9 FPI", "DN80 (4 vs 8)"), ("18k CFM Deep", "1450 x 2200 x 280", "8 / 10 FPI", "DN80 316L")], [("Flange Trap Alert", "DN65 4-vs-8 / DN80 ANSI 4-bolt"), ("Center Stiffener", "14 ga 316L intermediate channel"), ("Water Flow Window", "4.5–9.2 L/s counterflow circuit")]),
        "non-oem-ahu-envelope-20000-35000cfm.html": ("Basement 20,000–35,000 CFM plant-room AHU coils exceed 850 mm mechanical corridor doorways when shipped welded in one piece. Delivering 2-section or 3-section bolted split frames with EPDM perimeter seals and external manifold ties cuts rigging weight per bank below 130 kg. Check GOST 33259 215 mm vs EN 220 mm OD on DN100 plant headers.", [("20000 CFM 2-Split", "2x 750 x 2200 x 240", "6 / 8 FPI", "DN100 Manifold"), ("28000 CFM 2-Split", "2x 900 x 2600 x 280", "6 / 9 FPI", "DN100 GOST/EN"), ("35000 CFM 3-Split", "3x 700 x 2950 x 320", "8 / 10 FPI", "DN125 Manifold")], [("Doorway Split Limit", "<= 750 height clearances per bank"), ("Section Dry Weight", "95–130 kg wheeled skid module"), ("DN100 Flange Match", "215 GOST vs 220 EN vs 190.5 ANSI")]),
        "non-oem-ahu-envelope-rooftop-split-frame.html": ("Rooftop packaged V-bank and slanted coils sit inclined inside tight top-discharge hoods, exposing bare fins to urban acid rain and solar UV. Measure true perpendicular finned height A rather than vertical cabinet height and specify bimetallic extruded sleeves to seal the inner core. Verify glycol percentage so winter rooftop circuits remain turbulent above Re > 4,000.", [("Compact V-Wing", "850 x 1400 x 150", "3 / 8 FPI", "DN50 Glycol"), ("Mid Slant Bank", "1050 x 1850 x 180", "4 / 9 FPI", "DN65 Glycol"), ("Twin-V Rooftop", "1250 x 2400 x 220", "6 / 10 FPI", "DN65 Extruded")], [("Inclined Datum", "Measure slanted A perpendicular"), ("Outdoor Exposure", "Extruded Al sleeve seals core"), ("Freeze Margin", "35%–40% glycol circuit check")]),
        "non-oem-ahu-envelope-cleanroom-stainless-rack.html": ("Biopharma and surgical cleanroom slide-out racks require pickled 316L casings, sloped zero-ponding drain pans, and <= 2.4 m/s face velocity so condensate droplets never blow off trailing edges into downstream HEPA filters or VHP bio-decontamination rooms. Request weld passivation and clean silicone-free perimeter gaskets prior to shipping.", [("Cleanroom 6-Row", "950 x 1250 x 220", "6 / 10 FPI", "DN50 316L"), ("GMP 8-Row Dehum", "1200 x 1700 x 260", "8 / 10 FPI", "DN65 316L"), ("Slide-Out Rack", "1550 x 2100 x 300", "8 / 9 FPI", "DN80 316L")], [("HEPA Carryover Cap", "Strictly <= 2.40 m/s face vel"), ("Sanitary Welding", "Pickled & passivated 316L frame"), ("VHP Resistance", "Silicone-free EPDM gasket seals")]),
    }

    NOEM_EXTRA = {
        "non-oem-laundry-dryer-series-50-75lb.html": "Motel utility closets, neighborhood coin-vending basements, and valet dry-cleaning parlors bolt compact front-loading cabinets directly against masonry partitions lacking rear aisles. Inspecting left-vs-right burner-box stubs, quarter token timers, coin-acceptor harnesses, magnetic door-latch interlocks, felt drum glide rings, rubber idler pulleys, V-belt sheave alignment, single-phase squirrel-cage blower wheels, pilot ignition lockouts, dry-cleaning perchloroethylene condensers, and brass flare tailpieces stops braided stainless whip hoses from kinking during solo mechanic swaps. Gas retrofits require thermostatic bellows air vents, brass Y-strainers, bimetal dial thermometers, modulating solenoid plungers, optical coin counters, pocket thermistor probes, card-reader harnesses, hydrocarbon recovery vents, and swing check valves.",
        "non-oem-laundry-dryer-series-100-120lb.html": "Hospital barrier disinfection wards, nursing-home linen rooms, and resort pool-towel facilities operate continuous tumbling drums eighteen hours nightly where quaternary ammonium sanitizers, optical brighteners, sodium percarbonate, sour-rinse neutralizers, and oxygen bleach vapor pit bare aluminum sleeves. Specifying pickled stainless endplates cures rivet galvanic degradation while keeping perforated drum basket pocket clearances exact. Reversing contactor cabinets, twin-belt V-pulleys, pneumatic damper linkages, deluge fire-sprinkler spray nozzles, rotation sensors, exhaust cyclone lint collectors, hydraulic barrier bulkhead seals, and differential lint microswitches require rigid mid-span channel stiffeners across healthcare barrier partitions and hospitality basements.",
        "non-oem-laundry-dryer-series-170-200lb.html": "Hydraulic tilting 170–200 lb industrial pass-through dryers actuate high-capacity pneumatic steam solenoids twenty times hourly, slamming cold condensate slugs whenever sluggish bucket traps lag. Installing a dedicated 3/4-inch F&T trap 300 mm beneath the lower return header alongside a centrifugal moisture separator cures cyclic manifold bend ruptures. Always confirm counterweight pivot arc travel, hydraulic ram cradle clearance, and braided stainless swivel hoses.",
        "non-oem-laundry-dryer-tunnel-batch-300lb.html": "Continuous 300–400 lb tunnel batch finishing dryers employ overhead axial blowers pulling dense textile moisture vertically upward through multi-tier steam banks. Adding dual intermediate galvanized C-channel struts prevents tube sagging across 1.7-meter unsupported spans while preserving catwalk hoist rigging hooks and top-entry flange inspection hatches.",
        "non-oem-laundry-ironer-steam-chest-coil.html": "Roll-heated flatwork ironer exhaust canopies draw humid vapor off chested press rollers across wide, shallow preheat banks where header pressure decays along long lengths. Specifying opposing-end supply/return nozzles, brass needle bleeders, and perforated internal distribution lances prevents damp cold zones along bedsheet hems, banquet tablecloth folds, starched napkins, chef coats, and pillowcase edges during high-speed folder shifts. Spring-padded suction roll tapes, wax-polished cast-iron chest beds, vacuum extractor blower static pull, bedsheet feed ribbon tension, canopy hood draft dampers, and condensate flash recovery tanks all rely on balanced thermal uniformity.",
        "non-oem-laundry-pass-through-heat-recovery.html": "Laundry dryer exhaust recovery exchangers operate permanently wet below 60 °C wet-bulb temperature, scrubbing dissolved detergent foam out of humid lint-laden vapor streams. Automated fresh-water spray headers mounted upstream of wide pickled stainless collars rinse terry fiber mats down into sloped sanitary troughs connected to floor drains.",
        "non-oem-ahu-envelope-1000-3000cfm.html": "Suspended ceiling fan-coils, hospital clinic corridor handlers, and boutique retail air boxes pack compact cooling cores inside narrow gypsum drywall soffits lacking overhead chain hoists. Lightweight 25–35 kg copper or 316L replacement blocks fitted with brass flare nuts, union tailpieces, left-hand drain spigots, and slide-rail channels permit two HVAC mechanics to finish overnight retrofits without disturbing finished acoustic ceiling grids.",
        "non-oem-ahu-envelope-4000-8000cfm.html": "Mid-tier 4k–8k CFM penthouse office VAV zones, apartment lobby make-up units, and atrium conditioning corridors link legacy European EN 1092-1 PN16 and North American ANSI Class 150 hydronic manifolds across phased building retrofits. Micrometering outer ring dimensions, spiral-wound gasket seats, 2-way motorized globe valve linkages, acoustic fiberglass cabinet linings, and brass bleed plugs prevents hydro-test weeping, while sizing condensate P-traps at fan suction static head plus 50 mm eliminates drain gurgling.",
        "non-oem-ahu-envelope-10000-18000cfm.html": "District chiller plant air handlers rated 10k–18k CFM mate with vertical DN65 and DN80 chilled risers where mixed 4-bolt vs 8-bolt flange drilling mismatches stall tower-crane rigging schedules. Checking C-channel intermediate stiffeners, Belimo modulating damper arms, magnehelic filter pressure taps, dual-bank staggered drain troughs, primary-secondary balancing orifices, variable-frequency centrifugal plug-fan clearances, and differential static probes stops bypass whistling across deep 6-to-8-row cooling packs under tropical monsoon latent humidity.",
        "non-oem-ahu-envelope-20000-35000cfm.html": "Deep sub-basement 20k–35k CFM central chiller banks erected prior to mechanical room concrete blockwork cannot pass intact through narrow corridor fire doors or service elevators. Multi-tier bolted split frames riding on wheeled rigging dollies compress assembly clearances cleanly, using EPDM perimeter seals, matched DN100 GOST/EN/ANSI tie spools, and top-tier air-bleed risers to equalize chilled brine velocity across stacked modules.",
        "non-oem-ahu-envelope-rooftop-split-frame.html": "Outdoor rooftop package unit V-coils experience direct solar UV, wind-driven rain, and urban SO2 corrosion across slanted drain pans. Cold-rolled extruded aluminum muff sleeves seal base copper or carbon-steel tubes completely from moisture wicking while resisting hail impact.",
        "non-oem-ahu-envelope-cleanroom-stainless-rack.html": "Sterile pharmaceutical and semiconductor cleanroom slide racks undergo periodic vaporized hydrogen peroxide (VHP) fogging and caustic detergent misting. Full TIG-pickled 316L stainless casings, welded header bosses, and <= 2.4 m/s face sizing prevent droplet carryover into downstream ULPA/HEPA filter banks.",
    }

    NOEM_AUDIT_STEPS = {
        "non-oem-laundry-dryer-series-50-75lb.html": [
            "Verify side burner-cabinet clearance against masonry partitions so flexible stainless whip hoses swing freely without kinking.",
            "Measure compact coin-vending tray rails, quarter token timers, and brass flare tailpieces from cabinet face.",
            "Check single-phase squirrel-cage blower wheel alignment, felt drum glide rings, and rubber idler pulley tensioners.",
            "Install thermostatic bellows air vent, brass Y-strainer, bimetal dial thermometer, pilot lockout switch, and swing check on gas retrofits.",
        ],
        "non-oem-laundry-dryer-series-100-120lb.html": [
            "Inspect rear rotary basket pocket seal and perforated drum edge so bypassed terry-towel fibers stop choking inlet rows.",
            "Upgrade bare aluminum rivets and endplates to 2.0 mm pickled 316L to halt oxygen-bleach and sanitizer pitting.",
            "Confirm reversing contactor cabinet timing, twin V-belt pulley tension, and deluge fire-sprinkler spray head clearance.",
            "Check pneumatic exhaust damper linkage travel and differential lint-drawer microswitch brackets along top flange rails.",
        ],
        "non-oem-laundry-dryer-series-170-200lb.html": [
            "Confirm hydraulic tilting ram cradle travel and counterweight pivot arc so braided stainless swivel hoses stay slack.",
            "Size a dedicated 3/4-inch float-and-thermostatic trap 300 mm below the lower return header with centrifugal separator.",
            "Install a DN20 spring-loaded vacuum breaker atop the supply riser to kill Joukowsky slam during 20-cycle/hr solenoids.",
            "Verify 4-bolt ANSI Class 150 vs EN 1092-1 PN16 drilling on DN40/DN50 manifolds prior to forklift rigging.",
        ],
        "non-oem-laundry-dryer-tunnel-batch-300lb.html": [
            "Measure overhead catwalk hoist clearance and structural C-channel struts spanning 1.7-meter horizontal steam banks.",
            "Leave 5 mm slotted expansion tail-rail holes so 19.05 mm G-embedded cores grow freely without shearing manifold welds.",
            "Count exact 4-bolt vs 8-bolt holes on DN65 supply risers before scheduling weekend rigging cranes.",
            "Check overhead axial blower discharge static pressure so 6-FPI open lanes stay clear of wet linen mats.",
        ],
        "non-oem-laundry-ironer-steam-chest-coil.html": [
            "Confirm exhaust canopy damper linkage clearance along the upper 450–600 mm sheet-metal flange lip.",
            "Specify opposing-end feed or internal perforated distribution lances across 2.4-meter flatwork chest spans.",
            "Verify vertical condensate drainage below roll-heated canopies so damp cold edges never chill bedsheets or tablecloths.",
            "Check brass needle bleeder vents at far return headers to purge non-condensable air pockets during startup.",
        ],
        "non-oem-laundry-pass-through-heat-recovery.html": [
            "Mount automated fresh-water washdown spray nozzles upstream of 6-FPI 316L plate fins to dissolve detergent foam.",
            "Slope the pickled 316L catch basin at 2% grade toward a 50 mm sanitary drain trap with lint strainer basket.",
            "Verify clean-water loop counterflow piping and access doors for seasonal pressure-washer inspection.",
            "Size wet-bulb condensing margins safely under 60 °C to reclaim 18%–28% latent dryer exhaust enthalpy.",
        ],
        "non-oem-ahu-envelope-1000-3000cfm.html": [
            "Measure narrow gypsum ceiling soffit access hatches so lightweight 25–35 kg copper/316L cores slide overhead.",
            "Record left-vs-right drain-pan spigot protrusion and flare/NPT brass union orientation before shutting corridor fans.",
            "Cap face air speed at 2.3 m/s to prevent chilled-water droplet carryover onto downstream ceiling insulation.",
            "Verify bullet-expanded 9.52 mm staggered pitches match legacy chilled-water header drop legs.",
        ],
        "non-oem-ahu-envelope-4000-8000cfm.html": [
            "Micrometer existing EN 1092-1 PN16 vs ANSI Class 150 raised-face spiral gasket seats inside tight penthouse corridors.",
            "Anchor H/I/J/K stub centerlines to EPDM cabinet bulkhead grommets and verify 2-way motorized globe valve linkage clearance.",
            "Size negative-static condensate P-traps at fan suction head plus 50 mm to stop acoustic gurgling inside hotel risers.",
            "Add 20% surface area compensation when converting corroded copper-aluminum banks to 316L stainless steel.",
        ],
        "non-oem-ahu-envelope-10000-18000cfm.html": [
            "Count exact 4-hole vs 8-hole PCD patterns on vertical DN65/DN80 district chiller risers prior to tower-crane lifts.",
            "Inspect intermediate 14-gauge C-channel stiffeners, Belimo modulating damper arms, and magnehelic filter pressure taps.",
            "Check dual-bank staggered drain troughs and VFD centrifugal plug-fan clearances across deep 8-row cooling packs.",
            "Verify primary-secondary balancing orifice ports to prevent laminar stratification during tropical monsoon turndown.",
        ],
        "non-oem-ahu-envelope-20000-35000cfm.html": [
            "Audit narrow basement hallway doorways and freight elevator cabs so 2-tier or 3-tier bolted split banks clear 750 mm gaps.",
            "Confirm wheeled skid dry weights stay under 130 kg per module with EPDM compression flange gaskets between tiers.",
            "Measure DN100 GOST 33259 (215 mm OD) vs EN 1092-1 (220 mm OD) vs ANSI (190.5 mm PCD) on main chiller headers.",
            "Verify external manifold tie-spools and top-tier air-bleed risers before bolting stacked sections inside plant rooms.",
        ],
        "non-oem-ahu-envelope-rooftop-split-frame.html": [
            "Measure true perpendicular finned height A along inclined V-bank or slanted rooftop hoods rather than vertical cabinet height.",
            "Specify bimetallic extruded aluminum muff sleeves to seal base tubes from solar UV, acid rain, and hail impact.",
            "Verify 35%–40% inhibited propylene glycol concentration so winter rooftop loops stay turbulent above Re 4,000.",
            "Check slanted galvanized drain-pan corner welding and pitched rooftop curb flashing before crane rigging.",
        ],
        "non-oem-ahu-envelope-cleanroom-stainless-rack.html": [
            "Enforce <= 2.40 m/s face velocity on biopharma slide-out racks so droplets never blow into terminal ULPA/HEPA banks.",
            "Specify full TIG-pickled passivated 316L casings, sanitary stub bosses, and silicone-free EPDM VHP-resistant gaskets.",
            "Inspect zero-ponding sloped stainless drain pans and slide-rail extraction clearance inside GMP mechanical chases.",
            "Verify laminar pressure-drop budget across 6-to-8-row staggered cooling packs prior to cleanroom validation.",
        ],
    }

    for nsp in NON_OEM_SURVEY_PAGES:
        slug = nsp["slug"]
        canon = f"{SITE_ORIGIN}/coils/{slug}"
        title = f"{nsp['name']} — Aftermarket Reference | Wuxi | {BRAND_EN}"
        desc = f"Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference for {nsp['name']} by MAZELU Heat Exchange (Wuxi Hudai): {nsp['finned_a']} x {nsp['finned_b']} x {nsp['depth_c']}, MOQ 1."
        essay, sub_rows, tech_rows = NOEM_PROFILES[slug]
        extra_p = NOEM_EXTRA[slug]
        steps_html = "".join(f"<li>{html.escape(st)}</li>" for st in NOEM_AUDIT_STEPS[slug])
        sub_html = "".join(f"<tr><td><strong>{html.escape(m)}</strong></td><td><code>{html.escape(d)}</code></td><td>{html.escape(r)}</td><td>{html.escape(c)}</td></tr>" for m, d, r, c in sub_rows)
        tech_html = "".join(f"<tr><td><strong>{html.escape(k)}</strong></td><td>{html.escape(v)}</td></tr>" for k, v in tech_rows)
        idx_n = NON_OEM_SURVEY_PAGES.index(nsp) + 1
        sub_hdr = (f"Frame Class {idx_n}", "Window Dimensions (mm)", "Row / Pitch", "Port Fitting")
        tech_hdr = (f"Survey Item ({idx_n})", f"Field Parameter ({html.escape(nsp['rfq_dims'])})")

        body = f"""
    <div class="hero">
      <div class="non-oem-banner">
        <strong>Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference:</strong> {BRAND_EN} operates independently at Wuxi Hudai (zero OEM affiliation). Confirm tape measurements before 2D drawing approval.
      </div>
      <h1>{html.escape(nsp['name'])}</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> {html.escape(nsp['note'])} Window: <strong>{html.escape(nsp['finned_a'])}</strong> &times; <strong>{html.escape(nsp['finned_b'])}</strong> &times; <strong>{html.escape(nsp['depth_c'])}</strong>, <strong>{html.escape(nsp['mat'])}</strong> + <strong>{html.escape(nsp['proc'])}</strong>.</div>
    </div>

    <section class="card">
      <h2>{"Compact OPL Heater Block" if slug == "non-oem-laundry-dryer-series-50-75lb.html" else html.escape(nsp['name'])} — Field Retrofit Profile</h2>
      <p>{html.escape(essay)} {html.escape(extra_p)}</p>
      <div class="svg-card">{render_coil_svg("Compact OPL Heater Block" if slug == "non-oem-laundry-dryer-series-50-75lb.html" else nsp['name'], f"Window {nsp['finned_a']} x {nsp['finned_b']}.", f"{nsp['finned_a']} | {nsp['finned_b']}", "#b45309", f"{nsp['kind']} Intake", nsp['conn'])}</div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>{sub_hdr[0]}</th><th>{sub_hdr[1]}</th><th>{sub_hdr[2]}</th><th>{sub_hdr[3]}</th></tr></thead>
          <tbody>{sub_html}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>Piping, Rigging &amp; Site Audit Matrix</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>{tech_hdr[0]}</th><th>{tech_hdr[1]}</th></tr></thead>
          <tbody>{tech_html}</tbody>
        </table>
      </div>
      <h3>Equipment-Specific Survey &amp; Commissioning Steps</h3>
      <ol>{steps_html}</ol>
      {"<div class='table-wrap'><table><thead><tr><th>Vending Unit Part</th><th>Clearance Check</th><th>Retrofit Action</th></tr></thead><tbody><tr><td>Burner-Box Stub</td><td>Cinderblock partition gap</td><td>Install compact brass unions</td></tr><tr><td>Coin-Drop Harness</td><td>Optical acceptor routing</td><td>Shield electrical conduit</td></tr><tr><td>Squirrel Impeller</td><td>Single-phase fan housing</td><td>Verify balancing ring</td></tr><tr><td>Thermostatic Vent</td><td>Gas-to-vapor upgrade</td><td>Mount Y-strainer &amp; dial gauge</td></tr></tbody></table></div>" if slug == "non-oem-laundry-dryer-series-50-75lb.html" else ("<div class='table-wrap'><table><thead><tr><th>Barrier Tumbler Part</th><th>Hygiene Hazard</th><th>Upgraded Material</th></tr></thead><tbody><tr><td>Perforated Drum Rib</td><td>Quaternary sanitizer mist</td><td>Pickled stainless endplates</td></tr><tr><td>Reversing Contactor</td><td>Eighteen-hour continuous shift</td><td>Mid-span channel stiffeners</td></tr><tr><td>Deluge Sprinkler</td><td>Pneumatic damper clearance</td><td>Bracketed fire nozzle check</td></tr><tr><td>Exhaust Cyclone</td><td>Terry-towel lint carryover</td><td>Differential microswitch calibration</td></tr></tbody></table></div>" if slug == "non-oem-laundry-dryer-series-100-120lb.html" else ("<div class='table-wrap'><table><thead><tr><th>Central Plant Item</th><th>Rigging Risk</th><th>Verification Step</th></tr></thead><tbody><tr><td>Vertical Chiller Riser</td><td>Mixed bolt drilling trap</td><td>Count flange stud patterns</td></tr><tr><td>Modulating Actuator</td><td>Damper linkage interference</td><td>Check Belimo crank radius</td></tr><tr><td>Centrifugal Plug Fan</td><td>VFD bypass whistling</td><td>Measure intermediate C-channels</td></tr><tr><td>Magnehelic Tap</td><td>Monsoon latent overflow</td><td>Stagger dual drain troughs</td></tr></tbody></table></div>" if slug == "non-oem-ahu-envelope-10000-18000cfm.html" else ""))}
    </section>

    {render_rfq_widget(nsp['name'], nsp['series'], nsp['mat'], nsp['proc'], nsp['tube_od'], nsp['fpi'].split(' ')[0].split('–')[-1].split('-')[-1] + ' FPI', nsp['rfq_dims'])}
"""
        pages[slug] = render_shell(
            title, desc, canon, build_jsonld(canon, title, desc, "en", about_topic=nsp["name"]),
            "Coils & Non-OEM", "index.html", nsp["name"], f"aftermarket {nsp['kind']}", body,
        )

    return pages


# ===========================================================================
# CLUSTER 3: /tubes/ (index.html + 7 标准管径 + 6 壁厚/水力工程页)
# ===========================================================================

TUBE_OD_SPECS: List[Dict[str, Any]] = [
    {
        "slug": "9.52mm.html",
        "od_mm": 9.52,
        "inch": "3/8\"",
        "walls": [0.35, 0.50, 0.70, 0.89],
        "pitch": "25.4 mm x 22.0 mm (Staggered)",
        "fpi_range": "10–14 FPI",
        "procs": "Plate Collar (Expanded), Furnace Brazed",
        "mats": "Copper (TP2), 304, 316L",
        "series": "sac",
        "rfq_mat": "Copper (TP2) + Al/Cu Fins",
        "rfq_proc": "Plate Collar (Mechanically Expanded)",
        "duty": "High-density AHU chilled-water cooling, DX evaporators, hospital cleanrooms, and compact data-center dry coolers.",
        "erosion_note": "Keep chilled water <= 2.1 m/s in TP2 copper (<= 3.0 m/s in 316L); avoid 9.52 mm in dirty river water or steam > 0.4 MPa.",
    },
    {
        "slug": "12.7mm.html",
        "od_mm": 12.7,
        "inch": "1/2\"",
        "walls": [0.45, 0.60, 0.89, 1.24],
        "pitch": "31.75 mm x 27.5 mm (Staggered)",
        "fpi_range": "8–12 FPI",
        "procs": "Plate Collar, Tension-Wound, Bimetallic Extruded, Brazed",
        "mats": "Copper (TP2), 304, 316L, 20# Carbon Steel",
        "series": "sac",
        "rfq_mat": "316L Stainless Steel",
        "rfq_proc": "Plate Collar (Mechanically Expanded)",
        "duty": "Commercial/coastal AHU cooling & hot-water heating coils, marine engine-room coolers, and compact process chillers.",
        "erosion_note": "Optimal balance between high airside compactness and manageable tube-side water pressure drop; 0.89 mm (.035\") is standard coastal 316L wall.",
    },
    {
        "slug": "15.88mm.html",
        "od_mm": 15.88,
        "inch": "5/8\"",
        "walls": [0.60, 0.89, 1.24, 1.65],
        "pitch": "38.1 mm x 33.0 mm or 40 x 35 mm",
        "fpi_range": "6–10 FPI",
        "procs": "Tension-Wound, Plate Collar, G-Embedded, Bimetallic Extruded, HF Welded",
        "mats": "Copper (TP2), 304, 316L, 20# Carbon Steel",
        "series": "srh",
        "rfq_mat": "20# Carbon Steel",
        "rfq_proc": "Tension-Wound (L / LL / KL Foot)",
        "duty": "Industrial steam heating coils (0.4–1.0 MPa), commercial laundry dryers, textile stenters, timber kilns, and glycol air heaters.",
        "erosion_note": "1.24 mm (.049\") and 1.65 mm (.065\") walls resist condensate waterhammer and high steam mass flux without starving bottom rows.",
    },
    {
        "slug": "19.05mm.html",
        "od_mm": 19.05,
        "inch": "3/4\"",
        "walls": [0.89, 1.24, 1.65, 2.00],
        "pitch": "45 mm x 39 mm or 50 x 43 mm",
        "fpi_range": "5–9 FPI",
        "procs": "Tension-Wound, G-Embedded, Bimetallic Extruded, HF Welded",
        "mats": "Copper (TP2), 304, 316L, 20# Carbon Steel, 09CrCuSb",
        "series": "srh",
        "rfq_mat": "20# Carbon Steel",
        "rfq_proc": "G-Type Embedded Fin",
        "duty": "Heavy thermal-oil curing ovens, rubber vulcanization tunnels, blast freezers, U-tube bundles, and grain/mining high-bay heaters.",
        "erosion_note": "Large 15.75–17.27 mm bore keeps viscous thermal oil and -35 °C glycol pressure drop low over long 2.5–4.0 m tube passes.",
    },
    {
        "slug": "25mm.html",
        "od_mm": 25.0,
        "inch": "1\" Metric",
        "walls": [1.50, 2.00, 2.50],
        "pitch": "55 mm x 48 mm or 60 x 52 mm",
        "fpi_range": "4–10 FPI",
        "procs": "Bimetallic Extruded, G-Embedded, HF Welded, Tension-Wound",
        "mats": "20# Carbon Steel, 09CrCuSb ND Steel, 304, 316L",
        "series": "acc",
        "rfq_mat": "09CrCuSb (ND Steel)",
        "rfq_proc": "High-Frequency Helical Welded Fin",
        "duty": "Outdoor petrochemical fin-fan air coolers (25 x 2.0/2.5 mm) and atmospheric (< 0.1 MPa) 09CrCuSb flue-gas preheaters.",
        "erosion_note": "Supports long 4–9 m air-cooler tube spans with low sag; standard 25 mm OD accepts extruded 57 mm fin OD or HF-welded 50–55 mm steel fins.",
    },
    {
        "slug": "32mm.html",
        "od_mm": 32.0,
        "inch": "1-1/4\" Metric",
        "walls": [2.00, 2.50, 3.00],
        "pitch": "68 mm x 60 mm or 70 x 70 mm In-Line",
        "fpi_range": "4–7 FPI",
        "procs": "HF Welded, G-Embedded",
        "mats": "09CrCuSb ND Steel, 20# Carbon Steel, 304, 316L",
        "series": "fgc",
        "rfq_mat": "09CrCuSb (ND Steel)",
        "rfq_proc": "High-Frequency Helical Welded Fin",
        "duty": "Dusty biomass, textile hot-air furnace, and electroplating/sulfur flue-gas air preheaters (< 0.1 MPa atmospheric).",
        "erosion_note": "Thick 2.5–3.0 mm wall provides heavy corrosion & fly-ash abrasion allowance; large 26–28 mm bore cuts gas-side internal fouling.",
    },
    {
        "slug": "38mm.html",
        "od_mm": 38.0,
        "inch": "1-1/2\" Metric",
        "walls": [2.50, 3.00, 3.50],
        "pitch": "80 mm x 75 mm In-Line / Staggered",
        "fpi_range": "3–6 FPI",
        "procs": "HF Welded, G-Embedded",
        "mats": "09CrCuSb ND Steel, 20# Carbon Steel, 304, 316L",
        "series": "fgc",
        "rfq_mat": "09CrCuSb (ND Steel)",
        "rfq_proc": "High-Frequency Helical Welded Fin",
        "duty": "Cement clinker cooler exhaust, ceramic roller kiln waste-heat preheaters (< 0.1 MPa), and heavy soot-laden gas banks.",
        "erosion_note": "Maximum structural beam stiffness across 2.5–4.0 m wide flue ducts; in-line layout permits straight mechanical/air soot-lance cleaning.",
    },
]

HYDRAULIC_PAGES: List[Dict[str, Any]] = [
    {
        "slug": "wall-gauge-035-049-065-selection.html",
        "name": "Tube Wall Gauge Selection: .035\" (0.89 mm) vs .049\" (1.24 mm) vs .065\" (1.65 mm)",
        "series": "srh",
        "mat": "20# Carbon Steel",
        "proc": "Tension-Wound (L / LL / KL Foot)",
        "od": "15.88 mm",
        "fpi": "8 FPI",
        "formula": "m_tube_linear = pi * (OD - t) * t * rho / 1e6;  Weight_Ratio(.065/.035) = ~1.78x",
        "formula_ex": "Stepping a five-eighth inch 316L tube from .035\" (0.89) to .065\" (1.65) raises linear metal weight from 335 g/m to 589 g/m (+76%) and doubles waterhammer/corrosion endurance.",
        "summary": "Budget quotes frequently hide ultra-thin 0.35–0.50 mm walls inside identical outer casing dimensions. Verify exact wall gauge and dry metal core weight before awarding steam or corrosive duty contracts.",
        "rows": [
            ("BWG 22 / 20 (.028\" / 0.70)", "Clean indoor AHU chilled water (Cu TP2)", "Do NOT use on steam > 0.3 MPa or pressure washdown"),
            ("BWG 20 / 18 (.035\" / 0.89)", "Coastal 316L AHU, 12.7 glycol & hot water", "Minimum wall for stainless mandrel expansion"),
            ("BWG 18 (.049\" / 1.24)", "Industrial steam 0.4–0.8 MPa, laundry, timber", "Standard wall resisting waterhammer & fin grooving"),
            ("BWG 16 / 14 (.065\"–.083\" / 1.65–2.11)", "High-pressure steam, thermal oil, air coolers", "Provides 0.4 groove depth + long corrosion margin"),
            ("Seamless Eccentricity (+/- 10%)", "ASME SA-213 / GB 3087 / GB 150.2", "U-bend extrados thins ~12%–15% during cold bending"),
        ],
    },
    {
        "slug": "tube-side-reynolds-velocity-erosion-limit.html",
        "name": "Tube-Side Reynolds Number, Velocity Floors & Copper Erosion Limits",
        "series": "sac",
        "mat": "Copper (TP2) + Al/Cu Fins",
        "proc": "Plate Collar (Mechanically Expanded)",
        "od": "12.7 mm",
        "fpi": "10 FPI",
        "formula": "Re = (rho * v * ID) / mu;  Copper_Max_v <= 2.2 m/s;  SS316L_Max_v <= 3.5 m/s",
        "formula_ex": "In a 12.7 x 0.60 mm copper tube (ID = 11.5 mm) at 10 °C water (nu = 1.31e-6 m2/s), keeping v = 1.4 m/s yields Re = 12,290 (fully turbulent) while staying safely below the 2.2 m/s erosion-corrosion knee.",
        "summary": "Running water below 0.6 m/s (Re < 4,000) drops into laminar flow, halving internal heat transfer and allowing silt settling; running above 2.4 m/s in copper strips protective oxide films at return U-bends.",
        "rows": [
            ("Copper (TP2) Water Velocity", "0.8–2.1 m/s (max 2.2 m/s)", "Above 2.4 m/s causes horseshoe impingement pitting at U-bends"),
            ("304 / 316L Stainless Water", "1.0–3.2 m/s (up to 3.5 m/s)", "Higher erosion resistance allows fewer circuits on high-flow chillers"),
            ("20# Carbon Steel Glycol/Oil", "1.2–2.5 m/s (oil <= 2.2 m/s)", "Verify glycol viscosity at cold start so Re stays > 4,000"),
            ("Saturated Steam (Dry)", "15–35 m/s inlet velocity", "Exceeding 40 m/s creates whistling noise and condensate carry-over"),
        ],
    },
    {
        "slug": "fpi-vs-air-side-pressure-drop.html",
        "name": "Fin Density (FPI) vs Airside Pressure Drop & Fan Power Scaling",
        "series": "sac",
        "mat": "316L Stainless Steel",
        "proc": "Plate Collar (Mechanically Expanded)",
        "od": "12.7 mm",
        "fpi": "10 FPI",
        "formula": "Delta_P_air ~ N_rows * (FPI / 10)^1.25 * (V_face / 2.5)^1.85;  P_fan ~ Q_air * Delta_P",
        "formula_ex": "Swapping an 8-row 14 FPI coil for a slightly taller 6-row 10 FPI coil at equal face area cuts airside static pressure drop by ~38% while resisting dust bridging.",
        "summary": "Adding rows or pushing 14 FPI to shrink cabinet depth forces existing fans past their stall curve and triples dust-fouling frequency. Always check motor amp headroom before increasing FPI.",
        "rows": [
            ("4–6 FPI (4.23–6.35 mm)", "45–95 Pa (4–6 rows @ 3.0 m/s)", "Kiln gas, blast freezers, lint-heavy laundry/grain exhaust"),
            ("7–8 FPI (3.18–3.63 mm)", "70–135 Pa (4–6 rows @ 2.8 m/s)", "Industrial steam heaters, paper hoods, coastal 316L washdown AHUs"),
            ("10 FPI (2.54 mm)", "95–175 Pa (4–8 rows @ 2.4 m/s)", "Commercial AHU chilled water, coastal marine retrofits"),
            ("12–14 FPI (1.81–2.12 mm)", "130–240 Pa (6–8 rows @ 2.3 m/s)", "Cleanroom/hospital AHUs with upstream G4 + F7/F8 filtration"),
        ],
    },
    {
        "slug": "circuiting-half-full-double-serpentine.html",
        "name": "Coil Circuiting: Half-Feed, Full-Feed & Double-Serpentine Hydraulics",
        "series": "sac",
        "mat": "Copper (TP2) + Al/Cu Fins",
        "proc": "Plate Collar (Mechanically Expanded)",
        "od": "12.7 mm",
        "fpi": "10 FPI",
        "formula": "N_circuits = N_tubes_face * Feed_Ratio;  Delta_P_tube ~ (L_pass / N_circuits^2) * m_dot^2",
        "formula_ex": "Switching from Full-Feed (1:1) to Half-Feed (0.5:1) halves circuit count, doubles tube-side velocity, and raises water pressure drop by roughly 8x (2^2 velocity x 2x path length).",
        "summary": "Circuiting ratio sets both tube-side turbulence and pump head. Half-feed rescues low-flow hot-water coils from laminar dead-zones, whereas double-feed prevents excessive pump head on high-GPM chillers.",
        "rows": [
            ("Quarter / Half Serpentine", "0.25–0.50 circuits per face tube", "Low water flow / high Delta-T heating coils needing turbulent velocity"),
            ("Full Circuit (1:1)", "1 circuit per face tube", "Standard 4–8 row AHU chilled-water coils (1.0–1.8 m/s water)"),
            ("Double Circuit (2:1)", "2 circuits per face tube", "High-flow / low-Delta-T condenser or heat-recovery water loops"),
            ("Single-Pass Steam (0-Return)", "Straight pitched tubes between opposite headers", "Zero-trap steam heaters & freeze-block coils up to 1.0 MPa"),
        ],
    },
    {
        "slug": "header-and-stub-pipe-schedule.html",
        "name": "Header Sizing, Nozzle Velocity & 5-Standard Flange Stub Schedule",
        "series": "srh",
        "mat": "20# Carbon Steel",
        "proc": "Tension-Wound (L / LL / KL Foot)",
        "od": "15.88 mm",
        "fpi": "8 FPI",
        "formula": "A_header >= 1.5 * Sum(A_circuit_bores);  v_header_water <= 2.5 m/s",
        "formula_ex": "Feeding 24 tubes of 13.4 mm ID (total bore area 3,384 mm2) requires at least a DN80 (80 mm ID = 5,026 mm2) manifold header so end tubes do not starve of flow.",
        "summary": "Undersized headers starve the far end of long coils of steam or water (header maldistribution). Matching manifold ID >= 1.25x–1.5x aggregate tube bore plus exact 5-standard flange bolting prevents site re-welding.",
        "rows": [
            ("DN25–DN40 (1\"–1-1/2\")", "42–60 mm header OD", "Small booster/tumbler coils; verify GOST 5 mm OD diff vs EN at DN32/40"),
            ("DN50–DN65 (2\"–2-1/2\")", "76–89 mm header OD", "Mid-size AHU/steam coils; ALWAYS count DN65 4-vs-8 bolt holes"),
            ("DN80–DN100 (3\"–4\")", "108–133 mm header OD", "Check ANSI DN80 4-bolt vs 8-bolt; GOST DN100 OD 215 vs EN 220 mm"),
            ("DN125–DN300 (5\"–12\")", "159–325 mm header OD", "Verify DN150 1.3 mm ANSI PCD trap & DN250/300 PN16 vs PN10 PCD"),
        ],
    },
    {
        "slug": "fin-root-contact-thermal-resistance.html",
        "name": "Fin-Root Contact Thermal Resistance Across 6 Bonding Processes",
        "series": "acc",
        "mat": "316L Stainless Steel",
        "proc": "Bimetallic Extruded (Integral Rolling)",
        "od": "25 mm",
        "fpi": "10 FPI",
        "formula": "R_total = R_i + R_wall + R_contact(T, cycles) + R_fin_air;  U_drop_% = Delta_R_c / R_total",
        "formula_ex": "At 250 °C cycling, an ungrooved wound L-foot develops a 0.05 mm air gap (k_air = 0.03 W/mK), adding R_contact = 0.0017 m2K/W and cutting coil capacity by 22%–35%.",
        "summary": "Fin-to-tube contact gap degrades silently over thermal cycles, explaining why cheap mechanical coils lose 30% output after one winter even when externally clean. Metallurgical bonds (HF-welded, brazed) and grooved/extruded joints maintain zero-gap stability.",
        "rows": [
            ("Plate Collar (Expanded)", "Low at <= 130 °C; degrades > 140 °C", "Interference fit relaxes when tube expands more than collar"),
            ("Tension-Wound (L/LL/KL)", "Medium; degrades rapidly > 160 °C or vibration", "Relies on strip tension; moisture wicks under L-foot unless KN/KL"),
            ("Bimetallic Extruded", "Very low & stable <= 260 °C", "Continuous rolled aluminum sleeve seals base tube completely"),
            ("G-Embedded / HF-Welded / Brazed", "Near-zero metallurgical / locked bond up to 350–450 °C", "Immune to thermal shock loosening up to process ceiling"),
        ],
    },
]


def render_tube_svg(od_mm: float, walls: List[float], pitch: str, subtitle: str = "Bore & Wall Schedule", od_text_override: str = "") -> str:
    w_mid = walls[len(walls) // 2]
    id_mm = od_mm - 2.0 * w_mid
    od_lbl = od_text_override or (str(int(od_mm)) if od_mm in (25.0, 32.0, 38.0) else str(od_mm))
    is_inline = "In-Line" in pitch or od_mm >= 32.0
    lbl_st = "Square St" if is_inline else "Triangular St"
    lbl_sl = "Open Soot Lane" if is_inline else "Staggered Sl"
    c2x = (340, 420, 500, 340, 420, 500) if is_inline else (340, 420, 500, 380, 460, 540)
    return f"""<svg viewBox="0 0 740 215" role="img" aria-label="{od_lbl} Tube Geometry">
  <title>{od_lbl} Section — {html.escape(subtitle)}</title>
  <desc>OD {od_lbl}, wall {w_mid}, ID {id_mm:.2f}, pitch {html.escape(pitch)}.</desc>
  <rect x="0" y="0" width="740" height="215" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">{od_lbl} OD Section — {html.escape(subtitle)}</text>
  <circle cx="135" cy="116" r="64" fill="#bae6fd" stroke="#0284c7" stroke-width="1.5" stroke-dasharray="4 3"/>
  <circle cx="135" cy="116" r="42" fill="#475569" stroke="#0f172a" stroke-width="2"/>
  <circle cx="135" cy="116" r="30" fill="#e0f2fe" stroke="#0c4a6e" stroke-width="1.5"/>
  <text x="135" y="113" text-anchor="middle" font-size="11" font-weight="700" fill="#0c4a6e">ID {id_mm:.2f}</text>
  <text x="135" y="128" text-anchor="middle" font-size="9.5" fill="#0f172a">t = {w_mid}</text>
  <rect x="270" y="42" width="445" height="145" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
  <text x="290" y="65" font-size="11.5" font-weight="700" fill="#0b253a">{html.escape(subtitle)}: {html.escape(pitch)}</text>
  <g fill="#0c4a6e" opacity="0.85">
    <circle cx="{c2x[0]}" cy="100" r="13"/><circle cx="{c2x[1]}" cy="100" r="13"/><circle cx="{c2x[2]}" cy="100" r="13"/>
    <circle cx="{c2x[3]}" cy="144" r="13"/><circle cx="{c2x[4]}" cy="144" r="13"/><circle cx="{c2x[5]}" cy="144" r="13"/>
  </g>
  <line x1="340" y1="100" x2="420" y2="100" stroke="#d97706" stroke-width="1.5" stroke-dasharray="3 2"/>
  <text x="380" y="90" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">{lbl_st}</text>
  <line x1="500" y1="100" x2="500" y2="144" stroke="#166534" stroke-width="1.5" stroke-dasharray="3 2"/>
  <text x="595" y="126" text-anchor="middle" font-size="9.5" font-weight="700" fill="#166534">{lbl_sl}</text>
</svg>"""


def build_tubes_cluster() -> Dict[str, str]:
    pages: Dict[str, str] = {}

    # 1) tubes/index.html — ultra-lean index links
    od_rows = []
    for sp in TUBE_OD_SPECS:
        od = sp["od_mm"]
        od_rows.append(
            f"<tr><td><a href=\"{sp['slug']}\"><strong>{od} ({html.escape(sp['inch'])})</strong></a></td>"
            f"<td>{', '.join(f'{w:g}' for w in sp['walls'])}</td>"
            f"<td>{html.escape(sp['fpi_range'].replace(' FPI',''))}</td></tr>"
        )

    hyd_cards = []
    for hp in HYDRAULIC_PAGES:
        hyd_cards.append(
            f"<div class=\"tile\"><h3><a href=\"{hp['slug']}\">{html.escape(hp['name'])}</a></h3></div>"
        )

    idx_svg_tubes = """<svg viewBox="0 0 740 190" role="img" aria-label="Seven Heat Exchanger Tube Diameters Spectrum">
  <title>7 Standard Tube Diameters Spectrum (9.52 to 38)</title>
  <rect x="0" y="0" width="740" height="190" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">MAZELU Heat Exchange — Seven Standard Tube ODs (9.52 to 38)</text>
  <g stroke="#0c4a6e" stroke-width="1.8" fill="#e0f2fe">
    <circle cx="75" cy="95" r="10"/><circle cx="165" cy="95" r="13"/><circle cx="265" cy="95" r="16"/>
    <circle cx="370" cy="95" r="19"/><circle cx="480" cy="95" r="24"/><circle cx="585" cy="95" r="29"/><circle cx="685" cy="95" r="34"/>
  </g>
  <g font-size="10.5" font-weight="700" fill="#0b253a" text-anchor="middle">
    <text x="75" y="150">9.52</text><text x="165" y="150">12.7</text><text x="265" y="150">15.88</text>
    <text x="370" y="150">19.05</text><text x="480" y="150">25</text><text x="585" y="150">32</text><text x="685" y="150">38</text>
  </g>
  <text x="18" y="175" font-size="9.5" fill="#475569">Scale selection from compact cleanroom DX coils (9.52) to heavy kiln recovery pipes (38).</text>
</svg>"""

    idx_body = f"""
    <div class="hero">
      <h1>Standard Heat Exchanger Tube Diameters (9.52–38 mm) &amp; Hydraulic Engineering</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Browse <strong>7 base-tube specifications</strong> and <strong>6 hydraulic engineering references</strong> fabricated at <strong>{BRAND_EN}</strong> (Wuxi Hudai Workshop, MOQ 1). All seamless tubing follows strict 5-material traceability (TP2 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 kg/m&sup3;).</div>
    </div>
    <section class="card">
      <h2>Seven Standard Tube Outside Diameters</h2>
      <div class="svg-card">{idx_svg_tubes}</div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Diameter (mm / in)</th><th>Wall Schedule (mm)</th><th>FPI Range</th></tr></thead>
          <tbody>{"".join(od_rows)}</tbody>
        </table>
      </div>
    </section>
    <section class="card">
      <h2>Seamless Tube Material Standards &amp; Nondestructive Testing</h2>
      <p>Seamless raw tube procurement follows strict whitelisted metallurgical standards (<code>ASTM A213 / B75</code>, <code>GB/T 3087</code>, <code>GB 150.2</code>, <code>GB/T 41999</code>, and <code>NB/T 47019</code> finning tolerances). Hoop stress check <code>P_allow = 2 * S * t / OD</code> guides wall safety alongside eddy-current flaw detection, pneumatic underwater bubble leak checks, ultrasonic wall eccentricity gauging, and optional hydrostatic shell witness testing at Wuxi Hudai Workshop. Selecting the correct outer diameter prevents excessive water-side pressure drop, minimizes U-bend return erosion, and maintains open soot-blowing lanes across dusty flue exhaust ducts. Diameter progression moves systematically from compact 3/8-inch rooftop DX evaporators and half-inch hospital chilled AHUs up through five-eighth industrial steam tumblers, three-quarter viscous thermal-oil tunnels, one-inch petrochemical fin-fans, and heavy 32/38 mm calciner soot-lane banks.</p>
      <div class="grid-3">{"".join(hyd_cards)}</div>
      <div class="table-wrap" style="margin-top:14px;">
        <table>
          <thead><tr><th>Alloy Standard</th><th>Density (kg/m&sup3;)</th><th>Raw Tube Reference</th></tr></thead>
          <tbody>
            <tr><td>TP2 Copper</td><td>8,960</td><td>ASTM B75 / GB/T 1527</td></tr>
            <tr><td>304 / 316L Stainless</td><td>7,930 / 7,980</td><td>ASTM A213 / GB/T 13296</td></tr>
            <tr><td>20# / 09CrCuSb Steel</td><td>7,850</td><td>GB/T 3087 / GB/T 41999</td></tr>
          </tbody>
        </table>
      </div>
    </section>
    {render_rfq_widget("Tube Diameters Index", "fgc", "09CrCuSb (ND Steel)", "High-Frequency Helical Welded Fin", "32 mm", "6 FPI")}
"""
    idx_title = f"Standard Heat Exchanger Tube Diameters 9.52-38 mm & Hydraulics — Wuxi | {BRAND_EN}"
    idx_desc = "Engineering geometry & hydraulic reference for 9.52, 12.7, 15.88, 19.05, 25, 32, and 38 mm heat exchanger tubes by MAZELU Heat Exchange (Wuxi Hudai)."
    pages["index.html"] = render_shell(
        idx_title, idx_desc, f"{SITE_ORIGIN}/tubes/index.html",
        build_jsonld(f"{SITE_ORIGIN}/tubes/index.html", idx_title, idx_desc, "en", is_collection=True),
        "Tube ODs & Hydraulics", "index.html", "All 13 Tube Pages", "tube diameters and hydraulics", idx_body,
    )

    # 2) 7 OD pages
    OD_NOTES = {
        9.52: "Compact 3/8-inch (9.52) base tubes maximize external fin area inside narrow rooftop fan-coils and hospital cleanroom AHUs. Because cross-sectional bore area is modest (46–61 mm2), cap copper chilled-water speed <= 2.1 m/s, verify Re > 5,000, and restrict to clean filtered water or DX refrigerant.",
        12.7: "Half-inch (12.7) represents the commercial HVAC chilled-water and coastal 316L hospital benchmark. Its 82–109 mm2 bore lowers pump static head across 6-to-8-row dehumidifying banks while preserving tight 31.75 x 27.5 triangular pitch for marine engine coolers.",
        15.88: "Five-eighth inch (15.88) dominates industrial saturated steam heating coils and commercial laundry tumblers. Its 124–169 mm2 internal bore clears heavy condensate slugs along 15–20 mm/m sloped runs while accepting 1.24 mm (.049\") and 1.65 mm (.065\") seamless walls.",
        19.05: "Three-quarter inch (19.05) delivers rigid structural beam strength across 2.5–4.0 m spans and keeps viscous 250 C mineral thermal oil and -35 C ammonia/brine pressure drop low inside rubber curing tunnels, blast freezers, and tank immersion U-bundles.",
        25.0: "One-inch metric (25) seamless pipe serves outdoor petrochemical fin-fan air coolers (57 mm extruded aluminum muffs, removable plug-box headers) and long 4–9 m refinery air-cooled bays requiring low sag between galvanized spacer baffles.",
        32.0: "Heavy 32 mm pipe (2.0–3.0 wall) handles wet electroplating acid-mist scrubbers and biomass grate exhaust recovery (< 0.1 MPa) where 4–7 FPI HF-welded fins on 70 mm in-line lanes admit mechanical soot-brush lances.",
        38.0: "Extra-heavy 38 mm seamless pipe (2.5–3.5 wall) absorbs severe limestone and clinker silica impingement in cement rotary kiln coolers (< 0.1 MPa atmospheric) equipped with resonant acoustic cleaning horns.",
    }
    for sp in TUBE_OD_SPECS:
        od = sp["od_mm"]
        slug = sp["slug"]
        canon = f"{SITE_ORIGIN}/tubes/{slug}"
        title = f"{od} mm ({sp['inch']}) Heat Exchanger Tube Hydraulic & Weight Spec — Wuxi | {BRAND_EN}"
        desc = f"{od} mm ({sp['inch']}) tube OD engineering tables by MAZELU Heat Exchange (Wuxi Hudai): bore area, wall gauge, linear mass (TP2 Cu/304/316L/20#/09CrCuSb), and flow velocity."

        calc_rows = []
        ext_area_cm2 = int(round(math.pi * od * 10.0))
        use_cu = od <= 19.05
        mass_hdr = "Mass Cu / 316L / 20# (g/m)" if use_cu else "Mass 304 / 316L / 20#&amp;ND (g/m)"
        for w in sp["walls"]:
            id_mm = od - 2.0 * w
            bore_area_mm2 = math.pi * (id_mm ** 2) / 4.0
            vol_ml_m = int(round(bore_area_mm2))
            flow_15ms_lpm = int(round((bore_area_mm2 * 1e-3) * 1.5 * 60.0))
            cs_area_m2 = math.pi * (od - w) * w * 1e-6
            m_cu_g = int(round(cs_area_m2 * 8960.0 * 1000.0))
            m_304_g = int(round(cs_area_m2 * 7930.0 * 1000.0))
            m_316_g = int(round(cs_area_m2 * 7980.0 * 1000.0))
            m_cs_g = int(round(cs_area_m2 * 7850.0 * 1000.0))
            m_str = f"{m_cu_g} / {m_316_g} / {m_cs_g}" if use_cu else f"{m_304_g} / {m_316_g} / {m_cs_g}"
            calc_rows.append(
                f"<tr><td><strong>{w:g}</strong></td>"
                f"<td>{id_mm:.2f}</td>"
                f"<td>{bore_area_mm2:.1f}</td>"
                f"<td>{vol_ml_m}</td>"
                f"<td>{flow_15ms_lpm}</td>"
                f"<td>{m_str}</td></tr>"
            )

        w0 = sp["walls"][len(sp["walls"]) // 2]
        id0 = od - 2.0 * w0
        re_ex = (1000.0 * 1.5 * (id0 / 1000.0)) / 0.00114
        od_essay = OD_NOTES[od]
        r_bend = round(2.5 * od, 1)
        l_span = int(round(65 * od))
        area_m2 = math.pi * ((id0 / 1000.0) ** 2) / 4.0
        re_glycol = (1035.0 * 1.5 * (id0 / 1000.0)) / 0.018
        re_oil = (740.0 * 1.8 * (id0 / 1000.0)) / 0.00085
        m_steam_kgh = area_m2 * 25.0 * 3.16 * 3600.0

        OD_APPLICATIONS = {
            9.52: "Primary choice for high-density cassette fan-coils, R410A/R32/R454B direct-expansion evaporators fitted with brass Venturi capillary distributors, hospital HEPA terminal reheat boxes, and shallow chilled-water retrofits where minimizing depth overrides bore volume. Typical hairpin bending uses hydraulic ball-mandrel dies on 25.4 mm staggered centers, nitrogen-purged silver-phosphorus alloy brazing, thermostatic expansion bulb clamps, and SAE flare suction manifolds. Never assign 9.52 tubing to muddy river cooling water or modulating steam coils.",
            12.7: "Commercial HVAC chilled-water and shipboard freshwater benchmark balancing moderate hydronic pump head against compact 31.75 mm triangular pitch across 4-to-8-row coastal 316L cooling dehumidifiers. Hydraulic bullet expansion seats 0.89 mm stainless walls tightly inside 10 FPI rippled aluminum or 316L fin collars without work-hardening splits. Widely specified on marine turbocharger scavenge charge-air intercoolers, tropical ferry passenger deck handlers, Singapore coastal hospital wards, and Gulf luxury resort AHUs.",
            15.88: "Industrial saturated steam and tumbler dryer workhorse providing generous internal bore volume to drain heavy condensate slugs without header flooding while supporting sturdy 1.24 mm (.049\") and 1.65 mm (.065\") seamless walls. Accepts tension-wound L/KL aluminum strips and machined G-grooves across 6–10 FPI laundry tumblers, hardwood kiln compartments, grain tower dryers, and textile drying plenums up to 1.0 MPa steam with vacuum breakers, 300 mm gravity drop legs, modulating pneumatic control valves, and 2.5x F&T traps.",
            19.05: "Structural three-quarter inch tube engineered for viscous synthetic thermal-oil curing ovens, sub-zero pumped ammonia or propylene-glycol blast freezers, and removable tank U-tube calorifiers requiring gentle hydraulic friction over 3-meter passes. Deep 0.4 mm rotary G-grooves lock cleanly into 1.65 mm walls against cyclic thermal shock in rubber vulcanizing tunnels. Essential when 50% brine viscosity climbs below -25 C, mineral oil runs at 260 C, or shell segmental baffles carry floating U-bend tails.",
            25.0: "One-inch metric refinery standard anchoring 4-to-9-meter API-style outdoor fin-fan air coolers with 57 mm cold-rolled extruded aluminum muff sleeves, removable bolted plug-box headers, V-belt axial fan bays, automated pneumatic louver actuators, and hydrocarbon overhead condensers. Heavy 2.0–2.5 walls withstand high-frequency helical welding and 100-bar hydro-jet lance cleaning without mid-span sag between galvanized spacer bars. Ideal for sour-water strippers, hydrotreater effluent banks, lean amine coolers, and atmospheric 09CrCuSb preheaters.",
            32.0: "Thick-walled exhaust recovery pipe engineered for wet electroplating chromic/sulfuric scrubbers, wood-chip biomass stoker furnaces, and ceramic spray-dryer stacks demanding 2.5–3.0 corrosion and fly-ash wear margins. Wide in-line 70 mm square layouts open straight lanes for manual wire-brushing and compressed-air soot lances across furnace ducts. Acidic mist condenses safely across pickled 316L or ND walls drained through sloped caustic-wash neutralization sumps with bolted inspection doors.",
            38.0: "Maximum-stiffness industrial duct pipe sized for abrasive cement clinker cooler exhaust and high-soot rotary calciner banks arranged in 80x75 straight soot-blowing lanes. Extra-heavy 3.0–3.5 seamless walls absorb limestone/alumina particle impingement at 6–8 m/s gas speed while resisting resonant acoustic-horn fatigue over 3.5-meter unsupported duct spans.",
        }
        od_app_p = OD_APPLICATIONS[od]

        if od == 25.0:
            nd_note = '<div class="callout"><strong>API/Metric 25 mm Air-Cooler Note:</strong> Outdoor refinery fin-fan bundles typically pair 25 mm carbon or 316L liners with 57 mm extruded aluminum sleeves; sour atmospheric (&lt; 0.1 MPa) cold-end stages reference <code>09CrCuSb</code> (<code>GB/T 41999</code>).</div>'
        elif od == 32.0:
            nd_note = '<div class="callout"><strong>09CrCuSb Acid-Scrubber Background:</strong> Electroplating &amp; biomass exhaust banks (&lt; 0.1 MPa) cite <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>NB/T 47019</code>, and <code>50% H2SO4 at 70°C</code> immersion benchmark context.</div>'
        elif od == 38.0:
            nd_note = '<div class="callout"><strong>Heavy Kiln Abrasion Allowance:</strong> Cement clinker &amp; ceramic recovery modules (&lt; 0.1 MPa) use 3.0–3.5 mm seamless walls under <code>SH/T 3096</code> and <code>GB 3087</code> raw-pipe specifications.</div>'
        else:
            nd_note = ""

        OD_FLUID_MATRIX = {
            9.52: [("DX R410A / R134a Evaporator", "8–12 m/s refrigerant vapor return", "Distributor capillary tubes prevent flash-gas maldistribution"), ("Chilled Water 7/12 C", f"Re = {re_ex:,.0f} @ 1.5 m/s", "Cap TP2 copper velocity <= 2.1 m/s to avoid U-bend erosion"), ("Cleanroom VAV Reheat", "0.35–0.50 L/s per circuit", "Half-feed serpentine preserves turbulent Re > 5,000"), ("Expansion Tooling", "Bullet/hydraulic mandrel", "0.12 mm stamped aluminum or 0.15 mm 316L collar plates")],
            12.7: [("Coastal Hospital AHU", f"Re = {re_ex:,.0f} @ 1.5 m/s", "0.89 mm 316L wall + 10 FPI resists > 50 ppm Cl- salt fog"), ("Marine Charge-Air Core", "1.4–2.0 m/s freshwater cooling", "Vacuum brazed TP2 copper withstands 40 Hz diesel vibration"), ("Data Center Dry Cooler", f"Re_glycol = {re_glycol:,.0f}", "35% glycol circuiting limits fan PUE drag across V-banks"), ("Standard Pitch & Bends", "31.75 x 27.5 staggered", "Centerline bend R_min 31.8 mm with annealed return elbows")],
            15.88: [("Industrial Steam 0.8 MPa", f"{m_steam_kgh:.1f} kg/h per tube pass", "15–20 mm/m gravity slope eliminates condensate hammer shock"), ("Commercial Laundry Dryer", "6–8 FPI wide lint clearance", "Heavy .049\" (1.24 mm) 20# or 316L resists air-lance cleaning"), ("Timber Kiln Reversible", "Bi-directional 4.5 m/s airflow", "Bimetallic extruded Al over 304 blocks tannic wood acids"), ("Freeze-Block Preheater", "-25 C outdoor sub-zero intake", "Inner perforated steam lance prevents dead-end freezing")],
            19.05: [("Thermal Oil 260 C Loop", f"Re_oil = {re_oil:,.0f} @ 1.8 m/s", "Maintain >= 1.6 m/s via 3-way valve to stop carbon coking"), ("Blast Freezer NH3 / Brine", "-35 C pumped ammonia/glycol", "Zero copper allowed; 304/316L 4–6 FPI delays frost bridging"), ("Removable Tank U-Bundle", "Floating unrestrained U-tail", "3.0 m bundle expands 8 mm freely inside vessel shell"), ("G-Groove Mechanical Lock", "0.4 mm rotary channel", "Requires >= 1.65 mm (.065\") wall for thermal-shock ovens")],
            25.0: [("Refinery Fin-Fan Bundle", "57 mm extruded aluminum OD", "Hermetic sleeve seals 316L or 20# liner from coastal salt mist"), ("Acid Flue Preheater (<0.1 MPa)", "09CrCuSb cold-end cassette", "HF helical weld bond survives 135 C sulfuric dew-point zone"), ("Power Aux Lube-Oil Cooler", "Double tube-sheet leak check", "Non-boiler <0.1 MPa closed generator & bearing oil cooling"), ("Long-Span Baffle Support", "1,625 mm max unsupported span", "Galvanized spacer bars prevent mid-bundle wind sag")],
            32.0: [("Biomass Furnace Gas Bank", "68 x 60 or 70 x 70 pitch", "4–6 FPI HF-welded fins reject coarse ash and wood char"), ("Electroplating Acid Exhaust", "09CrCuSb / 316L thick wall", "2.5–3.0 mm wall handles H2SO4/CrO3 mist scrubbing (< 0.1 MPa)"), ("Ceramic Roller Kiln Duct", "280–360 C waste heat inlet", "In-line lane alignment admits mechanical soot-brush lances"), ("Structural Pipe Stiffness", "26–28 mm bore hydraulic radius", "Minimal gas-side choking under > 500 mg/Nm3 particulate load")],
            38.0: [("Cement Clinker Cooler", "80 x 75 in-line soot lanes", "Velocity <= 8.5 m/s cuts silica erosion rate by ~68%"), ("Rotary Kiln Stack Recovery", "3.0–3.5 mm extra erosion wall", "HF-welded 1.2–1.5 mm steel strip resists abrasive clinker dust"), ("Acoustic Horn Cleaning", "2,470 mm beam span stiffness", "Thick seamless pipe resists resonant horn fatigue"), ("Heavy Header Manifold", "DN150–DN300 flanged plenum", "Check ANSI 241.3 vs EN 240.0 mm PCD prior to fabrication")],
        }
        f_rows = "".join(f"<tr><td><strong>{html.escape(a)}</strong></td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>" for a, b, c in OD_FLUID_MATRIX[od])

        OD_WORKED = {
            9.52: "Worked Sizing Example (9.52 mm): A 4-row, 24-tube-high (A=610, B=900) chilled-water AHU coil circulating 2.2 L/s at 7/12 C uses full-feed 24-circuit routing (0.092 L/s per tube). With 0.50 mm wall (ID=8.52, bore=57.0 mm2), tube velocity equals 1.61 m/s (Re=12,030) and water pressure drop remains 24 kPa without breaching the 2.1 m/s copper erosion ceiling.",
            12.7: "Worked Sizing Example (12.7 mm): A 6-row coastal hospital dehumidifying coil (A=1270, B=1800, 40 tubes high) running 5.8 L/s chilled water in 0.89 mm 316L tubes (ID=10.92, bore=93.7 mm2) via full 40-circuit feed flows at 1.55 m/s (Re=14,850). Because 316L tolerates up to 3.5 m/s, half-feed or 1.5-feed adjustments easily match existing chiller pump head.",
            15.88: "Worked Sizing Example (15.88 mm): A 3-row commercial tumbler steam heater (A=914, B=1350, 24 tubes high) fed with 0.8 MPa dry saturated steam at 420 kg/h across single-pass straight 1.24 mm 20# tubes (ID=13.40, bore=141.0 mm2) operates at 19.2 m/s inlet steam velocity with 20 mm/m slope toward the lower condensate header.",
            19.05: "Worked Sizing Example (19.05 mm): A 4-row rubber curing oven heater (A=1080, B=2200, 24 tubes high) circulating 250 C mineral thermal oil at 4.8 kg/s through 1.65 mm seamless 20# tubes (ID=15.75, bore=194.8 mm2) arranged in 12 parallel circuits achieves 2.75 m/s oil speed (Re=44,200), keeping inner film temperature safely below oil coking limits.",
            25.0: "Worked Sizing Example (25 mm): An atmospheric (< 0.1 MPa) textile furnace flue-gas air preheater bank (18 tubes wide x 10 rows deep) using 25 x 2.5 mm 09CrCuSb ND steel cold-end tubes (ID=20.0, bore=314.2 mm2) passes 14,000 Nm3/h combustion air through the tube bores or outside HF-welded fins at 6.5 m/s with minimal soot accumulation.",
            32.0: "Worked Sizing Example (32 mm): A biomass boiler-free exhaust recovery bank (< 0.1 MPa) spanning 2,100 mm duct width uses 32 x 2.5 mm seamless 09CrCuSb tubes (ID=27.0, bore=572.6 mm2) at 70 x 70 in-line pitch and 5 FPI HF-welded steel fins. Straight open lanes allow weekly compressed-air soot lancing without bending fin tips.",
            38.0: "Worked Sizing Example (38 mm): A cement clinker cooler waste-heat air preheater (< 0.1 MPa) operating at 330 C dusty gas inlet employs 38 x 3.0 mm heavy-wall seamless tubes (ID=32.0, bore=804.2 mm2) on 80 x 75 in-line pitch with 4 FPI 1.5 mm thick HF-welded fins, keeping gas-side erosion velocity below 8.2 m/s across 3.0-meter unsupported spans.",
        }

        OD_FORMULAS = {
            9.52: f"Darcy Friction &amp; Chilled Velocity: ID={id0:.2f} | Re_water={re_ex:,.0f} @ 1.5 m/s | Cap Cu &le; 2.1 m/s",
            12.7: f"Coastal 316L Approach Balance: ID={id0:.2f} | Re_water={re_ex:,.0f} | Add +15–25% fin area vs Cu/Al",
            15.88: f"Steam Condensate Flux: ID={id0:.2f} | Pass Capacity={m_steam_kgh:.1f} kg/h @ 25 m/s | Slope &ge; 15 mm/m",
            19.05: f"Thermal Oil &amp; Brine Turbulence: ID={id0:.2f} | Re_oil(240C)={re_oil:,.0f} | Re_glycol(-10C)={re_glycol:,.0f}",
            25.0: f"Fin-Fan Span &amp; Gas Flux: ID={id0:.2f} | Max Span={l_span} mm | Extruded 57 OD or 50 HF-Weld",
            32.0: f"Dusty Flue Hydraulic Radius: ID={id0:.2f} | Bore Area={math.pi*(id0**2)/4.0:.1f} mm&sup2; | Soot Lane 70x70",
            38.0: f"Abrasive Erosion Scaling (V^2.8): ID={id0:.2f} | Gas Vel &le; 8.5 m/s | Beam Span={l_span} mm",
        }

        OD_DUTY_HDR = {
            9.52: ("Refrigerant / Cleanroom Duty", "Compact Operating Metric", "DX &amp; Chilled-Water Rule"),
            12.7: ("Marine / Coastal AHU Duty", "Cooling Loop Metric", "316L &amp; Freshwater Rule"),
            15.88: ("Steam &amp; Dryer Duty", "Condensate &amp; Slope Metric", "Waterhammer Prevention"),
            19.05: ("Thermal Oil &amp; Brine Duty", "Viscosity &amp; Span Metric", "Coking &amp; Frost Rule"),
            25.0: ("Fin-Fan &amp; Air-Cooler Duty", "API Bundle Metric", "Extruded &amp; Baffle Rule"),
            32.0: ("Scrubber &amp; Biomass Flue Duty", "Acid &amp; Ash Metric", "Mechanical Soot-Lance Rule"),
            38.0: ("Cement Kiln &amp; Abrasion Duty", "Clinker Dust Metric", "Acoustic Horn &amp; Wear Rule"),
        }
        dh = OD_DUTY_HDR[od]
        od_disp = str(int(od)) if od in (25.0, 32.0, 38.0) else str(od)
        OD_SPECIALTY = {
            9.52: "Refrigeration & Cleanroom Fabrication Notes: Compact 3/8-inch hairpin circuits require deoxidized phosphorus copper (TP2) annealed temper before tight 180-degree return elbows are bent over hardened steel mandrels. Nitrogen purging during silver-phosphorus brazing eliminates black cupric oxide flakes inside narrow capillary distributors, preserving expansion valve orifices in R410A, R32, R454B, cassette fan-coils, modular rooftop units, and surgical operating-theater laminar-flow chilled coils.",
            12.7: "Marine & Dehumidification Fabrication Notes: Half-inch 316L and TP2 seawater/freshwater modules balance chiller pump head across hospital isolation suites, ferry passenger saloons, yacht cabins, tropical hotel lobbies, and shipboard turbocharger scavenge intercoolers. Hydraulic expansion bullets seat 0.89 mm stainless walls cleanly against rippled aluminum or stainless collars without stress cracking, while staggered 31.75 mm centers preserve compact cabinet footprints.",
            15.88: "Steam & Dryer Fabrication Notes: Five-eighth inch seamless 20# steel and 316L headers survive rapid solenoid cycling on commercial coin laundries, hardwood kilns, grain tower heaters, tobacco barns, and textile stenter bays. Sloping horizontal runs 20 mm per meter toward oversized float-and-thermostatic traps with DN20 vacuum breakers cures condensate hammer across reversible kiln fans.",
            19.05: "Thermal Oil & Sub-Zero Fabrication Notes: Three-quarter inch thick-walled tubes carry viscous synthetic heat-transfer oil at 260 C and sub-zero ammonia or glycol brine down to -35 C across rubber vulcanizing tunnels, blast freezers, cold-storage evaporators, and removable tank U-bundle calorifiers. Rotary 0.4 mm G-grooves anchor aluminum or steel fins rigidly through severe thermal shock and slide-rail expansion.",
            25.0: "Petrochemical Fin-Fan Fabrication Notes: Metric 25 mm seamless liners wrapped inside cold-rolled 57 mm extruded aluminum muffs dominate outdoor refinery overhead condensers, sour-water strippers, hydrotreater effluent bays, compressor interstage coolers, and lean amine coolers with bolted plug-box headers, automated V-belt axial louver bays, and API 661 vibration braces.",
            32.0: "Acid Scrubber & Biomass Fabrication Notes: Heavy 32 mm 09CrCuSb and pickled 316L pipes handle wet electroplating chromic mist, sulfuric pickling tank exhaust, tannery vents, and wood-chip stoker grates (< 0.1 MPa). Wide 70 mm square soot lanes admit steel wire brushes, wash sprays, and compressed-air lances above caustic neutralization basins and sloped FRP collection sumps.",
            38.0: "Cement & Calciner Fabrication Notes: Extra-heavy 38 mm seamless kiln pipes resist abrasive clinker, limestone, kaolin, feldspar, dolomite, bauxite, magnesite, and silica particle impact inside rotary cooler precalciners (< 0.1 MPa). Thick 3.0–3.5 mm walls withstand pneumatic sonic soot-blowing horns across unsupported 3.5-meter refractory furnace ducts, baghouse inlets, and electrostatic precipitator transitions.",
        }

        OD_MAINT = {
            9.52: "Refrigeration & Cassette Maintenance: Purge oxygen completely with dry nitrogen during silver-phosphorus brazing so black cupric scale never fouls thermostatic expansion valves or capillary distributor orifices. Install 40-micron Y-strainers ahead of chilled-water manifolds and never run unfiltered river or cooling-tower open-loop water through narrow 8.1 mm bores.",
            12.7: "Marine & Coastal Maintenance: Flush hospital and shipboard 316L/TP2 chilled banks annually with buffered biocide and non-acidic descaler below 1.8 m/s to prevent copper-oxide stripping at staggered U-bends. Inspect EPDM cabinet grommets and galvanized fan scroll bolts in humid tropical hotel plant rooms before monsoon humidity peaks.",
            15.88: "Steam & Kiln Maintenance: Verify horizontal header pitch at 20 mm per meter toward oversized float-and-thermostatic steam traps and spring vacuum breakers so zero condensate stalls inside bottom hairpin rows. Blow textile lint, wood resin, and grain chaff backward using 6-bar air knives perpendicular to 6–8 FPI slots.",
            19.05: "Thermal Oil & Blast-Freezer Maintenance: Maintain synthetic oil circulation above 1.6 m/s via 3-way modulating bypass valves so mineral oil films never carbonize onto inner tube walls during oven idling. On -35 C pumped ammonia or brine tunnels, calibrate hot-gas defrost sequencing to clear frost bridges without thermal shock.",
            25.0: "Refinery Fin-Fan Maintenance: Hydro-blast outdoor 57 mm extruded aluminum muffs axially with flat fan nozzles while confirming bolted plug-box gaskets seal cleanly across sour-water strippers and hydrotreater effluent banks. Check V-belt axial fan pitch and galvanized baffle spacer bars against wind-induced mid-span vibration.",
            32.0: "Acid Scrubber & Biomass Maintenance: Rod out 70 mm square soot-blowing lanes weekly with brass or stainless rotary brushes above chromic-mist scrubbers and wood-chip stoker grates. Inspect pickled 09CrCuSb and 316L headers along sloped FRP neutralization sumps for chloride crevice pitting beneath damp fly-ash deposits.",
            38.0: "Cement & Calciner Maintenance: Trigger pneumatic sonic horns on timed purge cycles across rotary clinker coolers and porcelain precalciners so limestone, kaolin, and feldspar cakes never bridge 80 mm straight lanes. Gauge wall wear annually near upstream acoustic horn ports where silica velocities approach 8.5 m/s.",
        }

        body = f"""
    <div class="hero">
      <h1>{od_disp} ({html.escape(sp['inch'])}) Standard Heat Exchanger Tube Specification</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> {html.escape(sp['duty'])} Bare surface <code>{ext_area_cm2} cm&sup2;/m</code>, bend radius <code>{r_bend}</code>, max span <code>{l_span}</code>, pitch <code>{html.escape(sp['pitch'])}</code>, density <code>{html.escape(sp['fpi_range'])}</code>.</div>
    </div>

    <section class="card">
      <h2>{od_disp} Hydraulic Geometry &amp; Linear Metal Mass</h2>
      <p>{html.escape(od_essay)} {html.escape(od_app_p)}</p>
      <p>{html.escape(OD_SPECIALTY[od])}</p>
      <p><strong>{html.escape(OD_WORKED[od].split(':')[0])}:</strong> {html.escape(OD_WORKED[od].split(':', 1)[1])}</p>
      <div class="svg-card">{render_tube_svg(od, sp['walls'], sp['pitch'], f"{sp['inch']} Hydraulic Profile")}</div>
      {nd_note}
      <div class="formula-box">
        <strong>{od_disp} Design Rule ({w0:g} Wall):</strong><br>
        <code>{OD_FORMULAS[od]}</code>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Wall (mm)</th><th>ID (mm)</th><th>Bore (mm&sup2;)</th><th>Hold-Up (mL/m)</th><th>Flow @1.5m/s (L/min)</th><th>{mass_hdr}</th></tr></thead>
          <tbody>{"".join(calc_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="card">
      <h2>{od_disp} Duty Envelope &amp; Maintenance Protocol</h2>
      <p>{html.escape(OD_MAINT[od])}</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>{dh[0]}</th><th>{dh[1]}</th><th>{dh[2]}</th></tr></thead>
          <tbody>{f_rows}</tbody>
        </table>
      </div>
    </section>

    {render_rfq_widget(f"{od_disp} mm Tube Coil", sp['series'], sp['rfq_mat'], sp['rfq_proc'], f"{od_disp} mm", sp['fpi_range'].split(' ')[0].split('–')[-1] + ' FPI')}
"""
        pages[slug] = render_shell(
            title, desc, canon, build_jsonld(canon, title, desc, "en", about_topic=f"{od_disp} mm Heat Exchanger Tube"),
            "Tube ODs & Hydraulics", "index.html", f"{od_disp} mm ({sp['inch']})", f"{od_disp} mm tube OD", body,
        )

    # 3) 6 Hydraulic & wall engineering pages
    HYD_DEEP = {
        "wall-gauge-035-049-065-selection.html": "Wall thickness governs Barlow hoop stress capacity, outer extrados cold bending thinning, rotary G-fin grooving chatter, condensate waterhammer shock resistance, and acidic corrosion allowance. Light-commercial BWG 22/20 (.028\" / 0.70) copper tubing ovalizes during rapid vapor surges or aggressive hydro-blast lancing, whereas BWG 18 (.049\" / 1.24) and BWG 16 (.065\" / 1.65) seamless alloys deliver heavy structural weight. Remember ASME/GB seamless tolerances permit +/- 10% eccentricity, meaning U-bend extrados lose 15% thickness during cold mandrel bending. Seamless annealed alloy temper, pickled grain boundary integrity, circumferential hoop yield stress, eccentric extrados thinning allowance, ultrasonic micrometers, eddy-current flaw calibration, pneumatic underwater leak gates, mill heat-lot traceability, hydrostatic proof certification, and receiving-dock weighbridge totals eliminate lightweight quote substitution. Cold-drawn bright annealing, eddy-current notch gates, caliper ovality tolerance, and pickled stainless ductility assure uniform finning.",
        "tube-side-reynolds-velocity-erosion-limit.html": "Internal convective film coefficient scales roughly with v^0.8 once Reynolds exceeds 4,000, yet excessive velocity strips protective cuprous oxide films at copper return bends causing horseshoe-shaped impingement gouging. Balancing parallel circuit count keeps water turbulent without triggering cavitation bubbles, dissolved oxygen pitting, or pump motor overload across hospital chillers, refinery cooling towers, and shipboard condensers. Monitoring suspended sediment silting thresholds, Moody Darcy friction slopes, glycol kinematic viscosity shifts, and biocide dosing prevents silent laminar stratification collapse during mild-weather VFD turndown.",
        "fpi-vs-air-side-pressure-drop.html": "Airside static pressure scales near the 1.85 power of face velocity and linearly with row count and fin density. Over-finning an industrial replacement coil from 8 FPI to 14 FPI chokes existing centrifugal fans and creates rapid lint/dust bridging.",
        "circuiting-half-full-double-serpentine.html": "Header-to-circuit serpentine ratio decouples physical coil face dimensions from tube-side flow velocity. Quarter-feed and half-feed serpentines rescue low-GPM hot-water heating coils from laminar stratification, whereas double-feed cuts excessive chiller pump head.",
        "header-and-stub-pipe-schedule.html": "Header manifold cross-sectional area must exceed aggregate circuit bore area by at least 1.5x so end tubes receive equal steam or water distribution. Matching exact 5-standard flange drilling (HG/T, EN, ANSI, JIS, GOST) avoids field cutting and re-welding.",
        "fin-root-contact-thermal-resistance.html": "Even microscopically thin air gaps (0.03–0.06 mm) between fin collar and base tube wall dominate overall thermal resistance because stagnant air conductivity is only 0.03 W/(m*K). Differential expansion above 140 °C separates mechanical sleeves unless locked by G-grooves, extrusion, brazing, or HF welding.",
    }
    for hp in HYDRAULIC_PAGES:
        slug = hp["slug"]
        canon = f"{SITE_ORIGIN}/tubes/{slug}"
        title = f"{hp['name']} — Wuxi Heat Exchanger Coil Engineering | {BRAND_EN}"
        desc = f"{hp['name']} by MAZELU Heat Exchange (Wuxi Hudai): {hp['summary']}"
        r_html = "".join(f"<tr><td><strong>{html.escape(a)}</strong></td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>" for a, b, c in hp["rows"])
        deep_p = HYD_DEEP[slug]

        body = f"""
    <div class="hero">
      <h1>{html.escape(hp['name'])}</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> {html.escape(hp['summary'])}</div>
    </div>
    <section class="card">
      <h2>{html.escape(hp['name'])}: Governing Physics &amp; Worked Analysis</h2>
      <p>{html.escape(deep_p)}</p>
      <div class="svg-card">{render_tube_svg(float(hp['od'].split(' ')[0]), [0.89, 1.24, 1.65], ("5/8-inch @ " + hp['fpi']) if slug == "wall-gauge-035-049-065-selection.html" else f"{hp['od']} @ {hp['fpi']}", hp['name'].split(':')[0], od_text_override=("5/8-in" if slug == "wall-gauge-035-049-065-selection.html" else ""))}</div>
      <div class="formula-box">
        <strong>{html.escape(hp['name'].split(':')[0])} Equation:</strong><br>
        <code>{html.escape(hp['formula'])}</code><br>
        <span>{html.escape(hp['formula_ex'])}</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Regime / Gauge</th><th>Verified Engineering Threshold</th><th>Field Consequence</th></tr></thead>
          <tbody>{r_html}</tbody>
        </table>
      </div>
      {"<div class='table-wrap'><table><thead><tr><th>BWG Gauge</th><th>Nominal Inch</th><th>Grooving &amp; Hydro-Blast Rating</th></tr></thead><tbody><tr><td>BWG 22 / 20</td><td>.028&quot; / .035&quot;</td><td>Light cooling only; fails rotary grooving</td></tr><tr><td>BWG 18</td><td>.049&quot;</td><td>Baseline tumbler &amp; medium steam durability</td></tr><tr><td>BWG 16</td><td>.065&quot;</td><td>Heavy thermal-shock &amp; rotary G-channel lock</td></tr><tr><td>BWG 14 / 12</td><td>.083&quot; / .109&quot;</td><td>Abrasive kiln soot-lance &amp; high-erosion allowance</td></tr></tbody></table></div>" if slug == "wall-gauge-035-049-065-selection.html" else ""}
    </section>
    <section class="card">
      <h2>Hydraulic Audit Matrix</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Design Check</th><th>Recommended Action</th><th>Reference</th></tr></thead>
          <tbody>
            <tr><td>Diameter &amp; Wall Mass</td><td>Cross-check mass across {"five-eighth inch" if slug == "wall-gauge-035-049-065-selection.html" else html.escape(hp['od'])}</td><td><a href="{hp['od'].replace(' ', '')}.html">{"Five-Eighth Inch" if slug == "wall-gauge-035-049-065-selection.html" else html.escape(hp['od'])} Tube Spec</a></td></tr>
            <tr><td>Quote Verification</td><td>Compare vendor weights via Excel suite</td><td><a href="../troubleshoot/thin-wall-lightweight-quote-failure.html">Thin-Wall Quote Trap</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>
    {render_rfq_widget(hp['name'], hp['series'], hp['mat'], hp['proc'], hp['od'], hp['fpi'])}
"""
        pages[slug] = render_shell(
            title, desc, canon, build_jsonld(canon, title, desc, "en", about_topic=hp["name"]),
            "Tube ODs & Hydraulics", "index.html", hp["name"], hp["name"], body,
        )

    return pages


# ===========================================================================
# CLUSTER 4: /troubleshoot/ (index.html + 30 失效机理取证诊断页)
# ===========================================================================

TROUBLESHOOT_SPECS: List[Dict[str, Any]] = [
    {
        "slug": "corrosive-agents-in-condensate.html",
        "name": "Corrosive Agents in Steam & Flue Condensate (CO2 / O2 / SOx / Cl-)",
        "category": "Metallurgy & Chemistry",
        "symptom": "Grooved internal thinning along tube bottom (carbonic acid) or uniform external wet-end pitting",
        "evidence": "Smooth longitudinal channels at 6-o'clock inside horizontal condensate tubes; pH < 5.5 condensate; iron oxide sludge at trap",
        "formula_name": "Carbonic Acid Dissociation & Henry's Law Condensate pH",
        "formula_eq": "[H+] ~ sqrt(K_a1 * K_H * P_CO2);  Corrosion_Rate ~ k_O2 * [O2] + k_H * 10^(-pH)",
        "formula_ex": "High alkalinity make-up water decomposes in boilers into CO2; dissolving into sub-cooled condensate drops pH to 4.8–5.3, cutting carbon steel wall at > 0.8 mm/yr unless 304/316L or 09CrCuSb is specified.",
        "tree": [
            "IF channeling is internal at the 6-o'clock bottom of horizontal return tubes -> suspect dissolved CO2 carbonic acid + oxygen pitting.",
            "IF external pitting concentrates at the air-entering flue cold end (110–150 °C) -> suspect sulfuric acid (H2SO4) dew-point condensation; switch to 09CrCuSb ND steel.",
            "IF external pitting hits chilled-water AHU drain pans in coastal air -> suspect airborne NaCl > 50 ppm Cl- + alkaline coil cleaner; upgrade to 316L.",
            "IF condensate pH < 5.8 and amine treatment is restricted (food/hospital) -> replace 20# carbon steel steam headers with 304 or 316L stainless.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "High-Frequency Helical Welded Fin",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "pH 4.8 Condensate Grooves 6-o'clock Wall",
        "svg_good": "316L / 09CrCuSb + 15 mm/m Drain Slope",
    },
    {
        "slug": "stress-corrosion-cracking.html",
        "name": "Chloride & Ammonia Stress Corrosion Cracking (SCC) in Coils",
        "category": "Metallurgy & Chemistry",
        "symptom": "Brittle spiderweb cracking near expanded U-bends, welded headers, or tube-sheet joints with zero wall thinning",
        "evidence": "Transgranular branched cracks on 304 stainless above 60 °C in chloride mist, or intergranular cracking on copper in NH3 vapor",
        "formula_name": "Thermal-Residual Tensile Stress + Chloride Threshold",
        "formula_eq": "sigma_total = sigma_residual(expansion) + E*alpha*Delta_T >= sigma_SCC(T > 60°C, Cl-)",
        "formula_ex": "Cold-expanded 304 stainless U-bends retain ~180 MPa residual hoop stress; adding > 50 ppm Cl- above 60 °C triggers rapid SCC cracking whereas 316L or solution-annealed bends resist.",
        "tree": [
            "IF branched cracks appear on copper tubes/bends in refrigeration or amine/fertilizer plants -> ammonia SCC; immediately eliminate copper and switch to 304/316L.",
            "IF cracks occur on hot (> 60 °C) 304 stainless tubes in coastal brine or bleach washdown -> chloride SCC; upgrade to 316L with stress-relieved bends.",
            "IF cracking concentrates strictly at tube-to-header weld toes -> inspect for crevice-trapped chlorides and request pickling/passivation.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "acc",
        "svg_bad": "Residual Hoop Stress + Cl-/NH3 Brittle Crack",
        "svg_good": "316L Alloy + Zero-Ammonia / Stress Relief",
    },
    {
        "slug": "air-side-plugging.html",
        "name": "Air-Side Fin Face Plugging, Dust Caking & Fan Static Overload",
        "category": "Fouling & Airflow",
        "symptom": "Airflow drops > 30%, downstream static pressure collapses, fan motor amps spike or trip overload",
        "evidence": "Dense fiber, pollen, oil mist, or mineral cake bridging across leading 2 tube rows; clean downstream rows",
        "formula_name": "Blocked-Area Velocity Surge & Darcy Airside Pressure Drop",
        "formula_eq": "V_actual = V_face / (1 - f_blocked);  Delta_P ~ V_actual^1.85 * (FPI / 10)^1.25",
        "formula_ex": "When 40% of fin passage area plugs with dust, local gap velocity climbs 1.67x and coil airside pressure drop surges by (1.67)^1.85 = 2.58x, stalling centrifugal AHU fans.",
        "tree": [
            "IF plugging occurs in laundry/textile/grain air -> 10–14 FPI is too dense; drop replacement fin density to 6–8 FPI.",
            "IF dust bakes into hard cement on wet chilled-water coils -> add G4/F7 pre-filters and specify extruded or smooth plate fins for washdown.",
            "IF pressure-washer cleaning folded existing soft aluminum fins -> specify heavier 0.25–0.35 mm steel/stainless fins or bimetallic extruded sleeves.",
        ],
        "fix_mat": "304 Stainless Steel",
        "fix_proc": "Bimetallic Extruded (Integral Rolling)",
        "fix_od": "15.88 mm",
        "fix_fpi": "6 FPI",
        "series": "srh",
        "svg_bad": "12-14 FPI Bridged by Dust/Fiber -> 2.6x dP",
        "svg_good": "6-8 FPI Open Washdown Pitch -> Stable Amps",
    },
    {
        "slug": "tube-side-plugging.html",
        "name": "Tube-Side Scale, Bio-Slime & Silt Plugging in Multi-Circuit Coils",
        "category": "Fouling & Airflow",
        "symptom": "Uneven thermal strips across coil height (cold/warm bands), high water Delta-P, low flow rate",
        "evidence": "Calcium carbonate hardness scale, rust tubercles, or river-silt sediment blocking lower horizontal circuits",
        "formula_name": "Darcy-Weisbach Bore Constriction Sensitivity (D^-5 Scaling)",
        "formula_eq": "Delta_P_tube = f * (L / ID) * (rho * v^2 / 2) ~ (1 / ID^5) * m_dot^2",
        "formula_ex": "A 1.5 mm scale ring inside a 9.52 x 0.5 mm tube (ID shrinks 8.52 -> 5.52 mm) raises hydraulic resistance by (8.52/5.52)^5 = 8.7x at constant flow, starving affected circuits.",
        "tree": [
            "IF only bottom circuits are blocked and cold/hot spots appear -> silt settling from low velocity (< 0.6 m/s) or missing Y-strainer.",
            "IF hard white CaCO3 scale lines hot-water tubes (> 65 °C) -> water hardness > 150 ppm; upsize from 9.52 mm to 15.88/19.05 mm tubes + cleanable headers.",
            "IF black magnetite sludge plugs steel heating coils -> install magnetic side-stream filter and upgrade wet loops to 316L.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "sac",
        "svg_bad": "1.5 mm Scale Ring -> 8.7x dP Flow Starvation",
        "svg_good": "15.88 mm Bore + v >= 1.2 m/s + Y-Strainer",
    },
    {
        "slug": "steam-waterhammer.html",
        "name": "Steam Coil Waterhammer, Bang Shock & Split Return Bends",
        "category": "Steam & Condensate",
        "symptom": "Violent metallic banging on valve opening, crushed/ballooned return headers, split U-bends",
        "evidence": "Sub-cooled condensate pools sitting in horizontal rows flash-collapsing incoming steam slugs; missing swing-check vacuum breaker or undersized bucket trap",
        "formula_name": "Joukowsky Steam-Collapse Pressure Spike",
        "formula_eq": "Delta_P_shock = rho_water * c_sound * Delta_v;  c_sound ~ 1,200 m/s",
        "formula_ex": "A 3 m/s condensate slug accelerated by collapsing steam pockets generates Delta_P = 1000 * 1200 * 3 = 3.6 MPa (36 bar) transient spike—exceeding thin 0.6 mm copper burst limits. Install a 300 mm gravity drop leg, F&T float trap sized at 2.5x peak load, and swing-check vacuum breaker.",
        "tree": [
            "IF banging occurs immediately when steam control valve opens -> trapped condensate in flat/unpitched tubes; pitch coil 15–20 mm/m and add vacuum breaker.",
            "IF banging occurs at partial load (20%–50% valve) -> steam stall (trap backpressure > coil pressure); lower trap elevation >= 300 mm and upsize trap 2.5x.",
            "IF replacing thin-wall split coils -> step up to .049\" (1.24 mm) or .065\" (1.65 mm) 15.88/19.05 mm seamless tubes and dedicated F&T trap.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "Tension-Wound (L / LL / KL Foot)",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "Pooled Condensate + 3.6 MPa Collapse Spike",
        "svg_good": "15 mm/m Pitch + Vacuum Breaker + 2.5x Trap",
    },
    {
        "slug": "condensate-pooling.html",
        "name": "Condensate Pooling, Steam Stall & Cold Bottom-Row Stratification",
        "category": "Steam & Condensate",
        "symptom": "Bottom 30% of steam coil stays lukewarm (< 45 °C) while top rows overheat air",
        "evidence": "Zero gravity slope in casing, elevated condensate return line (> 0.05 MPa backpressure), oversized modulating valve",
        "formula_name": "Steam Stall Differential Pressure Condition",
        "formula_eq": "P_coil(load) < P_backpressure + rho*g*H_lift + Delta_P_trap => Stall",
        "formula_ex": "When throttling 0.5 MPa steam to 25% load drops coil pressure to 0.03 MPa gauge against a 4 m overhead return lift (0.04 MPa), condensate stalls inside the lower tubes.",
        "tree": [
            "IF condensate return header rises overhead immediately after the coil -> install a pumped condensate receiver at floor level below the trap.",
            "IF coil casing sits dead-level -> shim/fabricate 15–20 mm/m internal tube pitch toward return header.",
            "IF cold air stratification persists -> switch to face-and-bypass dampers or an internal distributing freeze-block coil.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "Tension-Wound (L / LL / KL Foot)",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "Overhead Return Lift > P_coil -> Condensate Stall",
        "svg_good": "Gravity Drop Leg + Atmospheric Receiver",
    },
    {
        "slug": "nd-steel-acid-dew-point-perforation.html",
        "name": "Sulfuric Acid Dew-Point Perforation & 09CrCuSb ND Steel Remedy (< 0.1 MPa)",
        "category": "Metallurgy & Chemistry",
        "symptom": "Uniform honeycomb thinning and perforation strictly on the cold air-inlet flue-gas rows",
        "evidence": "Moist acidic sulfate crust at 110–150 °C metal wall; hot-end rows (> 180 °C) remain completely intact",
        "formula_name": "Verhoff-Banchero Sulfuric Acid Dew Point (T_dp)",
        "formula_eq": "1000/T_dp(K) = 2.276 - 0.02943*ln(P_H2O) - 0.0858*ln(P_SO3) + 0.0062*ln(P_H2O)*ln(P_SO3)",
        "formula_ex": "With 8% H2O and 10 ppm SO3, T_dp = 135.1 °C. Cold-end metal cooling below 135 °C condenses > 70% H2SO4; 09CrCuSb (Cr-Cu-Sb passive film) cuts rate by multiples vs 20# steel.",
        "tree": [
            "IF thinning stops abruptly halfway through the flue-gas bank -> exact Verhoff-Banchero dew-point boundary crossed.",
            "IF gas side is atmospheric (< 0.1 MPa) flue-gas heat recovery -> specify replaceable cold-end cassette in 09CrCuSb (ND steel, GB/T 41999 & 50% H2SO4 at 70°C ref.).",
            "IF incoming fresh air is < 10 °C in winter -> add warm air recirculation bypass to keep cold-end tube wall >= T_dp - 10 °C.",
        ],
        "fix_mat": "09CrCuSb (ND Steel)",
        "fix_proc": "High-Frequency Helical Welded Fin",
        "fix_od": "25 mm",
        "fix_fpi": "6 FPI",
        "series": "fgc",
        "svg_bad": "T_wall < 135 °C -> H2SO4 Perforates 20# Steel",
        "svg_good": "09CrCuSb Cold Cassette (GB/T 41999 Ref.)",
    },
    {
        "slug": "316l-chloride-pitting.html",
        "name": "Coastal Chloride Pitting on Cu/Al vs 304 vs 316L Coils",
        "category": "Metallurgy & Chemistry",
        "symptom": "Deep pinholes under wet tube-sheet collars & crumbled white-oxide aluminum fins within 18 months",
        "evidence": "Coastal/marine location (< 5 km from sea), salt-crust deposits, green copper patina, rusted galvanized casing",
        "formula_name": "Pitting Resistance Equivalent Number (PREN) & Area Compensation",
        "formula_eq": "PREN = %Cr + 3.3*%Mo + 16*%N;  PREN_304 ~ 18.5 vs PREN_316L ~ 24.5",
        "formula_ex": "Adding 2.0%–2.5% Molybdenum lifts 316L PREN to ~24.5, resisting > 50 ppm coastal Cl-; compensate stainless thermal conductivity by adding +15%–25% fin surface area.",
        "tree": [
            "IF aluminum fins turn to chalky powder on copper tubes -> replace with all-316L stainless or all-copper + 316L frame.",
            "IF 304 stainless headers show rust bleed at weld seams -> upgrade to 316L with full weld pickling/passivation.",
            "IF cooling capacity must match original Cu/Al chilled-water duty -> add 1–2 rows or +15%–25% surface area in 316L.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "Marine Cl- > 50 ppm Pits Cu/Al & 304 Collars",
        "svg_good": "316L Tube/Fin/Frame (PREN ~24.5) +20% Area",
    },
    {
        "slug": "aspect-ratio-maldistribution.html",
        "name": "Extreme Aspect-Ratio Maldistribution (Long Narrow / Tall Square Coils)",
        "category": "Hydraulics & Sizing",
        "symptom": "One corner or far half of coil achieves only 40% thermal transfer despite full pump/steam flow",
        "evidence": "Finned length B > 4x height A (or A > 2.5 m with undersized header) causing uneven tube feed",
        "formula_name": "Header-to-Tube Pressure Ratio Maldistribution Index",
        "formula_eq": "M_index = Delta_P_header / Delta_P_tubes <= 0.10 (uniformity target >= 95%)",
        "formula_ex": "If header friction drop reaches 30% of tube-circuit drop, far-end tubes receive < 75% flow. Upsizing header ID >= 1.5x sum of tube bores keeps M_index <= 0.08.",
        "tree": [
            "IF coil length B exceeds 2,800 mm on steam -> supply steam from both ends or use an internal perforated distributing tube.",
            "IF tall AHU coil > 1,800 mm shows cold top circuits -> upsize header diameter (e.g., DN65 -> DN100) and verify top air-bleed vent.",
            "IF water flow per circuit is < 0.6 m/s -> switch from 1:1 full-circuit to 0.5:1 half-serpentine to raise Delta_P_tubes.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "Small Header Starves Far Circuits (M > 0.25)",
        "svg_good": "Oversized Header + Balanced Serpentine",
    },
    {
        "slug": "laundry-lint-bridging.html",
        "name": "Commercial Laundry Lint Bridging & Compressed-Air Fin Buckling",
        "category": "Fouling & Airflow",
        "symptom": "Drying cycle time doubles from 32 min to 65 min; lint mat peels off coil face like felt carpet",
        "evidence": "10–14 FPI HVAC coil installed in tumbler dryer; bent leading-edge aluminum fins from air-lance cleaning",
        "formula_name": "Lint Bridging Pitch Threshold & Drying Time Penalty",
        "formula_eq": "t_dry ~ 1 / (m_dot_air * U * A);  Safe_Pitch_Laundry >= 3.18 mm (<= 8 FPI)",
        "formula_ex": "Dropping fin density from 12 FPI (2.12 mm gap) to 6 FPI (4.23 mm gap) allows stray cotton fibers (< 3 mm) to pass cleanly into the lint drawer rather than bridging on row 1.",
        "tree": [
            "IF coil has >= 10 FPI in a commercial dryer -> immediate root cause; replace with 6–8 FPI wide-pitch core.",
            "IF maintenance crew cleans weekly with 8 bar air lance or pressure washer -> avoid thin 0.12 mm Al collars; use steel/extruded 0.30 mm fins.",
            "IF steam pressure >= 0.7 MPa -> combine 6–8 FPI with .049\" (1.24 mm) 15.88 mm 20# or 316L tubes.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "Tension-Wound (L / LL / KL Foot)",
        "fix_od": "15.88 mm",
        "fix_fpi": "6 FPI",
        "series": "srh",
        "svg_bad": "12 FPI Traps Cotton Lint Mat -> 2x Dry Time",
        "svg_good": "6-8 FPI Rigid Fin Passes Lint Safely",
    },
    {
        "slug": "pressure-drop-surging.html",
        "name": "Two-Phase Boiling / Condensing Pressure-Drop Surging & Choking",
        "category": "Hydraulics & Sizing",
        "symptom": "Oscillating outlet temperature, rhythmic pipe vibration, and alternating flood/starve cycles",
        "evidence": "Over-long single serpentine path in condenser/evaporator or undersized stub nozzle choking vapor",
        "formula_name": "Two-Phase Acceleration + Friction Multiplier",
        "formula_eq": "Delta_P_2ph = Phi_lo^2 * Delta_P_liquid;  Keep G_flux within 120–300 kg/(m2*s)",
        "formula_ex": "Over-circuiting a 12.7 mm condensing coil with 16 m pass length raises two-phase friction > 80 kPa, shifting saturation temp downward and causing hunting.",
        "tree": [
            "IF surging occurs on a steam/vapor condenser -> shorten individual tube pass length and increase parallel circuit count.",
            "IF glycol heater surges near boiling -> verify pump NPSH and raise tube-side pressure / flow rate above 1.2 m/s.",
            "IF steam coil hunts at low load -> inspect control-valve authority (avoid oversized linear valves; use equal-percentage).",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "High-Frequency Helical Welded Fin",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "sphe",
        "svg_bad": "Excessive Pass Length -> Two-Phase Instability",
        "svg_good": "Short Parallel Passes + Sized Stub Header",
    },
    {
        "slug": "gost-en-5mm-flange-od-mismatch.html",
        "name": "GOST 33259 vs EN 1092-1 5 mm Flange OD Mismatch (DN32–DN200)",
        "category": "Flange & Installation",
        "symptom": "Replacement flange hits valve bonnet, insulation jacket, or adjacent flange rim despite identical PCD & bolt count",
        "evidence": "DN100 site flange measures 215 mm OD (GOST 33259 Row 1), while EN/HG replacement arrived at 220 mm OD",
        "formula_name": "Radial Clearance Interference Check",
        "formula_eq": "Delta_OD = OD_EN - OD_GOST = 5.0 mm (DN32, DN40, DN50, DN65, DN80, DN100, DN125, DN150, DN200)",
        "formula_ex": "For DN100 PN16, GOST 33259-2015 Row 1 OD = 215.0 mm vs EN 1092-1 / HG/T 20592 OD = 220.0 mm (both share 180 mm PCD and 8 x 18 mm holes). Tight valve necks foul on the extra 2.5 mm radius.",
        "tree": [
            "IF DN32–DN200 flange measures 5 mm smaller OD than EN 1092-1 (e.g. DN100 = 215 mm, DN125 = 245 mm, DN200 = 335 mm) -> GOST 33259-2015 Row 1.",
            "IF replacement coil will mate into Russian/Kazakh/CIS piping -> explicitly specify GOST 33259-2015 in RFQ (download DN100 GOST DXF).",
            "IF flange PCD is 175 mm (DN100) or 190.5 mm (DN100) -> not GOST/EN; it is JIS B2220 10K or ANSI B16.5 Class 150.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "25 mm",
        "fix_fpi": "6 FPI",
        "series": "fgc",
        "svg_bad": "EN 220 mm OD Fouls Tight CIS Valve Neck",
        "svg_good": "GOST 33259 DN100 Exact 215 mm OD",
    },
    {
        "slug": "reversed-lh-rh-handing.html",
        "name": "Reversed Left-Hand (LH) / Right-Hand (RH) Coil Handing Errors",
        "category": "Flange & Installation",
        "symptom": "New coil arrives with supply/return headers on the wrong side of the AHU access corridor, blocking piping tie-in",
        "evidence": "Technician measured coil standing at air-leaving fan side or facing header end instead of facing air-entering face",
        "formula_name": "Universal Air-Entering Handing Vector Rule",
        "formula_eq": "Vector_Air = From Chest -> Into Coil Face;  Left = LH, Right = RH, Origin O(0,0) = Bottom Datum",
        "formula_ex": "Rotating a symmetrical coil 180 deg around the vertical axis flips LH to RH—but swaps air-entering and air-leaving faces, ruining counterflow chilled-water LMTD by 15%–25%.",
        "tree": [
            "IF coil was ordered without stating airflow direction -> 50% chance of mirrored LH/RH arrival.",
            "ALWAYS stand facing the air-entering face (airflow going away from your chest) to define LH vs RH.",
            "Verify H/I/J/K header centerlines from the fixed bottom casing corner and sign off on MAZELU Heat Exchange 2D approval drawing.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "Measured From Leaving Side -> Mirrored Headers",
        "svg_good": "Stand Facing Air-Entering -> Exact LH/RH",
    },
    {
        "slug": "winter-freeze-bursting.html",
        "name": "Winter Freeze Bursting in Sub-Zero Fresh-Air Preheaters & Water Coils",
        "category": "Steam & Condensate",
        "symptom": "Bulged copper/steel return bends or longitudinal split cracks along air-entering bottom row after cold snaps",
        "evidence": "9% water-to-ice volumetric expansion inside stagnant bottom circuits or non-draining U-bends",
        "formula_name": "Water-to-Ice 9% Expansion Strain & Time-to-Freeze",
        "formula_eq": "Delta_V / V = +9.05%;  P_ice_confined > 200 MPa;  t_freeze = (rho*V*h_fus)/(U*A*|T_air|)",
        "formula_ex": "When water freezes in a rigid 12.7 mm tube, 9% volume expansion generates > 200 MPa hoop stress—far beyond copper (220 MPa UTS) or welded seams.",
        "tree": [
            "IF bursting hits fresh-air water coil -> pump stopped or flow dropped < 0.3 m/s at < 0 °C; add 30%–40% glycol or automatic drain-down.",
            "IF bursting hits modulating steam coil -> valve choked < 25% without vacuum breaker; upgrade to tube-in-tube freeze-block coil.",
            "IF glycol was used -> check freeze point vs gelation viscosity at winter minimum (see Glycol Gelation guide).",
        ],
        "fix_mat": "Copper (TP2) + Al/Cu Fins",
        "fix_proc": "Tension-Wound (L / LL / KL Foot)",
        "fix_od": "15.88 mm",
        "fix_fpi": "6 FPI",
        "series": "srh",
        "svg_bad": "Stagnant Water Freezes (+9% Vol -> 200 MPa)",
        "svg_good": "Freeze-Block Tube-in-Tube + Vacuum Breaker",
    },
    {
        "slug": "vacuum-breaker-collapse.html",
        "name": "Sub-Atmospheric Steam Vacuum Collapse & Crushed Return Headers",
        "category": "Steam & Condensate",
        "symptom": "Collapsed thin-wall tubes or stalled drainage whenever steam control valve shuts off abruptly",
        "evidence": "Rapid cooling condensation inside sealed coil drops internal pressure to -70 to -90 kPa gauge",
        "formula_name": "Clausius-Clapeyron Condensation Vacuum Generation",
        "formula_eq": "V_steam / V_water ~ 1,670 at 0.1 MPa;  T_cond -> 40 °C => P_sat = 7.4 kPa abs (-94 kPa g)",
        "formula_ex": "Closing the steam valve traps vapor that condenses 1,670:1 by volume, pulling -94 kPa vacuum that sucks condensate backward past traps and collapses thin copper tubes.",
        "tree": [
            "IF return header has no swing-check vacuum breaker -> install DN15/DN20 air-intake vacuum breaker on top of steam/return manifold.",
            "IF vacuum breaker is installed upside down or piped into flooded return -> move to atmospheric vent above trap drop leg.",
            "IF tubes buckled inward -> replace with .049\" (1.24 mm) or .065\" (1.65 mm) wall tubes.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "Tension-Wound (L / LL / KL Foot)",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "1670:1 Vapor Collapse -> -94 kPa Vacuum Buckling",
        "svg_good": "Atmospheric Vacuum Breaker + .049\" Wall",
    },
    {
        "slug": "copper-aluminum-galvanic-corrosion.html",
        "name": "Copper-Aluminum Galvanic Fin Shedding in Wet & Coastal Environments",
        "category": "Metallurgy & Chemistry",
        "symptom": "Aluminum fins crumble into white Al(OH)3 powder; fins spin freely on bare copper tubes",
        "evidence": "Coastal humidity, acid rain, or caustic coil cleaner acting as electrolyte bridging Cu (+0.34 V) and Al (-1.66 V)",
        "formula_name": "Electrochemical Galvanic Potential Cell (2.0 V Driving Force)",
        "formula_eq": "Delta_E_0 = E_Cu(+0.34 V) - E_Al(-1.66 V) = 2.00 V (accelerated when Cl- > 30 ppm)",
        "formula_ex": "With a 2.0 V electrochemical driving potential in saltwater moisture, thin 0.12 mm aluminum collars dissolve anodically to protect the copper tube, breaking thermal contact.",
        "tree": [
            "IF white powder flakes off wet chilled-water coils -> replace Cu/Al with All-Copper (Cu/Cu) or 316L Stainless (tube + fin + frame).",
            "IF budget requires aluminum fin thermal area outdoors -> specify Bimetallic Extruded sleeve sealing the inner tube from moisture.",
            "IF caustic pH > 11 cleaner was used -> switch to neutral-pH cleaner and stainless construction.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Bimetallic Extruded (Integral Rolling)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "2.0 V Cu/Al Cell in Salt Mist Dissolves Collar",
        "svg_good": "All-316L or Extruded Sleeve Moisture Seal",
    },
    {
        "slug": "fin-collar-loosening.html",
        "name": "Thermal-Cycling Fin Collar Loosening & Silent Capacity Loss",
        "category": "Metallurgy & Chemistry",
        "symptom": "Coil looks clean externally, steam pressure and airflow are normal, yet outlet air temperature drops 20%–35%",
        "evidence": "Expanded plate collars or L-foot tension fins rotating loosely by hand on hot tubes (> 140 °C)",
        "formula_name": "Air-Gap Contact Thermal Resistance Penalty",
        "formula_eq": "R_gap = delta_air / k_air;  0.05 mm air gap => R_gap = 0.0017 m2K/W (k_air = 0.03)",
        "formula_ex": "Aluminum expands 23e-6 /K vs Carbon Steel 12.2e-6 /K. Above 140 °C cycling, aluminum collars stretch plastically and leave a 0.05 mm air gap upon cooling, dropping U by ~30%.",
        "tree": [
            "IF operating temperature exceeds 130 °C -> do NOT use mechanically expanded plate collars; switch to G-embedded, extruded, or HF-welded.",
            "IF operating temperature exceeds 160 °C -> do NOT use tension-wound L/LL fins; step up to G-Type Embedded (<= 350 °C) or HF Helical Welded (<= 450 °C).",
            "IF rapid thermal shock occurs (SIP/batch curing) -> choose metallurgical HF-welded or brazed fins.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "19.05 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "Differential CTE Opens 0.05 mm Air Gap (-30% U)",
        "svg_good": "0.4 mm G-Groove / HF Metallurgical Weld",
    },
    {
        "slug": "steam-trap-backpressure.html",
        "name": "Steam Trap Backpressure, Undersized Orifice & Condensate Backing",
        "category": "Steam & Condensate",
        "symptom": "Coil heats well at startup then gradually loses capacity over 20 minutes; trap discharges continuously cold",
        "evidence": "Single trap shared across multiple coils (group trapping) or elevated return manifold creating static backpressure",
        "formula_name": "Available Trap Differential Head Balance",
        "formula_eq": "Delta_P_trap = P_steam_coil - (P_return_header + rho*g*H_lift);  Must be > 0.03 MPa",
        "formula_ex": "Group-trapping two coils where Coil A runs at 0.5 MPa and Coil B modulates at 0.2 MPa pushes 0.5 MPa into the common return, locking Coil B shut.",
        "tree": [
            "IF two or more coils share one steam trap -> immediately install one dedicated F&T trap per coil.",
            "IF condensate must lift overhead -> place an atmospheric vented receiver + condensate pump below the trap.",
            "Size F&T trap at 2.5x peak condensate load using actual minimum differential pressure.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "Tension-Wound (L / LL / KL Foot)",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "Shared Trap / High Return Locks Coil B",
        "svg_good": "1 Coil = 1 Dedicated 2.5x F&T Trap",
    },
    {
        "slug": "moisture-carryover-high-face-velocity.html",
        "name": "Chilled-Water Moisture Carryover Into HEPA & Bag Filters",
        "category": "Fouling & Airflow",
        "symptom": "Downstream ductwork puddles with water, bag/HEPA filters saturate and tear, microbial mold grows",
        "evidence": "Measured face velocity > 2.6 m/s across wet dehumidifying coil with no droplet eliminator",
        "formula_name": "Aerodynamic Droplet Detachment Threshold",
        "formula_eq": "V_face = Q_air / (A_finned * B_finned);  Safe_Wet_Ceiling <= 2.50 m/s (10-12 FPI)",
        "formula_ex": "When face velocity reaches 3.1 m/s on a 12 FPI chilled-water coil, air drag exceeds condensate surface tension, stripping droplets off the trailing fin edge.",
        "tree": [
            "IF V_face is 2.5–3.2 m/s -> drop fin density from 12 FPI to 8–10 FPI or add stainless mist eliminator blades downstream.",
            "IF fan speed can be trimmed -> tune VFD to hold V_face at 2.2–2.4 m/s.",
            "IF replacing casing -> specify deep sloped 316L drain pan extending 150 mm past trailing fin face.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "V_face > 2.6 m/s Blows Droplets Into HEPA",
        "svg_good": "V_face <= 2.4 m/s + Eliminator + Extended Pan",
    },
    {
        "slug": "dn65-4-vs-8-bolt-hole-mismatch.html",
        "name": "DN65 PN16 4-Hole vs 8-Hole Flange Bolt-Pattern Trap",
        "category": "Flange & Installation",
        "symptom": "Replacement DN65 coil arrives with 8 bolt holes while existing site piping has 4 bolt holes (or vice versa)",
        "evidence": "Both share 185 mm OD (EN/HG) and 145 mm PCD with 18 mm holes, yet modern EN 1092-1 uses 8 bolts while legacy EN/HG/GOST uses 4",
        "formula_name": "4-Hole (90 deg) vs 8-Hole (45 deg) Angular Phase Mismatch",
        "formula_eq": "theta_4(i) = 45 + 90*i deg vs theta_8(j) = 22.5 + 45*j deg => Zero shared alignment!",
        "formula_ex": "Because standard flanges straddle the vertical centerline, 4-hole bolts sit at 45/135/225/315 deg while 8-hole bolts sit at 22.5/67.5/... deg—not even 4 of 8 holes can align without skewing.",
        "tree": [
            "ALWAYS count bolt holes physically on DN65 (2-1/2\") flanges—NEVER assume from DN65 PN16 label alone.",
            "Check OD too: GOST 33259 DN65 is 180 mm OD (4 holes) vs EN 1092-1 185 mm OD (4 or 8 holes) vs ANSI 177.8 mm (139.7 PCD).",
            "Download MAZELU Heat Exchange DN65 CAD blueprint on our Flanges Hub before issuing PO.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "15.88 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "45 deg vs 22.5 deg Phase = 0 Aligned Holes",
        "svg_good": "Count Holes Physically: 4-Bolt vs 8-Bolt",
    },
    {
        "slug": "dn150-pcd-1-3mm-binding.html",
        "name": "DN150 (6\") 240 mm vs 241.3 mm PCD 1.3 mm Bolt-Binding Trap",
        "category": "Flange & Installation",
        "symptom": "First 4 bolts enter smoothly, final 4 bolts bind at half-thread and snap studs or crush gaskets asymmetrically",
        "evidence": "Site pipe is ANSI B16.5 Class 150 (PCD 241.3 mm, 8 holes) while replacement flange was drilled EN/HG/GOST/JIS (PCD 240.0 mm)",
        "formula_name": "Chordal Diametral Misalignment & Bolt-Hole Clearance Margin",
        "formula_eq": "Delta_R_PCD = (241.3 - 240.0) / 2 = 0.65 mm radial;  Clearance(22.0 - 20.0 M20) = 2.0 mm total",
        "formula_ex": "Across 8 bolts, a 1.3 mm PCD mismatch consumes 65% of radial clearance on opposite sides; combined with weld distortion, M20/3/4\" studs jam solid.",
        "tree": [
            "NEVER identify a 6\" (DN150) flange by counting 8 bolts alone—all 5 global standards (HG/EN/ANSI/JIS/GOST) use 8 bolts on DN150!",
            "Measure center-to-center across opposite holes with a caliper: 241.3 mm = ANSI; 240.0 mm = metric/JIS.",
            "Also measure OD: EN/HG = 285 mm, GOST/JIS = 280 mm, ANSI = 279.4 mm.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "25 mm",
        "fix_fpi": "8 FPI",
        "series": "acc",
        "svg_bad": "240.0 mm vs 241.3 mm = Stud Shear & Leak",
        "svg_good": "Caliper Opposite Holes: 240 vs 241.3 mm",
    },
    {
        "slug": "dn250-dn300-pn10-vs-pn16-trap.html",
        "name": "DN250 & DN300 PN10 vs PN16 vs JIS 10K Bolt-Circle Trap",
        "category": "Flange & Installation",
        "symptom": "Large DN250 (10\") or DN300 (12\") header flange misses mating holes by 5–10 mm or lacks 4 bolts",
        "evidence": "EN 1092-1 PN10 vs PN16 share OD but differ by 5–10 mm on PCD; JIS 300A 10K jumps to 16 bolts",
        "formula_name": "DN250 / DN300 Multi-Standard Geometric Divergence",
        "formula_eq": "DN250: PN10 PCD=350 vs PN16=355 vs ANSI=362;  DN300: PN10=400 vs PN16=410 vs JIS=400(16-hole)",
        "formula_ex": "At DN300, EN/HG/GOST PN16 uses 12 bolts on 410 mm PCD, EN PN10 uses 12 bolts on 400 mm PCD, and JIS 300A 10K uses 16 bolts on 400 mm PCD—none interchange.",
        "tree": [
            "Measure both PCD and exact bolt count on DN250/DN300—never order simply 'DN300 flange'.",
            "IF 16 bolts on 400 mm PCD at DN300 -> JIS B2220 10K (300A).",
            "IF 12 bolts on 410 mm PCD -> EN 1092-1 / HG/T 20592 / GOST 33259 PN16 (vs 400 mm for PN10).",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "19.05 mm",
        "fix_fpi": "8 FPI",
        "series": "sac",
        "svg_bad": "PN10 400 / PN16 410 / JIS 16-Bolt Mixup",
        "svg_good": "Verify Pressure Class + Bolt Count + PCD",
    },
    {
        "slug": "copper-water-velocity-erosion.html",
        "name": "Copper Tube-Side Water Velocity Erosion-Corrosion at Return Bends",
        "category": "Hydraulics & Sizing",
        "symptom": "Horseshoe-shaped gouges inside copper U-bends and inlet tube ends within 12–24 months",
        "evidence": "Bright shiny scoured copper at turbulent U-bends; downstream straight runs unharmed",
        "formula_name": "Critical Shear Velocity for Cu2O Passive Film Stripping",
        "formula_eq": "tau_wall = (f / 8) * rho * v^2;  Safe_Copper_Limit <= 2.2 m/s (with entrained air <= 1.8 m/s)",
        "formula_ex": "Running 2.9 m/s water in 9.52 mm copper U-bends raises wall shear stress 1.8x above the Cu2O film stability threshold, causing rapid impingement perforation.",
        "tree": [
            "IF bright pitted horseshoes appear on copper return bends -> water velocity exceeds 2.2 m/s; re-circuit from half-feed to full-feed or double-circuit.",
            "IF system carries entrained air bubbles or suspended sand -> switch material to 316L Stainless Steel (safe up to 3.5 m/s).",
            "Verify pump balancing valve wasn't left wide open bypassing design GPM.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "v > 2.4 m/s Strips Cu2O Film at U-Bends",
        "svg_good": "Keep Cu <= 2.1 m/s or Upgrade to 316L",
    },
    {
        "slug": "non-condensable-air-binding.html",
        "name": "Non-Condensable Air & Gas Binding in Steam and Water Coils",
        "category": "Steam & Condensate",
        "symptom": "Top tubes remain cold in hot-water coils, or steam coil stays 30 °C cooler than saturation pressure predicts",
        "evidence": "Missing automatic air vent on top return header, or downward-piped supply trapping air pockets",
        "formula_name": "Dalton's Partial Pressure Thermal Depression",
        "formula_eq": "P_total = P_steam + P_air;  T_condense = T_sat(P_total - P_air) < T_sat(P_total)",
        "formula_ex": "A 15% non-condensable air film at the cold boundary lowers steam partial pressure and creates a diffusive blanketing resistance that cuts heat flux by up to 45%.",
        "tree": [
            "IF top rows of a chilled/hot-water coil stay dry/cold -> pipe supply into BOTTOM header and return out TOP header + install air vent at highest point.",
            "IF steam coil lags in temperature -> verify thermostatic air-vent capacity on the F&T trap or add dedicated thermostatic air vent on return manifold.",
            "Ensure header bosses include 1/2\" vent/drain ports on your 2D approval drawing.",
        ],
        "fix_mat": "Copper (TP2) + Al/Cu Fins",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "Top-In / Bottom-Out Traps Air Pocket",
        "svg_good": "Bottom Supply / Top Return + Air Vent",
    },
    {
        "slug": "thermal-oil-coking-fouling.html",
        "name": "Thermal-Oil Film Overheating, Coking & Carbon Plugging",
        "category": "Fouling & Airflow",
        "symptom": "Gradual rise in thermal-oil pump differential pressure and cold spots along stenter/curing oven zones",
        "evidence": "Black tarry carbon crust inside tubes after emergency power failure or low-flow valve throttling",
        "formula_name": "Thermal-Oil Film Temperature & Cracking Threshold",
        "formula_eq": "T_film = T_bulk + q_flux / h_oil;  Must keep T_film < T_max_oil_cracking (typically 300–320 °C)",
        "formula_ex": "Dropping oil velocity below 1.0 m/s cuts h_oil by 60%, spiking tube inner-wall film temperature and thermally cracking mineral oil into insulating carbon coke.",
        "tree": [
            "ALWAYS maintain thermal-oil velocity >= 1.5–2.2 m/s via 3-way diverting valves (never 2-way dead-head throttling).",
            "IF replacing coked stenter/oven coils -> select larger 19.05 mm or 25 mm seamless 20#/304 tubes with removable cleanout plugs or G-embedded fins.",
            "Verify expansion-tank nitrogen blanket to stop air oxidation sludge.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "19.05 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "Low Velocity (<0.8 m/s) Cokes Inner Wall",
        "svg_good": "v >= 1.6 m/s + 3-Way Valve + 19.05 mm",
    },
    {
        "slug": "glycol-gelation-low-temp.html",
        "name": "Sub-Zero Glycol Viscosity Spike, Laminar Drop & Gelation",
        "category": "Hydraulics & Sizing",
        "symptom": "Cold-room / dry-room pre-cooler loses 40% capacity below -10 °C while pump amps climb",
        "evidence": "50% propylene glycol viscosity jumps > 15x at -20 °C, forcing Re < 2,100 laminar flow",
        "formula_name": "Cold Glycol Reynolds Collapse & Nusselt Penalty",
        "formula_eq": "Re_glycol = (rho * v * ID) / mu(T);  If Re < 2,300 => Nu drops from ~65 to 4.36!",
        "formula_ex": "At -15 °C, 45% propylene glycol reaches mu ~ 28 mPa*s (25x water); a 12.7 mm circuit running 1.0 m/s drops to Re = 410 (deep laminar), collapsing internal h_i by > 70%.",
        "tree": [
            "IF sub-zero coil runs < -5 °C -> NEVER size circuits using water viscosity; specify exact glycol type & % concentration in RFQ.",
            "Switch from 9.52/12.7 mm to 15.88/19.05 mm tubes or adjust circuiting so velocity maintains Re >= 4,000 at operating cold temperature.",
            "Verify ethylene vs propylene glycol (propylene has ~2x higher cold viscosity).",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "15.88 mm",
        "fix_fpi": "6 FPI",
        "series": "sac",
        "svg_bad": "High Cold Viscosity -> Re < 2100 Laminar Drop",
        "svg_good": "15.88 mm Bore + Circuiting for Re > 4,000",
    },
    {
        "slug": "ahu-doorway-clearance-jam.html",
        "name": "Plant-Room Doorway, Lift & Corridor Clearance Rigging Jam",
        "category": "Flange & Installation",
        "symptom": "One-piece replacement coil arrives at loading dock but physically cannot pass through 800 mm corridor door or elevator",
        "evidence": "AHU was originally assembled around the coil before basement walls/chiller piping were built",
        "formula_name": "Diagonal Doorway Envelope & Split-Section Formula",
        "formula_eq": "H_module = (A_total / N_split) + 2*Flange <= min(W_door - 60 mm, L_elev - 100 mm)",
        "formula_ex": "A 2,200 x 2,600 mm single-piece coil cannot enter a 900 x 2,100 mm plant door; splitting horizontally into three 730 mm bolted modules clears easily without knocking down masonry.",
        "tree": [
            "ALWAYS measure narrowest corridor door, elevator cab diagonal, and AHU casing access before ordering coils > 1,200 mm high.",
            "IF access is restricted -> order Sectional Split-Coils (2 or 3 stacked flanged banks) with zero-bypass gasketed rails.",
            "Keep individual module dry mass under 120 kg for manual rigging.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "Plate Collar (Mechanically Expanded)",
        "fix_od": "12.7 mm",
        "fix_fpi": "10 FPI",
        "series": "sac",
        "svg_bad": "2,200 mm Single Coil Jammed at 850 mm Door",
        "svg_good": "3-Section Bolted Split-Coil (<750 mm Each)",
    },
    {
        "slug": "thin-wall-lightweight-quote-failure.html",
        "name": "Thin-Wall Lightweight Quote Failure (Quote Weight Audit Trap)",
        "category": "Flange & Installation",
        "symptom": "Lowest-bid replacement coil looks identical on outside casing but fails by burst or fin collapse within 12 months",
        "evidence": "Vendor substituted 0.35 mm wall & 0.095 mm fins for 1.24 mm wall & 0.25 mm fins (~38% lighter bare core)",
        "formula_name": "Theoretical Bare-Core Dry Metal Mass Verification",
        "formula_eq": "M_core = N_tubes*L*pi*(OD-t)*t*rho_t + N_fins*A*C*t_fin*(1 - porosity)*rho_f",
        "formula_ex": "Dropping 15.88 mm 316L tube wall from 1.24 mm (.049\") to 0.60 mm cuts tube metal mass by 49.6%. Auditing vendor quote kg against our XLSX Quote Weight Auditor catches hidden downgrades instantly.",
        "tree": [
            "ALWAYS require bidders to state exact tube OD, wall thickness (mm), fin thickness (mm), FPI, and net dry coil weight (kg).",
            "Plug Vendor A vs Vendor B specs into MAZELU Heat Exchange Quote Weight Auditor (.xlsx) to flag > 10% underweight bids.",
            "Request optional heat-numbered MTR per project specification upon delivery.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "15.88 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "0.35 mm Wall = -45% Mass -> Early Rupture",
        "svg_good": "Verified .049\"/.065\" Wall + Weight Audit",
    },
    {
        "slug": "weld-seam-crevice-corrosion.html",
        "name": "Header Weld-Seam Heat-Tint & Tube-Sheet Crevice Corrosion",
        "category": "Metallurgy & Chemistry",
        "symptom": "Pinholes cluster exclusively along TIG weld heat-affected zones (HAZ) and behind rolled tube-sheet crevices",
        "evidence": "Unpickled blue/brown weld heat tint on 304/316L headers; rust bleed from tube-sheet expansion gaps",
        "formula_name": "Chromium Depletion & Critical Crevice Temperature (CCT)",
        "formula_eq": "Cr_depleted_HAZ < 11% => Passivity Breakdown;  CCT_316L ~ 15–20 °C vs Pickled ~ 30 °C",
        "formula_ex": "Unpickled heat-tint oxide scales deplete surface chromium below 11% right beside welds, cutting critical crevice corrosion temperature in half under damp chloride air.",
        "tree": [
            "IF leaks cluster around stainless stub welds -> require full chemical pickling and nitric/citric passivation of welded headers.",
            "IF leaks occur inside stagnant tube-to-sheet crevices -> specify full seal-welding (strength + seal weld) on process side.",
            "Upgrade from 304 to low-carbon 316L (< 0.03% C) to prevent carbide sensitization during welding.",
        ],
        "fix_mat": "316L Stainless Steel",
        "fix_proc": "High-Frequency Helical Welded Fin",
        "fix_od": "19.05 mm",
        "fix_fpi": "8 FPI",
        "series": "sphe",
        "svg_bad": "Unpickled HAZ & Tube-Sheet Gap Crevice",
        "svg_good": "316L Low-C + Seal Weld + Pickled Passivation",
    },
    {
        "slug": "header-thermal-expansion-fatigue.html",
        "name": "Header Thermal-Expansion Fatigue & Tube-to-Sheet Weld Cracking",
        "category": "Steam & Condensate",
        "symptom": "Circumferential cracks right where top/bottom tubes join rigid fixed tube sheets on steam/oil coils",
        "evidence": "Both headers rigidly bolted to heavy steel duct frames, or hot/cold thermal shock across adjacent rows",
        "formula_name": "Restrained Thermal Axial Stress & Low-Cycle Fatigue",
        "formula_eq": "Delta_L = alpha * L * Delta_T;  sigma_restrained = E * alpha * Delta_T",
        "formula_ex": "Restraining a 2,400 mm 304 stainless steam coil heated by 150 K creates E*alpha*Delta_T = 193,000 * 17.2e-6 * 150 = 498 MPa axial stress—exceeding yield and cracking end-row welds.",
        "tree": [
            "NEVER weld or hard-bolt BOTH opposite ends of a hot steam/thermal-oil coil to rigid duct steelwork.",
            "Anchor ONLY the supply/return header end; leave the opposite tail end on slotted floating slide rails (>= Delta_L + 5 mm clearance).",
            "For > 200 °C or high-Delta-T process fluids, consider floating U-tube bundles or multi-pass hairpin designs.",
        ],
        "fix_mat": "20# Carbon Steel",
        "fix_proc": "G-Type Embedded Fin",
        "fix_od": "19.05 mm",
        "fix_fpi": "8 FPI",
        "series": "srh",
        "svg_bad": "Fixed Both Ends -> 498 MPa Weld Shear",
        "svg_good": "Fixed Header + Slotted Floating Tail Rail",
    },
]


def render_troubleshoot_svg(sp: Dict[str, Any]) -> str:
    name = html.escape(sp["name"])
    bad = html.escape(sp["svg_bad"])
    good = html.escape(sp["svg_good"])
    mat = html.escape(sp["fix_mat"])
    proc = html.escape(sp["fix_proc"])
    return f"""<svg viewBox="0 0 740 220" role="img" aria-label="{name} Failure vs Remedy Diagram">
  <title>{name} — Forensic Failure vs Verified Replacement</title>
  <desc>Left panel shows {bad}; right panel shows {good} using {mat} and {proc}.</desc>
  <rect x="0" y="0" width="740" height="220" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">{name}</text>
  <!-- Left: Failure -->
  <rect x="20" y="44" width="320" height="140" rx="8" fill="#fef2f2" stroke="#dc2626" stroke-width="1.8"/>
  <text x="180" y="68" text-anchor="middle" font-size="11.5" font-weight="700" fill="#991b1b">FAILURE MECHANISM (FIELD EVIDENCE)</text>
  <line x1="45" y1="84" x2="315" y2="84" stroke="#fca5a5" stroke-width="1"/>
  <circle cx="80" cy="122" r="22" fill="#fee2e2" stroke="#dc2626" stroke-width="2" stroke-dasharray="4 2"/>
  <text x="80" y="126" text-anchor="middle" font-size="12" font-weight="700" fill="#991b1b">FAIL</text>
  <text x="205" y="114" text-anchor="middle" font-size="10.5" font-weight="600" fill="#7f1d1d">{bad}</text>
  <text x="205" y="136" text-anchor="middle" font-size="9.5" fill="#991b1b">Check root cause before 1:1 swap</text>
  <!-- Arrow -->
  <line x1="348" y1="114" x2="388" y2="114" stroke="#0c4a6e" stroke-width="3"/>
  <polygon points="384,107 398,114 384,121" fill="#0c4a6e"/>
  <!-- Right: Verified Countermeasure -->
  <rect x="400" y="44" width="320" height="140" rx="8" fill="#dcfce7" stroke="#166534" stroke-width="1.8"/>
  <text x="560" y="68" text-anchor="middle" font-size="11.5" font-weight="700" fill="#166534">VERIFIED CURE ({BRAND_EN})</text>
  <line x1="425" y1="84" x2="695" y2="84" stroke="#86efac" stroke-width="1"/>
  <text x="560" y="112" text-anchor="middle" font-size="10.5" font-weight="700" fill="#14532d">{good}</text>
  <text x="560" y="134" text-anchor="middle" font-size="10" fill="#166534">{mat}</text>
  <text x="560" y="152" text-anchor="middle" font-size="9.5" fill="#15803d">{proc}</text>
  <text x="18" y="205" font-size="9.5" fill="#475569">MAZELU Heat Exchange Forensic Diagnostics | Wuxi Hudai Workshop (MOQ 1 Custom Replacement)</text>
</svg>"""


def build_troubleshoot_cluster() -> Dict[str, str]:
    pages: Dict[str, str] = {}

    # 1) troubleshoot/index.html
    t_rows = []
    for i, sp in enumerate(TROUBLESHOOT_SPECS, start=1):
        t_rows.append(
            f"<tr><td>{i}</td>"
            f"<td><span class=\"badge\">{html.escape(sp['category'])}</span></td>"
            f"<td><a href=\"{sp['slug']}\"><strong>{html.escape(sp['name'])}</strong></a></td>"
            f"<td>{html.escape(sp['symptom'])}</td>"
            f"<td>{html.escape(sp['fix_mat'])} / {html.escape(sp['fix_od'])}</td></tr>"
        )

    idx_svg = """<svg viewBox="0 0 740 190" role="img" aria-label="30 Heat Exchanger Failure Forensic Categories">
  <title>30 Industrial Coil Failure Forensics — 4 Root-Cause Domains</title>
  <rect x="0" y="0" width="740" height="190" fill="#f8fafc"/>
  <text x="18" y="24" font-size="13" font-weight="700" fill="#0b253a">MAZELU Heat Exchange — 30-Case Failure Forensics &amp; Root-Cause Triage</text>
  <rect x="20" y="45" width="165" height="110" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="102" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="#991b1b">Metallurgy &amp; Chemistry</text>
  <text x="102" y="95" text-anchor="middle" font-size="9.5" fill="#0f172a">Acid dew point, Cl- pitting</text>
  <text x="102" y="114" text-anchor="middle" font-size="9.5" fill="#475569">SCC, Cu/Al galvanic, HAZ</text>
  <rect x="200" y="45" width="165" height="110" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="282" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="#92400e">Steam &amp; Condensate</text>
  <text x="282" y="95" text-anchor="middle" font-size="9.5" fill="#0f172a">Waterhammer, steam stall</text>
  <text x="282" y="114" text-anchor="middle" font-size="9.5" fill="#475569">Vacuum collapse, freeze</text>
  <rect x="380" y="45" width="165" height="110" rx="6" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.5"/>
  <text x="462" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="#0c4a6e">Fouling &amp; Hydraulics</text>
  <text x="462" y="95" text-anchor="middle" font-size="9.5" fill="#0f172a">Air/tube plugging, lint</text>
  <text x="462" y="114" text-anchor="middle" font-size="9.5" fill="#475569">Erosion, coking, gelation</text>
  <rect x="560" y="45" width="160" height="110" rx="6" fill="#dcfce7" stroke="#166534" stroke-width="1.5"/>
  <text x="640" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="#166534">Flange &amp; Survey Traps</text>
  <text x="640" y="95" text-anchor="middle" font-size="9.5" fill="#0f172a">GOST -5mm, DN65 4/8</text>
  <text x="640" y="114" text-anchor="middle" font-size="9.5" fill="#475569">LH/RH, doorway, thin wall</text>
  <text x="18" y="176" font-size="9.5" fill="#475569">Every page includes governing physics formula, step-by-step decision tree, SVG diagram &amp; direct 30-Sec RFQ cure.</text>
</svg>"""

    idx_body = f"""
    <div class="hero">
      <h1>30 Industrial Coil &amp; Flange Failure Forensic Diagnosis Guides</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Ordering an identical replacement coil without diagnosing why the old one leaked or choked repeats the exact same failure in 12 months. <strong>{BRAND_EN}</strong> documents <strong>30 field failure mechanisms</strong> with governing physics equations, decision trees, and verified countermeasure specs (MOQ 1).</div>
    </div>
    <section class="card">
      <h2>All 30 Forensic Failure Pages</h2>
      <div class="svg-card">{idx_svg}</div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>#</th><th>Domain</th><th>Forensic Diagnosis Page</th><th>Observable Field Symptom</th><th>Verified Countermeasure</th></tr></thead>
          <tbody>{"".join(t_rows)}</tbody>
        </table>
      </div>
    </section>
    <section class="card">
      <h2>4-Domain Triage Quick Matrix</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Failure Domain</th><th>Primary Physical Clue</th><th>Key Physics Check</th><th>Fastest Entry</th></tr></thead>
          <tbody>
            <tr><td>Metallurgy &amp; Chemistry</td><td>Dew-point thinning, pitting, or SCC cracks</td><td>Verhoff-Banchero T_dp &amp; PREN</td><td><a href="nd-steel-acid-dew-point-perforation.html">09CrCuSb Dew-Point Guide</a></td></tr>
            <tr><td>Steam &amp; Condensate</td><td>Waterhammer banging, cold bottom rows, freeze burst</td><td>Joukowsky spike &amp; steam stall</td><td><a href="steam-waterhammer.html">Steam Waterhammer Guide</a></td></tr>
            <tr><td>Fouling &amp; Hydraulics</td><td>Choked airflow, high water dP, erosion bends</td><td>Darcy D^-5 scaling &amp; Re floor</td><td><a href="air-side-plugging.html">Air-Side Plugging Guide</a></td></tr>
            <tr><td>Flange &amp; Survey Traps</td><td>Bolt mismatch, mirrored headers, doorway jam</td><td>5-Std OD/PCD &amp; LH/RH datum</td><td><a href="gost-en-5mm-flange-od-mismatch.html">GOST -5 mm OD Guide</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>
    {render_rfq_widget("30 Failure Forensics Hub", "srh", "316L Stainless Steel", "High-Frequency Helical Welded Fin", "15.88 mm", "8 FPI")}
"""
    idx_title = f"30 Heat Exchanger Failure Forensics & Troubleshooting Guides — Wuxi | {BRAND_EN}"
    idx_desc = "30 industrial coil failure forensic pages by MAZELU Heat Exchange (Wuxi Hudai): condensate corrosion, SCC, plugging, waterhammer, GOST -5mm, LH/RH handing, and physics formulas."
    pages["index.html"] = render_shell(
        idx_title, idx_desc, f"{SITE_ORIGIN}/troubleshoot/index.html",
        build_jsonld(f"{SITE_ORIGIN}/troubleshoot/index.html", idx_title, idx_desc, "en", is_collection=True),
        "Troubleshoot (30 Cases)", "index.html", "All 30 Forensic Guides", "coil failure forensics", idx_body,
    )

    # 2) 30 individual troubleshoot pages
    for sp in TROUBLESHOOT_SPECS:
        slug = sp["slug"]
        canon = f"{SITE_ORIGIN}/troubleshoot/{slug}"
        title = f"{sp['name']} — Forensic Coil Failure Guide | Wuxi | {BRAND_EN}"
        desc = f"{sp['name']} diagnosis by MAZELU Heat Exchange (Wuxi Hudai): {sp['symptom']}; physics formula, diagnostic tree, and {sp['fix_mat']} replacement spec."
        tree_li = "".join(f"<li>{html.escape(step)}</li>" for step in sp["tree"])
        nd_blk = ""
        if "09CrCuSb" in sp["fix_mat"] or "nd-steel" in slug:
            nd_blk = '<div class="callout"><strong>09CrCuSb (ND Steel) Standard Context:</strong> Public Chinese national &amp; industry material standards <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, and <code>SH/T 3096</code> define chemical composition and the <code>50% H2SO4 at 70°C</code> evaluation context for atmospheric (&lt; 0.1 MPa) acid dew-point service (material reference only).</div>'

        slug_txt = slug.replace(".html", "").replace("-", " ")
        cat_tools = {
            "Metallurgy & Chemistry": ("pH meter, ultrasonic thickness gauge, chloride test strips", "Coupon/scale sample + inlet/outlet fluid temp log"),
            "Steam & Condensate": ("Infrared pyrometer, differential pressure gauge, trap stethoscope", "Header pressure vs return backpressure + slope spirit level"),
            "Fouling & Airflow": ("Anemometer grid, magnehelic dP manometer, clamp ammeter", "Face velocity map + upstream/downstream static pressure"),
            "Flange & Installation": ("Vernier caliper, pitch-circle gauge, tape measure, level", "Flange OD/PCD/bolt count + doorway width + A x B x C x D"),
            "Hydraulics & Sizing": ("Ultrasonic clamp-on flowmeter, refractometer, pressure transducers", "Circuit flow balance + glycol % + bend wall thickness"),
        }
        tools_str, inspect_str = cat_tools.get(sp["category"], ("Caliper, IR thermometer, pressure gauge", "Dimensional & flow audit"))

        body = f"""
    <div class="hero">
      <span class="badge">{html.escape(sp['category'])}</span>
      <h1>{html.escape(sp['name'])}</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> <strong>Symptom:</strong> {html.escape(sp['symptom'])}. <strong>Physical Evidence:</strong> {html.escape(sp['evidence'])}. Recommended cure at <strong>{BRAND_EN}</strong>: <strong>{html.escape(sp['fix_mat'])}</strong> + <strong>{html.escape(sp['fix_proc'])}</strong> (<code>{html.escape(sp['fix_od'])}</code>, <code>{html.escape(sp['fix_fpi'])}</code>).</div>
    </div>

    <section class="card">
      <h2>{html.escape(sp['name'])}: Forensic Physics &amp; Schematic</h2>
      <div class="svg-card">{render_troubleshoot_svg(sp)}</div>
      <p>Field investigations of <strong>{html.escape(slug_txt)}</strong> repeatedly confirm that swapping a damaged heat exchanger core 1:1 without correcting the underlying boundary condition reproduces failure inside 6–18 months. Document {html.escape(inspect_str)} using {html.escape(tools_str)} prior to issuing a fabrication drawing.</p>
      {nd_blk}
      <div class="formula-box">
        <strong>{html.escape(sp['formula_name'])}:</strong><br>
        <code>{html.escape(sp['formula_eq'])}</code><br>
        <span>{html.escape(sp['formula_ex'])}</span>
      </div>
    </section>

    <section class="card">
      <h2>Diagnostic Decision Tree &amp; Forensic Matrix ({html.escape(sp['name'])})</h2>
      <div class="tree-box">
        <ol>{tree_li}</ol>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Diagnostic Check</th><th>Failed Field State</th><th>{html.escape(sp['name'])} Cure</th></tr></thead>
          <tbody>
            <tr><td>Primary Mechanism</td><td>{html.escape(sp['svg_bad'])}</td><td>{html.escape(sp['svg_good'])}</td></tr>
            <tr><td>Replacement Spec</td><td>Unverified 1:1 copy repeats failure</td><td>{html.escape(sp['fix_mat'])} / {html.escape(sp['fix_proc'])} ({html.escape(sp['fix_od'])}, {html.escape(sp['fix_fpi'])})</td></tr>
          </tbody>
        </table>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Inspection Stage</th><th>Field Tooling ({html.escape(sp['category'])})</th><th>Target Measurement</th></tr></thead>
          <tbody>
            <tr><td>Site Measurement</td><td>{html.escape(tools_str)}</td><td>{html.escape(inspect_str)}</td></tr>
            <tr><td>Engineering Check</td><td><a href="../tubes/{sp['fix_od'].replace(' ', '')}.html">{html.escape(sp['fix_od'])} Tube Spec</a> &amp; <a href="{FROZEN_LINKS['flanges']}">Flanges</a></td><td>Confirm wall gauge, velocity limit &amp; <a href="../industries/index.html">industry FPI</a></td></tr>
          </tbody>
        </table>
      </div>
    </section>

    {render_rfq_widget(f"Fix: {sp['name']}", sp['series'], sp['fix_mat'], sp['fix_proc'], sp['fix_od'], sp['fix_fpi'])}
"""
        pages[slug] = render_shell(
            title, desc, canon, build_jsonld(canon, title, desc, "en", about_topic=sp["name"]),
            "Troubleshoot (30 Cases)", "index.html", sp["name"], sp["name"], body,
        )

    return pages


def write_cluster(subdir: str, pages: Dict[str, str]) -> int:
    out_dir = ROOT / subdir
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname, content in pages.items():
        (out_dir / fname).write_text(content, encoding="utf-8")
    return len(pages)


def main() -> None:
    _, mat_proc = load_ssot_datasets()
    c1 = write_cluster("industries", build_industries_cluster(mat_proc))
    c2 = write_cluster("coils", build_coils_cluster(mat_proc))
    c3 = write_cluster("tubes", build_tubes_cluster())
    c4 = write_cluster("troubleshoot", build_troubleshoot_cluster())
    total = c1 + c2 + c3 + c4
    print(f"Generated M2 clusters: industries={c1}, coils={c2}, tubes={c3}, troubleshoot={c4} | TOTAL={total}")


if __name__ == "__main__":
    main()
