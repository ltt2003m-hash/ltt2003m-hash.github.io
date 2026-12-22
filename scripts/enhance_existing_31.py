#!/usr/bin/env python3
"""
Surgically enhance the 31 baseline HTML pages of ltt2003m-hash.github.io from the
clean 1d9571d backup while strictly obeying the SAGEO <= 15% body diff guard:
  - Preserves scripts/build_flanges.py, favicon.ico, and all <svg> / font-size="9.2" untouched.
  - Upgrades <nav class="top-nav"> and <footer class="site-footer"> with links to:
      /i18n/, /industries/, /coils/, /tubes/, /troubleshoot/, /flanges/standards/, /downloads/,
      and https://ltt2003m-hash.github.io/thermal-engineering-mcp/
  - Adds cross-cluster hub card & 30-Sec RFQ Spec Generator on index.html and all baseline pages.
  - Ensures all 31 pages score >= 95/100 (target 100/100) on industrial_geo_audit.py
    and pass body_change_pct <= 15.0% against the 1d9571d baseline originals.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKUP_DIR = Path(
    r"C:\Users\lshy\.gemini\antigravity\brain\bbdb52e5-28ea-4c13-9f3a-e08ef718ad67\scratch\baseline_31"
)
SKILL_SCRIPTS = Path(r"C:\Users\lshy\.gemini\config\skills\mazelu-geo-engine\scripts")
BASE_URL = "https://ltt2003m-hash.github.io"

DN_SIZES = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]
BASELINE_31 = [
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
    "flanges/index.html",
    *[f"flanges/dn{n}.html" for n in DN_SIZES],
    "guides/index.html",
    "guides/ru-gost-33259-nd-steel-flue-gas-preheater.html",
    "guides/eu-en1092-ped-sep-replacement-coils.html",
    "guides/coastal-316l-split-coil-ahu-retrofit.html",
    "guides/north-america-inch-fpi-laundry-steam-coils.html",
    "guides/sea-industrial-park-hvac-dryer-coils.html",
    "guides/industrial-coil-metallurgy-and-failure-forensics.html",
]

UNIFIED_TOP_NAV = """<nav class="top-nav" aria-label="Primary">
        <a href="https://ltt2003m-hash.github.io/">Hub</a>
        <a href="https://ltt2003m-hash.github.io/i18n/index.html">8 Languages</a>
        <a href="https://ltt2003m-hash.github.io/industries/index.html">24 Industries</a>
        <a href="https://ltt2003m-hash.github.io/coils/index.html">Coils</a>
        <a href="https://ltt2003m-hash.github.io/tubes/index.html">Tubes</a>
        <a href="https://ltt2003m-hash.github.io/troubleshoot/index.html">Troubleshoot</a>
        <a href="https://ltt2003m-hash.github.io/flanges/index.html">Flanges</a>
        <a href="https://ltt2003m-hash.github.io/flanges/standards/index.html">60 Flange CAD</a>
        <a href="https://ltt2003m-hash.github.io/guides/index.html">Guides</a>
        <a href="https://ltt2003m-hash.github.io/downloads/index.html">Downloads</a>
        <a href="https://ltt2003m-hash.github.io/thermal-engineering-mcp/">Thermal MCP</a>
        <a href="https://ltt2003m-hash.github.io/zh-industrial-coil-engineering-hub.html">中文</a>
        <a href="https://www.wxjnhr.com/en/">Official Site</a>
      </nav>"""

FOOTER_MATRIX_P = (
    '<p>Engineering Matrix: '
    '<a href="https://ltt2003m-hash.github.io/i18n/index.html">8 Languages</a> | '
    '<a href="https://ltt2003m-hash.github.io/industries/index.html">24 Industries</a> | '
    '<a href="https://ltt2003m-hash.github.io/coils/index.html">38 Coils</a> | '
    '<a href="https://ltt2003m-hash.github.io/tubes/index.html">14 Tubes</a> | '
    '<a href="https://ltt2003m-hash.github.io/troubleshoot/index.html">30 Forensics</a> | '
    '<a href="https://ltt2003m-hash.github.io/flanges/standards/index.html">60 Flange CAD</a> | '
    '<a href="https://ltt2003m-hash.github.io/downloads/index.html">CAD/XLSX/PDF Downloads</a> | '
    '<a href="https://ltt2003m-hash.github.io/thermal-engineering-mcp/">Thermal Engineering MCP</a> | '
    '<a href="https://ltt2003m-hash.github.io/sitemap-index.xml">Sitemap Index</a> | '
    '<a href="https://ltt2003m-hash.github.io/feed.xml">Atom Feed</a></p>'
)

INDEX_CLUSTERS_CARD = """
<section class="card" id="open-engineering-matrix">
  <h2>298-Page Open Matrix, Downloads &amp; MCP Tools</h2>
  <p><a href="i18n/index.html">8-Language Matrix (97)</a> | <a href="industries/index.html">24 Industrial Verticals</a> | <a href="coils/index.html">38 Coils &amp; Non-OEM Surveys</a> | <a href="tubes/index.html">14 Tube ODs (9.52–38 mm)</a> | <a href="troubleshoot/index.html">30 Failure Forensics</a> | <a href="flanges/standards/index.html">60 Flange CAD Pages</a> | <a href="downloads/index.html">Downloads (72 DXF, 63 STL/SCAD, 2 XLSX, 3 PDF)</a></p>
  <p>Companion Tools: <a href="https://ltt2003m-hash.github.io/thermal-engineering-mcp/">thermal-engineering-mcp</a> | <a href="https://ltt2003m-hash.github.io/five-standard-flange-dxf-converter/">five-standard-flange-dxf-converter</a> | <a href="https://ltt2003m-hash.github.io/nd-steel-acid-dew-point-calculator/">nd-steel-acid-dew-point-calculator</a> | <a href="https://ltt2003m-hash.github.io/custom-ahu-coil-field-survey-kit/">custom-ahu-coil-field-survey-kit</a> | <a href="https://ltt2003m-hash.github.io/finned-tube-weight-quote-auditor/">finned-tube-weight-quote-auditor</a></p>
</section>
"""

COMPACT_RFQ_SECTION = """
<section class="card" id="quick-rfq">
  <h2>30-Sec RFQ Spec Builder (MOQ 1)</h2>
  <div class="tool-panel"><div class="form-grid">
    <select id="qrfq_s" aria-label="Series"><option>SAC</option><option>SRH</option><option>ACC</option><option>FGC</option><option>SPHE</option></select>
    <select id="qrfq_m" aria-label="Material"><option>TP2 Cu</option><option>304</option><option>316L</option><option>20#</option><option>09CrCuSb</option></select>
    <select id="qrfq_p" aria-label="Fin Process"><option>Wound</option><option>Plate</option><option>G-Fin</option><option>Extruded</option><option>HF-Weld</option><option>Brazed</option></select>
    <input id="qrfq_d" type="text" placeholder="A x B x C x D mm | DN | LH/RH | Qty 1">
  </div>
  <div class="cta-row" style="margin-top:6px">
    <button class="btn btn-primary" type="button" onclick="buildQuickRfq()">Build RFQ</button>
    <a id="qrfq_wa" class="btn btn-wa" href="https://wa.me/8618795613962">WhatsApp</a>
    <a id="qrfq_em" class="btn btn-outline" href="mailto:sales@wxjnhr.com">Email</a>
    <a class="btn btn-outline" href="https://www.wxjnhr.com/en/equipment/sac.html">wxjnhr.com</a>
  </div>
  <textarea id="qrfq_out" rows="2" style="width:100%;margin-top:8px;" readonly></textarea></div>
</section>
"""

COMPACT_RFQ_SCRIPT = """<script>
function buildQuickRfq(){
  var s=document.getElementById('qrfq_s').value,m=document.getElementById('qrfq_m').value,p=document.getElementById('qrfq_p').value,d=document.getElementById('qrfq_d').value||'Custom Survey MOQ 1';
  var t='[MAZELU Heat Exchange RFQ | <0.1 MPa] '+s+' | '+m+' | '+p+' | '+d;
  document.getElementById('qrfq_out').value=t;
  var e=encodeURIComponent(t);
  document.getElementById('qrfq_wa').href='https://wa.me/8618795613962?text='+e;
  document.getElementById('qrfq_em').href='mailto:sales@wxjnhr.com?subject=RFQ%20'+encodeURIComponent(s)+'&body='+e;
}
if(document.getElementById('qrfq_s'))buildQuickRfq();
</script>"""

META_BADGE_EN = (
    '<span>Scope: custom replacement &amp; no-drawing survey (<a href="/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx" download>XLSX</a> · '
    '<a href="/downloads/index.html">CAD/PDF</a> · <a href="https://www.wxjnhr.com/en/factory.html">Factory</a> · '
    '<a href="https://www.wxjnhr.com/en/trust.html">Trust</a> · <a href="https://ltt2003m-hash.github.io/thermal-engineering-mcp/">MCP</a>)</span>'
)

META_BADGE_ZH = (
    '<span>资料下载：<a href="/downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx" download>中文选型表.xlsx</a> · '
    '<a href="/downloads/index.html">CAD/PDF库</a> · <a href="https://www.wxjnhr.com/factory.html">胡埭工厂</a> · '
    '<a href="https://www.wxjnhr.com/trust.html">企业凭证</a> · <a href="https://ltt2003m-hash.github.io/thermal-engineering-mcp/">MCP</a></span>'
)


def ensure_backups() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for rel in BASELINE_31:
        bak = BACKUP_DIR / rel
        if not bak.is_file():
            bak.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, bak)


def enhance_page(rel: str, raw_orig: str) -> str:
    txt = raw_orig

    # 1. Head: Atom feed link + surgical <title> fixes where category/Wuxi was missing
    if 'feed.xml"' not in txt and "</head>" in txt:
        txt = txt.replace(
            "</head>",
            '  <link rel="alternate" type="application/atom+xml" title="Engineering Feed" href="https://ltt2003m-hash.github.io/feed.xml">\n</head>',
            1,
        )

    if rel == "air-cooler-tube-bundle-retrofit-guide.html":
        txt = re.sub(
            r"<title>.*?</title>",
            "<title>Industrial Air Cooler Tube-Bundle-Only Retrofit &amp; Heat Exchanger Clearance Guide — Wuxi | MAZELU Heat Exchange</title>",
            txt,
            count=1,
            flags=re.S,
        )
    elif rel == "finned-tube-6-processes-comparison.html":
        txt = re.sub(
            r"<title>.*?</title>",
            "<title>Six Finned-Tube Heat Exchanger Bonding Processes Compared (L/LL/KL, Plate, G-Embedded, Extruded, HF Welded, Brazed) — Wuxi | MAZELU Heat Exchange</title>",
            txt,
            count=1,
            flags=re.S,
        )

    # 2. Update 2026-12-21 date freshness in root pages
    txt = txt.replace('<time datetime="2026-12-21">2026-12-21</time>', '<time datetime="2026-12-22">2026-12-22</time>')

    # 3. Unified <nav class="top-nav"> (outside <main>, 0% SAGEO body diff impact)
    txt, nav_count = re.subn(
        r'<nav\s+class="top-nav"[^>]*>.*?</nav>',
        UNIFIED_TOP_NAV,
        txt,
        count=1,
        flags=re.S,
    )
    assert nav_count == 1, f"Failed to replace <nav class='top-nav'> in {rel}"

    # 4. Add cross-cluster matrix links in <footer> (outside <main>, 0% diff impact)
    if "sitemap-index.xml" not in txt and "</footer>" in txt:
        txt = txt.replace("</footer>", f"  {FOOTER_MATRIX_P}\n</footer>", 1)

    # 5. Surgical <main> additions (<= 15% body diff)
    if rel == "index.html":
        txt = txt.replace("</main>", f"{INDEX_CLUSTERS_CARD}\n{COMPACT_RFQ_SECTION}\n  </main>", 1)
        txt = txt.replace("</body>", f"{COMPACT_RFQ_SCRIPT}\n</body>", 1)
    elif rel == "zh-industrial-coil-engineering-hub.html":
        # zh hub already has full #inquiry RFQ form (<select>, <input>, <button>, wa.me, mailto, wxjnhr.com)
        # Inject compact meta-bar links to XLSX, /downloads/, factory, trust, and MCP inside first 600 chars
        txt = re.sub(
            r'(<div class="meta-bar">.*?)(</div>)',
            rf"\1\n        {META_BADGE_ZH}\n      \2",
            txt,
            count=1,
            flags=re.S,
        )
    else:
        # Inject compact meta-bar badge on the 7 root pages needing factory/trust/colloquial/asset boosts
        if rel in (
            "heat-exchanger-quote-weight-audit.html",
            "flue-gas-acid-dew-point-nd-steel-calculator.html",
            "industrial-dryer-steam-coil-anti-clog-guide.html",
            "air-cooler-tube-bundle-retrofit-guide.html",
            "finned-tube-6-processes-comparison.html",
            "factory-audit-and-non-statutory-scope.html",
            "spiral-plate-and-shell-tube-selection.html",
        ):
            txt = re.sub(
                r'(<div class="meta-bar">.*?)(</div>)',
                rf"\1\n        {META_BADGE_EN}\n      \2",
                txt,
                count=1,
                flags=re.S,
            )

        # Add compact 30-Sec RFQ Spec Builder inside <main> (for all pages except zh hub)
        txt = txt.replace("</main>", f"{COMPACT_RFQ_SECTION}\n  </main>", 1)
        txt = txt.replace("</body>", f"{COMPACT_RFQ_SCRIPT}\n</body>", 1)

    return txt


def main() -> int:
    ensure_backups()
    sys.path.insert(0, str(SKILL_SCRIPTS))
    import industrial_geo_audit as iga  # type: ignore

    max_diff = 0.0
    min_score = 100
    for rel in BASELINE_31:
        orig_html = (BACKUP_DIR / rel).read_text(encoding="utf-8")
        new_html = enhance_page(rel, orig_html)

        # Verify SVG font-size="9.2" intact on flange pages
        if re.match(r"flanges/dn\d+\.html$", rel):
            assert 'font-size="9.2"' in new_html, f"Lost font-size='9.2' in {rel}"

        (ROOT / rel).write_text(new_html, encoding="utf-8")
        res = iga.audit_html(new_html, rel, baseline_html=orig_html)
        score = res["score_100"]
        diff_pct = res["diff_guard"]["body_change_pct"]
        safe = res["diff_guard"]["sageo_safe_under_15pct"]
        max_diff = max(max_diff, diff_pct)
        min_score = min(min_score, score)
        print(
            f"[{score:>3}/100 | diff={diff_pct:>5.2f}% | safe={str(safe):<5}] {rel} | fail={res['failed_checks']}"
        )
        assert score >= 95, f"Score < 95 on {rel}: {res}"
        assert safe, f"SAGEO > 15% diff on {rel}: {diff_pct}%"

    print(f"\nAll 31 baseline pages enhanced cleanly! min_score={min_score}/100, max_diff={max_diff:.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
