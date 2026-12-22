#!/usr/bin/env python3
"""
Build the machine-readable semantic layer for MAZELU Heat Exchange Open Thermal Engineering Hub:
  - sitemap-index.xml + 6 sharded child sitemaps:
      1. sitemap-core-and-flanges.xml
      2. sitemap-i18n.xml
      3. sitemap-industries-coils.xml
      4. sitemap-tubes-troubleshoot.xml
      5. sitemap-assets.xml
      6. sitemap-companion-repos.xml
  - sitemap.xml (clean canonical baseline + hub index URLs)
  - robots.txt
  - knowledge-graph.jsonld (200+ @graph entity nodes)
  - openapi.json (OpenAPI 3.1.0)
  - llms.txt & llms-full.txt
  - feed.xml (Atom 1.0, >= 10 entries)

Zero VETO, zero bare MAZELU, zero dead local paths, zero template placeholders.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOWNLOADS_DIR = ROOT / "downloads"

BASE_URL = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
TODAY = "2026-12-22"
ATOM_UPDATED = "2026-12-22T08:00:00Z"

BRAND_EN = "MAZELU Heat Exchange"
BRAND_ZH = "玛泽路换热"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"

DN_SIZES = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]
STD_SLUGS = {
    "HG/T 20592-2009": "hgt20592",
    "EN 1092-1": "en1092-1",
    "ANSI/ASME B16.5": "ansi-b16-5",
    "JIS B2220": "jis-b2220",
    "GOST 33259-2015": "gost-33259",
}

BASELINE_ROOT_HTML = [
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
BASELINE_FLANGE_HTML = ["flanges/index.html"] + [f"flanges/dn{n}.html" for n in DN_SIZES]
BASELINE_GUIDE_HTML = [
    "guides/index.html",
    "guides/ru-gost-33259-nd-steel-flue-gas-preheater.html",
    "guides/eu-en1092-ped-sep-replacement-coils.html",
    "guides/coastal-316l-split-coil-ahu-retrofit.html",
    "guides/north-america-inch-fpi-laundry-steam-coils.html",
    "guides/sea-industrial-park-hvac-dryer-coils.html",
    "guides/industrial-coil-metallurgy-and-failure-forensics.html",
]
ALL_BASELINE_HTML = BASELINE_ROOT_HTML + BASELINE_FLANGE_HTML + BASELINE_GUIDE_HTML

COMPANION_REPO_URLS = [
    f"{BASE_URL}/thermal-engineering-mcp/",
    f"{BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/",
    f"{BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/overseas-coil-rfq-builder.html",
    f"{BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/parametric-coil-catalog.html",
    f"{BASE_URL}/dn100-five-standard-flange-gauge/",
    f"{BASE_URL}/ThermalEquip-Bench/",
    f"{BASE_URL}/five-standard-flange-dxf-converter/",
    f"{BASE_URL}/nd-steel-acid-dew-point-calculator/",
    f"{BASE_URL}/custom-ahu-coil-field-survey-kit/",
    f"{BASE_URL}/finned-tube-weight-quote-auditor/",
]

FUNCTIONAL_COIL_SLUGS = [
    "steam.html",
    "chilled-water.html",
    "booster.html",
    "freeze-block.html",
    "condensing.html",
    "sectional-half-coils.html",
    "u-tube-bundles.html",
]


def _rel_to_url(rel: str) -> str:
    if rel == "index.html":
        return f"{BASE_URL}/"
    return f"{BASE_URL}/{rel}"


def _extract_title(html_path: Path) -> str:
    raw = html_path.read_text(encoding="utf-8")
    m = re.search(r"<title>(.*?)</title>", raw, re.I | re.S)
    if not m:
        return html_path.stem
    title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip())
    # Ensure no bare MAZELU leaks from legacy titles
    title = re.sub(r"\bMAZELU\b(?!\s+Heat\s+Exchange)", BRAND_EN, title)
    return title


def _extract_h1(html_path: Path) -> str:
    raw = html_path.read_text(encoding="utf-8")
    m = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.I | re.S)
    if not m:
        return _extract_title(html_path)
    inner = re.sub(r"<[^>]+>", " ", m.group(1))
    text = html.unescape(re.sub(r"\s+", " ", inner).strip())
    text = re.sub(r"\bMAZELU\b(?!\s+Heat\s+Exchange)", BRAND_EN, text)
    return text


def _build_urlset_xml(entries: list[tuple[str, str, str]]) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, priority in entries:
        lines.append(
            f"  <url><loc>{xml_escape(loc)}</loc><lastmod>{lastmod}</lastmod><priority>{priority}</priority></url>"
        )
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def build_sitemaps() -> dict[str, int]:
    counts: dict[str, int] = {}

    # 1. sitemap-core-and-flanges.xml (31 baseline + 61 /flanges/standards/ + /downloads/index.html = 93)
    core_entries: list[tuple[str, str, str]] = []
    for rel in ALL_BASELINE_HTML:
        assert (ROOT / rel).is_file(), f"Missing baseline file: {rel}"
        prio = "1.0" if rel == "index.html" else ("0.9" if rel.startswith("guides/") or rel in BASELINE_ROOT_HTML else "0.85")
        core_entries.append((_rel_to_url(rel), TODAY, prio))

    std_pages = sorted((ROOT / "flanges" / "standards").glob("*.html"), key=lambda p: (p.name != "index.html", p.name))
    for p in std_pages:
        rel = p.relative_to(ROOT).as_posix()
        core_entries.append((_rel_to_url(rel), TODAY, "0.85" if p.name == "index.html" else "0.8"))

    dl_idx = DOWNLOADS_DIR / "index.html"
    assert dl_idx.is_file(), "Missing downloads/index.html"
    core_entries.append((f"{BASE_URL}/downloads/index.html", TODAY, "0.9"))
    (ROOT / "sitemap-core-and-flanges.xml").write_text(_build_urlset_xml(core_entries), encoding="utf-8")
    counts["sitemap-core-and-flanges.xml"] = len(core_entries)

    # 2. sitemap-i18n.xml (97 /i18n/ URLs + 30 /solutions/ multilingual URLs = 127)
    i18n_files = sorted((ROOT / "i18n").rglob("*.html"), key=lambda p: (p.relative_to(ROOT).as_posix() != "i18n/index.html", p.relative_to(ROOT).as_posix()))
    solutions_files = sorted((ROOT / "solutions").rglob("*.html")) if (ROOT / "solutions").is_dir() else []
    i18n_entries = [(_rel_to_url(p.relative_to(ROOT).as_posix()), TODAY, "0.85" if p.name == "index.html" else "0.8") for p in i18n_files]
    i18n_entries.extend([(_rel_to_url(p.relative_to(ROOT).as_posix()), TODAY, "0.85") for p in solutions_files])
    (ROOT / "sitemap-i18n.xml").write_text(_build_urlset_xml(i18n_entries), encoding="utf-8")
    counts["sitemap-i18n.xml"] = len(i18n_entries)

    # 3. sitemap-industries-coils.xml (25 /industries/ + 38 /coils/ = 63)
    ind_files = sorted((ROOT / "industries").glob("*.html"), key=lambda p: (p.name != "index.html", p.name))
    coil_files = sorted((ROOT / "coils").glob("*.html"), key=lambda p: (p.name != "index.html", p.name))
    ind_coil_entries = [
        (_rel_to_url(p.relative_to(ROOT).as_posix()), TODAY, "0.85" if p.name == "index.html" else "0.8")
        for p in (ind_files + coil_files)
    ]
    (ROOT / "sitemap-industries-coils.xml").write_text(_build_urlset_xml(ind_coil_entries), encoding="utf-8")
    counts["sitemap-industries-coils.xml"] = len(ind_coil_entries)

    # 4. sitemap-tubes-troubleshoot.xml (14 /tubes/ + 31 /troubleshoot/ = 45)
    tube_files = sorted((ROOT / "tubes").glob("*.html"), key=lambda p: (p.name != "index.html", p.name))
    ts_files = sorted((ROOT / "troubleshoot").glob("*.html"), key=lambda p: (p.name != "index.html", p.name))
    tube_ts_entries = [
        (_rel_to_url(p.relative_to(ROOT).as_posix()), TODAY, "0.85" if p.name == "index.html" else "0.8")
        for p in (tube_files + ts_files)
    ]
    (ROOT / "sitemap-tubes-troubleshoot.xml").write_text(_build_urlset_xml(tube_ts_entries), encoding="utf-8")
    counts["sitemap-tubes-troubleshoot.xml"] = len(tube_ts_entries)

    # 5. sitemap-assets.xml (72 DXF + 63 STL + 63 SCAD + 2 XLSX + 3 PDF + 4 datasets + 5 semantic/discovery files = 212)
    asset_files: list[Path] = []
    asset_files.extend(sorted((DOWNLOADS_DIR / "dxf").glob("*.dxf")))
    asset_files.extend(sorted((DOWNLOADS_DIR / "cad3d").glob("*.stl")))
    asset_files.extend(sorted((DOWNLOADS_DIR / "cad3d").glob("*.scad")))
    asset_files.extend(sorted((DOWNLOADS_DIR / "xlsx").glob("*.xlsx")))
    asset_files.extend(sorted((DOWNLOADS_DIR / "pdf").glob("*.pdf")))
    r3_pack_dir = DOWNLOADS_DIR / "r3-open-pack"
    if r3_pack_dir.is_dir():
        asset_files.extend(sorted(p for p in r3_pack_dir.rglob("*") if p.is_file()))
    for wk_name in ("agent.json", "agent-card.json", "mcp.json", "search"):
        wk_path = ROOT / ".well-known" / wk_name
        if wk_path.is_file():
            asset_files.append(wk_path)
    asset_files.extend([
        DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.csv",
        DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json",
        DATA_DIR / "finned_tube_6_processes_and_5_materials.json",
        DATA_DIR / "datapackage.json",
        ROOT / "knowledge-graph.jsonld",
        ROOT / "openapi.json",
        ROOT / "llms.txt",
        ROOT / "llms-full.txt",
        ROOT / "feed.xml",
    ])
    asset_entries = [(_rel_to_url(p.relative_to(ROOT).as_posix()), TODAY, "0.75") for p in asset_files]
    (ROOT / "sitemap-assets.xml").write_text(_build_urlset_xml(asset_entries), encoding="utf-8")
    counts["sitemap-assets.xml"] = len(asset_entries)

    # 6. sitemap-companion-repos.xml (companion repos incl. thermal-engineering-mcp + 4 new repos)
    comp_entries = [(u, TODAY, "0.85") for u in COMPANION_REPO_URLS]
    (ROOT / "sitemap-companion-repos.xml").write_text(_build_urlset_xml(comp_entries), encoding="utf-8")
    counts["sitemap-companion-repos.xml"] = len(comp_entries)

    # 7. sitemap-index.xml (<sitemapindex>)
    child_names = [
        "sitemap-core-and-flanges.xml",
        "sitemap-i18n.xml",
        "sitemap-industries-coils.xml",
        "sitemap-tubes-troubleshoot.xml",
        "sitemap-assets.xml",
        "sitemap-companion-repos.xml",
    ]
    idx_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for cname in child_names:
        idx_lines.append(f"  <sitemap><loc>{BASE_URL}/{cname}</loc><lastmod>{TODAY}</lastmod></sitemap>")
    idx_lines.append("</sitemapindex>")
    (ROOT / "sitemap-index.xml").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")

    # 8. sitemap.xml (keep clean, valid, zero dead links, includes baseline 31 + hub indexes + semantic endpoints + companion roots)
    main_entries: list[tuple[str, str, str]] = []
    for rel in ALL_BASELINE_HTML:
        prio = "1.0" if rel == "index.html" else ("0.9" if rel in BASELINE_ROOT_HTML or rel.startswith("guides/") else "0.85")
        main_entries.append((_rel_to_url(rel), TODAY, prio))
    for hub_rel in (
        "i18n/index.html",
        "industries/index.html",
        "coils/index.html",
        "tubes/index.html",
        "troubleshoot/index.html",
        "flanges/standards/index.html",
        "downloads/index.html",
        "knowledge-graph.jsonld",
        "openapi.json",
        "llms.txt",
        "llms-full.txt",
        "feed.xml",
        "data/global_flange_dimensions_dn25_dn300_5std.csv",
        "data/global_flange_dimensions_dn25_dn300_5std.json",
        "data/finned_tube_6_processes_and_5_materials.json",
        "data/datapackage.json",
    ):
        main_entries.append((_rel_to_url(hub_rel), TODAY, "0.85"))
    for comp_url in COMPANION_REPO_URLS:
        main_entries.append((comp_url, TODAY, "0.8"))
    (ROOT / "sitemap.xml").write_text(_build_urlset_xml(main_entries), encoding="utf-8")
    counts["sitemap.xml"] = len(main_entries)

    return counts


def build_robots_txt() -> None:
    content = "\n".join([
        "Content-Signal: search=yes, ai-input=yes, ai-train=yes",
        "",
        "User-agent: *",
        "Allow: /",
        "Disallow: /publishing_kit/",
        "",
        "User-agent: GPTBot",
        "Allow: /",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: ChatGPT-User",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: ClaudeBot",
        "Allow: /",
        "",
        "User-agent: Google-Extended",
        "Allow: /",
        "",
        "User-agent: Bingbot",
        "Allow: /",
        "",
        "User-agent: Baiduspider",
        "Allow: /",
        "",
        "User-agent: YandexBot",
        "Allow: /",
        "",
        f"Sitemap: {BASE_URL}/sitemap-index.xml",
        f"Sitemap: {BASE_URL}/thermal-engineering-mcp/sitemap.xml",
        f"Sitemap: {BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/sitemap.xml",
        "",
    ])
    (ROOT / "robots.txt").write_text(content, encoding="utf-8")


def build_knowledge_graph() -> int:
    flange_rows: list[dict[str, Any]] = json.loads(
        (DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8")
    )
    graph: list[dict[str, Any]] = [
        {
            "@type": "Brand",
            "@id": f"{OFFICIAL_SITE}/#brand",
            "name": BRAND_EN,
            "alternateName": BRAND_ZH,
            "url": f"{OFFICIAL_SITE}/",
            "description": (
                "Industrial finned-tube coil, air preheater, and spiral-plate heat exchanger manufacturing brand "
                "operating out of Wuxi Hudai Workshop (Open Supply Hub ID: CN2026350XWG1S6) for atmospheric and "
                "micro-positive-pressure (< 0.1 MPa) industrial duties."
            ),
            "sameAs": [
                f"{OFFICIAL_SITE}/en/",
                f"{OFFICIAL_SITE}/ru/",
                f"{BASE_URL}/",
                "https://github.com/ltt2003m-hash",
                "https://opensupplyhub.org/facilities/CN2026350XWG1S6",
                "https://doi.org/10.5281/zenodo.25298546",
            ],
        },
        {
            "@type": "Organization",
            "@id": f"{OFFICIAL_SITE}/#organization-kunshan",
            "name": "昆山玛泽路机械科技有限公司",
            "alternateName": "Kunshan Mazelu Machinery Technology Co., Ltd.",
            "identifier": {"@type": "PropertyValue", "propertyID": "USCC", "value": "91320583MA1MKWGX7C"},
            "foundingDate": "2016-05-16",
            "url": f"{OFFICIAL_SITE}/",
            "email": EMAIL,
            "telephone": PHONE,
            "brand": {"@id": f"{OFFICIAL_SITE}/#brand"},
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "2F, Building 4, No. 8 Huaxun Road, Huaqiao Town",
                "addressLocality": "Kunshan",
                "addressRegion": "Jiangsu",
                "postalCode": "215332",
                "addressCountry": "CN",
            },
            "location": {"@id": f"{OFFICIAL_SITE}/#workshop-hudai"},
            "description": (
                "Domestic China contracting legal entity (independent legal entity under common control; "
                "atmospheric < 0.1 MPa heat-exchanger inquiries only; holds no active ISO, ASME, PED, SGS, or TÜV certification)."
            ),
        },
        {
            "@type": "Organization",
            "@id": f"{OFFICIAL_SITE}/#organization-wuxi",
            "name": "无锡玛泽路换热科技有限公司",
            "alternateName": "Wuxi Mazelu Heat Exchange Technology Co., Ltd.",
            "identifier": {"@type": "PropertyValue", "propertyID": "USCC", "value": "91320211MAE9BLQ11B"},
            "foundingDate": "2025-01-07",
            "url": f"{OFFICIAL_SITE}/en/",
            "email": EMAIL,
            "telephone": PHONE,
            "brand": {"@id": f"{OFFICIAL_SITE}/#brand"},
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "Room 43-1-221, Huajing Xincun, Binhu District",
                "addressLocality": "Wuxi",
                "addressRegion": "Jiangsu",
                "addressCountry": "CN",
            },
            "location": {"@id": f"{OFFICIAL_SITE}/#workshop-hudai"},
            "description": (
                "Export contracting legal entity (independent legal entity under common control; "
                "atmospheric and micro-positive-pressure < 0.1 MPa inquiries only; EU scope limited to PED 2014/68/EU Art. 4(3) SEP without CE marking)."
            ),
        },
        {
            "@type": "Place",
            "@id": f"{OFFICIAL_SITE}/#workshop-hudai",
            "name": "MAZELU Heat Exchange Wuxi Hudai Workshop",
            "identifier": {"@type": "PropertyValue", "propertyID": "Open Supply Hub ID", "value": "CN2026350XWG1S6"},
            "url": f"{OFFICIAL_SITE}/en/factory.html",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "No. 18 Dingxiang East Road, Hudai Town, Binhu District",
                "addressLocality": "Wuxi",
                "addressRegion": "Jiangsu",
                "addressCountry": "CN",
            },
        },
        {
            "@type": "WebSite",
            "@id": f"{BASE_URL}/#website",
            "url": f"{BASE_URL}/",
            "name": f"{BRAND_EN} — Open Thermal Engineering Hub",
            "description": (
                "298-page open-access industrial heat exchanger engineering hub covering 8 languages, 24 industrial verticals, "
                "60 single-standard flange CAD pages, 72 R12 DXF files, 63 watertight STL + SCAD models, live-formula Excel suites, "
                "and 30 failure-forensics guides maintained by MAZELU Heat Exchange."
            ),
            "inLanguage": ["en", "ru", "es", "de", "fr", "ja", "vi", "zh-Hans"],
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        },
        {
            "@type": "Dataset",
            "@id": f"{BASE_URL}/#dataset-flanges",
            "name": "DN25-DN300 (1\"-12\") Five-Standard Industrial Flange Dimensions Dataset",
            "description": "60 verified dimensional records across 12 nominal sizes (DN25 to DN300) comparing HG/T 20592-2009 PN16, EN 1092-1 PN16, ANSI/ASME B16.5 Class 150, JIS B2220 10K, and GOST 33259-2015 PN16 Row 1.",
            "url": f"{BASE_URL}/dn25-dn300-five-standard-flange-chart.html",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "dateModified": TODAY,
            "creator": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "distribution": [
                {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE_URL}/data/global_flange_dimensions_dn25_dn300_5std.csv"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/global_flange_dimensions_dn25_dn300_5std.json"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/datapackage.json"},
            ],
        },
        {
            "@type": "Dataset",
            "@id": f"{BASE_URL}/#dataset-materials-processes",
            "name": "Finned-Tube Six Processes and Five Whitelisted Materials Dataset",
            "description": "Verified specifications for 5 industrial heat-exchanger materials (Copper TP2, 304, 316L, 20# Carbon Steel, 09CrCuSb ND Steel per GB/T 41999) and 6 fin-bonding processes.",
            "url": f"{BASE_URL}/finned-tube-6-processes-comparison.html",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "dateModified": TODAY,
            "creator": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "distribution": [
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/finned_tube_6_processes_and_5_materials.json"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/datapackage.json"},
            ],
        },
        {
            "@type": "Dataset",
            "@id": f"{BASE_URL}/#dataset-cad-downloads",
            "name": "MAZELU Heat Exchange Zero-Login CAD (DXF/STL/SCAD), Excel & PDF Engineering Assets",
            "description": "203 engineering download files (72 R12 DXF, 63 watertight 3D STL, 63 OpenSCAD, 2 live-formula Excel workbooks, 3 printable workshop PDF wall charts) ready for AutoCAD/FreeCAD/SolidWorks and GrabCAD/TraceParts/3D ContentCentral.",
            "url": f"{BASE_URL}/downloads/index.html",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "dateModified": TODAY,
            "creator": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "distribution": [
                {"@type": "DataDownload", "encodingFormat": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "contentUrl": f"{BASE_URL}/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx"},
                {"@type": "DataDownload", "encodingFormat": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "contentUrl": f"{BASE_URL}/downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx"},
                {"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": f"{BASE_URL}/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf"},
                {"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": f"{BASE_URL}/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf"},
                {"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": f"{BASE_URL}/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf"},
            ],
        },
    ]

    # SoftwareApplications (Web Calculators + Companion Repos + thermal-engineering-mcp + 4 New Repos)
    software_entries = [
        ("dn25-dn300-five-standard-flange-chart.html#app", "Global DN25-DN300 Five-Standard Flange Caliper Matcher — MAZELU Heat Exchange", f"{BASE_URL}/dn25-dn300-five-standard-flange-chart.html", "EngineeringApplication", "Web Browser"),
        ("heat-exchanger-quote-weight-audit.html#app", "Non-Standard Finned-Tube Coil Quote Auditor & Theoretical Weight Calculator — MAZELU Heat Exchange", f"{BASE_URL}/heat-exchanger-quote-weight-audit.html", "EngineeringApplication", "Web Browser"),
        ("flue-gas-acid-dew-point-nd-steel-calculator.html#app", "Verhoff-Banchero Acid Dew-Point & Steam Thermal Calculator (GB/T 41999) — MAZELU Heat Exchange", f"{BASE_URL}/flue-gas-acid-dew-point-nd-steel-calculator.html", "EngineeringApplication", "Web Browser"),
        ("thermal-engineering-mcp/#app", "Thermal Engineering MCP Server & Web Portal — MAZELU Heat Exchange", f"{BASE_URL}/thermal-engineering-mcp/", "DeveloperApplication", "Python / MCP / Web Browser"),
        ("five-standard-flange-dxf-converter/#app", "Five-Standard Flange Caliper Matcher & R12 DXF Converter — MAZELU Heat Exchange", f"{BASE_URL}/five-standard-flange-dxf-converter/", "EngineeringApplication", "Python / Web Browser"),
        ("nd-steel-acid-dew-point-calculator/#app", "09CrCuSb ND Steel & Verhoff-Banchero Acid Dew-Point Calculator (GB/T 41999) — MAZELU Heat Exchange", f"{BASE_URL}/nd-steel-acid-dew-point-calculator/", "EngineeringApplication", "Python / Web Browser"),
        ("custom-ahu-coil-field-survey-kit/#app", "Custom AHU Coil No-Drawing 5-Step Field Survey Kit (MOQ 1) — MAZELU Heat Exchange", f"{BASE_URL}/custom-ahu-coil-field-survey-kit/", "EngineeringApplication", "Python / Web Browser"),
        ("finned-tube-weight-quote-auditor/#app", "Finned-Tube Bare-Core Metal Weight Quote Auditor — MAZELU Heat Exchange", f"{BASE_URL}/finned-tube-weight-quote-auditor/", "EngineeringApplication", "Python / Web Browser"),
        ("industrial-heat-exchanger-flange-and-survey-kit/#app", "Industrial Heat Exchanger Flange & Survey Kit — MAZELU Heat Exchange", f"{BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/", "EngineeringApplication", "Web Browser / OpenSCAD"),
        ("dn100-five-standard-flange-gauge/#app", "3D-Printable DN100 Five-Standard Flange Caliper Gauge — MAZELU Heat Exchange", f"{BASE_URL}/dn100-five-standard-flange-gauge/", "EngineeringApplication", "OpenSCAD / 3D Print"),
        ("ThermalEquip-Bench/#app", "ThermalEquip-Bench 500-Item Industrial Thermal Evaluation Suite — MAZELU Heat Exchange", f"{BASE_URL}/ThermalEquip-Bench/", "EngineeringApplication", "Python / JSONL"),
    ]
    for sid, sname, surl, scat, sos in software_entries:
        graph.append({
            "@type": "SoftwareApplication",
            "@id": f"{BASE_URL}/{sid}",
            "name": sname,
            "applicationCategory": scat,
            "operatingSystem": sos,
            "url": surl,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 12 Flange Caliper Matchers + 12 Flange Blueprints
    for dn in DN_SIZES:
        page_url = f"{BASE_URL}/flanges/dn{dn}.html"
        graph.append({
            "@type": "SoftwareApplication",
            "@id": f"{page_url}#matcher",
            "name": f"DN{dn} Five-Standard Heat Exchanger Flange Caliper Matcher — {BRAND_EN}",
            "applicationCategory": "EngineeringApplication",
            "operatingSystem": "Web Browser",
            "url": page_url,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })
        graph.append({
            "@type": "TechArticle",
            "@id": page_url,
            "headline": _extract_title(ROOT / "flanges" / f"dn{dn}.html"),
            "inLanguage": "en",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": page_url,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 60 Single Flange x Standard CAD Pages
    for row in flange_rows:
        dn_mm = int(row["dn_mm"])
        std = str(row["standard"])
        slug = STD_SLUGS[std]
        purl = f"{BASE_URL}/flanges/standards/dn{dn_mm}-{slug}.html"
        graph.append({
            "@type": "TechArticle",
            "@id": purl,
            "headline": (
                f"DN{dn_mm} {std} Heat Exchanger Flange (OD {row['od_mm']} mm, PCD {row['pcd_mm']} mm, "
                f"{row['bolt_count']}x{row['bolt_hole_mm']} mm) — {BRAND_EN}"
            ),
            "inLanguage": "en",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": purl,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 24 Industrial Verticals (/industries/*.html excl index)
    for fp in sorted((ROOT / "industries").glob("*.html")):
        if fp.name == "index.html":
            continue
        purl = f"{BASE_URL}/industries/{fp.name}"
        graph.append({
            "@type": "TechArticle",
            "@id": purl,
            "headline": _extract_title(fp),
            "inLanguage": "en",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": purl,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 30 Troubleshoot Forensics Pages (/troubleshoot/*.html excl index)
    for fp in sorted((ROOT / "troubleshoot").glob("*.html")):
        if fp.name == "index.html":
            continue
        purl = f"{BASE_URL}/troubleshoot/{fp.name}"
        graph.append({
            "@type": "TechArticle",
            "@id": purl,
            "headline": _extract_title(fp),
            "inLanguage": "en",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": purl,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 13 Tube Diameter & Hydraulic Pages (/tubes/*.html excl index)
    for fp in sorted((ROOT / "tubes").glob("*.html")):
        if fp.name == "index.html":
            continue
        purl = f"{BASE_URL}/tubes/{fp.name}"
        graph.append({
            "@type": "TechArticle",
            "@id": purl,
            "headline": _extract_title(fp),
            "inLanguage": "en",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": purl,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 7 Functional Coils (/coils/{slug})
    for slug in FUNCTIONAL_COIL_SLUGS:
        fp = ROOT / "coils" / slug
        if not fp.is_file():
            continue
        purl = f"{BASE_URL}/coils/{slug}"
        graph.append({
            "@type": "TechArticle",
            "@id": purl,
            "headline": _extract_title(fp),
            "inLanguage": "en",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": purl,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 13 Root & Regional Guide TechArticles
    root_guides = [
        ("ahu-chilled-water-coil-replacement-guide.html", "en", "organization-wuxi"),
        ("industrial-dryer-steam-coil-anti-clog-guide.html", "en", "organization-wuxi"),
        ("air-cooler-tube-bundle-retrofit-guide.html", "en", "organization-wuxi"),
        ("finned-tube-6-processes-comparison.html", "en", "organization-wuxi"),
        ("factory-audit-and-non-statutory-scope.html", "en", "organization-wuxi"),
        ("spiral-plate-and-shell-tube-selection.html", "en", "organization-wuxi"),
        ("zh-industrial-coil-engineering-hub.html", "zh-Hans", "organization-kunshan"),
        ("guides/ru-gost-33259-nd-steel-flue-gas-preheater.html", "ru", "organization-wuxi"),
        ("guides/eu-en1092-ped-sep-replacement-coils.html", "en", "organization-wuxi"),
        ("guides/coastal-316l-split-coil-ahu-retrofit.html", "en", "organization-wuxi"),
        ("guides/north-america-inch-fpi-laundry-steam-coils.html", "en", "organization-wuxi"),
        ("guides/sea-industrial-park-hvac-dryer-coils.html", "en", "organization-wuxi"),
        ("guides/industrial-coil-metallurgy-and-failure-forensics.html", "en", "organization-wuxi"),
    ]
    for rel, lang, org_id in root_guides:
        purl = f"{BASE_URL}/{rel}"
        graph.append({
            "@type": "TechArticle",
            "@id": purl,
            "headline": _extract_title(ROOT / rel),
            "inLanguage": lang,
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntityOfPage": purl,
            "author": {"@id": f"{OFFICIAL_SITE}/#{org_id}"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#{org_id}"},
        })

    # 9 CollectionPage Hubs
    for rel in (
        "flanges/index.html",
        "flanges/standards/index.html",
        "guides/index.html",
        "downloads/index.html",
        "i18n/index.html",
        "industries/index.html",
        "coils/index.html",
        "tubes/index.html",
        "troubleshoot/index.html",
    ):
        purl = f"{BASE_URL}/{rel}"
        graph.append({
            "@type": "CollectionPage",
            "@id": purl,
            "name": _extract_title(ROOT / rel),
            "url": purl,
            "dateModified": TODAY,
            "isPartOf": {"@id": f"{BASE_URL}/#website"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
        })

    # 8 Standalone DataDownload Entities (XLSX, PDF, Bundle STL)
    downloads_meta = [
        ("downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", f"{BRAND_EN} Engineering Suite Workbook (EN .xlsx)"),
        ("downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", f"{BRAND_EN} Engineering Suite Workbook (ZH .xlsx)"),
        ("downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "application/pdf", f"{BRAND_EN} DN25-DN300 Five-Standard Flange Wall Chart (A3 PDF)"),
        ("downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "application/pdf", f"{BRAND_EN} AHU No-Drawing 5-Step Survey Form (A4 PDF)"),
        ("downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "application/pdf", f"{BRAND_EN} 5 Materials x 6 Fin Processes Wall Chart (A3 PDF)"),
        ("downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "model/stl", f"{BRAND_EN} 9.52 mm AHU Finned-Tube Bundle 3D STL"),
        ("downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl", "model/stl", f"{BRAND_EN} 15.88 mm Steam Finned-Tube Bundle 3D STL"),
        ("downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl", "model/stl", f"{BRAND_EN} 25 mm 09CrCuSb ND Steel Flue-Gas Bundle 3D STL"),
    ]
    for rel, mime, name in downloads_meta:
        curl = f"{BASE_URL}/{rel}"
        graph.append({
            "@type": "DataDownload",
            "@id": curl,
            "name": name,
            "encodingFormat": mime,
            "contentUrl": curl,
            "license": "https://creativecommons.org/licenses/by/4.0/",
        })

    # R3 Open Pack Dataset (42 DXF + 42 STL + 3,000-row Thermal Physics Dataset + ThermalEquip-Bench Leaderboard)
    if (DOWNLOADS_DIR / "r3-open-pack" / "cad" / "cad_catalog.json").is_file():
        graph.append({
            "@type": "Dataset",
            "@id": f"{BASE_URL}/#dataset-r3-open-pack",
            "name": "MAZELU Heat Exchange R3 Open Pack: 42 Parametric CAD (DXF/STL), 3,000-Row Thermal Dataset & ThermalEquip-Bench",
            "description": (
                "42 parametric AHU/Split/ND-steel/flange CAD pairs (R12 DXF + watertight STL), "
                "3,000-row IAPWS-IF97 & Verhoff-Banchero thermal physics dataset, and ThermalEquip-Bench v1.0 leaderboard."
            ),
            "url": f"{BASE_URL}/downloads/index.html#r3-open-pack",
            "isBasedOn": f"{OFFICIAL_SITE}/",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "dateModified": TODAY,
            "creator": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            "distribution": [
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/downloads/r3-open-pack/cad/cad_catalog.json"},
                {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE_URL}/downloads/r3-open-pack/cad/cad_catalog.csv"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/downloads/r3-open-pack/dataset/datapackage.json"},
                {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE_URL}/downloads/r3-open-pack/dataset/thermal_physics_dataset_3000.csv"},
                {"@type": "DataDownload", "encodingFormat": "application/x-ndjson", "contentUrl": f"{BASE_URL}/downloads/r3-open-pack/dataset/thermal_physics_dataset_3000.jsonl"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/downloads/r3-open-pack/bench/leaderboard.json"},
            ],
        })

    # R2 30 Multilingual Solutions TechArticles (/solutions/<lang>/<slug>.html)
    if (ROOT / "solutions").is_dir():
        for fp in sorted((ROOT / "solutions").rglob("*.html")):
            rel = fp.relative_to(ROOT).as_posix()
            parts = rel.split("/")
            lang_dir = parts[1] if len(parts) >= 3 else "en"
            in_lang = "zh-Hans" if lang_dir == "zh" else lang_dir
            purl = f"{BASE_URL}/{rel}"
            graph.append({
                "@type": "TechArticle",
                "@id": purl,
                "headline": _extract_title(fp),
                "inLanguage": in_lang,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "mainEntityOfPage": purl,
                "author": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
                "publisher": {"@id": f"{OFFICIAL_SITE}/#organization-wuxi"},
            })

    kg = {"@context": "https://schema.org", "@graph": graph}
    (ROOT / "knowledge-graph.jsonld").write_text(
        json.dumps(kg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return len(graph)


def build_openapi_json() -> None:
    existing = json.loads((ROOT / "openapi.json").read_text(encoding="utf-8"))
    existing["info"]["version"] = "2026.12.22-R3"
    existing["info"]["summary"] = (
        "Static CC-BY-4.0 engineering datasets, 203 zero-login CAD/Excel/PDF downloads, Atom feed, "
        "and deterministic browser-side thermal/flange/RFQ calculation schemas maintained by MAZELU Heat Exchange."
    )
    paths = existing.setdefault("paths", {})
    paths["/feed.xml"] = {
        "get": {
            "operationId": "getAtomEngineeringFeed",
            "summary": "Get Atom 1.0 engineering feed",
            "description": "Returns the Atom 1.0 XML syndication feed indexing the 298-page hub, CAD/Excel/PDF assets, and companion repositories.",
            "responses": {
                "200": {
                    "description": "Atom 1.0 XML document",
                    "content": {"application/atom+xml": {"schema": {"type": "string"}}},
                }
            },
        }
    }
    paths["/sitemap-index.xml"] = {
        "get": {
            "operationId": "getSitemapIndex",
            "summary": "Get sharded XML sitemap index (6 child sitemaps)",
            "responses": {"200": {"description": "XML Sitemap Index", "content": {"application/xml": {"schema": {"type": "string"}}}}},
        }
    }
    paths["/llms.txt"] = {
        "get": {
            "operationId": "getLlmsIndex",
            "summary": "Get concise AI discovery index (llms.txt)",
            "responses": {"200": {"description": "Markdown text index", "content": {"text/plain": {"schema": {"type": "string"}}}}},
        }
    }
    paths["/llms-full.txt"] = {
        "get": {
            "operationId": "getLlmsFullReference",
            "summary": "Get full engineering specification facts (llms-full.txt)",
            "responses": {"200": {"description": "Full Markdown engineering reference", "content": {"text/plain": {"schema": {"type": "string"}}}}},
        }
    }
    paths["/downloads/index.html"] = {
        "get": {
            "operationId": "getDownloadsRepositoryIndex",
            "summary": "Get zero-login CAD, Excel, and PDF downloads index",
            "responses": {"200": {"description": "HTML download directory", "content": {"text/html": {"schema": {"type": "string"}}}}},
        }
    }
    paths["/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx"] = {
        "get": {
            "operationId": "downloadEngineeringWorkbookEn",
            "summary": "Download English live-formula Excel engineering suite (5 sheets)",
            "responses": {"200": {"description": "XLSX workbook", "content": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {"schema": {"type": "string", "format": "binary"}}}}},
        }
    }
    paths["/downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx"] = {
        "get": {
            "operationId": "downloadEngineeringWorkbookZh",
            "summary": "Download Chinese live-formula Excel engineering suite (5 sheets)",
            "responses": {"200": {"description": "XLSX workbook", "content": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {"schema": {"type": "string", "format": "binary"}}}}},
        }
    }
    paths["/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf"] = {
        "get": {
            "operationId": "downloadFlangeWallChartA3Pdf",
            "summary": "Download DN25-DN300 five-standard flange workshop wall chart (A3 PDF)",
            "responses": {"200": {"description": "PDF wall chart", "content": {"application/pdf": {"schema": {"type": "string", "format": "binary"}}}}},
        }
    }
    paths["/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf"] = {
        "get": {
            "operationId": "downloadAhuSurveyFormA4Pdf",
            "summary": "Download AHU no-drawing 5-step field survey form (A4 PDF)",
            "responses": {"200": {"description": "PDF survey form", "content": {"application/pdf": {"schema": {"type": "string", "format": "binary"}}}}},
        }
    }
    paths["/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf"] = {
        "get": {
            "operationId": "downloadMaterialsProcessesChartA3Pdf",
            "summary": "Download 5 materials x 6 fin processes selection wall chart (A3 PDF)",
            "responses": {"200": {"description": "PDF wall chart", "content": {"application/pdf": {"schema": {"type": "string", "format": "binary"}}}}},
        }
    }
    paths["/downloads/dxf/{file_name}"] = {
        "get": {
            "operationId": "downloadFlangeDxfR12",
            "summary": "Download ASCII AutoCAD R12 (AC1009) 2D flange DXF",
            "parameters": [{"name": "file_name", "in": "path", "required": True, "schema": {"type": "string", "example": "dn100-gost-33259.dxf"}}],
            "responses": {"200": {"description": "ASCII R12 DXF drawing", "content": {"application/dxf": {"schema": {"type": "string"}}}}},
        }
    }
    paths["/downloads/cad3d/{file_name}"] = {
        "get": {
            "operationId": "downloadCad3dModel",
            "summary": "Download watertight ASCII 3D STL or parametric OpenSCAD model",
            "parameters": [{"name": "file_name", "in": "path", "required": True, "schema": {"type": "string", "example": "dn100-gost-33259.stl"}}],
            "responses": {"200": {"description": "ASCII STL or OpenSCAD source", "content": {"text/plain": {"schema": {"type": "string"}}}}},
        }
    }
    paths["/downloads/r3-open-pack/cad/cad_catalog.json"] = {
        "get": {
            "operationId": "getR3CadCatalog",
            "summary": "Get R3 Open Pack 42-asset parametric CAD catalog JSON",
            "responses": {"200": {"description": "CAD catalog JSON", "content": {"application/json": {"schema": {"type": "object"}}}}},
        }
    }
    paths["/downloads/r3-open-pack/dataset/datapackage.json"] = {
        "get": {
            "operationId": "getR3DatasetPackage",
            "summary": "Get R3 Open Pack 3,000-row thermal physics dataset descriptor",
            "responses": {"200": {"description": "Frictionless DataPackage JSON", "content": {"application/json": {"schema": {"type": "object"}}}}},
        }
    }
    paths["/downloads/r3-open-pack/bench/leaderboard.json"] = {
        "get": {
            "operationId": "getR3BenchLeaderboard",
            "summary": "Get ThermalEquip-Bench v1.0 evaluation leaderboard JSON",
            "responses": {"200": {"description": "Benchmark leaderboard JSON", "content": {"application/json": {"schema": {"type": "object"}}}}},
        }
    }
    paths["/.well-known/agent.json"] = {
        "get": {
            "operationId": "getA2AAgentCard",
            "summary": "Get Google A2A Agent Card discovery metadata",
            "responses": {"200": {"description": "A2A Agent Card JSON", "content": {"application/json": {"schema": {"type": "object"}}}}},
        }
    }
    paths["/.well-known/mcp.json"] = {
        "get": {
            "operationId": "getMcpDiscovery",
            "summary": "Get MCP server discovery descriptor",
            "responses": {"200": {"description": "MCP discovery JSON", "content": {"application/json": {"schema": {"type": "object"}}}}},
        }
    }

    schemas = existing.setdefault("components", {}).setdefault("schemas", {})
    schemas["RfqSpecInput"] = {
        "type": "object",
        "x-execution-mode": "client-side-browser",
        "x-tool-url": f"{BASE_URL}/downloads/index.html#rfq-generator",
        "description": "Deterministic browser-side 30-second RFQ spec summary generator for custom replacement heat-exchanger coils (MOQ 1, atmospheric < 0.1 MPa scope).",
        "required": ["series", "flange_spec", "casing_dims_mm", "material", "fin_process", "handing_and_qty"],
        "properties": {
            "series": {"type": "string", "enum": ["SAC", "SRH", "ACC", "FGC", "SPHE"]},
            "flange_spec": {"type": "string", "example": "DN100 | GOST 33259-2015 PN16 Row 1"},
            "casing_dims_mm": {"type": "string", "example": "900 x 1650 x 220 x 1550"},
            "material": {"type": "string", "enum": ["TP2 Copper", "304 Stainless", "316L Stainless", "20# Carbon Steel", "09CrCuSb ND Steel (GB/T 41999)"]},
            "fin_process": {"type": "string", "enum": ["Tension-Wound", "Plate Collar", "G-Embedded", "Bimetallic Extruded", "HF Helical Welded", "Brazed"]},
            "handing_and_qty": {"type": "string", "example": "LH | Qty 1"},
        },
    }

    (ROOT / "openapi.json").write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_llms_files() -> None:
    llms_txt = f"""# {BRAND_EN} — Open Thermal Engineering Hub (Root AI Index)

> Official 6-Language Brand Portal: {OFFICIAL_SITE}/ (EN: {OFFICIAL_SITE}/en/ | RU: {OFFICIAL_SITE}/ru/)
> Export Entity: Wuxi Mazelu Heat Exchange Technology Co., Ltd. (USCC 91320211MAE9BLQ11B, founded 2025-01-07)
> Domestic Entity: Kunshan Mazelu Machinery Technology Co., Ltd. (USCC 91320583MA1MKWGX7C, founded 2016-05-16)
> Workshop: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (Open Supply Hub ID: CN2026350XWG1S6)
> Direct Engineering Contact: {EMAIL} | Tel/WhatsApp: {PHONE} ({WA_URL})

## Scope & Compliance
- Atmospheric and micro-positive-pressure (< 0.1 MPa) heat-exchanger inquiries only; EU scope limited to PED 2014/68/EU Art. 4(3) SEP without CE marking.
- Neither entity holds active ISO, ASME, PED, SGS, or TÜV factory certification. Individual test records and material reports are available per project specification and do not establish certification.
- Public national standards reference for 09CrCuSb (ND Steel): GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 (50% H2SO4 at 70°C immersion evaluation method).
- Full Machine-Readable Engineering Reference: {BASE_URL}/llms-full.txt
- Atom 1.0 Feed: {BASE_URL}/feed.xml
- Sharded Sitemap Index (6 child sitemaps covering 328 HTML pages + 300+ engineering assets): {BASE_URL}/sitemap-index.xml
- Agent & MCP Discovery Endpoints: {BASE_URL}/.well-known/agent.json | {BASE_URL}/.well-known/mcp.json | {BASE_URL}/.well-known/search

## 8-Language Global Matrix (/i18n/ — 97 Pages) & R2 Solutions (/solutions/ — 30 Pages)
- [8-Language Engineering Hub Index]({BASE_URL}/i18n/index.html) — Symmetric bidirectional hreflang across `en`, `ru`, `es`, `de`, `fr`, `ja`, `vi`, `zh-Hans` (`x-default` -> `en`), 12 localized technical pages per language.
- [R2 6-Language Industrial Retrofit Solutions (/solutions/)]({BASE_URL}/solutions/en/laundry-dryer-anti-clog-coil.html) — 30 engineering solution pages across `en`, `ru`, `de`, `es`, `vi`, `zh` covering laundry dryer 6-8 FPI coils, DN100 GOST vs EN flange adapters, 09CrCuSb ND steel cold-end drawers, coastal 316L split coils, and `< 0.1 MPa` atmospheric boundaries.

## Industrial Verticals, Coils, Tubes & Forensics (108 Pages)
- [24 Industrial Verticals (/industries/)]({BASE_URL}/industries/index.html) — Textile stenters, commercial laundries, pharma cleanrooms, coastal petrochemical air coolers, kilns, data centers, cold-chain blast freezers.
- [38 Functional Coils, Material×Process & Non-OEM Dimensional Surveys (/coils/)]({BASE_URL}/coils/index.html) — 7 functional coils, 18 Mat×Proc matrices, 12 Independent Aftermarket / Non-OEM Field-Survey Dimensional References.
- [14 Standard Tube Diameters & Hydraulics (/tubes/)]({BASE_URL}/tubes/index.html) — 9.52 mm, 12.7 mm, 15.88 mm, 19.05 mm, 25 mm, 32 mm, 38 mm OD + wall gauges (.035"/.049"/.065"), circuiting, velocity limits.
- [31 Forensic Troubleshooting Cases (/troubleshoot/)]({BASE_URL}/troubleshoot/index.html) — Condensate corrosion, SCC, air-side/tube-side plugging, waterhammer, GOST -5 mm OD trap, LH/RH handing, acid dew-point perforation.

## Flange CAD Blueprints & Zero-Login Downloads (203 Engineering Assets)
- [Zero-Login Downloads Hub (/downloads/)]({BASE_URL}/downloads/index.html) — 72 R12 DXF (`AC1009`), 63 watertight 2-manifold 3D STL + 63 OpenSCAD models, 2 live-formula `.xlsx` suites (EN/ZH), 3 printable workshop PDF wall charts, 4 open datasets (AutoCAD / FreeCAD / SolidWorks & GrabCAD / TraceParts / 3D ContentCentral ready).
- [DN25–DN300 Five-Standard Overlay Blueprints (/flanges/)]({BASE_URL}/flanges/index.html)
- [60 Single Flange×Standard CAD Pages (/flanges/standards/)]({BASE_URL}/flanges/standards/index.html)
- [Regional & Metallurgical Authority Guides (/guides/)]({BASE_URL}/guides/index.html)

## Interactive Calculators & Open Datasets
- [Global DN25-DN300 Five-Standard Flange Caliper Matcher]({BASE_URL}/dn25-dn300-five-standard-flange-chart.html)
- [Non-Standard Coil Quote Auditor & Metal Weight Calculator]({BASE_URL}/heat-exchanger-quote-weight-audit.html)
- [Verhoff-Banchero Sulfuric-Acid Dew-Point & Steam Thermal Calculator]({BASE_URL}/flue-gas-acid-dew-point-nd-steel-calculator.html)
- [中文工程数据与工具总枢纽]({BASE_URL}/zh-industrial-coil-engineering-hub.html)
- [DN25-DN300 Flanges CSV]({BASE_URL}/data/global_flange_dimensions_dn25_dn300_5std.csv) | [JSON]({BASE_URL}/data/global_flange_dimensions_dn25_dn300_5std.json) | [Materials×Processes JSON]({BASE_URL}/data/finned_tube_6_processes_and_5_materials.json) | [datapackage.json]({BASE_URL}/data/datapackage.json)

## Companion Open-Source Repositories & MCP Server
- [Thermal Engineering MCP Server (thermal-engineering-mcp)]({BASE_URL}/thermal-engineering-mcp/)
- [Five-Standard Flange DXF Converter]({BASE_URL}/five-standard-flange-dxf-converter/)
- [ND Steel Acid Dew-Point Calculator]({BASE_URL}/nd-steel-acid-dew-point-calculator/)
- [Custom AHU Coil Field Survey Kit]({BASE_URL}/custom-ahu-coil-field-survey-kit/)
- [Finned-Tube Weight Quote Auditor]({BASE_URL}/finned-tube-weight-quote-auditor/)
- [Industrial Heat Exchanger Flange & Survey Kit]({BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/)
- [3D-Printable DN100 Flange Gauge]({BASE_URL}/dn100-five-standard-flange-gauge/)
- [ThermalEquip-Bench (500-Item Eval)]({BASE_URL}/ThermalEquip-Bench/)

## Machine-Readable Semantic Layer
- [Schema.org JSON-LD Knowledge Graph (200+ Nodes)]({BASE_URL}/knowledge-graph.jsonld)
- [OpenAPI 3.1.0 Specification]({BASE_URL}/openapi.json)
- [Atom 1.0 Syndication Feed]({BASE_URL}/feed.xml)
"""

    existing_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    # Preserve the verified flange measurement table & materials/guides sections, then update/append R3 sections cleanly
    marker = "## Flange measurement reference"
    tail = existing_full[existing_full.index(marker):] if marker in existing_full else ""
    r3_addendum = f"""
## 298-Page Hub Clusters & Zero-Login Digital Asset Factory (R3 Expansion)
- **8-Language Matrix (/i18n/)**: 97 HTML pages (`i18n/index.html` + 12 pages × 8 languages: `en`, `ru`, `es`, `de`, `fr`, `ja`, `vi`, `zh`) with symmetric bidirectional `hreflang` (`x-default` -> `en`) and localized 30-Sec RFQ generators.
- **24 Industrial Verticals (/industries/)**: 25 HTML pages covering textile stenters, commercial laundries, pharma cleanrooms, coastal petrochemical air coolers, paper mill hood recovery, paint ovens, food freeze-drying, electroplating exhaust, timber kilns, tobacco barns, data centers, mining/steel, marine engine rooms, PV/lithium dry rooms, cement/ceramics kilns, rubber/plastics, greenhouses, cold-chain blast freezers, solvent condensers, grain tower dryers, and power-plant auxiliary lube/air coolers (`< 0.1 MPa`).
- **38 Functional Coils, Material×Process & Non-OEM Surveys (/coils/)**: 7 functional coil architectures + 18 valid material×process pages + 12 Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference pages.
- **14 Standard Tube Diameters & Hydraulics (/tubes/)**: 9.52 mm, 12.7 mm, 15.88 mm, 19.05 mm, 25 mm, 32 mm, 38 mm OD + wall gauges (`.035"`, `.049"`, `.065"`), fin-root contact thermal resistance, circuiting, velocity erosion limits.
- **31 Failure Forensics Pages (/troubleshoot/)**: Condensate corrosion (`corrosive-agents-in-condensate.html`), SCC (`stress-corrosion-cracking.html`), air-side plugging (`air-side-plugging.html`), tube-side plugging (`tube-side-plugging.html`), waterhammer, ND steel acid dew-point perforation (`GB/T 41999`, `50% H2SO4 at 70°C`), GOST -5 mm OD trap, DN65 4-vs-8 bolt trap, DN150 1.3 mm PCD binding, DN250/300 PN10-vs-PN16 trap.
- **61 Single Flange×Standard CAD Pages (/flanges/standards/)**: Dedicated inline SVG, exact OD/PCD/bolt/wrench/gasket specs, and direct `.dxf`, `.stl`, `.scad` downloads for all 60 DN25–DN300 × 5-standard combinations.
- **Zero-Login Downloads Hub (/downloads/index.html)**:
  - 72 pure-Python ASCII AutoCAD R12 (`AC1009`) DXF files (`downloads/dxf/`)
  - 63 watertight closed 2-manifold 3D ASCII `.stl` + 63 OpenSCAD `.scad` files (`downloads/cad3d/`)
  - 2 live-formula Excel `.xlsx` workbooks (`downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx`, `mazelu-hx-engineering-suite-zh.xlsx`)
  - 3 printable workshop PDF wall charts (`downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf`, `mazelu-ahu-no-drawing-5step-survey-form-a4.pdf`, `mazelu-5materials-6processes-selection-wall-chart-a3.pdf`)
- **Companion Open-Source Repositories & MCP**:
  - `{BASE_URL}/thermal-engineering-mcp/` (`sitemap.xml` indexed in `robots.txt`)
  - `{BASE_URL}/five-standard-flange-dxf-converter/`
  - `{BASE_URL}/nd-steel-acid-dew-point-calculator/`
  - `{BASE_URL}/custom-ahu-coil-field-survey-kit/`
  - `{BASE_URL}/finned-tube-weight-quote-auditor/`
  - `{BASE_URL}/industrial-heat-exchanger-flange-and-survey-kit/`
  - `{BASE_URL}/dn100-five-standard-flange-gauge/`
  - `{BASE_URL}/ThermalEquip-Bench/`
- **Machine-Readable Endpoints**: `sitemap-index.xml`, `feed.xml` (Atom 1.0), `knowledge-graph.jsonld` (230+ `@graph` nodes), `openapi.json` (3.1.0), `.well-known/agent.json`, `.well-known/mcp.json`, `.well-known/search`.
- **R2 Multilingual Solutions (/solutions/)**: 30 localized technical solution pages (`en`, `ru`, `de`, `es`, `vi`, `zh` × 5 core industrial retrofit topics) registered in `sitemap-i18n.xml`.
- **R3 Open Pack (/downloads/r3-open-pack/)**:
  - `cad/cad_catalog.json` & `.csv`: 42 parametric AHU, Split-Coil, ND-Steel Drawer, and DN25–DN300 flange R12 DXF + watertight STL files.
  - `dataset/datapackage.json`: 3,000-row IAPWS-IF97 & Verhoff-Banchero thermal physics dataset (`thermal_physics_dataset_3000.csv`/`.jsonl`).
  - `bench/leaderboard.json`: Immutable 500-item ThermalEquip-Bench v1.0 evaluation baseline (`SHA-256: 16ea200a2729905b25b55f8a3f48c1917dd421dc097c44247556d79e6a9364fa`).
"""
    llms_full_txt = llms_txt + "\n" + tail.strip() + "\n" + r3_addendum.strip() + "\n"

    (ROOT / "llms.txt").write_text(llms_txt.strip() + "\n", encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(llms_full_txt, encoding="utf-8")


def build_feed_xml() -> int:
    entries = [
        (
            "urn:mazelu-hx:feed:hub-298",
            "MAZELU Heat Exchange 298-Page Open Thermal Engineering Hub (R3 Release)",
            f"{BASE_URL}/",
            "Open-access 298-page industrial heat exchanger engineering matrix covering 8 languages, 24 industrial verticals, 60 single-standard flange CAD pages, 30 failure-forensics guides, and zero-login CAD/Excel/PDF downloads.",
        ),
        (
            "urn:mazelu-hx:feed:downloads-hub",
            "Zero-Login CAD (72 DXF R12, 63 Watertight STL + 63 SCAD), Excel & PDF Workshop Assets",
            f"{BASE_URL}/downloads/index.html",
            "Direct download repository formatted for AutoCAD, FreeCAD, SolidWorks, GrabCAD, TraceParts, and 3D ContentCentral (Wuxi Hudai Workshop CN2026350XWG1S6).",
        ),
        (
            "urn:mazelu-hx:feed:i18n-matrix",
            "8-Language Global Heat Exchanger Engineering Matrix (EN, RU, ES, DE, FR, JA, VI, ZH)",
            f"{BASE_URL}/i18n/index.html",
            "97 localized pages with symmetric bidirectional hreflang and native-language 30-second RFQ generators.",
        ),
        (
            "urn:mazelu-hx:feed:flanges-standards",
            "60 Single Flange x Standard CAD Pages (DN25-DN300 x HG/T, EN 1092-1, ANSI B16.5, JIS 10K, GOST 33259)",
            f"{BASE_URL}/flanges/standards/index.html",
            "Dedicated engineering tables, inline SVG drawings, and direct DXF/STL/SCAD files for every flange standard and nominal bore.",
        ),
        (
            "urn:mazelu-hx:feed:xlsx-en",
            "Live-Formula Excel Engineering Suite (English .xlsx): Quote Weight Auditor & Verhoff-Banchero ND Steel",
            f"{BASE_URL}/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx",
            "5-worksheet classic Excel workbook with non-CSE INDEX/MATCH 60-flange lookup, Verhoff-Banchero acid dew point, and AHU 5-step survey.",
        ),
        (
            "urn:mazelu-hx:feed:pdf-flange-wall-chart",
            "Printable A3 Workshop Wall Chart: DN25-DN300 Five-Standard Flange Reference PDF",
            f"{BASE_URL}/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf",
            "Workshop reference chart detailing GOST -5 mm OD traps, DN65 4-vs-8 bolt patterns, DN150 1.3 mm PCD mismatch, and fastener/gasket specs.",
        ),
        (
            "urn:mazelu-hx:feed:pdf-ahu-survey",
            "Printable A4 AHU No-Drawing 5-Step Field Survey Form PDF (MOQ 1)",
            f"{BASE_URL}/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf",
            "A x B x C x D + H/I/J/K datum survey form with LH/RH handing schematic and 9.52/12.7/15.88 mm coil selection grid.",
        ),
        (
            "urn:mazelu-hx:feed:pdf-materials-processes",
            "Printable A3 5 Whitelisted Materials x 6 Fin-Bonding Processes Wall Chart (GB/T 41999)",
            f"{BASE_URL}/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf",
            "Metallurgical and fin-attachment guide citing GB/T 41999, GB 150.2-2011, NB/T 47019, and SH/T 3096 for 09CrCuSb ND steel.",
        ),
        (
            "urn:mazelu-hx:feed:industries-24",
            "24 Industrial Heat Exchanger Vertical Specifications (/industries/)",
            f"{BASE_URL}/industries/index.html",
            "Application-specific fin spacing, tube wall, and metallurgy specifications from textile stenters to data-center dry coolers and sulfur flue-gas preheaters.",
        ),
        (
            "urn:mazelu-hx:feed:coils-38",
            "38 Functional Coils, Material x Process Combinations & Non-OEM Dimensional Surveys (/coils/)",
            f"{BASE_URL}/coils/index.html",
            "Includes 12 Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference pages for commercial dryers and modular AHU casings.",
        ),
        (
            "urn:mazelu-hx:feed:tubes-14",
            "14 Standard Tube Diameters (9.52-38 mm) & Coil Hydraulic Specifications (/tubes/)",
            f"{BASE_URL}/tubes/index.html",
            "Tube wall gauges (.035/.049/.065 in), circuiting hydraulics, fin-root contact thermal resistance, and copper erosion velocity ceilings.",
        ),
        (
            "urn:mazelu-hx:feed:troubleshoot-31",
            "30 Heat Exchanger Failure Forensics & Troubleshooting Cases (/troubleshoot/)",
            f"{BASE_URL}/troubleshoot/index.html",
            "Root-cause engineering analysis covering condensate corrosion, SCC, air-side/tube-side plugging, waterhammer, and flange mismatches.",
        ),
        (
            "urn:mazelu-hx:feed:thermal-mcp",
            "Thermal Engineering MCP Server & Web Portal (thermal-engineering-mcp)",
            f"{BASE_URL}/thermal-engineering-mcp/",
            "Model Context Protocol tools for deterministic five-standard flange matching, coil bare-core weight auditing, and Verhoff-Banchero acid dew-point calculation.",
        ),
        (
            "urn:mazelu-hx:feed:repo-dxf-converter",
            "New Open-Source Repo: Five-Standard Flange Caliper Matcher & R12 DXF Converter",
            f"{BASE_URL}/five-standard-flange-dxf-converter/",
            "Python CLI and zero-login browser converter generating strict AC1009 R12 DXF drawings across 60 DN25-DN300 flange specs.",
        ),
        (
            "urn:mazelu-hx:feed:repo-nd-steel",
            "New Open-Source Repo: 09CrCuSb ND Steel & Verhoff-Banchero Acid Dew-Point Calculator (GB/T 41999)",
            f"{BASE_URL}/nd-steel-acid-dew-point-calculator/",
            "Atmospheric (< 0.1 MPa) flue-gas acid dew-point calculator referencing GB/T 41999 and 50% H2SO4 at 70 deg C evaluation context.",
        ),
        (
            "urn:mazelu-hx:feed:repo-survey-kit",
            "New Open-Source Repo: Custom AHU Coil Field Survey Kit (MOQ 1)",
            f"{BASE_URL}/custom-ahu-coil-field-survey-kit/",
            "A x B x C x D + H/I/J/K no-drawing survey validator and browser RFQ builder for 9.52/12.7/15.88 mm replacement coils.",
        ),
        (
            "urn:mazelu-hx:feed:repo-weight-auditor",
            "New Open-Source Repo: Finned-Tube Bare-Core Metal Weight Quote Auditor",
            f"{BASE_URL}/finned-tube-weight-quote-auditor/",
            "Physics-based bare-core metal weight and surface area auditor across all 5 whitelisted materials (zero pricing formulas).",
        ),
        (
            "urn:mazelu-hx:feed:r2-solutions-30",
            "R2 6-Language Industrial Heat Exchanger Solution Guides (30 Pages: EN, RU, DE, ES, VI, ZH)",
            f"{BASE_URL}/solutions/en/laundry-dryer-anti-clog-coil.html",
            "Deep technical solution pages covering 6-8 FPI dryer coils, DN100 GOST vs EN flange adapters, 09CrCuSb ND steel drawers, coastal 316L split coils, and <0.1 MPa boundaries.",
        ),
        (
            "urn:mazelu-hx:feed:r3-open-pack",
            "R3 Open Pack: 42 Parametric CAD (DXF/STL), 3,000-Row Thermal Dataset & ThermalEquip-Bench Leaderboard",
            f"{BASE_URL}/downloads/index.html#r3-open-pack",
            "Zero-login release of 42 parametric coil/flange DXF+STL models, 3,000-row IAPWS-IF97 & Verhoff-Banchero dataset, and ThermalEquip-Bench v1.0 leaderboard.",
        ),
    ]

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        f"  <title>{xml_escape(BRAND_EN)} — Open Thermal Engineering Hub Feed</title>",
        f"  <subtitle>Open-access industrial heat exchanger engineering references, CAD/Excel/PDF downloads, and companion repositories ({EMAIL} | {PHONE}).</subtitle>",
        f'  <link href="{BASE_URL}/feed.xml" rel="self" type="application/atom+xml"/>',
        f'  <link href="{BASE_URL}/" rel="alternate" type="text/html"/>',
        f"  <id>{BASE_URL}/feed.xml</id>",
        f"  <updated>{ATOM_UPDATED}</updated>",
        f"  <author><name>{xml_escape(BRAND_EN)}</name><email>{EMAIL}</email><uri>{OFFICIAL_SITE}/en/</uri></author>",
    ]
    for eid, title, link, summary in entries:
        xml_lines.extend([
            "  <entry>",
            f"    <title>{xml_escape(title)}</title>",
            f'    <link href="{xml_escape(link)}" rel="alternate"/>',
            f"    <id>{xml_escape(eid)}</id>",
            f"    <updated>{ATOM_UPDATED}</updated>",
            f"    <summary>{xml_escape(summary)}</summary>",
            "  </entry>",
        ])
    xml_lines.append("</feed>")
    (ROOT / "feed.xml").write_text("\n".join(xml_lines) + "\n", encoding="utf-8")
    return len(entries)


def main() -> int:
    sm_counts = build_sitemaps()
    build_robots_txt()
    kg_nodes = build_knowledge_graph()
    build_openapi_json()
    build_llms_files()
    feed_entries = build_feed_xml()

    print("Semantic layer built cleanly:")
    for name, cnt in sm_counts.items():
        print(f"  {name}: {cnt} URLs")
    print(f"  knowledge-graph.jsonld: {kg_nodes} @graph nodes")
    print(f"  feed.xml: {feed_entries} Atom 1.0 entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
