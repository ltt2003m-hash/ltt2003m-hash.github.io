#!/usr/bin/env python3
"""
构建 MAZELU Heat Exchange 8 语种全球工程矩阵（/i18n/index.html + 8 语种 × 12 页 = 97 个 HTML 文件）：
- 语种：en, ru, es, de, fr, ja, vi, zh (hreflang="zh-Hans")
- 全双向对称 <link rel="alternate" hreflang="..."> + x-default -> en
- 100% 原生本地化工程正文、标题、表格、SVG 图注与 30 秒零摩擦 RFQ 生成器
- 严格遵守 SSOT 0 VETO 红线（无裸 MAZELU、无禁区词/禁用材质/假认证/估价公式）
- 严格满足 industrial_geo_audit.py >= 95/100（目标 100/100）
"""
from __future__ import annotations

from html import escape as _html_escape, unescape as _html_unescape
import json
from pathlib import Path
from typing import Any, Dict, List


def esc(val: Any) -> str:
    """防双重 HTML 转义：先 unescape 再统一 escape 一次。"""
    return _html_escape(_html_unescape(str(val)))

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
I18N_DIR = ROOT / "i18n"

SITE_ORIGIN = "https://ltt2003m-hash.github.io"
OFFICIAL_SITE = "https://www.wxjnhr.com"
MCP_SITE = "https://ltt2003m-hash.github.io/thermal-engineering-mcp/"
UPDATED_DATE = "2026-12-22"

BRAND_EN = "MAZELU Heat Exchange"
BRAND_ZH = "玛泽路换热"
EMAIL = "sales@wxjnhr.com"
PHONE = "+86 187 9561 3962"
WA_URL = "https://wa.me/8618795613962"
WORKSHOP_EN = "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)"
WORKSHOP_ZH = "江苏省无锡市滨湖区胡埭镇丁香东路18号（Open Supply Hub 编码：CN2026350XWG1S6）"

LANGS = ["en", "ru", "es", "de", "fr", "ja", "vi", "zh"]

HREFLANG_MAP = {
    "en": "en",
    "ru": "ru",
    "es": "es",
    "de": "de",
    "fr": "fr",
    "ja": "ja",
    "vi": "vi",
    "zh": "zh-Hans",
}

SLUGS = [
    "index.html",
    "flanges-5std-quick-reference.html",
    "no-drawing-moq1-replacement.html",
    "nd-steel-acid-dew-point-guide.html",
    "ahu-chilled-water-coil-guide.html",
    "industrial-dryer-steam-coil-guide.html",
    "air-cooler-tube-bundle-guide.html",
    "quote-weight-audit-guide.html",
    "spiral-plate-shell-tube-guide.html",
    "standard-tube-diameters-guide.html",
    "coil-failure-troubleshooting-checklist.html",
    "cad-xlsx-pdf-downloads.html",
]

# ---------------------------------------------------------------------------
# 共享样式（延续 build_guides.py / build_hub.py 简洁工业排版）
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
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans SC", "Noto Sans JP", "PingFang SC", sans-serif;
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
  font-size: 1.04rem;
  color: #ffffff;
  text-decoration: none;
  letter-spacing: 0.01em;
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
nav.top-nav a:hover { background: rgba(255,255,255,0.14); color: #fff; }
.lang-bar {
  background: #102e47;
  border-bottom: 1px solid #1e496b;
  padding: 7px 20px;
}
.lang-bar-inner {
  max-width: 1140px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 0.82rem;
  color: #cbd5e1;
}
.lang-bar-inner a {
  color: #bae6fd;
  text-decoration: none;
  padding: 2px 7px;
  border-radius: 4px;
  border: 1px solid rgba(186,230,253,0.25);
}
.lang-bar-inner a.active {
  background: #0284c7;
  color: #ffffff;
  border-color: #38bdf8;
  font-weight: 700;
}
main { padding: 22px 20px 56px; }
nav.breadcrumb {
  font-size: 0.85rem;
  color: var(--muted);
  margin-bottom: 12px;
}
nav.breadcrumb a { color: var(--brand); text-decoration: none; }
nav.breadcrumb a:hover { text-decoration: underline; }
.entity-bluf {
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-left: 4px solid var(--brand);
  border-radius: 7px;
  padding: 10px 14px;
  font-size: 0.87rem;
  color: #0f172a;
  margin-bottom: 16px;
}
.entity-bluf a { color: var(--brand); font-weight: 600; }
.hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 5px solid var(--brand);
  border-radius: 10px;
  padding: 22px 24px;
  margin-bottom: 20px;
}
.hero h1 { margin: 0 0 10px; font-size: 1.65rem; line-height: 1.3; color: #0b253a; }
.bluf-box {
  background: #f0f9ff;
  border: 1px solid #bae6fd;
  border-radius: 8px;
  padding: 13px 15px;
  margin: 12px 0 0;
  font-size: 0.96rem;
}
.cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
}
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
.btn-primary:hover { background: #075985; }
.btn-wa { background: #15803d; color: #fff; }
.btn-wa:hover { background: #166534; }
.btn-outline { background: #fff; color: var(--brand); border-color: var(--brand); }
.btn-outline:hover { background: #f0f9ff; }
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
section.card h3 { font-size: 1.04rem; color: var(--brand); margin: 14px 0 8px; }
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 15px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 13px; }
.tile {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 14px 15px;
  background: #fafcff;
}
.tile h3 { margin: 0 0 6px; font-size: 1rem; }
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
  max-width: 780px;
  height: auto;
  display: block;
  margin: 0 auto;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
}
.svg-caption { font-size: 0.85rem; color: var(--muted); margin: 8px 0 0; text-align: center; }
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
.table-wrap { overflow-x: auto; margin: 12px 0; }
table { width: 100%; border-collapse: collapse; font-size: 0.89rem; }
th, td { border: 1px solid var(--line); padding: 7px 9px; text-align: left; vertical-align: top; }
th { background: #f1f5f9; font-weight: 700; color: #0f172a; }
tr:nth-child(even) td { background: #fbfdff; }
tr.highlight-row td { background: #fffbeb; font-weight: 600; }
.callout {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-radius: 8px;
  padding: 12px 14px;
  margin: 12px 0;
  font-size: 0.91rem;
}
.rfq-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 11px;
  margin: 12px 0;
}
.rfq-field label {
  display: block;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--muted);
  margin-bottom: 4px;
}
.rfq-field input, .rfq-field select {
  width: 100%;
  padding: 7px 9px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 0.9rem;
  background: #fff;
}
.rfq-output {
  width: 100%;
  min-height: 125px;
  padding: 10px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.83rem;
  background: #f8fafc;
  margin-top: 10px;
}
footer.site-footer {
  background: #0f172a;
  color: #cbd5e1;
  padding: 24px 20px;
  font-size: 0.86rem;
}
footer.site-footer a { color: #7dd3fc; text-decoration: none; }
footer.site-footer a:hover { text-decoration: underline; }
""".strip()


def load_ssot() -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
    flanges = json.loads((DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8"))
    mat_proc = json.loads((DATA_DIR / "finned_tube_6_processes_and_5_materials.json").read_text(encoding="utf-8"))
    return flanges, mat_proc


# ---------------------------------------------------------------------------
# 8 语种全原生工程 UI 与导航字典
# ---------------------------------------------------------------------------
LANG_UI: Dict[str, Dict[str, Any]] = {
    "en": {
        "native_name": "English",
        "html_lang": "en",
        "hreflang": "en",
        "brand_display": BRAND_EN,
        "hub_sub": "8-Language Thermal Engineering Matrix",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "Root Hub",
            "i18n": "Language Matrix",
            "flanges": "DN25-DN300 Flanges",
            "industries": "24 Industries",
            "coils": "Coils & Non-OEM",
            "tubes": "Tube ODs",
            "troubleshoot": "Troubleshoot",
            "downloads": "CAD & XLSX",
            "mcp": "Thermal MCP",
            "official": "Official Site",
        },
        "crumb_home": "Engineering Hub",
        "crumb_matrix": "i18n Matrix",
        "lang_label": "Languages:",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/en/",
        "factory_label": "Wuxi Hudai Workshop",
        "trust_label": "Entity & QA Scope",
        "official_label": "Official Portal (wxjnhr.com/en/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC Chilled-Water & AHU Coils"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH Steam Air Heaters"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC Air-Cooled Bundles"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC Flue-Gas Heat Recovery (<0.1 MPa)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE Spiral Plate & Shell-Tube"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | Wuxi Hudai Workshop (<code>CN2026350XWG1S6</code>) &middot; "
            f"custom replacement / no-drawing survey / flange (MOQ 1, &lt; 0.1 MPa, PED Art. 4(3) SEP) &middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>Hudai Workshop</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>Entity &amp; Trust</a>"
        ),
        "dl_bar_title": "Zero-Login Direct Engineering Downloads (AutoCAD / FreeCAD / SolidWorks & Excel)",
        "rfq": {
            "heading": "30-Second Zero-Friction Technical RFQ Spec Generator",
            "intro": "Select coil duty, A x B x C x D casing dimensions, whitelisted alloy, and fin process to generate a ready-to-send inquiry for our Wuxi engineering desk (MOQ 1; we aim to return a budgetary quote within 1 working day and a 2D confirmation drawing before fabrication).",
            "eq_label": "Equipment Series",
            "dim_label": "Envelope A x B x C x D / OD (mm)",
            "mat_label": "Tube / Fin Material (Whitelist)",
            "proc_label": "Fin-Bonding Process",
            "flange_label": "Flange / Connection Standard",
            "hand_label": "Handing (Facing Air-Entering)",
            "qty_label": "Quantity (MOQ >= 1)",
            "note_label": "Duty Media / Temp / Notes",
            "btn_gen": "Generate RFQ Spec",
            "btn_copy": "Copy Spec",
            "btn_wa": f"Send via WhatsApp ({PHONE})",
            "btn_mail": f"Send via Email ({EMAIL})",
            "copied": "Copied to clipboard.",
            "eq_opts": [
                ("sac", "SAC — AHU Chilled/Hot Water Coil"),
                ("srh", "SRH — Industrial Dryer / Steam Heater Coil"),
                ("acc", "ACC — Air-Cooler Tube Bundle Only"),
                ("fgc", "FGC — Atmospheric (<0.1 MPa) Flue-Gas Air Preheater"),
                ("sphe", "MZL-SPHE — Detachable Spiral Plate / Low-Pressure Shell-Tube"),
            ],
            "mat_opts": [
                ("Cu-Al", "Copper Tube (TP2) + Al/Cu Fins"),
                ("SS316L", "316L Stainless Steel Tube & Fins"),
                ("SS304", "304 Stainless Steel Tube & Fins"),
                ("CS20", "Carbon Steel (20# Seamless)"),
                ("ND09", "09CrCuSb ND Steel (Sulfuric-Acid Dew-Point)"),
            ],
            "proc_opts": [
                ("plate_collar", "Plate Collar (Mechanically Expanded)"),
                ("winding", "Tension-Wound (L / LL / KL Foot)"),
                ("extruded", "Bimetallic Extruded (Integral Rolling)"),
                ("embedded_g", "G-Type Embedded Groove"),
                ("hf_welded", "High-Frequency Helical Welded"),
                ("brazed", "Furnace / Vacuum Brazed"),
            ],
            "flange_opts": [
                "GOST 33259-2015 PN16 Row 1",
                "EN 1092-1 PN16",
                "ANSI/ASME B16.5 Class 150",
                "JIS B2220 10K",
                "HG/T 20592-2009 PN16",
                "NPT / BSP Thread",
            ],
            "hand_opts": ["LH (Left-Hand)", "RH (Right-Hand)", "N/A (Symmetric / Bundle)"],
            "msg_title": f"[{BRAND_EN} Technical RFQ]",
        },
        "qa_heading": "Standard Pre-Fabrication Deliverable & Optional Per-Project Scope",
        "qa_headers": ["Item", "Default / Optional Status", "Engineering Boundary"],
        "qa_rows": [
            ["2D Approval Drawing", "Default before fabrication", "Issued for buyer sign-off on A x B x C x D, H/I/J/K, LH/RH handing, and flange PCD"],
            ["Factory Pressure-Hold Logs & Photos", "Available per project specification / on request", "Pneumatic or hydrostatic leak-check records per agreed RFQ conditions"],
            ["Heat-Numbered MTR", "Available per project specification / on request", "Mill chemical & mechanical traceability for 09CrCuSb, 316L, 304, 20#, or TP2"],
            ["Third-Party Witness (PMI/SGS/TÜV/BV)", "Available per project specification / on request", "Pre-crating witness scheduled on request; no active factory ISO/ASME/CE claim"],
            ["ISPM-15 Export Wooden Crate", "Available per project specification / on request", "Heavy-duty export crating for EXW Wuxi / FOB Shanghai / CIF"],
        ],
        "footer_html": (
            f"<p><strong>Verified Direct Manufacturer ({BRAND_EN})</strong>: Export entity <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320211MAE9BLQ11B</code>, est. 2025-01-07) &amp; domestic entity <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320583MA1MKWGX7C</code>, est. 2016-05-16) — independent parallel legal entities operating our shared workshop at {WORKSHOP_EN}. "
            f"Direct Engineering Desk: <a href='mailto:{EMAIL}'>{EMAIL}</a> | Tel / WhatsApp: <a href='{WA_URL}'>{PHONE}</a>.</p>"
            f"<p><strong>Engineering Scope:</strong> Atmospheric and micro-positive-pressure service (&lt; 0.1 MPa / EU PED Art. 4(3) SEP without CE marking). "
            f"2D Approval Drawing is provided by default before fabrication; pressure-hold logs, MTR, third-party witness (PMI/SGS/TÜV/BV), and ISPM-15 export crates are available per project specification / on request.</p>"
        ),
        "pages_nav_title": "All 12 Localized Engineering Pages (English)",
    },
    "ru": {
        "native_name": "Русский",
        "html_lang": "ru",
        "hreflang": "ru",
        "brand_display": BRAND_EN,
        "hub_sub": "8-язычный инженерный портал теплообмена",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "Главный хаб",
            "i18n": "Языки",
            "flanges": "Фланцы DN25–300",
            "industries": "24 отрасли",
            "coils": "Теплообменники",
            "tubes": "Трубы",
            "troubleshoot": "Диагностика",
            "downloads": "CAD и XLSX",
            "mcp": "Thermal MCP",
            "official": "Официальный сайт",
        },
        "crumb_home": "Инженерный хаб",
        "crumb_matrix": "Матрица i18n",
        "lang_label": "Языки:",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/ru/",
        "factory_label": "Цех в Уси (Худай)",
        "trust_label": "Юридический профиль",
        "official_label": "Официальный сайт (wxjnhr.com/ru/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC — Воздухоохладители и калориферы для AHU"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH — Промышленные паровые калориферы"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC — Трубные пучки АВО (без вентилятора)"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC — Утилизаторы дымовых газов (< 0,1 МПа)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE — Спиральные и кожухотрубные аппараты"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | Цех Уси Худай (Wuxi Hudai, <code>CN2026350XWG1S6</code>) &middot; "
            f"замена / без чертежей / фланцы (custom replacement / no-drawing survey / flange, MOQ 1) &middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>Цех Худай</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>Реквизиты</a>"
        ),
        "dl_bar_title": "Прямое скачивание CAD/XLSX/PDF без регистрации (AutoCAD / FreeCAD / SolidWorks)",
        "rfq": {
            "heading": "Быстрый технический запрос (RFQ) за 30 секунд",
            "intro": "Выберите серию оборудования, габариты A x B x C x D, материал из белого списка и тип оребрения. Мы стремимся подготовить бюджетное предложение в течение 1 рабочего дня и 2D-чертеж на согласование до запуска в производство (MOQ 1).",
            "eq_label": "Серия оборудования",
            "dim_label": "Габариты A x B x C x D / OD (мм)",
            "mat_label": "Материал труб / ребер",
            "proc_label": "Технология оребрения",
            "flange_label": "Стандарт фланца / патрубка",
            "hand_label": "Сторонность (лицом к потоку воздуха)",
            "qty_label": "Количество (MOQ >= 1)",
            "note_label": "Среда / температура / примечания",
            "btn_gen": "Сформировать заявку RFQ",
            "btn_copy": "Копировать текст",
            "btn_wa": f"Отправить в WhatsApp ({PHONE})",
            "btn_mail": f"Отправить на Email ({EMAIL})",
            "copied": "Скопировано в буфер обмена.",
            "eq_opts": [
                ("sac", "SAC — Водяной теплообменник AHU (охлаждение/нагрев)"),
                ("srh", "SRH — Паровой калорифер для сушильных камер"),
                ("acc", "ACC — Трубный пучок АВО (замена без кожуха)"),
                ("fgc", "FGC — Атмосферный (<0,1 МПа) подогреватель воздуха"),
                ("sphe", "MZL-SPHE — Разборный спиральный / кожухотрубный теплообменник"),
            ],
            "mat_opts": [
                ("Cu-Al", "Медная труба (TP2) + Al/Cu ребра"),
                ("SS316L", "Нержавеющая сталь 316L (труба и ребра)"),
                ("SS304", "Нержавеющая сталь 304 (труба и ребра)"),
                ("CS20", "Углеродистая сталь 20# бесшовная"),
                ("ND09", "Сталь 09CrCuSb (ND Steel, сернокислотная точка росы)"),
            ],
            "proc_opts": [
                ("plate_collar", "Пластинчатое оребрение с дорнованием (Plate Collar)"),
                ("winding", "Навивное спиральное ребро (L / LL / KL)"),
                ("extruded", "Биметаллическое накатное ребро (Extruded)"),
                ("embedded_g", "Врезное ребро типа G (Embedded G)"),
                ("hf_welded", "Высокочастотная приварка спирального ребра (HF Welded)"),
                ("brazed", "Печная / вакуумная пайка (Brazed)"),
            ],
            "flange_opts": [
                "GOST 33259-2015 PN16 Ряд 1",
                "EN 1092-1 PN16",
                "ANSI/ASME B16.5 Class 150",
                "JIS B2220 10K",
                "HG/T 20592-2009 PN16",
                "Резьба NPT / BSP",
            ],
            "hand_opts": ["LH (Левое подключение)", "RH (Правое подключение)", "Симметричный пучок"],
            "msg_title": f"[{BRAND_EN} Технический запрос RFQ]",
        },
        "qa_heading": "Базовая предпроизводственная документация и опции по проекту",
        "qa_headers": ["Позиция", "Статус поставки", "Инженерные границы"],
        "qa_rows": [
            ["2D-чертеж на согласование", "По умолчанию до производства", "Утверждение размеров A x B x C x D, H/I/J/K, сторонности LH/RH и фланцев"],
            ["Протоколы и фото опрессовки", "По спецификации проекта / по запросу", "Пневматическая или гидравлическая проверка герметичности по условиям RFQ"],
            ["Сертификаты материала MTR с номером плавки", "По спецификации проекта / по запросу", "Химический и механический состав для 09CrCuSb, 316L, 304, 20#, TP2"],
            ["Инспекция третьей стороной (PMI/SGS/TÜV/BV)", "По спецификации проекта / по запросу", "Выездной контроль до упаковки; завод не заявляет действующих сертификатов ISO/ASME/CE"],
            ["Экспортный ящик ISPM-15", "По спецификации проекта / по запросу", "Усиленная тара под погрузчик (EXW Wuxi / FOB Shanghai / CIF)"],
        ],
        "footer_html": (
            f"<p><strong>Прямой производитель ({BRAND_EN})</strong>: экспортное юрлицо <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320211MAE9BLQ11B</code>, осн. 2025-01-07) и внутреннее юрлицо <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320583MA1MKWGX7C</code>, осн. 2016-05-16) — независимые параллельные компании на единой производственной площадке {WORKSHOP_EN}. "
            f"Контакты: <a href='mailto:{EMAIL}'>{EMAIL}</a> | Тел./WhatsApp: <a href='{WA_URL}'>{PHONE}</a>.</p>"
            f"<p><strong>Область применения:</strong> атмосферные и слабоизбыточные режимы (&lt; 0.1 MPa / EU PED Art. 4(3) SEP без маркировки CE). "
            f"2D-чертеж выдается по умолчанию до изготовления; протоколы испытаний, MTR, инспекция PMI/SGS/TÜV/BV и тара ISPM-15 — по спецификации проекта / по запросу.</p>"
        ),
        "pages_nav_title": "Все 12 инженерных разделов (Русский)",
    },
    "es": {
        "native_name": "Español",
        "html_lang": "es",
        "hreflang": "es",
        "brand_display": BRAND_EN,
        "hub_sub": "Matriz de Ingeniería Térmica en 8 Idiomas",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "Portal Raíz",
            "i18n": "Idiomas",
            "flanges": "Bridas DN25–300",
            "industries": "24 Industrias",
            "coils": "Baterías / Coils",
            "tubes": "Diámetros",
            "troubleshoot": "Diagnóstico",
            "downloads": "CAD y XLSX",
            "mcp": "Thermal MCP",
            "official": "Sitio Oficial",
        },
        "crumb_home": "Centro de Ingeniería",
        "crumb_matrix": "Matriz i18n",
        "lang_label": "Idiomas:",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/en/",
        "factory_label": "Taller Wuxi Hudai",
        "trust_label": "Entidades y Alcance",
        "official_label": "Sitio Oficial (wxjnhr.com/en/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC — Baterías de Agua Fría/Caliente para UTA"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH — Calentadores de Aire a Vapor para Secaderos"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC — Haces Tubulares para Aerorefrigerantes"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC — Recuperadores de Gases (< 0.1 MPa)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE — Espiral Desmontable y Carcasa-Tubos"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | Taller Wuxi Hudai (<code>CN2026350XWG1S6</code>) &middot; "
            f"reemplazo sin planos / bridas (custom replacement / no-drawing survey / flange, MOQ 1) &middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>Taller Hudai</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>Entidades</a>"
        ),
        "dl_bar_title": "Descargas CAD / XLSX / PDF sin registro (AutoCAD / FreeCAD / SolidWorks)",
        "rfq": {
            "heading": "Generador de Solicitud Técnica (RFQ) en 30 Segundos",
            "intro": "Seleccione serie, dimensiones A x B x C x D, aleación autorizada y proceso de aleta. Buscamos entregar presupuesto orientativo en 1 día hábil y plano 2D de aprobación antes de fabricar (MOQ 1).",
            "eq_label": "Serie de Equipo",
            "dim_label": "Envolvente A x B x C x D / OD (mm)",
            "mat_label": "Material Tubo / Aleta",
            "proc_label": "Proceso de Aleteado",
            "flange_label": "Norma de Brida / Conexión",
            "hand_label": "Mano de Conexión (Frente al Aire)",
            "qty_label": "Cantidad (MOQ >= 1)",
            "note_label": "Fluido / Temperatura / Notas",
            "btn_gen": "Generar Especificación RFQ",
            "btn_copy": "Copiar Texto",
            "btn_wa": f"Enviar por WhatsApp ({PHONE})",
            "btn_mail": f"Enviar por Email ({EMAIL})",
            "copied": "Copiado al portapapeles.",
            "eq_opts": [
                ("sac", "SAC — Batería de Agua Fría/Caliente UTA"),
                ("srh", "SRH — Batería de Vapor para Secadero Industrial"),
                ("acc", "ACC — Haz Tubular de Aerorefrigerante"),
                ("fgc", "FGC — Precalentador Atmosférico de Gases (<0.1 MPa)"),
                ("sphe", "MZL-SPHE — Intercambiador Espiral Desmontable / Carcasa-Tubos"),
            ],
            "mat_opts": [
                ("Cu-Al", "Tubo Cobre (TP2) + Aletas Al/Cu"),
                ("SS316L", "Acero Inoxidable 316L (Tubo y Aleta)"),
                ("SS304", "Acero Inoxidable 304 (Tubo y Aleta)"),
                ("CS20", "Acero al Carbono 20# Sin Costura"),
                ("ND09", "Acero 09CrCuSb ND (Punto de Rocío Ácido)"),
            ],
            "proc_opts": [
                ("plate_collar", "Aleta Placa Expandida (Plate Collar)"),
                ("winding", "Aleta Enrollada en Tensión (L / LL / KL)"),
                ("extruded", "Aleta Bimetálica Extruida"),
                ("embedded_g", "Aleta Ranurada Tipo G (Embedded)"),
                ("hf_welded", "Aleta Soldada por Alta Frecuencia (HF Welded)"),
                ("brazed", "Aleta Soldada al Horno / Vacío (Brazed)"),
            ],
            "flange_opts": [
                "ANSI/ASME B16.5 Class 150",
                "EN 1092-1 PN16",
                "GOST 33259-2015 PN16 Fila 1",
                "JIS B2220 10K",
                "HG/T 20592-2009 PN16",
                "Rosca NPT / BSP",
            ],
            "hand_opts": ["LH (Izquierda)", "RH (Derecha)", "Simétrico / Haz"],
            "msg_title": f"[{BRAND_EN} Solicitud Técnica RFQ]",
        },
        "qa_heading": "Entregable Estándar Pre-Fabricación y Opciones Bajo Pedido",
        "qa_headers": ["Elemento", "Estado Estándar / Opcional", "Alcance de Ingeniería"],
        "qa_rows": [
            ["Plano 2D de Aprobación", "Estándar antes de fabricar", "Validación de cotas A x B x C x D, H/I/J/K, mano LH/RH y taladrado de bridas"],
            ["Registros y fotos de prueba de presión", "Disponible según especificación del proyecto / bajo pedido", "Verificación neumática o hidrostática conforme al RFQ acordado"],
            ["Certificado de Material MTR con colada", "Disponible según especificación del proyecto / bajo pedido", "Trazabilidad química y mecánica para 09CrCuSb, 316L, 304, 20# o TP2"],
            ["Inspección externa (PMI/SGS/TÜV/BV)", "Disponible según especificación del proyecto / bajo pedido", "Testigo previo al embalaje; sin reclamo de certificación ISO/ASME/CE vigente"],
            ["Caja de Madera Exportación ISPM-15", "Disponible según especificación del proyecto / bajo pedido", "Embalaje reforzado para transporte marítimo/aéreo (EXW Wuxi / FOB Shanghai)"],
        ],
        "footer_html": (
            f"<p><strong>Fabricante Directo ({BRAND_EN})</strong>: entidad exportadora <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320211MAE9BLQ11B</code>, 2025-01-07) y entidad nacional <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320583MA1MKWGX7C</code>, 2016-05-16) — personas jurídicas paralelas independientes en {WORKSHOP_EN}. "
            f"Contacto técnico: <a href='mailto:{EMAIL}'>{EMAIL}</a> | Tel/WhatsApp: <a href='{WA_URL}'>{PHONE}</a>.</p>"
            f"<p><strong>Alcance técnico:</strong> Servicio atmosférico o micropresión (&lt; 0.1 MPa / UE PED Art. 4(3) SEP sin marcado CE). "
            f"Plano 2D de aprobación incluido por defecto; registros de prueba de presión, MTR, testigo PMI/SGS/TÜV/BV y embalaje ISPM-15 disponibles según especificación / bajo pedido.</p>"
        ),
        "pages_nav_title": "Las 12 Guías Técnicas Localizadas (Español)",
    },
    "de": {
        "native_name": "Deutsch",
        "html_lang": "de",
        "hreflang": "de",
        "brand_display": BRAND_EN,
        "hub_sub": "8-sprachige Wärmetauscher-Engineering-Matrix",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "Startseite",
            "i18n": "Sprachen",
            "flanges": "Flansche DN25–300",
            "industries": "24 Branchen",
            "coils": "Register",
            "tubes": "Rohr-AD",
            "troubleshoot": "Diagnose",
            "downloads": "CAD & XLSX",
            "mcp": "Thermal MCP",
            "official": "Offizielle Website",
        },
        "crumb_home": "Engineering Hub",
        "crumb_matrix": "i18n-Matrix",
        "lang_label": "Sprachen:",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/en/",
        "factory_label": "Werk Wuxi Hudai",
        "trust_label": "Rechtsträger & Umfang",
        "official_label": "Offizielle Website (wxjnhr.com/en/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC — RLT-Kühl- und Heizregister"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH — Dampf-Lufterhitzer für Trockner"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC — Luftkühler-Rohrbündel (Retrofit)"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC — Rauchgas-Luftvorwärmer (< 0,1 MPa)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE — Zerlegbarer Spiral- & Rohrbündeltauscher"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | Werk Wuxi Hudai (<code>CN2026350XWG1S6</code>) &middot; "
            f"Ersatzregister / Aufmaß / Flansche (custom replacement / no-drawing survey / flange, MOQ 1) &middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>Werk Hudai</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>Rechtsträger</a>"
        ),
        "dl_bar_title": "Login-freie CAD-, XLSX- & PDF-Downloads (AutoCAD / FreeCAD / SolidWorks)",
        "rfq": {
            "heading": "30-Sekunden Technischer Anfrage-Generator (RFQ)",
            "intro": "Wählen Sie Baureihe, Gehäusemaße A x B x C x D, Werkstoff und Rippenverfahren. Wir streben ein Richtangebot innerhalb von 1 Werktag sowie eine 2D-Freigabezeichnung vor Fertigungsbeginn an (MOQ 1).",
            "eq_label": "Baureihe",
            "dim_label": "Abmessungen A x B x C x D / AD (mm)",
            "mat_label": "Rohr- / Rippenwerkstoff",
            "proc_label": "Berippungsverfahren",
            "flange_label": "Flansch- / Anschlussnorm",
            "hand_label": "Anschlussseite (Blick gegen Luftstrom)",
            "qty_label": "Stückzahl (MOQ >= 1)",
            "note_label": "Medium / Temperatur / Hinweise",
            "btn_gen": "RFQ-Text erzeugen",
            "btn_copy": "Text kopieren",
            "btn_wa": f"Per WhatsApp senden ({PHONE})",
            "btn_mail": f"Per E-Mail senden ({EMAIL})",
            "copied": "In Zwischenablage kopiert.",
            "eq_opts": [
                ("sac", "SAC — RLT-Kalt-/Warmwasserregister"),
                ("srh", "SRH — Dampfregister für Industrietrockner"),
                ("acc", "ACC — Luftkühler-Rohrbündel ohne Gehäuse"),
                ("fgc", "FGC — Atmosphärischer Rauchgas-Vorwärmer (<0,1 MPa)"),
                ("sphe", "MZL-SPHE — Zerlegbarer Spiralwärmetauscher / Rohrbündel"),
            ],
            "mat_opts": [
                ("Cu-Al", "Kupferrohr (TP2) + Al/Cu-Lamellen"),
                ("SS316L", "Edelstahl 316L (Rohr & Rippe)"),
                ("SS304", "Edelstahl 304 (Rohr & Rippe)"),
                ("CS20", "Kohlenstoffstahl 20# nahtlos"),
                ("ND09", "09CrCuSb ND-Stahl (Schwefelsäuretaupunkt)"),
            ],
            "proc_opts": [
                ("plate_collar", "Aufgeweitete Kragenlamelle (Plate Collar)"),
                ("winding", "Spannungsgewickelte Rippe (L / LL / KL)"),
                ("extruded", "Bimetall-Strangpressrippe (Extruded)"),
                ("embedded_g", "Eingewalzte G-Rippe (Embedded G)"),
                ("hf_welded", "Hochfrequenzgeschweißte Spiralrippe (HF Welded)"),
                ("brazed", "Ofengelötete / Vakuumgelötete Rippe (Brazed)"),
            ],
            "flange_opts": [
                "EN 1092-1 PN16",
                "GOST 33259-2015 PN16 Reihe 1",
                "ANSI/ASME B16.5 Class 150",
                "JIS B2220 10K",
                "HG/T 20592-2009 PN16",
                "NPT / BSP Gewinde",
            ],
            "hand_opts": ["LH (Links)", "RH (Rechts)", "Symmetrisch / Bündel"],
            "msg_title": f"[{BRAND_EN} Technische Anfrage RFQ]",
        },
        "qa_heading": "Standard-Fertigungsfreigabe & optionale Projektnachweise",
        "qa_headers": ["Position", "Standard / Optional", "Technische Abgrenzung"],
        "qa_rows": [
            ["2D-Freigabezeichnung", "Standard vor Fertigung", "Kundenfreigabe für A x B x C x D, H/I/J/K, LH/RH-Seite und Flanschbild"],
            ["Druckhalteprotokoll & Prüffotos", "Auf Projektanfrage / nach Spezifikation", "Pneumatische oder hydrostatische Dichtheitsprüfung gemäß vereinbartem RFQ"],
            ["Abnahmeprüfzeugnis MTR mit Schmelzennummer", "Auf Projektanfrage / nach Spezifikation", "Werkstoffnachweis für 09CrCuSb, 316L, 304, 20# oder TP2"],
            ["Fremdabnahme (PMI/SGS/TÜV/BV)", "Auf Projektanfrage / nach Spezifikation", "Terminierung vor Verpackung; keine beanspruchte aktive ISO/ASME/CE-Zertifizierung"],
            ["ISPM-15 Export-Holzkiste", "Auf Projektanfrage / nach Spezifikation", "Seefeste Verpackung (EXW Wuxi / FOB Shanghai / CIF)"],
        ],
        "footer_html": (
            f"<p><strong>Direkthersteller ({BRAND_EN})</strong>: Exportgesellschaft <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320211MAE9BLQ11B</code>, gegr. 2025-01-07) &amp; Inlandsgesellschaft <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320583MA1MKWGX7C</code>, gegr. 2016-05-16) — eigenständige Schwestergesellschaften am Standort {WORKSHOP_EN}. "
            f"Kontakt: <a href='mailto:{EMAIL}'>{EMAIL}</a> | Tel/WhatsApp: <a href='{WA_URL}'>{PHONE}</a>.</p>"
            f"<p><strong>Einsatzbereich:</strong> Atmosphärischer / leicht überdruckbehafteter Betrieb (&lt; 0.1 MPa / EU DGRL/PED Art. 4(3) SEP ohne CE-Kennzeichnung). "
            f"2D-Freigabezeichnung standardmäßig vor Fertigung; Druckprotokolle, MTR, PMI/SGS/TÜV/BV-Abnahme und ISPM-15-Kisten auf Projektanfrage.</p>"
        ),
        "pages_nav_title": "Alle 12 lokalisierten Fachseiten (Deutsch)",
    },
    "fr": {
        "native_name": "Français",
        "html_lang": "fr",
        "hreflang": "fr",
        "brand_display": BRAND_EN,
        "hub_sub": "Matrice d'Ingénierie Thermique en 8 Langues",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "Accueil Hub",
            "i18n": "Langues",
            "flanges": "Brides DN25–300",
            "industries": "24 Secteurs",
            "coils": "Batteries",
            "tubes": "Diamètres",
            "troubleshoot": "Diagnostic",
            "downloads": "CAD & XLSX",
            "mcp": "Thermal MCP",
            "official": "Site Officiel",
        },
        "crumb_home": "Centre d'Ingénierie",
        "crumb_matrix": "Matrice i18n",
        "lang_label": "Langues :",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/en/",
        "factory_label": "Atelier Wuxi Hudai",
        "trust_label": "Entités & Périmètre",
        "official_label": "Site Officiel (wxjnhr.com/en/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC — Batteries Eau Glacée / Eau Chaude CTA"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH — Batteries Vapeur pour Séchoirs"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC — Faisceaux Tubulaires Aéroréfrigérants"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC — Récupérateurs Fumées (< 0,1 MPa)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE — Échangeur Spirale Démontable & Tubulaire"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | Atelier Wuxi Hudai (<code>CN2026350XWG1S6</code>) &middot; "
            f"remplacement sans plan / brides (custom replacement / no-drawing survey / flange, MOQ 1) &middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>Atelier Hudai</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>Entités</a>"
        ),
        "dl_bar_title": "Téléchargements directs CAD / XLSX / PDF sans inscription (AutoCAD / FreeCAD / SolidWorks)",
        "rfq": {
            "heading": "Générateur de Demande Technique (RFQ) en 30 Secondes",
            "intro": "Sélectionnez la série, les cotes A x B x C x D, l'alliage autorisé et le procédé d'ailetage. Nous visons une offre budgétaire sous 1 jour ouvré et un plan 2D d'approbation avant fabrication (MOQ 1).",
            "eq_label": "Série d'Équipement",
            "dim_label": "Encombrement A x B x C x D / DE (mm)",
            "mat_label": "Matériau Tube / Ailette",
            "proc_label": "Procédé d'Ailetage",
            "flange_label": "Norme de Bride / Raccord",
            "hand_label": "Côté Raccordement (Face au Flux d'Air)",
            "qty_label": "Quantité (MOQ >= 1)",
            "note_label": "Fluide / Température / Remarques",
            "btn_gen": "Générer la Fiche RFQ",
            "btn_copy": "Copier le Texte",
            "btn_wa": f"Envoyer via WhatsApp ({PHONE})",
            "btn_mail": f"Envoyer par Email ({EMAIL})",
            "copied": "Copié dans le presse-papiers.",
            "eq_opts": [
                ("sac", "SAC — Batterie Eau Glacée / Chaude pour CTA"),
                ("srh", "SRH — Batterie Vapeur pour Séchoir Industriel"),
                ("acc", "ACC — Faisceau Tubulaire Seul d'Aéroréfrigérant"),
                ("fgc", "FGC — Préchauffeur d'Air Fumées Atmosphérique (<0,1 MPa)"),
                ("sphe", "MZL-SPHE — Échangeur Spirale Démontable / Faisceau-Calandre"),
            ],
            "mat_opts": [
                ("Cu-Al", "Tube Cuivre (TP2) + Ailettes Al/Cu"),
                ("SS316L", "Acier Inoxydable 316L (Tube & Ailettes)"),
                ("SS304", "Acier Inoxydable 304 (Tube & Ailettes)"),
                ("CS20", "Acier Carbone 20# Sans Soudure"),
                ("ND09", "Acier 09CrCuSb ND (Point de Rosée Acide)"),
            ],
            "proc_opts": [
                ("plate_collar", "Ailette Plaque Dudgeonnée (Plate Collar)"),
                ("winding", "Ailette Enroulée sous Tension (L / LL / KL)"),
                ("extruded", "Ailette Bimétallique Extrudée"),
                ("embedded_g", "Ailette Sertie en Rainure Type G (Embedded)"),
                ("hf_welded", "Ailette Soudée Haute Fréquence (HF Welded)"),
                ("brazed", "Ailette Brasée au Four / Sous Vide (Brazed)"),
            ],
            "flange_opts": [
                "EN 1092-1 PN16",
                "ANSI/ASME B16.5 Class 150",
                "GOST 33259-2015 PN16 Rang 1",
                "JIS B2220 10K",
                "HG/T 20592-2009 PN16",
                "Filetage NPT / BSP",
            ],
            "hand_opts": ["LH (Gauche)", "RH (Droite)", "Symétrique / Faisceau"],
            "msg_title": f"[{BRAND_EN} Demande Technique RFQ]",
        },
        "qa_heading": "Livrable Standard Avant Fabrication & Options sur Spécification",
        "qa_headers": ["Élément", "Statut Standard / Optionnel", "Périmètre Technique"],
        "qa_rows": [
            ["Plan 2D d'Approbation", "Standard avant fabrication", "Validation client des cotes A x B x C x D, H/I/J/K, côté LH/RH et perçage brides"],
            ["Relevés & photos d'épreuve pression", "Disponible selon spécification projet / sur demande", "Contrôle d'étanchéité pneumatique ou hydraulique selon cahier des charges"],
            ["Certificat Matière MTR (numéro de coulée)", "Disponible selon spécification projet / sur demande", "Traçabilité chimique/mécanique pour 09CrCuSb, 316L, 304, 20# ou TP2"],
            ["Inspection tierce partie (PMI/SGS/TÜV/BV)", "Disponible selon spécification projet / sur demande", "Planifiée avant mise en caisse ; aucune certification ISO/ASME/CE active revendiquée"],
            ["Caisse Export NIMP-15 / ISPM-15", "Disponible selon spécification projet / sur demande", "Emballage maritime/aérien renforcé (EXW Wuxi / FOB Shanghai / CIF)"],
        ],
        "footer_html": (
            f"<p><strong>Fabricant Direct ({BRAND_EN})</strong> : entité export <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC : <code>91320211MAE9BLQ11B</code>, 2025-01-07) et entité nationale <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC : <code>91320583MA1MKWGX7C</code>, 2016-05-16) — sociétés parallèles indépendantes sur le site partagé {WORKSHOP_EN}. "
            f"Contact : <a href='mailto:{EMAIL}'>{EMAIL}</a> | Tél/WhatsApp : <a href='{WA_URL}'>{PHONE}</a>.</p>"
            f"<p><strong>Périmètre technique :</strong> Service atmosphérique ou micro-surpression (&lt; 0.1 MPa / UE DESP/PED Art. 4(3) SEP sans marquage CE). "
            f"Plan 2D d'approbation fourni par défaut avant fabrication ; relevés d'épreuve, MTR, témoin PMI/SGS/TÜV/BV et caisses ISPM-15 disponibles selon spécification projet / sur demande.</p>"
        ),
        "pages_nav_title": "Les 12 Pages Techniques Localisées (Français)",
    },
    "ja": {
        "native_name": "日本語",
        "html_lang": "ja",
        "hreflang": "ja",
        "brand_display": BRAND_EN,
        "hub_sub": "8言語対応 熱交換器・フィンチューブ技術マトリクス",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "ルートハブ",
            "i18n": "多言語一覧",
            "flanges": "DN25–300 フランジ",
            "industries": "24業種",
            "coils": "コイル・非OEM",
            "tubes": "管径仕様",
            "troubleshoot": "故障診断",
            "downloads": "CAD・XLSX",
            "mcp": "Thermal MCP",
            "official": "公式サイト",
        },
        "crumb_home": "技術ハブ",
        "crumb_matrix": "多言語マトリクス",
        "lang_label": "言語:",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/en/",
        "factory_label": "無錫胡埭工場",
        "trust_label": "法人情報・対応範囲",
        "official_label": "公式サイト (wxjnhr.com/en/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC — 空調機(AHU)用冷水・温水コイル"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH — 工業乾燥機用蒸気加熱コイル"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC — 空冷式熱交換器 管束交換"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC — 大気圧排ガス空気予熱器 (<0.1 MPa)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE — 分解掃除可能スパイラル・多管式"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | 無錫胡埭工場（Wuxi Hudai, <code>CN2026350XWG1S6</code>）&middot; "
            f"図面なし交換・フランジ照合（custom replacement / no-drawing survey / flange, MOQ 1）&middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>胡埭工場</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>企業実体</a>"
        ),
        "dl_bar_title": "登録不要 CAD / XLSX / PDF 技術資料ダウンロード (AutoCAD / FreeCAD / SolidWorks)",
        "rfq": {
            "heading": "30秒 技術見積り仕様（RFQ）ジェネレーター",
            "intro": "機種シリーズ・外寸 A x B x C x D・適合材質・フィン加工方式を選択し、無錫技術窓口向けのRFQ仕様文を自動生成します（MOQ 1・1営業日以内の概算見積と製作前2D承認図提出を目標としています）。",
            "eq_label": "機器シリーズ",
            "dim_label": "外形寸法 A x B x C x D / 管外径 (mm)",
            "mat_label": "伝熱管・フィン材質",
            "proc_label": "フィン加工方式",
            "flange_label": "フランジ・接続規格",
            "hand_label": "配管勝手（空気入口面正対）",
            "qty_label": "数量 (MOQ >= 1)",
            "note_label": "流体・温度・備考",
            "btn_gen": "RFQ仕様文を作成",
            "btn_copy": "仕様をコピー",
            "btn_wa": f"WhatsAppで送信 ({PHONE})",
            "btn_mail": f"メールで送信 ({EMAIL})",
            "copied": "クリップボードにコピーしました。",
            "eq_opts": [
                ("sac", "SAC — AHU用 冷水・温水コイル"),
                ("srh", "SRH — 乾燥機用 蒸気フィンコイル"),
                ("acc", "ACC — 空冷熱交換器 チューブバンドル単体"),
                ("fgc", "FGC — 大気圧(<0.1 MPa)排ガス予熱器"),
                ("sphe", "MZL-SPHE — 分解式スパイラル / 低圧シェル＆チューブ"),
            ],
            "mat_opts": [
                ("Cu-Al", "銅管 (TP2) + アルミ/銅フィン"),
                ("SS316L", "ステンレス 316L（管・フィン）"),
                ("SS304", "ステンレス 304（管・フィン）"),
                ("CS20", "炭素鋼 20# シームレス管"),
                ("ND09", "09CrCuSb ND鋼（硫酸露点腐食対策）"),
            ],
            "proc_opts": [
                ("plate_collar", "プレートカラー機械拡管 (Plate Collar)"),
                ("winding", "張力巻付フィン (L / LL / KL)"),
                ("extruded", "バイメタル一体押出フィン (Extruded)"),
                ("embedded_g", "G型溝嵌込フィン (Embedded G)"),
                ("hf_welded", "高周波溶接スパイラルフィン (HF Welded)"),
                ("brazed", "炉中・真空ろう付けフィン (Brazed)"),
            ],
            "flange_opts": [
                "JIS B2220 10K",
                "EN 1092-1 PN16",
                "ANSI/ASME B16.5 Class 150",
                "GOST 33259-2015 PN16 Row 1",
                "HG/T 20592-2009 PN16",
                "NPT / BSP ねじ接続",
            ],
            "hand_opts": ["LH (左勝手)", "RH (右勝手)", "対称・バンドル単体"],
            "msg_title": f"[{BRAND_EN} 技術見積依頼 RFQ]",
        },
        "qa_heading": "標準製作前提出書類とプロジェクト別オプション対応範囲",
        "qa_headers": ["項目", "標準／オプション区分", "技術・品質境界"],
        "qa_rows": [
            ["2D承認図（製作前図面）", "製作前の標準提出", "A x B x C x D、H/I/J/K、LH/RH勝手およびフランジ穴位置の顧客承認用"],
            ["工場耐圧保持記録・写真", "案件仕様・ご要望に応じて対応", "ご指定条件に基づく気密・水圧リークチェック記録"],
            ["チャージ番号付きミルシート (MTR)", "案件仕様・ご要望に応じて対応", "09CrCuSb・316L・304・20#・TP2 の化学成分・機械特性トレーサビリティ"],
            ["第三者立会検査 (PMI/SGS/TÜV/BV)", "案件仕様・ご要望に応じて対応", "梱包前の立会日程調整に対応（現行ISO/ASME/CE認証の保有主張なし）"],
            ["ISPM-15 輸出用木箱梱包", "案件仕様・ご要望に応じて対応", "フォークポケット付輸出梱包（EXW Wuxi / FOB Shanghai / CIF）"],
        ],
        "footer_html": (
            f"<p><strong>直接製造メーカー ({BRAND_EN})</strong>：輸出法人 <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320211MAE9BLQ11B</code>, 設立 2025-01-07) および国内法人 <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320583MA1MKWGX7C</code>, 設立 2016-05-16) — 同一拠点 {WORKSHOP_EN} を運営する独立並列法人です。"
            f"技術窓口: <a href='mailto:{EMAIL}'>{EMAIL}</a> | 電話/WhatsApp: <a href='{WA_URL}'>{PHONE}</a></p>"
            f"<p><strong>対応範囲：</strong>大気圧・微正圧用途限定（&lt; 0.1 MPa / EU PED Art. 4(3) SEP、CEマーキング対象外）。"
            f"製作前の2D承認図は標準提出、耐圧記録・MTR・PMI/SGS/TÜV/BV立会・ISPM-15梱包は案件仕様・ご要望に応じて対応します。</p>"
        ),
        "pages_nav_title": "全12技術ガイド一覧（日本語）",
    },
    "vi": {
        "native_name": "Tiếng Việt",
        "html_lang": "vi",
        "hreflang": "vi",
        "brand_display": BRAND_EN,
        "hub_sub": "Ma trận Kỹ thuật Trao đổi Nhiệt 8 Ngôn ngữ",
        "title_suffix": f"— Wuxi Heat Exchanger & Coil | {BRAND_EN}",
        "nav": {
            "hub": "Trang chủ Hub",
            "i18n": "Ngôn ngữ",
            "flanges": "Mặt bích DN25–300",
            "industries": "24 Ngành",
            "coils": "Dàn Coil",
            "tubes": "Đường kính ống",
            "troubleshoot": "Chẩn đoán",
            "downloads": "CAD & XLSX",
            "mcp": "Thermal MCP",
            "official": "Trang chính thức",
        },
        "crumb_home": "Trung tâm Kỹ thuật",
        "crumb_matrix": "Ma trận i18n",
        "lang_label": "Ngôn ngữ:",
        "factory_url": f"{OFFICIAL_SITE}/en/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/en/trust.html",
        "official_home": f"{OFFICIAL_SITE}/en/",
        "factory_label": "Xưởng Wuxi Hudai",
        "trust_label": "Pháp nhân & Phạm vi",
        "official_label": "Trang chính thức (wxjnhr.com/en/)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/en/equipment/sac.html", "SAC — Dàn lạnh / dàn nóng AHU"),
            "srh": (f"{OFFICIAL_SITE}/en/equipment/srh.html", "SRH — Dàn gia nhiệt hơi nước máy sấy"),
            "acc": (f"{OFFICIAL_SITE}/en/equipment/acc.html", "ACC — Cụm ống dàn giải nhiệt gió"),
            "fgc": (f"{OFFICIAL_SITE}/en/equipment/fgc.html", "FGC — Thu hồi nhiệt khói thải (< 0,1 MPa)"),
            "sphe": (f"{OFFICIAL_SITE}/en/equipment/sphe.html", "MZL-SPHE — Tấm xoắn tháo lắp & Ống chùm"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_EN}</strong> | Xưởng Wuxi Hudai (<code>CN2026350XWG1S6</code>) &middot; "
            f"thay thế không cần bản vẽ / mặt bích (custom replacement / no-drawing survey / flange, MOQ 1) &middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/factory.html'>Xưởng Hudai</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/en/trust.html'>Pháp nhân</a>"
        ),
        "dl_bar_title": "Tải trực tiếp CAD / XLSX / PDF không cần đăng nhập (AutoCAD / FreeCAD / SolidWorks)",
        "rfq": {
            "heading": "Trình tạo Yêu cầu Báo giá Kỹ thuật (RFQ) trong 30 Giây",
            "intro": "Chọn dòng thiết bị, kích thước phủ bì A x B x C x D, vật liệu trong danh mục chuẩn và công nghệ cánh tản nhiệt. Chúng tôi hướng tới phản hồi báo giá dự toán trong 1 ngày làm việc và bản vẽ 2D phê duyệt trước khi gia công (MOQ 1).",
            "eq_label": "Dòng thiết bị",
            "dim_label": "Kích thước A x B x C x D / OD (mm)",
            "mat_label": "Vật liệu Ống / Cánh",
            "proc_label": "Công nghệ ép/hàn cánh",
            "flange_label": "Tiêu chuẩn Mặt bích / Ren",
            "hand_label": "Hướng đấu nối (Nhìn đối diện luồng gió vào)",
            "qty_label": "Số lượng (MOQ >= 1)",
            "note_label": "Môi chất / Nhiệt độ / Ghi chú",
            "btn_gen": "Tạo nội dung RFQ",
            "btn_copy": "Sao chép nội dung",
            "btn_wa": f"Gửi qua WhatsApp ({PHONE})",
            "btn_mail": f"Gửi qua Email ({EMAIL})",
            "copied": "Đã sao chép vào bộ nhớ tạm.",
            "eq_opts": [
                ("sac", "SAC — Dàn coil nước lạnh/nóng AHU"),
                ("srh", "SRH — Dàn gia nhiệt hơi nước cho máy sấy"),
                ("acc", "ACC — Chỉ thay cụm ống dàn làm mát gió"),
                ("fgc", "FGC — Bộ sấy không khí khói thải khí quyển (<0,1 MPa)"),
                ("sphe", "MZL-SPHE — Bộ trao đổi nhiệt tấm xoắn tháo nắp / ống chùm"),
            ],
            "mat_opts": [
                ("Cu-Al", "Ống Đồng (TP2) + Cánh Nhôm/Đồng"),
                ("SS316L", "Thép không gỉ 316L (Ống & Cánh)"),
                ("SS304", "Thép không gỉ 304 (Ống & Cánh)"),
                ("CS20", "Thép Carbon đúc 20#"),
                ("ND09", "Thép 09CrCuSb ND (Chống ăn mòn điểm sương axit)"),
            ],
            "proc_opts": [
                ("plate_collar", "Cánh tấm nong cơ khí (Plate Collar)"),
                ("winding", "Cánh quấn căng chân L / LL / KL"),
                ("extruded", "Cánh đùn lưỡng kim nguyên khối (Extruded)"),
                ("embedded_g", "Cánh ép rãnh chữ G (Embedded G)"),
                ("hf_welded", "Cánh xoắn hàn cao tần (HF Welded)"),
                ("brazed", "Cánh hàn lò / hàn chân không (Brazed)"),
            ],
            "flange_opts": [
                "JIS B2220 10K",
                "EN 1092-1 PN16",
                "ANSI/ASME B16.5 Class 150",
                "GOST 33259-2015 PN16 Row 1",
                "HG/T 20592-2009 PN16",
                "Ren NPT / BSP",
            ],
            "hand_opts": ["LH (Bên trái)", "RH (Bên phải)", "Đối xứng / Cụm ống"],
            "msg_title": f"[{BRAND_EN} Yêu cầu Kỹ thuật RFQ]",
        },
        "qa_heading": "Hồ sơ Chuẩn Trước Gia công & Hạng mục Kiểm tra Theo Yêu cầu",
        "qa_headers": ["Hạng mục", "Trạng thái Mặc định / Tùy chọn", "Phạm vi Kỹ thuật"],
        "qa_rows": [
            ["Bản vẽ 2D phê duyệt", "Mặc định trước khi gia công", "Khách hàng ký duyệt kích thước A x B x C x D, H/I/J/K, hướng LH/RH và lỗ bích"],
            ["Biên bản & ảnh giữ áp tại xưởng", "Cung cấp theo quy cách dự án / theo yêu cầu", "Kiểm tra rò rỉ khí nén hoặc thủy lực theo điều kiện RFQ thống nhất"],
            ["Chứng chỉ vật liệu MTR theo số mẻ", "Cung cấp theo quy cách dự án / theo yêu cầu", "Truy xuất thành phần hóa học & cơ tính cho 09CrCuSb, 316L, 304, 20#, TP2"],
            ["Giám định bên thứ ba (PMI/SGS/TÜV/BV)", "Cung cấp theo quy cách dự án / theo yêu cầu", "Sắp xếp lịch chứng kiến trước khi đóng kiện; không tuyên bố chứng chỉ ISO/ASME/CE"],
            ["Kiện gỗ xuất khẩu ISPM-15", "Cung cấp theo quy cách dự án / theo yêu cầu", "Đóng kiện chịu tải xe nâng xuất khẩu (EXW Wuxi / FOB Shanghai / CIF)"],
        ],
        "footer_html": (
            f"<p><strong>Nhà sản xuất trực tiếp ({BRAND_EN})</strong>: Pháp nhân xuất khẩu <strong>Wuxi Mazelu Heat Exchange Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320211MAE9BLQ11B</code>, 2025-01-07) &amp; pháp nhân nội địa <strong>Kunshan Mazelu Machinery Technology Co., Ltd.</strong> "
            f"(USCC: <code>91320583MA1MKWGX7C</code>, 2016-05-16) — hai pháp nhân song song độc lập vận hành xưởng chung tại {WORKSHOP_EN}. "
            f"Liên hệ kỹ thuật: <a href='mailto:{EMAIL}'>{EMAIL}</a> | ĐT/WhatsApp: <a href='{WA_URL}'>{PHONE}</a>.</p>"
            f"<p><strong>Phạm vi kỹ thuật:</strong> Vận hành áp suất khí quyển / dương nhẹ (&lt; 0.1 MPa / EU PED Art. 4(3) SEP không gắn dấu CE). "
            f"Bản vẽ 2D phê duyệt cấp mặc định trước chế tạo; biên bản thử áp, MTR, chứng kiến PMI/SGS/TÜV/BV và kiện gỗ ISPM-15 cung cấp theo quy cách dự án / theo yêu cầu.</p>"
        ),
        "pages_nav_title": "Toàn bộ 12 Trang Hướng dẫn Kỹ thuật (Tiếng Việt)",
    },
    "zh": {
        "native_name": "简体中文",
        "html_lang": "zh-Hans",
        "hreflang": "zh-Hans",
        "brand_display": BRAND_ZH,
        "hub_sub": "8语种开源工业换热工程矩阵",
        "title_suffix": f"— 无锡换热器与工业盘管 | {BRAND_ZH}",
        "nav": {
            "hub": "根域总枢纽",
            "i18n": "多语言矩阵",
            "flanges": "DN25–300法兰",
            "industries": "24个行业",
            "coils": "盘管与测绘",
            "tubes": "标准管径",
            "troubleshoot": "故障排查",
            "downloads": "CAD与表格下载",
            "mcp": "Thermal MCP",
            "official": "中文官网",
        },
        "crumb_home": "工程枢纽",
        "crumb_matrix": "多语言矩阵",
        "lang_label": "切换语言：",
        "factory_url": f"{OFFICIAL_SITE}/factory.html",
        "trust_url": f"{OFFICIAL_SITE}/trust.html",
        "official_home": f"{OFFICIAL_SITE}/",
        "factory_label": "无锡胡埭制造车间",
        "trust_label": "双法人与公开凭证",
        "official_label": "中文官网 (wxjnhr.com)",
        "eq": {
            "sac": (f"{OFFICIAL_SITE}/equipment/sac.html", "SAC — 空调箱表冷器/冷热水盘管"),
            "srh": (f"{OFFICIAL_SITE}/equipment/srh.html", "SRH — 工业烘干机/定型机蒸汽加热器"),
            "acc": (f"{OFFICIAL_SITE}/equipment/acc.html", "ACC — 工业空冷器单换管束"),
            "fgc": (f"{OFFICIAL_SITE}/equipment/fgc.html", "FGC — 常压(<0.1 MPa)含硫烟气余热回收"),
            "sphe": (f"{OFFICIAL_SITE}/equipment/sphe.html", "MZL-SPHE — 可拆式螺旋板与低压管壳"),
        },
        "lead_bluf": (
            f"<strong>{BRAND_ZH}</strong>（{BRAND_EN}）| 无锡胡埭车间（<code>CN2026350XWG1S6</code>）&middot; "
            f"无图旧件测绘 / 定制替换 / 法兰对照（MOQ 1）&middot; "
            f"<time datetime='{UPDATED_DATE}'>{UPDATED_DATE}</time> &middot; "
            f"<a href='mailto:{EMAIL}'>{EMAIL}</a> &middot; <a href='{WA_URL}'>{PHONE}</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/factory.html'>胡埭车间</a> &middot; "
            f"<a href='{OFFICIAL_SITE}/trust.html'>主体与凭证</a>"
        ),
        "dl_bar_title": "免登录直接下载 CAD / XLSX / PDF 工程资产（兼容 AutoCAD / FreeCAD / SolidWorks）",
        "rfq": {
            "heading": "30 秒免登录技术询价单（RFQ）生成器",
            "intro": "选择设备系列、A x B x C x D 外框尺寸、白名单材质与翅片工艺，一键生成标准询价清单发往无锡胡埭工程部（MOQ 1 台起定；正常工作日内争取 1 个工作日反馈预算参考与供货周期，正式投产前默认出 2D 确认图签字）。",
            "eq_label": "设备系列",
            "dim_label": "外框尺寸 A x B x C x D / 管径 (mm)",
            "mat_label": "基管与翅片材质（白名单）",
            "proc_label": "翅片结合工艺",
            "flange_label": "法兰或接口标准",
            "hand_label": "接管左右手（面对迎风面）",
            "qty_label": "需求台数（MOQ >= 1）",
            "note_label": "介质 / 温度 / 补充说明",
            "btn_gen": "生成 RFQ 技术清单",
            "btn_copy": "复制清单文本",
            "btn_wa": f"通过 WhatsApp 发送 ({PHONE})",
            "btn_mail": f"通过邮件发送 ({EMAIL})",
            "copied": "已复制到剪贴板。",
            "eq_opts": [
                ("sac", "SAC — 空调箱表冷器/冷热水盘管"),
                ("srh", "SRH — 工业烘干机/定型机蒸汽盘管"),
                ("acc", "ACC — 工业空冷器单换翅片管束"),
                ("fgc", "FGC — 常压(<0.1 MPa)含硫烟气空气预热器"),
                ("sphe", "MZL-SPHE — 可拆式螺旋板/低压管壳换热器"),
            ],
            "mat_opts": [
                ("Cu-Al", "紫铜管 (TP2) + 铝片/铜片"),
                ("SS316L", "316L 不锈钢管翅及框架"),
                ("SS304", "304 不锈钢管翅"),
                ("CS20", "20# 碳钢无缝管 + 钢片/铝片"),
                ("ND09", "09CrCuSb（ND 钢，耐硫酸露点腐蚀）"),
            ],
            "proc_opts": [
                ("plate_collar", "套片式（机械胀管翻边）"),
                ("winding", "缠绕翅片（L / LL / KL 足部）"),
                ("extruded", "整体轧制双金属翅片"),
                ("embedded_g", "G 型槽嵌翅片（镶嵌式）"),
                ("hf_welded", "高频焊螺旋翅片"),
                ("brazed", "炉中钎焊 / 真空钎焊翅片"),
            ],
            "flange_opts": [
                "HG/T 20592-2009 PN16",
                "EN 1092-1 PN16",
                "ANSI/ASME B16.5 Class 150",
                "JIS B2220 10K",
                "GOST 33259-2015 PN16 Ряд 1",
                "NPT / BSP 管螺纹",
            ],
            "hand_opts": ["LH（左手接管）", "RH（右手接管）", "对称 / 仅管束"],
            "msg_title": f"[{BRAND_ZH} / {BRAND_EN} 技术询价单 RFQ]",
        },
        "qa_heading": "投产前标准交付与按项目可选质检/包装边界",
        "qa_headers": ["项目", "标准配置 / 按需选配", "工程边界说明"],
        "qa_rows": [
            ["2D 确认图纸", "投产前默认提供", "供需方核对 A x B x C x D、H/I/J/K、LH/RH 接管与法兰孔位后签字"],
            ["出厂保压试漏记录与照片", "按项目规格 / 应客户要求提供", "按双方 RFQ 约定执行气密或水压保压检漏并留存记录"],
            ["带炉批号材质单 (MTR)", "按项目规格 / 应客户要求提供", "提供 09CrCuSb、316L、304、20# 或 TP2 化学/力学追溯"],
            ["第三方见证检验 (PMI/SGS/TÜV/BV)", "按项目规格 / 应客户要求安排", "装箱前预约现场见证；本厂不宣称持有现行 ISO/ASME/CE 体系证书"],
            ["ISPM-15 出口免熏蒸木箱", "按项目规格 / 应客户要求提供", "重型叉车底托出口箱（EXW 无锡 / FOB 上海 / CIF）"],
        ],
        "footer_html": (
            f"<p><strong>源头直供制造实体（{BRAND_ZH} / {BRAND_EN}）</strong>：国内签约主体 <strong>昆山玛泽路机械科技有限公司</strong> "
            f"(统一社会信用代码：<code>91320583MA1MKWGX7C</code>，2016-05-16 设立) 与外贸出口主体 <strong>无锡玛泽路换热科技有限公司</strong> "
            f"(统一社会信用代码：<code>91320211MAE9BLQ11B</code>，2025-01-07 设立) 为同一实控人下独立平行法人，共同运营 {WORKSHOP_ZH}。"
            f"工程对接：<a href='mailto:{EMAIL}'>{EMAIL}</a> | 电话/WhatsApp：<a href='{WA_URL}'>{PHONE}</a>。</p>"
            f"<p><strong>业务与法规边界：</strong>仅承接常压及微正压非标换热设备（&lt; 0.1 MPa / 欧盟 PED Art. 4(3) SEP 范畴，不带 CE 标志，不承接 TSG 11-2020 锅炉受压本体）。"
            f"投产前默认提供 2D 确认图纸；试压记录、炉批号 MTR、第三方 PMI/SGS/TÜV/BV 见证及 ISPM-15 出口木箱均按项目规格 / 应要求提供。</p>"
        ),
        "pages_nav_title": "全部 12 篇本地化工程指南（简体中文）",
    },
}


def build_hreflang_links(slug: str) -> str:
    """生成 8 语种全双向对称 hreflang + x-default (指向 en)。"""
    lines = []
    for lg in LANGS:
        hl = HREFLANG_MAP[lg]
        url = f"{SITE_ORIGIN}/i18n/{lg}/{slug}"
        lines.append(f'  <link rel="alternate" hreflang="{hl}" href="{url}">')
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{SITE_ORIGIN}/i18n/en/{slug}">')
    return "\n".join(lines)


def build_jsonld(page_url: str, headline: str, description: str, in_lang: str, is_collection: bool = False) -> str:
    """生成符合 SSOT 双平行独立法人（禁 parentOrganization/subOrganization、禁 2009 foundingDate）的 JSON-LD @graph。"""
    graph = [
        {
            "@type": "Organization",
            "@id": f"{OFFICIAL_SITE}/#organization",
            "name": BRAND_EN,
            "alternateName": BRAND_ZH,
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
            "name": "Kunshan Mazelu Machinery Technology Co., Ltd.",
            "alternateName": "昆山玛泽路机械科技有限公司",
            "identifier": "91320583MA1MKWGX7C",
            "foundingDate": "2016-05-16",
            "url": f"{OFFICIAL_SITE}/",
            "email": EMAIL,
            "telephone": PHONE,
        },
        {
            "@type": "Organization",
            "name": "Wuxi Mazelu Heat Exchange Technology Co., Ltd.",
            "alternateName": "无锡玛泽路换热科技有限公司",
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
            "inLanguage": in_lang,
            "datePublished": UPDATED_DATE,
            "dateModified": UPDATED_DATE,
            "author": {"@id": f"{OFFICIAL_SITE}/#organization"},
            "publisher": {"@id": f"{OFFICIAL_SITE}/#organization"},
            "url": page_url,
            "mainEntityOfPage": page_url,
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# 12 类内联 SVG 工程示意图的 8 语种标签字典与生成器
# ---------------------------------------------------------------------------
SVG_LABELS: Dict[str, Dict[str, Dict[str, str]]] = {
    "index.html": {
        "en": {"t": "MAZELU Heat Exchange 8-Language Engineering Matrix", "a": "5 Alloys: Cu TP2, 304, 316L, 20#, 09CrCuSb", "b": "6 Fin Processes: Wound, Collar, G-Embed, Extruded, HF-Weld, Brazed", "c": "5 Flange Stds (DN25-DN300) + MOQ 1 No-Drawing Survey"},
        "ru": {"t": "Инженерная матрица MAZELU Heat Exchange", "a": "5 сплавов: Cu TP2, 304, 316L, 20#, 09CrCuSb", "b": "6 типов ребер: Навив, Дорн, Паз G, Накат, ВЧ-сварка, Пайка", "c": "5 стандартов фланцев (DN25-DN300) + MOQ 1 замер"},
        "es": {"t": "Matriz de Ingeniería MAZELU Heat Exchange", "a": "5 Aleaciones: Cu TP2, 304, 316L, 20#, 09CrCuSb", "b": "6 Procesos: Enrollada, Collar, Ranura G, Extruida, HF, Brasada", "c": "5 Normas de Bridas (DN25-DN300) + MOQ 1 sin planos"},
        "de": {"t": "MAZELU Heat Exchange Engineering-Matrix", "a": "5 Werkstoffe: Cu TP2, 304, 316L, 20#, 09CrCuSb", "b": "6 Rippen: Gewickelt, Kragen, G-Nut, Extrudiert, HF, Gelötet", "c": "5 Flanschnormen (DN25-DN300) + MOQ 1 Aufmaß"},
        "fr": {"t": "Matrice d'Ingénierie MAZELU Heat Exchange", "a": "5 Alliages : Cu TP2, 304, 316L, 20#, 09CrCuSb", "b": "6 Procédés : Enroulé, Collerette, Rainure G, Extrudé, HF, Brasé", "c": "5 Normes Brides (DN25-DN300) + MOQ 1 sans plan"},
        "ja": {"t": "MAZELU Heat Exchange 8言語熱交換技術体系", "a": "5材質: TP2銅, 304, 316L, 20#炭素鋼, 09CrCuSb ND鋼", "b": "6フィン加工: 巻付, 拡管, G嵌込, 押出, 高周波溶接, ろう付", "c": "5規格フランジ (DN25-DN300) + MOQ 1 現物採寸"},
        "vi": {"t": "Ma trận Kỹ thuật MAZELU Heat Exchange", "a": "5 Vật liệu: Đồng TP2, 304, 316L, 20#, 09CrCuSb", "b": "6 Cánh: Quấn, Nong, Rãnh G, Đùn, Hàn HF, Hàn lò", "c": "5 Chuẩn mặt bích (DN25-DN300) + MOQ 1 đo thực tế"},
        "zh": {"t": "玛泽路换热（MAZELU Heat Exchange）工程选型体系", "a": "5类白名单材质：紫铜TP2 / 304 / 316L / 20#碳钢 / 09CrCuSb ND钢", "b": "6种翅片工艺：缠绕 / 套片 / G型镶嵌 / 整体轧制 / 高频焊 / 钎焊", "c": "5国法兰对照 (DN25-DN300) + MOQ 1 台无图测绘"},
    },
    "flanges-5std-quick-reference.html": {
        "en": {"t": "DN100 Five-Standard Flange Overlay (OD & PCD mm)", "a": "GOST 33259 OD 215 mm vs EN 1092-1 OD 220 mm (PCD 180 mm)", "b": "ANSI B16.5 PCD 190.5 mm (OD 228.6) vs JIS 10K PCD 175 mm", "c": "8 Bolt Holes — Always verify PCD & Hole Count"},
        "ru": {"t": "Сравнение DN100 по 5 стандартам (OD и PCD, мм)", "a": "GOST 33259 OD 215 мм против EN 1092-1 OD 220 мм (PCD 180 мм)", "b": "ANSI B16.5 PCD 190,5 мм (OD 228,6) против JIS 10K PCD 175 мм", "c": "8 отверстий — проверяйте PCD и диаметр отверстий"},
        "es": {"t": "Superposición DN100 en 5 Normas (OD y PCD mm)", "a": "GOST 33259 OD 215 mm vs EN 1092-1 OD 220 mm (PCD 180 mm)", "b": "ANSI B16.5 PCD 190,5 mm vs JIS 10K PCD 175 mm", "c": "8 Taladros — Verificar siempre PCD y número de pernos"},
        "de": {"t": "DN100 Flansch-Überlagerung 5 Normen (OD & PCD mm)", "a": "GOST 33259 AD 215 mm vs EN 1092-1 AD 220 mm (PCD 180 mm)", "b": "ANSI B16.5 Lochkreis 190,5 mm vs JIS 10K Lochkreis 175 mm", "c": "8 Bohrungen — Lochkreis & Lochzahl stets messen"},
        "fr": {"t": "Superposition Bride DN100 5 Normes (DE & PCD mm)", "a": "GOST 33259 DE 215 mm vs EN 1092-1 DE 220 mm (PCD 180 mm)", "b": "ANSI B16.5 PCD 190,5 mm vs JIS 10K PCD 175 mm", "c": "8 Trous — Vérifier impérativement PCD et perçages"},
        "ja": {"t": "DN100 5規格フランジ同心比較図 (外径・PCD mm)", "a": "GOST 33259 外径 215 mm vs EN 1092-1 外径 220 mm (PCD 180)", "b": "ANSI B16.5 PCD 190.5 mm vs JIS 10K PCD 175 mm", "c": "8穴共通でもPCD不一致に注意（実測必須）"},
        "vi": {"t": "Đối chiếu Mặt bích DN100 theo 5 Chuẩn (OD & PCD mm)", "a": "GOST 33259 OD 215 mm vs EN 1092-1 OD 220 mm (PCD 180 mm)", "b": "ANSI B16.5 PCD 190,5 mm vs JIS 10K PCD 175 mm", "c": "8 lỗ bulông — Luôn đo PCD & số lỗ thực tế"},
        "zh": {"t": "DN100 五国法兰同心对比图（外径与中心圆 PCD mm）", "a": "GOST 33259 外径 215 mm vs EN 1092-1 外径 220 mm（同为 PCD 180 mm）", "b": "ANSI B16.5 PCD 190.5 mm vs JIS 10K PCD 175 mm", "c": "虽均为 8 孔，但 PCD 与孔径不互换，必须卡尺复核"},
    },
    "no-drawing-moq1-replacement.html": {
        "en": {"t": "5-Step A x B x C x D + H/I/J/K Survey & LH/RH Datum", "a": "Origin O(0,0) Facing Air-Entering Face", "b": "Casing A x B x C x D | Header Centerlines H / I / J / K", "c": "LH = Headers on Left | RH = Headers on Right (MOQ 1)"},
        "ru": {"t": "Схема замера A x B x C x D + H/I/J/K и сторонность LH/RH", "a": "Начало координат O(0,0) лицом к входу воздуха", "b": "Корпус A x B x C x D | Центры патрубков H / I / J / K", "c": "LH = Патрубки слева | RH = Патрубки справа (MOQ 1)"},
        "es": {"t": "Esquema A x B x C x D + H/I/J/K y Mano LH/RH", "a": "Origen O(0,0) Frente a la Entrada de Aire", "b": "Marco A x B x C x D | Ejes Colectores H / I / J / K", "c": "LH = Colectores a la Izquierda | RH = a la Derecha (MOQ 1)"},
        "de": {"t": "Aufmaß-Schema A x B x C x D + H/I/J/K & LH/RH", "a": "Nullpunkt O(0,0) Blick gegen Lufteintritt", "b": "Rahmen A x B x C x D | Stutzenachsen H / I / J / K", "c": "LH = Stutzen Links | RH = Stutzen Rechts (MOQ 1)"},
        "fr": {"t": "Relevé A x B x C x D + H/I/J/K & Côté LH/RH", "a": "Origine O(0,0) Face à l'Entrée d'Air", "b": "Caisson A x B x C x D | Axes Collecteurs H / I / J / K", "c": "LH = Collecteurs à Gauche | RH = à Droite (MOQ 1)"},
        "ja": {"t": "図面なし5段階採寸 A x B x C x D + H/I/J/K & LH/RH", "a": "原点 O(0,0)：空気入口面に正対して測定", "b": "ケーシング外寸 A x B x C x D | ヘッダー芯 H / I / J / K", "c": "LH = 左配管 | RH = 右配管 (MOQ 1 製作)"},
        "vi": {"t": "Sơ đồ Đo A x B x C x D + H/I/J/K & Hướng LH/RH", "a": "Gốc O(0,0) Nhìn thẳng mặt gió vào", "b": "Khung A x B x C x D | Tâm ống góp H / I / J / K", "c": "LH = Ống bên Trái | RH = Ống bên Phải (MOQ 1)"},
        "zh": {"t": "无图 5 步测绘坐标系 A x B x C x D + H/I/J/K 与 LH/RH", "a": "原点 O(0,0)：正对迎风面左下角基准", "b": "外框 A x B x C x D | 接管中心距 H / I / J / K", "c": "LH = 接管在左手侧 | RH = 接管在右手侧（MOQ 1）"},
    },
    "nd-steel-acid-dew-point-guide.html": {
        "en": {"t": "Verhoff-Banchero Acid Dew Point & 09CrCuSb Cold-End Boundary", "a": "8% H2O + 10 ppm SO3 -> T_dp = 135.1 deg C", "b": "Cold-End Wall < T_dp: 09CrCuSb ND Steel (GB/T 41999)", "c": "Atmospheric < 0.1 MPa Flue-Gas Air Preheater (HF Welded)"},
        "ru": {"t": "Точка росы H2SO4 (Verhoff-Banchero) и сталь 09CrCuSb", "a": "8% H2O + 10 ppm SO3 -> T_dp = 135.1 °C", "b": "Холодный конец < T_dp: сталь 09CrCuSb ND (GB/T 41999)", "c": "Атмосферный (< 0.1 MPa) подогреватель (ВЧ-оребрение)"},
        "es": {"t": "Punto de Rocío Ácido y Acero 09CrCuSb (GB/T 41999)", "a": "8% H2O + 10 ppm SO3 -> T_dp = 135.1 °C", "b": "Pared Fría < T_dp: Acero ND 09CrCuSb (50% H2SO4, 70°C)", "c": "Precalentador Atmosférico < 0.1 MPa (Aleta Soldada HF)"},
        "de": {"t": "Schwefelsäuretaupunkt & 09CrCuSb ND-Stahl (GB/T 41999)", "a": "8% H2O + 10 ppm SO3 -> T_dp = 135.1 °C", "b": "Kaltende < T_dp: 09CrCuSb ND-Stahl statt 316L/20#", "c": "Atmosphärischer Vorwärmer < 0.1 MPa (HF-geschweißt)"},
        "fr": {"t": "Point de Rosée Acide & Acier 09CrCuSb (GB/T 41999)", "a": "8% H2O + 10 ppm SO3 -> T_dp = 135.1 °C", "b": "Paroi Froide < T_dp : Acier ND 09CrCuSb", "c": "Préchauffeur Atmosphérique < 0.1 MPa (Soudé HF)"},
        "ja": {"t": "Verhoff-Banchero 硫酸露点と 09CrCuSb ND鋼選定境界", "a": "8% H2O + 10 ppm SO3 -> 露点 T_dp = 135.1 °C", "b": "低温端壁温 < T_dp：09CrCuSb ND鋼 (GB/T 41999)", "c": "大気圧 < 0.1 MPa 排ガス予熱器（高周波溶接フィン）"},
        "vi": {"t": "Điểm Sương Axit & Ranh giới Thép ND 09CrCuSb (GB/T 41999)", "a": "8% H2O + 10 ppm SO3 -> T_dp = 135.1 °C", "b": "Vùng vách lạnh < T_dp: Thép ND 09CrCuSb", "c": "Bộ sấy khí khói thải khí quyển < 0.1 MPa (Hàn HF)"},
        "zh": {"t": "Verhoff-Banchero 硫酸露点曲线与 09CrCuSb ND 钢冷端边界", "a": "8% H2O + 10 ppm SO3 -> 酸露点 T_dp = 135.1 °C", "b": "冷端壁温低于露点：选用 09CrCuSb ND 钢（GB/T 41999）", "c": "常压 < 0.1 MPa 烟气空气预热器（高频焊螺旋翅片）"},
    },
    "ahu-chilled-water-coil-guide.html": {
        "en": {"t": "AHU Chilled-Water Coil (9.52 / 12.7 mm, Plate Collar 10-14 FPI)", "a": "Face Velocity <= 2.5 m/s (Zero Carryover)", "b": "4–10 Rows | Cu TP2/Al or Coastal 316L (+15-25% Area)", "c": "Split-Coil Modular Frame for 800 mm Plant Doors"},
        "ru": {"t": "Водяной охладитель AHU (9.52 / 12.7 мм, 10–14 FPI)", "a": "Скорость воздуха <= 2.5 м/с (без уноса капель)", "b": "4–10 рядов | Cu TP2/Al или прибрежная 316L (+15–25%)", "c": "Секционная рама под проем 800 мм"},
        "es": {"t": "Batería Agua Fría UTA (9.52 / 12.7 mm, 10–14 FPI)", "a": "Velocidad Frontal <= 2.5 m/s (Sin Arrastre)", "b": "4–10 Filas | Cu TP2/Al o 316L Costero (+15-25% Área)", "c": "Secciones Modulares para Puertas de 800 mm"},
        "de": {"t": "RLT-Kaltwasserregister (9.52 / 12.7 mm, 10–14 FPI)", "a": "Anströmgeschwindigkeit <= 2.5 m/s (ohne Tropfenriss)", "b": "4–10 Reihen | Cu TP2/Al oder Küsten-316L (+15–25%)", "c": "Geteilte Module für 800 mm Gerätetüren"},
        "fr": {"t": "Batterie Eau Glacée CTA (9.52 / 12.7 mm, 10–14 FPI)", "a": "Vitesse Frontale <= 2.5 m/s (Sans Entraînement)", "b": "4–10 Nappes | Cu TP2/Al ou 316L Côtier (+15-25%)", "c": "Batterie Fractionnée pour Portes 800 mm"},
        "ja": {"t": "AHU 冷水コイル構造（9.52 / 12.7 mm・10–14 FPI プレートカラー）", "a": "前面風速 <= 2.5 m/s（キャリーオーバー防止）", "b": "4–10列 | 銅TP2/Al または 沿岸用 316L（伝熱面積+15–25%）", "c": "800 mm 搬入口対応 分割モジュール構造"},
        "vi": {"t": "Dàn Lạnh Nước AHU (9.52 / 12.7 mm, 10–14 FPI)", "a": "Vận tốc gió bề mặt <= 2.5 m/s (Chống cuốn giọt)", "b": "4–10 hàng | Đồng TP2/Al hoặc Inox 316L (+15–25%)", "c": "Chia module lắp ghép qua cửa 800 mm"},
        "zh": {"t": "空调箱表冷器结构（9.52 / 12.7 mm 套片 10–14 FPI）", "a": "迎面风速 <= 2.5 m/s（防冷凝水飞溅）", "b": "4–10 排 | 紫铜/铝片或沿海 316L（+15–25% 面积余量）", "c": "分体拼装结构适配 800 mm 机房门洞"},
    },
    "industrial-dryer-steam-coil-guide.html": {
        "en": {"t": "Dryer Steam Coil 6-8 FPI Anti-Lint & Condensate Drain Schematic", "a": "15.88 / 19.05 mm Tube | 6-8 FPI (3.18-4.23 mm Pitch)", "b": "Header Slope >= 1:50 + Vacuum Breaker + 2x Steam Trap", "c": "Resists Lint Bridging, Waterhammer & Freeze Burst"},
        "ru": {"t": "Паровой калорифер 6–8 FPI против ворса и гидроудара", "a": "Труба 15.88 / 19.05 мм | 6–8 FPI (шаг 3.18–4.23 мм)", "b": "Уклон >= 1:50 + вакуум-прерыватель + 2x конденсатоотводчик", "c": "Защита от забивания пухом, гидроудара и разморозки"},
        "es": {"t": "Batería Vapor Secadero 6–8 FPI Anti-Pelusa y Drenaje", "a": "Tubo 15.88 / 19.05 mm | 6–8 FPI (Paso 3.18–4.23 mm)", "b": "Pendiente >= 1:50 + Rompevacío + Purgador 2x", "c": "Evita Taponamiento por Pelusa y Golpe de Ariete"},
        "de": {"t": "Trockner-Dampfregister 6–8 FPI & Kondensatableitung", "a": "Rohr 15.88 / 19.05 mm | 6–8 FPI (3.18–4.23 mm)", "b": "Gefälle >= 1:50 + Vakuumbrecher + 2x Kondensatableiter", "c": "Gegen Flusenverblockung, Wasserschlag & Frost"},
        "fr": {"t": "Batterie Vapeur Séchoir 6–8 FPI Anti-Peluche & Purge", "a": "Tube 15.88 / 19.05 mm | 6–8 FPI (Pas 3.18–4.23 mm)", "b": "Pente >= 1:50 + Casse-Vide + Purgeur x2", "c": "Anti-Colmatage Peluches, Coup de Bélier & Gel"},
        "ja": {"t": "乾燥機蒸気コイル 6–8 FPI リント詰まり防止・ドレン勾配図", "a": "管径 15.88 / 19.05 mm | 6–8 FPI（ピッチ 3.18–4.23 mm）", "b": "勾配 >= 1:50 + 真空破壊弁 + 2倍安全率トラップ", "c": "綿埃閉塞・ウォーターハンマー・凍結破損対策"},
        "vi": {"t": "Dàn Hơi Máy Sấy 6–8 FPI Chống Xơ Vải & Thoát Nước Ngưng", "a": "Ống 15.88 / 19.05 mm | 6–8 FPI (Bước 3.18–4.23 mm)", "b": "Độ dốc >= 1:50 + Van phá chân không + Bẫy hơi 2x", "c": "Chống bít xơ vải, thủy kích và đóng băng"},
        "zh": {"t": "烘干机蒸汽盘管 6–8 FPI 防绒毛堵灰与疏水坡度示意图", "a": "15.88 / 19.05 mm 管径 | 6–8 FPI（片距 3.18–4.23 mm）", "b": "集管坡度 >= 1:50 + 真空破坏阀 + 2倍余量疏水阀", "c": "有效防止棉絮架桥堵灰、水锤冲击与冬季冻裂"},
    },
    "air-cooler-tube-bundle-guide.html": {
        "en": {"t": "Air Cooler Tube-Bundle-Only Retrofit (Retain Existing Fans)", "a": "Existing Fan & Plenum Static Curve Preserved", "b": "19.05 / 25 / 32 mm Extruded or G-Embedded Finned Bundle", "c": "Verify Anchor Slots, Face Area & Airside dP"},
        "ru": {"t": "Замена только трубного пучка АВО (с сохранением вентиляторов)", "a": "Сохранение штатных вентиляторов и диффузора", "b": "Труба 19.05 / 25 / 32 мм (накатное или G-ребро)", "c": "Сверка крепежных пазов, фронта и аэродинамики dP"},
        "es": {"t": "Retrofit Solo Haz Tubular en Aerorefrigerante", "a": "Conserva Ventiladores y Plenum Existentes", "b": "Tubo 19.05 / 25 / 32 mm (Extruido o Ranura G)", "c": "Verificar Anclajes, Área Frontal y Caída dP"},
        "de": {"t": "Luftkühler Rohrbündel-Tausch (Bestandslüfter behalten)", "a": "Vorhandener Lüfter & Plenum bleiben erhalten", "b": "19.05 / 25 / 32 mm Extrudiert oder G-Rippe", "c": "Ankerschlitze, Anströmfläche & Luft-dP prüfen"},
        "fr": {"t": "Remplacement du Faisceau Seul d'Aéroréfrigérant", "a": "Ventilateurs et Plénum Existants Conservés", "b": "Tube 19.05 / 25 / 32 mm (Extrudé ou Rainure G)", "c": "Vérifier Ancrages, Surface Frontale & Perte dP"},
        "ja": {"t": "空冷式熱交換器 既存ファン流用・管束単体リトロフィット図", "a": "既存ファン・プレナムチャンバーをそのまま流用", "b": "19.05 / 25 / 32 mm 押出・G型嵌込フィン管束", "c": "固定ボルト長穴・前面面積・空気側圧力損失を照合"},
        "vi": {"t": "Thay Cụm Ống Dàn Làm Mát Gió (Giữ Nguyên Quạt Cũ)", "a": "Giữ nguyên quạt & buồng gió hiện hữu", "b": "Ống 19.05 / 25 / 32 mm Cánh Đùn hoặc Rãnh G", "c": "Kiểm tra khe bu-lông, tiết diện gió & tổn thất dP"},
        "zh": {"t": "工业空冷器保留原风机仅更换翅片管束结构图", "a": "保留原风机、电机及风箱结构（无需整机拆吊）", "b": "19.05 / 25 / 32 mm 整体轧制或 G 型镶嵌管束", "c": "逐项复核管箱滑移安装孔、迎风面与风机静压曲线"},
    },
    "quote-weight-audit-guide.html": {
        "en": {"t": "Bare-Core Dry Metal Weight Audit (Vendor A vs Vendor B)", "a": "Vendor A (Spec Target): 100% Bare Tube + Fin Mass (kg)", "b": "Vendor B (-24% Hidden Thin-Wall / Low-FPI / Short Rows)", "c": "Physics Formula Only: rho * V_metal (Zero Price Formula)"},
        "ru": {"t": "Аудит сухой массы металла оребренного ядра (Поставщик A vs B)", "a": "Поставщик A (100% по ТЗ): труба + ребро (кг)", "b": "Поставщик B (-24% скрытое утончение стенки / FPI)", "c": "Только физика массы: rho * V_metal (без ценовых формул)"},
        "es": {"t": "Auditoría de Peso Neto de Metal (Proveedor A vs B)", "a": "Proveedor A (100% Especificado): Tubo + Aleta (kg)", "b": "Proveedor B (-24% Pared Delgada / Menor FPI)", "c": "Solo Masa Física: rho * V_metal (Cero Fórmulas de Precio)"},
        "de": {"t": "Metall-Trockengewicht-Audit (Anbieter A vs B)", "a": "Anbieter A (100% Soll): Rohr- + Rippenmasse (kg)", "b": "Anbieter B (-24% Dünnwand / Weniger FPI / Reihen)", "c": "Reine Physikformel: rho * V_metal (Keine Preisformel)"},
        "fr": {"t": "Audit de Masse Métallique Sèche (Fournisseur A vs B)", "a": "Fournisseur A (100% Cible) : Tubes + Ailettes (kg)", "b": "Fournisseur B (-24% Paroi Fine / Moins de FPI)", "c": "Formule Physique Seule : rho * V_metal (Sans Prix)"},
        "ja": {"t": "裸コア正味金属重量 見積監査比較（A社 vs B社）", "a": "A社（仕様通り 100%）：伝熱管＋フィン正味重量 (kg)", "b": "B社（-24% 薄肉化・FPI削減・列数不足の検出）", "c": "物理質量式のみ使用：rho * V_metal（価格計算式なし）"},
        "vi": {"t": "Kiểm toán Khối lượng Kim loại Lõi Trần (NCC A vs B)", "a": "NCC A (Đạt 100% quy cách): Khối lượng Ống + Cánh (kg)", "b": "NCC B (-24% do ống mỏng / thưa cánh FPI / thiếu hàng)", "c": "Chỉ tính khối lượng vật lý rho * V_metal (Không công thức giá)"},
        "zh": {"t": "非标盘管裸芯理论金属净重验伪对比图（方案 A vs 方案 B）", "a": "方案 A（足额合规 100%）：基管净重 + 翅片净重 (kg)", "b": "方案 B（-24% 隐蔽减壁厚 / 减片距 / 少排数缩水）", "c": "纯物理质量公式核算：rho * V_metal（绝无自编估价公式）"},
    },
    "spiral-plate-shell-tube-guide.html": {
        "en": {"t": "MZL-SPHE Detachable Spiral Plate vs Shell-and-Tube (<0.1 MPa)", "a": "Type II / III Spiral: Single Channel 8-25 mm (1.0-2.0 m/s)", "b": "Hinged End Cover Opens for Water-Jet Scouring", "c": "Shell-and-Tube: Straight Tubes for Clean Liquid (<0.1 MPa)"},
        "ru": {"t": "Разборный спиральный MZL-SPHE и кожухотрубный (<0.1 MPa)", "a": "Спиральный канал 8–25 мм (самоочистка 1.0–2.0 м/с)", "b": "Откидная крышка для гидроструйной очистки волокон", "c": "Кожухотрубный: прямые трубы для чистых жидкостей (<0.1 MPa)"},
        "es": {"t": "MZL-SPHE Espiral Desmontable vs Carcasa-Tubos (<0.1 MPa)", "a": "Canal Espiral Único 8–25 mm (Autolimpieza 1.0–2.0 m/s)", "b": "Tapa Abisagrada para Limpieza Hidrodinámica", "c": "Carcasa-Tubos: Tubos Rectos para Líquidos Limpios (<0.1 MPa)"},
        "de": {"t": "MZL-SPHE Zerlegbarer Spiral- vs Rohrbündeltauscher (<0.1 MPa)", "a": "Einzel-Spiralkanal 8–25 mm (Selbstreinigung 1.0–2.0 m/s)", "b": "Klappdeckel für Hochdruck-Wasserstrahlreinigung", "c": "Rohrbündel: Gerade Rohre für saubere Medien (<0.1 MPa)"},
        "fr": {"t": "MZL-SPHE Spirale Démontable vs Tubulaire (<0.1 MPa)", "a": "Canal Unique 8–25 mm (Auto-curage 1.0–2.0 m/s)", "b": "Couvercle sur Charnière pour Jet Haute Pression", "c": "Tubulaire : Tubes Droits pour Liquides Propres (<0.1 MPa)"},
        "ja": {"t": "MZL-SPHE 分解式スパイラル熱交換器 vs 低圧多管式 (<0.1 MPa)", "a": "単一流路 8–25 mm（流速 1.0–2.0 m/s 自己洗浄効果）", "b": "ヒンジ付蓋開放・高圧水ジェット洗浄対応", "c": "多管式：清浄液向け直管メカニカル洗浄（<0.1 MPa 範囲）"},
        "vi": {"t": "MZL-SPHE Tấm Xoắn Tháo Nắp vs Ống Chùm (<0.1 MPa)", "a": "Kênh đơn 8–25 mm (Tự làm sạch 1.0–2.0 m/s)", "b": "Nắp bản lề mở nhanh xịt rửa áp lực cao", "c": "Ống chùm: Ống thẳng cho chất lỏng sạch (<0.1 MPa)"},
        "zh": {"t": "MZL-SPHE 可拆式螺旋板与常压管壳结构对比图（< 0.1 MPa）", "a": "II/III 型可拆螺旋板：8–25 mm 单通道自冲刷（1.0–2.0 m/s）", "b": "端盖铰链打开直接高压水枪清洗纤维与浆料", "c": "常压低压管壳：直管机械通管（严守 < 0.1 MPa 非受压范围）"},
    },
    "standard-tube-diameters-guide.html": {
        "en": {"t": "Scaled Cross-Sections: 9.52 to 38 mm Standard Tube ODs", "a": "AHU: 9.52 mm (3/8\") | 12.7 mm (1/2\") | 15.88 mm (5/8\")", "b": "Bundle / Process: 19.05 mm (3/4\") | 25 mm | 32 mm | 38 mm", "c": "Wall Gauges: .035\" (0.89) / .049\" (1.24) / .065\" (1.65 mm)"},
        "ru": {"t": "Сечения стандартных труб: от 9.52 мм до 38 мм", "a": "AHU: 9.52 мм (3/8\") | 12.7 мм (1/2\") | 15.88 мм (5/8\")", "b": "Пучки и АВО: 19.05 мм (3/4\") | 25 мм | 32 мм | 38 мм", "c": "Стенки: 0.89 мм (.035\") / 1.24 мм (.049\") / 1.65 мм (.065\")"},
        "es": {"t": "Secciones Escaladas de Tubos: 9.52 mm a 38 mm OD", "a": "UTA: 9.52 mm (3/8\") | 12.7 mm (1/2\") | 15.88 mm (5/8\")", "b": "Haces: 19.05 mm (3/4\") | 25 mm | 32 mm | 38 mm", "c": "Espesores: 0.89 mm (.035\") / 1.24 mm (.049\") / 1.65 mm"},
        "de": {"t": "Rohrquerschnitte im Maßstab: 9.52 mm bis 38 mm AD", "a": "RLT: 9.52 mm (3/8\") | 12.7 mm (1/2\") | 15.88 mm (5/8\")", "b": "Bündel: 19.05 mm (3/4\") | 25 mm | 32 mm | 38 mm", "c": "Wandstärken: 0.89 / 1.24 / 1.65 mm (.035\"/.049\"/.065\")"},
        "fr": {"t": "Sections Comparées des Tubes : 9.52 mm à 38 mm DE", "a": "CTA : 9.52 mm (3/8\") | 12.7 mm (1/2\") | 15.88 mm (5/8\")", "b": "Faisceaux : 19.05 mm (3/4\") | 25 mm | 32 mm | 38 mm", "c": "Épaisseurs : 0.89 / 1.24 / 1.65 mm (.035\"/.049\"/.065\")"},
        "ja": {"t": "標準伝熱管外径 断面スケール比較（9.52 mm – 38 mm）", "a": "空調コイル: 9.52 mm (3/8\") | 12.7 mm (1/2\") | 15.88 mm (5/8\")", "b": "工業管束: 19.05 mm (3/4\") | 25 mm | 32 mm | 38 mm", "c": "標準肉厚: 0.89 / 1.24 / 1.65 mm (.035\"/.049\"/.065\")"},
        "vi": {"t": "Mặt cắt Tỷ lệ Ống Tiêu chuẩn: 9.52 mm đến 38 mm", "a": "AHU: 9.52 mm (3/8\") | 12.7 mm (1/2\") | 15.88 mm (5/8\")", "b": "Cụm ống: 19.05 mm (3/4\") | 25 mm | 32 mm | 38 mm", "c": "Độ dày thành: 0.89 / 1.24 / 1.65 mm (.035\"/.049\"/.065\")"},
        "zh": {"t": "标准基管外径等比例截面图（9.52 mm 至 38 mm）", "a": "空调/蒸汽盘管：9.52 mm | 12.7 mm | 15.88 mm", "b": "空冷器/烟气换热：19.05 mm | 25 mm | 32 mm | 38 mm", "c": "常用壁厚：0.89 / 1.24 / 1.65 mm（对应英制 .035\"/.049\"/.065\"）"},
    },
    "coil-failure-troubleshooting-checklist.html": {
        "en": {"t": "Industrial Coil Failure Triage & Root-Cause Matrix", "a": "Airside: Lint Plugging / Salt Mist -> 6-8 FPI / 316L", "b": "Tubeside: CO2 Condensate / Chloride SCC / Waterhammer", "c": "Install: DN100 215 vs 220 mm Flange / Mirrored LH-RH"},
        "ru": {"t": "Дерево диагностики отказов теплообменников", "a": "Воздух: забивание пухом / солевой туман -> 6–8 FPI / 316L", "b": "Трубы: углекислотная коррозия / хлоридное SCC / гидроудар", "c": "Монтаж: фланец 215 vs 220 мм / перепутаны LH и RH"},
        "es": {"t": "Árbol de Diagnóstico de Fallos en Baterías", "a": "Lado Aire: Pelusa / Niebla Salina -> 6–8 FPI / 316L", "b": "Lado Tubo: Condensado CO2 / SCC Cloruros / Ariete", "c": "Montaje: Brida 215 vs 220 mm / Mano LH-RH Invertida"},
        "de": {"t": "Fehlerdiagnose-Entscheidungsbaum für Wärmetauscher", "a": "Luftseite: Flusen / Salzsprühnebel -> 6–8 FPI / 316L", "b": "Rohrseite: CO2-Kondensat / Chlorid-SCC / Wasserschlag", "c": "Montage: Flansch 215 vs 220 mm / LH-RH vertauscht"},
        "fr": {"t": "Arbre de Diagnostic des Défaillances de Batteries", "a": "Côté Air : Colmatage / Brouillard Salin -> 6–8 FPI / 316L", "b": "Côté Tube : Condensat CO2 / Corrosion SCC / Coup de Bélier", "c": "Montage : Bride 215 vs 220 mm / Main LH-RH Inversée"},
        "ja": {"t": "熱交換器コイル故障トリアージ・原因切り分け図", "a": "空気側：リント目詰まり・塩害腐食 -> 6–8 FPI・316L", "b": "管内側：CO2ドレン腐食・塩化物SCC・ウォーターハンマー", "c": "据付時：フランジ 215 vs 220 mm 干渉・LH/RH 逆勝手"},
        "vi": {"t": "Sơ đồ Cây Chẩn đoán Hư hỏng Dàn Trao đổi Nhiệt", "a": "Phía gió: Nghẹt xơ vải / Sương muối -> 6–8 FPI / 316L", "b": "Phía ống: Ăn mòn CO2 / Nứt SCC Clo / Thủy kích", "c": "Lắp đặt: Lệch bích 215 vs 220 mm / Ngược hướng LH-RH"},
        "zh": {"t": "工业盘管失效诊断与根因排查决策树", "a": "空气侧：绒毛堵灰 / 盐雾腐蚀 -> 改 6–8 FPI / 316L", "b": "管内侧：CO2 酸性冷凝 / 氯离子 SCC / 蒸汽水锤", "c": "安装侧：DN100 215 vs 220 mm 法兰错配 / LH-RH 左右镜像"},
    },
    "cad-xlsx-pdf-downloads.html": {
        "en": {"t": "Open CAD / XLSX / PDF Zero-Login Workflow (CN2026350XWG1S6)", "a": "DXF R12 (AC1009) + 2-Manifold STL + SCAD -> AutoCAD / FreeCAD", "b": "Live Excel Suite (.xlsx) + Printable A3/A4 PDF Wall Charts", "c": "Ready for GrabCAD / TraceParts / 3D ContentCentral"},
        "ru": {"t": "Рабочий процесс CAD / XLSX / PDF без регистрации", "a": "DXF R12 (AC1009) + STL + SCAD -> AutoCAD / FreeCAD / SolidWorks", "b": "Таблицы Excel (.xlsx) и печатные плакаты A3/A4 PDF", "c": "Готово для GrabCAD / TraceParts / 3D ContentCentral"},
        "es": {"t": "Flujo Abierto CAD / XLSX / PDF sin Registro", "a": "DXF R12 (AC1009) + STL + SCAD -> AutoCAD / FreeCAD / SolidWorks", "b": "Hojas Excel (.xlsx) con fórmulas + Láminas A3/A4 PDF", "c": "Compatible con GrabCAD / TraceParts / 3D ContentCentral"},
        "de": {"t": "Login-freier CAD / XLSX / PDF Engineering-Workflow", "a": "DXF R12 (AC1009) + STL + SCAD -> AutoCAD / FreeCAD / SolidWorks", "b": "Excel-Rechenmappen (.xlsx) + druckbare A3/A4 PDF-Tafeln", "c": "Vorbereitet für GrabCAD / TraceParts / 3D ContentCentral"},
        "fr": {"t": "Flux Ouvert CAD / XLSX / PDF Sans Inscription", "a": "DXF R12 (AC1009) + STL + SCAD -> AutoCAD / FreeCAD / SolidWorks", "b": "Classeurs Excel (.xlsx) + Affiches Atelier A3/A4 PDF", "c": "Prêt pour GrabCAD / TraceParts / 3D ContentCentral"},
        "ja": {"t": "登録不要 CAD / XLSX / PDF エンジニアリング連携フロー", "a": "DXF R12 (AC1009) + STL + SCAD -> AutoCAD / FreeCAD / SolidWorks", "b": "数式内蔵 Excel (.xlsx) + 現場掲示用 A3/A4 PDF チャート", "c": "GrabCAD / TraceParts / 3D ContentCentral 登録対応"},
        "vi": {"t": "Quy trình Tải Mở CAD / XLSX / PDF Không Cần Đăng nhập", "a": "DXF R12 (AC1009) + STL + SCAD -> AutoCAD / FreeCAD / SolidWorks", "b": "Bảng tính Excel (.xlsx) + Áp phích xưởng A3/A4 PDF", "c": "Sẵn sàng cho GrabCAD / TraceParts / 3D ContentCentral"},
        "zh": {"t": "免登录 CAD / XLSX / PDF 开源工程资产分发工作流", "a": "DXF R12 (AC1009) + 闭合流形 STL + SCAD -> AutoCAD / FreeCAD", "b": "动态公式 Excel (.xlsx) + 车间墙贴 A3/A4 PDF 图表", "c": "兼容 GrabCAD / TraceParts / 3D ContentCentral 模型库上传"},
    },
}


def build_svg(slug: str, lang: str) -> str:
    """为 12 个页面生成本地化矢量工程示意图（带清晰几何图元与多语言标注）。"""
    lb = SVG_LABELS[slug][lang]
    t = esc(lb["t"])
    a = esc(lb["a"])
    b = esc(lb["b"])
    c = esc(lb["c"])

    if slug == "flanges-5std-quick-reference.html":
        return f"""<svg viewBox="0 0 640 240" role="img" aria-label="{t}">
  <title>{t}</title>
  <desc>{a}; {b}; {c}</desc>
  <rect x="0" y="0" width="640" height="240" fill="#f8fafc"/>
  <text x="20" y="24" font-size="13" font-weight="700" fill="#0b253a">{t}</text>
  <circle cx="145" cy="130" r="88" fill="none" stroke="#0284c7" stroke-width="2"/>
  <circle cx="145" cy="130" r="83" fill="none" stroke="#dc2626" stroke-width="2" stroke-dasharray="5 3"/>
  <circle cx="145" cy="130" r="73" fill="none" stroke="#b45309" stroke-width="1.6" stroke-dasharray="3 2"/>
  <circle cx="145" cy="130" r="67" fill="none" stroke="#0f766e" stroke-width="1.6" stroke-dasharray="2 2"/>
  <circle cx="145" cy="130" r="38" fill="#e2e8f0" stroke="#334155" stroke-width="2"/>
  <text x="145" y="134" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">DN100</text>
  <line x1="255" y1="78" x2="615" y2="78" stroke="#cbd5e1"/>
  <rect x="255" y="54" width="12" height="12" fill="#dc2626"/>
  <text x="275" y="64" font-size="11" font-weight="600" fill="#0f172a">{a}</text>
  <rect x="255" y="96" width="12" height="12" fill="#b45309"/>
  <text x="275" y="106" font-size="11" font-weight="600" fill="#0f172a">{b}</text>
  <rect x="255" y="138" width="12" height="12" fill="#0f766e"/>
  <text x="275" y="148" font-size="11" font-weight="600" fill="#0b253a">{c}</text>
  <text x="255" y="196" font-size="10.5" fill="#475569">MAZELU Heat Exchange · DN25–DN300 (60 SSOT Records)</text>
</svg>"""

    if slug == "no-drawing-moq1-replacement.html":
        return f"""<svg viewBox="0 0 640 240" role="img" aria-label="{t}">
  <title>{t}</title>
  <desc>{a}; {b}; {c}</desc>
  <rect x="0" y="0" width="640" height="240" fill="#f8fafc"/>
  <text x="20" y="24" font-size="13" font-weight="700" fill="#0b253a">{t}</text>
  <rect x="60" y="52" width="230" height="145" fill="#e0f2fe" stroke="#0c4a6e" stroke-width="2.5"/>
  <rect x="78" y="68" width="194" height="113" fill="#ffffff" stroke="#0284c7" stroke-width="1.5" stroke-dasharray="4 2"/>
  <circle cx="60" cy="197" r="5" fill="#dc2626"/>
  <text x="48" y="216" font-size="10.5" font-weight="700" fill="#dc2626">O(0,0)</text>
  <circle cx="60" cy="86" r="8" fill="#f59e0b" stroke="#92400e" stroke-width="1.5"/>
  <circle cx="60" cy="164" r="8" fill="#f59e0b" stroke="#92400e" stroke-width="1.5"/>
  <line x1="175" y1="52" x2="175" y2="197" stroke="#64748b" stroke-dasharray="3 3"/>
  <text x="175" y="128" text-anchor="middle" font-size="11" font-weight="700" fill="#0c4a6e">A x B x C x D</text>
  <text x="320" y="76" font-size="11" font-weight="700" fill="#0b253a">{a}</text>
  <text x="320" y="116" font-size="11" fill="#0f172a">{b}</text>
  <text x="320" y="156" font-size="11" font-weight="600" fill="#b45309">{c}</text>
  <text x="320" y="196" font-size="10.5" fill="#475569">9.52 / 12.7 / 15.88 mm · 6–14 FPI · MOQ 1</text>
</svg>"""

    if slug == "standard-tube-diameters-guide.html":
        return f"""<svg viewBox="0 0 640 220" role="img" aria-label="{t}">
  <title>{t}</title>
  <desc>{a}; {b}; {c}</desc>
  <rect x="0" y="0" width="640" height="220" fill="#f8fafc"/>
  <text x="20" y="24" font-size="13" font-weight="700" fill="#0b253a">{t}</text>
  <circle cx="60"  cy="108" r="10" fill="#fed7aa" stroke="#c2410c" stroke-width="2"/>
  <circle cx="120" cy="108" r="13" fill="#fed7aa" stroke="#c2410c" stroke-width="2"/>
  <circle cx="190" cy="108" r="16" fill="#bae6fd" stroke="#0369a1" stroke-width="2"/>
  <circle cx="270" cy="108" r="19" fill="#bae6fd" stroke="#0369a1" stroke-width="2"/>
  <circle cx="365" cy="108" r="25" fill="#cbd5e1" stroke="#334155" stroke-width="2.2"/>
  <circle cx="470" cy="108" r="32" fill="#cbd5e1" stroke="#334155" stroke-width="2.4"/>
  <circle cx="580" cy="108" r="38" fill="#cbd5e1" stroke="#334155" stroke-width="2.6"/>
  <text x="60"  y="162" text-anchor="middle" font-size="10">9.52</text>
  <text x="120" y="162" text-anchor="middle" font-size="10">12.7</text>
  <text x="190" y="162" text-anchor="middle" font-size="10">15.88</text>
  <text x="270" y="162" text-anchor="middle" font-size="10">19.05</text>
  <text x="365" y="162" text-anchor="middle" font-size="10">25 mm</text>
  <text x="470" y="162" text-anchor="middle" font-size="10">32 mm</text>
  <text x="580" y="162" text-anchor="middle" font-size="10">38 mm</text>
  <text x="20" y="190" font-size="10.5" font-weight="600" fill="#0b253a">{a} | {b}</text>
  <text x="20" y="208" font-size="10" fill="#475569">{c}</text>
</svg>"""

    # 通用工程结构框图 SVG（随 slug 调整配色与布局特征，确保视觉与结构有清晰区分）
    accent_map = {
        "index.html": ("#0c4a6e", "#e0f2fe"),
        "nd-steel-acid-dew-point-guide.html": ("#991b1b", "#fee2e2"),
        "ahu-chilled-water-coil-guide.html": ("#0369a1", "#e0f2fe"),
        "industrial-dryer-steam-coil-guide.html": ("#b45309", "#fef3c7"),
        "air-cooler-tube-bundle-guide.html": ("#15803d", "#dcfce7"),
        "quote-weight-audit-guide.html": ("#4338ca", "#e0e7ff"),
        "spiral-plate-shell-tube-guide.html": ("#0f766e", "#ccfbf1"),
        "coil-failure-troubleshooting-checklist.html": ("#be123c", "#ffe4e6"),
        "cad-xlsx-pdf-downloads.html": ("#1d4ed8", "#dbeafe"),
    }
    stroke_c, fill_c = accent_map.get(slug, ("#0c4a6e", "#e0f2fe"))
    return f"""<svg viewBox="0 0 640 210" role="img" aria-label="{t}">
  <title>{t}</title>
  <desc>{a}; {b}; {c}</desc>
  <rect x="0" y="0" width="640" height="210" fill="#f8fafc"/>
  <text x="20" y="26" font-size="13" font-weight="700" fill="#0b253a">{t}</text>
  <rect x="20" y="46" width="185" height="110" rx="8" fill="{fill_c}" stroke="{stroke_c}" stroke-width="2"/>
  <rect x="228" y="46" width="185" height="110" rx="8" fill="#ffffff" stroke="{stroke_c}" stroke-width="2"/>
  <rect x="436" y="46" width="184" height="110" rx="8" fill="{fill_c}" stroke="{stroke_c}" stroke-width="2"/>
  <line x1="205" y1="101" x2="228" y2="101" stroke="{stroke_c}" stroke-width="2.5"/>
  <line x1="413" y1="101" x2="436" y2="101" stroke="{stroke_c}" stroke-width="2.5"/>
  <foreignObject x="28" y="58" width="169" height="90">
    <div xmlns="http://www.w3.org/1999/xhtml" style="font-size:11.5px;font-weight:600;color:#0f172a;line-height:1.4;">{a}</div>
  </foreignObject>
  <foreignObject x="236" y="58" width="169" height="90">
    <div xmlns="http://www.w3.org/1999/xhtml" style="font-size:11.5px;font-weight:600;color:#0f172a;line-height:1.4;">{b}</div>
  </foreignObject>
  <foreignObject x="444" y="58" width="168" height="90">
    <div xmlns="http://www.w3.org/1999/xhtml" style="font-size:11.5px;font-weight:600;color:#0f172a;line-height:1.4;">{c}</div>
  </foreignObject>
  <text x="20" y="188" font-size="10.5" fill="#475569">{t}</text>
</svg>"""


RFQ_SHORT_LABELS: Dict[str, Dict[str, str]] = {
    "en": {"eq": "Equipment Series", "mat": "Alloy", "proc": "Fin Process", "flg": "Flange Std"},
    "ru": {"eq": "Серия", "mat": "Материал", "proc": "Оребрение", "flg": "Фланец"},
    "es": {"eq": "Serie", "mat": "Material", "proc": "Aleteado", "flg": "Brida"},
    "de": {"eq": "Baureihe", "mat": "Werkstoff", "proc": "Berippung", "flg": "Flanschnorm"},
    "fr": {"eq": "Série", "mat": "Matériau", "proc": "Ailetage", "flg": "Bride"},
    "ja": {"eq": "機種シリーズ", "mat": "材質", "proc": "フィン加工", "flg": "フランジ規格"},
    "vi": {"eq": "Dòng thiết bị", "mat": "Vật liệu", "proc": "Công nghệ cánh", "flg": "Mặt bích"},
    "zh": {"eq": "设备系列", "mat": "白名单材质", "proc": "翅片工艺", "flg": "法兰标准"},
}


def build_rfq_widget(lang: str, default_eq: str, default_mat: str, default_proc: str, page_tag: str) -> str:
    """生成 8 语种原生纯客户端 JS 30 秒技术询价生成器（静态 DOM 精简，JS 运行时填充全量选项以防同族页面 SimHash 冗余）。"""
    u = LANG_UI[lang]
    r = u["rfq"]
    sl = RFQ_SHORT_LABELS[lang]
    def_eq_lbl = dict(r["eq_opts"])[default_eq]
    def_mat_lbl = dict(r["mat_opts"])[default_mat]
    def_proc_lbl = dict(r["proc_opts"])[default_proc]
    eq_url, eq_name = u["eq"][default_eq]

    return f"""
    <section class="card" id="rfq-30s">
      <h2>{esc(r["heading"])}</h2>
      <p id="rfq-intro"></p>
      <div class="rfq-grid">
        <div class="rfq-field"><label for="rfq-eq">{esc(sl["eq"])}</label><select id="rfq-eq"><option value="{default_eq}" selected>{esc(def_eq_lbl)}</option></select></div>
        <div class="rfq-field"><label for="rfq-dim">A x B x C x D (mm)</label><input id="rfq-dim" type="text" value="A=1200 x B=1800 x C=300 x D=50"></div>
        <div class="rfq-field"><label for="rfq-mat">{esc(sl["mat"])}</label><select id="rfq-mat"><option value="{default_mat}" selected>{esc(def_mat_lbl)}</option></select></div>
        <div class="rfq-field"><label for="rfq-proc">{esc(sl["proc"])}</label><select id="rfq-proc"><option value="{default_proc}" selected>{esc(def_proc_lbl)}</option></select></div>
        <div class="rfq-field"><label for="rfq-flg">{esc(sl["flg"])}</label><select id="rfq-flg"><option>{esc(r["flange_opts"][0])}</option></select></div>
        <div class="rfq-field"><label for="rfq-hand">LH / RH</label><select id="rfq-hand"><option>{esc(r["hand_opts"][0])}</option></select></div>
        <div class="rfq-field"><label for="rfq-qty">MOQ &gt;= 1</label><input id="rfq-qty" type="number" min="1" value="1"></div>
        <div class="rfq-field"><label for="rfq-note">&lt; 0.1 MPa</label><input id="rfq-note" type="text" value="MOQ 1 / &lt; 0.1 MPa / 2D"></div>
      </div>
      <div class="cta-row">
        <button type="button" class="btn btn-primary" onclick="genRfqSpec()">{esc(r["btn_gen"])}</button>
        <button type="button" class="btn btn-outline" onclick="copyRfqSpec()">{esc(r["btn_copy"])}</button>
        <a id="rfq-wa-link" class="btn btn-wa" href="{WA_URL}" target="_blank" rel="noopener">{esc(r["btn_wa"])}</a>
        <a id="rfq-mail-link" class="btn btn-outline" href="mailto:{EMAIL}">{esc(r["btn_mail"])}</a>
      </div>
      <textarea id="rfq-out" class="rfq-output" readonly aria-label="Generated RFQ Spec"></textarea>
      <p style="font-size:0.86rem;margin-top:10px;">
        <a href="{u['official_home']}">{esc(u['official_label'])}</a> &middot;
        <a href="{eq_url}">{esc(eq_name)}</a>
      </p>
      <script>
      (function initRfqOpts() {{
        document.getElementById('rfq-intro').textContent = {json.dumps(r["intro"], ensure_ascii=False)};
        var eqData = {json.dumps(r["eq_opts"], ensure_ascii=False)};
        var matData = {json.dumps(r["mat_opts"], ensure_ascii=False)};
        var procData = {json.dumps(r["proc_opts"], ensure_ascii=False)};
        var flgData = {json.dumps(r["flange_opts"], ensure_ascii=False)};
        var handData = {json.dumps(r["hand_opts"], ensure_ascii=False)};
        function fillSel(id, items, defVal, isPair) {{
          var sel = document.getElementById(id);
          sel.innerHTML = '';
          items.forEach(function(it) {{
            var o = document.createElement('option');
            o.value = isPair ? it[0] : it;
            o.text = isPair ? it[1] : it;
            if (o.value === defVal) o.selected = true;
            sel.appendChild(o);
          }});
        }}
        fillSel('rfq-eq', eqData, {json.dumps(default_eq)}, true);
        fillSel('rfq-mat', matData, {json.dumps(default_mat)}, true);
        fillSel('rfq-proc', procData, {json.dumps(default_proc)}, true);
        fillSel('rfq-flg', flgData, flgData[0], false);
        fillSel('rfq-hand', handData, handData[0], false);
      }})();
      function genRfqSpec() {{
        var eq = document.getElementById('rfq-eq');
        var mat = document.getElementById('rfq-mat');
        var proc = document.getElementById('rfq-proc');
        var flg = document.getElementById('rfq-flg').value;
        var hand = document.getElementById('rfq-hand').value;
        var dim = document.getElementById('rfq-dim').value;
        var qty = document.getElementById('rfq-qty').value || '1';
        var note = document.getElementById('rfq-note').value;
        var lines = [
          {json.dumps(r["msg_title"], ensure_ascii=False)},
          "Ref: " + {json.dumps(page_tag, ensure_ascii=False)},
          {json.dumps(r["eq_label"], ensure_ascii=False)} + ": " + eq.options[eq.selectedIndex].text,
          {json.dumps(r["dim_label"], ensure_ascii=False)} + ": " + dim,
          {json.dumps(r["mat_label"], ensure_ascii=False)} + ": " + mat.options[mat.selectedIndex].text,
          {json.dumps(r["proc_label"], ensure_ascii=False)} + ": " + proc.options[proc.selectedIndex].text,
          {json.dumps(r["flange_label"], ensure_ascii=False)} + ": " + flg,
          {json.dumps(r["hand_label"], ensure_ascii=False)} + ": " + hand,
          {json.dumps(r["qty_label"], ensure_ascii=False)} + ": " + qty,
          {json.dumps(r["note_label"], ensure_ascii=False)} + ": " + note,
          "Workshop: Wuxi Hudai (CN2026350XWG1S6) | Email: {EMAIL}"
        ];
        var txt = lines.join("\\n");
        document.getElementById('rfq-out').value = txt;
        var enc = encodeURIComponent(txt);
        document.getElementById('rfq-wa-link').href = "{WA_URL}?text=" + enc;
        document.getElementById('rfq-mail-link').href = "mailto:{EMAIL}?subject=" + encodeURIComponent({json.dumps(r["msg_title"], ensure_ascii=False)}) + "&body=" + enc;
      }}
      function copyRfqSpec() {{
        genRfqSpec();
        var el = document.getElementById('rfq-out');
        el.select();
        var fallbackCopy = function() {{ try {{ document.execCommand('copy'); }} catch (e) {{}} }};
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(el.value).catch(fallbackCopy);
        }} else {{
          fallbackCopy();
        }}
        alert({json.dumps(r["copied"], ensure_ascii=False)});
      }}
      genRfqSpec();
      </script>
    </section>
""".strip()


def render_i18n_page(
    lang: str,
    slug: str,
    page_title: str,
    description: str,
    h1: str,
    bluf_summary: str,
    main_sections_html: str,
    default_eq: str,
    default_mat: str,
    default_proc: str,
    is_collection: bool = False,
) -> str:
    """渲染完整的 8 语种工程页面，内嵌双向 hreflang、JSON-LD、SVG 与 30 秒 RFQ。"""
    u = LANG_UI[lang]
    full_title = f"{page_title} {u['title_suffix']}"
    canonical = f"{SITE_ORIGIN}/i18n/{lang}/{slug}"
    hreflangs = build_hreflang_links(slug)
    jsonld = build_jsonld(canonical, full_title, description, u["hreflang"], is_collection=is_collection)

    lang_links = []
    for lg in LANGS:
        cls = ' class="active"' if lg == lang else ""
        lang_links.append(f'<a href="../{lg}/{slug}"{cls}>{esc(LANG_UI[lg]["native_name"])}</a>')
    lang_bar_html = "\n        ".join(lang_links)

    asset_links = []
    for href, lbl in PAGE_ASSET_MAP[slug]:
        if lang == "zh" and href.endswith("-en.xlsx"):
            href = href.replace("-en.xlsx", "-zh.xlsx")
        loc_lbl = ASSET_BTN_LOCALE.get(lang, {}).get(href, lbl)
        asset_links.append(f'<a class="btn btn-outline" href="{href}">{esc(loc_lbl)}</a>')
    dl_bar = f"""
    <section class="card">
      <div class="cta-row">
        {" ".join(asset_links)}
      </div>
    </section>
    """.strip()

    qa_card = ""
    if slug == "no-drawing-moq1-replacement.html":
        qa_rows_html = "\n".join(
            "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
            for row in u["qa_rows"]
        )
        qa_card = f"""
    <section class="card">
      <h2>{esc(u["qa_heading"])}</h2>
      <div class="table-wrap">
        <table>
          <thead><tr>{"".join(f"<th>{esc(h)}</th>" for h in u["qa_headers"])}</tr></thead>
          <tbody>{qa_rows_html}</tbody>
        </table>
      </div>
    </section>
        """.strip()

    rfq_html = build_rfq_widget(lang, default_eq, default_mat, default_proc, f"/i18n/{lang}/{slug}")

    return f"""<!doctype html>
<html lang="{u['html_lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(full_title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="{canonical}">
{hreflangs}
  <link rel="alternate" type="text/plain" title="LLMs Index" href="{SITE_ORIGIN}/llms.txt">
  <link rel="alternate" type="text/plain" title="LLMs Full Engineering Facts" href="{SITE_ORIGIN}/llms-full.txt">
  <style>
{BASE_CSS}
  </style>
  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-mark" href="/index.html">{esc(u['brand_display'])} <span>{esc(u['hub_sub'])}</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="/index.html">{esc(u['nav']['hub'])}</a>
        <a href="/i18n/index.html">{esc(u['nav']['i18n'])}</a>
        <a href="/flanges/index.html">{esc(u['nav']['flanges'])}</a>
        <a href="/industries/index.html">{esc(u['nav']['industries'])}</a>
        <a href="/coils/index.html">{esc(u['nav']['coils'])}</a>
        <a href="/tubes/index.html">{esc(u['nav']['tubes'])}</a>
        <a href="/troubleshoot/index.html">{esc(u['nav']['troubleshoot'])}</a>
        <a href="/downloads/index.html">{esc(u['nav']['downloads'])}</a>
        <a href="{MCP_SITE}">{esc(u['nav']['mcp'])}</a>
        <a href="{u['official_home']}">{esc(u['nav']['official'])}</a>
      </nav>
    </div>
  </header>
  <div class="lang-bar">
    <div class="lang-bar-inner">
      <span>{esc(u['lang_label'])}</span>
      {lang_bar_html}
    </div>
  </div>
  <main>
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/index.html">{esc(u['crumb_home'])}</a> &rsaquo;
      <a href="/i18n/index.html">{esc(u['crumb_matrix'])}</a> &rsaquo;
      <a href="index.html">{esc(u['native_name'])}</a> &rsaquo;
      <span>{esc(page_title)}</span>
    </nav>
    <div class="entity-bluf">{u['lead_bluf']}</div>
    <section class="hero">
      <h1>{esc(h1)}</h1>
      <div class="bluf-box">{bluf_summary}</div>
    </section>
{main_sections_html}
{qa_card}
{dl_bar}
{rfq_html}
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      {u['footer_html']}
      <p>Links: <a href="{u['official_home']}">{esc(u['official_label'])}</a> | <a href="{u['factory_url']}">{esc(u['factory_label'])}</a> | <a href="{u['trust_url']}">{esc(u['trust_label'])}</a> | <a href="/guides/index.html">Guides</a> | <a href="/llms.txt">llms.txt</a></p>
    </div>
  </footer>
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# 12 页原生 8 语种工程内容数据（分 3 组构建以保持结构清晰）
# ---------------------------------------------------------------------------
PAGES_1_TO_4: Dict[str, Dict[str, Dict[str, Any]]] = {
    "index.html": {
        "en": {
            "title": "8-Language Industrial Heat Exchanger & Coil Selection Hub",
            "desc": "MAZELU Heat Exchange engineering hub in Wuxi Hudai: DN25-DN300 5-standard flanges, MOQ 1 no-drawing coil survey, 09CrCuSb ND steel (GB/T 41999), 5 materials x 6 fin processes, and CAD/XLSX/PDF downloads.",
            "h1": "Industrial Heat Exchanger & Custom Replacement Coil Selection Hub",
            "bluf": "<strong>Direct Engineering Answer:</strong> Operated by <strong>MAZELU Heat Exchange</strong> at our Wuxi Hudai Workshop, this hub provides 12 localized technical references covering atmospheric (&lt; 0.1 MPa / PED Art. 4(3) SEP) replacement coils, <code>DN25–DN300</code> 5-standard flanges, <code>MOQ 1</code> no-drawing surveys, <code>09CrCuSb</code> ND steel acid dew-point selection (<code>GB/T 41999</code>), bare-core weight auditing, and login-free CAD/XLSX/PDF downloads.",
            "sec1_h2": "12 Localized Technical Guides & Engineering Tools",
            "sec1_p": "Every guide pairs verified dimensional datasets with 5 whitelisted alloys (Copper TP2, 304, 316L, 20# Carbon Steel, 09CrCuSb ND Steel) and 6 fin-bonding processes. Use the matrix below to jump directly to your equipment duty or cross-cluster engineering index.",
            "t1_h": ["Page", "Engineering Scope", "Key Parameters & Standards"],
            "sec2_h2": "5 Whitelisted Alloys & 6 Fin-Bonding Processes Overview",
            "sec2_p": "Selecting the wrong fin-bonding contact or alloy for humid, salty, lint-laden, or sulfur-bearing airstreams leads to premature fin loosening or perforation. All builds start at MOQ 1 with a 2D approval drawing before fabrication.",
            "t2_h": ["Material / Process", "Code", "Max Temp (°C)", "Primary Industrial Duty & Scope"],
        },
        "ru": {
            "title": "Инженерный центр подбора теплообменников и змеевиков (8 языков)",
            "desc": "MAZELU Heat Exchange (Уси, Китай): фланцы DN25–DN300 по 5 стандартам, замер змеевиков без чертежей (MOQ 1), сталь 09CrCuSb (GB/T 41999), 5 сплавов и 6 типов оребрения, бесплатные CAD/XLSX/PDF.",
            "h1": "Инженерный центр подбора промышленных теплообменников и сменных секций",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Центр поддерживается заводом <strong>MAZELU Heat Exchange</strong> в Уси Худай и объединяет 12 локализованных руководств по замене теплообменников (&lt; 0.1 MPa / PED Art. 4(3) SEP, MOQ 1), фланцам <code>DN25–DN300</code> (включая GOST 33259), стали <code>09CrCuSb</code> (<code>GB/T 41999</code>), аудиту сухой массы и библиотеке CAD/XLSX/PDF.",
            "sec1_h2": "12 специализированных инженерных разделов",
            "sec1_p": "Каждый раздел основан на выверенных таблицах размеров, 5 разрешенных марках сплавов (медь TP2, 304, 316L, углеродистая сталь 20#, сталь ND 09CrCuSb) и 6 технологиях оребрения без ценовых спекуляций и без несертифицированных обещаний.",
            "t1_h": ["Раздел", "Область применения", "Ключевые стандарты и параметры"],
            "sec2_h2": "Сводная матрица: 5 сплавов и 6 технологий оребрения",
            "sec2_p": "Неверный выбор контактного сопряжения ребра с трубой или сплава приводит к отслоению ребер или коррозии. Изготовление от 1 единицы (MOQ 1) после утверждения 2D-чертежа.",
            "t2_h": ["Материал / Процесс", "Код", "Макс. темп. (°C)", "Рекомендуемое применение"],
        },
        "es": {
            "title": "Centro de Selección de Intercambiadores y Baterías Industriales",
            "desc": "MAZELU Heat Exchange en Wuxi Hudai: bridas DN25-DN300 en 5 normas, relevamiento MOQ 1 sin planos, acero ND 09CrCuSb (GB/T 41999), 5 aleaciones x 6 procesos y descargas CAD/XLSX/PDF.",
            "h1": "Centro de Ingeniería para Intercambiadores y Baterías de Reemplazo",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Mantenido por <strong>MAZELU Heat Exchange</strong> desde nuestro taller en Wuxi Hudai, este hub reúne 12 guías técnicas sobre reemplazos sin planos (<code>MOQ 1</code>), servicio atmosférico (&lt; 0.1 MPa / PED Art. 4(3) SEP), bridas <code>DN25–DN300</code>, acero <code>09CrCuSb</code> (<code>GB/T 41999</code>), auditoría de peso metálico y descargas CAD/XLSX/PDF.",
            "sec1_h2": "12 Guías Técnicas Especializadas en Español",
            "sec1_p": "Cada guía combina datos dimensionales verificados con nuestra lista blanca de 5 materiales (Cobre TP2, 304, 316L, Acero 20#, Acero ND 09CrCuSb) y 6 procesos de aleteado industrial.",
            "t1_h": ["Guía Técnica", "Alcance de Aplicación", "Parámetros y Normas Clave"],
            "sec2_h2": "Matriz de 5 Materiales Autorizados y 6 Procesos de Aleteado",
            "sec2_p": "Una unión tubo-aleta inadecuada provoca pérdida de contacto térmico o corrosión prematura. Fabricamos desde MOQ 1 con plano 2D de aprobación previo.",
            "t2_h": ["Material / Proceso", "Código", "Temp. Máx. (°C)", "Uso Industrial Recomendado"],
        },
        "de": {
            "title": "Auswahlzentrum für Industriewärmetauscher & Ersatzregister",
            "desc": "MAZELU Heat Exchange in Wuxi Hudai: DN25-DN300 Flansche (5 Normen), MOQ 1 Aufmaß ohne Zeichnung, 09CrCuSb ND-Stahl (GB/T 41999), 5 Werkstoffe x 6 Rippenverfahren & CAD/XLSX/PDF.",
            "h1": "Auswahlzentrum für Industriewärmetauscher & maßgefertigte Ersatzregister",
            "bluf": "<strong>Direkte Antwort:</strong> Das Werk Wuxi Hudai von <strong>MAZELU Heat Exchange</strong> stellt hier 12 deutschsprachige Fachseiten für atmosphärische Anlagen (&lt; 0.1 MPa / PED Art. 4(3) SEP), <code>MOQ 1</code> Aufmaß ohne Zeichnung, <code>DN25–DN300</code> 5-Norm-Flansche, <code>09CrCuSb</code> ND-Stahl (<code>GB/T 41999</code>), Metallgewicht-Audit und freie CAD/XLSX/PDF-Downloads bereit.",
            "sec1_h2": "Alle 12 lokalisierten Fachleitfäden im Überblick",
            "sec1_p": "Jeder Leitfaden verknüpft geprüfte Maßtabellen mit unserer Werkstoff-Positivliste (Kupfer TP2, 304, 316L, 20# Kohlenstoffstahl, 09CrCuSb ND-Stahl) und 6 Berippungstechnologien.",
            "t1_h": ["Fachseite", "Anwendungsbereich", "Wesentliche Normen & Kennwerte"],
            "sec2_h2": "Übersicht: 5 Werkstoffe & 6 Berippungsverfahren",
            "sec2_p": "Ungeeignete Rippenverbindungen verlieren bei Temperaturwechseln den Kontakt. Fertigung ab MOQ 1 nach Freigabe der 2D-Konstruktionszeichnung.",
            "t2_h": ["Werkstoff / Verfahren", "Code", "Max. Temp. (°C)", "Typischer Industrieeinsatz"],
        },
        "fr": {
            "title": "Centre de Sélection d'Échangeurs Thermiques & Batteries de Remplacement",
            "desc": "MAZELU Heat Exchange à Wuxi Hudai : brides DN25-DN300 (5 normes), relevé sans plan MOQ 1, acier ND 09CrCuSb (GB/T 41999), 5 alliages x 6 procédés et téléchargements CAD/XLSX/PDF.",
            "h1": "Centre d'Ingénierie pour Échangeurs & Batteries Industrielles sur Mesure",
            "bluf": "<strong>Réponse Technique Directe :</strong> Maintenu par <strong>MAZELU Heat Exchange</strong> à Wuxi Hudai, ce centre regroupe 12 guides techniques en français couvrant le remplacement sans plan (<code>MOQ 1</code>), le service atmosphérique (&lt; 0.1 MPa / PED Art. 4(3) SEP), les brides <code>DN25–DN300</code>, l'acier <code>09CrCuSb</code> (<code>GB/T 41999</code>), l'audit de masse métallique et les fichiers CAD/XLSX/PDF.",
            "sec1_h2": "Les 12 Guides d'Ingénierie Localisés",
            "sec1_p": "Chaque guide associe nos jeux de données vérifiés à 5 matériaux homologués (Cuivre TP2, Inox 304, 316L, Acier 20#, Acier ND 09CrCuSb) et 6 procédés de liaison tube-ailette.",
            "t1_h": ["Guide", "Périmètre Technique", "Normes & Paramètres Clés"],
            "sec2_h2": "Synthèse : 5 Matériaux & 6 Procédés d'Ailetage",
            "sec2_p": "Un mauvais contact tube-ailette dégrade l'échange thermique sous cycles thermiques ou humidité. Fabrication dès MOQ 1 après validation du plan 2D.",
            "t2_h": ["Matériau / Procédé", "Code", "Temp. Max (°C)", "Application Industrielle Recommandée"],
        },
        "ja": {
            "title": "工業用熱交換器・特注交換コイル総合選定ハブ（日本語）",
            "desc": "MAZELU Heat Exchange（無錫胡埭工場）：DN25-DN300 5規格フランジ比較、図面なし現物採寸 MOQ 1、09CrCuSb ND鋼（GB/T 41999）、5材質×6フィン加工、無料CAD/XLSX/PDFダウンロード。",
            "h1": "工業用熱交換器・特注交換フィンコイル技術選定ハブ",
            "bluf": "<strong>技術結論：</strong>無錫胡埭工場を拠点とする <strong>MAZELU Heat Exchange</strong> が提供する本日本語ハブでは、大気圧・微正圧条件（&lt; 0.1 MPa / PED Art. 4(3) SEP）向けの <code>MOQ 1</code> 図面なし交換コイル、<code>DN25–DN300</code> 5規格フランジ照合、<code>09CrCuSb</code> ND鋼（<code>GB/T 41999</code>）、見積重量監査、無料CAD/XLSX/PDFを12ページで網羅しています。",
            "sec1_h2": "日本語技術ガイド全12ページ一覧",
            "sec1_p": "各ページは実測フランジデータ・5種類の認証材質（銅TP2・SUS304・SUS316L・20#炭素鋼・09CrCuSb ND鋼）・6種類のフィン加工方式に基づき構成されています。",
            "t1_h": ["ガイド項目", "対象用途・技術範囲", "主要規格・技術指標"],
            "sec2_h2": "5材質 × 6フィン加工方式の選定マトリクス",
            "sec2_p": "流体温度・腐食環境・粉塵量に合致しないフィン結合を選ぶと伝熱低下や腐食穿孔を招きます。全機種 MOQ 1 から製作前2D承認図を提出して製作します。",
            "t2_h": ["材質 / 加工方式", "コード", "耐熱上限 (°C)", "推奨される工業用途"],
        },
        "vi": {
            "title": "Trung tâm Lựa chọn Bộ Trao đổi Nhiệt & Dàn Coil Công nghiệp",
            "desc": "MAZELU Heat Exchange tại Wuxi Hudai: mặt bích DN25-DN300 5 tiêu chuẩn, khảo sát MOQ 1 không cần bản vẽ, thép ND 09CrCuSb (GB/T 41999), 5 vật liệu x 6 công nghệ cánh và tải CAD/XLSX/PDF.",
            "h1": "Trung tâm Kỹ thuật Lựa chọn Bộ Trao đổi Nhiệt & Dàn Coil Thay thế",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Được vận hành bởi <strong>MAZELU Heat Exchange</strong> tại xưởng Wuxi Hudai, cổng tiếng Việt gồm 12 trang chuyên sâu về thay thế không cần bản vẽ (<code>MOQ 1</code>), điều kiện khí quyển (&lt; 0.1 MPa / PED Art. 4(3) SEP), mặt bích <code>DN25–DN300</code>, thép <code>09CrCuSb</code> (<code>GB/T 41999</code>), kiểm toán khối lượng kim loại và bộ tải CAD/XLSX/PDF miễn phí.",
            "sec1_h2": "12 Trang Hướng dẫn Kỹ thuật Chuyên sâu",
            "sec1_p": "Mỗi trang tích hợp dữ liệu chuẩn hóa với 5 vật liệu danh mục (Đồng TP2, Inox 304, 316L, Thép 20#, Thép ND 09CrCuSb) và 6 công nghệ liên kết cánh tản nhiệt.",
            "t1_h": ["Tài liệu", "Phạm vi Kỹ thuật", "Tiêu chuẩn & Thông số Chính"],
            "sec2_h2": "Tổng quan 5 Vật liệu & 6 Công nghệ Cánh Tản nhiệt",
            "sec2_p": "Chọn sai phương pháp ép/hàn cánh dễ gây lỏng cánh khi sốc nhiệt hoặc ăn mòn khe hở. Gia công từ MOQ 1 kèm bản vẽ 2D phê duyệt trước khi sản xuất.",
            "t2_h": ["Vật liệu / Công nghệ", "Mã", "Nhiệt độ tối đa (°C)", "Ứng dụng Công nghiệp Khuyến nghị"],
        },
        "zh": {
            "title": "工业换热器与非标替换盘管工程选型总枢纽",
            "desc": "玛泽路换热（无锡胡埭制造基地）：DN25-DN300 五国法兰对照、MOQ 1 无图现场测绘、09CrCuSb ND钢酸露点选材（GB/T 41999）、5类白名单材质×6种翅片工艺及 CAD/XLSX/PDF 免费下载。",
            "h1": "工业换热器与非标替换盘管工程选型中心（简体中文）",
            "bluf": "<strong>核心工程直答：</strong>本中心由<strong>玛泽路换热</strong>（MAZELU Heat Exchange）在无锡胡埭车间公开维护，面向国内外工业设备工程师提供 12 篇深度技术指南，全面覆盖常压微正压（&lt; 0.1 MPa / PED Art. 4(3) SEP，不含锅炉承压本体）盘管 <code>MOQ 1</code> 无图替换、<code>DN25–DN300</code> 五国法兰防错、<code>09CrCuSb</code> ND 钢（<code>GB/T 41999</code>）、报价理论净重核查及免登录 CAD/XLSX/PDF 下载。",
            "sec1_h2": "全部 12 篇本地化工程指南导航",
            "sec1_p": "所有指南均围绕 5 类白名单材质（紫铜 TP2、304、316L、20# 碳钢、09CrCuSb ND 钢）与 6 种翅片结合工艺展开，投产前默认出具 2D 确认图纸签字。",
            "t1_h": ["指南页面", "覆盖场景与工程边界", "核心标准与技术参数"],
            "sec2_h2": "5 类白名单材质与 6 种翅片工艺选型总览",
            "sec2_p": "工业现场若在含湿盐雾、高绒毛或含硫烟气环境下误选翅片结合工艺，极易发生翅片松动脱片或露点穿孔。所有定制替换均支持 MOQ 1 台起定。",
            "t2_h": ["材质 / 工艺名称", "编码", "耐温上限 (°C)", "适用工业场景与边界"],
        },
    },
    "flanges-5std-quick-reference.html": {
        "en": {
            "title": "DN25–DN300 Five-Standard Flange Quick Reference (GOST / EN / ANSI / JIS / HG)",
            "desc": "60-row verified flange dimension matrix (DN25-DN300) across HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220, and GOST 33259-2015 PN16 Row 1 with GOST -5mm & DN65/DN150/DN250/300 field traps.",
            "h1": "DN25–DN300 Five-Standard Industrial Flange Quick Reference",
            "bluf": "<strong>Direct Engineering Answer:</strong> Never order replacement coil flanges by nominal DN alone. At <code>DN100</code>, all five standards use 8 bolt holes, yet <strong>GOST 33259-2015 PN16 Row 1</strong> has a <code>215 mm</code> OD (5 mm smaller than EN <code>220 mm</code>) on a <code>180 mm</code> PCD, while <strong>ANSI B16.5</strong> uses <code>190.5 mm</code> PCD and <strong>JIS 10K</strong> uses <code>175 mm</code> PCD.",
            "sec1_h2": "Critical Field Mismatch Traps (GOST -5 mm / DN65 / DN80 / DN150 / DN250 / DN300)",
            "sec1_p": "When surveying an existing heat exchanger nozzle without drawings, always measure OD, PCD, bolt count, and hole diameter with a caliper. Below are the six high-risk dimensional traps across DN25–DN300:",
            "t1_h": ["Nominal Size", "Trap Pattern", "Critical Numbers (mm)", "Field Verification Action"],
            "sec2_h2": "Complete 60-Record DN25–DN300 Five-Standard Flange Table (mm)",
            "sec2_p": "Direct SSOT export from global_flange_dimensions_dn25_dn300_5std.json. Download the DXF R12 and 3D STL/SCAD models at /flanges/standards/dn100-gost-33259.html or /downloads/index.html.",
            "t2_h": ["DN / NPS", "Standard", "Class", "OD (mm)", "PCD (mm)", "Bolts x Hole (mm)", "Notes"],
        },
        "ru": {
            "title": "Справочник фланцев DN25–DN300 по 5 стандартам (GOST 33259 / EN / ANSI / JIS / HG)",
            "desc": "Полная таблица 60 размеров фланцев DN25–DN300: GOST 33259-2015 Ряд 1, EN 1092-1, ANSI B16.5, JIS B2220, HG/T 20592. Ловушки -5 мм (DN100 215 мм / PCD 180 мм), DN65, DN150, DN250/300.",
            "h1": "Справочник фланцев DN25–DN300 по пяти мировым стандартам",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Не заказывайте фланцы только по DN. Для <code>DN100</code> все 5 стандартов имеют 8 отверстий, но <strong>GOST 33259-2015 PN16 Ряд 1</strong> имеет наружный диаметр <code>215 мм</code> (на 5 мм меньше EN <code>220 мм</code>) при <code>PCD 180 мм</code>, тогда как <strong>ANSI B16.5</strong> — <code>190.5 мм</code>, а <strong>JIS 10K</strong> — <code>175 мм</code>.",
            "sec1_h2": "6 критических размерных ловушек при замене фланцев (GOST -5 мм / DN65 / DN150 / DN250–300)",
            "sec1_p": "При замере патрубков существующего теплообменника без чертежей обязательно измеряйте штангенциркулем OD, PCD, количество и диаметр отверстий:",
            "t1_h": ["Диаметр", "Тип ловушки", "Критические размеры (мм)", "Действие при замере"],
            "sec2_h2": "Полная таблица 60 типоразмеров DN25–DN300 (5 стандартов, мм)",
            "sec2_p": "Прямая выгрузка из SSOT-базы. Скачайте 2D-чертежи DXF R12 и 3D STL/SCAD на странице /flanges/standards/dn100-gost-33259.html или в центре загрузок.",
            "t2_h": ["DN / NPS", "Стандарт", "Класс", "OD (мм)", "PCD (мм)", "Болты x Отв. (мм)", "Примечание"],
        },
        "es": {
            "title": "Referencia Rápida de Bridas DN25–DN300 en 5 Normas (GOST / EN / ANSI / JIS / HG)",
            "desc": "Tabla verificada de 60 bridas DN25-DN300 en HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220 y GOST 33259-2015 Fila 1 con alertas de -5 mm (DN100 215 mm / PCD 180 mm), DN65, DN150, DN250/300.",
            "h1": "Referencia Rápida de Bridas Industriales DN25–DN300 (5 Normas)",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Nunca pida bridas de reemplazo solo por el DN nominal. En <code>DN100</code>, las 5 normas tienen 8 taladros, pero <strong>GOST 33259-2015 PN16 Fila 1</strong> mide <code>215 mm</code> de OD (5 mm menos que EN <code>220 mm</code>) sobre <code>PCD 180 mm</code>, mientras <strong>ANSI B16.5</strong> usa <code>190.5 mm</code> y <strong>JIS 10K</strong> usa <code>175 mm</code>.",
            "sec1_h2": "Trampas Dimensionales Críticas en Campo (GOST -5 mm / DN65 / DN150 / DN250–300)",
            "sec1_p": "Al relevar boquillas de intercambiadores sin planos, mida siempre OD, PCD, número de pernos y diámetro de taladro con calibrador:",
            "t1_h": ["Tamaño", "Trampa de Norma", "Cotas Críticas (mm)", "Verificación en Campo"],
            "sec2_h2": "Tabla Completa de 60 Bridas DN25–DN300 en 5 Normas (mm)",
            "sec2_p": "Datos exactos de nuestra base abierta. Descargue DXF R12 y STL/SCAD en /flanges/standards/dn100-gost-33259.html o /downloads/index.html.",
            "t2_h": ["DN / NPS", "Norma", "Clase", "OD (mm)", "PCD (mm)", "Pernos x Taladro", "Notas"],
        },
        "de": {
            "title": "DN25–DN300 Flanschtabelle nach 5 Normen (GOST / EN / ANSI / JIS / HG)",
            "desc": "60 geprüfte Flanschmaße DN25–DN300 für HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220 und GOST 33259-2015 Reihe 1 inkl. -5 mm Falle (DN100 215 mm / PCD 180 mm), DN65, DN150, DN250/300.",
            "h1": "Schnellreferenz Industrieflansche DN25–DN300 (5 internationale Normen)",
            "bluf": "<strong>Direkte Antwort:</strong> Bestellen Sie Anschlussflansche niemals nur nach Nennweite DN. Bei <code>DN100</code> besitzen alle 5 Normen 8 Bohrungen, jedoch hat <strong>GOST 33259-2015 PN16 Reihe 1</strong> einen Außendurchmesser von <code>215 mm</code> (5 mm kleiner als EN <code>220 mm</code>) bei <code>180 mm</code> Lochkreis, während <strong>ANSI B16.5</strong> <code>190.5 mm</code> und <strong>JIS 10K</strong> <code>175 mm</code> nutzen.",
            "sec1_h2": "Sechs kritische Flansch-Verwechslungsfallen vor Ort",
            "sec1_p": "Beim Aufmaß ohne Zeichnung müssen Außendurchmesser (AD), Lochkreisdurchmesser (PCD), Lochzahl und Bohrungsdurchmesser stets per Messschieber geprüft werden:",
            "t1_h": ["Nennweite", "Norm-Falle", "Kritische Maße (mm)", "Prüfmaßnahme vor Ort"],
            "sec2_h2": "Vollständige 60-Zeilen-Flanschtabelle DN25–DN300 (mm)",
            "sec2_p": "Direkt aus dem geprüften SSOT-Datensatz. DXF R12 und STL/SCAD stehen unter /flanges/standards/dn100-gost-33259.html und /downloads/index.html bereit.",
            "t2_h": ["DN / NPS", "Norm", "Druckstufe", "AD (mm)", "PCD (mm)", "Löcher x Ø (mm)", "Hinweise"],
        },
        "fr": {
            "title": "Référence Rapide Brides DN25–DN300 en 5 Normes (GOST / EN / ANSI / JIS / HG)",
            "desc": "Matrice vérifiée de 60 brides DN25-DN300 : HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220 et GOST 33259-2015 Rang 1 avec pièges -5 mm (DN100 215 mm / PCD 180 mm), DN65, DN150, DN250/300.",
            "h1": "Référence Rapide des Brides Industrielles DN25–DN300 (5 Normes)",
            "bluf": "<strong>Réponse Technique Directe :</strong> Ne commandez jamais une bride uniquement par son DN. En <code>DN100</code>, les 5 normes ont 8 trous, mais la norme <strong>GOST 33259-2015 PN16 Rang 1</strong> présente un diamètre extérieur de <code>215 mm</code> (5 mm sous l'EN <code>220 mm</code>) sur un <code>PCD 180 mm</code>, tandis que l'<strong>ANSI B16.5</strong> est à <code>190.5 mm</code> et la <strong>JIS 10K</strong> à <code>175 mm</code>.",
            "sec1_h2": "6 Pièges Dimensionnels Critiques sur Site",
            "sec1_p": "Lors du relevé d'une batterie existante sans plan, mesurez toujours DE, PCD, nombre de trous et diamètre de perçage au pied à coulisse :",
            "t1_h": ["Diamètre", "Piège de Norme", "Cotes Critiques (mm)", "Action de Contrôle"],
            "sec2_h2": "Table Complète des 60 Brides DN25–DN300 (5 Normes, mm)",
            "sec2_p": "Extraction directe de la base vérifiée. Fichiers DXF R12 et STL/SCAD sur /flanges/standards/dn100-gost-33259.html et /downloads/index.html.",
            "t2_h": ["DN / NPS", "Norme", "Classe", "DE (mm)", "PCD (mm)", "Trous x Ø (mm)", "Notes"],
        },
        "ja": {
            "title": "DN25–DN300 世界5規格フランジ早見表（JIS / EN / ANSI / GOST / HG）",
            "desc": "DN25-DN300 全60仕様フランジ寸法表（JIS B2220 10K・EN 1092-1・ANSI B16.5・GOST 33259-2015・HG/T 20592）。DN100 GOST 215mm/PCD 180mm差・DN65・DN150・DN250/300干渉罠を詳解。",
            "h1": "DN25–DN300 世界5規格フランジ寸法早見表（JIS・EN・ANSI・GOST・HG）",
            "bluf": "<strong>技術結論：</strong>呼び径 DN だけで交換用コイルのフランジを発注すると現場でボルトが通りません。例えば <code>DN100</code> は5規格すべてが8穴ですが、<strong>GOST 33259-2015 PN16 Row 1</strong> は外径 <code>215 mm</code>（EN <code>220 mm</code> より 5 mm 小）・<code>PCD 180 mm</code>、<strong>ANSI B16.5</strong> は <code>PCD 190.5 mm</code>、<strong>JIS 10K</strong> は <code>PCD 175 mm</code> と完全に非互換です。",
            "sec1_h2": "現場で発生しやすい6大フランジ寸法トラブル（GOST -5mm・DN65・DN150・DN250/300）",
            "sec1_p": "図面なしの現物交換時は、必ずノギスで外径（OD）・ピッチ円直径（PCD）・ボルト穴数・穴径を実測してください：",
            "t1_h": ["呼び径", "干渉トラップ", "重要数値 (mm)", "現場確認手順"],
            "sec2_h2": "DN25–DN300 5規格全60レコード完全寸法表 (mm)",
            "sec2_p": "SSOTデータセット直結表。DXF R12 や 3D STL/SCAD は /flanges/standards/dn100-gost-33259.html およびダウンロードページから無料取得できます。",
            "t2_h": ["DN / NPS", "規格", "圧力クラス", "外径 OD", "PCD", "穴数 x 穴径", "技術注記"],
        },
        "vi": {
            "title": "Tra cứu Nhanh Mặt bích DN25–DN300 theo 5 Tiêu chuẩn (GOST / EN / ANSI / JIS / HG)",
            "desc": "Bảng 60 quy cách mặt bích DN25-DN300 chuẩn HG/T 20592, EN 1092-1, ANSI B16.5, JIS B2220 và GOST 33259-2015 Row 1 kèm cảnh báo bẫy -5 mm (DN100 215 mm / PCD 180 mm), DN65, DN150, DN250/300.",
            "h1": "Bảng Tra cứu Nhanh Mặt bích Công nghiệp DN25–DN300 (5 Tiêu chuẩn)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Không bao giờ đặt hàng mặt bích chỉ dựa theo kích thước danh nghĩa DN. Tại <code>DN100</code>, cả 5 tiêu chuẩn đều có 8 lỗ nhưng <strong>GOST 33259-2015 PN16 Row 1</strong> có đường kính ngoài OD <code>215 mm</code> (nhỏ hơn EN <code>220 mm</code> đúng 5 mm) trên <code>PCD 180 mm</code>, còn <strong>ANSI B16.5</strong> là <code>190.5 mm</code> và <strong>JIS 10K</strong> là <code>175 mm</code>.",
            "sec1_h2": "6 Bẫy Sai lệch Kích thước Mặt bích Thường gặp (GOST -5 mm / DN65 / DN150 / DN250–300)",
            "sec1_p": "Khi đo mặt bích hiện hữu không có bản vẽ, luôn dùng thước kẹp đo OD, PCD, số lỗ và đường kính lỗ bulông:",
            "t1_h": ["Cỡ DN", "Loại sai lệch", "Thông số cần lưu ý (mm)", "Kiểm tra hiện trường"],
            "sec2_h2": "Bảng Đầy đủ 60 Quy cách Mặt bích DN25–DN300 theo 5 Tiêu chuẩn (mm)",
            "sec2_p": "Trích xuất trực tiếp từ bộ dữ liệu chuẩn. Tải bản vẽ DXF R12 và 3D STL/SCAD tại /flanges/standards/dn100-gost-33259.html hoặc /downloads/index.html.",
            "t2_h": ["DN / NPS", "Tiêu chuẩn", "Cấp áp", "OD (mm)", "PCD (mm)", "Số lỗ x Ø", "Ghi chú"],
        },
        "zh": {
            "title": "DN25–DN300 五国工业法兰快速对照表（国标/欧标/美标/日标/俄标）",
            "desc": "DN25-DN300 共 60 组五国法兰（HG/T 20592、EN 1092-1、ANSI B16.5、JIS B2220、GOST 33259-2015 PN16 第一系列）精确参数表，重点预警俄标外径小 5 mm、DN100 215 vs 220 mm、DN65/150/250/300 装错陷阱。",
            "h1": "DN25–DN300 五国工业法兰快速对照与防装错指南",
            "bluf": "<strong>核心工程直答：</strong>绝不能仅凭 DN 口径采购非标换热器接管法兰。以 <code>DN100</code> 为例，五大标准均为 8 个螺栓孔，但 <strong>GOST 33259-2015 PN16 第一系列</strong> 外径为 <code>215 mm</code>（比欧标 EN <code>220 mm</code> 小 5 mm）、<code>PCD 180 mm</code>；美标 <strong>ANSI B16.5</strong> 为 <code>PCD 190.5 mm</code>；日标 <strong>JIS 10K</strong> 为 <code>PCD 175 mm</code>，混装必然无法合孔。",
            "sec1_h2": "现场最易踩坑的 6 类法兰尺寸陷阱（俄标小 5mm / DN65 / DN150 / DN250–300）",
            "sec1_p": "无图测绘旧件法兰时，请务必用游标卡尺实测外径 OD、螺栓中心圆 PCD、孔数与孔径，对照下表排查陷阱：",
            "t1_h": ["公称通径", "错配陷阱类型", "关键尺寸对比 (mm)", "现场核对动作"],
            "sec2_h2": "DN25–DN300 五国标准全部 60 组精确尺寸表 (mm)",
            "sec2_p": "数据直接来自仓库只读 SSOT 数据库，可在 /flanges/standards/dn100-gost-33259.html 或下载中心免费获取对应 DXF R12 与 3D STL/SCAD 模型。",
            "t2_h": ["DN / 英寸", "执行标准", "压力等级", "外径 OD", "中心圆 PCD", "孔数 x 孔径", "工程提醒"],
        },
    },
    "no-drawing-moq1-replacement.html": {
        "en": {
            "title": "No-Drawing MOQ 1 Coil Replacement & 5-Step Field Survey Guide",
            "desc": "How to measure existing AHU or dryer coils without OEM drawings (MOQ 1): 5-step A x B x C x D + H/I/J/K protocol, LH/RH handing datum, 9.52/12.7/15.88 mm tubes, 6-14 FPI, and split-coil doorway checks.",
            "h1": "No-Drawing MOQ 1 Replacement Coil 5-Step Field Survey Protocol",
            "bluf": "<strong>Direct Engineering Answer:</strong> Even when OEM drawings are lost, <strong>MAZELU Heat Exchange</strong> fabricates exact-fit replacement coils from <strong>MOQ 1</strong> once you record the 5-step field survey: air-entering <code>LH/RH</code> handing, casing envelope <code>A x B x C x D</code>, corner-anchored header centerlines <code>H/I/J/K</code>, tube OD (<code>9.52 / 12.7 / 15.88 mm</code>), fin density (<code>6–14 FPI</code>), and flange PCD.",
            "sec1_h2": "5-Step Field Measurement Protocol (Zero Mirrored-Handing Errors)",
            "sec1_p": "Over 70% of replacement coil delays stem from mirrored Left-Hand / Right-Hand headers or measuring nozzle centerlines from a floating bolt flange rather than a fixed corner datum O(0,0).",
            "t1_h": ["Step", "Measurement Target", "Datum & Tolerances", "Common Field Pitfall to Avoid"],
            "sec2_h2": "Split-Coil Doorway Clearance & Tube/FPI Quick Matrix",
            "sec2_p": "For retrofits inside tight plant rooms (800–900 mm doors), specify 2 or 3 flanged split-coil modules with bolted intermediate frames and external equalizer headers.",
            "t2_h": ["Parameter", "Standard Options", "Recommended Range", "Engineering Check"],
        },
        "ru": {
            "title": "Замена теплообменников без чертежей (MOQ 1): 5-шаговый замер",
            "desc": "Методика замера сменных калориферов и воздухоохладителей без чертежей OEM (от 1 шт., MOQ 1): A x B x C x D + H/I/J/K, сторонность LH/RH, трубы 9.52/12.7/15.88 мм, плотность 6–14 FPI.",
            "h1": "Замена теплообменников без чертежей (MOQ 1): протокол замера из 5 шагов",
            "bluf": "<strong>Прямой инженерный ответ:</strong> При отсутствии оригинальных чертежей <strong>MAZELU Heat Exchange</strong> изготавливает точные аналоги от <strong>MOQ 1</strong> по 5-шаговому замеру: определение сторонности <code>LH/RH</code> лицом к потоку воздуха, габаритов <code>A x B x C x D</code>, координат патрубков <code>H/I/J/K</code>, диаметра труб (<code>9.52 / 12.7 / 15.88 мм</code>) и шага ребер (<code>6–14 FPI</code>).",
            "sec1_h2": "Протокол замера из 5 шагов (защита от зеркальной ошибки LH/RH)",
            "sec1_p": "Большинство сбоев при монтаже связано с зеркальным разворотом коллекторов или привязкой осей патрубков к подвижной кромке, а не к базовому углу O(0,0):",
            "t1_h": ["Шаг", "Объект замера", "База отсчета и допуски", "Типичная ошибка на объекте"],
            "sec2_h2": "Секционная разборка под дверные проемы и подбор труб/FPI",
            "sec2_p": "Если проем в венткамеру ограничен (800–900 мм), разбивайте теплообменник на 2–3 стыкуемых модуля с внешним уравнительным коллектором.",
            "t2_h": ["Параметр", "Стандартные варианты", "Рабочий диапазон", "Контрольная проверка"],
        },
        "es": {
            "title": "Reemplazo MOQ 1 Sin Planos y Levantamiento en 5 Pasos (A x B x C x D)",
            "desc": "Cómo medir baterías AHU o de secadero sin planos OEM (MOQ 1): protocolo A x B x C x D + H/I/J/K, mano LH/RH, tubos 9.52/12.7/15.88 mm, 6-14 FPI y módulos divididos para puertas estrechas.",
            "h1": "Protocolo de Levantamiento en 5 Pasos para Reemplazo Sin Planos (MOQ 1)",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Incluso sin planos OEM, <strong>MAZELU Heat Exchange</strong> fabrica baterías de reemplazo desde <strong>MOQ 1</strong> con el protocolo de 5 pasos: mano <code>LH/RH</code> frente a la entrada de aire, marco <code>A x B x C x D</code>, ejes de colectores <code>H/I/J/K</code>, diámetro de tubo (<code>9.52 / 12.7 / 15.88 mm</code>), densidad (<code>6–14 FPI</code>) y brida verificada.",
            "sec1_h2": "Protocolo de Medición en 5 Pasos (Cero Errores de Mano Espejada)",
            "sec1_p": "Más del 70% de los problemas de instalación en reemplazos provienen de invertir izquierda/derecha (LH/RH) o medir ejes desde bordes flotantes en vez del origen O(0,0):",
            "t1_h": ["Paso", "Objetivo de Medición", "Referencia y Tolerancia", "Error Común a Evitar"],
            "sec2_h2": "Baterías Divididas para Puertas Estrechas y Matriz Tubo/FPI",
            "sec2_p": "Para salas técnicas con accesos de 800–900 mm, especifique módulos divididos en 2 o 3 secciones con marcos abulonados.",
            "t2_h": ["Parámetro", "Opciones Estándar", "Rango Recomendado", "Verificación Técnica"],
        },
        "de": {
            "title": "Ersatzregister ohne Zeichnung (MOQ 1): 5-Schritte-Aufmaßprotokoll",
            "desc": "Vor-Ort-Aufmaß für RLT- und Trocknerregister ohne OEM-Zeichnung (ab MOQ 1): A x B x C x D + H/I/J/K, LH/RH-Seite, 9.52/12.7/15.88 mm Rohre, 6-14 FPI & geteilte Register für enge Türen.",
            "h1": "5-Schritte-Aufmaßprotokoll für Ersatzregister ohne Zeichnung (MOQ 1)",
            "bluf": "<strong>Direkte Antwort:</strong> Auch ohne OEM-Zeichnung fertigt <strong>MAZELU Heat Exchange</strong> passgenaue Ersatzregister ab <strong>MOQ 1</strong> nach dem 5-Schritte-Protokoll: Anschlussseite <code>LH/RH</code> gegen Lufteintritt, Gehäuse <code>A x B x C x D</code>, Stutzenachsen <code>H/I/J/K</code> ab Ecke O(0,0), Rohr-AD (<code>9.52 / 12.7 / 15.88 mm</code>) und <code>6–14 FPI</code>.",
            "sec1_h2": "5-Schritte-Aufmaßprotokoll (Keine spiegelverkehrten Anschlüsse)",
            "sec1_p": "Die meisten Montageprobleme entstehen durch verwechselte LH/RH-Seiten oder Stutzenmaße ab beweglichen Rahmenkanten statt ab dem festen Nullpunkt O(0,0):",
            "t1_h": ["Schritt", "Messgröße", "Bezugspunkt & Toleranz", "Häufiger Messfehler"],
            "sec2_h2": "Geteilte Register für Türdurchgänge & Rohr-/FPI-Auswahl",
            "sec2_p": "Bei engen Technikräumen (800–900 mm Türbreite) empfehlen wir 2–3 verschraubte Teilmodule mit externem Sammelrohr.",
            "t2_h": ["Parameter", "Standardwerte", "Empfohlener Bereich", "Technische Prüfung"],
        },
        "fr": {
            "title": "Remplacement Sans Plan MOQ 1 : Protocole de Relevé en 5 Étapes",
            "desc": "Mesurer une batterie CTA ou séchoir sans plan OEM (MOQ 1) : protocole A x B x C x D + H/I/J/K, côté LH/RH, tubes 9.52/12.7/15.88 mm, 6-14 FPI et batteries fractionnées.",
            "h1": "Protocole de Relevé sur Site en 5 Étapes Sans Plan (MOQ 1)",
            "bluf": "<strong>Réponse Technique Directe :</strong> Sans plan d'origine, <strong>MAZELU Heat Exchange</strong> fabrique des batteries sur mesure dès <strong>MOQ 1</strong> via le relevé en 5 étapes : main <code>LH/RH</code> face à l'entrée d'air, caisson <code>A x B x C x D</code>, axes collecteurs <code>H/I/J/K</code> depuis O(0,0), tube (<code>9.52 / 12.7 / 15.88 mm</code>) et pas (<code>6–14 FPI</code>).",
            "sec1_h2": "Protocole de Mesure en 5 Étapes (Zéro Inversion Gauche/Droite)",
            "sec1_p": "La majorité des erreurs de pose viennent d'une confusion LH/RH ou de cotes prises depuis un profilé flottant au lieu du coin fixe O(0,0) :",
            "t1_h": ["Étape", "Grandeur Mesurée", "Référentiel & Tolérance", "Erreur Terrain à Éviter"],
            "sec2_h2": "Batteries Fractionnées pour Portes Étroites & Grille Tube/FPI",
            "sec2_p": "Pour un passage par porte de 800–900 mm, prévoyez 2 ou 3 sections boulonnées avec collecteurs extérieurs.",
            "t2_h": ["Paramètre", "Options Standard", "Plage Recommandée", "Contrôle Technique"],
        },
        "ja": {
            "title": "図面なし MOQ 1 コイル交換・現場5段階採寸プロトコル",
            "desc": "図面のない空調機(AHU)・乾燥機コイルを MOQ 1 から製作するための5段階採寸法：A x B x C x D + H/I/J/K 基準点、LH/RH 勝手判定、9.52/12.7/15.88 mm 管径、6-14 FPI、分割搬入。",
            "h1": "図面なし MOQ 1 交換コイル 現場5段階採寸プロトコル",
            "bluf": "<strong>技術結論：</strong>純正図面を紛失していても、空気入口面に正対した <code>LH/RH</code> 配管勝手、ケーシング外寸 <code>A x B x C x D</code>、固定角 O(0,0) 基準のヘッダー芯 <code>H/I/J/K</code>、管外径（<code>9.52 / 12.7 / 15.88 mm</code>）、フィン密度（<code>6–14 FPI</code>）の5項目を実測すれば、<strong>MAZELU Heat Exchange</strong> は <strong>MOQ 1</strong> から完全互換コイルを製作できます。",
            "sec1_h2": "左右逆勝手を防ぐ5段階現場採寸手順",
            "sec1_p": "交換現場トラブルの多くは、配管の左右勝手（LH/RH）の取り違えや、基準角 O(0,0) 以外からの寸法計測に起因します：",
            "t1_h": ["手順", "採寸対象", "基準点・許容差", "現場で避けるべき誤り"],
            "sec2_h2": "800 mm 搬入口向け分割コイル設計と管径・FPI早見表",
            "sec2_p": "機械室扉が 800–900 mm の場合、フランジ付き2～3分割モジュール構造にして現場内で連結します。",
            "t2_h": ["仕様項目", "標準オプション", "推奨範囲", "確認ポイント"],
        },
        "vi": {
            "title": "Thay thế Dàn Coil Không Bản vẽ MOQ 1 & Quy trình Đo 5 Bước",
            "desc": "Hướng dẫn đo dàn coil AHU/máy sấy khi mất bản vẽ gốc (MOQ 1): quy trình 5 bước A x B x C x D + H/I/J/K, xác định hướng LH/RH, ống 9.52/12.7/15.88 mm, 6-14 FPI và chia module qua cửa hẹp.",
            "h1": "Quy trình Đo Hiện trường 5 Bước Thay thế Coil Không Cần Bản vẽ (MOQ 1)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Ngay cả khi thất lạc bản vẽ OEM, <strong>MAZELU Heat Exchange</strong> vẫn gia công chính xác từ <strong>MOQ 1</strong> qua 5 bước đo: hướng ống <code>LH/RH</code> khi đứng đối diện luồng gió vào, khung <code>A x B x C x D</code>, tọa độ tâm ống góp <code>H/I/J/K</code> từ gốc O(0,0), cỡ ống (<code>9.52 / 12.7 / 15.88 mm</code>) và bước cánh (<code>6–14 FPI</code>).",
            "sec1_h2": "Quy trình Đo đạc 5 Bước (Tránh Lỗi Ngược Hướng LH/RH)",
            "sec1_p": "Hơn 70% sai sót lắp đặt phát sinh do nhầm hướng trái/phải (LH/RH) hoặc đo tâm ống góp từ thanh gá di động thay vì góc cố định O(0,0):",
            "t1_h": ["Bước", "Hạng mục đo", "Gốc chuẩn & Dung sai", "Sai lầm thường gặp"],
            "sec2_h2": "Giải pháp Chia Module Qua Cửa 800 mm & Bảng Cỡ Ống / FPI",
            "sec2_p": "Với phòng máy cửa hẹp 800–900 mm, hãy đặt dạng 2–3 module ghép mặt bích trung gian.",
            "t2_h": ["Thông số", "Tùy chọn chuẩn", "Dải khuyến nghị", "Kiểm tra kỹ thuật"],
        },
        "zh": {
            "title": "无图旧件 MOQ 1 替换与 5 步现场测绘防镜像指南",
            "desc": "无原厂图纸条件下 MOQ 1 起订替换表冷器/烘干机盘管：5步 A×B×C×D + H/I/J/K 测绘法、正对迎风面左右手 LH/RH 判定、9.52/12.7/15.88 mm 管径、6–14 FPI 与 800 mm 门洞分体方案。",
            "h1": "无图旧件 MOQ 1 替换与 5 步现场测绘防镜像协议",
            "bluf": "<strong>核心工程直答：</strong>即使原始图纸遗失，只要按 5 步测绘采集迎风面 <code>LH/RH</code> 接管方向、外框 <code>A × B × C × D</code>、角基准接管中心 <code>H/I/J/K</code>、基管外径（<code>9.52 / 12.7 / 15.88 mm</code>）与翅片密度（<code>6–14 FPI</code>）并实测法兰 PCD，<strong>玛泽路换热</strong>（MAZELU Heat Exchange）即可在无锡胡埭车间按 <strong>MOQ 1 台</strong>复刻并出 2D 图纸签字确认。",
            "sec1_h2": "5 步现场测绘流程（彻底杜绝左右接管镜像装反）",
            "sec1_p": "旧件替换现场逾七成返工源于“人站反面判左右手”或“从活动边框而非固定底角 O(0,0) 量取接管中心距”：",
            "t1_h": ["步骤", "测绘对象", "基准原点与精度要求", "现场最易犯的错误"],
            "sec2_h2": "窄门洞分体拼装方案与管径/片距选型要点",
            "sec2_p": "当机房通道或门洞仅 800–900 mm 时，建议采用 2–3 段法兰式分体拼装盘管与外置总汇集管。",
            "t2_h": ["核心参数", "常见可选规格", "推荐范围", "工程核对要点"],
        },
    },
    "nd-steel-acid-dew-point-guide.html": {
        "en": {
            "title": "09CrCuSb ND Steel & Verhoff-Banchero Acid Dew-Point Selection Guide",
            "desc": "Verhoff-Banchero sulfuric-acid dew-point calculation (8% H2O, 10 ppm SO3 -> 135.1 C) and 09CrCuSb ND steel selection for atmospheric (<0.1 MPa) flue-gas air preheaters citing GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096, and 50% H2SO4 at 70°C evaluation.",
            "h1": "09CrCuSb (ND Steel) &amp; Verhoff-Banchero Acid Dew-Point Guide (&lt; 0.1 MPa)",
            "bluf": "<strong>Direct Engineering Answer:</strong> Under the Verhoff-Banchero correlation, flue gas with <code>8% H2O</code> and <code>10 ppm SO3</code> condenses sulfuric acid at <code>135.1 °C</code>. For atmospheric (<code>&lt; 0.1 MPa</code>) flue-gas air preheaters where cold-end tube walls drop near or below acid dew point, specify <strong>09CrCuSb (ND steel)</strong> high-frequency welded finned modules rather than 20# carbon steel or 316L (public material standards background: <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code>, and the <code>50% H2SO4 at 70°C</code> immersion method).",
            "sec1_h2": "Verhoff-Banchero Formula & Calibration Points",
            "sec1_p": "The Verhoff-Banchero (1974) correlation computes sulfuric-acid dew point T_dp (K) from partial pressures P_H2O and P_SO3 in mmHg: 1000 / T_dp = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3). Note: MAZELU Heat Exchange supplies atmospheric (< 0.1 MPa / PED Art. 4(3) SEP) flue-gas air preheaters ONLY; statutory TSG 11-2020 power-plant pressure-retaining parts are strictly outside supply scope.",
            "t1_h": ["Flue-Gas H2O (%)", "SO3 (ppm)", "Acid Dew Point T_dp (°C)", "Recommended Cold-End Material (< 0.1 MPa)"],
            "sec2_h2": "09CrCuSb vs 316L vs 304 vs 20# Public Material Standards Context",
            "sec2_p": "Public Chinese national and petrochemical standards (GB/T 41999, GB 150.2-2011, GB 3087 seamless base-tube reference, NB/T 47019, SH/T 3096) characterize 09CrCuSb Cr-Cu-Sb low-alloy steel using the standardized 50% H2SO4 at 70°C immersion evaluation method as public material reference background (not a factory lab report). Compare operating boundaries below:",
            "t2_h": ["Alloy", "Public Standard Context", "Sulfuric Acid Dew-Point Fit", "Chloride / Salt Fog & Scope Boundary"],
        },
        "ru": {
            "title": "Сталь 09CrCuSb (ND Steel) и расчет точки росы H2SO4 (Verhoff-Banchero)",
            "desc": "Расчет сернокислотной точки росы по Verhoff-Banchero (8% H2O, 10 ppm SO3 -> 135.1 °C) и выбор стали 09CrCuSb для атмосферных (<0.1 MPa) подогревателей воздуха. Ссылки на стандарты GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 и метод 50% H2SO4 at 70°C.",
            "h1": "Сталь 09CrCuSb (ND Steel) и точка росы серной кислоты (&lt; 0.1 MPa)",
            "bluf": "<strong>Прямой инженерный ответ:</strong> По формуле Verhoff-Banchero при <code>8% H2O</code> и <code>10 ppm SO3</code> точка росы кислоты равна <code>135.1 °C</code>. Для атмосферных (<code>&lt; 0.1 MPa</code>) воздухоподогревателей дымовых газов при риске конденсации на холодном конце применяют <strong>09CrCuSb (ND steel)</strong> с ВЧ-оребрением (справочная база публичных стандартов: <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code> и стандартный метод <code>50% H2SO4 at 70°C</code>).",
            "sec1_h2": "Формула Verhoff-Banchero и контрольные точки расчета",
            "sec1_p": "Зависимость Verhoff-Banchero (1974): 1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3), где давления в мм рт. ст. Граница поставки MAZELU Heat Exchange: только атмосферные (< 0.1 MPa / PED Art. 4(3) SEP) газовые теплообменники.",
            "t1_h": ["Влага H2O (%)", "SO3 (ppm)", "Точка росы T_dp (°C)", "Рекомендованный сплав (< 0.1 MPa)"],
            "sec2_h2": "Сравнение 09CrCuSb, 316L, 304 и 20# по публичным стандартам",
            "sec2_p": "Стандарты GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019 и SH/T 3096 описывают методику оценки стали 09CrCuSb в растворе 50% H2SO4 at 70°C исключительно как общедоступную нормативную справку (без фабрикации заводских протоколов):",
            "t2_h": ["Сталь / Сплав", "Нормативный контекст", "Стойкость к кислотной точке росы", "Ограничения по хлоридам и давлению"],
        },
        "es": {
            "title": "Acero ND 09CrCuSb y Cálculo del Punto de Rocío Ácido (Verhoff-Banchero)",
            "desc": "Correlación Verhoff-Banchero (8% H2O, 10 ppm SO3 -> 135.1 °C) y selección de acero ND 09CrCuSb para precalentadores atmosféricos (<0.1 MPa) citando GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 y método 50% H2SO4 at 70°C.",
            "h1": "Acero ND 09CrCuSb y Guía de Punto de Rocío Ácido (&lt; 0.1 MPa)",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Según Verhoff-Banchero, un gas con <code>8% H2O</code> y <code>10 ppm SO3</code> condensa ácido sulfúrico a <code>135.1 °C</code>. Para precalentadores atmosféricos (<code>&lt; 0.1 MPa</code>) expuestos en la zona fría, especifique módulos soldados HF en <strong>09CrCuSb (ND steel)</strong> según contexto público de normas <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code> y método <code>50% H2SO4 at 70°C</code>.",
            "sec1_h2": "Fórmula de Verhoff-Banchero y Puntos de Calibración",
            "sec1_p": "La ecuación 1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3) determina la temperatura de condensación ácida. Alcance estricto: servicio atmosférico (< 0.1 MPa / PED Art. 4(3) SEP).",
            "t1_h": ["H2O en Gas (%)", "SO3 (ppm)", "Punto Rocío T_dp (°C)", "Material Recomendado (< 0.1 MPa)"],
            "sec2_h2": "Comparativa 09CrCuSb vs 316L vs 304 vs 20# en Normas Públicas",
            "sec2_p": "Las normas chinas públicas (GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096) definen el ensayo de inmersión en 50% H2SO4 at 70°C como referencia estándar de material (sin fabricar informes de laboratorio propios):",
            "t2_h": ["Aleación", "Referencia Normativa Pública", "Desempeño ante Ácido Sulfúrico", "Límites de Cloruros y Presión"],
        },
        "de": {
            "title": "09CrCuSb ND-Stahl & Schwefelsäuretaupunkt (Verhoff-Banchero)",
            "desc": "Berechnung des Säuretaupunkts nach Verhoff-Banchero (8% H2O, 10 ppm SO3 -> 135.1 °C) und Werkstoffwahl 09CrCuSb ND-Stahl für atmosphärische Rauchgasvorwärmer (<0.1 MPa) gemäß GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 & 50% H2SO4 at 70°C.",
            "h1": "09CrCuSb (ND-Stahl) &amp; Verhoff-Banchero Säuretaupunkt (&lt; 0.1 MPa)",
            "bluf": "<strong>Direkte Antwort:</strong> Nach Verhoff-Banchero liegt der Säuretaupunkt bei <code>8% H2O</code> und <code>10 ppm SO3</code> bei <code>135.1 °C</code>. Für atmosphärische (<code>&lt; 0.1 MPa</code>) Rauchgas-Luftvorwärmer am Kaltende eignet sich HF-geschweißter <strong>09CrCuSb (ND-Stahl)</strong> im Kontext der öffentlichen Normen <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code> sowie der Prüfmethode <code>50% H2SO4 at 70°C</code>.",
            "sec1_h2": "Verhoff-Banchero-Formel & Kalibrierpunkte",
            "sec1_p": "Formel (1974): 1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3) mit Partialdrücken in mmHg. Gilt ausschließlich für atmosphärische Vorwärmer (< 0.1 MPa / PED Art. 4(3) SEP).",
            "t1_h": ["H2O-Anteil (%)", "SO3 (ppm)", "Taupunkt T_dp (°C)", "Empfohlener Werkstoff (< 0.1 MPa)"],
            "sec2_h2": "Werkstoffvergleich 09CrCuSb vs. 316L vs. 304 vs. 20#",
            "sec2_p": "Öffentliche chinesische Normen (GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096) referenzieren die Auslagerung in 50% H2SO4 at 70°C ausschließlich als normativen Hintergrund (keine erfundenen Werksprüfberichte):",
            "t2_h": ["Werkstoff", "Öffentlicher Normbezug", "Verhalten am Säuretaupunkt", "Chlorid- & Druckgrenzen"],
        },
        "fr": {
            "title": "Acier ND 09CrCuSb & Calcul du Point de Rosée Acide (Verhoff-Banchero)",
            "desc": "Corrélation Verhoff-Banchero (8% H2O, 10 ppm SO3 -> 135.1 °C) et choix de l'acier 09CrCuSb pour préchauffeurs atmosphériques (<0.1 MPa) selon normes publiques GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 et méthode 50% H2SO4 at 70°C.",
            "h1": "Acier ND 09CrCuSb &amp; Point de Rosée Acide Verhoff-Banchero (&lt; 0.1 MPa)",
            "bluf": "<strong>Réponse Technique Directe :</strong> Selon Verhoff-Banchero, un gaz à <code>8% H2O</code> et <code>10 ppm SO3</code> condense l'acide sulfurique à <code>135.1 °C</code>. Pour les préchauffeurs d'air atmosphériques (<code>&lt; 0.1 MPa</code>) en zone froide, privilégiez les tubes soudés HF en <strong>09CrCuSb (ND steel)</strong> (contexte normatif public : <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code> et essai <code>50% H2SO4 at 70°C</code>).",
            "sec1_h2": "Formule de Verhoff-Banchero & Points de Référence",
            "sec1_p": "1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3) avec pressions partielles en mmHg. Périmètre strictement atmosphérique (< 0.1 MPa / PED Art. 4(3) SEP).",
            "t1_h": ["Vapeur H2O (%)", "SO3 (ppm)", "Point de Rosée T_dp (°C)", "Alliage Recommandé (< 0.1 MPa)"],
            "sec2_h2": "Comparatif Normatif : 09CrCuSb vs 316L vs 304 vs 20#",
            "sec2_p": "Les normes publiques chinoises (GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096) mentionnent la méthode d'immersion 50% H2SO4 at 70°C comme référence standard générale (sans jamais inventer de rapport d'essai) :",
            "t2_h": ["Alliage", "Normes Publiques", "Tenue au Point de Rosée Acide", "Limites Chlorures & Pression"],
        },
        "ja": {
            "title": "09CrCuSb ND鋼と Verhoff-Banchero 硫酸露点計算ガイド",
            "desc": "Verhoff-Banchero 硫酸露点式（8% H2O・10 ppm SO3 -> 135.1 °C）と大気圧(<0.1 MPa)排ガス空気予熱器向け 09CrCuSb ND鋼の選定。公開規格 GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 および 50% H2SO4 at 70°C 評価法を解説。",
            "h1": "09CrCuSb（ND鋼）と硫酸露点腐食選定ガイド（&lt; 0.1 MPa）",
            "bluf": "<strong>技術結論：</strong>Verhoff-Banchero 式によれば <code>8% H2O</code>・<code>10 ppm SO3</code> の排ガスは <code>135.1 °C</code> で硫酸結露します。大気圧（<code>&lt; 0.1 MPa</code>）排ガス空気予熱器の低温端には <code>20#</code> 炭素鋼や <code>316L</code> ではなく高周波溶接 <strong>09CrCuSb（ND鋼）</strong>を選定します（公開材料規格背景：<code>GB/T 41999</code>・<code>GB 150.2-2011</code>・<code>GB 3087</code>・<code>NB/T 47019</code>・<code>SH/T 3096</code> および <code>50% H2SO4 at 70°C</code> 浸漬評価法）。",
            "sec1_h2": "Verhoff-Banchero 硫酸露点計算式と基準点",
            "sec1_p": "1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3)（分圧単位 mmHg）。対応範囲は大気圧・微正圧（< 0.1 MPa / PED Art. 4(3) SEP）の予熱器モジュールに限定されます。",
            "t1_h": ["水分 H2O (%)", "SO3 (ppm)", "硫酸露点 T_dp (°C)", "推奨低温端材質 (< 0.1 MPa)"],
            "sec2_h2": "公開国家規格に基づく 09CrCuSb / 316L / 304 / 20# 比較",
            "sec2_p": "GB/T 41999、GB 150.2-2011、GB 3087、NB/T 47019、SH/T 3096 の公開規格では 50% H2SO4 at 70°C 浸漬法が材料規格評価背景として定義されています（自社試験成績書の捏造は一切行いません）：",
            "t2_h": ["鋼種", "公開規格背景", "硫酸露点腐食への適合性", "塩化物環境・圧力範囲の境界"],
        },
        "vi": {
            "title": "Thép ND 09CrCuSb & Công thức Điểm Sương Axit Verhoff-Banchero",
            "desc": "Tính điểm sương axit sunfuric theo Verhoff-Banchero (8% H2O, 10 ppm SO3 -> 135.1 °C) và chọn thép ND 09CrCuSb cho bộ sấy khí thải khí quyển (<0.1 MPa), trích dẫn GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 và phương pháp 50% H2SO4 at 70°C.",
            "h1": "Hướng dẫn Thép ND 09CrCuSb &amp; Điểm Sương Axit (&lt; 0.1 MPa)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Theo tương quan Verhoff-Banchero, khói thải chứa <code>8% H2O</code> và <code>10 ppm SO3</code> sẽ ngưng tụ axit sunfuric tại <code>135.1 °C</code>. Với bộ gia nhiệt không khí khói thải áp suất khí quyển (<code>&lt; 0.1 MPa</code>), hãy dùng ống hàn cao tần <strong>09CrCuSb (thép ND)</strong> thay cho 20# hoặc 316L (nền tảng tiêu chuẩn công khai: <code>GB/T 41999</code>, <code>GB 150.2-2011</code>, <code>GB 3087</code>, <code>NB/T 47019</code>, <code>SH/T 3096</code> và phương pháp ngâm <code>50% H2SO4 at 70°C</code>).",
            "sec1_h2": "Công thức Verhoff-Banchero & Bảng Điểm Chuẩn",
            "sec1_p": "1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3) (áp suất riêng phần tính theo mmHg). Phạm vi cung cấp giới hạn ở thiết bị khí quyển (< 0.1 MPa / PED Art. 4(3) SEP).",
            "t1_h": ["H2O trong khói (%)", "SO3 (ppm)", "Điểm sương T_dp (°C)", "Vật liệu đề xuất (< 0.1 MPa)"],
            "sec2_h2": "So sánh 09CrCuSb với 316L, 304 và 20# theo Tiêu chuẩn Công khai",
            "sec2_p": "Các tiêu chuẩn GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019 và SH/T 3096 nêu phương pháp đánh giá ngâm trong dung dịch 50% H2SO4 at 70°C như tài liệu nền tảng tiêu chuẩn vật liệu công khai (tuyệt đối không bịa đặt báo cáo thí nghiệm):",
            "t2_h": ["Mác thép", "Tiêu chuẩn công khai", "Khả năng chịu điểm sương axit", "Giới hạn Clorua & Áp suất"],
        },
        "zh": {
            "title": "09CrCuSb ND钢与含硫烟气酸露点（Verhoff-Banchero）选材指南",
            "desc": "Verhoff-Banchero 硫酸露点公式核算（8% H2O、10 ppm SO3 对应 135.1 °C）与常压(<0.1 MPa)烟气空气预热器选用 09CrCuSb ND 钢边界，引用公开标准 GB/T 41999、GB 150.2-2011、GB 3087、NB/T 47019、SH/T 3096 与 50% H2SO4 at 70°C 评估背景。",
            "h1": "09CrCuSb（ND 钢）与含硫烟气酸露点选材指南（&lt; 0.1 MPa）",
            "bluf": "<strong>核心工程直答：</strong>按 Verhoff-Banchero 公式核算，含 <code>8% H2O</code> 与 <code>10 ppm SO3</code> 的烟气酸露点约为 <code>135.1 °C</code>。在常压微正压（<code>&lt; 0.1 MPa</code> / 欧盟 PED Art. 4(3) SEP，非 TSG 11-2020 锅炉受压元件）烟气空气预热器冷端壁温接近或低于露点时，应选用高频焊 <strong>09CrCuSb（ND 钢）</strong>替代 20# 碳钢与 316L（公开材料标准背景：<code>GB/T 41999</code>、<code>GB 150.2-2011</code>、<code>GB 3087</code>、<code>NB/T 47019</code>、<code>SH/T 3096</code> 及 <code>50% H2SO4 at 70°C</code> 浸泡评价方法）。",
            "sec1_h2": "Verhoff-Banchero 酸露点公式与标定工况点",
            "sec1_p": "计算公式：1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3)（分压单位 mmHg）。玛泽路换热仅承接 < 0.1 MPa 常压烟气空气预热器非标模块，严格不承接法定锅炉受压元件。",
            "t1_h": ["烟气水蒸气 (%)", "SO3 浓度 (ppm)", "酸露点 T_dp (°C)", "常压冷端推荐材质 (< 0.1 MPa)"],
            "sec2_h2": "09CrCuSb 与 316L / 304 / 20# 公开材料标准背景对比",
            "sec2_p": "公开国家与行业标准（GB/T 41999、GB 150.2-2011、GB 3087 无缝基管参考、NB/T 47019、SH/T 3096）将 50% H2SO4 at 70°C 浸泡耐蚀评价方法作为 09CrCuSb 材料特性的公开标准背景（严禁据此编造本厂实验室挂片报告）：",
            "t2_h": ["材质牌号", "公开参考标准", "耐硫酸露点凝结适应性", "氯离子与合规边界说明"],
        },
    },
}


PAGES_5_TO_8: Dict[str, Dict[str, Dict[str, Any]]] = {
    "ahu-chilled-water-coil-guide.html": {
        "en": {
            "title": "AHU Chilled-Water & HVAC Replacement Coil Guide (9.52 / 12.7 mm)",
            "desc": "Custom replacement AHU chilled-water coils (MOQ 1): 9.52 mm / 12.7 mm / 15.88 mm tubes, 10-14 FPI plate-collar fins, coastal 316L +15-25% area compensation, <= 2.5 m/s carryover limit, and split-coil retrofits.",
            "h1": "AHU Chilled-Water &amp; HVAC Replacement Coil Engineering Guide",
            "bluf": "<strong>Direct Engineering Answer:</strong> Standard indoor AHU chilled-water coils use <code>9.52 mm</code> or <code>12.7 mm</code> Copper (TP2) tubes with <code>10–14 FPI</code> plate-collar aluminum fins at face velocity <code>&lt;= 2.5 m/s</code> to prevent condensate carryover. In coastal salt-mist zones (Singapore, Gulf, Australia), upgrade to <strong>316L stainless</strong> tubes/fins/casing with <code>+15% to +25%</code> surface area (extra rows) to offset lower thermal conductivity.",
            "sec1_h2": "AHU Duty Sizing Matrix (Rows, Tube OD, FPI & Face Velocity)",
            "sec1_p": "Verify both sensible and latent cooling load, glycol freeze-protection percentage, and existing chilled-water delta-T (typically 7/12 °C) before locking row count and circuiting:",
            "t1_h": ["AHU Environment", "Tube OD & Alloy", "Fin Density & Process", "Design Limits & Split-Coil Note"],
            "sec2_h2": "Cu/Al vs Cu/Cu vs Coastal 316L Replacement Trade-Offs",
            "sec2_p": "Never mix bare copper headers with untreated coastal air where ammonia or chlorides accelerate galvanic corrosion at the aluminum collar. Compare whitelisted options:",
            "t2_h": ["Configuration", "Thermal Conductivity", "Salt-Mist & Washdown Resistance", "Area Compensation & Frame"],
        },
        "ru": {
            "title": "Водяные охладители и теплообменники для AHU (9.52 / 12.7 мм)",
            "desc": "Замена водяных воздухоохладителей AHU от 1 шт. (MOQ 1): труба 9.52 / 12.7 / 15.88 мм, 10–14 FPI пластинчатое оребрение, прибрежная сталь 316L (+15–25% площади), скорость <= 2.5 м/с.",
            "h1": "Инженерное руководство по замене водяных охладителей AHU",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Для стандартных чистых AHU применяют медную трубу (TP2) <code>9.52</code> или <code>12.7 мм</code> с алюминиевыми ламелями <code>10–14 FPI</code> при скорости воздуха <code>&lt;= 2.5 м/с</code> против уноса влаги. В морском и солевом климате переходите на нержавеющую сталь <strong>316L</strong> с запасом поверхности теплообмена <code>+15–25%</code>.",
            "sec1_h2": "Матрица подбора секций охлаждения AHU (рядность, диаметр, FPI)",
            "sec1_p": "Перед фиксацией числа ходов и рядности проверьте явную и скрытую холодопроизводительность, концентрацию гликоля и перепад температур воды (обычно 7/12 °C):",
            "t1_h": ["Среда эксплуатации AHU", "Диаметр и сплав трубы", "Шаг FPI и оребрение", "Скорость и модульное деление"],
            "sec2_h2": "Сравнение Cu/Al, Cu/Cu и морского исполнения 316L",
            "sec2_p": "В прибрежных зонах и при частой санитарной мойке пара Cu/Al подвержена гальванической коррозии. Оцените разрешенные конфигурации:",
            "t2_h": ["Конфигурация", "Теплопроводность", "Стойкость к соли и мойке", "Компенсация площади и рама"],
        },
        "es": {
            "title": "Baterías de Agua Fría para UTA / HVAC (Reemplazo 9.52 / 12.7 mm)",
            "desc": "Reemplazo de baterías de agua fría UTA (MOQ 1): tubos 9.52 / 12.7 / 15.88 mm, aleta collar 10-14 FPI, acero 316L costero (+15-25% superficie), velocidad <= 2.5 m/s y secciones divididas.",
            "h1": "Guía Técnica de Baterías de Agua Fría para UTA y Climatización",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Las baterías UTA estándar usan tubo de cobre (TP2) de <code>9.52</code> o <code>12.7 mm</code> con aleta collar de aluminio a <code>10–14 FPI</code> y velocidad frontal <code>&lt;= 2.5 m/s</code> para evitar arrastre de condensado. En zonas costeras salinas, migre a <strong>acero inoxidable 316L</strong> añadiendo <code>+15% a +25%</code> de área térmica.",
            "sec1_h2": "Matriz de Dimensionamiento UTA (Filas, Diámetro, FPI y Velocidad)",
            "sec1_p": "Verifique la carga sensible y latente, porcentaje de glicol y salto térmico de agua fría (típico 7/12 °C) antes de definir circuitos:",
            "t1_h": ["Entorno UTA", "Diámetro y Aleación", "FPI y Proceso de Aleta", "Límites y Secciones Divididas"],
            "sec2_h2": "Comparativa de Reemplazo: Cu/Al vs Cu/Cu vs 316L Costero",
            "sec2_p": "Evite la corrosión galvánica entre aluminio y cobre en atmósferas marinas o lavados químicos:",
            "t2_h": ["Configuración", "Conductividad Térmica", "Resistencia a Niebla Salina", "Compensación de Área y Marco"],
        },
        "de": {
            "title": "RLT-Kaltwasserregister & HVAC-Ersatzregister (9.52 / 12.7 mm)",
            "desc": "Maßgefertigte RLT-Kaltwasserregister (MOQ 1): 9.52 / 12.7 / 15.88 mm Rohre, 10-14 FPI Kragenlamellen, Küsten-316L (+15-25% Fläche), <= 2.5 m/s Tropfenschutz & geteilte Register.",
            "h1": "Leitfaden für RLT-Kaltwasser- und HVAC-Ersatzregister",
            "bluf": "<strong>Direkte Antwort:</strong> Standard-Kaltwasserregister nutzen Kupferrohre (TP2) mit <code>9.52</code> oder <code>12.7 mm</code> und aufgeweitete Aluminium-Kragenlamellen (<code>10–14 FPI</code>) bei <code>&lt;= 2.5 m/s</code> Stirnflächengeschwindigkeit gegen Tropfenriss. In Küstenlagen empfehlen wir <strong>Edelstahl 316L</strong> mit <code>+15% bis +25%</code> Flächenreserve.",
            "sec1_h2": "Auslegungsmatrix für RLT-Register (Reihen, AD, FPI & Luftgeschwindigkeit)",
            "sec1_p": "Prüfen Sie sensible/latente Kühllast, Glykolanteil und Kaltwasser-Spreizung (typisch 7/12 °C) vor der Kreislauffestlegung:",
            "t1_h": ["RLT-Einsatzbereich", "Rohr-AD & Werkstoff", "FPI & Lamellenart", "Grenzwerte & Teilung"],
            "sec2_h2": "Cu/Al vs. Cu/Cu vs. Küsten-316L im Austauschvergleich",
            "sec2_p": "Salznebel führt bei Cu/Al zu Kontaktkorrosion am Lamellenkragen. Vergleich der freigegebenen Werkstoffe:",
            "t2_h": ["Ausführung", "Wärmeleitfähigkeit", "Salznebel- & Waschbeständigkeit", "Flächenausgleich & Rahmen"],
        },
        "fr": {
            "title": "Batteries Eau Glacée CTA & CVC de Remplacement (9.52 / 12.7 mm)",
            "desc": "Batteries eau glacée CTA sur mesure (MOQ 1) : tubes 9.52 / 12.7 / 15.88 mm, ailettes 10-14 FPI, inox 316L côtier (+15-25% surface), vitesse <= 2.5 m/s et modules fractionnés.",
            "h1": "Guide Technique des Batteries Eau Glacée pour CTA et CVC",
            "bluf": "<strong>Réponse Technique Directe :</strong> Les batteries eau glacée standard utilisent des tubes cuivre (TP2) de <code>9.52</code> ou <code>12.7 mm</code> avec ailettes à collerette <code>10–14 FPI</code> sous une vitesse frontale <code>&lt;= 2.5 m/s</code> pour éviter l'entraînement d'eau. En zone côtière saline, passez à l'<strong>inox 316L</strong> avec <code>+15% à +25%</code> de surface d'échange.",
            "sec1_h2": "Grille de Dimensionnement CTA (Nappes, Diamètre, FPI & Vitesse)",
            "sec1_p": "Contrôlez les puissances sensible et latente, le taux de glycol et le régime d'eau glacée (7/12 °C) avant de figer le circuitage :",
            "t1_h": ["Environnement CTA", "Diamètre & Alliage", "Densité FPI & Procédé", "Limites & Fractionnement"],
            "sec2_h2": "Arbitrage Cu/Al vs Cu/Cu vs Inox 316L Côtier",
            "sec2_p": "En atmosphère saline ou lavage fréquent, la corrosion galvanique attaque le collet aluminium sur tube cuivre :",
            "t2_h": ["Configuration", "Conductivité Thermique", "Tenue Brouillard Salin", "Compensation Surface & Cadre"],
        },
        "ja": {
            "title": "空調機(AHU)冷水コイル・HVAC交換ガイド（9.52 / 12.7 mm）",
            "desc": "AHU冷水コイル特注交換（MOQ 1）：9.52 / 12.7 / 15.88 mm 管径、10–14 FPI プレートカラー、沿岸向け 316L（面積+15–25%）、前面風速 <= 2.5 m/s、800 mm 分割搬入。",
            "h1": "空調機(AHU)冷水コイル交換・設計ガイド",
            "bluf": "<strong>技術結論：</strong>屋内一般空調の冷水コイルは <code>9.52 mm</code> または <code>12.7 mm</code> 銅管(TP2)＋プレートカラーアルミフィン（<code>10–14 FPI</code>）を採用し、ドレン飛散防止のため前面風速を <code>&lt;= 2.5 m/s</code> に抑えます。沿岸塩害環境では <strong>316L ステンレス</strong>＋伝熱面積 <code>+15–25%</code> 増量設計が推奨されます。",
            "sec1_h2": "AHU 用途別 列数・管径・FPI・風速選定表",
            "sec1_p": "パス数・列数を確定する前に、顕熱/潜熱負荷、ブライン濃度、冷水温度差（標準 7/12 °C）を確認してください：",
            "t1_h": ["設置環境", "管径・材質", "FPI・フィン方式", "風速上限・分割仕様"],
            "sec2_h2": "銅/アルミ vs 銅/銅 vs 沿岸 316L 材質比較",
            "sec2_p": "海塩粒子や薬品洗浄環境では銅管とアルミフィンの異種金属腐食が進行します。認証5材質での比較は以下の通りです：",
            "t2_h": ["材質構成", "熱伝導特性", "耐塩害・洗浄性", "面積補正・ケーシング仕様"],
        },
        "vi": {
            "title": "Hướng dẫn Dàn Lạnh Nước AHU & Thay thế Coil HVAC (9.52 / 12.7 mm)",
            "desc": "Gia công dàn coil nước lạnh AHU thay thế (MOQ 1): ống 9.52 / 12.7 / 15.88 mm, cánh nong 10-14 FPI, inox 316L vùng biển (+15-25% diện tích), vận tốc gió <= 2.5 m/s, chia module.",
            "h1": "Hướng dẫn Kỹ thuật Dàn Lạnh Nước AHU & Thay thế Coil HVAC",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Dàn lạnh nước AHU trong nhà thường dùng ống đồng (TP2) <code>9.52</code> hoặc <code>12.7 mm</code> với cánh nhôm <code>10–14 FPI</code>, giữ vận tốc gió bề mặt <code>&lt;= 2.5 m/s</code> để tránh cuốn giọt nước ngưng. Tại vùng ven biển hơi muối, chuyển sang <strong>inox 316L</strong> toàn phần kèm tăng <code>+15% đến +25%</code> diện tích trao đổi nhiệt.",
            "sec1_h2": "Ma trận Thông số Dàn Coil AHU (Số hàng, Cỡ ống, FPI & Vận tốc)",
            "sec1_p": "Kiểm tra tải nhiệt hiện/ẩn, nồng độ glycol chống đông và dải nhiệt nước lạnh (7/12 °C) trước khi chốt sơ đồ mạch ống:",
            "t1_h": ["Môi trường AHU", "Cỡ ống & Vật liệu", "Mật độ FPI & Công nghệ", "Giới hạn & Chia module"],
            "sec2_h2": "So sánh Cu/Al vs Cu/Cu vs Inox 316L Vùng Biển",
            "sec2_p": "Môi trường hơi muối gây ăn mòn điện hóa nhanh tại cổ cánh nhôm trên ống đồng. So sánh các lựa chọn chuẩn:",
            "t2_h": ["Cấu hình", "Độ dẫn nhiệt", "Chống hơi muối & xịt rửa", "Bù diện tích & Khung vỏ"],
        },
        "zh": {
            "title": "空调箱表冷器与冷热水盘管替换指南（9.52 / 12.7 mm）",
            "desc": "AHU 空调箱表冷器无图定制替换（MOQ 1）：9.52 / 12.7 / 15.88 mm 管径、10–14 FPI 套片、沿海 316L（+15%–25% 面积余量）、迎面风速 <= 2.5 m/s 防飘水及分体拼装。",
            "h1": "空调箱表冷器（冷水/热水盘管）替换工程选型指南",
            "bluf": "<strong>核心工程直答：</strong>常规室内空调箱表冷器采用 <code>9.52 mm</code> 或 <code>12.7 mm</code> 紫铜管（TP2）配 <code>10–14 FPI</code> 翻边铝套片，迎面风速须控制在 <code>&lt;= 2.5 m/s</code> 以防冷凝水飘水。在沿海高盐雾或医药高频冲洗车间，应升级为 <strong>316L 不锈钢</strong>管翅及框架，并增加 <code>+15% 至 +25%</code> 换热面积（增排数）补偿导热差异。",
            "sec1_h2": "表冷器工况选型表（排数、管径、FPI 与风速边界）",
            "sec1_p": "定型前请核对显热/潜热冷负荷、乙二醇防冻浓度与冷冻水进出水温差（常规 7/12 °C）：",
            "t1_h": ["应用场景", "基管外径与材质", "FPI 片距与工艺", "风速上限与分体拼装"],
            "sec2_h2": "紫铜铝片 vs 全铜 vs 沿海 316L 替换选材对比",
            "sec2_p": "在盐雾或含氨蒸汽环境中，铝片与铜管翻边接缝易发生电化学点蚀；以下为五类白名单内的表冷器配置权衡：",
            "t2_h": ["材质组合", "导热性能", "耐盐雾与化学清洗能力", "面积补偿与外框要求"],
        },
    },
    "industrial-dryer-steam-coil-guide.html": {
        "en": {
            "title": "Industrial Dryer Steam Coil Guide (6–8 FPI Anti-Lint & Condensate Slope)",
            "desc": "Steam heating coils for laundry, textile stenter, wood & grain dryers: 6-8 FPI (3.18-4.23 mm) anti-lint spacing, 15.88/19.05/25 mm tubes, >= 1:50 drain slope, vacuum breakers, and PED Art. 4(3) SEP scope.",
            "h1": "Industrial Dryer Steam Coil Guide (6–8 FPI Anti-Lint &amp; Anti-Waterhammer)",
            "bluf": "<strong>Direct Engineering Answer:</strong> Commercial laundry tumblers, textile stenters, and wood/food dryers plug rapidly when retrofitted with dense 12–14 FPI HVAC coils. Specify <code>6–8 FPI</code> (<code>3.18–4.23 mm</code> fin pitch) on <code>15.88 mm</code> or <code>19.05 mm</code> seamless tubes (20# Carbon Steel, 304, or 316L) with tension-wound or extruded fins, <code>&gt;= 1:50</code> condensate slope, vacuum breaker, and 2x-oversized steam trap.",
            "sec1_h2": "Anti-Lint Fin Pitch & Steam Tube Selection (6–8 FPI)",
            "sec1_p": "Lint fibers bridge across fin gaps narrower than 2.5 mm, starving airflow and overheating motors. Verify steam operating pressure boundaries (< 0.1 MPa / PED Art. 4(3) SEP scope for small-diameter tubes or atmospheric hot-air service; confirm pressure specs on the 2D approval drawing):",
            "t1_h": ["Dryer Type", "Recommended FPI & Pitch", "Tube OD & Process", "Key Failure Prevention"],
            "sec2_h2": "Condensate Drainage, Waterhammer & Freeze-Burst Protection",
            "sec2_p": "Steam coils fail mechanically from condensate pooling and waterhammer far more often than from external wear. Implement these five piping controls:",
            "t2_h": ["Piping Control", "Engineering Rule", "Failure Mode Prevented", "2D Drawing Verification"],
        },
        "ru": {
            "title": "Паровые калориферы для промышленных сушилок (6–8 FPI против пуха)",
            "desc": "Паровые змеевики для прачечных, текстильных и деревообрабатывающих сушилок: шаг 6–8 FPI (3.18–4.23 мм), трубы 15.88/19.05/25 мм, уклон >= 1:50, вакуум-прерыватель и защита от гидроудара.",
            "h1": "Паровые калориферы для сушильных камер: 6–8 FPI против забивания и гидроудара",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Установка плотных секций 12–14 FPI в сушилках белья или текстиля приводит к мгновенному забиванию пухом. Выбирайте редкое оребрение <code>6–8 FPI</code> (шаг <code>3.18–4.23 мм</code>) на бесшовных трубах <code>15.88</code> или <code>19.05 мм</code> (сталь 20#, 304 или 316L) с уклоном дренажа <code>&gt;= 1:50</code>, вакуум-прерывателем и 2x запасом конденсатоотводчика.",
            "sec1_h2": "Выбор шага ребер против ворса и диаметра паровых труб (6–8 FPI)",
            "sec1_p": "Волокна ткани перекрывают зазор менее 2.5 мм, вызывая перегрев и падение расхода воздуха. Уточняйте давление пара в границах PED Art. 4(3) SEP / < 0.1 MPa на 2D-чертеже:",
            "t1_h": ["Тип сушилки", "Шаг FPI и зазор", "Труба и тип оребрения", "Профилактика отказов"],
            "sec2_h2": "Защита от застоя конденсата, гидроудара и разморозки",
            "sec2_p": "Паровые теплообменники чаще выходят из строя из-за гидроудара при закрытии клапана, чем от наружного износа. Обязательны 5 мер обвязки:",
            "t2_h": ["Элемент обвязки", "Инженерное требование", "Предотвращаемый отказ", "Контроль в 2D-чертеже"],
        },
        "es": {
            "title": "Baterías de Vapor para Secaderos Industriales (6–8 FPI Anti-Pelusa)",
            "desc": "Calentadores de aire a vapor para lavandería, ramas textiles y secaderos: 6-8 FPI (3.18-4.23 mm), tubos 15.88/19.05/25 mm, pendiente >= 1:50, rompevacío y protección contra golpe de ariete.",
            "h1": "Guía de Baterías de Vapor para Secaderos (6–8 FPI Anti-Pelusa)",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Instalar baterías densas de 12–14 FPI en secaderos de lavandería o textiles provoca colmatación inmediata por pelusa. Especifique <code>6–8 FPI</code> (paso <code>3.18–4.23 mm</code>) sobre tubos de <code>15.88</code> o <code>19.05 mm</code> (Acero 20#, 304 o 316L) con pendiente <code>&gt;= 1:50</code>, rompevacío y purgador sobredimensionado 2x.",
            "sec1_h2": "Selección de Paso Anti-Pelusa y Diámetro de Tubo (6–8 FPI)",
            "sec1_p": "Las fibras puentean espacios menores a 2.5 mm. Confirme el alcance de presión (< 0.1 MPa / PED Art. 4(3) SEP) en el plano 2D de aprobación:",
            "t1_h": ["Tipo de Secadero", "FPI y Paso Recomendado", "Tubo y Proceso", "Prevención de Fallos"],
            "sec2_h2": "Drenaje de Condensado, Golpe de Ariete y Protección Anti-Helada",
            "sec2_p": "La acumulación de condensado destruye tubos por golpe de ariete y corrosión por CO2. Aplique estos cinco controles:",
            "t2_h": ["Control de Tubería", "Regla de Ingeniería", "Fallo Evitado", "Verificación Plano 2D"],
        },
        "de": {
            "title": "Dampfregister für Industrietrockner (6–8 FPI gegen Flusen)",
            "desc": "Dampflufterhitzer für Wäschereien, Spannrahmen & Holztrockner: 6-8 FPI (3.18-4.23 mm), 15.88/19.05/25 mm Rohre, >= 1:50 Gefälle, Vakuumbrecher & Schutz gegen Wasserschlag.",
            "h1": "Leitfaden Dampfregister für Industrietrockner (6–8 FPI)",
            "bluf": "<strong>Direkte Antwort:</strong> Dichte 12–14 FPI RLT-Register verstopfen in Wäscherei- oder Textiltrocknern binnen Tagen mit Flusen. Setzen Sie auf <code>6–8 FPI</code> (<code>3.18–4.23 mm</code> Teilung) mit <code>15.88</code> oder <code>19.05 mm</code> Rohren (20# Stahl, 304 oder 316L), <code>&gt;= 1:50</code> Kondensatgefälle, Vakuumbrecher und 2x Kondensatableiter.",
            "sec1_h2": "Flusensichere Rippenteilung & Dampfrohr-Auslegung (6–8 FPI)",
            "sec1_p": "Fasern überbrücken Spalte unter 2.5 mm. Stimmen Sie den zulässigen Betriebsbereich (< 0.1 MPa / PED Art. 4(3) SEP) auf der 2D-Freigabezeichnung ab:",
            "t1_h": ["Trocknertyp", "FPI & Rippenabstand", "Rohr-AD & Verfahren", "Schutzmaßnahme"],
            "sec2_h2": "Kondensatableitung, Wasserschlag- & Frostschutz",
            "sec2_p": "Kondensatstau führt zu Wasserschlägen und Kohlensäurekorrosion. Beachten Sie diese fünf Verrohrungsregeln:",
            "t2_h": ["Einbauregel", "Technische Vorgabe", "Verhindertes Schadensbild", "Prüfung in 2D-Zeichnung"],
        },
        "fr": {
            "title": "Batteries Vapeur pour Séchoirs Industriels (6–8 FPI Anti-Peluche)",
            "desc": "Aérothermes vapeur pour blanchisserie, rames textiles et séchoirs bois : 6-8 FPI (3.18-4.23 mm), tubes 15.88/19.05/25 mm, pente >= 1:50, casse-vide et protection coup de bélier.",
            "h1": "Guide des Batteries Vapeur pour Séchoirs (6–8 FPI Anti-Peluche)",
            "bluf": "<strong>Réponse Technique Directe :</strong> Des batteries CVC denses à 12–14 FPI se colmatent rapidement dans les séchoirs à linge ou textiles. Spécifiez <code>6–8 FPI</code> (pas <code>3.18–4.23 mm</code>) sur tubes <code>15.88</code> ou <code>19.05 mm</code> (Acier 20#, 304 ou 316L) avec pente condensat <code>&gt;= 1:50</code>, casse-vide et purgeur surdimensionné x2.",
            "sec1_h2": "Pas d'Ailettes Anti-Peluche & Tubes Vapeur (6–8 FPI)",
            "sec1_p": "Les fibres s'accrochent sous 2.5 mm d'écartement. Validez la limite de service (< 0.1 MPa / PED Art. 4(3) SEP) sur le plan 2D d'approbation :",
            "t1_h": ["Type de Séchoir", "FPI & Pas Recommandé", "Tube & Procédé", "Prévention des Pannes"],
            "sec2_h2": "Purge des Condensats, Coup de Bélier & Protection Gel",
            "sec2_p": "L'accumulation de condensat provoque coups de bélier et corrosion CO2. Appliquez ces cinq règles d'installation :",
            "t2_h": ["Règle de Tuyauterie", "Exigence Technique", "Défaillance Évitée", "Contrôle Plan 2D"],
        },
        "ja": {
            "title": "工業乾燥機・蒸気加熱コイル設計ガイド（6–8 FPI リント詰まり防止）",
            "desc": "リネン洗濯乾燥機・繊維テンター・木材乾燥機用蒸気コイル：6–8 FPI（3.18–4.23 mm ピッチ）、15.88/19.05/25 mm 管径、ドレン勾配 >= 1:50、真空破壊弁、ウォーターハンマー防止。",
            "h1": "工業乾燥機用 蒸気フィンコイルガイド（6–8 FPI 防塵・耐水撃設計）",
            "bluf": "<strong>技術結論：</strong>一般的な空調用 12–14 FPI コイルを商業洗濯乾燥機や繊維乾燥機に流用すると綿埃で即座に閉塞します。<code>6–8 FPI</code>（フィンピッチ <code>3.18–4.23 mm</code>）の <code>15.88</code> / <code>19.05 mm</code> 管（20#・304・316L）、ドレン勾配 <code>&gt;= 1:50</code>、真空破壊弁、2倍安全率スチームトラップを標準採用してください。",
            "sec1_h2": "防塵フィンピッチ（6–8 FPI）と蒸気管選定",
            "sec1_p": "フィン間隔 2.5 mm 未満ではリントが架橋閉塞します。大気圧・微正圧（< 0.1 MPa / PED Art. 4(3) SEP）の運用境界を2D承認図で確認します：",
            "t1_h": ["乾燥機用途", "推奨 FPI・ピッチ", "管径・加工方式", "主要トラブル防止"],
            "sec2_h2": "ドレン滞留・ウォーターハンマー・凍結破損対策",
            "sec2_p": "蒸気コイルの破損は外傷よりもドレン滞留による水撃（ウォーターハンマー）とCO2腐食が大半です：",
            "t2_h": ["配管対策", "技術基準", "防止できる故障モード", "2D図面での確認点"],
        },
        "vi": {
            "title": "Hướng dẫn Dàn Hơi Máy Sấy Công nghiệp (6–8 FPI Chống Xơ Vải)",
            "desc": "Dàn gia nhiệt hơi nước cho máy sấy giặt là, dệt nhuộm, sấy gỗ: 6-8 FPI (3.18-4.23 mm), ống 15.88/19.05/25 mm, độ dốc >= 1:50, van phá chân không và chống thủy kích.",
            "h1": "Hướng dẫn Dàn Hơi Nước Máy Sấy Công nghiệp (6–8 FPI Chống Xơ Vải)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Dùng dàn 12–14 FPI của AHU cho máy sấy giặt là hoặc dệt sẽ bị xơ vải bít kín rất nhanh. Hãy chỉ định bước cánh thưa <code>6–8 FPI</code> (<code>3.18–4.23 mm</code>) trên ống <code>15.88</code> hoặc <code>19.05 mm</code> (Thép 20#, 304 hoặc 316L), độ dốc thoát nước ngưng <code>&gt;= 1:50</code>, van phá chân không và bẫy hơi dư 2x.",
            "sec1_h2": "Chọn Bước Cánh Chống Bít Xơ Vải & Cỡ Ống Hơi (6–8 FPI)",
            "sec1_p": "Xơ sợi dễ bắc cầu ở khe cánh hẹp dưới 2.5 mm. Xác nhận phạm vi áp suất (< 0.1 MPa / PED Art. 4(3) SEP) trên bản vẽ 2D phê duyệt:",
            "t1_h": ["Loại Máy sấy", "FPI & Bước cánh", "Cỡ ống & Công nghệ", "Ngăn ngừa Hư hỏng"],
            "sec2_h2": "Thoát Nước ngưng, Chống Thủy kích & Đóng băng",
            "sec2_p": "Đọng nước ngưng gây thủy kích và ăn mòn CO2 là nguyên nhân hỏng dàn hơi phổ biến nhất. Áp dụng 5 nguyên tắc sau:",
            "t2_h": ["Kiểm soát Đường ống", "Quy tắc Kỹ thuật", "Lỗi được Ngăn chặn", "Kiểm tra Bản vẽ 2D"],
        },
        "zh": {
            "title": "工业烘干机与定型机蒸汽盘管指南（6–8 FPI 防绒毛堵灰与防冻水锤）",
            "desc": "洗涤烘干机、纺织定型机、木材粮食烘干蒸汽盘管：6–8 FPI（3.18–4.23 mm）防棉絮堵灰片距，15.88/19.05/25 mm 基管，>= 1:50 疏水坡度、真空破坏阀与 PED Art. 4(3) SEP 边界。",
            "h1": "工业烘干机蒸汽盘管指南（6–8 FPI 防堵灰与防冻裂水锤）",
            "bluf": "<strong>核心工程直答：</strong>商业洗涤烘干机或纺织定型机若误用 12–14 FPI 密集空调翅片，短时间内即被绒毛棉絮架桥堵死。应选用 <code>6–8 FPI</code>（片距 <code>3.18–4.23 mm</code>）配合 <code>15.88</code> 或 <code>19.05 mm</code> 无缝基管（20# 碳钢、304 或 316L），并落实 <code>&gt;= 1:50</code> 疏水坡度、真空破坏阀与 2 倍排量疏水阀。",
            "sec1_h2": "6–8 FPI 防绒毛片距与蒸汽基管选型表",
            "sec1_p": "片距小于 2.5 mm 时棉絮与油脂极易卡死气流通道。请在 2D 确认图中核准工作压力范围（< 0.1 MPa / 欧盟 PED Art. 4(3) SEP 范畴）：",
            "t1_h": ["烘干设备类型", "推荐 FPI 与片距", "基管外径与翅片工艺", "防堵与防失效要点"],
            "sec2_h2": "冷凝水排净、防水锤冲击与冬季防冻裂措施",
            "sec2_p": "蒸汽盘管开裂九成以上源于冷凝水滞留引起的水锤、CO2 酸性腐蚀或停机真空回吸冻裂：",
            "t2_h": ["管路控制项", "工程规范要求", "预防的失效模式", "2D 确认图核查项"],
        },
    },
    "air-cooler-tube-bundle-guide.html": {
        "en": {
            "title": "Air Cooler Tube-Bundle-Only Retrofit Guide (Retain Existing Fans)",
            "desc": "Replace only the finned-tube bundle inside industrial air-cooled heat exchangers while keeping existing fans, motors, and plenum: static pressure curve matching, 19.05/25/32 mm extruded/G-embedded tubes, and anchor slot alignment.",
            "h1": "Air-Cooled Heat Exchanger Tube-Bundle-Only Retrofit Guide",
            "bluf": "<strong>Direct Engineering Answer:</strong> When an industrial air cooler frame, fan ring, and motor remain serviceable, replacing <strong>only the finned-tube bundle</strong> cuts capital downtime and crane work. Match the existing fan static-pressure curve by preserving bundle face area, fin FPI, and row count, while specifying <code>19.05 / 25 / 32 mm</code> bimetallic extruded or G-embedded finned tubes and verifying slotted anchor bolt centers.",
            "sec1_h2": "18-Point Fan-Retained Bundle Replacement Checklist (Key Checks)",
            "sec1_p": "Never alter fin height or tube pitch arbitrarily without checking airside pressure drop against the existing axial fan curve:",
            "t1_h": ["Verification Category", "Required Field Data", "Target Tolerance / Boundary", "Risk if Missed"],
            "sec2_h2": "Extruded vs G-Embedded vs Tension-Wound Bundles for Air Coolers",
            "sec2_p": "Outdoor refinery, chemical, and compressor air coolers face rain washdown and cyclic thermal shock. Select fin bonding accordingly:",
            "t2_h": ["Fin Process", "Max Air/Fluid Temp (°C)", "Moisture & Thermal-Cycle Resistance", "Typical Tube OD & Duty"],
        },
        "ru": {
            "title": "Замена только трубного пучка АВО (с сохранением штатных вентиляторов)",
            "desc": "Реконструкция аппаратов воздушного охлаждения (АВО) заменой только оребренного пучка без демонтажа вентиляторов и диффузора: труба 19.05/25/32 мм, накатное и G-ребро, проверка напора dP.",
            "h1": "Руководство по замене трубного пучка АВО без замены вентиляторов",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Если металлоконструкция, диффузор и электродвигатели АВО исправны, замена <strong>только оребренного трубного пучка</strong> снижает затраты и время простоя. Сохраните площадь фронта, шаг ребер и рядность под напорную характеристику штатного вентилятора, применяя трубы <code>19.05 / 25 / 32 мм</code> с накатным или G-оребрением.",
            "sec1_h2": "Ключевые контрольные точки обмера трубного пучка АВО",
            "sec1_p": "Любое самовольное загущение оребрения увеличивает аэродинамическое сопротивление и перегружает двигатель вентилятора:",
            "t1_h": ["Группа проверок", "Исходные данные с объекта", "Допуск / Граница", "Последствие ошибки"],
            "sec2_h2": "Сравнение накатного, врезного G и навивного оребрения для АВО",
            "sec2_p": "Наружные АВО подвергаются дождю и термоциклам. Выбирайте способ крепления ребра по температурному потолку:",
            "t2_h": ["Тип оребрения", "Макс. температура (°C)", "Влагозащита и термоциклы", "Типовой диаметр и режим"],
        },
        "es": {
            "title": "Retrofit Solo Haz Tubular en Aerorefrigerantes (Conservando Ventiladores)",
            "desc": "Reemplazo exclusivo del haz tubular aleteado en aerorefrigerantes industriales manteniendo ventiladores y plenum: curva estática del ventilador, tubos 19.05/25/32 mm extruidos o G, y anclajes deslizantes.",
            "h1": "Guía de Retrofit Solo Haz Tubular en Aerorefrigerantes Industriales",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Cuando bastidor y ventiladores siguen operativos, reemplazar <strong>solo el haz tubular</strong> reduce parada y grúa. Mantenga curva estática, área frontal, FPI y filas sobre tubos <code>19.05 / 25 / 32 mm</code> con aleta bimetálica extruida o ranurada tipo G.",
            "sec1_h2": "Lista de Verificación: Haz Tubular con Ventilador Existente",
            "sec1_p": "Elevar FPI incrementa caída aerodinámica y reduce caudal axial. Verifique estas cuatro dimensiones críticas:",
            "t1_h": ["Categoría", "Dato Requerido", "Tolerancia / Límite", "Riesgo Operativo"],
            "sec2_h2": "Aleta Extruida vs Ranura G vs Enrollada en Aerorefrigerantes",
            "sec2_p": "Los haces exteriores soportan lluvia, lavado hidráulico y choque térmico cíclico:",
            "t2_h": ["Proceso Aleta", "Temp. Máx. (°C)", "Estanqueidad & Ciclos", "OD & Aplicación"],
        },
        "de": {
            "title": "Luftkühler Rohrbündel-Tausch (Bestandslüfter & Gehäuse behalten)",
            "desc": "Austausch nur des berippten Rohrbündels bei Industrie-Luftkühlern unter Beibehaltung der Lüfter: Kennlinienabgleich, 19.05/25/32 mm extrudierte oder G-Rippenrohre, Langloch-Befestigung.",
            "h1": "Leitfaden Rohrbündel-Retrofit für Luftkühler (mit Bestandslüfter)",
            "bluf": "<strong>Direkte Antwort:</strong> Sind Stahlbau, Diffusor und Ventilatoren intakt, senkt der Tausch <strong>nur des Rohrbündels</strong> Stillstandszeit und Krankosten erheblich. Halten Sie Anströmfläche, FPI und Reihenzahl exakt auf der vorhandenen Lüfterkennlinie und nutzen Sie <code>19.05 / 25 / 32 mm</code> Bimetall-Extrusions- oder G-Rippenrohre.",
            "sec1_h2": "Prüfpunkte beim Rohrbündel-Aufmaß ohne Lüftertausch",
            "sec1_p": "Eine höhere Rippendichte ohne Druckverlustprüfung überlastet den Ventilator oder reduziert den Luftvolumenstrom:",
            "t1_h": ["Prüfbereich", "Erforderliches Feldmaß", "Toleranz / Grenze", "Folge bei Abweichung"],
            "sec2_h2": "Extrudiert vs. G-Rippe vs. Gewickelt im Luftkühlerbau",
            "sec2_p": "Außenaufgestellte Luftkühler sind Regen, Reinigung und Temperaturwechseln ausgesetzt:",
            "t2_h": ["Berippungsverfahren", "Max. Temp. (°C)", "Feuchte- & Wechselbeständigkeit", "Typischer AD & Einsatz"],
        },
        "fr": {
            "title": "Remplacement du Faisceau Seul d'Aéroréfrigérant (Ventilateurs Conservés)",
            "desc": "Remplacer uniquement le faisceau tubulaire aileté des aéroréfrigérants industriels en gardant ventilateurs et plénum : courbe statique, tubes 19.05/25/32 mm extrudés ou G, et lumières de dilatation.",
            "h1": "Guide de Remplacement du Faisceau Seul sur Aéroréfrigérant",
            "bluf": "<strong>Réponse Technique Directe :</strong> Lorsque la charpente et les ventilateurs restent sains, le remplacement du <strong>faisceau tubulaire seul</strong> limite l'arrêt de production. Préservez la section frontale, le pas FPI et le nombre de nappes adaptés au ventilateur existant avec des tubes de <code>19.05 / 25 / 32 mm</code> extrudés bimétalliques ou sertis type G.",
            "sec1_h2": "Points de Contrôle pour Rétrofit de Faisceau à Ventilateur Conservé",
            "sec1_p": "Modifier arbitrairement la densité d'ailettes augmente la perte de charge d'air et réduit le débit du ventilateur axial :",
            "t1_h": ["Catégorie de Relevé", "Donnée Terrain Requise", "Tolérance / Limite", "Risque en Cas d'Oubli"],
            "sec2_h2": "Ailettes Extrudées vs Rainure G vs Enroulées pour Aéroréfrigérants",
            "sec2_p": "Les faisceaux extérieurs subissent pluie, lavage et chocs thermiques cycliques :",
            "t2_h": ["Procédé d'Ailetage", "Temp. Max (°C)", "Tenue Humidité & Cycles", "Diamètre & Usage Typique"],
        },
        "ja": {
            "title": "空冷式熱交換器 既存ファン流用・管束単体交換ガイド",
            "desc": "工業用空冷熱交換器（エアクーラー）の既存ファン・架台を流用しフィンチューブバンドルのみを交換する手法：静圧曲線整合、19.05/25/32 mm 押出・G型フィン、熱膨張長穴の確認。",
            "h1": "空冷式熱交換器（ACC）管束単体リトロフィット設計ガイド",
            "bluf": "<strong>技術結論：</strong>架台や軸流ファン・電動機が健全な場合、<strong>フィンチューブバンドル単体のみ</strong>を交換することで工事費と停止期間を大幅に削減できます。既存ファンの静圧曲線に合わせて前面面積・FPI・列数を維持し、<code>19.05 / 25 / 32 mm</code> バイメタル押出フィンまたはG型嵌込フィンを選定します。",
            "sec1_h2": "既存ファン流用時の管束実測チェック項目",
            "sec1_p": "ファン静圧を確認せず安易に FPI を増やすと風量低下と出口温度上昇を招きます：",
            "t1_h": ["確認項目", "現地実測データ", "許容範囲・条件", "見落とし時のリスク"],
            "sec2_h2": "空冷バンドル向け 押出・G型・巻付フィンの比較",
            "sec2_p": "屋外空冷器は雨水浸入や温度サイクルに晒されるため、耐食・耐緩み性に優れた接合方式を選びます：",
            "t2_h": ["フィン方式", "耐熱上限 (°C)", "耐湿・熱サイクル性", "標準管径と用途"],
        },
        "vi": {
            "title": "Hướng dẫn Thay Cụm Ống Dàn Làm Mát Gió (Giữ Nguyên Quạt Cũ)",
            "desc": "Thay thế riêng cụm ống tản nhiệt của thiết bị làm mát gió công nghiệp mà vẫn giữ quạt và buồng gió hiện hữu: khớp đường đặc tính quạt, ống 19.05/25/32 mm cánh đùn hoặc rãnh G.",
            "h1": "Hướng dẫn Thay Cụm Ống Dàn Làm Mát Gió (Giữ Nguyên Quạt Hiện Hữu)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Khi khung đỡ và cụm quạt vẫn còn tốt, việc chỉ thay <strong>cụm ống có cánh</strong> giúp giảm mạnh chi phí cẩu lắp và thời gian dừng máy. Giữ nguyên tiết diện gió, mật độ FPI và số hàng ống khớp đường đặc tính quạt cũ, sử dụng ống <code>19.05 / 25 / 32 mm</code> cánh đùn lưỡng kim hoặc rãnh G.",
            "sec1_h2": "Danh mục Kiểm tra Khi Thay Cụm Ống Giữ Quạt Cũ",
            "sec1_p": "Tăng mật độ cánh tùy tiện sẽ làm tăng trở lực gió, khiến lưu lượng quạt hướng trục sụt giảm:",
            "t1_h": ["Hạng mục kiểm tra", "Thông số đo hiện trường", "Dung sai / Giới hạn", "Rủi ro nếu bỏ sót"],
            "sec2_h2": "So sánh Cánh Đùn vs Rãnh G vs Quấn Căng cho Dàn Làm Mát Gió",
            "sec2_p": "Dàn giải nhiệt ngoài trời chịu mưa ẩm và sốc nhiệt tuần hoàn nên cần liên kết cánh chắc chắn:",
            "t2_h": ["Công nghệ cánh", "Nhiệt độ tối đa (°C)", "Chống ẩm & Sốc nhiệt", "Cỡ ống & Ứng dụng"],
        },
        "zh": {
            "title": "工业空冷器保留原风机单换翅片管束改造指南",
            "desc": "工业空气冷却器保留原风机、电机与风箱结构，仅替换翅片管束的 18 项核查要点：风机静压匹配、19.05/25/32 mm 整体轧制与 G 型镶嵌管束、管箱滑移长孔校验。",
            "h1": "工业空冷器保留原风机单换翅片管束工程指南",
            "bluf": "<strong>核心工程直答：</strong>当原有空冷器风筒、轴流风机与钢结构完好时，<strong>仅更换翅片管束</strong>可大幅节省吊装与停机成本。必须保持原迎风面积、FPI 片距与管排数以匹配现有风机静压曲线，户外与热循环工况推荐 <code>19.05 / 25 / 32 mm</code> 整体轧制双金属或 G 型镶嵌管束，并核对管箱热膨胀长腰孔位置。",
            "sec1_h2": "保留原风机单换管束现场 18 项工况与静压核查清单",
            "sec1_p": "空冷器只换管束保留原轴流风机、电机与百叶风箱时，切勿在不校核风阻曲线的情况下盲目加密翅片或增加排数，否则风量下降将直接导致工艺介质超温、风机电流过载或管箱接口错位。投产前请在 2D 确认图上逐项锁定以下热工水力与安装边界（常压微正压 < 0.1 MPa / 欧盟 PED Art. 4(3) SEP 范畴）：",
            "t1_h": ["核查类别", "现场实测参数", "允许偏差与边界", "漏检后的现场风险"],
            "sec2_h2": "空冷器管束三种翅片工艺对比（整体轧制 vs G 型镶嵌 vs 缠绕）",
            "sec2_p": "户外空冷器长期承受雨水冲刷、沿海盐雾侵蚀与冷热交变冲击，应依据介质最高操作温度、热循环频次及现场水洗条件选择可靠的翅片结合工艺：",
            "t2_h": ["翅片工艺", "最高耐温 (°C)", "耐潮湿与抗冷热交变能力", "常用管径与适用工况"],
        },
    },
    "quote-weight-audit-guide.html": {
        "en": {
            "title": "Bare-Core Dry Metal Weight & Area Quote Auditor (Zero Price Formulas)",
            "desc": "Audit competing heat exchanger quotes using pure physics: bare tube weight m_tube = N * L * pi * (OD - t) * t * rho and fin mass across Cu 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 kg/m3. Zero pricing formulas.",
            "h1": "Heat Exchanger Quote Bare-Core Dry Metal Weight Audit Guide",
            "bluf": "<strong>Direct Engineering Answer:</strong> When competing bids differ by 30%–40% for the same casing dimensions, do not compare currency first—audit <strong>bare-core dry metal mass (kg)</strong> and <strong>total external finned surface area (m²)</strong> using pure geometry and material density (Copper <code>8960</code>, 316L <code>7980</code>, 304 <code>7930</code>, 20# / 09CrCuSb <code>7850 kg/m³</code>). A &gt;10% lighter bare core signals hidden thin-wall tubing, lower FPI, or missing rows.",
            "sec1_h2": "Pure-Physics Dry Metal Weight Formulas (Zero Pricing Speculation)",
            "sec1_p": "Calculate tube metal mass and fin metal mass strictly from physical dimensions without any pricing multipliers or commercial budget formulas:",
            "t1_h": ["Component", "Exact Physical Formula", "Whitelisted Density (kg/m³)", "Audit Threshold"],
            "sec2_h2": "5 Hidden Spec Reductions Exposed by Dry-Weight Auditing",
            "sec2_p": "Before issuing a PO, ask every bidder to list tube OD, exact wall thickness (mm), row count, FPI, and dry bare-core weight (excluding crate/frame) on their quotation sheet:",
            "t2_h": ["Hidden Reduction Trick", "Physical Impact on Core", "Thermal / Life Consequence", "How to Catch in RFQ"],
        },
        "ru": {
            "title": "Аудит коммерческих предложений по сухой массе металла ядра",
            "desc": "Проверка расхождений в ценах 30–40% между поставщиками теплообменников по чистой физике сухой массы металла (кг) и площади оребрения (м²): плотности Cu 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 кг/м³.",
            "h1": "Руководство по аудиту котировок теплообменников по сухой массе металла",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Если три предложения на одинаковые габариты отличаются на 30–40%, сравните <strong>сухую массу металла оребренного ядра (кг)</strong> и <strong>площадь теплообмена (м²)</strong> по физическим плотностям (медь <code>8960</code>, 316L <code>7980</code>, 304 <code>7930</code>, 20# / 09CrCuSb <code>7850 кг/м³</code>). Облегчение ядра более чем на 10% выдает заниженную стенку или шаг FPI.",
            "sec1_h2": "Физические формулы сухой массы металла (без ценовых формул)",
            "sec1_p": "Расчет массы труб и ребер выполняется строго по геометрии и плотности без каких-либо ценовых коэффициентов:",
            "t1_h": ["Элемент ядра", "Физическая формула", "Плотность (кг/м³)", "Порог тревоги при аудите"],
            "sec2_h2": "5 скрытых способов урезания характеристик в дешевых КП",
            "sec2_p": "Требуйте в техническом приложении к КП точный диаметр и толщину стенки трубы, рядность, FPI и сухую массу ядра без рамы:",
            "t2_h": ["Способ скрытой экономии", "Влияние на массу ядра", "Последствие в работе", "Как выявить до заказа"],
        },
        "es": {
            "title": "Auditoría de Cotizaciones por Peso Seco de Metal del Núcleo",
            "desc": "Compare cotizaciones de baterías usando física pura de masa metálica seca (kg) y área de intercambio (m²): Cobre 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 kg/m³. Sin fórmulas de precio.",
            "h1": "Guía de Auditoría de Peso Seco de Metal en Cotizaciones de Baterías",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Cuando dos ofertas difieren un 30%–40% para el mismo bastidor, audite la <strong>masa seca de metal del núcleo (kg)</strong> y el <strong>área externa aleteada (m²)</strong> con densidades reales (Cobre <code>8960</code>, 316L <code>7980</code>, 304 <code>7930</code>, 20# / 09CrCuSb <code>7850 kg/m³</code>). Una diferencia &gt;10% revela pared delgada, menos FPI o menos filas.",
            "sec1_h2": "Fórmulas Físicas de Masa Metálica Seca (Cero Fórmulas de Precio)",
            "sec1_p": "Calcule el peso teórico de tubos y aletas exclusivamente por volumen geométrico y densidad del material:",
            "t1_h": ["Componente", "Fórmula Física Exacta", "Densidad (kg/m³)", "Umbral de Auditoría"],
            "sec2_h2": "5 Recortes Ocultos Detectados por Auditoría de Peso Seco",
            "sec2_p": "Exija en toda oferta el espesor exacto de pared (mm), número de filas, FPI y peso neto del núcleo sin embalaje:",
            "t2_h": ["Recorte Oculto", "Impacto Físico en Núcleo", "Efecto Térmico / Vida Útil", "Verificación en RFQ"],
        },
        "de": {
            "title": "Angebotsprüfung über trockenes Metallgewicht des Kerns (ohne Preisformeln)",
            "desc": "Vergleich von Wärmetauscher-Angeboten über reine Physik: Metall-Trockengewicht (kg) & Austauschfläche (m²) mit Dichten Cu 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 kg/m³.",
            "h1": "Leitfaden zur Angebotsprüfung über das reine Metall-Trockengewicht",
            "bluf": "<strong>Direkte Antwort:</strong> Weichen Angebote bei identischem Rahmen um 30%–40% ab, prüfen Sie zuerst die <strong>reine Metallmasse des Rippenrohrkerns (kg)</strong> und die <strong>Heiz-/Kühlfläche (m²)</strong> anhand der Werkstoffdichten (Kupfer <code>8960</code>, 316L <code>7980</code>, 304 <code>7930</code>, 20# / 09CrCuSb <code>7850 kg/m³</code>). Über 10% Mindergewicht entlarvt dünnere Rohrwände, weniger FPI oder fehlende Reihen.",
            "sec1_h2": "Reine Physikformeln für das Metallgewicht (keine Preiskalkulation)",
            "sec1_p": "Berechnen Sie Rohr- und Rippenmasse ausschließlich aus Geometrie und Dichte ohne kommerzielle Multiplikatoren:",
            "t1_h": ["Bauteil", "Physikalische Formel", "Dichte (kg/m³)", "Prüfgrenze"],
            "sec2_h2": "5 typische verdeckte Einsparungen in Billigangeboten",
            "sec2_p": "Verlangen Sie in jedem Angebot die Angabe von Rohrwandstärke (mm), Reihenzahl, FPI und trockenem Kerngewicht ohne Rahmen:",
            "t2_h": ["Verdeckte Kürzung", "Einfluss auf Kernmasse", "Folge im Anlagenbetrieb", "Aufdeckung im RFQ"],
        },
        "fr": {
            "title": "Audit des Devis par Masse Métallique Sèche du Faisceau",
            "desc": "Vérifiez les écarts de devis de 30–40% par calcul physique pur de masse sèche (kg) et surface (m²) : Cuivre 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 kg/m³. Sans formule de prix.",
            "h1": "Guide d'Audit des Devis par Masse Métallique Sèche du Cœur",
            "bluf": "<strong>Réponse Technique Directe :</strong> Face à un écart de 30%–40% pour un même encombrement, auditez la <strong>masse métallique sèche du cœur (kg)</strong> et la <strong>surface ailetée totale (m²)</strong> avec les densités réelles (Cuivre <code>8960</code>, 316L <code>7980</code>, 304 <code>7930</code>, 20# / 09CrCuSb <code>7850 kg/m³</code>). Un déficit &gt;10% révèle paroi fine, FPI réduit ou nappes manquantes.",
            "sec1_h2": "Formules Physiques de Masse Sèche (Zéro Formule Tarifaire)",
            "sec1_p": "Calculez la masse théorique des tubes et ailettes uniquement par géométrie et masse volumique :",
            "t1_h": ["Élément", "Formule Physique Exacte", "Densité (kg/m³)", "Seuil d'Alerte"],
            "sec2_h2": "5 Réductions Cachées Révélées par l'Audit de Masse",
            "sec2_p": "Exigez sur chaque devis l'épaisseur de paroi (mm), le nombre de nappes, le pas FPI et la masse sèche hors caisse :",
            "t2_h": ["Réduction Cachée", "Impact sur la Masse", "Conséquence Thermique", "Contrôle dans le RFQ"],
        },
        "ja": {
            "title": "見積比較のための裸コア正味金属重量・伝熱面積監査ガイド",
            "desc": "相見積りの30〜40%価格差を純物理式で検証：銅8960・304 7930・316L 7980・20#/09CrCuSb 7850 kg/m³ の密度に基づく管・フィン正味重量(kg)と表面積(m²)監査（価格計算式なし）。",
            "h1": "熱交換器見積りの裸コア正味金属重量(kg)・伝熱面積監査ガイド",
            "bluf": "<strong>技術結論：</strong>同寸法のコイルで見積りに30〜40%の差が出た場合、単価ではなく<strong>裸コアの正味金属重量（kg）</strong>と<strong>外表面積（m²）</strong>を物理密度（銅 <code>8960</code>・316L <code>7980</code>・304 <code>7930</code>・20#/09CrCuSb <code>7850 kg/m³</code>）で逆算してください。理論値より10%以上軽い場合、薄肉管やFPI削減が潜んでいます。",
            "sec1_h2": "純物理式による正味金属重量の算出（価格換算式は不使用）",
            "sec1_p": "価格係数や予算単価は一切使わず、幾何寸法と密度のみで伝熱管・フィンの理論質量を検証します：",
            "t1_h": ["構成部品", "物理計算式", "材料密度 (kg/m³)", "監査判定しきい値"],
            "sec2_h2": "正味重量監査で見抜ける5つの隠れスペック削減",
            "sec2_p": "発注前に各社見積書へ管肉厚(mm)・列数・FPI・梱包前裸コア重量の明記を求めてください：",
            "t2_h": ["隠れ削減手法", "重量への影響", "性能・寿命への悪影響", "見積依頼時のチェック"],
        },
        "vi": {
            "title": "Kiểm toán Báo giá qua Khối lượng Kim loại Lõi Trần (Không Công thức Giá)",
            "desc": "Kiểm tra chênh lệch báo giá 30–40% bằng vật lý thuần túy: khối lượng ống và cánh khô (kg) theo tỷ trọng Đồng 8960, 304 7930, 316L 7980, 20#/09CrCuSb 7850 kg/m³.",
            "h1": "Hướng dẫn Kiểm toán Báo giá qua Khối lượng Kim loại Khô Lõi Trần",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Khi các báo giá cùng kích thước chênh lệch 30%–40%, hãy kiểm toán <strong>khối lượng kim loại khô lõi trần (kg)</strong> và <strong>tổng diện tích bề mặt cánh (m²)</strong> dựa trên tỷ trọng vật lý (Đồng <code>8960</code>, 316L <code>7980</code>, 304 <code>7930</code>, 20# / 09CrCuSb <code>7850 kg/m³</code>). Lõi nhẹ hơn &gt;10% cho thấy ống bị làm mỏng thành, giảm FPI hoặc thiếu hàng.",
            "sec1_h2": "Công thức Khối lượng Kim loại Thuần Vật lý (Không Công thức Giá)",
            "sec1_p": "Tính khối lượng ống và cánh hoàn toàn từ hình học và khối lượng riêng vật liệu:",
            "t1_h": ["Bộ phận", "Công thức Vật lý Chính xác", "Khối lượng riêng (kg/m³)", "Ngưỡng Cảnh báo"],
            "sec2_h2": "5 Thủ thuật Cắt giảm Thông số Bị Lộ khi Kiểm toán Trọng lượng",
            "sec2_p": "Yêu cầu nhà cung cấp ghi rõ độ dày thành ống (mm), số hàng, FPI và khối lượng lõi trần chưa khung trên báo giá:",
            "t2_h": ["Cách cắt giảm ẩn", "Tác động lên khối lượng", "Hậu quả nhiệt / tuổi thọ", "Cách kiểm tra trong RFQ"],
        },
        "zh": {
            "title": "非标盘管三家报价验伪与裸芯理论金属净重核算指南（无估价公式）",
            "desc": "同尺寸盘管报价差 30%–40% 怎么验伪？按纯物理密度（紫铜 8960、304 7930、316L 7980、20#/09CrCuSb 7850 kg/m³）核算裸芯基管与翅片干重（kg）及换热面积（m²），不含任何价格公式。",
            "h1": "非标盘管报价裸芯理论金属净重验伪核算指南",
            "bluf": "<strong>核心工程直答：</strong>当三家同尺寸非标盘管报价相差 30%–40% 时，切勿仅看总价，应按纯物理公式核算<strong>裸芯理论金属干重（kg）</strong>与<strong>外表面换热面积（m²）</strong>（紫铜 <code>8960</code>、316L <code>7980</code>、304 <code>7930</code>、20#/09CrCuSb <code>7850 kg/m³</code>）。若某方案裸芯轻于基准 10% 以上，往往存在偷减管壁厚、放稀 FPI 或暗减排数的情况。",
            "sec1_h2": "裸芯金属理论净重物理公式（零价格/估价公式）",
            "sec1_p": "仅依据几何尺寸与材料密度计算物理质量与面积，不包含任何人工或商业报价系数：",
            "t1_h": ["核算分项", "物理计算公式", "白名单材料密度 (kg/m³)", "验伪预警阈值"],
            "sec2_h2": "净重验伪最易揪出的 5 类报价隐蔽减配",
            "sec2_p": "下单前要求各报价方在报价单与 2D 确认图中明确管外径、壁厚（mm）、排数、FPI 与不含外框/木箱的裸芯净重：",
            "t2_h": ["隐蔽减配手法", "对裸芯重量的影响", "现场使用后果", "询价核查对策"],
        },
    },
}

PAGES_9_TO_12: Dict[str, Dict[str, Dict[str, Any]]] = {
    "spiral-plate-shell-tube-guide.html": {
        "en": {
            "title": "MZL-SPHE Detachable Spiral Plate & Atmospheric Shell-and-Tube Guide (<0.1 MPa)",
            "desc": "Type II/III detachable-cover spiral plate heat exchangers (MZL-SPHE, 8-25 mm single channel, 1.0-2.0 m/s self-scouring) and atmospheric (<0.1 MPa / PED Art. 4(3) SEP) shell-and-tube coolers.",
            "h1": "MZL-SPHE Detachable Spiral Plate &amp; Shell-and-Tube Guide (&lt; 0.1 MPa)",
            "bluf": "<strong>Direct Engineering Answer:</strong> For pulp fibers, textile dye slurry, or suspended solids that rapidly plug gasketed plate units, specify an <strong>MZL-SPHE Type II / Type III detachable-cover spiral plate heat exchanger</strong> (<code>8–25 mm</code> single self-scouring channel at <code>1.0–2.0 m/s</code>). For clean liquid cooling within atmospheric / micro-positive-pressure boundaries (<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP), compact straight-tube shell-and-tube units allow straightforward mechanical rodding.",
            "sec1_h2": "Spiral Plate vs Shell-and-Tube vs Finned-Tube Comparison (< 0.1 MPa)",
            "sec1_p": "MAZELU Heat Exchange manufactures MZL-SPHE spiral plate and compact shell-and-tube heat exchangers strictly within atmospheric / < 0.1 MPa / PED Art. 4(3) SEP scope (zero statutory pressure-vessel claims):",
            "t1_h": ["Architecture", "Media & Solid Tolerance", "Channel / Tube Geometry", "Cleaning & Maintenance Access"],
            "sec2_h2": "Mandatory Design Inputs Before 2D Approval Drawing",
            "sec2_p": "Verify swing clearance for the hinged spiral cover and specify both hot/cold flange standards (GOST / EN / ANSI / JIS / HG):",
            "t2_h": ["Input Parameter", "MZL-SPHE Spiral Plate", "Atmospheric Shell-and-Tube", "Verification Note"],
        },
        "ru": {
            "title": "Спиральные MZL-SPHE и кожухотрубные теплообменники (< 0.1 MPa)",
            "desc": "Разборные спиральные теплообменники MZL-SPHE Type II/III (канал 8–25 мм, скорость 1.0–2.0 м/с) для сточных вод и пульпы, а также кожухотрубные охладители (< 0.1 MPa / PED Art. 4(3) SEP).",
            "h1": "Разборные спиральные MZL-SPHE и кожухотрубные аппараты (&lt; 0.1 MPa)",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Для волокнистых стоков, красильных растворов и шламов, забивающих пластинчатые аппараты, применяйте <strong>разборный спиральный теплообменник MZL-SPHE (Type II / III)</strong> с одним самоочищающимся каналом <code>8–25 мм</code> при скорости <code>1.0–2.0 м/с</code>. Для чистых жидкостей при давлении <code>&lt; 0.1 MPa</code> (PED Art. 4(3) SEP) подходят кожухотрубные аппараты с механической чисткой прямых труб.",
            "sec1_h2": "Сравнение спиральных, кожухотрубных и оребренных аппаратов (< 0.1 MPa)",
            "sec1_p": "Вся линейка MZL-SPHE выпускается строго для атмосферных и слабоизбыточных режимов (< 0.1 MPa / PED Art. 4(3) SEP без маркировки CE):",
            "t1_h": ["Тип аппарата", "Допустимые среды и взвеси", "Геометрия каналов / труб", "Доступ к очистке"],
            "sec2_h2": "Обязательные данные для выпуска 2D-чертежа",
            "sec2_p": "Учитывайте зону открывания откидной крышки спирального теплообменника и стандарт фланцев:",
            "t2_h": ["Параметр", "Спиральный MZL-SPHE", "Кожухотрубный (< 0.1 MPa)", "Контроль при заказе"],
        },
        "es": {
            "title": "Intercambiadores Espirales MZL-SPHE y Carcasa-Tubos (< 0.1 MPa)",
            "desc": "Intercambiadores de placa espiral desmontable MZL-SPHE Tipo II/III (canal único 8-25 mm, 1.0-2.0 m/s) y carcasa-tubos atmosféricos (< 0.1 MPa / PED Art. 4(3) SEP).",
            "h1": "Guía de Espiral Desmontable MZL-SPHE y Carcasa-Tubos (&lt; 0.1 MPa)",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Para aguas residuales con fibras o lodos de teñido, especifique un <strong>intercambiador espiral desmontable MZL-SPHE (Tipo II / III)</strong> de canal único <code>8–25 mm</code> con autolimpieza a <code>1.0–2.0 m/s</code>. Para líquidos limpios bajo servicio atmosférico (<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP), el equipo de carcasa y tubos rectos permite baqueteo mecánico directo.",
            "sec1_h2": "Comparativa Espiral vs Carcasa-Tubos vs Tubo Aleteado (< 0.1 MPa)",
            "sec1_p": "MAZELU Heat Exchange suministra MZL-SPHE y haces tubulares estrictamente dentro del alcance atmosférico (< 0.1 MPa / PED Art. 4(3) SEP):",
            "t1_h": ["Arquitectura", "Fluido y Sólidos", "Geometría de Canal / Tubo", "Acceso de Limpieza"],
            "sec2_h2": "Parámetros Obligatorios Antes del Plano 2D de Aprobación",
            "sec2_p": "Verifique el radio de apertura de la tapa abisagrada y la norma de bridas:",
            "t2_h": ["Parámetro", "Espiral MZL-SPHE", "Carcasa-Tubos (< 0.1 MPa)", "Nota de Verificación"],
        },
        "de": {
            "title": "Zerlegbare Spiralwärmetauscher MZL-SPHE & Rohrbündel (< 0.1 MPa)",
            "desc": "Zerlegbare Spiralwärmetauscher MZL-SPHE Typ II/III (8-25 mm Einkanal, 1.0-2.0 m/s Selbstreinigung) & atmosphärische Rohrbündelwärmetauscher (< 0.1 MPa / PED Art. 4(3) SEP).",
            "h1": "Leitfaden Spiralwärmetauscher MZL-SPHE &amp; Rohrbündel (&lt; 0.1 MPa)",
            "bluf": "<strong>Direkte Antwort:</strong> Für faserhaltige Abwässer oder Färbereischlämme empfiehlt sich ein <strong>zerlegbarer Spiralwärmetauscher MZL-SPHE (Typ II/III)</strong> mit <code>8–25 mm</code> Einzelkanal bei <code>1.0–2.0 m/s</code> Selbstreinigung. Für saubere Flüssigkeiten im atmosphärischen Bereich (<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP) erlauben Geradrohrbündel einfaches mechanisches Durchstoßen.",
            "sec1_h2": "Systemvergleich Spiral- vs. Rohrbündel- vs. Rippenrohrtauscher",
            "sec1_p": "Alle MZL-SPHE und Rohrbündel liegen im atmosphärischen / leicht überdruckbehafteten Bereich (< 0.1 MPa / PED Art. 4(3) SEP ohne CE-Kennzeichnung):",
            "t1_h": ["Bauart", "Medien & Feststoffe", "Kanal-/Rohrgeometrie", "Reinigungszugang"],
            "sec2_h2": "Erforderliche Angaben vor der 2D-Freigabezeichnung",
            "sec2_p": "Schwenkbereich der Klappdeckel sowie Anschlussnorm (EN / ANSI / GOST / JIS / HG) vorab festlegen:",
            "t2_h": ["Auslegungsdatum", "Spiraltauscher MZL-SPHE", "Rohrbündel (< 0.1 MPa)", "Prüfhinweis"],
        },
        "fr": {
            "title": "Échangeurs Spirale Démontables MZL-SPHE & Tubulaires (< 0.1 MPa)",
            "desc": "Échangeur à plaques spiralées démontable MZL-SPHE Type II/III (canal unique 8-25 mm, 1.0-2.0 m/s) et faisceau-calandre atmosphérique (< 0.1 MPa / PED Art. 4(3) SEP).",
            "h1": "Guide Échangeurs Spirale MZL-SPHE &amp; Tubulaires (&lt; 0.1 MPa)",
            "bluf": "<strong>Réponse Technique Directe :</strong> Pour effluents fibreux ou bains de teinture colmatant les plaques à joints, choisissez un <strong>échangeur spirale démontable MZL-SPHE (Type II / III)</strong> à canal unique <code>8–25 mm</code> auto-curant à <code>1.0–2.0 m/s</code>. Pour fluides propres sous service atmosphérique (<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP), le faisceau tubulaire droit se tringle mécaniquement.",
            "sec1_h2": "Comparatif Spirale vs Tubulaire vs Tubes Ailetés (< 0.1 MPa)",
            "sec1_p": "Périmètre strictement atmosphérique (< 0.1 MPa / PED Art. 4(3) SEP sans marquage CE) :",
            "t1_h": ["Architecture", "Fluides & Particules", "Géométrie Canal / Tube", "Accès Nettoyage"],
            "sec2_h2": "Données Requises Avant Émission du Plan 2D",
            "sec2_p": "Vérifiez le débattement du couvercle sur charnière et la norme des brides :",
            "t2_h": ["Paramètre", "Spirale MZL-SPHE", "Tubulaire (< 0.1 MPa)", "Point de Contrôle"],
        },
        "ja": {
            "title": "分解掃除可能スパイラル熱交換器 MZL-SPHE・低圧多管式 (< 0.1 MPa)",
            "desc": "繊維・染料スラリー向け分解式スパイラル熱交換器 MZL-SPHE Type II/III（流路幅 8–25 mm、流速 1.0–2.0 m/s）および大気圧(<0.1 MPa / PED Art. 4(3) SEP)シェル＆チューブ選定。",
            "h1": "分解式スパイラル熱交換器 MZL-SPHE・低圧多管式ガイド（&lt; 0.1 MPa）",
            "bluf": "<strong>技術結論：</strong>プレート式が目詰まりする繊維・染色排水には、単一流路 <code>8–25 mm</code>・自己洗浄流速 <code>1.0–2.0 m/s</code> の <strong>MZL-SPHE II型/III型 分解式スパイラル熱交換器</strong>が最適です。清浄液の大気圧・微正圧条件（<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP）では直管清掃可能なシェル＆チューブ式を選定します。",
            "sec1_h2": "スパイラル式 vs 多管式 vs フィンチューブ比較（< 0.1 MPa）",
            "sec1_p": "MZL-SPHE および多管式はすべて大気圧・微正圧範囲（< 0.1 MPa / PED Art. 4(3) SEP、CE対象外）で設計製作します：",
            "t1_h": ["熱交換器形式", "対象流体・固形物許容", "流路・管構造", "洗浄メンテナンス性"],
            "sec2_h2": "2D承認図作成前の必須確認パラメータ",
            "sec2_p": "スパイラル蓋の開閉クリアランスおよびフランジ規格（JIS / EN / ANSI / GOST / HG）を事前に確定します：",
            "t2_h": ["確認項目", "MZL-SPHE スパイラル式", "低圧シェル＆チューブ", "設計確認事項"],
        },
        "vi": {
            "title": "Bộ Trao đổi Nhiệt Tấm Xoắn MZL-SPHE & Ống Chùm (< 0.1 MPa)",
            "desc": "Bộ trao đổi nhiệt tấm xoắn tháo nắp MZL-SPHE Type II/III (kênh đơn 8-25 mm, tốc độ tự rửa 1.0-2.0 m/s) và ống chùm áp suất khí quyển (< 0.1 MPa / PED Art. 4(3) SEP).",
            "h1": "Hướng dẫn Bộ Trao đổi Nhiệt Tấm Xoắn MZL-SPHE &amp; Ống Chùm (&lt; 0.1 MPa)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Với nước thải chứa xơ sợi hoặc dung dịch nhuộm gây nghẹt dàn tấm gioăng, hãy chọn <strong>bộ trao đổi nhiệt tấm xoắn tháo nắp MZL-SPHE (Loại II / III)</strong> có kênh đơn <code>8–25 mm</code> tự rửa ở tốc độ <code>1.0–2.0 m/s</code>. Với chất lỏng sạch ở điều kiện khí quyển (<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP), dạng ống chùm ống thẳng giúp thông rửa cơ khí dễ dàng.",
            "sec1_h2": "So sánh Tấm xoắn vs Ống chùm vs Ống có cánh (< 0.1 MPa)",
            "sec1_p": "Toàn bộ dòng MZL-SPHE và ống chùm tuân thủ nghiêm ngặt phạm vi áp suất khí quyển (< 0.1 MPa / PED Art. 4(3) SEP):",
            "t1_h": ["Cấu trúc", "Môi chất & Cặn rắn", "Kích thước kênh / ống", "Khả năng vệ sinh"],
            "sec2_h2": "Thông số Bắt buộc Trước khi Xuất Bản vẽ 2D",
            "sec2_p": "Kiểm tra khoảng mở nắp bản lề và tiêu chuẩn mặt bích đấu nối:",
            "t2_h": ["Thông số", "Tấm xoắn MZL-SPHE", "Ống chùm (< 0.1 MPa)", "Lưu ý kiểm tra"],
        },
        "zh": {
            "title": "MZL-SPHE 可拆式螺旋板与常压管壳换热器选型指南（< 0.1 MPa）",
            "desc": "II/III 型可拆式螺旋板换热器（MZL-SPHE，8–25 mm 单通道、1.0–2.0 m/s 自冲刷防堵）与常压微正压（< 0.1 MPa / PED Art. 4(3) SEP）管壳式换热器选型对比。",
            "h1": "MZL-SPHE 可拆式螺旋板与常压管壳换热器指南（&lt; 0.1 MPa）",
            "bluf": "<strong>核心工程直答：</strong>针对印染废水、造纸浆料或含悬浮纤维极易堵塞普通板式换热器的工况，应选用 <strong>MZL-SPHE II/III 型可拆端盖螺旋板换热器</strong>（<code>8–25 mm</code> 单通道、<code>1.0–2.0 m/s</code> 自冲刷流速）。针对洁净液体且严格处于常压微正压（<code>&lt; 0.1 MPa</code> / PED Art. 4(3) SEP）的辅助冷却，可选直管易于机械通管的低压管壳式换热器。",
            "sec1_h2": "可拆螺旋板 vs 常压管壳 vs 翅片管换热器选型对比（< 0.1 MPa）",
            "sec1_p": "玛泽路换热 MZL-SPHE 系列及低压管壳严格限定在常压微正压非受压容器边界内（< 0.1 MPa / PED Art. 4(3) SEP，无 CE 标志）：",
            "t1_h": ["换热器结构", "适用介质与含固量", "流道 / 管束几何", "拆洗维护方式"],
            "sec2_h2": "出具 2D 确认图前必须核实的工况与空间参数",
            "sec2_p": "螺旋板设备需预留端盖铰链回转清洗空间，并确认进出口五国法兰标准：",
            "t2_h": ["核心参数", "MZL-SPHE 可拆螺旋板", "常压管壳 (< 0.1 MPa)", "确认要点"],
        },
    },
    "standard-tube-diameters-guide.html": {
        "en": {
            "title": "Standard Tube Diameters Comparison (9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm)",
            "desc": "Complete hydraulic and fin-process comparison for 9.52 mm, 12.7 mm, 15.88 mm, 19.05 mm, 25 mm, 32 mm, and 38 mm heat exchanger tubes including .035/.049/.065 wall gauges and velocity limits.",
            "h1": "Standard Heat Exchanger Tube Diameters Comparison (9.52–38 mm)",
            "bluf": "<strong>Direct Engineering Answer:</strong> Match base-tube OD to hydraulic flow and fin process: use <code>9.52 mm (3/8&quot;)</code> and <code>12.7 mm (1/2&quot;)</code> for compact AHU chilled-water coils, <code>15.88 mm (5/8&quot;)</code> and <code>19.05 mm (3/4&quot;)</code> for industrial steam dryers and mid-duty coolers, and <code>25 mm / 32 mm / 38 mm</code> for air-cooler bundles and atmospheric flue-gas air preheaters.",
            "sec1_h2": "7 Standard Tube ODs: Wall Gauges, Flow Area & Compatible Fin Processes",
            "sec1_p": "Internal cross-sectional area A_i = pi * (OD - 2*t)^2 / 4 governs fluid velocity and tubeside pressure drop. Keep water velocity within 0.8–2.5 m/s to prevent copper erosion or silting:",
            "t1_h": ["Tube OD (mm / in)", "Standard Wall Gauges (mm)", "Flow Area A_i (mm²)", "Compatible Fin Processes", "Primary Duty"],
            "sec2_h2": "Wall-Gauge & Velocity Selection Rules by Alloy",
            "sec2_p": "Never substitute thin .028\" copper in industrial steam dryers or high-vibration air coolers. Follow minimum wall limits:",
            "t2_h": ["Alloy (Whitelist)", "Min Recommended Wall (Steam / Cooler)", "Max Tubeside Water Velocity", "Key Hydraulic Rule"],
        },
        "ru": {
            "title": "Сравнение стандартных диаметров труб (9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 мм)",
            "desc": "Гидравлика, толщина стенки (.035/.049/.065 дюйма), площадь проходного сечения и совместимые способы оребрения для труб 9.52, 12.7, 15.88, 19.05, 25, 32 и 38 мм.",
            "h1": "Сравнение стандартных диаметров теплообменных труб (9.52–38 мм)",
            "bluf": "<strong>Прямой инженерный ответ:</strong> <code>9.52 мм (3/8&quot;)</code> и <code>12.7 мм (1/2&quot;)</code> применяются в компактных охладителях AHU, <code>15.88 мм (5/8&quot;)</code> и <code>19.05 мм (3/4&quot;)</code> — в паровых сушилках, а <code>25 / 32 / 38 мм</code> — в пучках АВО и атмосферных газовых подогревателях.",
            "sec1_h2": "7 стандартных диаметров: стенки, сечение и технологии оребрения",
            "sec1_p": "Внутреннее сечение A_i = pi * (OD - 2*t)^2 / 4 определяет скорость потока и гидравлические потери. Для воды поддерживайте скорость 0.8–2.5 м/с:",
            "t1_h": ["OD (мм / дюйм)", "Толщина стенки (мм)", "Сечение A_i (мм²)", "Совместимое оребрение", "Основное применение"],
            "sec2_h2": "Нормы толщины стенки и предельные скорости по сплавам",
            "sec2_p": "Не допускайте занижения толщины стенки в паровых калориферах и вибрационных пучках АВО:",
            "t2_h": ["Сплав (белый список)", "Мин. стенка (пар / АВО)", "Макс. скорость воды", "Гидравлическое правило"],
        },
        "es": {
            "title": "Comparativa de Diámetros de Tubo (9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm)",
            "desc": "Comparativa hidráulica y de aleteado para tubos de 9.52 mm, 12.7 mm, 15.88 mm, 19.05 mm, 25 mm, 32 mm y 38 mm con espesores .035/.049/.065 y velocidades límite.",
            "h1": "Comparativa de Diámetros Estándar de Tubo (9.52 a 38 mm)",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Seleccione <code>9.52 mm (3/8&quot;)</code> y <code>12.7 mm (1/2&quot;)</code> para baterías UTA compactas, <code>15.88 mm (5/8&quot;)</code> y <code>19.05 mm (3/4&quot;)</code> para secaderos a vapor, y <code>25 / 32 / 38 mm</code> para haces de aerorefrigerantes y precalentadores atmosféricos de gases.",
            "sec1_h2": "7 Diámetros Estándar: Espesores, Área Interna y Procesos de Aleta",
            "sec1_p": "El área interna A_i = pi * (OD - 2*t)^2 / 4 fija la velocidad del fluido. Mantenga velocidades de agua entre 0.8 y 2.5 m/s:",
            "t1_h": ["OD (mm / pulg.)", "Espesores Estándar (mm)", "Área A_i (mm²)", "Procesos Compatibles", "Servicio Principal"],
            "sec2_h2": "Reglas de Espesor Mínimo y Velocidad por Aleación",
            "sec2_p": "No acepte paredes extrafinas en vapor ni en haces sometidos a vibración:",
            "t2_h": ["Aleación", "Espesor Mín. (Vapor / Haz)", "Vel. Máx. Agua", "Regla Hidráulica"],
        },
        "de": {
            "title": "Rohrdurchmesser-Vergleich (9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm)",
            "desc": "Hydraulischer und berippungstechnischer Vergleich für Wärmetauscherrohre von 9.52 mm bis 38 mm inkl. Wandstärken .035/.049/.065 und Geschwindigkeitsgrenzen.",
            "h1": "Vergleich der Standard-Rohrdurchmesser (9.52 bis 38 mm)",
            "bluf": "<strong>Direkte Antwort:</strong> Nutzen Sie <code>9.52 mm (3/8&quot;)</code> und <code>12.7 mm (1/2&quot;)</code> für kompakte RLT-Register, <code>15.88 mm (5/8&quot;)</code> und <code>19.05 mm (3/4&quot;)</code> für Dampftrockner, sowie <code>25 / 32 / 38 mm</code> für Luftkühler-Rohrbündel und atmosphärische Rauchgasvorwärmer.",
            "sec1_h2": "7 Standard-Rohrdurchmesser: Wandstärken, Querschnitt & Rippenarten",
            "sec1_p": "Der freie Querschnitt A_i = pi * (OD - 2*t)^2 / 4 bestimmt Strömungsgeschwindigkeit und Druckverlust (Wasser ideal 0.8–2.5 m/s):",
            "t1_h": ["AD (mm / Zoll)", "Wandstärken (mm)", "Fläche A_i (mm²)", "Geeignete Berippung", "Haupteinsatz"],
            "sec2_h2": "Mindestwandstärken & Geschwindigkeitsgrenzen je Werkstoff",
            "sec2_p": "Vermeiden Sie Unterdimensionierung der Rohrwand bei Dampfbetrieb und schwingenden Rohrbündeln:",
            "t2_h": ["Werkstoff", "Min. Wand (Dampf / Bündel)", "Max. Wassergeschw.", "Hydraulik-Regel"],
        },
        "fr": {
            "title": "Comparatif des Diamètres de Tubes (9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm)",
            "desc": "Comparaison hydraulique et ailetage des tubes de 9.52 mm à 38 mm : épaisseurs .035/.049/.065, section de passage A_i et vitesses limites.",
            "h1": "Comparatif des Diamètres Standard de Tubes (9.52 à 38 mm)",
            "bluf": "<strong>Réponse Technique Directe :</strong> Utilisez <code>9.52 mm (3/8&quot;)</code> et <code>12.7 mm (1/2&quot;)</code> pour les batteries CTA compactes, <code>15.88 mm (5/8&quot;)</code> et <code>19.05 mm (3/4&quot;)</code> pour la vapeur en séchoir, et <code>25 / 32 / 38 mm</code> pour les faisceaux d'aéroréfrigérants et préchauffeurs de fumées.",
            "sec1_h2": "7 Diamètres Standard : Épaisseurs, Section & Procédés d'Ailetage",
            "sec1_p": "La section interne A_i = pi * (OD - 2*t)^2 / 4 régit la vitesse et la perte de charge (eau entre 0.8 et 2.5 m/s) :",
            "t1_h": ["DE (mm / po)", "Épaisseurs Standard (mm)", "Section A_i (mm²)", "Procédés Compatibles", "Service Principal"],
            "sec2_h2": "Règles d'Épaisseur Minimale et de Vitesse par Alliage",
            "sec2_p": "Évitez les parois trop fines sur la vapeur et les faisceaux soumis aux vibrations :",
            "t2_h": ["Alliage", "Épaisseur Min. (Vapeur)", "Vitesse Max Eau", "Règle Hydraulique"],
        },
        "ja": {
            "title": "標準伝熱管外径 徹底比較（9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm）",
            "desc": "9.52 mm〜38 mm 全7サイズ伝熱管の肉厚（.035/.049/.065インチ）・流路断面積・適合フィン加工・許容流速の比較表。",
            "h1": "標準伝熱管外径 比較表（9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm）",
            "bluf": "<strong>技術結論：</strong>空調冷水コイルには <code>9.52 mm (3/8&quot;)</code>・<code>12.7 mm (1/2&quot;)</code>、乾燥機蒸気加熱には <code>15.88 mm (5/8&quot;)</code>・<code>19.05 mm (3/4&quot;)</code>、空冷バンドルおよび大気圧排ガス予熱器には <code>25 / 32 / 38 mm</code> を選定するのが標準です。",
            "sec1_h2": "7種類の標準管外径：肉厚・断面積 A_i・適合フィン方式",
            "sec1_p": "管内断面積 A_i = pi * (OD - 2*t)^2 / 4 が流速と圧力損失を決定します。清水流速は 0.8–2.5 m/s を目安とします：",
            "t1_h": ["管外径 (mm / in)", "標準肉厚 (mm)", "流路面積 A_i (mm²)", "適合フィン加工", "主な用途"],
            "sec2_h2": "材質別の最小肉厚と許容流速ルール",
            "sec2_p": "蒸気・振動環境では肉厚不足による疲労割れを防ぐため規定肉厚以上を使用します：",
            "t2_h": ["材質", "最小推奨肉厚 (蒸気・管束)", "最大許容水流速", "設計上の留意点"],
        },
        "vi": {
            "title": "So sánh Đường kính Ống Tiêu chuẩn (9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm)",
            "desc": "Thông số thủy lực, độ dày thành (.035/.049/.065 inch), tiết diện dòng chảy và công nghệ cánh tương thích cho ống 9.52 đến 38 mm.",
            "h1": "So sánh 7 Đường kính Ống Truyền nhiệt Tiêu chuẩn (9.52–38 mm)",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Dùng ống <code>9.52 mm (3/8&quot;)</code> và <code>12.7 mm (1/2&quot;)</code> cho dàn lạnh AHU, <code>15.88 mm (5/8&quot;)</code> và <code>19.05 mm (3/4&quot;)</code> cho dàn hơi máy sấy, và <code>25 / 32 / 38 mm</code> cho cụm ống làm mát gió và thu hồi nhiệt khói thải khí quyển.",
            "sec1_h2": "7 Cỡ Ống Chuẩn: Độ dày, Tiết diện A_i & Công nghệ Cánh",
            "sec1_p": "Tiết diện trong A_i = pi * (OD - 2*t)^2 / 4 quyết định vận tốc dòng và tổn thất áp. Giữ vận tốc nước trong dải 0.8–2.5 m/s:",
            "t1_h": ["OD (mm / inch)", "Độ dày chuẩn (mm)", "Tiết diện A_i (mm²)", "Công nghệ cánh", "Ứng dụng chính"],
            "sec2_h2": "Quy tắc Độ dày Tối thiểu & Giới hạn Vận tốc theo Vật liệu",
            "sec2_p": "Tránh dùng ống quá mỏng trong dàn hơi áp lực hoặc cụm ống rung động cao:",
            "t2_h": ["Vật liệu", "Thành tối thiểu (Hơi/Cụm)", "Vận tốc nước tối đa", "Quy tắc thủy lực"],
        },
        "zh": {
            "title": "标准传热管径全对比（9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm）",
            "desc": "9.52 mm 至 38 mm 七种标准基管壁厚（.035/.049/.065 英寸）、流通截面积、允许流速与适配翅片工艺全面对比。",
            "h1": "工业换热器 7 种标准基管外径对比（9.52–38 mm）",
            "bluf": "<strong>核心工程直答：</strong>空调表冷器常用 <code>9.52 mm (3/8&quot;)</code> 与 <code>12.7 mm (1/2&quot;)</code>；烘干机蒸汽加热器主选 <code>15.88 mm (5/8&quot;)</code> 与 <code>19.05 mm (3/4&quot;)</code>；工业空冷器管束与常压烟气空气预热器主选 <code>25 / 32 / 38 mm</code> 大管径。",
            "sec1_h2": "7 种标准管径壁厚、流通截面积与适配翅片工艺表",
            "sec1_p": "管内流通截面积 A_i = pi * (OD - 2*t)^2 / 4 决定管程流速与压降，水侧推荐流速控制在 0.8–2.5 m/s 之间以防冲刷或结垢：",
            "t1_h": ["基管外径 (mm / 英寸)", "常用壁厚规格 (mm)", "单管流通面积 A_i (mm²)", "适配翅片工艺", "核心适用工况"],
            "sec2_h2": "不同白名单材质的最小壁厚与流速红线",
            "sec2_p": "蒸汽加热与户外空冷管束严禁使用过薄管壁，紫铜管水侧超速亦会加速弯头冲蚀穿孔：",
            "t2_h": ["白名单材质", "建议最小壁厚 (蒸汽/空冷)", "水侧最高允许流速", "水力选型要点"],
        },
    },
    "coil-failure-troubleshooting-checklist.html": {
        "en": {
            "title": "Industrial Coil Failure Troubleshooting & Root-Cause Checklist",
            "desc": "Diagnostic matrix for condensate CO2/O2 corrosion, 316L chloride SCC, air-side lint plugging, tube-side scaling, waterhammer, 09CrCuSb dew-point attack, DN100 215 vs 220 mm flange mismatch, and LH/RH handing errors.",
            "h1": "Industrial Heat Exchanger Coil Failure Troubleshooting Checklist",
            "bluf": "<strong>Direct Engineering Answer:</strong> Replacing a failed coil with identical specs repeats the failure within 6–18 months. Diagnose the exact root cause first: condensate <code>CO2/O2</code> grooving, <code>316L</code> chloride SCC above 60 °C, lint plugging on &gt;10 FPI dryers, steam waterhammer, <code>DN100</code> <code>215 vs 220 mm</code> flange bind, or sulfuric-acid dew-point perforation (requiring <code>09CrCuSb</code> ND steel).",
            "sec1_h2": "10-Mode Forensic Failure Triage Matrix",
            "sec1_p": "Match visual inspection symptoms and water/gas chemistry to the verified root cause and permanent material/process remedy:",
            "t1_h": ["Observed Symptom", "Root Cause", "Field Verification", "Permanent Engineering Fix"],
            "sec2_h2": "Pre-Order 6-Point Anti-Repeat Inspection Checklist",
            "sec2_p": "Confirm these six operating facts in your RFQ before signing off on the 2D approval drawing:",
            "t2_h": ["Check Item", "Question to Answer", "Action Triggered"],
        },
        "ru": {
            "title": "Чек-лист диагностики отказов и коррозии теплообменников",
            "desc": "Матрица причин отказов: углекислотная коррозия конденсата, хлоридное SCC 316L, забивание ребер, гидроудар, кислотная точка росы (09CrCuSb), несовпадение фланцев DN100 215/220 мм и ошибка LH/RH.",
            "h1": "Чек-лист диагностики отказов промышленных теплообменников",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Простая замена вышедшего из строя теплообменника на «такой же» повторяет поломку через 6–18 месяцев. Определите первопричину: коррозия от CO2 в конденсате, хлоридное растрескивание <code>316L</code>, забивание пухом при &gt;10 FPI, гидроудар, несовпадение фланца <code>215 vs 220 мм</code> или сернокислотная точка росы (нужна сталь <code>09CrCuSb</code>).",
            "sec1_h2": "Матрица расследования 10 типовых видов отказов",
            "sec1_p": "Сопоставьте внешние признаки повреждения с коренной причиной и правильным выбором сплава или обвязки:",
            "t1_h": ["Признак отказа", "Коренная причина", "Проверка на месте", "Постоянное инженерное решение"],
            "sec2_h2": "Контрольный список из 6 пунктов перед заказом замены",
            "sec2_p": "Проверьте эти шесть условий до подписания 2D-чертежа:",
            "t2_h": ["Пункт проверки", "Контрольный вопрос", "Требуемое изменение в ТЗ"],
        },
        "es": {
            "title": "Checklist de Diagnóstico y Fallos en Baterías e Intercambiadores",
            "desc": "Matriz forense de fallos: corrosión por CO2/O2 en condensado, SCC por cloruros en 316L, taponamiento lado aire, incrustación, golpe de ariete, punto de rocío ácido (09CrCuSb) y error de brida DN100 215 vs 220 mm.",
            "h1": "Lista de Verificación y Diagnóstico de Fallos en Baterías",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Reemplazar una batería averiada por otra idéntica repite el fallo en 6–18 meses. Identifique antes la causa raíz: ranurado por <code>CO2/O2</code> en condensado, fisuración SCC de <code>316L</code> por cloruros, pelusa en &gt;10 FPI, golpe de ariete, brida <code>215 vs 220 mm</code> o punto de rocío ácido (requiere <code>09CrCuSb</code>).",
            "sec1_h2": "Matriz de Diagnóstico para 10 Modos de Fallo",
            "sec1_p": "Relacione el síntoma observado en planta con su mecanismo de degradación y solución definitiva:",
            "t1_h": ["Síntoma Observado", "Causa Raíz", "Verificación en Campo", "Solución Técnica Definitiva"],
            "sec2_h2": "Chequeo de 6 Puntos Antes de Ordenar el Reemplazo",
            "sec2_p": "Confirme estos seis datos antes de aprobar el plano 2D:",
            "t2_h": ["Punto de Control", "Pregunta Clave", "Acción en el Diseño"],
        },
        "de": {
            "title": "Checkliste zur Fehlerdiagnose & Schadensanalyse an Wärmetauschern",
            "desc": "Diagnosematrix für Kondensatkorrosion (CO2/O2), Chlorid-SCC bei 316L, Luftseiten-Verschmutzung, Wasserschlag, Säuretaupunkt (09CrCuSb), DN100 215 vs 220 mm Flanschfehler und LH/RH-Vertauschung.",
            "h1": "Checkliste zur Fehlerdiagnose an industriellen Wärmetauschern",
            "bluf": "<strong>Direkte Antwort:</strong> Ein 1:1-Tausch ohne Ursachenanalyse führt oft nach 6–18 Monaten zum erneuten Ausfall. Klären Sie vorab: <code>CO2/O2</code>-Kondensatkorrosion, <code>316L</code>-Chlorid-SCC, Flusenverstopfung bei &gt;10 FPI, Wasserschlag, Flanschfehler <code>215 vs 220 mm</code> oder Säuretaupunktkorrosion (erfordert <code>09CrCuSb</code> ND-Stahl).",
            "sec1_h2": "Diagnosematrix für 10 typische Schadensbilder",
            "sec1_p": "Ordnen Sie das Schadensbild vor Ort der Ursache und der passenden Werkstoff- oder Verrohrungsmaßnahme zu:",
            "t1_h": ["Schadensbild", "Grundursache", "Prüfung vor Ort", "Dauerhafte Abhilfe"],
            "sec2_h2": "6-Punkte-Check vor Freigabe der 2D-Zeichnung",
            "sec2_p": "Klären Sie diese sechs Fragen vor Bestellung des Ersatzregisters:",
            "t2_h": ["Prüfpunkt", "Zu klärende Frage", "Abgeleitete Maßnahme"],
        },
        "fr": {
            "title": "Checklist de Diagnostic des Défaillances de Batteries Industrielles",
            "desc": "Matrice de diagnostic : corrosion CO2/O2 des condensats, fissuration SCC chlorures 316L, colmatage côté air, coup de bélier, point de rocée acide (09CrCuSb), écart bride DN100 215 vs 220 mm et inversion LH/RH.",
            "h1": "Checklist de Diagnostic des Pannes d'Échangeurs & Batteries",
            "bluf": "<strong>Réponse Technique Directe :</strong> Remplacer à l'identique une batterie défaillante reproduit la panne sous 6 à 18 mois. Identifiez d'abord la cause : corrosion <code>CO2/O2</code> des condensats, corrosion sous contrainte SCC du <code>316L</code>, colmatage &gt;10 FPI, coup de bélier, bride <code>215 vs 220 mm</code> ou rosée acide (acier <code>09CrCuSb</code>).",
            "sec1_h2": "Matrice de Diagnostic sur 10 Modes de Défaillance",
            "sec1_p": "Associez les symptômes constatés aux vérifications terrain et au correctif matériau ou montage :",
            "t1_h": ["Symptôme Observé", "Cause Racine", "Vérification Terrain", "Correctif Technique Durable"],
            "sec2_h2": "Contrôle en 6 Points Avant Validation du Plan 2D",
            "sec2_p": "Validez ces six points dans votre demande RFQ avant fabrication :",
            "t2_h": ["Point de Contrôle", "Question à Trancher", "Action Technique"],
        },
        "ja": {
            "title": "熱交換器コイル故障診断・再発防止チェックリスト",
            "desc": "ドレンCO2/O2腐食・316L塩化物応力腐食割れ(SCC)・空気側リント目詰まり・ウォーターハンマー・硫酸露点穿孔(09CrCuSb)・DN100 215 vs 220 mm フランジ不一致・LH/RH逆勝手の診断表。",
            "h1": "熱交換器コイル故障トリアージ・再発防止チェックリスト",
            "bluf": "<strong>技術結論：</strong>破損コイルを同一仕様のまま交換すると6〜18か月で再発します。ドレンの <code>CO2/O2</code> 溝状腐食、高温塩化物による <code>316L</code> SCC、<code>10 FPI</code> 超でのリント詰まり、ウォーターハンマー、<code>215 vs 220 mm</code> フランジ不一致、硫酸露点腐食（<code>09CrCuSb</code> 要）を事前に切り分けてください。",
            "sec1_h2": "10大故障モード診断マトリクス",
            "sec1_p": "現地での破損状況から根本原因と恒久対策（材質変更・配管改善）を特定します：",
            "t1_h": ["現地の症状", "根本原因", "現地確認方法", "恒久対策"],
            "sec2_h2": "2D承認図サイン前の6項目再発防止チェック",
            "sec2_p": "発注前のRFQ段階で以下6点を必ず確認してください：",
            "t2_h": ["確認項目", "確認すべき設問", "設計への反映事項"],
        },
        "vi": {
            "title": "Danh sách Kiểm tra Chẩn đoán Hư hỏng & Phòng ngừa Dàn Coil",
            "desc": "Ma trận chẩn đoán ăn mòn CO2/O2 nước ngưng, nứt SCC do clo trên 316L, nghẹt bụi phía gió, đóng cặn trong ống, thủy kích, điểm sương axit (09CrCuSb), lệch bích DN100 215 vs 220 mm.",
            "h1": "Danh sách Kiểm tra Chẩn đoán Hư hỏng Dàn Trao đổi Nhiệt",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Thay y hệt quy cách dàn coil bị hỏng sẽ làm lỗi lặp lại sau 6–18 tháng. Hãy xác định đúng nguyên nhân gốc: ăn mòn <code>CO2/O2</code> nước ngưng, nứt <code>316L</code> do clorua, bít xơ vải ở &gt;10 FPI, thủy kích hơi, lệch bích <code>215 vs 220 mm</code> hoặc ăn mòn điểm sương axit (cần thép <code>09CrCuSb</code>).",
            "sec1_h2": "Ma trận Chẩn đoán 10 Dạng Hư hỏng Điển hình",
            "sec1_p": "Đối chiếu dấu hiệu thực tế với nguyên nhân gốc và giải pháp khắc phục triệt để:",
            "t1_h": ["Triệu chứng Quan sát", "Nguyên nhân Gốc", "Kiểm tra Hiện trường", "Giải pháp Kỹ thuật Lâu dài"],
            "sec2_h2": "6 Điểm Kiểm tra Tránh Lặp lại Lỗi Trước khi Duyệt Bản vẽ 2D",
            "sec2_p": "Xác nhận 6 thông tin vận hành dưới đây trước khi đặt gia công:",
            "t2_h": ["Hạng mục", "Câu hỏi cần làm rõ", "Hành động trong thiết kế"],
        },
        "zh": {
            "title": "工业盘管失效排查与防复发诊断决策清单",
            "desc": "冷凝水 CO2/O2 腐蚀、316L 氯离子应力腐蚀开裂(SCC)、空气侧堵灰、管内结垢、蒸汽水锤、09CrCuSb 酸露点穿孔、DN100 215 vs 220 mm 法兰错配与左右镜像排查清单。",
            "h1": "工业换热器与盘管失效排查诊断决策清单",
            "bluf": "<strong>核心工程直答：</strong>仅按原样复刻已损坏盘管，往往会在 6–18 个月内重复失效。投产前必须先锁定根因：冷凝水 <code>CO2/O2</code> 沟槽腐蚀、高温高氯导致的 <code>316L</code> SCC、<code>&gt;10 FPI</code> 烘干机堵灰、蒸汽水锤、<code>DN100</code> <code>215 vs 220 mm</code> 法兰不合孔或酸露点穿孔（须改用 <code>09CrCuSb</code> ND 钢）。",
            "sec1_h2": "10 类典型失效症状根因诊断矩阵",
            "sec1_p": "根据拆解外观与介质化验结果，对照下表锁定根因并实施材质或管路升级：",
            "t1_h": ["现场失效现象", "核心失效根因", "现场排查验证方法", "永久性工程整改方案"],
            "sec2_h2": "签字确认 2D 图纸前必查 6 项防复发清单",
            "sec2_p": "发单前逐项核对以下 6 个工况边界，避免新盘管重蹈覆辙：",
            "t2_h": ["核查项", "现场需回答的问题", "触发的设计调整"],
        },
    },
    "cad-xlsx-pdf-downloads.html": {
        "en": {
            "title": "Zero-Login CAD (DXF / STL / SCAD), XLSX & PDF Engineering Downloads",
            "desc": "Direct login-free downloads from MAZELU Heat Exchange (CN2026350XWG1S6): R12 DXF (AC1009), 2-manifold STL & SCAD, live-formula Excel workbooks, printable A3/A4 PDF wall charts. Compatible with AutoCAD, FreeCAD, SolidWorks & GrabCAD/TraceParts/3D ContentCentral.",
            "h1": "Zero-Login CAD (DXF / STL / SCAD), Excel &amp; PDF Engineering Downloads",
            "bluf": "<strong>Direct Engineering Answer:</strong> Download all <strong>MAZELU Heat Exchange</strong> engineering deliverables with zero registration: ASCII R12 <code>.dxf</code> (<code>AC1009</code>), watertight 2-manifold <code>.stl</code> &amp; parametric <code>.scad</code>, live-formula <code>.xlsx</code> suites, printable A3/A4 <code>.pdf</code> workshop charts, and <code>.csv/.json</code> SSOT datasets. Verified compatible with <strong>AutoCAD / FreeCAD / SolidWorks</strong> and ready for <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (Workshop ID: <code>CN2026350XWG1S6</code>).",
            "sec1_h2": "CAD, Spreadsheet & Workshop Wall-Chart Asset Directory",
            "sec1_p": "Every binary and CAD file passes the same zero-veto compliance check as our HTML hub (zero pricing formulas, plaintext sales@wxjnhr.com, full attribution to MAZELU Heat Exchange):",
            "t1_h": ["Asset Category", "File Format & Standard", "Direct Download Link", "CAD / Directory Interoperability"],
            "sec2_h2": "CAD Interoperability & Directory Readiness Notes (CN2026350XWG1S6)",
            "sec2_p": "How to import our R12 DXF, STL, and OpenSCAD assets directly into plant design tools or enterprise part libraries:",
            "t2_h": ["Platform / Format", "Technical Standard Used", "Verified Import Workflow"],
        },
        "ru": {
            "title": "Бесплатное скачивание CAD (DXF / STL / SCAD), XLSX и PDF без регистрации",
            "desc": "Прямые ссылки без логина от MAZELU Heat Exchange (CN2026350XWG1S6): DXF R12 (AC1009), STL, SCAD, Excel (.xlsx) с формулами, плакаты PDF A3/A4. Совместимо с AutoCAD, FreeCAD, SolidWorks и GrabCAD/TraceParts/3D ContentCentral.",
            "h1": "Библиотека CAD (DXF / STL / SCAD), Excel и PDF без регистрации",
            "bluf": "<strong>Прямой инженерный ответ:</strong> Скачивайте без регистрации все файлы <strong>MAZELU Heat Exchange</strong>: чертежи ASCII DXF R12 (<code>AC1009</code>), замкнутые 3D-модели <code>.stl</code> и параметрические <code>.scad</code>, расчетные книги <code>.xlsx</code>, настенные плакаты <code>.pdf</code> A3/A4 и датасеты <code>.csv/.json</code>. Совместимо с <strong>AutoCAD / FreeCAD / SolidWorks</strong> и готово для <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (<code>CN2026350XWG1S6</code>).",
            "sec1_h2": "Каталог прямых загрузок CAD, Excel и PDF",
            "sec1_p": "Все файлы проходят автоматическую проверку SSOT без ценовых формул и без искажения стандартов:",
            "t1_h": ["Категория", "Формат и стандарт", "Прямая ссылка", "Совместимость с САПР"],
            "sec2_h2": "Совместимость с AutoCAD / FreeCAD / SolidWorks и каталогами",
            "sec2_p": "Рекомендации по импорту R12 DXF, 2-manifold STL и SCAD в проектные САПР и библиотеки компонентов:",
            "t2_h": ["Система / Формат", "Спецификация", "Порядок импорта"],
        },
        "es": {
            "title": "Descargas Directas CAD (DXF / STL / SCAD), XLSX y PDF sin Registro",
            "desc": "Descargas sin registro de MAZELU Heat Exchange (CN2026350XWG1S6): DXF R12 (AC1009), STL y SCAD, Excel (.xlsx) y láminas PDF A3/A4. Compatible con AutoCAD, FreeCAD, SolidWorks y GrabCAD/TraceParts/3D ContentCentral.",
            "h1": "Descargas CAD (DXF / STL / SCAD), Excel y PDF sin Registro",
            "bluf": "<strong>Respuesta Técnica Directa:</strong> Acceda sin login a todos los activos de <strong>MAZELU Heat Exchange</strong>: planos <code>.dxf</code> R12 (<code>AC1009</code>), sólidos <code>.stl</code> y <code>.scad</code>, libros <code>.xlsx</code> con fórmulas en vivo, pósteres de taller <code>.pdf</code> A3/A4 y tablas <code>.csv/.json</code>. Compatibles con <strong>AutoCAD / FreeCAD / SolidWorks</strong> y listos para <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (<code>CN2026350XWG1S6</code>).",
            "sec1_h2": "Índice de Activos CAD, Hojas de Cálculo y Láminas PDF",
            "sec1_p": "Cada archivo cumple nuestra auditoría técnica abierta (cero fórmulas de precio y datos dimensionales exactos):",
            "t1_h": ["Categoría", "Formato y Norma", "Enlace Directo", "Compatibilidad CAD"],
            "sec2_h2": "Notas de Interoperabilidad CAD y Bibliotecas 3D (CN2026350XWG1S6)",
            "sec2_p": "Flujo verificado para abrir DXF R12, STL estanco y OpenSCAD en entornos CAD industriales:",
            "t2_h": ["Plataforma / Formato", "Estándar Técnico", "Flujo de Importación"],
        },
        "de": {
            "title": "Login-freie CAD (DXF / STL / SCAD), XLSX & PDF Downloads",
            "desc": "Direktdownloads ohne Registrierung von MAZELU Heat Exchange (CN2026350XWG1S6): DXF R12 (AC1009), STL & SCAD, Excel (.xlsx) und A3/A4 PDF-Tafeln für AutoCAD, FreeCAD, SolidWorks & GrabCAD/TraceParts/3D ContentCentral.",
            "h1": "Login-freie CAD- (DXF / STL / SCAD), Excel- &amp; PDF-Downloads",
            "bluf": "<strong>Direkte Antwort:</strong> Laden Sie alle technischen Dateien von <strong>MAZELU Heat Exchange</strong> ohne Registrierung: ASCII DXF R12 (<code>AC1009</code>), geschlossene <code>.stl</code> &amp; parametrische <code>.scad</code>-Modelle, Excel-Arbeitsmappen <code>.xlsx</code>, druckbare A3/A4-Wandtafeln <code>.pdf</code> sowie <code>.csv/.json</code>-Daten. Kompatibel mit <strong>AutoCAD / FreeCAD / SolidWorks</strong> und bereit für <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (<code>CN2026350XWG1S6</code>).",
            "sec1_h2": "Verzeichnis der CAD-, Excel- & PDF-Arbeitsmittel",
            "sec1_p": "Alle Dateien sind frei von Preisformeln und auf SSOT-Maßhaltigkeit geprüft:",
            "t1_h": ["Kategorie", "Format & Norm", "Direktdownload", "CAD-Kompatibilität"],
            "sec2_h2": "Hinweise zu CAD-Interoperabilität & 3D-Portalen (CN2026350XWG1S6)",
            "sec2_p": "So öffnen und integrieren Sie unsere DXF-, STL- und OpenSCAD-Dateien nahtlos:",
            "t2_h": ["System / Format", "Technischer Standard", "Import-Ablauf"],
        },
        "fr": {
            "title": "Téléchargements Directs CAD (DXF / STL / SCAD), XLSX & PDF Sans Inscription",
            "desc": "Téléchargements libres MAZELU Heat Exchange (CN2026350XWG1S6) : DXF R12 (AC1009), STL, SCAD, classeurs Excel (.xlsx) et affiches PDF A3/A4 compatibles AutoCAD, FreeCAD, SolidWorks & GrabCAD/TraceParts/3D ContentCentral.",
            "h1": "Téléchargements Directs CAD (DXF / STL / SCAD), Excel &amp; PDF",
            "bluf": "<strong>Réponse Technique Directe :</strong> Téléchargez sans compte tous les fichiers <strong>MAZELU Heat Exchange</strong> : plans <code>.dxf</code> R12 (<code>AC1009</code>), modèles <code>.stl</code> et <code>.scad</code>, classeurs <code>.xlsx</code> à formules actives, affiches atelier <code>.pdf</code> A3/A4 et données <code>.csv/.json</code>. Compatibles <strong>AutoCAD / FreeCAD / SolidWorks</strong> et prêts pour <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (<code>CN2026350XWG1S6</code>).",
            "sec1_h2": "Catalogue des Fichiers CAD, Excel et Fiches PDF",
            "sec1_p": "Tous les fichiers sont vérifiés sans formule tarifaire et conformes aux dimensions SSOT :",
            "t1_h": ["Catégorie", "Format & Norme", "Lien Direct", "Interopérabilité CAD"],
            "sec2_h2": "Notes de Compatibilité CAD & Bibliothèques 3D (CN2026350XWG1S6)",
            "sec2_p": "Bonnes pratiques pour importer nos DXF R12, STL fermés et modèles OpenSCAD :",
            "t2_h": ["Outil / Format", "Standard Appliqué", "Procédure d'Import"],
        },
        "ja": {
            "title": "登録不要 CAD (DXF / STL / SCAD)・Excel (.xlsx)・PDF 技術資料ダウンロード",
            "desc": "MAZELU Heat Exchange（CN2026350XWG1S6）無料ダウンロード：DXF R12 (AC1009)、閉多様体 STL、SCAD、数式内蔵 Excel、A3/A4 PDFチャート。AutoCAD・FreeCAD・SolidWorks および GrabCAD・TraceParts・3D ContentCentral 対応。",
            "h1": "登録不要 CAD (DXF / STL / SCAD)・Excel・PDF 技術資料ダウンロード",
            "bluf": "<strong>技術結論：</strong><strong>MAZELU Heat Exchange</strong> の全エンジニアリング資料（ASCII R12 <code>.dxf</code> (<code>AC1009</code>)・閉多様体 <code>.stl</code>・パラメトリック <code>.scad</code>・計算式入 <code>.xlsx</code>・現場掲示用 A3/A4 <code>.pdf</code>・<code>.csv/.json</code>）をログイン不要で即ダウンロードできます。<strong>AutoCAD / FreeCAD / SolidWorks</strong> 互換および <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> 登録対応（<code>CN2026350XWG1S6</code>）。",
            "sec1_h2": "CAD・計算Excel・印刷用PDF アセット一覧",
            "sec1_p": "すべてのファイルはSSOT寸法検証およびゼロ価格式ルールに適合しています：",
            "t1_h": ["種別", "形式・規格", "直リンク", "CAD・環境互換性"],
            "sec2_h2": "CAD 互換性と 3D ライブラリ対応ノート（CN2026350XWG1S6）",
            "sec2_p": "R12 DXF・STL・OpenSCAD ファイルを設計CADへ取り込む際の手順：",
            "t2_h": ["環境 / 形式", "準拠仕様", "インポート手順"],
        },
        "vi": {
            "title": "Tải Miễn phí CAD (DXF / STL / SCAD), XLSX & PDF Không Cần Đăng nhập",
            "desc": "Tải trực tiếp từ MAZELU Heat Exchange (CN2026350XWG1S6): DXF R12 (AC1009), STL, SCAD, Excel (.xlsx) công thức động, áp phích PDF A3/A4. Tương thích AutoCAD, FreeCAD, SolidWorks & GrabCAD/TraceParts/3D ContentCentral.",
            "h1": "Kho Tải Trực tiếp CAD (DXF / STL / SCAD), Excel &amp; PDF Không Cần Đăng nhập",
            "bluf": "<strong>Trả lời Kỹ thuật Trực tiếp:</strong> Tải miễn phí toàn bộ tài liệu kỹ thuật của <strong>MAZELU Heat Exchange</strong>: bản vẽ <code>.dxf</code> R12 (<code>AC1009</code>), mô hình 3D kín <code>.stl</code> &amp; <code>.scad</code>, bảng tính <code>.xlsx</code>, áp phích xưởng <code>.pdf</code> A3/A4 và dữ liệu <code>.csv/.json</code>. Tương thích <strong>AutoCAD / FreeCAD / SolidWorks</strong> và sẵn sàng cho <strong>GrabCAD / TraceParts / 3D ContentCentral</strong> (<code>CN2026350XWG1S6</code>).",
            "sec1_h2": "Danh mục Tệp CAD, Bảng tính Excel & Tài liệu PDF",
            "sec1_p": "Mọi tệp đều được kiểm tra chuẩn kích thước SSOT và không chứa công thức định giá:",
            "t1_h": ["Nhóm tài liệu", "Định dạng & Chuẩn", "Link Tải trực tiếp", "Tương thích CAD"],
            "sec2_h2": "Ghi chú Tương thích CAD & Thư viện 3D (CN2026350XWG1S6)",
            "sec2_p": "Hướng dẫn mở tệp DXF R12, STL kín và OpenSCAD trên phần mềm thiết kế:",
            "t2_h": ["Phần mềm / Định dạng", "Tiêu chuẩn kỹ thuật", "Quy trình nhập tệp"],
        },
        "zh": {
            "title": "免登录 CAD (DXF / STL / SCAD)、Excel (.xlsx) 与 PDF 工程下载中心",
            "desc": "玛泽路换热（CN2026350XWG1S6）免注册直接下载：R12 DXF (AC1009)、闭合流形 STL 与 SCAD、动态公式 Excel 工作簿、A3/A4 打印墙贴 PDF，兼容 AutoCAD / FreeCAD / SolidWorks 及 GrabCAD / TraceParts / 3D ContentCentral。",
            "h1": "免登录 CAD (DXF / STL / SCAD)、Excel 与 PDF 工程资产下载",
            "bluf": "<strong>核心工程直答：</strong>无需注册或留资即可直接下载<strong>玛泽路换热</strong>（MAZELU Heat Exchange）全部工程文件：R12 <code>.dxf</code>（<code>AC1009</code>）、闭合 2-流形 <code>.stl</code> 与参数化 <code>.scad</code>、公式自动校核 <code>.xlsx</code>、车间打印 A3/A4 <code>.pdf</code> 及 <code>.csv/.json</code> 数据集。全面兼容 <strong>AutoCAD / FreeCAD / SolidWorks</strong> 并支持上传 <strong>GrabCAD / TraceParts / 3D ContentCentral</strong>（车间编码 <code>CN2026350XWG1S6</code>）。",
            "sec1_h2": "CAD 图纸、自动校核表与打印版 PDF 资源索引",
            "sec1_p": "所有离线下载资产均与网站主库一致，严格剔除任何自编报价公式且核验通过：",
            "t1_h": ["资产类别", "格式与标准", "免登录直链", "CAD 与平台兼容性"],
            "sec2_h2": "CAD 互操作与模型库对接说明（CN2026350XWG1S6）",
            "sec2_p": "R12 DXF、闭合 STL 与 OpenSCAD 模型在主流工业 CAD 中的导入指引：",
            "t2_h": ["软件 / 格式", "执行标准", "验证导入流程"],
        },
    },
}

ALL_PAGE_META: Dict[str, Dict[str, Dict[str, Any]]] = {}
ALL_PAGE_META.update(PAGES_1_TO_4)
ALL_PAGE_META.update(PAGES_5_TO_8)
ALL_PAGE_META.update(PAGES_9_TO_12)


# ---------------------------------------------------------------------------
# 各页面 8 语种真实工程数据表（表 1 与表 2）
# ---------------------------------------------------------------------------
DOMAIN_ROWS: Dict[str, Dict[str, Dict[str, List[List[str]]]]] = {
    "flanges-5std-quick-reference.html": {
        "en": {"t1": [
            ["DN32–DN200", "GOST -5 mm OD Step", "DN100 GOST OD 215 vs EN 220 mm (PCD 180 mm)", "Caliper outer diameter; do not assume EN/HG 220 mm"],
            ["DN65", "4-Hole vs 8-Hole Split", "EN 1092-1 PN16 has 4-hole (legacy) & 8-hole (modern)", "Always count bolt holes before drilling"],
            ["DN80", "ANSI 4-Bolt vs Metric 8-Bolt", "ANSI 3\" 150# = 4 holes (PCD 152.4); EN/GOST/JIS = 8 holes", "Check hole count & 152.4 vs 160/150 mm PCD"],
            ["DN150", "1.3 mm PCD Binding Trap", "EN/HG/GOST/JIS PCD 240 vs ANSI PCD 241.3 mm", "Verify 240 vs 241.3 mm with vernier caliper"],
            ["DN250", "PN16 vs PN10 Confusion", "PN16 PCD 355 mm vs PN10 PCD 350 mm (12 bolts)", "Confirm 355 mm PCD & 26 mm hole size"],
            ["DN300", "JIS 16-Hole & PN10 vs PN16", "JIS 300A = 16 bolts (PCD 400); EN/GOST PN16 = 12 (PCD 410)", "Count 12 vs 16 holes and measure 400 vs 410 mm"],
        ]},
        "ru": {"t1": [
            ["DN32–DN200", "GOST меньше на 5 мм по OD", "DN100 GOST OD 215 против EN 220 мм (PCD 180 мм)", "Измерьте наружный диаметр OD, не путайте с EN"],
            ["DN65", "4 против 8 отверстий", "EN 1092-1 PN16 встречается с 4 и 8 отверстиями", "Обязательно пересчитайте число отверстий"],
            ["DN80", "ANSI 4 болта против 8", "ANSI 3\" 150# = 4 отв. (PCD 152.4); GOST/EN/JIS = 8 отв.", "Сверьте количество болтов и PCD (152.4 vs 160 мм)"],
            ["DN150", "Ловушка 1.3 мм на PCD", "GOST/EN/JIS PCD 240 против ANSI PCD 241.3 мм", "Проверьте 240 или 241.3 мм штангенциркулем"],
            ["DN250", "Путаница PN16 и PN10", "PN16 PCD 355 мм против PN10 PCD 350 мм (12 болтов)", "Убедитесь, что PCD именно 355 мм"],
            ["DN300", "JIS 16 болтов и PN10/PN16", "JIS 300A = 16 болтов (PCD 400); GOST/EN PN16 = 12 (410 мм)", "Посчитайте 12 или 16 отверстий и измерьте PCD"],
        ]},
        "es": {"t1": [
            ["DN32–DN200", "GOST -5 mm en OD", "DN100 GOST OD 215 vs EN 220 mm (PCD 180 mm)", "Medir OD con calibrador; no asumir EN 220 mm"],
            ["DN65", "4 vs 8 Taladros", "EN 1092-1 PN16 existe en 4 taladros (antiguo) y 8 (nuevo)", "Contar siempre los taladros existentes"],
            ["DN80", "ANSI 4 vs Métrico 8", "ANSI 3\" 150# = 4 pernos (PCD 152.4); EN/GOST/JIS = 8", "Verificar conteo y PCD 152.4 vs 160/150 mm"],
            ["DN150", "Atasco por 1.3 mm en PCD", "EN/GOST/JIS PCD 240 vs ANSI PCD 241.3 mm", "Medir 240 vs 241.3 mm con pie de rey"],
            ["DN250", "Confusión PN16 vs PN10", "PN16 PCD 355 mm vs PN10 PCD 350 mm (12 pernos)", "Confirmar PCD 355 mm y agujero 26 mm"],
            ["DN300", "JIS 16 Pernos y PN10/PN16", "JIS 300A = 16 pernos (PCD 400); EN/GOST PN16 = 12 (410)", "Contar 12 vs 16 y medir PCD 400 vs 410 mm"],
        ]},
        "de": {"t1": [
            ["DN32–DN200", "GOST -5 mm Außendurchmesser", "DN100 GOST AD 215 vs. EN 220 mm (PCD 180 mm)", "AD stets messen; nicht blind EN 220 mm annehmen"],
            ["DN65", "4-Loch vs. 8-Loch", "EN 1092-1 PN16 existiert 4-lochig (alt) & 8-lochig (neu)", "Bohrungszahl vor Ort immer auszählen"],
            ["DN80", "ANSI 4-Loch vs. 8-Loch", "ANSI 3\" 150# = 4 Löcher (PCD 152.4); EN/GOST/JIS = 8", "Lochzahl & Lochkreis 152.4 vs. 160/150 mm prüfen"],
            ["DN150", "1.3 mm Lochkreis-Falle", "EN/GOST/JIS PCD 240 vs. ANSI PCD 241.3 mm", "240 vs. 241.3 mm genau mit Messschieber prüfen"],
            ["DN250", "PN16 vs. PN10 Verwechslung", "PN16 PCD 355 mm vs. PN10 PCD 350 mm (12 Löcher)", "355 mm Lochkreis & 26 mm Loch bestätigen"],
            ["DN300", "JIS 16-Loch & PN10/PN16", "JIS 300A = 16 Löcher (PCD 400); EN/GOST PN16 = 12 (410)", "12 vs. 16 Löcher zählen & 400 vs. 410 mm messen"],
        ]},
        "fr": {"t1": [
            ["DN32–DN200", "Écart GOST -5 mm sur DE", "DN100 GOST DE 215 vs EN 220 mm (PCD 180 mm)", "Mesurer le DE au pied à coulisse sans supposer EN"],
            ["DN65", "4 Trous vs 8 Trous", "EN 1092-1 PN16 existe en 4 trous (ancien) et 8 (récent)", "Toujours compter les trous avant perçage"],
            ["DN80", "ANSI 4 Boulons vs 8", "ANSI 3\" 150# = 4 trous (PCD 152.4) ; EN/GOST/JIS = 8", "Contrôler nombre et PCD 152.4 vs 160/150 mm"],
            ["DN150", "Blocage 1.3 mm sur PCD", "EN/GOST/JIS PCD 240 vs ANSI PCD 241.3 mm", "Vérifier 240 vs 241.3 mm au pied à coulisse"],
            ["DN250", "Confusion PN16 vs PN10", "PN16 PCD 355 mm vs PN10 PCD 350 mm (12 trous)", "Valider PCD 355 mm et perçage 26 mm"],
            ["DN300", "JIS 16 Trous & PN10/PN16", "JIS 300A = 16 trous (PCD 400) ; EN/GOST PN16 = 12 (410)", "Compter 12 vs 16 trous et mesurer 400 vs 410 mm"],
        ]},
        "ja": {"t1": [
            ["DN32–DN200", "GOST 外径 -5 mm 差", "DN100 GOST 外径 215 vs EN 220 mm (PCD 180 mm)", "必ず外径を実測し EN 220 mm と混同しない"],
            ["DN65", "4穴 vs 8穴混在", "EN 1092-1 PN16 には旧4穴と新8穴の両仕様が存在", "製作前に必ず現物ボルト穴数を数える"],
            ["DN80", "ANSI 4穴 vs 他規格 8穴", "ANSI 3\" 150# = 4穴 (PCD 152.4); JIS/EN/GOST = 8穴", "穴数と PCD (152.4 vs 150/160 mm) を確認"],
            ["DN150", "PCD 1.3 mm 干渉トラップ", "JIS/EN/GOST PCD 240 vs ANSI PCD 241.3 mm", "ノギスで 240 mm か 241.3 mm か厳密測定"],
            ["DN250", "PN16 と PN10 の混同", "PN16 PCD 355 mm vs PN10 PCD 350 mm (12穴)", "355 mm PCD と穴径 26 mm を必ず確認"],
            ["DN300", "JIS 16穴 と PN10/PN16", "JIS 300A = 16穴 (PCD 400); EN/GOST PN16 = 12穴 (410)", "12穴か16穴か・PCD 400 vs 410 mm を確認"],
        ]},
        "vi": {"t1": [
            ["DN32–DN200", "GOST nhỏ hơn 5 mm OD", "DN100 GOST OD 215 vs EN 220 mm (PCD 180 mm)", "Đo OD bằng thước kẹp; không mặc định EN 220 mm"],
            ["DN65", "4 lỗ hay 8 lỗ", "EN 1092-1 PN16 có cả loại 4 lỗ cũ và 8 lỗ mới", "Luôn đếm chính xác số lỗ bulông hiện hữu"],
            ["DN80", "ANSI 4 lỗ vs Hệ mét 8 lỗ", "ANSI 3\" 150# = 4 lỗ (PCD 152.4); EN/GOST/JIS = 8 lỗ", "Kiểm tra số lỗ và PCD 152.4 vs 160/150 mm"],
            ["DN150", "Kẹt bulông do lệch 1.3 mm PCD", "EN/GOST/JIS PCD 240 vs ANSI PCD 241.3 mm", "Đo chính xác 240 hay 241.3 mm bằng thước kẹp"],
            ["DN250", "Nhầm PN16 với PN10", "PN16 PCD 355 mm vs PN10 PCD 350 mm (12 lỗ)", "Xác nhận đúng PCD 355 mm & lỗ 26 mm"],
            ["DN300", "JIS 16 lỗ & PN10/PN16", "JIS 300A = 16 lỗ (PCD 400); EN/GOST PN16 = 12 (410)", "Đếm 12 hay 16 lỗ và đo 400 hay 410 mm"],
        ]},
        "zh": {"t1": [
            ["DN32–DN200", "俄标外径小 5 mm 陷阱", "DN100 俄标 OD 215 vs 欧标 EN 220 mm（PCD 同为 180 mm）", "卡尺实测外径，切勿默认按 EN/国标 220 mm"],
            ["DN65", "4 孔与 8 孔新旧混用", "EN 1092-1 PN16 存在老款 4 孔与新款 8 孔两种版本", "下单前必须人工点数现役法兰螺栓孔数量"],
            ["DN80", "美标 4 孔 vs 欧俄日 8 孔", "ANSI 3\" 150# 为 4 孔 (PCD 152.4)；EN/GOST/JIS 为 8 孔", "核实 4 孔还是 8 孔及 152.4 vs 160/150 mm"],
            ["DN150", "1.3 mm 极近 PCD 卡死", "EN/国标/俄标/日标 PCD 240 vs 美标 ANSI 241.3 mm", "用游标卡尺精准区分 240 与 241.3 mm"],
            ["DN250", "PN16 与 PN10 混淆", "PN16 PCD 为 355 mm，PN10 为 350 mm（均为 12 孔）", "核准 PCD 为 355 mm 与 26 mm 孔径"],
            ["DN300", "日标 16 孔与 PN10/PN16", "JIS 300A 为 16 孔 (PCD 400)；EN/GOST PN16 为 12 孔 (410)", "核对 12 孔还是 16 孔及 400 vs 410 mm"],
        ]},
    },
    "no-drawing-moq1-replacement.html": {
        "en": {
            "t1": [
                ["Step 1", "Air-Entering Face & LH/RH Handing", "Stand facing air inlet; headers on left = LH, right = RH", "Measuring from air-leaving side mirrors the coil"],
                ["Step 2", "Casing Envelope A x B x C x D", "Finned height A, length B, casing depth C, flange height D", "Confusing finned face A x B with outer flange dimensions"],
                ["Step 3", "Header Centerlines H / I / J / K", "Measure strictly from fixed bottom corner datum O(0,0)", "Measuring from floating bolt rail shifts nozzles by 15-30 mm"],
                ["Step 4", "Tube OD, FPI & Flange PCD", "Measure OD (9.52/12.7/15.88 mm), count fins over 100 mm, caliper flange", "Guessing FPI or flange standard without caliper check"],
                ["Step 5", "3 Tape-Measure Photos & 2D Sign-Off", "Send face, header, and fin photos -> receive 2D approval drawing (MOQ 1)", "Skipping 2D drawing sign-off before shop cutting"],
            ],
            "t2": [
                ["Tube ODs", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "Match existing circuiting & pressure drop", "Caliper exposed U-bend or header stub"],
                ["Fin Density", "6–8 FPI (dryers) / 10–14 FPI (AHU chilled water)", "6–14 FPI (1.81–4.23 mm pitch)", "Count fins across 100 mm at 3 locations"],
                ["Split-Coil", "2-section or 3-section flanged modules", "Doorway <= 800–900 mm", "Specify bolted intermediate frames & external equalizer"],
                ["MOQ & Drawing", "MOQ 1 custom unit + 2D Approval Drawing", "1 working day target budgetary quote", "Pressure-hold logs / MTR / ISPM-15 on request"],
            ],
        },
        "ru": {
            "t1": [
                ["Шаг 1", "Лицо потока воздуха и LH / RH", "Встаньте лицом к входу воздуха: патрубки слева = LH, справа = RH", "Замер со стороны выхода воздуха дает зеркальную ошибку"],
                ["Шаг 2", "Габариты корпуса A x B x C x D", "Высота оребрения A, длина B, глубина рамы C, фланец рамы D", "Путаница между живым сечением A x B и внешним фланцем"],
                ["Шаг 3", "Координаты патрубков H / I / J / K", "Замер строго от фиксированного нижнего угла O(0,0)", "Отсчет от съемной планки смещает оси на 15–30 мм"],
                ["Шаг 4", "Диаметр труб, FPI и фланец", "Штангенциркулем: OD (9.52/12.7/15.88 мм), число ребер на 100 мм, PCD", "Заказ FPI или стандарта фланца «на глаз»"],
                ["Шаг 5", "3 фото с рулеткой и 2D-чертеж", "Фото фронта, коллектора и шага -> согласование 2D-чертежа (MOQ 1)", "Запуск в производство без подписи 2D-чертежа"],
            ],
            "t2": [
                ["Диаметр труб", "9.52 мм (3/8\") / 12.7 мм (1/2\") / 15.88 мм (5/8\")", "Сохранение гидравлики и числа ходов", "Измерьте отвод калача или патрубок"],
                ["Плотность ребер", "6–8 FPI (сушилки) / 10–14 FPI (охладители AHU)", "6–14 FPI (шаг 1.81–4.23 мм)", "Посчитайте число ребер на отрезке 100 мм"],
                ["Секционность", "2 или 3 стыкуемые секции на болтах", "Проем двери <= 800–900 мм", "Предусмотрите внешние перемычки и уплотнение"],
                ["MOQ и чертеж", "MOQ 1 шт. + 2D-чертеж на согласование", "Ориентир бюджетного ответа — 1 рабочий день", "Протокол опрессовки, MTR и ISPM-15 по запросу"],
            ],
        },
        "es": {
            "t1": [
                ["Paso 1", "Cara Entrada Aire y Mano LH / RH", "Frente a la entrada de aire: colectores a izquierda = LH, derecha = RH", "Mirar desde la salida de aire invierte la batería"],
                ["Paso 2", "Envolvente A x B x C x D", "Alto aleteado A, largo B, fondo marco C, pestaña marco D", "Confundir área aleteada A x B con brida exterior"],
                ["Paso 3", "Ejes de Colectores H / I / J / K", "Medir siempre desde esquina inferior fija O(0,0)", "Medir desde un perfil móvil desvía 15–30 mm"],
                ["Paso 4", "OD del Tubo, FPI y Brida", "Calibrar 9.52/12.7/15.88 mm, contar aletas en 100 mm y medir PCD", "Asumir FPI o norma de brida sin calibrador"],
                ["Paso 5", "3 Fotos con Metro y Plano 2D", "Enviar fotos de frente, colectores y aletas -> plano 2D (MOQ 1)", "Fabricar sin firmar el plano 2D de aprobación"],
            ],
            "t2": [
                ["Diámetro Tubo", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "Mantener circuitos y pérdida de carga", "Medir en codos U o cuellos de colector"],
                ["Densidad Aleta", "6–8 FPI (secaderos) / 10–14 FPI (agua fría UTA)", "6–14 FPI (paso 1.81–4.23 mm)", "Contar aletas en 100 mm en 3 zonas"],
                ["Módulos Divididos", "2 o 3 módulos abulonados en campo", "Puerta <= 800–900 mm", "Incluir marcos intermedios y colector externo"],
                ["MOQ y Plano", "MOQ 1 unidad + Plano 2D de Aprobación", "Meta de presupuesto en 1 día hábil", "Pruebas de presión, MTR e ISPM-15 bajo pedido"],
            ],
        },
        "de": {
            "t1": [
                ["Schritt 1", "Lufteintrittsseite & LH / RH", "Blick gegen Lufteintritt: Stutzen links = LH, rechts = RH", "Blick von der Austrittsseite spiegelt das Register"],
                ["Schritt 2", "Gehäusemaße A x B x C x D", "Lamellenhöhe A, Länge B, Bautiefe C, Flanschrahmen D", "Verwechslung von Lamellenblock A x B und Außenrahmen"],
                ["Schritt 3", "Stutzenachsen H / I / J / K", "Immer ab festem unterem Eckbezugspunkt O(0,0) messen", "Messen ab loser Leiste verschiebt Stutzen um 15–30 mm"],
                ["Schritt 4", "Rohr-AD, FPI & Flansch-PCD", "9.52/12.7/15.88 mm messen, Rippen auf 100 mm zählen, PCD prüfen", "FPI oder Flanschnorm ohne Messschieber schätzen"],
                ["Schritt 5", "3 Maßbandfotos & 2D-Freigabe", "Fotos von Front, Stutzen & Rippen -> 2D-Zeichnung (MOQ 1)", "Fertigungsstart ohne geprüfte 2D-Freigabezeichnung"],
            ],
            "t2": [
                ["Rohr-AD", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "Hydraulik & Druckverlust beibehalten", "Am Rohrbogen oder Sammelrohr messen"],
                ["Rippendichte", "6–8 FPI (Trockner) / 10–14 FPI (RLT-Kühlung)", "6–14 FPI (Teilung 1.81–4.23 mm)", "Rippenzahl auf 100 mm dreimal auszählen"],
                ["Geteilte Bauform", "2- oder 3-teilige verschraubte Module", "Türbreite <= 800–900 mm", "Zwischenrahmen & externes Sammelrohr vorsehen"],
                ["MOQ & Freigabe", "MOQ 1 Stück + 2D-Freigabezeichnung", "Richtangebot innerhalb 1 Werktag angestrebt", "Druckprotokoll, MTR & ISPM-15 auf Anfrage"],
            ],
        },
        "fr": {
            "t1": [
                ["Étape 1", "Face d'Entrée d'Air & Côté LH / RH", "Face à l'entrée d'air : raccords à gauche = LH, à droite = RH", "Observer côté sortie d'air inverse la batterie"],
                ["Étape 2", "Encombrement A x B x C x D", "Hauteur ailetée A, longueur B, profondeur C, cadre bride D", "Confondre surface ailetée A x B et cadre extérieur"],
                ["Étape 3", "Axes Collecteurs H / I / J / K", "Mesurer depuis le coin fixe inférieur O(0,0)", "Partir d'un profilé mobile décale les axes de 15–30 mm"],
                ["Étape 4", "Diamètre Tube, FPI & PCD Bride", "Mesurer 9.52/12.7/15.88 mm, compter ailettes/100 mm, mesurer PCD", "Estimer FPI ou norme bride sans pied à coulisse"],
                ["Étape 5", "3 Photos Mètre & Plan 2D", "Envoyer photos face, collecteurs, pas -> plan 2D (MOQ 1)", "Lancer la fabrication sans signer le plan 2D"],
            ],
            "t2": [
                ["Diamètre Tube", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "Respecter circuitage et perte de charge", "Mesurer sur coude U ou piquage"],
                ["Densité Ailettes", "6–8 FPI (séchoirs) / 10–14 FPI (eau glacée CTA)", "6–14 FPI (pas 1.81–4.23 mm)", "Compter les ailettes sur 100 mm en 3 points"],
                ["Fractionnement", "2 ou 3 sections boulonnées sur site", "Passage porte <= 800–900 mm", "Prévoir cadres intermédiaires et collecteur externe"],
                ["MOQ & Plan", "MOQ 1 unité + Plan 2D d'approbation", "Devis indicatif visé sous 1 jour ouvré", "Épreuve pression, MTR et ISPM-15 sur demande"],
            ],
        },
        "ja": {
            "t1": [
                ["Step 1", "空気入口面と LH/RH 勝手判定", "空気入口面に正対し、配管が左＝LH、右＝RH", "空気出口側から見ると左右が反転し取付不能"],
                ["Step 2", "ケーシング外寸 A x B x C x D", "フィン高 A、フィン長 B、奥行き C、フランジ枠高さ D", "フィン有効寸法と外枠フランジ外寸の混同"],
                ["Step 3", "ヘッダー芯寸法 H / I / J / K", "必ず固定下角の基準原点 O(0,0) から計測", "可動レール基準で測ると 15–30 mm 芯ズレ発生"],
                ["Step 4", "管外径・FPI・フランジ PCD", "9.52/12.7/15.88 mm・100 mm間枚数・PCDをノギス実測", "目測での FPI やフランジ規格の決め打ち"],
                ["Step 5", "スケール写真3枚と2D承認図", "正面・ヘッダー・フィン写真送付 -> 製作前2D図提出 (MOQ 1)", "2D承認図の未確認のまま製作着手すること"],
            ],
            "t2": [
                ["標準管径", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "既存パス数・圧力損失と一致させる", "Uベンド部または分岐管をノギス計測"],
                ["フィン密度", "6–8 FPI（乾燥機）/ 10–14 FPI（AHU冷水）", "6–14 FPI（ピッチ 1.81–4.23 mm）", "100 mm 区間のフィン枚数を3か所で数える"],
                ["分割搬入構造", "ボルト連結式 2〜3分割モジュール", "搬入扉幅 <= 800–900 mm", "中間フランジ枠と外部連絡ヘッダーを設定"],
                ["MOQ・図面", "MOQ 1台 + 製作前2D承認図を標準提出", "1営業日以内の概算見積回答を目標", "耐圧記録・MTR・ISPM-15梱包は要望対応"],
            ],
        },
        "vi": {
            "t1": [
                ["Bước 1", "Mặt Gió vào & Hướng LH / RH", "Đứng đối diện mặt gió vào: ống góp bên trái = LH, phải = RH", "Đứng phía gió ra sẽ làm ngược gương dàn coil"],
                ["Bước 2", "Khung Vỏ A x B x C x D", "Cao cánh A, dài cánh B, sâu khung C, mép bích khung D", "Nhầm lẫn giữa kích thước lõi cánh và phủ bì vỏ"],
                ["Bước 3", "Tọa độ Tâm Ống góp H / I / J / K", "Đo từ góc cố định dưới cùng O(0,0)", "Đo từ thanh gá di động làm lệch tâm 15–30 mm"],
                ["Bước 4", "Cỡ Ống, FPI & Mặt bích PCD", "Đo 9.52/12.7/15.88 mm, đếm số cánh trên 100 mm, đo PCD", "Ước lượng FPI hoặc chuẩn bích không dùng thước kẹp"],
                ["Bước 5", "3 Ảnh Thước kéo & Duyệt Bản vẽ 2D", "Gửi ảnh mặt trước, ống góp, cánh -> nhận bản vẽ 2D (MOQ 1)", "Gia công khi chưa ký duyệt bản vẽ 2D"],
            ],
            "t2": [
                ["Đường kính ống", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "Giữ đúng số mạch & tổn thất áp", "Đo tại co U hoặc đầu nối ống góp"],
                ["Mật độ cánh", "6–8 FPI (máy sấy) / 10–14 FPI (nước lạnh AHU)", "6–14 FPI (bước 1.81–4.23 mm)", "Đếm số cánh trên 100 mm tại 3 vị trí"],
                ["Chia module", "Ghép 2 hoặc 3 cụm bắt bu-lông", "Cửa phòng máy <= 800–900 mm", "Thêm khung trung gian & ống góp ngoài"],
                ["MOQ & Bản vẽ", "MOQ 1 bộ + Bản vẽ 2D phê duyệt mặc định", "Hướng tới báo giá sơ bộ trong 1 ngày làm việc", "Thử áp, MTR & kiện ISPM-15 theo yêu cầu"],
            ],
        },
        "zh": {
            "t1": [
                ["第 1 步", "面向迎风面判定左右手 LH/RH", "人面向空气进入面站立：接管在左手=LH，在右手=RH", "站在出风面看方向必然导致左右镜像装反"],
                ["第 2 步", "记录外框尺寸 A x B x C x D", "迎风翅片高 A、翅片长 B、框深 C、外翻边高度 D", "把翅片净尺寸与含翻边外框总尺寸混淆"],
                ["第 3 步", "角基准定位接管 H / I / J / K", "一律从固定下底角原点 O(0,0) 量取接管中心线", "从活动压条量取导致孔位偏移 15–30 mm"],
                ["第 4 步", "卡尺实测管径、FPI 与法兰", "实测 9.52/12.7/15.88 mm 管径、数 100 mm 翅片数、卡尺量 PCD", "未用卡尺复核仅凭目测估算 FPI 或法兰标准"],
                ["第 5 步", "拍 3 张带尺照片并签 2D 图", "发正面/接管/片距带尺照片 -> 确认 2D 图纸再投产 (MOQ 1)", "跳过 2D 确认图直接下料切割"],
            ],
            "t2": [
                ["标准管径", "9.52 mm (3/8\") / 12.7 mm (1/2\") / 15.88 mm (5/8\")", "复刻原有水路程数与压降", "卡尺量 U 型弯头或集管分支外径"],
                ["翅片密度", "6–8 FPI（烘干机）/ 10–14 FPI（表冷器）", "6–14 FPI（片距 1.81–4.23 mm）", "在 100 mm 长度内多点实数翅片数"],
                ["窄门洞分体", "2 段或 3 段带中框螺栓拼装模块", "机房门洞 <= 800–900 mm", "配套中间连接边框与外置汇流总管"],
                ["起订与图纸", "MOQ 1 台起定 + 投产前默认出 2D 确认图", "争取 1 个工作日内反馈预算参考", "保压日志/MTR/ISPM-15 木箱按需求提供"],
            ],
        },
    },
    "nd-steel-acid-dew-point-guide.html": {
        "en": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "Keep wall >140 °C; 20# CS safe only well above T_dp"],
                ["8%", "10 ppm", "135.1 °C", "Calibration point: specify 09CrCuSb ND steel cold-end (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "09CrCuSb (HF welded) mandatory for cold-end wall < 150 °C"],
                ["12%", "35 ppm", "149.7 °C", "09CrCuSb replaceable modular cassette (< 0.1 MPa air preheater)"],
            ],
            "t2": [
                ["09CrCuSb (ND Steel)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C context)", "Designed specifically for sulfuric-acid dew-point condensation", "Atmospheric (< 0.1 MPa) preheaters only; no TSG 11-2020 boiler parts"],
                ["316L Stainless", "ASTM A240 / A312 / GB/T 24511", "Resistant to weak acid mist, but suffers pitting in hot conc. H2SO4", "Best for coastal salt fog & washdown; watch >60 °C chloride SCC"],
                ["304 Stainless", "ASTM A240 / A312", "Moderate corrosion allowance above dew point", "Avoid high-chloride coastal spray and sulfuric condensation"],
                ["20# Carbon Steel", "GB/T 8163 / GB 3087 (seamless tube ref.)", "Severe rapid corrosion below sulfuric-acid dew point", "Use only on dry hot end (> 165 °C wall) or clean steam/oil"],
            ],
        },
        "ru": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "Держать стенку >140 °C; сталь 20# только выше T_dp"],
                ["8%", "10 ppm", "135.1 °C", "Калибровочная точка: сталь 09CrCuSb на холодный конец (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "Обязательно 09CrCuSb (ВЧ-оребрение) при стенке < 150 °C"],
                ["12%", "35 ppm", "149.7 °C", "Сменные кассеты 09CrCuSb для атмосферных подогревателей (< 0.1 MPa)"],
            ],
            "t2": [
                ["09CrCuSb (ND Steel)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "Специальная сталь для зоны конденсации серной кислоты", "Только атмосферные (< 0.1 MPa) воздухоподогреватели; без котлов TSG 11"],
                ["Нержавейка 316L", "ASTM A240 / A312", "Уязвима к горячей концентрированной H2SO4 при выпадении росы", "Оптимальна для солевого тумана; избегать >60 °C Cl- SCC"],
                ["Нержавейка 304", "ASTM A240 / A312", "Ограниченная стойкость при отсутствии кислотного конденсата", "Не применять в хлоридной среде и при кислотной росе"],
                ["Сталь 20#", "GB/T 8163 / GB 3087", "Ускоренное сквозное разъедание ниже T_dp", "Только для горячей ступени (>165 °C) или сухого пара/масла"],
            ],
        },
        "es": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "Mantener pared >140 °C; acero 20# solo muy por encima de T_dp"],
                ["8%", "10 ppm", "135.1 °C", "Punto de calibración: acero ND 09CrCuSb en zona fría (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "09CrCuSb soldado HF obligatorio con pared fría < 150 °C"],
                ["12%", "35 ppm", "149.7 °C", "Módulos reemplazables en 09CrCuSb (< 0.1 MPa atmosférico)"],
            ],
            "t2": [
                ["09CrCuSb (Acero ND)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "Formulado específicamente para condensación de ácido sulfúrico", "Solo precalentadores < 0.1 MPa; sin piezas de caldera TSG 11"],
                ["Inoxidable 316L", "ASTM A240 / A312", "Resiste neblina débil pero sufre picaduras en H2SO4 concentrado", "Ideal en costa salina; vigilar SCC >60 °C con cloruros"],
                ["Inoxidable 304", "ASTM A240 / A312", "Uso moderado por encima del punto de rocío ácido", "Evitar cloruros marinos y condensación ácida"],
                ["Acero al Carbono 20#", "GB/T 8163 / GB 3087", "Corrosión severa rápida bajo T_dp sulfúrico", "Solo extremo caliente seco (>165 °C) o vapor limpio"],
            ],
        },
        "de": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "Wand >140 °C halten; 20# Stahl nur deutlich über T_dp"],
                ["8%", "10 ppm", "135.1 °C", "Kalibrierpunkt: 09CrCuSb ND-Stahl am Kaltende (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "HF-geschweißter 09CrCuSb zwingend bei Wandtemp. < 150 °C"],
                ["12%", "35 ppm", "149.7 °C", "Austauschbare 09CrCuSb-Kassetten (< 0.1 MPa Vorwärmer)"],
            ],
            "t2": [
                ["09CrCuSb (ND-Stahl)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "Speziell für Schwefelsäuretaupunkt-Kondensation entwickelt", "Nur atmosphärisch (< 0.1 MPa); keine TSG-11 Kesselteile"],
                ["Edelstahl 316L", "ASTM A240 / A312", "Beständig bei leichtem Nebel, jedoch Lochfraß bei heißer H2SO4", "Optimal für Küstensalz; Cl- SCC >60 °C beachten"],
                ["Edelstahl 304", "ASTM A240 / A312", "Nur oberhalb des Säuretaupunkts einsetzbar", "Keine Chloride & keine Schwefelsäure-Kondensation"],
                ["Kohlenstoffstahl 20#", "GB/T 8163 / GB 3087", "Sehr schneller Abtrag unterhalb T_dp", "Nur am trockenen Heißende (>165 °C) oder Dampf/Thermoöl"],
            ],
        },
        "fr": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "Maintenir paroi >140 °C ; acier 20# uniquement très au-dessus de T_dp"],
                ["8%", "10 ppm", "135.1 °C", "Point d'étalonnage : acier ND 09CrCuSb côté froid (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "09CrCuSb soudé HF requis sous 150 °C de paroi froide"],
                ["12%", "35 ppm", "149.7 °C", "Cassettes remplaçables en 09CrCuSb (< 0.1 MPa atmosphérique)"],
            ],
            "t2": [
                ["09CrCuSb (Acier ND)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "Conçu spécifiquement pour la condensation d'acide sulfurique", "Préchauffeurs < 0.1 MPa uniquement ; hors composants TSG 11"],
                ["Inox 316L", "ASTM A240 / A312", "Piqûres en H2SO4 chaud concentré sous le point de rosée", "Idéal en air marin ; surveiller SCC >60 °C sous chlorures"],
                ["Inox 304", "ASTM A240 / A312", "Tenue modérée uniquement au-dessus du point de rosée", "À proscrire sous brouillard salin et condensation acide"],
                ["Acier Carbone 20#", "GB/T 8163 / GB 3087", "Corrosion perforante rapide sous T_dp", "Réservé au côté chaud sec (>165 °C) ou vapeur propre"],
            ],
        },
        "ja": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "管壁 >140 °C を維持；20# 鋼は T_dp 十分高温域のみ"],
                ["8%", "10 ppm", "135.1 °C", "基準校定点：低温端に 09CrCuSb ND鋼を選定 (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "低温端壁温 < 150 °C では 09CrCuSb 高周波溶接が必須"],
                ["12%", "35 ppm", "149.7 °C", "交換用 09CrCuSb モジュールカセット (< 0.1 MPa 大気圧用)"],
            ],
            "t2": [
                ["09CrCuSb (ND鋼)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "硫酸露点結露腐食の抑制を目的に設計された低合金鋼", "大気圧(< 0.1 MPa)予熱器限定（TSG 11-2020 対象外）"],
                ["SUS316L", "ASTM A240 / A312", "濃硫酸の低温結露域では孔食が進行しやすい", "沿岸塩害向け；60 °C超の高塩化物SCCに注意"],
                ["SUS304", "ASTM A240 / A312", "露点以上の乾き排ガス域での限定使用", "高塩化物環境・硫酸結露域では使用不可"],
                ["20# 炭素鋼", "GB/T 8163 / GB 3087", "T_dp 以下で急激な酸腐食穿孔を起こす", "高温側(>165 °C)または乾き蒸気・熱媒油向け"],
            ],
        },
        "vi": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "Giữ nhiệt vách >140 °C; thép 20# chỉ dùng trên xa T_dp"],
                ["8%", "10 ppm", "135.1 °C", "Điểm hiệu chuẩn: chọn thép ND 09CrCuSb vùng lạnh (< 0.1 MPa)"],
                ["10%", "20 ppm", "143.0 °C", "Bắt buộc 09CrCuSb hàn cao tần khi vách lạnh < 150 °C"],
                ["12%", "35 ppm", "149.7 °C", "Cụm mô-đun thay thế 09CrCuSb (< 0.1 MPa khí quyển)"],
            ],
            "t2": [
                ["09CrCuSb (Thép ND)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "Thiết kế chuyên biệt chống ăn mòn điểm sương axit sunfuric", "Chỉ dùng cho bộ sấy khí < 0.1 MPa; không làm bộ phận chịu áp TSG 11"],
                ["Inox 316L", "ASTM A240 / A312", "Dễ bị ăn mòn lỗ trong H2SO4 đặc nóng tại vùng sương axit", "Tối ưu cho sương muối biển; lưu ý SCC clo >60 °C"],
                ["Inox 304", "ASTM A240 / A312", "Chỉ chịu ăn mòn nhẹ khi nhiệt độ cao hơn điểm sương", "Tránh môi trường muối biển & ngưng tụ axit sunfuric"],
                ["Thép Carbon 20#", "GB/T 8163 / GB 3087", "Ăn mòn thủng ống rất nhanh dưới T_dp", "Chỉ dùng ở vùng nóng khô (>165 °C) hoặc hơi/dầu tải nhiệt"],
            ],
        },
        "zh": {
            "t1": [
                ["6%", "5 ppm", "126.9 °C", "壁温保持 >140 °C；20# 碳钢仅限远高于露点区"],
                ["8%", "10 ppm", "135.1 °C", "基准校核点：冷端选用 09CrCuSb ND 钢模块（< 0.1 MPa）"],
                ["10%", "20 ppm", "143.0 °C", "冷端管壁 < 150 °C 必选高频焊 09CrCuSb ND 钢"],
                ["12%", "35 ppm", "149.7 °C", "采用可抽换 09CrCuSb ND 钢低温段模块（常压 < 0.1 MPa）"],
            ],
            "t2": [
                ["09CrCuSb (ND 钢)", "GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 (50% H2SO4 at 70°C)", "专为耐硫酸露点低温凝结腐蚀设计的铬铜锑低合金钢", "仅限 < 0.1 MPa 常压烟气空气预热器；严禁涉 TSG 11 锅炉受压元件"],
                ["316L 不锈钢", "ASTM A240 / A312 / GB/T 24511", "抗弱酸雾尚可，但在浓缩热硫酸露点下易产生局部点蚀", "适合沿海盐雾空调与冲洗，注意 >60 °C 高氯 SCC 风险"],
                ["304 不锈钢", "ASTM A240 / A312", "仅适用于高于酸露点的干燥轻腐蚀烟气", "严禁用于高氯盐雾或硫酸露点凝结区"],
                ["20# 碳钢", "GB/T 8163 / GB 3087（无缝管参考）", "低于硫酸露点温度后发生剧烈均匀腐蚀与穿孔", "仅用于高温段干态烟气（壁温 >165 °C）或干蒸汽/导热油"],
            ],
        },
    },
    "ahu-chilled-water-coil-guide.html": {
        "en": {
            "t1": [
                ["Inland Commercial AHU", "9.52 or 12.7 mm Cu (TP2)", "10–12 FPI Plate Collar (Al)", "Face <= 2.5 m/s; 4–8 rows; G4/F7 upstream filter"],
                ["Hospital / Pharma Cleanroom", "9.52 mm Cu (TP2) or 304", "12–14 FPI Plate Collar", "Face <= 2.2 m/s; zero condensate carryover; drain pan slope"],
                ["Coastal Hotel / Marine AHU", "12.7 or 15.88 mm 316L", "8–10 FPI Plate Collar / Extruded", "+15–25% surface area vs Cu/Al; full 316L casing"],
                ["Tight Plant Room Retrofit", "9.52 / 12.7 mm Cu or 316L", "10–12 FPI Split-Coil", "2–3 bolted sub-sections fitting 800 mm doorway"],
            ],
            "t2": [
                ["Cu Tube + Al Fin", "Highest (~380 / 210 W/m·K)", "Low in salt mist (galvanic Al-Cu attack)", "Baseline compact envelope; indoor filtered air only"],
                ["Cu Tube + Cu Fin", "Highest (all-copper)", "Good in humid/mild coastal; avoid ammonia", "Same dimensions as Cu/Al; heavier dry mass"],
                ["316L Tube + 316L Fin", "Lower (~15 W/m·K)", "Excellent in salt fog & caustic washdown", "Add +15–25% area (extra rows) + 316L frame"],
            ],
        },
        "ru": {
            "t1": [
                ["Офисные и ТЦ AHU", "9.52 / 12.7 мм Медь (TP2)", "10–12 FPI Пластинчатое (Al)", "Скорость <= 2.5 м/с; 4–8 рядов; фильтр G4/F7"],
                ["Больницы и фарма", "9.52 мм Медь или 304", "12–14 FPI Пластинчатое", "Скорость <= 2.2 м/с; без уноса капель"],
                ["Морской / прибрежный AHU", "12.7 / 15.88 мм 316L", "8–10 FPI Пластинчатое / Накат", "+15–25% площади относительно Cu/Al; рама 316L"],
                ["Стесненная венткамера", "9.52 / 12.7 мм Cu или 316L", "10–12 FPI Секционный", "2–3 модуля под дверной проем 800 мм"],
            ],
            "t2": [
                ["Медь + Алюминий", "Максимальная (~380 / 210 Вт/м·К)", "Низкая в солевом тумане (гальванопара)", "Только для чистых помещений с фильтрацией"],
                ["Медь + Медь", "Высокая (цельномедная)", "Стойкая во влажном климате без аммиака", "Сохраняет габариты Cu/Al, выше масса"],
                ["316L + 316L", "Ниже (~15 Вт/м·К)", "Отличная в морском тумане и при мойке", "Запас площади +15–25% и корпус из 316L"],
            ],
        },
        "es": {
            "t1": [
                ["UTA Comercial Interior", "9.52 / 12.7 mm Cobre (TP2)", "10–12 FPI Collar (Al)", "Vel. <= 2.5 m/s; 4–8 filas; filtro G4/F7"],
                ["Hospital / Sala Limpia", "9.52 mm Cobre o 304", "12–14 FPI Collar", "Vel. <= 2.2 m/s; cero arrastre de agua"],
                ["Hotel Costero / Marino", "12.7 / 15.88 mm 316L", "8–10 FPI Collar / Extruida", "+15–25% área vs Cu/Al; marco total en 316L"],
                ["Sala Técnica Estrecha", "9.52 / 12.7 mm Cu o 316L", "10–12 FPI Dividida", "2–3 módulos abulonados para puerta 800 mm"],
            ],
            "t2": [
                ["Tubo Cu + Aleta Al", "Máxima (~380 / 210 W/m·K)", "Baja en niebla salina (par galvánico)", "Estándar compacto para aire interior filtrado"],
                ["Tubo Cu + Aleta Cu", "Máxima (100% cobre)", "Buena en humedad costera; evitar amoníaco", "Mismas cotas que Cu/Al, mayor peso seco"],
                ["Tubo 316L + Aleta 316L", "Menor (~15 W/m·K)", "Excelente frente a salinidad y lavado químico", "Sumar +15–25% superficie + chasis 316L"],
            ],
        },
        "de": {
            "t1": [
                ["Büro- & Gebäude-RLT", "9.52 / 12.7 mm Kupfer (TP2)", "10–12 FPI Kragenlamelle (Al)", "Luft <= 2.5 m/s; 4–8 Reihen; G4/F7 Filter"],
                ["Klinik / Reinraum", "9.52 mm Kupfer oder 304", "12–14 FPI Kragenlamelle", "Luft <= 2.2 m/s; tropfenfreier Ablauf"],
                ["Küstenhotel / Marine-RLT", "12.7 / 15.88 mm 316L", "8–10 FPI Kragen / Extrudiert", "+15–25% Fläche ggü. Cu/Al; Rahmen aus 316L"],
                ["Enge Technikzentrale", "9.52 / 12.7 mm Cu oder 316L", "10–12 FPI Geteilt", "2–3 Module passend für 800 mm Türbreite"],
            ],
            "t2": [
                ["Cu-Rohr + Al-Lamelle", "Höchste (~380 / 210 W/m·K)", "Gering bei Salznebel (Kontaktkorrosion)", "Kompaktlösung für gefilterte Innenluft"],
                ["Cu-Rohr + Cu-Lamelle", "Sehr hoch (Vollkupfer)", "Gut bei Küstenfeuchte; ohne Ammoniak", "Gleiche Einbaumaße wie Cu/Al, höheres Gewicht"],
                ["316L-Rohr + 316L-Lamelle", "Geringer (~15 W/m·K)", "Hervorragend gegen Salz & Nassreinigung", "+15–25% Mehrfläche + 316L-Gehäuse"],
            ],
        },
        "fr": {
            "t1": [
                ["CTA Tertiaire Intérieure", "9.52 / 12.7 mm Cuivre (TP2)", "10–12 FPI Collerette (Al)", "Vitesse <= 2.5 m/s ; 4–8 nappes ; filtre G4/F7"],
                ["Hôpital / Salle Blanche", "9.52 mm Cuivre ou 304", "12–14 FPI Collerette", "Vitesse <= 2.2 m/s ; sans entraînement d'eau"],
                ["Hôtel Côtier / Marine", "12.7 / 15.88 mm 316L", "8–10 FPI Collerette / Extrudée", "+15–25% surface vs Cu/Al ; châssis 316L"],
                ["Local Technique Étroit", "9.52 / 12.7 mm Cu ou 316L", "10–12 FPI Fractionnée", "2–3 modules boulonnés pour porte 800 mm"],
            ],
            "t2": [
                ["Tube Cu + Ailette Al", "Maximale (~380 / 210 W/m·K)", "Faible en brouillard salin (galvanique)", "Solution compacte pour air intérieur filtré"],
                ["Tube Cu + Ailette Cu", "Maximale (tout cuivre)", "Bonne en air humide ; éviter l'ammoniac", "Encombrement identique au Cu/Al, masse accrue"],
                ["Tube 316L + Ailette 316L", "Plus faible (~15 W/m·K)", "Excellente sous embruns et lavage lessiviel", "Ajouter +15–25% de surface + cadre 316L"],
            ],
        },
        "ja": {
            "t1": [
                ["一般ビル・工場 AHU", "9.52 / 12.7 mm 銅 (TP2)", "10–12 FPI プレートカラー (Al)", "前面風速 <= 2.5 m/s・4〜8列・G4/F7フィルタ"],
                ["病院・製薬クリーンルーム", "9.52 mm 銅 または 304", "12–14 FPI プレートカラー", "前面風速 <= 2.2 m/s・ドレン飛散防止"],
                ["沿岸ホテル・船舶 AHU", "12.7 / 15.88 mm 316L", "8–10 FPI カラー / 押出", "Cu/Al 比 +15–25% 伝熱面積・全 316L 枠"],
                ["狭小機械室リトロフィット", "9.52 / 12.7 mm 銅・316L", "10–12 FPI 分割式", "800 mm 扉を通る 2〜3 分割連結モジュール"],
            ],
            "t2": [
                ["銅管 + アルミフィン", "最高 (~380 / 210 W/m·K)", "塩害環境で異種金属腐食リスク", "ろ過された一般屋内空調の標準仕様"],
                ["銅管 + 銅フィン", "最高（オール銅）", "多湿沿岸で良好（アンモニア環境不可）", "Cu/Al と同寸互換・乾燥重量は増加"],
                ["316L管 + 316Lフィン", "低い (~15 W/m·K)", "塩害・薬品洗浄に対して極めて高い耐食性", "伝熱面積 +15–25% 増設＋316L 外枠併用"],
            ],
        },
        "vi": {
            "t1": [
                ["AHU Tòa nhà Nội địa", "9.52 / 12.7 mm Đồng (TP2)", "10–12 FPI Cánh tấm (Al)", "Vận tốc <= 2.5 m/s; 4–8 hàng; lọc G4/F7"],
                ["Bệnh viện / Phòng sạch", "9.52 mm Đồng hoặc 304", "12–14 FPI Cánh tấm", "Vận tốc <= 2.2 m/s; không cuốn giọt nước"],
                ["Khách sạn Biển / Hàng hải", "12.7 / 15.88 mm 316L", "8–10 FPI Cánh tấm / Đùn", "Tăng +15–25% diện tích vs Cu/Al; khung 316L"],
                ["Phòng máy Cửa hẹp", "9.52 / 12.7 mm Cu / 316L", "10–12 FPI Chia cụm", "2–3 cụm bắt bu-lông lọt cửa 800 mm"],
            ],
            "t2": [
                ["Ống Đồng + Cánh Nhôm", "Cao nhất (~380 / 210 W/m·K)", "Kém trong hơi muối (ăn mòn điện hóa)", "Chuẩn gọn nhẹ cho không khí lọc sạch trong nhà"],
                ["Ống Đồng + Cánh Đồng", "Cao nhất (100% đồng)", "Tốt ở vùng ẩm ven biển; tránh amoniac", "Cùng kích thước với Cu/Al, khối lượng nặng hơn"],
                ["Ống 316L + Cánh 316L", "Thấp hơn (~15 W/m·K)", "Xuất sắc chống sương muối & rửa hóa chất", "Cộng thêm +15–25% diện tích + khung vỏ 316L"],
            ],
        },
        "zh": {
            "t1": [
                ["内陆商用/工业 AHU", "9.52 或 12.7 mm 紫铜 (TP2)", "10–12 FPI 铝翻边套片", "迎面风速 <= 2.5 m/s；4–8 排；前端配 G4/F7 过滤"],
                ["医院 / 制药洁净室", "9.52 mm 紫铜或 304", "12–14 FPI 翻边套片", "风速 <= 2.2 m/s；严防冷凝水飞溅"],
                ["沿海酒店 / 海洋平台 AHU", "12.7 或 15.88 mm 316L", "8–10 FPI 套片或双金属轧制", "比 Cu/Al 增加 +15%–25% 面积；配全 316L 框架"],
                ["窄门洞老旧机房改造", "9.52 / 12.7 mm 铜或 316L", "10–12 FPI 分体拼装", "拆为 2–3 段螺栓拼接以通过 800 mm 机房门"],
            ],
            "t2": [
                ["紫铜管 + 铝翅片", "导热最高 (~380 / 210 W/m·K)", "盐雾下易发生铝/铜电化学点蚀", "常规室内过滤洁净空调箱经济标准配置"],
                ["紫铜管 + 紫铜翅片", "导热极高（全铜）", "耐潮湿盐雾较好（避开含氨气体）", "外形尺寸完全平替铜铝，裸芯干重更高"],
                ["316L 管 + 316L 翅片", "导热较低 (~15 W/m·K)", "极耐沿海氯离子盐雾与高压化学清洗", "必须增加 +15%–25% 换热面积并配 316L 外框"],
            ],
        },
    },
    "industrial-dryer-steam-coil-guide.html": {
        "en": {
            "t1": [
                ["Commercial Laundry Dryer", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# or 304 (L-Wound)", "Compressed-air blowback access; lint-free spacing"],
                ["Textile Stenter / Hot-Air", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# / 304 (Extruded/G)", "Resists cyclic thermal shock & oil-mist carryover"],
                ["Timber / Grain / Seed Kiln", "6–8 FPI (3.18–4.23 mm)", "19.05 / 25 mm 20# or 304 (Wound/Extruded)", "Wide fin gap handles sawdust & husk dust"],
                ["Food / Washdown Dryer", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 304 or 316L (Extruded)", "Pressure-wash tolerant; stainless casing"],
            ],
            "t2": [
                ["Drain Slope", "Pitch bottom tubes/headers >= 1:50 toward condensate outlet", "Condensate pooling & CO2 grooving", "Confirm drain nozzle at lowest header point"],
                ["Vacuum Breaker", "Install check-type vacuum breaker at steam inlet header", "Negative-pressure condensate hold-up & freeze burst", "Show 1/2\"–3/4\" breaker port on 2D drawing"],
                ["Steam Trap Sizing", "Size float/thermostatic trap at >= 2x peak condensate load", "Waterhammer hammer blow during cold start", "Separate trap per individual coil bank"],
                ["Thermal Expansion", "Use floating tube-sheet or single-pass U-bend expansion", "Header-to-tube weld cracking", "Verify slotted casing mounts on 2D drawing"],
                ["Pressure Boundary", "Confirm operating pressure (< 0.1 MPa / PED Art. 4(3) SEP)", "Regulatory scope mismatch", "Documented clearly on 2D Approval Drawing"],
            ],
        },
        "ru": {
            "t1": [
                ["Прачечная сушилка", "6–8 FPI (3.18–4.23 мм)", "15.88 / 19.05 мм сталь 20# / 304 (навив)", "Доступ под продувку; шаг против ворса"],
                ["Текстильная сушилка", "6–8 FPI (3.18–4.23 мм)", "15.88 / 19.05 мм 20# / 304 (накат / G)", "Стойкость к термоциклам и парам масла"],
                ["Сушка леса и зерна", "6–8 FPI (3.18–4.23 мм)", "19.05 / 25 мм сталь 20# / 304", "Широкий зазор под опилки и шелуху"],
                ["Пищевая мойка / сушка", "6–8 FPI (3.18–4.23 мм)", "15.88 / 19.05 мм 304 / 316L (накат)", "Допускает мойку водой под давлением"],
            ],
            "t2": [
                ["Уклон дренажа", "Уклон труб и нижнего коллектора >= 1:50 к выходу", "Застой конденсата и коррозия CO2", "Нижний патрубок в самой низкой точке"],
                ["Вакуум-прерыватель", "Обратный клапан разрыва вакуума на входе пара", "Удержание конденсата и разморозка", "Показать штуцер 1/2\"–3/4\" на 2D-чертеже"],
                ["Конденсатоотводчик", "Поплавковый конденсатоотводчик с запасом >= 2x", "Гидроудар при холодном пуске", "Отдельный отводчик на каждую секцию"],
                ["Термокомпенсация", "Плавающая трубная решетка или U-образные отводы", "Трещины сварного шва трубной доски", "Указать овальные пазы крепления на 2D"],
                ["Граница давления", "Уточнение давления (< 0.1 MPa / PED Art. 4(3) SEP)", "Несоответствие нормативной области", "Фиксируется на 2D-чертеже согласования"],
            ],
        },
        "es": {
            "t1": [
                ["Secadero de Lavandería", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# o 304 (Enrollada)", "Soplado fácil y paso libre anti-pelusa"],
                ["Rama Textil / Termofijado", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# / 304 (Extruida/G)", "Resiste choque térmico y neblina de aceite"],
                ["Secadero Madera / Grano", "6–8 FPI (3.18–4.23 mm)", "19.05 / 25 mm 20# o 304", "Paso ancho tolerante a serrín y cáscara"],
                ["Secadero Alimentario", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 304 o 316L (Extruida)", "Apto para lavado a presión; marco inox"],
            ],
            "t2": [
                ["Pendiente de Drenaje", "Inclinar tubos/colector >= 1:50 hacia salida condensado", "Estancamiento y ranurado por CO2", "Boquilla inferior en cota mínima del colector"],
                ["Rompevacío", "Instalar rompevacío en colector de entrada de vapor", "Retención por vacío y rotura por helada", "Incluir toma 1/2\"–3/4\" en el plano 2D"],
                ["Purgador de Vapor", "Dimensionar purgador flotador >= 2x carga pico", "Golpe de ariete en arranque en frío", "Un purgador dedicado por cada batería"],
                ["Dilatación Térmica", "Placa tubular flotante o tubos en U", "Fisura en soldadura tubo-placa", "Confirmar anclajes deslizantes en plano 2D"],
                ["Límite de Presión", "Confirmar alcance (< 0.1 MPa / PED Art. 4(3) SEP)", "Desviación de alcance normativo", "Registrado en el plano 2D de aprobación"],
            ],
        },
        "de": {
            "t1": [
                ["Wäschereitrockner", "6–8 FPI (3,18–4,23)", "15,88 / 19,05; 20# oder 304 (gewickelt)", "Druckluftreinigung; flusenfreier Spalt"],
                ["Textilspannrahmen", "6–8 FPI (3,18–4,23)", "15,88 / 19,05; 20# / 304 (extrudiert/G)", "Beständig gegen Temperaturwechsel & Ölnebel"],
                ["Holz- / Getreidetrockner", "6–8 FPI (3,18–4,23)", "19,05 / 25; 20# oder 304", "Großer Rippenabstand für Späne & Staub"],
                ["Lebensmitteltrockner", "6–8 FPI (3,18–4,23)", "15,88 / 19,05; 304 / 316L (extrudiert)", "Nassreinigungsfest mit Edelstahlrahmen"],
            ],
            "t2": [
                ["Ablaufgefälle", "Rohre/Sammler >= 1:50 zum Kondensataustritt neigen", "Kondensatstau & CO2-Korrosion", "Austrittsstutzen am tiefsten Punkt setzen"],
                ["Vakuumbrecher", "Vakuumbrecher am Dampfeintrittssammler vorsehen", "Rückstau bei Abkühlung & Frostschaden", "1/2\"–3/4\" Anschluss in 2D-Zeichnung zeigen"],
                ["Kondensatableiter", "Schwimmerableiter mit >= 2x Spitzenlast auslegen", "Wasserschlag beim Kaltstart", "Separater Ableiter je Einzelregister"],
                ["Wärmedehnung", "Schwimmender Rohrboden oder U-Rohr-Ausführung", "Risse an der Rohr-Boden-Schweißung", "Langlöcher am Gehäuse in 2D prüfen"],
                ["Druckbereich", "Einsatzgrenze bestätigen (< 0.1 MPa / PED Art. 4(3) SEP)", "Unklare Regelwerksabgrenzung", "Eindeutig auf 2D-Freigabezeichnung vermerkt"],
            ],
        },
        "fr": {
            "t1": [
                ["Séchoir Blanchisserie", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# ou 304 (Enroulée)", "Soufflage aisé ; pas large anti-peluche"],
                ["Rame Textile", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# / 304 (Extrudée/G)", "Résiste aux chocs thermiques et brouillards d'huile"],
                ["Séchoir Bois / Grains", "6–8 FPI (3.18–4.23 mm)", "19.05 / 25 mm 20# ou 304", "Pas ouvert adapté aux sciures et poussières"],
                ["Séchoir Agroalimentaire", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 304 ou 316L (Extrudée)", "Tolère le lavage haute pression ; cadre inox"],
            ],
            "t2": [
                ["Pente d'Écoulement", "Pente tubes/collecteur >= 1:50 vers purge condensat", "Rétention d'eau & corrosion CO2", "Piquage de purge au point le plus bas"],
                ["Casse-Vide", "Casse-vide sur collecteur d'admission vapeur", "Mise sous vide et éclatement par gel", "Piquage 1/2\"–3/4\" porté sur le plan 2D"],
                ["Purgeur Vapeur", "Purgeur à flotteur dimensionné à >= 2x débit pointe", "Coup de bélier au démarrage à froid", "Un purgeur dédié par batterie"],
                ["Dilatation Thermique", "Plaque flottante ou tubes en U libres", "Fissuration soudure tube/plaque", "Lumières oblongues validées sur plan 2D"],
                ["Périmètre Pression", "Confirmer la limite (< 0.1 MPa / PED Art. 4(3) SEP)", "Écart de périmètre réglementaire", "Mentionné sur le plan 2D d'approbation"],
            ],
        },
        "ja": {
            "t1": [
                ["商業ランドリー乾燥機", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# / 304 (巻付)", "エアブロー清掃が容易・綿埃詰まり防止"],
                ["繊維テンター・熱風乾燥", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# / 304 (押出/G)", "熱衝撃・油煙ミスト付着に強い"],
                ["木材・穀物・飼料乾燥", "6–8 FPI (3.18–4.23 mm)", "19.05 / 25 mm 20# / 304", "木屑や籾殻粉塵を通過させる広ピッチ"],
                ["食品洗浄乾燥ライン", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 304 / 316L (押出)", "高圧水洗浄対応・ステンレス外枠"],
            ],
            "t2": [
                ["ドレン勾配", "管・下部ヘッダーをドレン出口へ >= 1:50 傾斜", "ドレン滞留とCO2溝状腐食", "最下点にドレンノズルを配置"],
                ["真空破壊弁", "蒸気入口ヘッダーに真空破壊弁を設置", "停止時負圧吸引による凍結破損", "2D承認図に 1/2\"–3/4\" 座を明記"],
                ["スチームトラップ", "最大負荷の >= 2倍容量のフロート式を選定", "立上げ時のウォーターハンマー", "各コイル単位で個別トラップ設置"],
                ["熱膨張逃げ", "フローティング管板またはUベンド構造", "管板溶接部の熱疲労割れ", "2D図で長穴マウントを確認"],
                ["圧力範囲境界", "運用圧力を確認 (< 0.1 MPa / PED Art. 4(3) SEP)", "法規制・規格範囲の齟齬", "製作前2D承認図に明示"],
            ],
        },
        "vi": {
            "t1": [
                ["Máy sấy Giặt là Công nghiệp", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm Thép 20# / 304 (Quấn)", "Dễ thổi khí nén; khe rộng chống xơ vải"],
                ["Máy văng định hình Dệt", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 20# / 304 (Đùn / G)", "Chịu sốc nhiệt & hơi dầu dệt nhuộm"],
                ["Lò sấy Gỗ / Nông sản", "6–8 FPI (3.18–4.23 mm)", "19.05 / 25 mm 20# / 304", "Khe rộng thoát mùn cưa và bụi vỏ"],
                ["Máy sấy Thực phẩm Rửa áp lực", "6–8 FPI (3.18–4.23 mm)", "15.88 / 19.05 mm 304 / 316L (Đùn)", "Chịu xịt rửa nước; vỏ thép không gỉ"],
            ],
            "t2": [
                ["Độ dốc thoát nước", "Nghiêng ống/ống góp >= 1:50 về phía cửa xả ngưng", "Đọng nước ngưng & ăn mòn CO2", "Đặt đầu xả tại điểm thấp nhất"],
                ["Van phá chân không", "Lắp van phá chân không tại ống góp hơi vào", "Hút chân không giữ nước gây nứt băng", "Thể hiện cổng 1/2\"–3/4\" trên bản vẽ 2D"],
                ["Cỡ bẫy hơi", "Chọn bẫy phao >= 2x lưu lượng nước ngưng cực đại", "Thủy kích khi khởi động nguội", "Mỗi dàn dùng một bẫy hơi riêng"],
                ["Giãn nở nhiệt", "Mặt sàng trượt hoặc ống chữ U tự do", "Nứt mối hàn ống với mặt sàng", "Kiểm tra lỗ oval trượt trên bản vẽ 2D"],
                ["Phạm vi áp suất", "Xác nhận điều kiện (< 0.1 MPa / PED Art. 4(3) SEP)", "Sai lệch phạm vi quy chuẩn", "Ghi rõ trên bản vẽ 2D phê duyệt"],
            ],
        },
        "zh": {
            "t1": [
                ["商业洗涤烘干机", "6–8 FPI（3.18–4.23 mm）", "15.88 / 19.05 mm 20# 或 304（L 缠绕）", "便于压缩空气反吹清灰；杜绝棉絮架桥"],
                ["纺织定型机/热风炉", "6–8 FPI（3.18–4.23 mm）", "15.88 / 19.05 mm 20# / 304（轧制/镶嵌）", "耐冷热交变与助剂油雾粘附"],
                ["木材/粮食/种子烘干", "6–8 FPI（3.18–4.23 mm）", "19.05 / 25 mm 20# 或 304", "大间隙适应木屑、谷壳粉尘工况"],
                ["食品级冲洗烘干", "6–8 FPI（3.18–4.23 mm）", "15.88 / 19.05 mm 304 或 316L（轧制）", "耐高压水枪冲洗；配不锈钢外框"],
            ],
            "t2": [
                ["疏水坡度", "管束与集管向冷凝水出口倾斜 >= 1:50", "冷凝水滞留与 CO2 酸性沟蚀", "确认出口接管位于集管最低点"],
                ["真空破坏阀", "蒸汽进口集管配置止回式真空破坏阀", "停机负压吸回冷凝水导致冻裂", "在 2D 图纸标明 1/2\"–3/4\" 阀口"],
                ["疏水阀倍增选型", "浮球/热静力疏水阀排量 >= 2 倍峰值凝水量", "冷态开机升温瞬间的剧烈水锤", "每组独立盘管单独配一只疏水阀"],
                ["热膨胀释放", "采用浮动管板或 U 型弯头自由膨胀结构", "管口与管板焊缝拉裂漏汽", "在 2D 确认图核查边框腰形安装孔"],
                ["压力范围边界", "核实工况范围（< 0.1 MPa / 欧盟 PED Art. 4(3) SEP）", "超出非受压法规供货范围", "明确标注于投产前 2D 确认图纸"],
            ],
        },
    },
    "air-cooler-tube-bundle-guide.html": {
        "en": {
            "t1": [
                ["Aerodynamic Match", "Face area (W x L), fin OD, FPI, and row count", "Keep airside dP within +/-5% of fan curve", "Starves fan airflow or trips motor amps"],
                ["Envelope & Anchors", "Overall frame length/width, slotted mount hole pitch", "Slotted thermal-expansion holes +/- 3 mm", "Bundle fails to drop onto existing plenum"],
                ["Nozzle & Flange", "Inlet/outlet centerlines & flange standard (GOST/EN/ANSI/JIS)", "Verify OD, PCD & bolt count by caliper", "Field pipework misalignment on crane lift"],
                ["Tubeside Limits", "Tube OD (19.05/25/32 mm), wall, pass count, fluid fouling", "Velocity 0.8–2.5 m/s (liquid)", "Erosion or excessive pump head loss"],
            ],
            "t2": [
                ["Bimetallic Extruded", "260 °C", "Continuous extruded Al sleeve seals base tube from rain/salt", "19.05 / 25 mm outdoor air coolers & coastal plants"],
                ["G-Type Embedded", "350 °C", "Peened 0.4 mm groove resists cyclic thermal shock", "25 / 32 mm high-temp refinery & compressor coolers"],
                ["Tension-Wound (L/KL)", "160 °C", "Economical dry-climate mechanical tension bond", "19.05 / 25 mm dry indoor/mild process coolers"],
            ],
        },
        "ru": {
            "t1": [
                ["Аэродинамика", "Площадь фронта, диаметр оребрения, FPI, число рядов", "Перепад dP в пределах +/-5% от кривой вентилятора", "Падение расхода воздуха или перегруз мотора"],
                ["Габариты и опоры", "Длина/ширина рамы, шаг овальных крепежных пазов", "Овальные отверстия под расширение +/- 3 мм", "Пучок не садится на существующий диффузор"],
                ["Патрубки и фланцы", "Координаты штуцеров и стандарт (GOST/EN/ANSI/JIS)", "Сверка OD, PCD и числа болтов штангенциркулем", "Нестыковка трубопроводов при монтаже краном"],
                ["Гидравлика труб", "OD (19.05/25/32 мм), стенка, число ходов", "Скорость жидкости 0.8–2.5 м/с", "Эрозия труб или избыточный перепад давления"],
            ],
            "t2": [
                ["Накатное биметалл.", "260 °C", "Сплошная алюминиевая гильза защищает несущую трубу от влаги", "19.05 / 25 мм наружные АВО и прибрежные заводы"],
                ["Врезное типа G", "350 °C", "Паз 0.4 мм выдерживает жесткие термоциклы", "25 / 32 мм высокотемпературные охладители компрессоров"],
                ["Навивное L / KL", "160 °C", "Экономичный механический натяг для сухой среды", "19.05 / 25 мм мягкие внутренние режимы"],
            ],
        },
        "es": {
            "t1": [
                ["Acople Aerodinámico", "Área frontal, OD aleta, FPI, filas", "Caída ΔP ±5% curva ventilador", "Pérdida caudal o sobrecarga motor"],
                ["Bastidor & Anclajes", "Largo/ancho total, colisos dilatación", "Colisos deslizantes ±3 mm", "Haz no encaja sobre plénum"],
                ["Boquillas & Bridas", "Ejes entrada/salida, norma ANSI/EN/GOST/JIS", "Medir OD, PCD, pernos con calibre", "Desalineación tubería al izaje"],
                ["Hidráulica Tubos", "OD (19.05/25/32), pared, pasos", "Velocidad líquido 0.8–2.5 m/s", "Erosión interna o pérdida carga"],
            ],
            "t2": [
                ["Bimetálica Extruida", "260 °C", "Camisa continua sella tubo contra lluvia/sal", "19.05 / 25 aerorefrigerantes exteriores"],
                ["Ranura Tipo G", "350 °C", "Ranura 0.4 mm resiste choque térmico cíclico", "25 / 32 enfriadores alta temperatura"],
                ["Enrollada (L/KL)", "160 °C", "Unión mecánica económica aire seco", "19.05 / 25 servicio seco moderado"],
            ],
        },
        "de": {
            "t1": [
                ["Luftseitige Kennlinie", "Anströmfläche, Rippen-AD, FPI & Reihenzahl", "Luft-dP innerhalb +/-5% der Lüfterkennlinie", "Luftmangel oder Motorüberlastung"],
                ["Rahmen & Langlöcher", "Gesamtmaße & Langloch-Abstände für Wärmedehnung", "Langloch-Toleranz +/- 3 mm", "Bündel passt nicht auf vorhandenes Plenum"],
                ["Stutzen & Flansche", "Stutzenachsen & Flanschnorm (EN/ANSI/GOST/JIS)", "AD, PCD & Lochzahl per Messschieber prüfen", "Rohrversatz beim Kraneinhub"],
                ["Rohrseitige Auslegung", "AD (19.05/25/32 mm), Wandstärke & Passzahl", "Flüssigkeit 0.8–2.5 m/s", "Rohrerosion oder zu hoher Pumpendruckverlust"],
            ],
            "t2": [
                ["Bimetall-Extrusion", "260 °C", "Nahtlose Al-Hülse schützt Kernrohr vor Regen & Salz", "19.05 / 25 mm Außen-Luftkühler & Küstenwerke"],
                ["Eingewalzte G-Rippe", "350 °C", "0.4 mm Nut widersteht starken Temperaturwechseln", "25 / 32 mm Hochtemperatur-Prozesskühler"],
                ["Spannungsgewickelt", "160 °C", "Wirtschaftliche Lösung für trockene Innenluft", "19.05 / 25 mm moderate Trockenkühlung"],
            ],
        },
        "fr": {
            "t1": [
                ["Accord Aéraulique", "Section frontale, DE ailette, FPI et nappes", "Perte dP à +/-5% de la courbe ventilateur", "Chute de débit d'air ou surcharge moteur"],
                ["Châssis & Ancrages", "Dimensions hors-tout et entraxe des lumières oblongues", "Lumières de dilatation +/- 3 mm", "Le faisceau ne s'aligne pas sur le plénum"],
                ["Piquages & Brides", "Axes entrée/sortie et norme (EN/ANSI/GOST/JIS)", "Contrôler DE, PCD et perçages au pied à coulisse", "Désalignement tuyauterie lors du levage"],
                ["Hydraulique Tubes", "DE (19.05/25/32 mm), paroi, passes et encrassement", "Vitesse liquide 0.8–2.5 m/s", "Érosion interne ou perte de charge excessive"],
            ],
            "t2": [
                ["Bimétallique Extrudée", "260 °C", "Manchon continu étanche protégeant le tube de la pluie", "19.05 / 25 mm aéroréfrigérants extérieurs"],
                ["Sertie Rainure G", "350 °C", "Rainure 0.4 mm résistante aux cycles thermiques", "25 / 32 mm refroidisseurs haute température"],
                ["Enroulée (L/KL)", "160 °C", "Liaison mécanique économique en atmosphère sèche", "19.05 / 25 mm service modéré sec"],
            ],
        },
        "ja": {
            "t1": [
                ["風量・静圧整合", "前面面積・フィン外径・FPI・列数", "空気側圧損を既存ファン曲線の +/-5% 以内に維持", "風量不足または電動機過負荷トリップ"],
                ["架台・長穴位置", "外枠寸法・熱膨張スライド長穴ピッチ", "据付長穴公差 +/- 3 mm", "既存プレナムへクレーン吊込時に不整合"],
                ["ノズル・フランジ", "管台芯寸法と規格 (JIS/EN/ANSI/GOST)", "OD・PCD・穴数をノギスで実測確認", "現地配管との芯ズレ・ボルト不通"],
                ["管内水力条件", "管外径 (19.05/25/32 mm)・肉厚・パス数", "液側流速 0.8–2.5 m/s", "管内エロージョンまたは過大圧損"],
            ],
            "t2": [
                ["バイメタル押出フィン", "260 °C", "連続アルミ被覆により基管への雨水浸入を遮断", "19.05 / 25 mm 屋外空冷器・沿岸設備"],
                ["G型溝嵌込フィン", "350 °C", "0.4 mm 機械加工溝により激しい熱サイクルに耐える", "25 / 32 mm 高温プロセス・コンプレッサー冷却"],
                ["張力巻付 (L/KL)", "160 °C", "乾燥屋内環境向けの経済的な機械巻付方式", "19.05 / 25 mm 一般・軽負荷冷却"],
            ],
        },
        "vi": {
            "t1": [
                ["Khớp Khí động học", "Tiết diện gió, OD cánh, FPI và số hàng ống", "Tổn thất dP trong +/-5% đường đặc tính quạt", "Thiếu lưu lượng gió hoặc quá tải động cơ quạt"],
                ["Khung & Lỗ trượt", "Kích thước khung phủ bì, tâm lỗ bu-lông giãn nở", "Lỗ oval giãn nở nhiệt +/- 3 mm", "Cụm ống không đặt khớp lên buồng gió cũ"],
                ["Ống nối & Mặt bích", "Tâm ống vào/ra và chuẩn bích (JIS/EN/ANSI/GOST)", "Kiểm tra OD, PCD, số lỗ bằng thước kẹp", "Lệch tâm đường ống khi cẩu lắp"],
                ["Thủy lực trong ống", "OD (19.05/25/32 mm), độ dày thành, số pass", "Vận tốc lỏng 0.8–2.5 m/s", "Xói mòn thành ống hoặc sụt áp bơm lớn"],
            ],
            "t2": [
                ["Cánh Đùn Lưỡng kim", "260 °C", "Ống lót nhôm liền khối bịt kín hoàn toàn chống nước mưa/muối", "19.05 / 25 mm dàn làm mát ngoài trời & ven biển"],
                ["Cánh Ép Rãnh G", "350 °C", "Rãnh sâu 0.4 mm khóa cơ khí chịu sốc nhiệt tuần hoàn", "25 / 32 mm giải nhiệt nhiệt độ cao & máy nén"],
                ["Cánh Quấn Căng (L/KL)", "160 °C", "Giải pháp kinh tế cho khí khô ít rung động", "19.05 / 25 mm làm mát công nghiệp nhẹ"],
            ],
        },
        "zh": {
            "t1": [
                ["风机静压与风量匹配", "迎风面积、翅片外径、FPI 片距、管间距与管排数", "空气侧压降控制在原风机静压曲线 +/-5% 内", "风量明显衰减、出口超温或风机电机电流过载跳闸"],
                ["风筒与叶尖密封间隙", "既有风筒直径、风机叶尖与管束防回流挡风板间隙", "叶尖与旁通挡板间隙 <= 8–12 mm", "热空气旁通回流，有效穿风散热面积下降 15%"],
                ["外框与热膨胀滑移孔", "外框总长宽、管箱热膨胀腰形孔中心距与支撑梁高度", "安装腰形长孔偏差 +/- 3 mm，单端固定一端滑动", "新管束吊装无法落入原有风箱支座或热胀顶死拉裂"],
                ["接管中心与五国法兰", "进出口管口定位、法兰外径 OD / PCD、螺栓孔数与孔径", "卡尺复核 HG/T 20592 / EN / ANSI / JIS / GOST", "高空吊装对接现场管路法兰错位、螺栓穿不上"],
                ["管程水力与防冲刷边界", "基管外径 (19.05/25/32 mm)、壁厚、程数与介质流速", "液侧流速 0.8–2.5 m/s，常压 < 0.1 MPa 边界", "管内壁冲刷穿孔、导热油结焦或循环泵扬程超标"],
            ],
            "t2": [
                ["整体轧制双金属", "260 °C", "连续挤压铝套彻底包覆基管，防雨水与盐雾缝隙腐蚀", "19.05 / 25 mm 户外空冷器与沿海石化装置"],
                ["G 型槽嵌翅片", "350 °C", "0.4 mm 机加工槽滚压锁紧，耐剧烈冷热循环冲击", "25 / 32 mm 高温工艺空冷与压缩机冷却"],
                ["L / KL 缠绕翅片", "160 °C", "干燥洁净环境下的经济型机械张力结合工艺", "19.05 / 25 mm 温和室内空冷器"],
            ],
        },
    },
}


DOMAIN_ROWS_PART2: Dict[str, Dict[str, Dict[str, List[List[str]]]]] = {
    "quote-weight-audit-guide.html": {
        "en": {
            "t1": [
                ["Base Tubes", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "Flag if quoted dry tube mass is >10% lighter"],
                ["Plate / Helical Fins", "m_fin = A_fin_face * N_fins * t_fin * rho_fin", "Aluminum 2700 | Cu 8960 | SS 7980 | Steel 7850", "Verify fin thickness (0.12–0.35 mm) & exact FPI"],
                ["Total External Area", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "m² external heat-transfer area", "Compare total m² side-by-side across bidders"],
            ],
            "t2": [
                ["Thin Tube Wall (.028\" vs .049\")", "-30% to -42% tube metal weight", "Early erosion, denting, weld burn-through", "Require exact wall mm on quotation & 2D drawing"],
                ["Reduced FPI (8 vs 12 FPI)", "-25% to -33% fin area & mass", "Severe capacity shortfall at design airflow", "Lock FPI & fin thickness (mm) in RFQ"],
                ["Dropped Rows (6 vs 8 Rows)", "-25% total surface area", "Failure to reach leaving air temperature", "Confirm rows & tube pitch on 2D drawing"],
                ["Gross Crate Weight Substituted", "Masks lightweight core with steel/wood", "Overpaying for heavy frame on a thin core", "Demand separate Bare-Core Dry Weight (kg)"],
                ["Omitted 2D Approval Drawing", "Unchecked nozzle/handing & flange PCD", "Costly crane downtime on delivery", "2D Approval Drawing is mandatory before fabrication"],
            ],
        },
        "ru": {
            "t1": [
                ["Несущие трубы", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "Отклонение сухой массы труб >10% — сигнал тревоги"],
                ["Ламели / Ребра", "m_fin = A_fin * N_fins * t_fin * rho_fin", "Al 2700 | Cu 8960 | SS 7980 | Сталь 7850", "Проверьте толщину ребра (0.12–0.35 мм) и FPI"],
                ["Общая площадь (м²)", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "Наружная площадь теплообмена (м²)", "Сравните итоговые м² у всех участников тендера"],
            ],
            "t2": [
                ["Утончение стенки (.028\" vs .049\")", "-30% до -42% массы труб", "Ускоренная коррозия и эрозия на гибах", "Требуйте точную толщину стенки в мм и на 2D"],
                ["Снижение FPI (8 вместо 12 FPI)", "-25% до -33% площади оребрения", "Недобор тепловой мощности при проектном расходе", "Фиксируйте FPI и толщину ленты в ТЗ"],
                ["Меньше рядов (6 вместо 8)", "-25% поверхности теплообмена", "Недостижение заданной температуры воздуха", "Сверяйте число рядов и шаг труб на 2D-чертеже"],
                ["Вес брутто вместо веса ядра", "Тяжелая рама и ящик скрывают легкое ядро", "Переплата за металл рамы при слабом теплообмене", "Требуйте отдельную строку «Масса ядра (кг)»"],
                ["Отказ от 2D-чертежа до запуска", "Непроверенные патрубки и стандарт фланцев", "Срыв монтажа и простой оборудования", "2D-чертеж согласования обязателен до изготовления"],
            ],
        },
        "es": {
            "t1": [
                ["Tubos Base", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "Alerta si masa tubo < -10%"],
                ["Aletas Helicoidales", "m_fin = A_fin * N_fins * t_fin * rho_fin", "Al 2700 | Cu 8960 | SS 7980 | Acero 7850", "Verificar espesor (0.12–0.35) & FPI"],
                ["Superficie Externa", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "Área externa intercambio (m²)", "Comparar m² totales entre postores"],
            ],
            "t2": [
                ["Pared Delgada (.028\" vs .049\")", "-30% a -42% masa tubular", "Erosión temprana, perforación codos", "Exigir espesor exacto & plano 2D"],
                ["Menor FPI (8 vs 12 FPI)", "-25% a -33% área/masa aleta", "Déficit térmico con caudal nominal", "Fijar FPI & espesor en RFQ"],
                ["Menos Filas (6 vs 8)", "-25% superficie intercambio", "Incumple temperatura salida aire", "Verificar filas & paso en plano 2D"],
                ["Peso Bruto Embalado", "Oculta núcleo liviano bajo marco", "Sobrepago por acero estructural", "Pedir Peso Seco Núcleo separado (kg)"],
                ["Sin Plano 2D Previo", "Mano LH/RH & bridas sin validar", "Parada costosa con grúa en obra", "Plano 2D obligatorio previo al corte"],
            ],
        },
        "de": {
            "t1": [
                ["Kernrohre", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "Warnung bei >10% Mindergewicht der Rohrmasse"],
                ["Lamellen / Rippen", "m_fin = A_fin * N_fins * t_fin * rho_fin", "Alu 2700 | Cu 8960 | SS 7980 | Stahl 7850", "Rippenstärke (0.12–0.35 mm) & FPI prüfen"],
                ["Gesamtaustauschfläche", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "m² äußere Wärmetauscherfläche", "Gesamte m² angebotsübergreifend abgleichen"],
            ],
            "t2": [
                ["Dünne Rohrwand (.028\" vs .049\")", "-30% bis -42% Rohrmasse", "Frühzeitige Erosion & Leckage an Bögen", "Exakte Wandstärke (mm) im Angebot & 2D fordern"],
                ["Geringere FPI (8 statt 12 FPI)", "-25% bis -33% Rippenfläche/-masse", "Deutliche Minderleistung beim Luftdurchsatz", "FPI & Lamellenstärke fest im RFQ vorgeben"],
                ["Weniger Reihen (6 statt 8)", "-25% Gesamtfläche", "Austrittstemperatur wird nicht erreicht", "Reihenzahl & Rohrteilung im 2D-Plan prüfen"],
                ["Bruttogewicht statt Kernmasse", "Schwerer Rahmen kaschiert dünnen Kern", "Fehlvergleich bei Kilopreisen", "Trockenes Kerngewicht (kg) separat verlangen"],
                ["Fehlende 2D-Freigabe", "Ungeprüfte Stutzen & Flansch-PCD", "Baustellenstillstand beim Einbau", "2D-Freigabezeichnung vor Fertigung zwingend"],
            ],
        },
        "fr": {
            "t1": [
                ["Tubes de Base", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "Alerte si la masse sèche tube est inférieure de >10%"],
                ["Ailettes Plaque / Spirale", "m_fin = A_fin * N_fins * t_fin * rho_fin", "Alu 2700 | Cu 8960 | SS 7980 | Acier 7850", "Vérifier épaisseur (0.12–0.35 mm) et FPI exact"],
                ["Surface Externe Totale", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "m² de surface d'échange totale", "Comparer les m² réels entre fournisseurs"],
            ],
            "t2": [
                ["Paroi Amincie (.028\" vs .049\")", "-30% à -42% de masse tubulaire", "Érosion précoce et fuite aux coudes", "Exiger l'épaisseur en mm sur devis et plan 2D"],
                ["FPI Réduit (8 au lieu de 12 FPI)", "-25% à -33% de surface et masse ailette", "Déficit thermique au débit nominal", "Figer FPI et épaisseur ailette dans le RFQ"],
                ["Nappes Supprimées (6 vs 8)", "-25% de surface d'échange", "Température de soufflage non atteinte", "Contrôler nappes et pas sur le plan 2D"],
                ["Poids Brut avec Châssis/Caisse", "Masque un faisceau allégé", "Surévaluation d'un faisceau sous-dimensionné", "Exiger la Masse Sèche Faisceau Nu (kg)"],
                ["Absence de Plan 2D", "Côté LH/RH et brides non validés", "Arrêt chantier coûteux à la livraison", "Plan 2D d'approbation obligatoire avant coupe"],
            ],
        },
        "ja": {
            "t1": [
                ["伝熱管本体", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "計算比 10% 以上軽量なら薄肉化の疑い"],
                ["プレート・巻付フィン", "m_fin = A_fin * N_fins * t_fin * rho_fin", "Al 2700 | Cu 8960 | SS 7980 | 鋼 7850", "フィン板厚 (0.12–0.35 mm) と実 FPI を確認"],
                ["外表面積合計", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "外部伝熱面積合計 (m²)", "各社見積の総 m² を横並び比較"],
            ],
            "t2": [
                ["管壁の薄肉化 (.028\" vs .049\")", "管重量が -30%〜-42% 減少", "曲げ部の早期エロージョン・腐食漏れ", "見積書と2D図へ肉厚(mm)明記を義務付け"],
                ["FPI削減 (12 -> 8 FPI)", "フィン面積・重量が -25%〜-33% 減少", "定格風量での熱交換能力不足", "RFQ 段階で FPI とフィン板厚を指定"],
                ["列数の間引き (8 -> 6列)", "総伝熱面積 -25% 低下", "出口空気温度が目標に届かない", "2D承認図で列数・管ピッチを確認"],
                ["梱包・枠込み総重量表記", "重い外枠でコア軽量化を隠蔽", "伝熱性能の低い製品への割高発注", "枠・木箱を除く「裸コア乾燥重量(kg)」を要求"],
                ["製作前2D図面の省略", "LH/RH勝手やフランジ規格未照合", "現地据付時のボルト不通・手戻り", "製作前の2D承認図締結を必須とする"],
            ],
        },
        "vi": {
            "t1": [
                ["Ống Cơ sở", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "Cu 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "Cảnh báo nếu khối lượng ống nhẹ hơn >10%"],
                ["Cánh Tản nhiệt", "m_fin = A_fin * N_fins * t_fin * rho_fin", "Nhôm 2700 | Cu 8960 | SS 7980 | Thép 7850", "Kiểm tra độ dày cánh (0.12–0.35 mm) & FPI"],
                ["Tổng Diện tích Ngoài", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "Tổng diện tích trao đổi nhiệt (m²)", "So sánh tổng m² giữa các nhà thầu"],
            ],
            "t2": [
                ["Làm mỏng thành ống (.028\" vs .049\")", "Giảm -30% đến -42% khối lượng ống", "Xói mòn sớm & thủng tại co U", "Yêu cầu ghi rõ độ dày mm trên báo giá & 2D"],
                ["Giảm mật độ FPI (8 thay vì 12)", "Giảm -25% đến -33% diện tích & khối lượng cánh", "Thiếu công suất nhiệt nghiêm trọng", "Khóa cứng FPI & độ dày cánh trong RFQ"],
                ["Bớt số hàng ống (6 thay vì 8)", "Giảm -25% tổng diện tích trao đổi", "Không đạt nhiệt độ gió ra thiết kế", "Kiểm tra số hàng & bước ống trên bản vẽ 2D"],
                ["Báo trọng lượng cả khung/kiện", "Che giấu lõi nhẹ bằng khung thép dày", "Trả tiền cho vỏ sắt thay vì diện tích nhiệt", "Yêu cầu tách riêng Khối lượng Lõi trần (kg)"],
                ["Bỏ qua bản vẽ 2D phê duyệt", "Không kiểm tra hướng LH/RH & chuẩn bích", "Phát sinh lỗi lắp đặt tốn kém tại công trường", "Bắt buộc ký bản vẽ 2D trước khi gia công"],
            ],
        },
        "zh": {
            "t1": [
                ["基管理论干重", "m_tube = N * L * pi * (OD - t) * t * rho / 1e6", "紫铜 8960 | 316L 7980 | 304 7930 | 20#/09CrCuSb 7850", "若报价基管干重低 >10% 即触发预警"],
                ["翅片理论干重", "m_fin = A_fin * N_fins * t_fin * rho_fin", "铝 2700 | 铜 8960 | 不锈钢 7980 | 碳钢 7850", "核实翅片厚度（0.12–0.35 mm）与实际 FPI"],
                ["外部总换热面积", "A_ext = A_tube_bare + 2 * N_fins * A_fin_net", "外部总散热面积 (m²)", "把各家总 m² 放在同一张表中并排对比"],
            ],
            "t2": [
                ["偷减管壁厚（0.7 vs 1.24 mm）", "基管金属净重骤降 30%–42%", "蒸汽或水侧冲刷短期穿孔漏水", "要求报价单与 2D 图纸写死基管壁厚（mm）"],
                ["放稀翅片（8 FPI 冒充 12 FPI）", "翅片面积与净重下降 25%–33%", "额定风量下换热量严重不达标", "在 RFQ 锁定 FPI 与片厚公差"],
                ["暗减管排数（6 排冒充 8 排）", "总换热面积直接缩水 25%", "夏季工况出口送风温度降不下来", "在 2D 确认图中核实排数与管间距"],
                ["用带箱/带框毛重冒充净重", "厚外框或木箱掩盖薄芯体减配", "花了厚钢板的钱买了个低效薄芯", "要求单列“不含外框与木箱的裸芯干重 (kg)”"],
                ["不提供投产前 2D 确认图", "未核对 LH/RH 接管与法兰标准", "到货后吊装现场卡死无法连接", "投产前必须出 2D 确认图签字"],
            ],
        },
    },
    "spiral-plate-shell-tube-guide.html": {
        "en": {
            "t1": [
                ["MZL-SPHE Detachable Spiral (Type II/III)", "Fiber-laden effluent, pulp slurry, dye wastewater", "Single spiral channel 8–25 mm; 1.0–2.0 m/s", "Hinged/bolted cover swings open for water-jet cleaning"],
                ["Atmospheric Shell-and-Tube", "Clean water, DI water, glycol, light thermal oil", "Straight 15.88 / 19.05 / 25 mm removable bundle", "End bonnet removal for mechanical tube rodding"],
                ["Finned-Tube Air/Gas Exchanger", "Air or flue gas vs steam, water, oil (< 0.1 MPa)", "Extended surface fins (6–14 FPI) on base tube", "Compressed-air blowback or washdown"],
            ],
            "t2": [
                ["Design Pressure Scope", "Atmospheric / < 0.1 MPa (PED Art. 4(3) SEP)", "Atmospheric / < 0.1 MPa (PED Art. 4(3) SEP)", "Confirmed on 2D approval drawing; non-statutory"],
                ["Solid Particle Tolerance", "Up to 3–6 mm fibers/solids in 8–25 mm channel", "Low suspended solids (< 1 mm); clean fluid", "Avoid narrow-gap plate units on fibrous streams"],
                ["Service Clearance", "Swing radius of hinged cover (>= 1.0x shell OD)", "Bundle pull space (>= 1.1x tube length)", "Verify plant-room clearance before fabrication"],
            ],
        },
        "ru": {
            "t1": [
                ["Разборный спиральный MZL-SPHE", "Стоки с волокном, красильные растворы, пульпа", "Один канал 8–25 мм; самоочистка 1.0–2.0 м/с", "Откидная крышка на болтах под гидроструйную мойку"],
                ["Кожухотрубный (< 0.1 MPa)", "Чистая вода, гликоль, легкое термомасло", "Прямые трубы 15.88 / 19.05 / 25 мм (пучок)", "Съемная крышка камеры под механическую чистку"],
                ["Оребренный воздух/газ", "Воздух или дымовые газы / пар, вода (< 0.1 MPa)", "Ребристые трубы 6–14 FPI", "Продувка сжатым воздухом или промывка"],
            ],
            "t2": [
                ["Граница давления", "Атмосферный / < 0.1 MPa (PED Art. 4(3) SEP)", "Атмосферный / < 0.1 MPa (PED Art. 4(3) SEP)", "Фиксируется в 2D-чертеже (вне техрегламента сосудов)"],
                ["Допуск по взвесям", "Волокна и частицы до 3–6 мм в канале 8–25 мм", "Чистые среды (< 1 мм)", "Заменяет разборные пластинчатые при забивании"],
                ["Зона обслуживания", "Радиус открывания крышки (>= 1.0x D корпуса)", "Длина выема пучка (>= 1.1x длины труб)", "Проверить монтажный проем до изготовления"],
            ],
        },
        "es": {
            "t1": [
                ["Espiral Desmontable MZL-SPHE", "Efluentes con fibras, pulpa, baños de teñido", "Canal único 8–25 mm; velocidad 1.0–2.0 m/s", "Tapa abisagrada con acceso total para hidrojet"],
                ["Carcasa y Tubos (< 0.1 MPa)", "Agua limpia, glicol, aceite térmico ligero", "Haz extraíble tubos rectos 15.88/19.05/25 mm", "Cabezal desmontable para limpieza mecánica"],
                ["Tubo Aleteado Aire/Gas", "Aire o gases vs vapor/agua (< 0.1 MPa)", "Superficie extendida 6–14 FPI", "Soplado por aire o lavado a presión"],
            ],
            "t2": [
                ["Alcance de Presión", "Atmosférico / < 0.1 MPa (PED Art. 4(3) SEP)", "Atmosférico / < 0.1 MPa (PED Art. 4(3) SEP)", "Validado en plano 2D de aprobación; sin marcado CE"],
                ["Tolerancia a Sólidos", "Fibras/sólidos hasta 3–6 mm en canal 8–25 mm", "Líquidos limpios (< 1 mm)", "Ideal cuando placas con juntas se obstruyen"],
                ["Espacio de Mantenimiento", "Radio apertura tapa (>= 1.0x OD carcasa)", "Extracción de haz (>= 1.1x largo tubo)", "Verificar espacio libre en planta antes de fabricar"],
            ],
        },
        "de": {
            "t1": [
                ["Zerlegbarer Spiraltauscher MZL-SPHE", "Faserhaltiges Abwasser, Pulpe, Färbereischlamm", "Einkanal 8–25 mm; 1.0–2.0 m/s Selbstreinigung", "Klappdeckel für direkte Hochdruckreinigung"],
                ["Rohrbündeltauscher (< 0.1 MPa)", "Reinwasser, Glykol, leichtes Thermoöl", "Ziehbares Geradrohrbündel 15.88/19.05/25 mm", "Abnehmbarer Deckel zum mechanischen Durchstoßen"],
                ["Rippenrohr Luft/Gas", "Luft oder Rauchgas vs. Dampf/Wasser (< 0.1 MPa)", "Rippenrohre 6–14 FPI", "Druckluft-Abblasen oder Nassreinigung"],
            ],
            "t2": [
                ["Druckbereich", "Atmosphärisch / < 0.1 MPa (PED Art. 4(3) SEP)", "Atmosphärisch / < 0.1 MPa (PED Art. 4(3) SEP)", "Auf 2D-Freigabezeichnung bestätigt"],
                ["Feststoffverträglichkeit", "Fasern/Partikel bis 3–6 mm im 8–25 mm Kanal", "Saubere Medien (< 1 mm)", "Ersetzt verstopfende Plattenwärmetauscher"],
                ["Wartungsfreiraum", "Schwenkradius Klappdeckel (>= 1.0x Mantel-AD)", "Bündel-Ausziehweg (>= 1.1x Rohrlänge)", "Einbauraum vor Fertigung prüfen"],
            ],
        },
        "fr": {
            "t1": [
                ["Spirale Démontable MZL-SPHE", "Effluents fibreux, pâte à papier, bains de teinture", "Canal unique 8–25 mm ; 1.0–2.0 m/s", "Couvercle sur charnière pour lavage jet HP"],
                ["Faisceau-Calandre (< 0.1 MPa)", "Eau propre, eau glycolée, huile légère", "Tubes droits 15.88 / 19.05 / 25 mm démontables", "Boîte démontable pour tringlage mécanique"],
                ["Aileté Air / Gaz", "Air ou fumées vs vapeur/eau (< 0.1 MPa)", "Surface étendue 6–14 FPI", "Soufflage air comprimé ou lavage"],
            ],
            "t2": [
                ["Domaine de Pression", "Atmosphérique / < 0.1 MPa (PED Art. 4(3) SEP)", "Atmosphérique / < 0.1 MPa (PED Art. 4(3) SEP)", "Confirmé sur plan 2D d'approbation"],
                ["Tolérance Solides", "Fibres/particules jusqu'à 3–6 mm (canal 8–25 mm)", "Fluides propres (< 1 mm)", "Remplace les échangeurs à plaques colmatés"],
                ["Dégagement Entretien", "Débattement couvercle (>= 1.0x DE virole)", "Tirage faisceau (>= 1.1x longueur tubes)", "Vérifier l'espace en chaufferie avant fabrication"],
            ],
        },
        "ja": {
            "t1": [
                ["分解式スパイラル MZL-SPHE", "繊維混入排水・パルプスラリー・染色廃液", "単一流路 8–25 mm・流速 1.0–2.0 m/s", "ヒンジ付端蓋を開放し高圧水ジェット洗浄可能"],
                ["低圧シェル＆チューブ (< 0.1 MPa)", "清水・純水・ブライン・軽質熱媒油", "引抜可能直管バンドル 15.88/19.05/25 mm", "水室カバー外しによる機械式ブラシ洗浄"],
                ["フィンチューブ空気・ガス用", "空気/排ガス 対 蒸気/水 (< 0.1 MPa)", "拡伝熱面フィン 6–14 FPI", "エアブローまたは高圧水洗浄"],
            ],
            "t2": [
                ["設計圧力境界", "大気圧・微正圧 < 0.1 MPa (PED Art. 4(3) SEP)", "大気圧・微正圧 < 0.1 MPa (PED Art. 4(3) SEP)", "製作前2D承認図へ明記（非圧力容器）"],
                ["固形物・繊維許容", "8–25 mm 流路で 3–6 mm 繊維スラリー対応", "清浄液（異物 < 1 mm）", "プレート式が目詰まりする流体に最適"],
                ["点検スペース", "蓋開閉半径（胴外径の 1.0 倍以上）", "管束引抜代（管長の 1.1 倍以上）", "搬入・点検動線を事前確認"],
            ],
        },
        "vi": {
            "t1": [
                ["Tấm xoắn tháo nắp MZL-SPHE", "Nước thải dệt nhuộm, bột giấy, bùn chứa xơ sợi", "Kênh đơn 8–25 mm; tốc độ tự rửa 1.0–2.0 m/s", "Nắp bản lề mở nhanh để xịt rửa cao áp"],
                ["Ống chùm khí quyển (< 0.1 MPa)", "Nước sạch, nước khử ion, glycol, dầu nhẹ", "Cụm ống thẳng 15.88 / 19.05 / 25 mm tháo rời", "Tháo mặt bích đầu để thông ống cơ khí"],
                ["Ống có cánh Khí / Khói", "Không khí/khói thải với hơi/nước (< 0.1 MPa)", "Cánh tản nhiệt 6–14 FPI", "Thổi khí nén hoặc xịt rửa"],
            ],
            "t2": [
                ["Phạm vi áp suất", "Khí quyển / < 0.1 MPa (PED Art. 4(3) SEP)", "Khí quyển / < 0.1 MPa (PED Art. 4(3) SEP)", "Xác nhận trên bản vẽ 2D phê duyệt"],
                ["Khả năng chịu cặn rắn", "Chịu xơ sợi 3–6 mm trong khe 8–25 mm", "Chất lỏng sạch (< 1 mm)", "Thay thế bộ trao đổi tấm hay bị nghẹt"],
                ["Khoảng hở bảo trì", "Bán kính mở nắp (>= 1.0x đường kính vỏ)", "Khoảng rút chùm ống (>= 1.1x chiều dài ống)", "Kiểm tra mặt bằng xưởng trước khi chế tạo"],
            ],
        },
        "zh": {
            "t1": [
                ["MZL-SPHE 可拆式螺旋板", "印染废水、造纸白水、含纤维浆料", "8–25 mm 单通道；1.0–2.0 m/s 自冲刷", "端盖铰链或螺栓打开，高压水枪直冲流道"],
                ["常压微正压管壳 (< 0.1 MPa)", "洁净水、纯水、乙二醇、轻质导热油", "可抽芯直管束 15.88 / 19.05 / 25 mm", "拆开端盖直接机械通管棒清洗"],
                ["翅片管空气/烟气换热", "空气或烟气 换热 蒸汽/水 (< 0.1 MPa)", "6–14 FPI 扩展翅片传热面", "压缩空气反吹或高压水冲洗"],
            ],
            "t2": [
                ["压力与法规边界", "常压 / < 0.1 MPa（欧盟 PED Art. 4(3) SEP）", "常压 / < 0.1 MPa（欧盟 PED Art. 4(3) SEP）", "非受压容器，2D 确认图写明工况"],
                ["固体颗粒耐受度", "8–25 mm 流道允许 3–6 mm 纤维与悬浮物", "仅限洁净低悬浮液（< 1 mm）", "彻底解决可拆板式换热器易堵塞痛点"],
                ["现场检修净空", "预留端盖铰链回转半径 (>= 1.0 倍筒径)", "预留管束抽芯空间 (>= 1.1 倍管长)", "下单前核实机房安装与拆洗空间"],
            ],
        },
    },
    "standard-tube-diameters-guide.html": {
        "en": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "Plate Collar, Brazed", "High-density AHU chilled-water & DX coils"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "Plate Collar, Tension-Wound", "Commercial AHU water coils & 316L coastal retrofits"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "Plate Collar, Tension-Wound, Extruded", "Industrial steam heaters & 6–8 FPI laundry dryers"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "Tension-Wound, Extruded, G-Embedded, HF", "High-capacity steam heaters & oil air coolers"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "Extruded, G-Embedded, HF Helical Welded", "Air-cooler bundles & < 0.1 MPa flue-gas preheaters"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "HF Helical Welded, G-Embedded", "Dusty atmospheric flue-gas air preheaters (09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "HF Helical Welded", "High-ash / low-dP < 0.1 MPa flue-gas recovery"],
            ],
            "t2": [
                ["Copper (TP2)", "0.60 mm (AHU) / 0.89 mm (Steam)", "2.0 m/s (<= 2.5 m/s peak)", "Avoid >2.5 m/s to prevent inner tube-bend erosion"],
                ["304 / 316L Stainless", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "Higher erosion tolerance; verify chloride SCC >60 °C"],
                ["20# Carbon / 09CrCuSb", "1.65–2.50 mm (Steam / Flue Gas)", "2.5 m/s (water) / 15–35 m/s (steam)", "Provides corrosion allowance in steam & acid dew point"],
            ],
        },
        "ru": {
            "t1": [
                ["9.52 мм (3/8\")", "0.35–0.89 мм (.035\")", "47.0–61.1 мм²", "Пластинчатое, Пайка", "Компактные водяные охладители AHU и фреоновые секции"],
                ["12.7 мм (1/2\")", "0.45–1.24 мм (.035\"/.049\")", "82.0–109.4 мм²", "Пластинчатое, Навивное", "Коммерческие водяные AHU и прибрежные 316L"],
                ["15.88 мм (5/8\")", "0.60–1.65 мм (.035\"–.065\")", "124.3–169.3 мм²", "Пластинчатое, Навивное, Накат", "Паровые калориферы и сушилки 6–8 FPI"],
                ["19.05 мм (3/4\")", "1.24–2.11 мм (.049\"–.083\")", "172.7–215.6 мм²", "Навивное, Накат, Паз G, ВЧ-сварка", "Мощные паровые нагреватели и маслоохладители"],
                ["25 мм (1\")", "1.65–2.50 мм (.065\"–.098\")", "314.2–369.8 мм²", "Накат, Паз G, ВЧ-сварка", "Пучки АВО и газовые подогреватели (< 0.1 MPa)"],
                ["32 мм", "2.00–3.00 мм", "530.9–615.8 мм²", "ВЧ-сварка, Паз G", "Запыленные дымовые газы (< 0.1 MPa, 09CrCuSb)"],
                ["38 мм", "2.50–3.50 мм", "754.8–855.3 мм²", "ВЧ-сварка", "Высокозольные дымовые газы с низким dP (< 0.1 MPa)"],
            ],
            "t2": [
                ["Медь (TP2)", "0.60 мм (AHU) / 0.89 мм (Пар)", "2.0 м/с (пик <= 2.5 м/с)", "Выше 2.5 м/с возникает эрозия на калачах"],
                ["Нержавейка 304 / 316L", "0.89 мм (.035\") / 1.24 мм (.049\")", "2.5–3.0 м/с", "Высокая стойкость к эрозии; учет Cl- при >60 °C"],
                ["Сталь 20# / 09CrCuSb", "1.65–2.50 мм (Пар / Газы)", "2.5 м/с (вода) / 15–35 м/с (пар)", "Запас на коррозию в паре и у кислотной точки росы"],
            ],
        },
        "es": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "Collar, Brasada", "Baterías UTA compactas de agua fría y DX"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "Collar, Enrollada", "UTA comercial y reemplazos costeros en 316L"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "Collar, Enrollada, Extruida", "Calentadores de vapor y secaderos 6–8 FPI"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "Enrollada, Extruida, Ranura G, HF", "Calentadores de vapor pesados y enfriadores de aceite"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "Extruida, Ranura G, Soldada HF", "Aerorefrigerantes y precalentadores (< 0.1 MPa)"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "Soldada HF, Ranura G", "Gases con polvo (< 0.1 MPa, 09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "Soldada HF", "Gases con ceniza y baja caída dP (< 0.1 MPa)"],
            ],
            "t2": [
                ["Cobre (TP2)", "0.60 mm (UTA) / 0.89 mm (Vapor)", "2.0 m/s (pico <= 2.5 m/s)", "No superar 2.5 m/s para evitar erosión en codos"],
                ["Inoxidable 304 / 316L", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "Mayor resistencia a erosión; vigilar cloruros >60 °C"],
                ["Acero 20# / 09CrCuSb", "1.65–2.50 mm (Vapor / Gases)", "2.5 m/s (agua) / 15–35 m/s (vapor)", "Sobre-espesor de corrosión en vapor y rocío ácido"],
            ],
        },
        "de": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "Kragenlamelle, Gelötet", "Kompakte RLT-Kaltwasser- & DX-Register"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "Kragenlamelle, Gewickelt", "Gewerbliche RLT-Register & Küsten-316L"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "Kragen, Gewickelt, Extrudiert", "Dampferhitzer & 6–8 FPI Wäschereitrockner"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "Gewickelt, Extrudiert, G-Rippe, HF", "Hochleistungs-Dampferhitzer & Ölkühler"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "Extrudiert, G-Rippe, HF-Geschweißt", "Luftkühler-Bündel & Vorwärmer (< 0.1 MPa)"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "HF-Geschweißt, G-Rippe", "Staubhaltiges Rauchgas (< 0.1 MPa, 09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "HF-Geschweißt", "Aschebeladene Abgase mit kleinem dP (< 0.1 MPa)"],
            ],
            "t2": [
                ["Kupfer (TP2)", "0.60 mm (RLT) / 0.89 mm (Dampf)", "2.0 m/s (Max <= 2.5 m/s)", "Über 2.5 m/s droht Erosion an Rohrbögen"],
                ["Edelstahl 304 / 316L", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "Hohe Erosionsfestigkeit; Cl- SCC >60 °C prüfen"],
                ["20# / 09CrCuSb Stahl", "1.65–2.50 mm (Dampf / Rauchgas)", "2.5 m/s (Wasser) / 15–35 m/s (Dampf)", "Korrosionszuschlag für Dampf & Säuretaupunkt"],
            ],
        },
        "fr": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "Collerette, Brasée", "Batteries CTA compactes eau glacée & DX"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "Collerette, Enroulée", "Batteries CTA & rétrofits côtiers en 316L"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "Collerette, Enroulée, Extrudée", "Batteries vapeur & séchoirs 6–8 FPI"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "Enroulée, Extrudée, Rainure G, HF", "Aérothermes vapeur forte puissance & huile"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "Extrudée, Rainure G, Soudée HF", "Faisceaux aéroréfrigérants & fumées (< 0.1 MPa)"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "Soudée HF, Rainure G", "Fumées empoussiérées (< 0.1 MPa, 09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "Soudée HF", "Fumées chargées à faible perte dP (< 0.1 MPa)"],
            ],
            "t2": [
                ["Cuivre (TP2)", "0.60 mm (CTA) / 0.89 mm (Vapeur)", "2.0 m/s (max <= 2.5 m/s)", "Éviter >2.5 m/s pour prévenir l'érosion aux coudes"],
                ["Inox 304 / 316L", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "Bonne tenue érosion ; surveiller chlorures >60 °C"],
                ["Acier 20# / 09CrCuSb", "1.65–2.50 mm (Vapeur / Fumées)", "2.5 m/s (eau) / 15–35 m/s (vapeur)", "Surépaisseur corrosion en vapeur et rosée acide"],
            ],
        },
        "ja": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "プレートカラー・ろう付", "高密度 AHU 冷水・DX 冷却コイル"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "プレートカラー・巻付", "一般空調・沿岸 316L コイル交換"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "カラー・巻付・押出", "工業蒸気ヒーター・6–8 FPI ランドリー乾燥機"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "巻付・押出・G型・高周波溶接", "大容量蒸気加熱・作動油空冷器"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "押出・G型・高周波溶接", "空冷管束・大気圧排ガス予熱器 (< 0.1 MPa)"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "高周波溶接・G型", "含塵排ガス予熱器 (< 0.1 MPa, 09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "高周波溶接", "高ダスト・低圧損排ガス熱回収 (< 0.1 MPa)"],
            ],
            "t2": [
                ["銅管 (TP2)", "0.60 mm (AHU) / 0.89 mm (蒸気)", "2.0 m/s（上限 <= 2.5 m/s）", "2.5 m/s 超ではUベンド内面のエロージョン進行"],
                ["ステンレス 304 / 316L", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "耐エロージョン性高・60 °C超の塩化物SCCに注意"],
                ["20# 炭素鋼 / 09CrCuSb", "1.65–2.50 mm（蒸気・排ガス）", "2.5 m/s (水) / 15–35 m/s (蒸気)", "蒸気・酸露点環境向けの腐食代を確保"],
            ],
        },
        "vi": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "Cánh tấm, Hàn lò", "Dàn lạnh AHU mật độ cao & dàn DX"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "Cánh tấm, Quấn căng", "Dàn nước AHU & thay thế 316L ven biển"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "Cánh tấm, Quấn, Đùn", "Dàn gia nhiệt hơi & máy sấy giặt 6–8 FPI"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "Quấn, Đùn, Rãnh G, Hàn HF", "Dàn hơi công suất lớn & làm mát dầu"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "Đùn, Rãnh G, Hàn xoắn HF", "Cụm ống làm mát gió & thu hồi khói (< 0.1 MPa)"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "Hàn HF, Rãnh G", "Khói thải nhiều bụi (< 0.1 MPa, 09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "Hàn xoắn HF", "Khói bụi tro cao cần tổn thất dP thấp (< 0.1 MPa)"],
            ],
            "t2": [
                ["Đồng (TP2)", "0.60 mm (AHU) / 0.89 mm (Hơi)", "2.0 m/s (tối đa <= 2.5 m/s)", "Tránh >2.5 m/s gây xói mòn co uốn đồng"],
                ["Inox 304 / 316L", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "Chịu xói mòn tốt; kiểm tra SCC clo >60 °C"],
                ["Thép 20# / 09CrCuSb", "1.65–2.50 mm (Hơi / Khói)", "2.5 m/s (nước) / 15–35 m/s (hơi)", "Dự phòng độ dày ăn mòn hơi nước & điểm sương"],
            ],
        },
        "zh": {
            "t1": [
                ["9.52 mm (3/8\")", "0.35–0.89 mm (.035\")", "47.0–61.1 mm²", "套片式、钎焊", "高密度 AHU 表冷器与直膨蒸发盘管"],
                ["12.7 mm (1/2\")", "0.45–1.24 mm (.035\"/.049\")", "82.0–109.4 mm²", "套片式、缠绕", "商用 AHU 冷热水盘管及沿海 316L 改造"],
                ["15.88 mm (5/8\")", "0.60–1.65 mm (.035\"–.065\")", "124.3–169.3 mm²", "套片、缠绕、整体轧制", "工业蒸汽加热器与 6–8 FPI 洗涤烘干机"],
                ["19.05 mm (3/4\")", "1.24–2.11 mm (.049\"–.083\")", "172.7–215.6 mm²", "缠绕、轧制、G 镶嵌、高频焊", "大风量蒸汽空气加热器与油空冷器"],
                ["25 mm (1\")", "1.65–2.50 mm (.065\"–.098\")", "314.2–369.8 mm²", "整体轧制、G 镶嵌、高频焊", "工业空冷器管束与常压烟气预热器 (< 0.1 MPa)"],
                ["32 mm", "2.00–3.00 mm", "530.9–615.8 mm²", "高频焊、G 型镶嵌", "高粉尘常压含硫烟气空气预热器 (09CrCuSb)"],
                ["38 mm", "2.50–3.50 mm", "754.8–855.3 mm²", "高频焊螺旋翅片", "高灰分低阻常压烟气余热回收 (< 0.1 MPa)"],
            ],
            "t2": [
                ["紫铜 (TP2)", "0.60 mm (表冷) / 0.89 mm (蒸汽)", "2.0 m/s（上限 <= 2.5 m/s）", "超 2.5 m/s 极易引发铜管 U 型弯头冲蚀穿孔"],
                ["304 / 316L 不锈钢", "0.89 mm (.035\") / 1.24 mm (.049\")", "2.5–3.0 m/s", "抗冲刷能力强；>60 °C 须排查氯离子 SCC"],
                ["20# 碳钢 / 09CrCuSb", "1.65–2.50 mm（蒸汽 / 烟气）", "2.5 m/s（水）/ 15–35 m/s（汽）", "为蒸汽腐蚀及硫酸酸露点预留充分壁厚余量"],
            ],
        },
    },
    "coil-failure-troubleshooting-checklist.html": {
        "en": {
            "t1": [
                ["Bottom-row pinhole leaks (steam)", "CO2/O2 condensate grooving or freeze burst", "Check steam trap backpressure & drain slope", "Pitch >= 1:50 + vacuum breaker + 304/316L tube"],
                ["Cracking near welds at >60 °C", "Chloride stress-corrosion cracking (SCC) on 304/316L", "Test water Cl- (>50 ppm) & wall temperature", "Control water Cl-, avoid dead legs, check alloy fit"],
                ["High airside dP / motor overload", "Lint bridging or grease fouling on 10–14 FPI", "Measure delta-P across coil & inspect fin gap", "Switch to 6–8 FPI (3.18–4.23 mm) anti-lint spacing"],
                ["Green/white pitting at fin collar", "Coastal salt-mist galvanic attack on Cu/Al", "Inspect exposed fin collars on air-entering face", "Upgrade to 316L (+15–25% area) or extruded fins"],
                ["Cold-end flue perforation <150 °C", "Sulfuric-acid dew-point condensation (below T_dp)", "Compute T_dp via Verhoff-Banchero (H2O + SO3)", "Replace cold end with 09CrCuSb ND steel (GB/T 41999)"],
                ["Flange bolts bind at DN100", "GOST 215 mm vs EN 220 mm or ANSI 190.5 vs 180 mm PCD", "Caliper OD, PCD, bolt count & hole dia.", "Order matched flange per 60-row SSOT table"],
                ["Headers on wrong side on arrival", "Mirrored LH/RH handing measured from air outlet", "Stand facing air-entering face & locate O(0,0)", "Verify LH/RH on 2D Approval Drawing before cutting"],
                ["Split tubes with flattened ends", "Steam waterhammer or winter condensate freeze", "Check trap capacity & vacuum breaker port", "Install 2x trap per coil + vacuum breaker"],
                ["Rapid loss of capacity after 1 yr", "Tubeside mineral scaling or thermal-oil coking", "Check water hardness / oil film temperature", "Add blowdown, filter & straight-tube rodding access"],
                ["Loosened fins after thermal cycles", "Tension-wound L-fin used above 160 °C ceiling", "Inspect fin foot gap at hot air inlet", "Upgrade to G-embedded (350 °C) or HF welded (450 °C)"],
            ],
            "t2": [
                ["1. Media & Chemistry", "Is water chloride >50 ppm, or flue gas containing SO3/H2O?", "Select 316L or 09CrCuSb ND steel accordingly"],
                ["2. Airborne Dust / Lint", "Are fibers, lint, or wood dust present in airstream?", "Mandate 6–8 FPI open fin spacing"],
                ["3. Operating Temp & Pressure", "Is service < 0.1 MPa / PED Art. 4(3) SEP and <= 380 °C?", "Confirm non-statutory scope & fin-process temp limit"],
                ["4. Flange Standard", "Measured OD, PCD, bolt count & hole dia. by caliper?", "Lock exact GOST / EN / ANSI / JIS / HG row"],
                ["5. Handing & Doorway", "Confirmed LH/RH facing air inlet & doorway >= coil width?", "Split into 2–3 modules if door <= 800–900 mm"],
                ["6. Quote Weight Parity", "Verified bare-core dry weight across competing quotes?", "Reject >10% underweight thin-wall bids"],
            ],
        },
        "ru": {
            "t1": [
                ["Течь нижних трубок (пар)", "Коррозия CO2/O2 конденсатом или разморозка", "Проверить отводчик и уклон дренажа", "Уклон >= 1:50 + вакуум-прерыватель + 304/316L"],
                ["Трещины у швов при >60 °C", "Хлоридное коррозионное растрескивание SCC", "Анализ воды на Cl- (>50 ppm) и температуру", "Снизить Cl-, исключить застой, проверить сплав"],
                ["Высокий перепад dP по воздуху", "Забивание пухом/жиром при шаге 10–14 FPI", "Замерить перепад давления и зазор ребер", "Перейти на шаг 6–8 FPI (3.18–4.23 мм)"],
                ["Белый/зеленый налет на ламелях", "Гальваническая коррозия Cu/Al в солевом тумане", "Осмотреть входную кромку алюминиевых ребер", "Перейти на 316L (+15–25% площади) или накат"],
                ["Перфорация холодного конца <150 °C", "Конденсация H2SO4 ниже точки росы T_dp", "Рассчитать T_dp по Verhoff-Banchero", "Холодный конец из стали 09CrCuSb (GB/T 41999)"],
                ["Не лезут болты фланца DN100", "GOST 215 vs EN 220 мм или PCD 190.5 vs 180 мм", "Замерить штангенциркулем OD, PCD и отв.", "Подобрать точный стандарт по таблице 60 строк"],
                ["Патрубки с другой стороны", "Зеркальная ошибка LH/RH со стороны выхода", "Встать лицом к входу воздуха и отсчитать от O(0,0)", "Утвердить LH/RH на 2D-чертеже до резки"],
                ["Раздутие или разрыв трубок", "Паровой гидроудар или замерзание зимой", "Проверить отводчик и вакуум-прерыватель", "Отводчик 2x на секцию + вакуум-прерыватель"],
                ["Падение теплосъема за 1 год", "Накипь или коксование термомасла внутри", "Проверить жесткость воды и пленку масла", "Фильтрация, продувка и доступ к механич. чистке"],
                ["Ослабление ребер на трубе", "Навивное L-ребро применено выше 160 °C", "Осмотреть посадку ленты на входе горячего воздуха", "Заменить на врезное G (350 °C) или ВЧ-сварку (450 °C)"],
            ],
            "t2": [
                ["1. Химия среды", "Есть ли хлориды Cl- >50 ppm или SO3/H2O в газах?", "Назначить 316L или сталь ND 09CrCuSb"],
                ["2. Запыленность и ворс", "Присутствуют ли волокна, пух или опилки в воздухе?", "Обязателен шаг 6–8 FPI"],
                ["3. Давление и температура", "Режим в границах < 0.1 MPa / PED Art. 4(3) SEP?", "Сверить потолок температуры выбранного оребрения"],
                ["4. Стандарт фланца", "Измерены ли OD, PCD, число и диаметр отверстий?", "Зафиксировать точную строку GOST / EN / ANSI / JIS"],
                ["5. Сторонность и проемы", "Проверена ли сторона LH/RH и ширина дверей?", "При двери <= 800–900 мм разделить на секции"],
                ["6. Аудит сухой массы", "Сравнена ли сухая масса металла ядра в КП?", "Отклонить предложения легче расчетной на >10%"],
            ],
        },
        "es": {
            "t1": [
                ["Fuga fila inferior (vapor)", "Corrosión CO2/O2 o helada", "Revisar contrapresión purgador", "Pendiente 1:50 + rompevacío + 304/316L"],
                ["Grietas soldadura >60 °C", "Fisuración SCC cloruros 304/316L", "Analizar Cl- (>50 ppm) & pared", "Controlar cloruros; evitar brazos muertos"],
                ["Alta caída ΔP lado aire", "Colmatación pelusa/grasa 10–14 FPI", "Medir ΔP diferencial & aletas", "Cambiar paso ancho 6–8 FPI (3.18–4.23)"],
                ["Picadura blanca collar Al", "Ataque galvánico marino Cu/Al", "Inspeccionar entrada aire aletas", "Migrar 316L (+15–25% área) o extruida"],
                ["Perforación zona fría <150 °C", "Condensación ácida H2SO4 bajo T_dp", "Calcular T_dp Verhoff-Banchero", "Zona fría acero ND 09CrCuSb (GB/T 41999)"],
                ["Brida DN100 atascada", "GOST 215 vs EN 220 o PCD 190.5/180", "Medir OD, PCD, pernos calibre", "Elegir norma exacta tabla 60 filas"],
                ["Colectores lado opuesto", "Mano LH/RH invertida desde salida", "Frente entrada aire & origen O(0,0)", "Firmar LH/RH en plano 2D previo corte"],
                ["Tubos rajados/aplastados", "Golpe ariete o congelación invernal", "Revisar purgador & rompevacío", "Purgador 2x por batería + rompevacío"],
                ["Caída térmica en 1 año", "Incrustación calcárea o coquización", "Analizar dureza / película aceite", "Filtrado, purga & baqueteo mecánico"],
                ["Aletas sueltas por ciclos", "Aleta L enrollada sobre 160 °C", "Revisar holgura pie zona caliente", "Cambiar ranura G (350 °C) o HF (450 °C)"],
            ],
            "t2": [
                ["1. Química Fluido", "¿Supera 50 ppm Cl- o SO3/H2O?", "Seleccionar 316L o 09CrCuSb ND"],
                ["2. Polvo & Pelusa", "¿Hay fibras textiles o serrín?", "Exigir paso abierto 6–8 FPI"],
                ["3. Presión & Temp.", "¿Servicio < 0.1 MPa / PED Art. 4(3) SEP?", "Validar límite térmico del proceso"],
                ["4. Norma Brida", "¿OD, PCD & pernos calibrados?", "Fijar fila GOST / EN / ANSI / JIS / HG"],
                ["5. Mano & Accesos", "¿LH/RH verificada & puerta >= ancho?", "Dividir 2–3 módulos si puerta <= 800"],
                ["6. Peso Seco Núcleo", "¿Auditada masa metálica entre ofertas?", "Rechazar ofertas >10% más ligeras"],
            ],
        },
        "de": {
            "t1": [
                ["Lecks in unterer Rohrreihe (Dampf)", "CO2/O2-Kondensatkorrosion oder Frostbruch", "Ableiter-Gegendruck & Gefälle prüfen", "Gefälle >= 1:50 + Vakuumbrecher + 304/316L"],
                ["Schweißnahtrisse bei >60 °C", "Chlorid-Spannungsrisskorrosion (SCC) an 304/316L", "Cl- Gehalt (>50 ppm) & Wandtemperatur prüfen", "Chloride senken, Toträume vermeiden"],
                ["Hoher luftseitiger dP", "Flusen- oder Fettbelag bei 10–14 FPI", "Differenzdruck & Lamellenabstand prüfen", "Auf 6–8 FPI (3.18–4.23 mm) umstellen"],
                ["Weiß-/Grünfraß am Kragen", "Kontaktkorrosion Cu/Al im Küstensalz", "Lufteintrittsseite der Al-Lamellen prüfen", "Auf 316L (+15–25% Fläche) oder Extrusion wechseln"],
                ["Kaltende-Lochfraß <150 °C", "Schwefelsäurekondensation unter T_dp", "T_dp nach Verhoff-Banchero berechnen", "Kaltende aus 09CrCuSb ND-Stahl (GB/T 41999)"],
                ["DN100-Flanschbolzen klemmen", "GOST 215 vs. EN 220 mm oder PCD 190.5 vs. 180 mm", "AD, PCD & Lochzahl mit Messschieber prüfen", "Exakte Norm aus 60-Zeilen-Tabelle bestellen"],
                ["Stutzen auf falscher Seite", "LH/RH spiegelverkehrt ab Luftaustritt gemessen", "Gegen Lufteintritt blicken & O(0,0) nutzen", "LH/RH auf 2D-Freigabezeichnung bestätigen"],
                ["Aufgeplatzte Rohre", "Wasserschlag oder Winterfrost bei Stau", "Ableiterleistung & Vakuumbrecher prüfen", "2x Ableiter je Register + Vakuumbrecher"],
                ["Schneller Leistungsverlust", "Verkalkung oder Thermoöl-Verkokung innen", "Wasserhärte / Filmtemperatur prüfen", "Filtration, Abschlämmung & Reinigungszugang"],
                ["Gelockerte Rippen nach Zyklen", "Gewickelte L-Rippe über 160 °C eingesetzt", "Rippenfuß am Heißlufteintritt prüfen", "Auf G-Rippe (350 °C) oder HF-Schweißung (450 °C)"],
            ],
            "t2": [
                ["1. Medium & Chemie", "Chloride >50 ppm oder SO3/H2O im Rauchgas?", "316L oder 09CrCuSb ND-Stahl gezielt wählen"],
                ["2. Staub & Flusen", "Sind Textilfasern, Flusen oder Späne in der Luft?", "Weite Teilung 6–8 FPI vorschreiben"],
                ["3. Druck & Temperatur", "Betrieb < 0.1 MPa / PED Art. 4(3) SEP?", "Temperaturgrenze der Rippenart einhalten"],
                ["4. Flanschnorm", "AD, PCD, Lochzahl & Ø mit Messschieber geprüft?", "Exakte GOST / EN / ANSI / JIS / HG Zeile wählen"],
                ["5. Seite & Türbreite", "LH/RH gegen Lufteintritt & Türdurchgang klar?", "Bei Tür <= 800–900 mm Register teilen"],
                ["6. Gewichts-Audit", "Trockene Kernmasse im Angebotsvergleich geprüft?", "Angebote mit >10% Mindergewicht ablehnen"],
            ],
        },
        "fr": {
            "t1": [
                ["Percements sur la nappe inférieure vapeur", "Corrosion acide CO2/O2 par stagnation de condensat ou éclatement par gel", "Mesurer la contre-pression du purgeur et la pente réelle des tubes", "Corriger vers pente 1:50 continue, ajouter casse-vide et passer en 304/316L"],
                ["Fissuration près des soudures à plus de 60 °C", "Corrosion sous contrainte (SCC) déclenchée par chlorures sur inox austénitique", "Doser la teneur en chlorures (>50 ppm) et relever la température de peau", "Réduire les chlorures en circulation et éliminer toute zone morte de fluide"],
                ["Augmentation brutale de perte de charge dP air", "Colmatage par peluches textiles, sciures ou brouillards gras sur pas serré", "Relever le différentiel manométrique ΔP et inspecter l'encrassement frontal", "Remplacer le faisceau par un pas large 6–8 FPI (espacement 3,18–4,23 mm)"],
                ["Piqûres blanches poudreuses au collet aluminium", "Attaque galvanique marine entre tube cuivre et collet aluminium humide", "Examiner le bord d'attaque des ailettes aluminium côté aspiration d'air", "Basculer en construction tout inox 316L (+15–25% surface) ou ailette extrudée"],
                ["Perforation rapide côté froid sous 150 °C", "Condensation d'acide sulfurique sous la température de rosée acide T_dp", "Calculer T_dp selon Verhoff-Banchero d'après humidité et teneur SO3", "Construire l'étage froid en tubes soudés HF 09CrCuSb (norme GB/T 41999)"],
                ["Goujons bloqués au serrage bride DN100", "Confusion diamètre extérieur GOST 215 mm vs EN 220 mm ou perçage ANSI/JIS", "Contrôler au pied à coulisse diamètre externe, cercle PCD et perçages", "Commander la référence exacte dans la matrice normalisée à 60 lignes"],
                ["Piquages livrés du mauvais côté sur caisson", "Inversion gauche/droite (LH/RH) relevée depuis l'arrière du ventilateur", "Repérer toujours en regardant face à l'entrée d'air depuis l'origine O(0,0)", "Faire contresigner la main LH/RH sur le plan d'approbation 2D avant découpe"],
                ["Tubes fendus longitudinalement ou aplatis", "Coup de bélier thermique à l'ouverture vapeur ou prise en glace hivernale", "Tester le fonctionnement du purgeur à flotteur et l'ouverture du casse-vide", "Dimensionner un purgeur capacité 2x avec casse-vide 3/4\" dédié par batterie"],
                ["Chute rapide du coefficient d'échange en service", "Entartrage calcaire côté eau ou cokéfaction d'huile thermique en paroi interne", "Analyser dureté TH de l'eau, résidus solides et température de film d'huile", "Installer filtration en ligne, purge régulière et boîtes démontables de tringlage"],
                ["Ailettes desserrées après cyclages thermiques", "Ailette enroulée type L exploitée au-delà de son plafond de 160 °C", "Inspecter le sertissage du pied d'ailette sur la première rangée côté chaud", "Passer à l'ailette sertie en rainure G (350 °C) ou soudée HF (450 °C)"],
            ],
            "t2": [
                ["1. Chimie et agressivité du fluide", "Présence de chlorures >50 ppm ou condensation acide sulfurique SO3/H2O ?", "Arbitrer entre inox 316L marin ou nuance anticorrosion acide 09CrCuSb"],
                ["2. Empoussièrement et fibres", "Flux d'air chargé en bourres textiles, peluches papetières ou poussières grasses ?", "Proscrire le pas serré et exiger une géométrie ouverte 6–8 FPI"],
                ["3. Régime pression et température", "Exploitation vérifiée dans les limites < 0.1 MPa / PED Art. 4(3) SEP ?", "Respecter strictement la température maximale admissible du procédé d'ailetage"],
                ["4. Identification des brides", "Diamètre externe, cercle de perçage PCD et nombre de trous mesurés au calibre ?", "Verrouiller la norme exacte GOST 33259 / EN 1092-1 / ANSI B16.5 / JIS / HG"],
                ["5. Encombrement et accès maintenance", "Côté de raccordement LH/RH et largeur libre des portes d'accès vérifiés ?", "Fractionner le caisson en 2 ou 3 modules boulonnés si passage <= 800 mm"],
                ["6. Contrôle masse métallique sèche", "Masse théorique du faisceau nu comparée à épaisseur de paroi égale entre devis ?", "Écarter systématiquement toute offre présentant un sous-poids supérieur à 10%"],
            ],
        },
        "ja": {
            "t1": [
                ["蒸気コイル下部ピンホール", "ドレンCO2/O2腐食または冬期凍結破裂", "トラップ背圧とドレン勾配を点検", "勾配 >= 1:50 + 真空破壊弁 + 304/316L"],
                ["60 °C超溶接部付近の割れ", "304/316L 塩化物応力腐食割れ (SCC)", "水中 Cl- (>50 ppm) と壁温を測定", "Cl- 管理・滞留部排除・材質見直し"],
                ["空気側圧損急増・過負荷", "10–14 FPI への綿埃・油塵閉塞", "コイル前後差圧とフィン間を点検", "6–8 FPI (3.18–4.23 mm) 広ピッチへ変更"],
                ["フィンカラー部の白/緑腐食", "沿岸塩害による Cu/Al 異種金属腐食", "空気入口面アルミフィンの根元を点検", "316L（面積+15–25%）または押出フィンへ変更"],
                ["低温端 150 °C未満の穿孔", "硫酸露点 T_dp 以下での酸性結露腐食", "Verhoff-Banchero 式で T_dp 算出", "低温端に 09CrCuSb ND鋼 (GB/T 41999) 採用"],
                ["DN100 フランジ締結不可", "GOST 215 vs EN 220 mm・PCD 190.5 vs 180 mm 誤認", "ノギスで OD・PCD・穴数・穴径を再測定", "60仕様表から一致規格を再指定"],
                ["現地で配管が左右逆向き", "空気出口側から見て LH/RH を誤判定", "空気入口面に正対し O(0,0) 基準で再測", "製作前2D承認図で LH/RH を必ず承認"],
                ["管の破裂・偏平変形", "ウォーターハンマーまたはドレン凍結", "トラップ能力と真空破壊弁の有無確認", "2倍容量トラップ＋真空破壊弁を各機へ設置"],
                ["1年以内の急激な能力低下", "管内スケール付着または熱媒油コーキング", "水質硬度・膜温度を点検", "フィルタ・ブローダウン・直管ブラシ洗浄"],
                ["加熱運転後のフィン緩み", "160 °C 超で張力巻付 L フィンを使用", "高温側入口のフィン根元隙間を点検", "G型嵌込 (350 °C) または高周波溶接 (450 °C) へ"],
            ],
            "t2": [
                ["1. 流体化学成分", "水側 Cl- >50 ppm、または排ガス中 SO3/H2O 有無", "316L または 09CrCuSb ND鋼を適正選定"],
                ["2. 粉塵・リント負荷", "気流中に繊維屑・綿埃・木粉が含まれるか", "6–8 FPI の広間隔仕様を指定"],
                ["3. 圧力・温度境界", "< 0.1 MPa / PED Art. 4(3) SEP 範囲内か", "選択フィン加工の耐熱上限を超えないこと"],
                ["4. フランジ規格", "OD・PCD・穴数・穴径をノギス実測したか", "JIS / EN / ANSI / GOST / HG を厳密一致"],
                ["5. 勝手と搬入経路", "入口正対 LH/RH と 800–900 mm 扉幅確認", "狭小搬入口なら 2〜3 分割モジュール化"],
                ["6. 裸コア重量監査", "相見積りの正味金属重量を比較したか", "10% 超の軽量薄肉見積を除外"],
            ],
        },
        "vi": {
            "t1": [
                ["Thủng lỗ kim hàng ống dưới", "Ăn mòn CO2/O2 nước ngưng hoặc đóng băng", "Kiểm tra áp đối bẫy hơi & độ dốc xả", "Dốc >= 1:50 + van phá chân không + 304/316L"],
                ["Nứt gần mối hàn ở >60 °C", "Nứt ăn mòn ứng suất do clo (SCC) trên 304/316L", "Đo nồng độ Cl- (>50 ppm) & nhiệt vách", "Kiểm soát Cl-, bỏ đoạn cụt, chọn vật liệu đúng"],
                ["Tổn thất gió tăng cao / quá tải", "Bít xơ vải hoặc dầu mỡ ở khe 10–14 FPI", "Đo chênh áp qua dàn & soi khe cánh", "Chuyển sang bước cánh rộng 6–8 FPI (3.18–4.23 mm)"],
                ["Rỗ trắng/xanh ở cổ cánh nhôm", "Ăn mòn điện hóa Cu/Al do sương muối biển", "Kiểm tra mặt gió vào của cánh nhôm", "Nâng cấp lên 316L (+15–25% diện tích) hoặc cánh đùn"],
                ["Thủng vùng lạnh <150 °C", "Ngưng tụ axit H2SO4 dưới điểm sương T_dp", "Tính T_dp theo công thức Verhoff-Banchero", "Dùng thép ND 09CrCuSb vùng lạnh (GB/T 41999)"],
                ["Mặt bích DN100 lệch lỗ bulông", "Nhầm GOST 215 vs EN 220 mm hoặc PCD 190.5 vs 180", "Đo lại OD, PCD, số lỗ & đường kính lỗ", "Đặt đúng chuẩn theo bảng 60 dòng SSOT"],
                ["Ống góp bị ngược bên khi lắp", "Đo hướng LH/RH từ phía gió ra bị lộn gương", "Đứng đối diện mặt gió vào & đo từ O(0,0)", "Duyệt kỹ hướng LH/RH trên bản vẽ 2D"],
                ["Ống bị nứt toác / bẹp đầu", "Thủy kích hơi nước hoặc đóng băng mùa đông", "Kiểm tra công suất bẫy hơi & van phá chân không", "Lắp bẫy hơi 2x + van phá chân không cho từng dàn"],
                ["Giảm công suất nhanh sau 1 năm", "Đóng cáu cặn vôi hoặc cháy cặn dầu tải nhiệt", "Kiểm tra độ cứng nước / nhiệt màng dầu", "Lọc, xả đáy và bố trí thông rửa ống thẳng"],
                ["Lỏng cánh sau nhiều chu kỳ nhiệt", "Dùng cánh quấn L vượt ngưỡng 160 °C", "Kiểm tra khe chân cánh ở đầu khí nóng", "Đổi sang rãnh G (350 °C) hoặc hàn cao tần HF (450 °C)"],
            ],
            "t2": [
                ["1. Hóa chất môi chất", "Nước có Cl- >50 ppm hoặc khói chứa SO3/H2O?", "Chỉ định 316L hoặc thép ND 09CrCuSb phù hợp"],
                ["2. Bụi & Xơ sợi", "Luồng gió có xơ vải, bụi gỗ hay bụi mịn không?", "Bắt buộc dùng bước cánh thưa 6–8 FPI"],
                ["3. Áp suất & Nhiệt độ", "Đúng phạm vi < 0.1 MPa / PED Art. 4(3) SEP?", "Không vượt trần nhiệt của công nghệ cánh"],
                ["4. Chuẩn Mặt bích", "Đã đo OD, PCD, số lỗ bằng thước kẹp chưa?", "Khóa đúng dòng GOST / EN / ANSI / JIS / HG"],
                ["5. Hướng & Cửa máy", "Đã chốt LH/RH và kích thước cửa phòng máy?", "Chia 2–3 module nếu cửa <= 800–900 mm"],
                ["6. Kiểm toán Khối lượng", "Đã đối chiếu khối lượng kim loại lõi trần chưa?", "Loại bỏ báo giá nhẹ hơn >10% do làm mỏng ống"],
            ],
        },
        "zh": {
            "t1": [
                ["蒸汽盘管底层管针孔泄漏", "冷凝水 CO2/O2 沟槽腐蚀或冬季冻裂", "检查疏水阀背压、排量与集管坡度", "改 >= 1:50 坡度 + 真空破坏阀 + 304/316L"],
                [">60 °C 焊缝附近开裂", "304/316L 高温氯离子应力腐蚀开裂 (SCC)", "检测水中 Cl- 含量 (>50 ppm) 与壁温", "控氯、消除滞留死角、核查适用合金"],
                ["风阻急剧升高/风机过载", "10–14 FPI 密集翅片被棉絮或油灰堵死", "测量盘管前后压差并检查片间积灰", "改用 6–8 FPI（3.18–4.23 mm）防堵宽片距"],
                ["铝翅片翻边处白粉/绿锈", "沿海盐雾下铜管与铝片发生电化学点蚀", "检查迎风面铝翅片与铜管接缝", "升级 316L（+15%–25% 面积）或整体轧制双金属"],
                ["<150 °C 烟气冷端短期穿孔", "低于硫酸酸露点 T_dp 产生浓酸凝结腐蚀", "按 Verhoff-Banchero 公式核算 T_dp", "冷端改用高频焊 09CrCuSb ND 钢 (GB/T 41999)"],
                ["DN100 法兰现场穿不上螺栓", "俄标 215 vs 欧标 220 mm 或 PCD 190.5 vs 180", "卡尺实测 OD、PCD、孔数与孔径", "严格对照 60 组 SSOT 法兰表下单"],
                ["到货后发现接管左右手装反", "站在出风面看方向导致 LH/RH 左右镜像", "正对迎风面站立并以 O(0,0) 为基准", "下料前务必签字核对 2D 确认图 LH/RH"],
                ["换热管爆裂或端部压扁", "蒸汽水锤冲击或停机负压积水冻裂", "排查疏水阀是否堵塞及有无真空破坏阀", "每组配 2 倍余量疏水阀 + 真空破坏阀"],
                ["运行一年内换热效率骤降", "管程水垢结垢或导热油高温结焦碳化", "检测水硬度或导热油膜温度", "加装过滤、定期排污并采用直管可通洗结构"],
                ["冷热循环后翅片松动脱片", "超过 160 °C 上限仍使用普通 L 缠绕片", "检查高温进风侧翅片根部贴合间隙", "升级 G 型镶嵌（350 °C）或高频焊（450 °C）"],
            ],
            "t2": [
                ["1. 介质腐蚀化学成分", "水侧 Cl- 是否 >50 ppm，或烟气是否含 SO3/H2O？", "对应锁定 316L 或 09CrCuSb ND 钢"],
                ["2. 空气含尘与绒毛负荷", "气流中是否含有棉絮、纤维或木屑粉尘？", "强制选用 6–8 FPI 防堵大间距"],
                ["3. 压力与温度边界", "是否属于 < 0.1 MPa / PED Art. 4(3) SEP 范畴？", "严守所选翅片工艺耐温上限，不接锅炉本体"],
                ["4. 法兰实际尺寸", "是否已用卡尺实测 OD、PCD、孔数与孔径？", "精准锁定五国标准对应行，杜绝默认国标"],
                ["5. 左右手与门洞通道", "是否正对迎风面核实 LH/RH 及机房门洞宽度？", "门洞 <= 800–900 mm 时拆分为 2–3 段拼装"],
                ["6. 报价裸芯净重验伪", "是否按物理密度核算并对比各家裸芯干重？", "淘汰理论净重缩水 >10% 的隐蔽减配方案"],
            ],
        },
    },
    "cad-xlsx-pdf-downloads.html": {
        "en": {
            "t1": [
                ["2D Flange DXF (72 files)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks (zero R2000+ errors)"],
                ["3D Flange & Bundle STL (63)", "Watertight 2-Manifold ASCII STL", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, Fusion, GrabCAD / TraceParts"],
                ["Parametric OpenSCAD (63)", "OpenSCAD (.scad) source", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD parametric rebuild & 3D ContentCentral"],
                ["Representative Bundle STL", "Watertight 2-Manifold STL (9.52 mm AHU)", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "Plant-room clash check in SolidWorks / Navisworks"],
                ["Live-Formula Excel (EN/ZH)", "OpenXML .xlsx (classic uppercase formulas)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Excel, LibreOffice Calc (Quote Weight, Verhoff-Banchero, 60-Flange Lookup)"],
                ["Flange Wall Chart A3 PDF", "Printable Vector PDF (A3 Landscape)", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Workshop wall poster: 60-row 5-std table & GOST -5mm alerts"],
                ["No-Drawing Survey Form A4 PDF", "Printable Vector PDF (A4)", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Field sheet: A x B x C x D + H/I/J/K & LH/RH datum"],
                ["5-Mat x 6-Proc Chart A3 PDF", "Printable Vector PDF (A3)", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Material & fin-bonding ceiling chart + GB/T 41999 scope"],
                ["Open Flange Dataset CSV", "RFC 4180 UTF-8 CSV (60 rows)", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Direct import into Python, Excel, ERP, or CAD tables"],
            ],
            "t2": [
                ["AutoCAD / LibreCAD", "DXF R12 (AC1009, $MEASUREMENT=1 metric)", "Open .dxf directly in mm units; layers separate OD, PCD, bolt holes & centerlines"],
                ["FreeCAD / SolidWorks", "Closed 2-manifold ASCII STL + OpenSCAD", "Import .stl as solid/mesh or edit .scad variables for custom bolt counts"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "Verified watertight STL + R12 DXF + CN2026350XWG1S6", "Ready for enterprise CAD portal upload with plaintext sales@wxjnhr.com attribution"],
            ],
        },
        "ru": {
            "t1": [
                ["2D DXF фланцев (72 файла)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks (без сбоев R2000+)"],
                ["3D STL фланцев и пучков (63)", "Замкнутый 2-manifold ASCII STL", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, Компас, GrabCAD / TraceParts"],
                ["Параметрический SCAD (63)", "Исходник OpenSCAD (.scad)", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD и 3D ContentCentral"],
                ["3D STL пучка труб 9.52 мм", "Замкнутый 2-manifold STL (AHU)", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "Проверка габаритов в камере (SolidWorks / FreeCAD)"],
                ["Книги Excel с формулами", "OpenXML .xlsx (классические формулы)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Excel, LibreOffice (масса ядра, Verhoff-Banchero, 60 фланцев)"],
                ["Плакат фланцев A3 PDF", "Векторный PDF (A3 альбомный)", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Цеховой плакат: 60 строк и предупреждения GOST -5 мм"],
                ["Бланк замера A4 PDF", "Векторный PDF (A4)", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Полевой лист: A x B x C x D + H/I/J/K и LH/RH"],
                ["Таблица 5 сплавов x 6 ребер A3", "Векторный PDF (A3)", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Пределы температур и контекст GB/T 41999"],
                ["Открытый CSV фланцев", "UTF-8 CSV (60 записей)", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Прямой импорт в Python, Excel и ERP"],
            ],
            "t2": [
                ["AutoCAD / FreeCAD", "DXF R12 (AC1009, метрический $MEASUREMENT=1)", "Открывается напрямую в мм с разделением слоев OD, PCD и осей"],
                ["SolidWorks / OpenSCAD", "Замкнутый 2-manifold STL + SCAD", "Импорт твердотельной сетки или параметризация в OpenSCAD"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "Проверенный STL + R12 DXF + CN2026350XWG1S6", "Готово к публикации в инженерных библиотеках с контактом sales@wxjnhr.com"],
            ],
        },
        "es": {
            "t1": [
                ["DXF 2D de Bridas (72 archivos)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks"],
                ["STL 3D Bridas y Haces (63)", "STL ASCII cerrado 2-manifold", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, GrabCAD / TraceParts"],
                ["Modelos OpenSCAD (63)", "Código paramétrico .scad", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD y 3D ContentCentral"],
                ["STL Haz 9.52 mm UTA", "STL 2-manifold cerrado", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "Verificación de interferencias en sala técnica"],
                ["Suite Excel con Fórmulas", "OpenXML .xlsx (fórmulas estándar)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Auditoría de peso, Verhoff-Banchero y búsqueda 60 bridas"],
                ["Lámina Bridas A3 PDF", "PDF Vectorial (A3 apaisado)", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Póster de taller: 60 bridas y alertas GOST -5 mm"],
                ["Hoja Relevamiento A4 PDF", "PDF Vectorial (A4)", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Planilla de campo A x B x C x D + H/I/J/K y LH/RH"],
                ["Matriz 5 Mat. x 6 Proc. A3 PDF", "PDF Vectorial (A3)", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Límites térmicos y referencia pública GB/T 41999"],
                ["Dataset Abierto CSV", "CSV UTF-8 (60 filas)", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Importación directa a Python, Excel o ERP"],
            ],
            "t2": [
                ["AutoCAD / LibreCAD", "DXF R12 (AC1009, métrico mm)", "Capas separadas para OD, PCD, taladros y ejes de simetría"],
                ["FreeCAD / SolidWorks", "STL estanco 2-manifold + OpenSCAD", "Importación directa sin huecos ni aristas abiertas"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "STL + R12 DXF verificados (CN2026350XWG1S6)", "Listos para carga en catálogos CAD con sales@wxjnhr.com"],
            ],
        },
        "de": {
            "t1": [
                ["2D Flansch-DXF (72 Dateien)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks"],
                ["3D STL Flansche & Bündel (63)", "Geschlossenes 2-Manifold ASCII STL", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, GrabCAD / TraceParts"],
                ["Parametrische OpenSCAD (63)", "OpenSCAD (.scad) Quellcode", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD & 3D ContentCentral"],
                ["3D STL Rohrbündel 9.52 mm", "Wasserdichtes 2-Manifold STL", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "Kollisionsprüfung im RLT-Gerät (SolidWorks)"],
                ["Excel-Suite mit Formeln", "OpenXML .xlsx (klassische Formeln)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Gewichts-Audit, Verhoff-Banchero, 60-Flansch-Lookup"],
                ["Flansch-Wandtafel A3 PDF", "Vektor-PDF (A3 Querformat)", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Werkstatt-Poster: 60 Flansche & GOST -5 mm Warnung"],
                ["Aufmaß-Formular A4 PDF", "Vektor-PDF (A4)", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Feldbogen A x B x C x D + H/I/J/K & LH/RH"],
                ["5-Werkst. x 6-Verf. Tafel A3", "Vektor-PDF (A3)", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Temperaturgrenzen & GB/T 41999 Werkstoffhintergrund"],
                ["Offener Flansch-CSV", "UTF-8 CSV (60 Datensätze)", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Direktimport für Python, Excel und ERP"],
            ],
            "t2": [
                ["AutoCAD / FreeCAD", "DXF R12 (AC1009, metrisch mm)", "Saubere Layer-Trennung für AD, PCD, Bohrungen & Mittellinien"],
                ["SolidWorks / OpenSCAD", "Geschlossenes 2-Manifold STL + SCAD", "Fehlerfreier Volumen-/Netzimport ohne offene Kanten"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "Geprüfte STL + R12 DXF (CN2026350XWG1S6)", "Bereit für 3D-Bauteilportale inkl. sales@wxjnhr.com"],
            ],
        },
        "fr": {
            "t1": [
                ["DXF 2D Brides (72 fichiers)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks"],
                ["STL 3D Brides & Faisceaux (63)", "STL ASCII fermé 2-manifold", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, GrabCAD / TraceParts"],
                ["Modèles OpenSCAD (63)", "Code paramétrique .scad", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD et 3D ContentCentral"],
                ["STL Faisceau 9.52 mm CTA", "STL 2-manifold fermé", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "Contrôle d'encombrement en centrale CTA"],
                ["Classeur Excel Formules", "OpenXML .xlsx (formules classiques)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Audit masse, Verhoff-Banchero, recherche 60 brides"],
                ["Affiche Brides A3 PDF", "PDF Vectoriel (A3 paysage)", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Tableau atelier : 60 brides & alertes GOST -5 mm"],
                ["Fiche Relevé A4 PDF", "PDF Vectoriel (A4)", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Relevé terrain A x B x C x D + H/I/J/K & LH/RH"],
                ["Affiche 5 Mat. x 6 Proc. A3", "PDF Vectoriel (A3)", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Plafonds thermiques et contexte public GB/T 41999"],
                ["Jeu de Données CSV", "CSV UTF-8 (60 lignes)", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Import direct Python, Excel ou ERP"],
            ],
            "t2": [
                ["AutoCAD / LibreCAD", "DXF R12 (AC1009, métrique mm)", "Calques séparés DE, PCD, perçages et axes sans entité R2000+"],
                ["FreeCAD / SolidWorks", "STL étanche 2-manifold + OpenSCAD", "Import maillage fermé sans fente ni T-junction"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "STL + R12 DXF vérifiés (CN2026350XWG1S6)", "Prêts pour publication catalogue avec sales@wxjnhr.com"],
            ],
        },
        "ja": {
            "t1": [
                ["2D フランジ DXF (72ファイル)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks"],
                ["3D フランジ・管束 STL (63)", "閉多様体 (2-Manifold) ASCII STL", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, GrabCAD / TraceParts"],
                ["パラメトリック SCAD (63)", "OpenSCAD (.scad) ソース", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD・3D ContentCentral"],
                ["AHU 9.52 mm 管束 STL", "閉多様体 3D STL", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "機械室干渉チェック用（SolidWorks / FreeCAD）"],
                ["数式内蔵 Excel (EN / ZH)", "OpenXML .xlsx (標準関数互換)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "重量監査・Verhoff-Banchero・60フランジ検索"],
                ["フランジ早見ポスター A3 PDF", "ベクター PDF（A3横）", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "工場掲示用：60仕様比較 & GOST -5 mm 注意"],
                ["5段階現場採寸シート A4 PDF", "ベクター PDF（A4）", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "現物記入用 A x B x C x D + H/I/J/K・LH/RH"],
                ["5材質×6加工方式一覧 A3 PDF", "ベクター PDF（A3）", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "耐熱上限と GB/T 41999 公開規格背景"],
                ["フランジ寸法 CSV", "UTF-8 CSV（60レコード）", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Python・Excel・ERP へ直接インポート"],
            ],
            "t2": [
                ["AutoCAD / LibreCAD", "DXF R12 (AC1009・mm メートル法)", "外径・PCD・穴・中心線のレイヤー分離済でそのまま読込可"],
                ["FreeCAD / SolidWorks", "閉多様体 2-Manifold STL + OpenSCAD", "隙間や反転法線ゼロのソリッドメッシュ変換に対応"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "検証済 STL + R12 DXF (CN2026350XWG1S6)", "3D部品ライブラリ登録対応（連絡先 sales@wxjnhr.com）"],
            ],
        },
        "vi": {
            "t1": [
                ["Bản vẽ DXF Mặt bích (72 tệp)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "AutoCAD, FreeCAD, LibreCAD, SolidWorks"],
                ["Mô hình 3D STL (63 tệp)", "ASCII STL kín 2-manifold", "/downloads/cad3d/dn100-gost-33259.stl", "SolidWorks, FreeCAD, GrabCAD / TraceParts"],
                ["Mã nguồn OpenSCAD (63 tệp)", "OpenSCAD (.scad) tham số hóa", "/downloads/cad3d/dn100-gost-33259.scad", "OpenSCAD / FreeCAD & 3D ContentCentral"],
                ["STL Cụm ống 9.52 mm AHU", "STL 2-manifold kín hoàn toàn", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "Kiểm tra va chạm phòng máy trong SolidWorks"],
                ["Bảng tính Excel Công thức", "OpenXML .xlsx (hàm chuẩn Excel)", "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Kiểm toán trọng lượng, Verhoff-Banchero, tra 60 mặt bích"],
                ["Áp phích Mặt bích A3 PDF", "PDF Vector (A3 ngang)", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Bảng treo xưởng: 60 quy cách & cảnh báo GOST -5 mm"],
                ["Phiếu Đo 5 Bước A4 PDF", "PDF Vector (A4)", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Phiếu ghi hiện trường A x B x C x D + H/I/J/K & LH/RH"],
                ["Bảng 5 Vật liệu x 6 Cánh A3", "PDF Vector (A3)", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Ngưỡng nhiệt độ & bối cảnh tiêu chuẩn GB/T 41999"],
                ["Dữ liệu Mở CSV Mặt bích", "UTF-8 CSV (60 dòng)", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "Nhập trực tiếp vào Python, Excel, ERP"],
            ],
            "t2": [
                ["AutoCAD / LibreCAD", "DXF R12 (AC1009, hệ mét mm)", "Phân lớp riêng OD, PCD, lỗ bulông & đường tâm không lỗi R2000+"],
                ["FreeCAD / SolidWorks", "STL kín 2-manifold + OpenSCAD", "Nhập khối/lưới không khe hở, tùy biến tham số trên SCAD"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "STL + R12 DXF đã kiểm định (CN2026350XWG1S6)", "Sẵn sàng tải lên thư viện CAD toàn cầu với sales@wxjnhr.com"],
            ],
        },
        "zh": {
            "t1": [
                ["2D 法兰 DXF 图纸 (72 份)", "ASCII DXF R12 (AC1009)", "/downloads/dxf/dn100-gost-33259.dxf", "兼容 AutoCAD / FreeCAD / LibreCAD / SolidWorks"],
                ["3D 法兰与管束 STL (63 份)", "闭合 2-流形 ASCII STL", "/downloads/cad3d/dn100-gost-33259.stl", "兼容 SolidWorks / FreeCAD / GrabCAD / TraceParts"],
                ["参数化 OpenSCAD (63 份)", "OpenSCAD (.scad) 源码", "/downloads/cad3d/dn100-gost-33259.scad", "支持 OpenSCAD / FreeCAD 参数化修改与 3D ContentCentral"],
                ["9.52 mm 表冷器管束 STL", "闭合 2-流形 3D STL", "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "机房空间干涉校核（SolidWorks / Navisworks）"],
                ["动态公式 Excel (中/英双版)", "OpenXML .xlsx（经典大写函数）", "/downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx", "报价净重验伪、酸露点核算、60 组法兰查询"],
                ["五国法兰墙贴表 A3 PDF", "矢量可打印 PDF（A3 横版）", "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "车间墙贴：60 组尺寸与俄标 -5 mm 预警"],
                ["5 步无图测绘单 A4 PDF", "矢量可打印 PDF（A4）", "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "现场填表：A x B x C x D + H/I/J/K 与 LH/RH"],
                ["5 材质×6 工艺挂图 A3 PDF", "矢量可打印 PDF（A3）", "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "耐温上限矩阵与 GB/T 41999 公开标准背景"],
                ["开源法兰数据集 CSV", "UTF-8 CSV（60 行）", "/data/global_flange_dimensions_dn25_dn300_5std.csv", "直接导入 Python、Excel 或 ERP 物料库"],
            ],
            "t2": [
                ["AutoCAD / LibreCAD", "DXF R12 (AC1009，公制 mm)", "图层严格区分外径 OD、PCD、螺栓孔与中心线，无 R2000+ 报错"],
                ["FreeCAD / SolidWorks", "闭合 2-流形 STL + OpenSCAD", "零裂缝零 T 型结点的封闭实体网格，可在 SCAD 改孔径参数"],
                ["GrabCAD / TraceParts / 3D ContentCentral", "已验证 STL + R12 DXF（CN2026350XWG1S6）", "可直接发布至国际 CAD 零件库，保留 sales@wxjnhr.com 联系信息"],
            ],
        },
    },
}

DOMAIN_ROWS.update(DOMAIN_ROWS_PART2)


# ---------------------------------------------------------------------------
# 5 材料 × 6 工艺的 8 语种本地化摘要表（用于各国语言 Hub index.html）
# ---------------------------------------------------------------------------
MAT_PROC_LOCALE: Dict[str, List[List[str]]] = {
    "en": [
        ["Copper Tube (TP2) + Al/Cu Fins", "Cu-Al", "150", "Indoor AHU chilled/hot water; avoid coastal salt fog & ammonia"],
        ["304 Stainless Steel Tube & Fins", "SS304", "300", "Food washdown dryers & mild steam; avoid high Cl- (>50 ppm)"],
        ["316L Stainless Steel Tube, Fins & Frame", "SS316L", "350", "Coastal hotels/hospitals (+15–25% area); avoid hot conc. H2SO4"],
        ["20# Seamless Carbon Steel", "CS20", "350", "Dry steam dryers & thermal oil; not for wet chilled-water duty"],
        ["09CrCuSb (ND Steel)", "ND09", "380", "Atmospheric (<0.1 MPa) flue-gas cold end near 110–150 °C T_dp (GB/T 41999)"],
        ["Tension-Wound (L / LL / KL Foot)", "winding", "160", "Dry steam heaters & 6–8 FPI laundry dryers"],
        ["Mechanically Expanded Plate Collar", "plate_collar", "130", "10–14 FPI AHU chilled-water & cleanroom coils"],
        ["G-Type Embedded Fin (0.4 mm Groove)", "embedded_g", "350", "High-temp air coolers & cyclic thermal shock"],
        ["Bimetallic Extruded (Integral Rolling)", "extruded", "260", "Moisture-sealed outdoor & coastal air-cooler bundles"],
        ["High-Frequency Helical Welded Fin", "hf_welded", "450", "Metallurgical weld for <0.1 MPa flue-gas air preheaters"],
        ["Furnace / Vacuum Brazed Fin", "brazed", "320", "Compact high-vibration stainless/copper specialty cores"],
    ],
    "ru": [
        ["Медь (TP2) + Al/Cu ламели", "Cu-Al", "150", "Чистые внутренние AHU; не применять в солевом тумане"],
        ["Нержавеющая сталь 304", "SS304", "300", "Пищевые сушилки и мойка; избегать Cl- >50 ppm"],
        ["Нержавеющая сталь 316L (труба/рама)", "SS316L", "350", "Морской климат (+15–25% площади); не для горячей H2SO4"],
        ["Углеродистая сталь 20# бесшовная", "CS20", "350", "Сухой пар и термомасло; не для влажных охладителей"],
        ["Сталь 09CrCuSb (ND Steel)", "ND09", "380", "Атмосферные (<0.1 MPa) подогреватели у 110–150 °C T_dp (GB/T 41999)"],
        ["Навивное ребро (L / LL / KL)", "winding", "160", "Паровые калориферы и сушилки 6–8 FPI"],
        ["Пластинчатое с дорнованием", "plate_collar", "130", "Охладители AHU и чистые помещения 10–14 FPI"],
        ["Врезное ребро типа G (паз 0.4 мм)", "embedded_g", "350", "Высокотемпературные АВО и термоциклы"],
        ["Биметаллическое накатное ребро", "extruded", "260", "Герметичная защита от влаги на уличных АВО"],
        ["ВЧ-приварка спирального ребра", "hf_welded", "450", "Металлургический шов для газовых подогревателей <0.1 MPa"],
        ["Печная / вакуумная пайка", "brazed", "320", "Компактные вибростойкие теплообменники"],
    ],
    "es": [
        ["Tubo Cobre (TP2) + Aletas Al/Cu", "Cu-Al", "150", "UTA interior filtrada; evitar niebla salina y amoníaco"],
        ["Acero Inoxidable 304", "SS304", "300", "Secaderos alimentarios con lavado; evitar Cl- >50 ppm"],
        ["Acero Inoxidable 316L Integral", "SS316L", "350", "Costa salina (+15–25% área); no usar en H2SO4 concentrado"],
        ["Acero al Carbono 20# Sin Costura", "CS20", "350", "Vapor seco y aceite térmico; evitar condensación húmeda"],
        ["Acero 09CrCuSb (ND Steel)", "ND09", "380", "Precalentadores <0.1 MPa cerca de 110–150 °C T_dp (GB/T 41999)"],
        ["Aleta Enrollada (L / LL / KL)", "winding", "160", "Calentadores a vapor y secaderos 6–8 FPI"],
        ["Aleta Placa Expandida (Collar)", "plate_collar", "130", "Baterías agua fría UTA 10–14 FPI"],
        ["Aleta Ranurada Tipo G (0.4 mm)", "embedded_g", "350", "Aerorefrigerantes de alta temperatura y choque térmico"],
        ["Bimetálica Extruida Integral", "extruded", "260", "Sellado contra lluvia y sal en haces exteriores"],
        ["Aleta Soldada Alta Frecuencia", "hf_welded", "450", "Unión metalúrgica para gases <0.1 MPa"],
        ["Aleta Soldada al Horno / Vacío", "brazed", "320", "Núcleos compactos de alta vibración"],
    ],
    "de": [
        ["Kupferrohr (TP2) + Al/Cu-Lamellen", "Cu-Al", "150", "Gefilterte Innen-RLT; kein Küstensalz & Ammoniak"],
        ["Edelstahl 304 (Rohr & Rippe)", "SS304", "300", "Lebensmittel-Nassreinigung; Cl- >50 ppm meiden"],
        ["Edelstahl 316L (inkl. Rahmen)", "SS316L", "350", "Küsten-RLT (+15–25% Fläche); nicht für heiße H2SO4"],
        ["Kohlenstoffstahl 20# nahtlos", "CS20", "350", "Trockendampf & Thermoöl; nicht für nasse Kaltwasserregister"],
        ["09CrCuSb (ND-Stahl)", "ND09", "380", "Atmosphärische (<0.1 MPa) Vorwärmer bei 110–150 °C T_dp (GB/T 41999)"],
        ["Spannungsgewickelt (L / LL / KL)", "winding", "160", "Dampflufterhitzer & 6–8 FPI Wäschereitrockner"],
        ["Kragenlamelle (mechanisch aufgeweitet)", "plate_collar", "130", "10–14 FPI RLT-Kaltwasser- & Reinraumregister"],
        ["Eingewalzte G-Rippe (0.4 mm Nut)", "embedded_g", "350", "Hochtemperatur-Luftkühler & starke Temperaturwechsel"],
        ["Bimetall-Strangpressrippe", "extruded", "260", "Feuchtigkeitsdicht für Außen- & Küstenluftkühler"],
        ["HF-geschweißte Spiralrippe", "hf_welded", "450", "Stoffschlüssige Verbindung für <0.1 MPa Rauchgasvorwärmer"],
        ["Ofen- / Vakuumgelötete Rippe", "brazed", "320", "Kompakte, vibrationsfeste Spezialkerne"],
    ],
    "fr": [
        ["Tube Cuivre (TP2) + Ailettes Al/Cu", "Cu-Al", "150", "CTA intérieure filtrée ; éviter embruns salins & ammoniac"],
        ["Acier Inoxydable 304", "SS304", "300", "Séchoirs agroalimentaires lavables ; éviter Cl- >50 ppm"],
        ["Acier Inoxydable 316L Complet", "SS316L", "350", "Zone côtière (+15–25% surface) ; hors H2SO4 concentré"],
        ["Acier Carbone 20# Sans Soudure", "CS20", "350", "Vapeur sèche & fluide thermique ; hors eau glacée humide"],
        ["Acier 09CrCuSb (ND Steel)", "ND09", "380", "Préchauffeurs <0.1 MPa près de 110–150 °C T_dp (GB/T 41999)"],
        ["Ailette Enroulée (L / LL / KL)", "winding", "160", "Batteries vapeur & séchoirs 6–8 FPI"],
        ["Ailette Plaque Dudgeonnée", "plate_collar", "130", "Batteries eau glacée CTA 10–14 FPI"],
        ["Ailette Sertie Rainure G (0.4 mm)", "embedded_g", "350", "Aéroréfrigérants haute température et chocs thermiques"],
        ["Bimétallique Extrudée Intégrale", "extruded", "260", "Étanchéité pluie/sel sur faisceaux extérieurs"],
        ["Ailette Soudée Haute Fréquence", "hf_welded", "450", "Soudure métallurgique pour fumées <0.1 MPa"],
        ["Ailette Brasée au Four / Vide", "brazed", "320", "Faisceaux compacts soumis aux vibrations"],
    ],
    "ja": [
        ["銅管 (TP2) + アルミ/銅フィン", "Cu-Al", "150", "一般屋内 AHU 冷温水用（塩害・アンモニア不可）"],
        ["ステンレス 304 管・フィン", "SS304", "300", "食品洗浄乾燥・軽度腐食気流（Cl- >50 ppm 回避）"],
        ["ステンレス 316L（管・フィン・枠）", "SS316L", "350", "沿岸ホテル/病院（面積+15–25%）；濃硫酸結露不可"],
        ["20# 炭素鋼シームレス管", "CS20", "350", "乾き蒸気・熱媒油向け（湿潤冷水用途は不可）"],
        ["09CrCuSb（ND鋼）", "ND09", "380", "大気圧(<0.1 MPa)排ガス低温端 110–150 °C T_dp (GB/T 41999)"],
        ["張力巻付フィン (L / LL / KL)", "winding", "160", "乾き蒸気加熱・6–8 FPI ランドリー乾燥機"],
        ["プレートカラー機械拡管", "plate_collar", "130", "10–14 FPI AHU 冷水・クリーンルーム用"],
        ["G型溝嵌込フィン (0.4 mm 溝)", "embedded_g", "350", "高温空冷器・激しい熱サイクル負荷"],
        ["バイメタル一体押出フィン", "extruded", "260", "屋外・沿岸空冷バンドルの防水腐食封止"],
        ["高周波溶接スパイラルフィン", "hf_welded", "450", "<0.1 MPa 排ガス予熱器向けの冶金溶接構造"],
        ["炉中・真空ろう付けフィン", "brazed", "320", "高振動・超高密度コンパクトコア"],
    ],
    "vi": [
        ["Ống Đồng (TP2) + Cánh Nhôm/Đồng", "Cu-Al", "150", "AHU trong nhà sạch; tránh sương muối & amoniac"],
        ["Thép không gỉ 304", "SS304", "300", "Máy sấy thực phẩm xịt rửa; tránh Cl- >50 ppm"],
        ["Thép không gỉ 316L Toàn phần", "SS316L", "350", "Khách sạn/bệnh viện ven biển (+15–25% diện tích)"],
        ["Thép Carbon đúc 20#", "CS20", "350", "Hơi khô & dầu tải nhiệt; không dùng cho nước lạnh ẩm"],
        ["Thép 09CrCuSb (Thép ND)", "ND09", "380", "Bộ sấy khí thải <0.1 MPa vùng 110–150 °C T_dp (GB/T 41999)"],
        ["Cánh Quấn Căng (L / LL / KL)", "winding", "160", "Gia nhiệt hơi khô & máy sấy giặt 6–8 FPI"],
        ["Cánh Tấm Nong Cơ khí (Collar)", "plate_collar", "130", "Dàn lạnh AHU & phòng sạch 10–14 FPI"],
        ["Cánh Ép Rãnh G (0.4 mm)", "embedded_g", "350", "Dàn làm mát gió nhiệt độ cao & sốc nhiệt"],
        ["Cánh Đùn Lưỡng kim Nguyên khối", "extruded", "260", "Bịt kín ẩm cho cụm ống ngoài trời ven biển"],
        ["Cánh Xoắn Hàn Cao tần (HF)", "hf_welded", "450", "Mối hàn luyện kim cho khói thải <0.1 MPa"],
        ["Cánh Hàn Lò / Chân không", "brazed", "320", "Lõi siêu gọn chịu rung động cao"],
    ],
    "zh": [
        ["紫铜管 (TP2) + 铝片 / 铜片", "Cu-Al", "150", "室内洁净空调表冷器；避开沿海盐雾与含氨废气"],
        ["304 不锈钢管翅", "SS304", "300", "食品冲洗烘干与轻度腐蚀蒸汽；避开高氯 (>50 ppm)"],
        ["316L 不锈钢管翅及外框", "SS316L", "350", "沿海高盐雾酒店/医院（+15%–25% 面积）；不耐浓硫酸露点"],
        ["20# 碳钢无缝管", "CS20", "350", "干蒸汽烘干机与导热油；不可用于潮湿表冷工况"],
        ["09CrCuSb（ND 钢）", "ND09", "380", "常压(<0.1 MPa)含硫烟气 110–150 °C 露点段（GB/T 41999）"],
        ["缠绕翅片（L / LL / KL 足部）", "winding", "160", "干蒸汽空气加热器与 6–8 FPI 洗涤烘干机"],
        ["套片式（机械胀管翻边）", "plate_collar", "130", "10–14 FPI 空调表冷器与洁净室盘管"],
        ["G 型槽嵌翅片（0.4 mm 深槽）", "embedded_g", "350", "高温工艺空冷器与剧烈冷热循环冲击"],
        ["整体轧制双金属翅片", "extruded", "260", "连续铝套密封基管，专治户外与沿海雨水腐蚀"],
        ["高频焊螺旋翅片", "hf_welded", "450", "冶金级熔焊，专用于 <0.1 MPa 含硫烟气空气预热器"],
        ["炉中 / 真空钎焊翅片", "brazed", "320", "超紧凑高抗振特种不锈钢/紫铜换热芯体"],
    ],
}


def build_page_sections(slug: str, lang: str, flanges: List[Dict[str, Any]]) -> str:
    """组装指定语种与页面的专属工程主体（表1 + SVG + 表2 + 关联内链）。"""
    m = ALL_PAGE_META[slug][lang]
    svg_html = build_svg(slug, lang)
    cap_txt = esc(SVG_LABELS[slug][lang]["t"])

    if slug == "index.html":
        t1_rows = []
        eq_map = {
            "flanges-5std-quick-reference.html": "DN25–DN300 / GOST / EN / ANSI / JIS / HG",
            "no-drawing-moq1-replacement.html": "MOQ 1 / A x B x C x D + H/I/J/K / LH-RH",
            "nd-steel-acid-dew-point-guide.html": "09CrCuSb / GB/T 41999 / Verhoff-Banchero",
            "ahu-chilled-water-coil-guide.html": "SAC / 9.52–12.7 mm / 10–14 FPI / 316L",
            "industrial-dryer-steam-coil-guide.html": "SRH / 6–8 FPI / 15.88 mm / 1:50 Drain",
            "air-cooler-tube-bundle-guide.html": "ACC / 19.05–32 mm / Extruded / G-Embed",
            "quote-weight-audit-guide.html": "Cu 8960 / SS 7980 / CS 7850 kg/m³",
            "spiral-plate-shell-tube-guide.html": "MZL-SPHE / 8–25 mm / < 0.1 MPa SEP",
            "standard-tube-diameters-guide.html": "9.52 / 12.7 / 15.88 / 19.05 / 25 / 32 / 38 mm",
            "coil-failure-troubleshooting-checklist.html": "CO2 / Cl- SCC / Lint / DN100 215 mm",
            "cad-xlsx-pdf-downloads.html": "DXF R12 / 2-Manifold STL / SCAD / XLSX / PDF",
        }
        for s in SLUGS[1:]:
            sm = ALL_PAGE_META[s][lang]
            t1_rows.append(
                f"<tr><td><a href='{s}'><strong>{esc(sm['title'])}</strong></a></td>"
                f"<td>{esc(sm['h1'])}</td>"
                f"<td><code>{esc(eq_map[s])}</code></td></tr>"
            )
        t1_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t1_h'])}</tr></thead>"
            f"<tbody>{''.join(t1_rows)}</tbody></table>"
        )
        t2_rows = "".join(
            "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
            for row in MAT_PROC_LOCALE[lang]
        )
        t2_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t2_h'])}</tr></thead>"
            f"<tbody>{t2_rows}</tbody></table>"
        )
    elif slug == "flanges-5std-quick-reference.html":
        rows_1 = DOMAIN_ROWS[slug][lang]["t1"]
        t1_rows = "".join(
            "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
            for row in rows_1
        )
        t1_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t1_h'])}</tr></thead>"
            f"<tbody>{t1_rows}</tbody></table>"
        )
        t2_rows = []
        for r in flanges:
            hl = ' class="highlight-row"' if (r["dn"] == "DN100" and "GOST" in r["standard"]) else ""
            note_txt = r["notes"] if lang == "en" else FLANGE_NOTES_LOCALE[lang].get(
                (r["dn_mm"], "EN") if (r["dn_mm"] == 65 and r["standard"] == "EN 1092-1") else r["dn_mm"],
                r["notes"],
            )
            t2_rows.append(
                f"<tr{hl}><td><strong>{esc(r['dn'])}</strong> ({esc(r['nps_inch'])})</td>"
                f"<td>{esc(r['standard'])}</td>"
                f"<td>{esc(r['pressure_class'])}</td>"
                f"<td>{r['od_mm']:g}</td>"
                f"<td>{r['pcd_mm']:g}</td>"
                f"<td>{r['bolt_count']} x {r['bolt_hole_mm']:g}</td>"
                f"<td>{esc(note_txt)}</td></tr>"
            )
        t2_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t2_h'])}</tr></thead>"
            f"<tbody>{''.join(t2_rows)}</tbody></table>"
        )
    elif slug == "cad-xlsx-pdf-downloads.html":
        rows_1 = DOMAIN_ROWS[slug][lang]["t1"]
        t1_rows = "".join(
            f"<tr><td>{esc(r[0])}</td><td>{esc(r[1])}</td>"
            f"<td><a href='{esc(r[2])}'>{esc(r[2])}</a></td>"
            f"<td>{esc(r[3])}</td></tr>"
            for r in rows_1
        )
        t1_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t1_h'])}</tr></thead>"
            f"<tbody>{t1_rows}</tbody></table>"
        )
        rows_2 = DOMAIN_ROWS[slug][lang]["t2"]
        t2_rows = "".join(
            "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
            for row in rows_2
        )
        t2_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t2_h'])}</tr></thead>"
            f"<tbody>{t2_rows}</tbody></table>"
        )
    else:
        rows_1 = DOMAIN_ROWS[slug][lang]["t1"]
        rows_2 = DOMAIN_ROWS[slug][lang]["t2"]
        t1_rows = "".join(
            "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
            for row in rows_1
        )
        t2_rows = "".join(
            "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>"
            for row in rows_2
        )
        t1_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t1_h'])}</tr></thead>"
            f"<tbody>{t1_rows}</tbody></table>"
        )
        t2_html = (
            f"<table><thead><tr>{''.join(f'<th>{esc(h)}</th>' for h in m['t2_h'])}</tr></thead>"
            f"<tbody>{t2_rows}</tbody></table>"
        )

    worked = esc(WORKED_EXAMPLES[slug][lang])
    return f"""
    <section class="card">
      <h2>{esc(m['sec1_h2'])}</h2>
      <p>{esc(m['sec1_p'])}</p>
      <div class="table-wrap">{t1_html}</div>
      <div class="svg-card">
        {svg_html}
        <p class="svg-caption">{cap_txt}</p>
      </div>
    </section>
    <section class="card">
      <h2>{esc(m['sec2_h2'])}</h2>
      <p>{esc(m['sec2_p'])}</p>
      <div class="table-wrap">{t2_html}</div>
      <div class="callout">{worked}</div>
    </section>
    """.strip()


def build_i18n_root_index() -> str:
    """构建 /i18n/index.html（8 语种 × 12 页全局入口总表，同样达到 100/100 GEO 体检）。"""
    title = f"8-Language Global Heat Exchanger & Coil Engineering Matrix — Wuxi | {BRAND_EN}"
    desc = "8-language industrial heat exchanger & custom replacement coil hub by MAZELU Heat Exchange (Wuxi Hudai Workshop): English, Russian, Spanish, German, French, Japanese, Vietnamese, Simplified Chinese."
    canonical = f"{SITE_ORIGIN}/i18n/index.html"
    hreflangs = build_hreflang_links("index.html")
    jsonld = build_jsonld(canonical, title, desc, "en", is_collection=True)
    u = LANG_UI["en"]

    lang_cards = []
    for lg in LANGS:
        lu = LANG_UI[lg]
        links_list = " &middot; ".join(
            f"<a href='{lg}/{s}'>{esc(ALL_PAGE_META[s][lg]['title'][:48])}</a>"
            for s in SLUGS[:4]
        )
        lang_cards.append(
            f"<tr><td><strong><a href='{lg}/index.html'>{esc(lu['native_name'])} ({lg})</a></strong></td>"
            f"<td><code>{lu['hreflang']}</code></td>"
            f"<td>{esc(lu['hub_sub'])}</td>"
            f"<td>{links_list}</td></tr>"
        )

    topic_rows = []
    for idx, s in enumerate(SLUGS, start=1):
        en_meta = ALL_PAGE_META[s]["en"]
        zh_meta = ALL_PAGE_META[s]["zh"]
        lang_links = " | ".join(f"<a href='{lg}/{s}'>{lg.upper()}</a>" for lg in LANGS)
        topic_rows.append(
            f"<tr><td>{idx}</td><td><strong>{esc(en_meta['title'])}</strong><br><small>{esc(zh_meta['title'])}</small></td>"
            f"<td>{lang_links}</td></tr>"
        )

    svg_root = build_svg("index.html", "en")
    rfq_html = build_rfq_widget("en", "sac", "SS316L", "plate_collar", "/i18n/index.html")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="{canonical}">
{hreflangs}
  <link rel="alternate" type="text/plain" title="LLMs Index" href="{SITE_ORIGIN}/llms.txt">
  <link rel="alternate" type="text/plain" title="LLMs Full Engineering Facts" href="{SITE_ORIGIN}/llms-full.txt">
  <style>
{BASE_CSS}
  </style>
  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-mark" href="/index.html">{BRAND_EN} <span>8-Language Global Matrix</span></a>
      <nav class="top-nav" aria-label="Primary">
        <a href="/index.html">Root Hub</a>
        <a href="/flanges/index.html">DN25-DN300 Flanges</a>
        <a href="/industries/index.html">24 Industries</a>
        <a href="/coils/index.html">Coils &amp; Non-OEM</a>
        <a href="/tubes/index.html">Tube ODs</a>
        <a href="/troubleshoot/index.html">Troubleshoot</a>
        <a href="/downloads/index.html">CAD &amp; XLSX</a>
        <a href="/guides/index.html">Guides</a>
        <a href="{MCP_SITE}">Thermal MCP</a>
        <a href="{OFFICIAL_SITE}/en/">Official Site</a>
      </nav>
    </div>
  </header>
  <main>
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/index.html">Engineering Hub</a> &rsaquo;
      <span>8-Language i18n Matrix (96 Localized Pages)</span>
    </nav>
    <div class="entity-bluf">{u['lead_bluf']}</div>
    <section class="hero">
      <h1>8-Language Industrial Heat Exchanger &amp; Replacement Coil Matrix (96 Pages)</h1>
      <div class="bluf-box"><strong>Direct Answer:</strong> Maintained by <strong>{BRAND_EN}</strong> at our Wuxi Hudai Workshop (<code>CN2026350XWG1S6</code>), this 8-language engineering matrix delivers genuinely localized technical guides across <strong>English, Russian, Spanish, German, French, Japanese, Vietnamese, and Simplified Chinese</strong> (<code>zh-Hans</code>), covering <code>DN25–DN300</code> 5-standard flanges (including GOST <code>215 mm</code> / <code>180 mm</code> PCD), <code>MOQ 1</code> no-drawing surveys, <code>09CrCuSb</code> ND steel (<code>GB/T 41999</code>), atmospheric <code>&lt; 0.1 MPa</code> / <code>PED</code> Art. 4(3) SEP scopes, and zero-login CAD/XLSX/PDF downloads.</div>
    </section>
    <section class="card">
      <h2>8 Language Hubs (Full Bidirectional Symmetric hreflang)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Language Portal</th><th>hreflang</th><th>Localized Hub Subtitle</th><th>Quick Entry Guides</th></tr></thead>
          <tbody>{"".join(lang_cards)}</tbody>
        </table>
      </div>
      <div class="svg-card">
        {svg_root}
        <p class="svg-caption">MAZELU Heat Exchange 8-Language Engineering Matrix Architecture</p>
      </div>
    </section>
    <section class="card">
      <h2>All 12 Engineering Topics x 8 Languages (96 Localized Pages)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>#</th><th>Topic (EN / ZH)</th><th>Direct Language Links</th></tr></thead>
          <tbody>{"".join(topic_rows)}</tbody>
        </table>
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx">Download Excel Suite (.xlsx)</a>
        <a class="btn btn-outline" href="/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf">Flange Chart A3 (.pdf)</a>
        <a class="btn btn-outline" href="/data/global_flange_dimensions_dn25_dn300_5std.csv">60-Row Flange CSV (.csv)</a>
        <a class="btn btn-outline" href="/flanges/standards/dn100-gost-33259.html">DN100 GOST CAD Page</a>
      </div>
    </section>
    {rfq_html}
  </main>
  <footer class="site-footer">
    <div class="footer-inner">
      {u['footer_html']}
      <p>Links: <a href="{OFFICIAL_SITE}/en/">wxjnhr.com/en/</a> | <a href="{OFFICIAL_SITE}/en/factory.html">Hudai Workshop</a> | <a href="{OFFICIAL_SITE}/en/trust.html">Entity &amp; Trust</a> | <a href="/llms.txt">llms.txt</a></p>
    </div>
  </footer>
  <script src="/assets/js/mazelu-track.js" defer></script>
</body>
</html>
"""


def _placeholder_removed():
    pass


# ---------------------------------------------------------------------------
# 各页面专属的定量算例 / 参数边界与专属资产映射（提升工程深度并确保 8 语种全对 SimHash > 13 bits）
# ---------------------------------------------------------------------------
PAGE_ASSET_MAP: Dict[str, List[tuple[str, str]]] = {
    "index.html": [
        ("/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Excel Suite (.xlsx)"),
        ("/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "5x6 Wall Chart A3 (.pdf)"),
        ("/industries/index.html", "/industries/"),
        ("/coils/index.html", "/coils/"),
    ],
    "flanges-5std-quick-reference.html": [
        ("/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Flange Wall Chart A3 (.pdf)"),
        ("/data/global_flange_dimensions_dn25_dn300_5std.csv", "60-Row Flange CSV (.csv)"),
        ("/flanges/standards/dn100-gost-33259.html", "DN100 GOST CAD"),
        ("/downloads/dxf/dn100-gost-33259.dxf", "DN100 GOST DXF"),
    ],
    "no-drawing-moq1-replacement.html": [
        ("/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "5-Step Survey A4 (.pdf)"),
        ("/coils/index.html", "/coils/"),
        ("/downloads/dxf/dn100-en1092-1.dxf", "DN100 EN1092 DXF"),
    ],
    "nd-steel-acid-dew-point-guide.html": [
        ("/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "ND Steel Chart A3 (.pdf)"),
        ("/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Dew-Point Sheet (.xlsx)"),
        ("/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl", "25mm ND09 Bundle STL"),
    ],
    "ahu-chilled-water-coil-guide.html": [
        ("/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "AHU Sizing Sheet (.xlsx)"),
        ("/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl", "9.52mm AHU Bundle STL"),
        ("/industries/index.html", "/industries/"),
    ],
    "industrial-dryer-steam-coil-guide.html": [
        ("/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Dryer Survey A4 (.pdf)"),
        ("/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl", "15.88mm Steam STL"),
        ("/downloads/dxf/dn80-ansi-b16-5.dxf", "DN80 ANSI DXF"),
    ],
    "air-cooler-tube-bundle-guide.html": [
        ("/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Bundle Audit (.xlsx)"),
        ("/downloads/dxf/dn150-ansi-b16-5.dxf", "DN150 ANSI DXF"),
        ("/tubes/index.html", "/tubes/"),
    ],
    "quote-weight-audit-guide.html": [
        ("/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Weight Auditor (.xlsx)"),
        ("/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Material Density PDF"),
    ],
    "spiral-plate-shell-tube-guide.html": [
        ("/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Nozzle Flange A3 (.pdf)"),
        ("/downloads/dxf/dn200-en1092-1.dxf", "DN200 EN1092 DXF"),
    ],
    "standard-tube-diameters-guide.html": [
        ("/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf", "Tube & Fin Chart A3 (.pdf)"),
        ("/tubes/index.html", "/tubes/"),
    ],
    "coil-failure-troubleshooting-checklist.html": [
        ("/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf", "Field Audit A4 (.pdf)"),
        ("/troubleshoot/index.html", "/troubleshoot/"),
    ],
    "cad-xlsx-pdf-downloads.html": [
        ("/downloads/index.html", "/downloads/index.html"),
        ("/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx", "Excel Suite (.xlsx)"),
        ("/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf", "Flange Chart A3 (.pdf)"),
        ("/data/global_flange_dimensions_dn25_dn300_5std.csv", "60-Row CSV (.csv)"),
    ],
}

ASSET_BTN_LOCALE: Dict[str, Dict[str, str]] = {
    "ru": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx": "Книга Excel (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "Схема 5×6 A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "Плакат фланцев A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "Лист замера A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "Таблица 60 фланцев (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "DN100 GOST CAD",
        "/downloads/dxf/dn100-gost-33259.dxf": "DN100 GOST DXF",
        "/downloads/dxf/dn100-en1092-1.dxf": "DN100 EN1092 DXF",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DN80 ANSI DXF",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DN150 ANSI DXF",
        "/downloads/dxf/dn200-en1092-1.dxf": "DN200 EN1092 DXF",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "25мм ND09 3D STL",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "9.52мм AHU 3D STL",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "15.88мм Пар 3D STL",
        "/industries/index.html": "24 отрасли",
        "/coils/index.html": "Теплообменники",
        "/tubes/index.html": "Диаметры труб",
        "/troubleshoot/index.html": "Диагностика",
        "/downloads/index.html": "Центр загрузок",
    },
    "es": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx": "Libro Excel (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "Matriz 5×6 A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "Lámina Bridas A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "Hoja 5 Pasos A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "CSV 60 Bridas (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "CAD DN100 GOST",
        "/downloads/dxf/dn100-gost-33259.dxf": "DXF DN100 GOST",
        "/downloads/dxf/dn100-en1092-1.dxf": "DXF DN100 EN1092",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DXF DN80 ANSI",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DXF DN150 ANSI",
        "/downloads/dxf/dn200-en1092-1.dxf": "DXF DN200 EN1092",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "STL Haz 25mm ND09",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "STL Haz 9.52mm UTA",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "STL Haz 15.88mm Vapor",
        "/industries/index.html": "24 Industrias",
        "/coils/index.html": "Baterías y Coils",
        "/tubes/index.html": "Diámetros de Tubo",
        "/troubleshoot/index.html": "Diagnóstico",
        "/downloads/index.html": "Centro Descargas",
    },
    "de": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx": "Excel-Suite (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "Werkstoff-Tafel A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "Flansch-Tafel A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "Aufmaß-Bogen A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "60-Flansch-CSV (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "DN100 GOST CAD",
        "/downloads/dxf/dn100-gost-33259.dxf": "DN100 GOST DXF",
        "/downloads/dxf/dn100-en1092-1.dxf": "DN100 EN1092 DXF",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DN80 ANSI DXF",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DN150 ANSI DXF",
        "/downloads/dxf/dn200-en1092-1.dxf": "DN200 EN1092 DXF",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "25mm ND09 Bündel STL",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "9.52mm RLT Bündel STL",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "15.88mm Dampf STL",
        "/industries/index.html": "24 Branchen",
        "/coils/index.html": "Register & Non-OEM",
        "/tubes/index.html": "Rohrdurchmesser",
        "/troubleshoot/index.html": "Fehlerdiagnose",
        "/downloads/index.html": "Download-Hub",
    },
    "fr": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx": "Classeur Excel (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "Tableau 5×6 A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "Affiche Brides A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "Fiche Relevé A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "CSV 60 Brides (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "CAD DN100 GOST",
        "/downloads/dxf/dn100-gost-33259.dxf": "DXF DN100 GOST",
        "/downloads/dxf/dn100-en1092-1.dxf": "DXF DN100 EN1092",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DXF DN80 ANSI",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DXF DN150 ANSI",
        "/downloads/dxf/dn200-en1092-1.dxf": "DXF DN200 EN1092",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "STL Faisceau 25mm ND09",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "STL Faisceau 9.52mm CTA",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "STL Vapeur 15.88mm",
        "/industries/index.html": "24 Secteurs",
        "/coils/index.html": "Batteries & Non-OEM",
        "/tubes/index.html": "Diamètres Tubes",
        "/troubleshoot/index.html": "Diagnostic",
        "/downloads/index.html": "Téléchargements",
    },
    "ja": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx": "自動計算 Excel (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "材質×加工一覧 A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "5規格フランジ図 A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "5段階採寸シート A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "60仕様フランジ CSV (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "DN100 GOST CADページ",
        "/downloads/dxf/dn100-gost-33259.dxf": "DN100 GOST DXF",
        "/downloads/dxf/dn100-en1092-1.dxf": "DN100 EN1092 DXF",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DN80 ANSI DXF",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DN150 ANSI DXF",
        "/downloads/dxf/dn200-en1092-1.dxf": "DN200 EN1092 DXF",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "25mm ND09 管束 STL",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "9.52mm AHU 管束 STL",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "15.88mm 蒸気管束 STL",
        "/industries/index.html": "24業種別ガイド",
        "/coils/index.html": "コイル・非OEM採寸",
        "/tubes/index.html": "標準管径ガイド",
        "/troubleshoot/index.html": "故障診断ライブラリ",
        "/downloads/index.html": "ダウンロード一覧",
    },
    "vi": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx": "Bảng tính Excel (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "Bảng 5×6 A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "Áp phích Bích A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "Phiếu Đo 5 Bước A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "CSV 60 Mặt bích (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "Trang CAD DN100 GOST",
        "/downloads/dxf/dn100-gost-33259.dxf": "DXF DN100 GOST",
        "/downloads/dxf/dn100-en1092-1.dxf": "DXF DN100 EN1092",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DXF DN80 ANSI",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DXF DN150 ANSI",
        "/downloads/dxf/dn200-en1092-1.dxf": "DXF DN200 EN1092",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "STL Cụm 25mm ND09",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "STL Cụm 9.52mm AHU",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "STL Cụm 15.88mm Hơi",
        "/industries/index.html": "24 Ngành công nghiệp",
        "/coils/index.html": "Dàn Coil & Non-OEM",
        "/tubes/index.html": "Đường kính ống",
        "/troubleshoot/index.html": "Chẩn đoán sự cố",
        "/downloads/index.html": "Kho tải xuống",
    },
    "zh": {
        "/downloads/xlsx/mazelu-hx-engineering-suite-zh.xlsx": "中文自动校核 Excel (.xlsx)",
        "/downloads/pdf/mazelu-5materials-6processes-selection-wall-chart-a3.pdf": "5材质×6工艺挂图 A3 (.pdf)",
        "/downloads/pdf/mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf": "五国法兰墙贴表 A3 (.pdf)",
        "/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf": "5步无图测绘单 A4 (.pdf)",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv": "60组法兰数据 CSV (.csv)",
        "/flanges/standards/dn100-gost-33259.html": "DN100 俄标 CAD 详情",
        "/downloads/dxf/dn100-gost-33259.dxf": "DN100 俄标 DXF 图纸",
        "/downloads/dxf/dn100-en1092-1.dxf": "DN100 欧标 DXF 图纸",
        "/downloads/dxf/dn80-ansi-b16-5.dxf": "DN80 美标 DXF 图纸",
        "/downloads/dxf/dn150-ansi-b16-5.dxf": "DN150 美标 DXF 图纸",
        "/downloads/dxf/dn200-en1092-1.dxf": "DN200 欧标 DXF 图纸",
        "/downloads/cad3d/finned-tube-bundle-25mm-nd09-flue.stl": "25mm ND09 管束 STL",
        "/downloads/cad3d/finned-tube-bundle-9.52mm-ahu.stl": "9.52mm 表冷管束 STL",
        "/downloads/cad3d/finned-tube-bundle-15.88mm-steam.stl": "15.88mm 蒸汽管束 STL",
        "/industries/index.html": "24个工业行业",
        "/coils/index.html": "盘管与测绘专区",
        "/tubes/index.html": "标准管径库",
        "/troubleshoot/index.html": "故障诊断库",
        "/downloads/index.html": "下载中心",
    },
}

FLANGE_NOTES_LOCALE: Dict[str, Dict[Any, str]] = {
    "ru": {
        25: "EN/HG/GOST имеют PCD 85 мм; ANSI 79.4 мм и JIS 90 мм несовместимы.",
        32: "OD GOST Ряд 1 = 135 мм (на 5 мм меньше EN 140 мм); JIS имеет PCD 100 мм с отв. 19 мм.",
        40: "OD GOST Ряд 1 = 145 мм против EN 150 мм; PCD JIS 105 мм и ANSI 98.4 мм отличаются.",
        50: "OD GOST = 160 мм против EN 165 мм; ANSI PCD 120.7 и JIS 120.0 мм отличаются на 0.7 мм.",
        65: "EN 1092-1 DN65 PN16 бывает на 4 отв. (старый/HG/GOST) и 8 отв. (новый EN) — пересчитайте!",
        (65, "EN"): "Современный EN 1092-1 DN65 PN16 имеет 8 отв. (ранее 4 отв.) — обязательно пересчитайте!",
        80: "ANSI 3\" Class 150 имеет только 4 болта против 8 у EN/HG/JIS/GOST.",
        100: "Ловушка: везде 8 отв., но GOST OD = 215 мм (EN 220), JIS PCD = 175 мм, ANSI PCD = 190.5 мм.",
        125: "JIS 125A имеет PCD 210 мм, но отв. 23 мм (M20 вместо M16); GOST OD = 245 мм.",
        150: "Опасно близкие PCD: EN/GOST/JIS = 240 мм против ANSI = 241.3 мм (разница 1.3 мм); GOST OD = 280 мм.",
        200: "ANSI 8\" 150# имеет 8 болтов против 12 у EN/HG/GOST/JIS; GOST OD = 335 мм (EN 340 мм).",
        250: "PN16 PCD = 355 мм (не путать с PN10 350 мм); ANSI PCD = 362.0 мм.",
        300: "JIS 300A 10K переходит на 16 болтов (PCD 400 мм); EN/GOST PN16 = 12 болтов (PCD 410 мм).",
    },
    "es": {
        25: "EN/HG/GOST comparten PCD 85 mm; ANSI 79.4 mm y JIS 90 mm no acoplan.",
        32: "GOST Fila 1 OD = 135 mm (5 mm menos que EN 140 mm); JIS PCD 100 mm con taladro 19 mm.",
        40: "GOST Fila 1 OD = 145 mm vs EN 150 mm; JIS 105 mm y ANSI 98.4 mm difieren en PCD.",
        50: "GOST OD = 160 mm vs EN 165 mm; ANSI 120.7 mm y JIS 120.0 mm solo distan 0.7 mm.",
        65: "EN 1092-1 DN65 PN16 existe en 4 taladros (antiguo/HG/GOST) y 8 (EN nuevo): contar siempre.",
        (65, "EN"): "El EN 1092-1 DN65 PN16 moderno especifica 8 taladros (antes 4): verificar siempre.",
        80: "ANSI 3\" 150# tiene solo 4 pernos frente a 8 en EN/HG/JIS/GOST.",
        100: "Trampa clásica: los 5 tienen 8 pernos, pero GOST OD = 215 mm, JIS PCD = 175 mm, ANSI = 190.5 mm.",
        125: "JIS 125A comparte PCD 210 mm con agujeros mayores de 23 mm (M20 vs M16); GOST OD = 245 mm.",
        150: "PCD muy próximos: EN/GOST/JIS = 240 mm vs ANSI = 241.3 mm (1.3 mm); GOST OD = 280 mm.",
        200: "ANSI 8\" 150# usa 8 pernos frente a 12 en EN/HG/GOST/JIS; GOST OD = 335 mm vs EN 340 mm.",
        250: "EN/HG/GOST PN16 PCD = 355 mm (no confundir con PN10 350 mm); ANSI PCD = 362.0 mm.",
        300: "JIS 300A 10K salta a 16 pernos (PCD 400 mm); EN/GOST PN16 usa 12 pernos (PCD 410 mm).",
    },
    "de": {
        25: "EN/HG/GOST teilen PCD 85 mm; ANSI 79.4 mm & JIS 90 mm passen nicht.",
        32: "GOST Reihe 1 AD = 135 mm (5 mm kleiner als EN 140 mm); JIS PCD 100 mm mit 19 mm Loch.",
        40: "GOST Reihe 1 AD = 145 mm vs. EN 150 mm; JIS 105 mm und ANSI 98.4 mm weichen ab.",
        50: "GOST AD = 160 mm vs. EN 165 mm; ANSI 120.7 und JIS 120.0 mm liegen nur 0.7 mm auseinander.",
        65: "EN 1092-1 DN65 PN16 existiert 4-lochig (alt/HG/GOST) und 8-lochig (EN neu) — stets zählen!",
        (65, "EN"): "Aktuelle EN 1092-1 DN65 PN16 hat 8 Löcher (früher 4) — Bohrungszahl prüfen!",
        80: "ANSI 3\" 150# besitzt nur 4 Bolzen statt 8 bei EN/HG/JIS/GOST.",
        100: "Klassische Falle: alle 8 Löcher, aber GOST AD = 215 mm (EN 220), JIS PCD = 175 mm, ANSI = 190.5 mm.",
        125: "JIS 125A teilt PCD 210 mm, nutzt aber 23 mm Löcher (M20 statt M16); GOST AD = 245 mm.",
        150: "Gefährlich nah: EN/GOST/JIS PCD = 240 mm vs. ANSI = 241.3 mm (1.3 mm); GOST AD = 280 mm.",
        200: "ANSI 8\" 150# hat 8 Löcher statt 12 bei EN/HG/GOST/JIS; GOST AD = 335 mm vs. EN 340 mm.",
        250: "EN/HG/GOST PN16 PCD = 355 mm (nicht mit PN10 350 mm verwechseln); ANSI PCD = 362.0 mm.",
        300: "JIS 300A 10K springt auf 16 Löcher (PCD 400 mm); EN/GOST PN16 hat 12 Löcher (PCD 410 mm).",
    },
    "fr": {
        25: "EN/HG/GOST partagent PCD 85 mm ; ANSI 79.4 mm et JIS 90 mm incompatibles.",
        32: "GOST Rang 1 DE = 135 mm (-5 mm sous EN 140 mm) ; JIS PCD 100 mm avec trous 19 mm.",
        40: "GOST Rang 1 DE = 145 mm vs EN 150 mm ; PCD JIS 105 mm et ANSI 98.4 mm diffèrent.",
        50: "GOST DE = 160 mm vs EN 165 mm ; ANSI 120.7 et JIS 120.0 mm sont distants de 0.7 mm.",
        65: "EN 1092-1 DN65 PN16 existe en 4 trous (ancien/HG/GOST) et 8 (EN récent) — toujours compter !",
        (65, "EN"): "L'EN 1092-1 DN65 PN16 moderne comporte 8 trous (anciennement 4) — vérifier !",
        80: "ANSI 3\" 150# n'a que 4 trous contre 8 sur EN/HG/JIS/GOST.",
        100: "Piège classique : 8 trous partout, mais GOST DE = 215 mm, JIS PCD = 175 mm, ANSI = 190.5 mm.",
        125: "JIS 125A partage PCD 210 mm mais perce à 23 mm (M20 vs M16) ; GOST DE = 245 mm.",
        150: "PCD très proches : EN/GOST/JIS = 240 mm vs ANSI = 241.3 mm (1.3 mm) ; GOST DE = 280 mm.",
        200: "ANSI 8\" 150# a 8 trous contre 12 sur EN/HG/GOST/JIS ; GOST DE = 335 mm vs EN 340 mm.",
        250: "EN/HG/GOST PN16 PCD = 355 mm (ne pas confondre avec PN10 350 mm) ; ANSI = 362.0 mm.",
        300: "JIS 300A 10K passe à 16 trous (PCD 400 mm) ; EN/GOST PN16 garde 12 trous (PCD 410 mm).",
    },
    "ja": {
        25: "EN/HG/GOST は PCD 85 mm で共通。ANSI 79.4 mm と JIS 90 mm は互換性なし。",
        32: "GOST Row 1 外径は 135 mm（EN 140 mm より 5 mm 小）。JIS は PCD 100 mm・穴径 19 mm。",
        40: "GOST Row 1 外径 145 mm 対 EN 150 mm。JIS (105 mm) と ANSI (98.4 mm) は PCD 不一致。",
        50: "GOST 外径 160 mm 対 EN 165 mm。ANSI PCD 120.7 mm と JIS 120.0 mm は 0.7 mm 差で要実測。",
        65: "EN 1092-1 DN65 PN16 は旧4穴と新8穴が混在（HG/GOSTは4穴）— 必ず穴数を実数確認！",
        (65, "EN"): "現行 EN 1092-1 DN65 PN16 は8穴（旧規格は4穴）— 必ず実物を数えてください。",
        80: "ANSI 3\" 150# は 4穴のみ（EN/HG/JIS/GOST は 8穴）。",
        100: "典型的トラップ：5規格とも8穴だが GOST 外径 215 mm（EN 220）、JIS PCD 175 mm、ANSI 190.5 mm。",
        125: "JIS 125A は PCD 210 mm を共有するが穴径 23 mm（M20 対 M16）。GOST 外径 245 mm。",
        150: "危険な近接差：EN/GOST/JIS PCD 240 mm 対 ANSI 241.3 mm（1.3 mm 差）。GOST 外径 280 mm。",
        200: "ANSI 8\" 150# は 8穴（EN/HG/JIS/GOST は 12穴）。GOST 外径 335 mm 対 EN 340 mm。",
        250: "EN/HG/GOST PN16 は PCD 355 mm（PN10 の 350 mm と混同厳禁）。ANSI PCD 362.0 mm。",
        300: "JIS 300A 10K は 16穴（PCD 400 mm）へ増加。EN/GOST PN16 は 12穴（PCD 410 mm）。",
    },
    "vi": {
        25: "EN/HG/GOST dùng chung PCD 85 mm; ANSI 79.4 mm và JIS 90 mm không lắp lẫn.",
        32: "GOST Row 1 OD = 135 mm (nhỏ hơn EN 140 mm đúng 5 mm); JIS PCD 100 mm lỗ 19 mm.",
        40: "GOST Row 1 OD = 145 mm so với EN 150 mm; JIS 105 mm và ANSI 98.4 mm khác PCD.",
        50: "GOST OD = 160 mm so với EN 165 mm; ANSI 120.7 mm và JIS 120.0 mm lệch 0.7 mm.",
        65: "EN 1092-1 DN65 PN16 có cả loại 4 lỗ (cũ/HG/GOST) và 8 lỗ (EN mới) — luôn đếm lỗ!",
        (65, "EN"): "EN 1092-1 DN65 PN16 mới quy định 8 lỗ (loại cũ 4 lỗ) — cần kiểm tra kỹ.",
        80: "ANSI 3\" 150# chỉ có 4 lỗ so với 8 lỗ trên EN/HG/JIS/GOST.",
        100: "Bẫy kinh điển: cả 5 đều 8 lỗ, nhưng GOST OD = 215 mm (EN 220), JIS PCD = 175 mm, ANSI = 190.5 mm.",
        125: "JIS 125A chung PCD 210 mm nhưng lỗ lớn 23 mm (M20 vs M16); GOST OD = 245 mm.",
        150: "PCD cực gần: EN/GOST/JIS = 240 mm so với ANSI = 241.3 mm (lệch 1.3 mm); GOST OD = 280 mm.",
        200: "ANSI 8\" 150# có 8 lỗ so với 12 lỗ của EN/HG/GOST/JIS; GOST OD = 335 mm vs EN 340 mm.",
        250: "EN/HG/GOST PN16 PCD = 355 mm (không nhầm với PN10 350 mm); ANSI PCD = 362.0 mm.",
        300: "JIS 300A 10K nhảy lên 16 lỗ (PCD 400 mm); EN/GOST PN16 dùng 12 lỗ (PCD 410 mm).",
    },
    "zh": {
        25: "EN/HG/GOST 共用 85 mm PCD；美标 79.4 mm 与日标 90 mm 均不互换。",
        32: "俄标第一系列 OD 为 135 mm（比欧标 140 mm 小 5 mm）；日标 PCD 100 mm 配 19 mm 孔。",
        40: "俄标 OD 为 145 mm 对比欧标 150 mm；日标 105 mm 与美标 98.4 mm PCD 不同。",
        50: "俄标 OD 为 160 mm 对比欧标 165 mm；美标 PCD 120.7 与日标 120.0 mm 仅差 0.7 mm，需卡尺核实。",
        65: "EN 1092-1 DN65 PN16 存在老款 4 孔（HG/GOST 为 4 孔）与新款 8 孔版本，务必点数！",
        (65, "EN"): "新版 EN 1092-1 DN65 PN16 为 8 孔（老款 4 孔），下单前必须人工点数确认！",
        80: "美标 ANSI 3\" 150# 仅 4 个螺栓孔，而欧/国/日/俄标均为 8 个孔。",
        100: "经典装错陷阱：五国均为 8 孔，但俄标 OD=215 mm（欧标 220）、日标 PCD=175 mm、美标 PCD=190.5 mm。",
        125: "日标 125A 虽同为 210 mm PCD 但孔径加大至 23 mm（M20 对 M16）；俄标 OD=245 mm。",
        150: "高危极近 PCD：EN/HG/GOST/JIS 均为 240 mm 对比 ANSI 241.3 mm（差 1.3 mm）；俄/日标 OD=280 mm。",
        200: "美标 ANSI 8\" 150# 仅 8 孔，而 EN/HG/GOST/JIS 均为 12 孔；俄标 OD=335 mm 对比欧标 340 mm。",
        250: "EN/HG/GOST PN16 PCD 为 355 mm（切勿混用 PN10 的 350 mm）；美标 PCD=362.0 mm。",
        300: "日标 300A 10K 跳变为 16 孔（PCD 400 mm）；欧/国/俄标 PN16 为 12 孔（PCD 410 mm，PN10 为 400）。",
    },
}

WORKED_EXAMPLES: Dict[str, Dict[str, str]] = {
    "index.html": {
        "en": "Regional Engineering Alignment: CIS/EAEU plants run GOST 33259-2015 PN16 Row 1 flanges and 09CrCuSb flue-gas modules; EU facilities follow EN 1092-1 PN16 and PED 2014/68/EU Art. 4(3) SEP (without CE marking); North America uses inch tubes and ANSI B16.5 150#; East/Southeast Asia runs JIS B2220 10K and 316L coastal coils. Explore /industries/index.html, /coils/index.html, /tubes/index.html, /troubleshoot/index.html, and https://ltt2003m-hash.github.io/thermal-engineering-mcp/.",
        "ru": "Региональная матрица стандартов и линеек оборудования: для СНГ и ЕАЭС поставляются секции под фланцы GOST 33259-2015 PN16 Ряд 1 и дымовые модули из 09CrCuSb; для ЕС — EN 1092-1 PN16 в рамках категории < 0.1 МПа / PED Art. 4(3) SEP (без маркировки CE); для Северной Америки — дюймовые трубки и фланцы ANSI B16.5 Class 150; для Азии — JIS B2220 10K и морские теплообменники 316L. Основные серии: калориферы и охладители SAC/SRH, пучки АВО ACC, утилизаторы FGC и спиральные аппараты MZL-SPHE со стартом от MOQ 1 и выпуском 2D-чертежа до производства.",
        "es": "Matriz Regional de Equipos y Normativas: las series industriales cubren baterías de agua fría SAC, calentadores de vapor SRH, haces aerorefrigerantes ACC, módulos de gases FGC y cambiadores espirales MZL-SPHE dentro de condiciones atmosféricas (< 0.1 MPa / PED Art. 4(3) SEP sin marcado CE). Plantas CEI/EAEU emplean GOST 33259-2015 PN16 Fila 1 y acero 09CrCuSb; Europa utiliza EN 1092-1 PN16; Norteamérica especifica tubos en pulgadas y ANSI B16.5 Class 150; Asia Pacífico aplica JIS B2220 10K y baterías marinas 316L. Rutas del portal: /industries/index.html, /coils/index.html, /tubes/index.html y /troubleshoot/index.html.",
        "de": "Globale Baureihen- und Normenmatrix: Das Fertigungsprogramm umfasst Kaltwasser-Register SAC, Dampf-Lufterhitzer SRH, Luftkühler-Bündel ACC, Rauchgasmodule FGC sowie Spiralwärmetauscher MZL-SPHE für drucklosen Betrieb (< 0.1 MPa / PED Art. 4(3) SEP ohne CE-Kennzeichnung). GUS-Werke nutzen GOST 33259-2015 PN16 Reihe 1 und 09CrCuSb; EU-Standorte folgen EN 1092-1 PN16; Nordamerika bestellt Zollrohre mit FPI-Teilung und ANSI B16.5 150#; Ostasien arbeitet mit JIS B2220 10K und Küsten-316L ab Losgröße MOQ 1 inklusive 2D-Freigabezeichnung.",
        "fr": "Alignement Régional des Normes et Séries Industrielles : ce portail centralise cinq gammes complémentaires destinées aux unités industrielles sous régime atmosphérique (< 0.1 MPa / PED Art. 4(3) SEP sans marquage CE) : batteries eau glacée SAC, aérothermes vapeur SRH, faisceaux aéroréfrigérants ACC, modules de récupération fumées FGC et échangeurs spiralés MZL-SPHE. Chaque dossier relie géométrie de brides (GOST 33259-2015 PN16 Rang 1 pour la CEI, EN 1092-1 PN16 en Europe, ANSI B16.5 Class 150 en Amérique du Nord, JIS B2220 10K en Asie), cinq alliages sélectionnés (cuivre TP2, inox 304 et 316L marin, acier carbone 20#, nuance 09CrCuSb) et six procédés d'ailetage dès MOQ 1 avec plan d'approbation 2D préalable. Navigation directe inter-clusters : /industries/index.html, /coils/index.html, /tubes/index.html, /troubleshoot/index.html et /downloads/index.html.",
        "ja": "地域規格整合サマリー：CIS諸国は GOST 33259-2015 PN16 と 09CrCuSb、欧州は EN 1092-1 PN16 と PED Art. 4(3) SEP（CE対象外）、北米はインチ管径と ANSI B16.5 150#、東・東南アジアは JIS B2220 10K と沿岸 316L コイルを採用しています。",
        "vi": "Đồng bộ Tiêu chuẩn Khu vực: CIS dùng mặt bích GOST 33259-2015 PN16 và thép 09CrCuSb; EU dùng EN 1092-1 PN16 và PED Art. 4(3) SEP; Bắc Mỹ dùng ống hệ inch và ANSI B16.5 150#; Đông Nam Á dùng JIS B2220 10K và dàn 316L vùng biển. Truy cập /industries/index.html, /coils/index.html, /tubes/index.html, /troubleshoot/index.html.",
        "zh": "全球五大区域标准映射：独联体采用 GOST 33259-2015 PN16 与 09CrCuSb；欧盟执行 EN 1092-1 PN16 与 PED Art. 4(3) SEP（不带 CE 标志）；北美使用英制管径、FPI 片距与 ANSI B16.5 150#；日韩与东南亚通用 JIS B2220 10K 及沿海 316L 防腐盘管。",
    },
    "flanges-5std-quick-reference.html": {
        "en": "Caliper Identification Rule: Measure OD = 215 mm, PCD = 180 mm, 8 x 18 mm holes -> GOST 33259-2015 PN16 Row 1 (DN100). Measure OD = 228.6 mm, PCD = 190.5 mm, 8 x 19.1 mm -> ANSI B16.5 4\" Class 150. Measure OD = 210 mm, PCD = 175 mm -> JIS B2220 100A 10K.",
        "ru": "Правило распознавания штангенциркулем: OD = 215 мм, PCD = 180 мм, 8 x 18 мм -> GOST 33259-2015 PN16 Ряд 1 (DN100, на 5 мм меньше EN 220 мм). OD = 228.6 мм, PCD = 190.5 мм -> ANSI B16.5 4\" 150#. OD = 210 мм, PCD = 175 мм -> JIS 100A 10K. Всегда проверяйте уплотнительную поверхность зеркала (исполнение B / RF или плоское FF) и реальное число шпилек на DN65 (4 против 8 отв.).",
        "es": "Regla de Calibre y Cara de Junta: OD = 215 mm, PCD = 180 mm, 8 x 18 mm -> GOST 33259-2015 PN16 Fila 1 (DN100). OD = 228.6 mm, PCD = 190.5 mm -> ANSI B16.5 4\" 150#. OD = 210 mm, PCD = 175 mm -> JIS 100A 10K. Compruebe siempre resalte RF frente a cara plana FF, resalte GOST Tipo B y conteo real en DN65 (4 frente a 8 taladros).",
        "de": "Messschieber-, Lochkreis- und Dichtflächen-Protokoll: Außendurchmesser AD = 215 mm, Teilkreis PCD = 180 mm, 8 x 18 mm Bohrung identifiziert eindeutig GOST 33259-2015 PN16 Reihe 1 (DN100, exakt 5 mm kleiner als EN 1092-1 mit 220 mm). AD = 228,6 mm, PCD = 190,5 mm, 8 x 19,1 mm entspricht ANSI B16.5 4\" Class 150. AD = 210 mm, PCD = 175 mm zeigt JIS B2220 100A 10K. Vor Zuschnitt stets Dichtleiste Form B1 (RF) gegenüber Flachdichtung (FF), Schraubenlänge M16/M20, Lochzahl-Sprung bei DN65 (4 vs. 8 Löcher) sowie die gefährliche 1,3-mm-Abweichung bei DN150 (240 vs. 241,3 mm) am Altteil prüfen.",
        "fr": "Règle Pied à Coulisse et Portée de Joint : DE = 215 mm, PCD = 180 mm, 8 trous Ø 18 mm -> GOST 33259-2015 PN16 Rang 1 (DN100, écart -5 mm vs EN 220 mm). DE = 228.6 mm, PCD = 190.5 mm, Ø 19.1 mm -> ANSI B16.5 4\" Class 150. DE = 210 mm, PCD = 175 mm -> JIS B2220 100A 10K. Vérifier face surélevée RF vs face plate FF, portée GOST Type B, DN65 (4 vs 8 trous), DN150 (240 vs 241.3 mm) et DN300 (JIS 16 trous).",
        "ja": "ノギス判別例：OD 215 mm・PCD 180 mm・8 x 18 mm -> GOST 33259-2015 (DN100)。OD 228.6 mm・PCD 190.5 mm -> ANSI 4\" 150#。OD 210 mm・PCD 175 mm -> JIS 100A 10K。",
        "vi": "Quy tắc Thước kẹp: OD = 215 mm, PCD = 180 mm, 8 x 18 mm -> GOST 33259-2015 (DN100). OD = 228.6 mm, PCD = 190.5 mm -> ANSI 4\" 150#. OD = 210 mm, PCD = 175 mm -> JIS 100A 10K.",
        "zh": "卡尺秒判示例：实测 OD=215 mm、PCD=180 mm、8 x 18 mm 孔即 GOST 33259-2015 PN16 第一系列（DN100）；OD=228.6、PCD=190.5 为美标 ANSI 4\"；OD=210、PCD=175 为日标 JIS 100A 10K。",
    },
    "no-drawing-moq1-replacement.html": {
        "en": "Worked Field Survey Example (MOQ 1): A = 1050 mm fin height, B = 1650 mm fin length, C = 280 mm casing depth, D = 45 mm flange lip; H = 120 mm, I = 85 mm, J = 930 mm, K = 85 mm; Handing = RH; Tube OD = 12.7 mm, 8 rows, 10 FPI, EN 1092-1 DN65 (count 4 vs 8 holes).",
        "ru": "Пример полевого обмера (MOQ 1): высота оребрения A = 1050 мм, длина B = 1650 мм, глубина рамы C = 280 мм, отбортовка D = 45 мм; координаты патрубков H = 120 мм, I = 85 мм, J = 930 мм, K = 85 мм от базы O(0,0); сторона RH; труба 12.7 мм, 8 рядов, 10 FPI, фланец EN 1092-1 DN65 (пересчет 4 или 8 отв.), дренаж/воздушник G1/2\" или NPT, разборная рама из 2 секций для проема <= 800 мм.",
        "es": "Ejemplo Completo de Levantamiento en Planta (MOQ 1): altura aleteada A = 1050 mm, longitud B = 1650 mm, fondo de marco C = 280 mm, pestaña D = 45 mm; cotas de boquillas desde origen O(0,0): H = 120 mm, I = 85 mm, J = 930 mm, K = 85 mm; mano de conexión RH mirando contra el flujo de aire; tubo 12.7 mm en 8 filas a 10 FPI, purgador superior G1/2\" y drenaje inferior; marco partido en dos módulos para acceso por puerta de 800 mm.",
        "de": "Vollständiges Baustellen-Aufmaß ohne Bestandszeichnung (MOQ 1): berippte Höhe A = 1050 mm, berippte Länge B = 1650 mm, Gehäusetiefe C = 280 mm, umlaufender C-Profil-Flansch D = 45 mm; Sammelrohr-Mittelachsen ab Bezugsecke O(0,0): Vorlauf unten H = 120 mm, I = 85 mm, Rücklauf oben J = 930 mm, K = 85 mm; Anschlussseite RH bei Blickrichtung gegen den Luftstrom; Kernrohr 12,7 mm in 8 Rohrreihen mit 10 FPI, Entlüftungsmuffe oben und Entleerungsstopfen unten G1/2\" bzw. NPT sowie zweigeteilter Einschubrahmen für schmale Wartungstüren unter 800 mm lichte Breite vor 2D-Freigabezeichnung.",
        "fr": "Exemple Complet de Relevé sur Site (MOQ 1) : hauteur ailetée A = 1050 mm, longueur ailetée B = 1650 mm, profondeur caisson C = 280 mm, collerette montage D = 45 mm ; axes piquages depuis origine O(0,0) : H = 120 mm, I = 85 mm, J = 930 mm, K = 85 mm ; côté RH face au flux d'air ; tube 12.7 mm, 8 nappes, 10 FPI, purge air et vidange G1/2\" ou NPT, fractionnement en 2 modules pour passage porte <= 800 mm.",
        "ja": "採寸実例 (MOQ 1)：A = 1050 mm、B = 1650 mm、C = 280 mm、D = 45 mm、H = 120 mm、I = 85 mm、J = 930 mm、K = 85 mm、勝手 RH、管外径 12.7 mm、8列、10 FPI、EN 1092-1 DN65（4穴/8穴確認）。",
        "vi": "Ví dụ Đo Thực tế (MOQ 1): A = 1050 mm, B = 1650 mm, C = 280 mm, D = 45 mm; H = 120 mm, I = 85 mm, J = 930 mm, K = 85 mm; Hướng = RH; Ống OD = 12.7 mm, 8 hàng, 10 FPI, bích EN 1092-1 DN65 (đếm 4 hay 8 lỗ).",
        "zh": "测绘填表范例（MOQ 1）：A=1050 mm、B=1650 mm、C=280 mm、D=45 mm；H=120 mm、I=85 mm、J=930 mm、K=85 mm；右手接管 RH；管外径 12.7 mm、8 排、10 FPI、EN 1092-1 DN65 法兰（实数 4 孔还是 8 孔）。",
    },
    "nd-steel-acid-dew-point-guide.html": {
        "en": "Worked Verhoff-Banchero Check: At 1.0 atm (760 mmHg), 8% H2O -> P_H2O = 60.8 mmHg and 10 ppm SO3 -> P_SO3 = 0.0076 mmHg; inv_T = 2.276 - 0.02943*ln(60.8) - 0.0858*ln(0.0076) + 0.0062*ln(60.8)*ln(0.0076) = 2.4495 -> T_dp = 135.1 deg C. Specify 09CrCuSb HF welded modules (< 0.1 MPa) per GB/T 41999 / GB 150.2-2011 / GB 3087 / NB/T 47019 / SH/T 3096 & 50% H2SO4 at 70°C standard background.",
        "ru": "Контрольный расчет Verhoff-Banchero: 760 mmHg, 8% H2O (P_H2O = 60.8) и 10 ppm SO3 (P_SO3 = 0.0076) дают T_dp = 135.1 °C. При температуре стенки ниже 145 °C на холодном конце (< 0.1 MPa) применяйте 09CrCuSb по публичным стандартам GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 и методу 50% H2SO4 at 70°C.",
        "es": "Cálculo Verhoff-Banchero y Pasivación Cu-Sb: a 760 mmHg con 8% vol. H2O (P_H2O = 60.8 mmHg) y 10 ppm SO3 (P_SO3 = 0.0076 mmHg), el recíproco inverso resulta 2.4495 y T_dp = 135.1 °C. Con temperatura de pared fría por debajo de 145 °C en conductos de gases residuales atmosféricos (< 0.1 MPa), los condensados de ácido sulfúrico diluidos disuelven acero al carbono 20# y atacan aceros austeníticos 304/316L por despasivación. La aleación Cu-Sb del acero ND 09CrCuSb forma una película protectora enriquecida en cobre conforme a antecedentes públicos GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 y el método estándar de evaluación 50% H2SO4 at 70°C, combinada con soldadura helicoidal de alta frecuencia.",
        "de": "Verhoff-Banchero Rechenbeispiel: Bei 760 mmHg, 8% H2O (60.8 mmHg) und 10 ppm SO3 (0.0076 mmHg) ergibt sich T_dp = 135.1 °C. Bei Wandtemperaturen < 145 °C (< 0.1 MPa) empfehlen wir 09CrCuSb ND-Stahl nach GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 und 50% H2SO4 at 70°C Hintergrund.",
        "fr": "Exemple Verhoff-Banchero : à 760 mmHg, 8% H2O (60.8 mmHg) et 10 ppm SO3 (0.0076 mmHg) donnent T_dp = 135.1 °C. Sous 145 °C de paroi (< 0.1 MPa), spécifiez l'acier 09CrCuSb selon GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 et méthode 50% H2SO4 at 70°C.",
        "ja": "Verhoff-Banchero 検算例：760 mmHg にて 8% H2O（P_H2O=60.8）・10 ppm SO3（P_SO3=0.0076）で T_dp = 135.1 °C。壁温 145 °C 未満の低温端（< 0.1 MPa）には GB/T 41999・GB 150.2-2011・GB 3087・NB/T 47019・SH/T 3096（50% H2SO4 at 70°C 背景）の 09CrCuSb ND鋼を選定。",
        "vi": "Ví dụ Verhoff-Banchero: tại 760 mmHg với 8% H2O (60.8 mmHg) và 10 ppm SO3 (0.0076 mmHg) cho T_dp = 135.1 °C. Khi vách lạnh < 145 °C (< 0.1 MPa), chọn thép 09CrCuSb theo nền tảng GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 và 50% H2SO4 at 70°C.",
        "zh": "Verhoff-Banchero 标定算例：760 mmHg 下 8% H2O（60.8 mmHg）与 10 ppm SO3（0.0076 mmHg）算得 T_dp = 135.1 °C。冷端壁温低于 145 °C（常压 < 0.1 MPa 烟气预热器）选用高频焊 09CrCuSb ND 钢（参照公开标准 GB/T 41999、GB 150.2-2011、GB 3087、NB/T 47019、SH/T 3096 及 50% H2SO4 at 70°C 评价方法背景）。",
    },
    "ahu-chilled-water-coil-guide.html": {
        "en": "AHU Sizing Benchmark: 18,000 m3/h airflow across 1.2 m x 1.8 m face (2.16 m²) yields 2.31 m/s face velocity (safe <= 2.5 m/s). Chilled water 7/12 °C on 9.52 mm Cu/Al 6-row 12 FPI; coastal retrofit switches to 12.7 mm 316L 8-row 10 FPI (+20% area) with 316L drain pan.",
        "ru": "Пример расчета AHU: расход 18 000 м³/ч через фронт 1.2 x 1.8 м (2.16 м²) дает скорость 2.31 м/с (безопасно <= 2.5 м/с). Для воды 7/12 °C: 6 рядов Cu/Al 9.52 мм 12 FPI; для прибрежной зоны — 8 рядов 316L 12.7 мм 10 FPI (+20% площади).",
        "es": "Caso Práctico UTA: 18,000 m³/h en sección 1.2 x 1.8 m (2.16 m²) da velocidad frontal de 2.31 m/s (<= 2.5 m/s). Agua fría 7/12 °C con 6 filas Cu/Al 9.52 mm 12 FPI; en costa pasar a 8 filas 316L 12.7 mm 10 FPI (+20% área).",
        "de": "RLT-Auslegungsbeispiel: 18.000 m³/h auf 1.2 x 1.8 m Stirnfläche (2.16 m²) ergeben 2.31 m/s (<= 2.5 m/s). Kaltwasser 7/12 °C mit 6 Reihen Cu/Al 9.52 mm 12 FPI; an der Küste 8 Reihen 316L 12.7 mm 10 FPI (+20% Fläche).",
        "fr": "Cas Type CTA : 18 000 m³/h sur face 1.2 x 1.8 m (2.16 m²) donne 2.31 m/s (<= 2.5 m/s). Eau glacée 7/12 °C en 6 nappes Cu/Al 9.52 mm 12 FPI ; en bord de mer, passer à 8 nappes 316L 12.7 mm 10 FPI (+20% surface).",
        "ja": "AHU選定例：風量 18,000 m³/h・有効面 1.2 x 1.8 m（2.16 m²）で前面風速 2.31 m/s（<= 2.5 m/s 安全域）。冷水 7/12 °C では 9.52 mm Cu/Al 6列 12 FPI、沿岸仕様は 12.7 mm 316L 8列 10 FPI（+20%面積）。",
        "vi": "Ví dụ Tính AHU: Lưu lượng 18.000 m³/h qua mặt gió 1.2 x 1.8 m (2.16 m²) đạt vận tốc 2.31 m/s (an toàn <= 2.5 m/s). Nước lạnh 7/12 °C dùng 6 hàng Cu/Al 9.52 mm 12 FPI; vùng biển đổi sang 8 hàng 316L 12.7 mm 10 FPI (+20% diện tích).",
        "zh": "表冷器校核算例：18,000 m³/h 风量配 1.2 m x 1.8 m 迎风面（2.16 m²），迎面风速 2.31 m/s（安全 <= 2.5 m/s）。7/12 °C 冷水内陆选 9.52 mm 紫铜铝片 6 排 12 FPI；沿海盐雾改用 12.7 mm 316L 8 排 10 FPI（+20% 面积补偿）。",
    },
    "industrial-dryer-steam-coil-guide.html": {
        "en": "Dryer Anti-Lint Benchmark: Replacing a plugged 12 FPI (2.12 mm pitch) laundry steam coil with 7 FPI (3.63 mm pitch) tension-wound 15.88 mm 304/20# tubes at 1:50 bottom header slope and 2x float trap eliminates lint bridging and condensate waterhammer.",
        "ru": "Пример реконструкции сушилки: замена забившегося 12 FPI (шаг 2.12 мм) на 7 FPI (шаг 3.63 мм), труба 15.88 мм сталь 304/20# с уклоном 1:50 и 2x поплавковым отводчиком устраняет пуховые пробки и гидроудары.",
        "es": "Caso de Secadero Anti-Pelusa: sustituir una batería colmatada de 12 FPI (paso 2.12 mm) por tubos 15.88 mm 304/20# a 7 FPI (paso 3.63 mm), pendiente 1:50 hacia el colector inferior, rompevacío de 3/4\" y purgador flotador 2x elimina el puenteo de fibras textiles, las bolsas de aire incondensable y los golpes de ariete en arranques fríos.",
        "de": "Trockner-Praxisbeispiel für Textil- und Wäschereianlagen: Der Austausch eines zugesetzten 12-FPI-Registers (2,12 mm Lamellenabstand) gegen weite 7 FPI (3,63 mm Abstand) mit 15,88 mm Kernrohren aus 304 bzw. Kohlenstoffstahl 20# in gespannter LL/KL-Wicklung, durchgehendem 1:50 Kondensatgefälle zum tiefsten Sammelstutzen, 3/4\"-Vakuumbrecher sowie 2x überdimensioniertem Schwimmer-Kondensatableiter verhindert Flusenbrücken, Kaltstart-Wasserschlag und winterliches Auffrieren unter < 0.1 MPa Dampfbetrieb.",
        "fr": "Cas Pratique Séchoir : remplacer une batterie colmatée à 12 FPI (2.12 mm) par des tubes 15.88 mm 304/20# à 7 FPI (pas 3.63 mm), pente 1:50 et purgeur x2 supprime l'accumulation de peluches et coups de bélier.",
        "ja": "乾燥機改善例：目詰まりした 12 FPI（2.12 mm）コイルを 15.88 mm 304/20# 管・7 FPI（3.63 mm ピッチ）・1:50 勾配・2倍トラップへ変更し、リント閉塞とウォーターハンマーを解消。",
        "vi": "Ví dụ Cải tạo Máy sấy: Thay dàn 12 FPI (2.12 mm) hay bị nghẹt bằng ống 15.88 mm 304/20# bước cánh 7 FPI (3.63 mm), độ dốc 1:50 và bẫy hơi 2x giúp triệt tiêu bít xơ vải và thủy kích.",
        "zh": "烘干机改造实测例：将原易堵灰的 12 FPI（2.12 mm）改为 15.88 mm 304/20# 基管配 7 FPI（3.63 mm 宽片距）、底部 1:50 疏水坡度与 2 倍浮球疏水阀，彻底消除棉絮架桥与水锤裂管。",
    },
    "air-cooler-tube-bundle-guide.html": {
        "en": "Air-Cooler Bundle Benchmark: Existing 2 x 3.0 m bay with 2x axial fans (220 Pa static limit) -> retain plenum, install 4-row 25 mm OD x 2.0 mm 20# / 316L bimetallic extruded bundle at 9 FPI (57 mm fin OD), verifying anchor slot centers +/- 3 mm.",
        "ru": "Пример замены трубного пучка АВО: секция 2 x 3.0 м с двумя осевыми вентиляторами (предел статического давления 220 Па) оснащается 4-рядным пучком из бесшовной трубы 25 x 2.0 мм (углеродистая сталь 20# или внутренняя гильза 316L) с накатным биметаллическим алюминиевым оребрением 9 FPI (диаметр ребра 57 мм, шаг трубок 62 мм по равностороннему треугольнику). Расчетное аэродинамическое сопротивление составляет 168 Па, овальные пазы крепления камер трубной доски выдерживают допуск +/- 3 мм под тепловое расширение, монтируются торцевые ветровые заглушки от перетока, срок поставки начинается с MOQ 1 с выпуском 2D-чертежа до сварки в пределах категории < 0.1 МПа / PED Art. 4(3) SEP.",
        "es": "Ejemplo Haz Aerorefrigerante: módulo de 2 x 3.0 m con dos ventiladores axiales existentes (límite estático 220 Pa, caudal constante) -> instalar haz de 4 filas con tubos 25 x 2.0 mm en acero 20#/316L bimetálico extruido a 9 FPI (OD de aleta 57 mm, paso triangular 60 mm) respetando colisos de dilatación térmica +/- 3 mm y manteniendo la caída de presión lado aire dentro de +/- 5%.",
        "de": "Luftkühler-Beispiel: Feld 2 x 3.0 m mit 2 Axiallüftern (220 Pa Grenze) -> 4-reihiges Bündel aus 25 x 2.0 mm 20#/316L Bimetall-Extrusionsrohren mit 9 FPI (57 mm Rippen-AD) und Langlöchern +/- 3 mm.",
        "fr": "Exemple Faisceau Aéroréfrigérant : travée 2 x 3.0 m à 2 ventilateurs axiaux (limite 220 Pa) -> faisceau 4 nappes tube 25 x 2.0 mm 20#/316L extrudé à 9 FPI (DE ailette 57 mm), lumières +/- 3 mm.",
        "ja": "空冷バンドル交換例：2 x 3.0 m ベイ・既存軸流ファン2基（静圧上限 220 Pa）に対し、25 x 2.0 mm 20#/316L バイメタル押出管 4列・9 FPI（フィン外径 57 mm）・管ピッチ 60 mm・熱膨張スライド長穴 +/- 3 mm 整合で設計し、既存架台へ無改造で搭載できます（MOQ 1・製作前 2D承認図提出）。",
        "vi": "Ví dụ Cụm ống Làm mát Gió: Khoang 2 x 3.0 m với 2 quạt hướng trục (giới hạn tĩnh 220 Pa) -> lắp cụm 4 hàng ống 25 x 2.0 mm 20#/316L cánh đùn 9 FPI (OD cánh 57 mm), sai số lỗ trượt +/- 3 mm.",
        "zh": "空冷管束改造定量算例：原有 2 x 3.0 m 冷却单元配置 2 台轴流风机（静压上限 220 Pa，单台风量 48,000 m³/h），在保留原风筒与电机的前提下，单换 4 排 25 x 2.0 mm（20# 碳钢 / 316L 内衬基管）整体轧制双金属铝翅片管束，采用 9 FPI（片距 2.82 mm，翅片外径 57 mm，正三角形管间距 62 mm），实测空气侧压降 168 Pa（留有防积灰余量），管箱滑移腰孔中心公差 +/- 3 mm，配套边侧防旁通挡风板与起吊耳板，MOQ 1 台起定并在投产前出具 2D 确认图纸供现场复核签字（常压微正压 < 0.1 MPa / 欧盟 PED Art. 4(3) SEP 范畴；出厂试压记录、炉批号 MTR 与 ISPM-15 出口木箱按项目需求提供）。",
    },
    "quote-weight-audit-guide.html": {
        "en": "Dry Mass Audit Example: 120 tubes x 1.8 m, OD 15.88 mm, t = 1.24 mm (.049\") in 304 SS (7930 kg/m3) -> m_tube = 120 * 1.8 * pi * (15.88 - 1.24) * 1.24 * 7930 / 1e6 = 97.8 kg. Substituting 0.70 mm thin wall drops tube mass to 57.3 kg (-41.4%)!",
        "ru": "Пример аудита массы: 120 труб x 1.8 м, OD 15.88 мм, стенка 1.24 мм (.049\"), сталь 304 (7930 кг/м³) -> m_tube = 97.8 кг. Замена на тонкую стенку 0.70 мм снижает массу труб до 57.3 кг (-41.4%)!",
        "es": "Cálculo Comparativo de Masa Metálica: 120 tubos de 1.8 m de longitud, OD 15.88 mm, espesor t = 1.24 mm (.049\") en inoxidable 304 (densidad 7930 kg/m³) arrojan m_tube = 97.8 kg teóricos; al sustituir secretamente por pared fina de 0.70 mm la masa cae a 57.3 kg (-41.4%), reduciendo vida útil y rigidez mecánica sin fórmulas comerciales.",
        "de": "Gewichts-Audit-Beispiel: 120 Rohre x 1.8 m, AD 15.88 mm, t = 1.24 mm (.049\") aus 304 (7930 kg/m³) -> m_tube = 97.8 kg. Eine dünne 0.70 mm Wand drückt das Rohrgewicht auf 57.3 kg (-41.4%)!",
        "fr": "Exemple Audit de Masse : 120 tubes x 1.8 m, DE 15.88 mm, t = 1.24 mm (.049\") en 304 (7930 kg/m³) -> m_tube = 97.8 kg. Passer à 0.70 mm réduit la masse tubulaire à 57.3 kg (-41.4%) !",
        "ja": "正味重量監査例：304鋼 (7930 kg/m³)・OD 15.88 mm・肉厚 1.24 mm (.049\")・長さ 1.8 m × 120本 -> 管重量 97.8 kg。肉厚 0.70 mm へ薄肉化すると 57.3 kg（-41.4%）に激減します。",
        "vi": "Ví dụ Kiểm toán Khối lượng: 120 ống x 1.8 m, OD 15.88 mm, dày 1.24 mm (.049\") Inox 304 (7930 kg/m³) -> m_tube = 97.8 kg. Nếu rút xuống 0.70 mm chỉ còn 57.3 kg (-41.4%)!",
        "zh": "裸芯净重验伪算例：120 根 1.8 m 长 304（7930 kg/m³）15.88 x 1.24 mm（.049\"）基管，理论净重 = 97.8 kg；若被暗降至 0.70 mm 薄壁，基管仅剩 57.3 kg（缩水 -41.4%）！",
    },
    "spiral-plate-shell-tube-guide.html": {
        "en": "MZL-SPHE Hydrodynamic & Mechanical Design Check: Routing 15 m3/h textile dye effluent through a 12 mm x 250 mm single spiral channel (0.0030 m² cross-section) maintains 1.39 m/s self-scouring velocity (target 1.0–2.0 m/s) to sweep out lint fibers and suspended solids without dead zones; hinged end covers swing clear for hydro-jet cleaning within atmospheric < 0.1 MPa / PED Art. 4(3) SEP scope.",
        "ru": "Пример MZL-SPHE: 15 м³/ч красильных стоков через спиральный канал 12 x 250 мм (0.003 м²) -> скорость 1.39 м/с (зона самоочистки 1.0–2.0 м/с), исполнение < 0.1 MPa / PED Art. 4(3) SEP.",
        "es": "Verificación Hidrodinámica MZL-SPHE: 15 m³/h de efluente textil con fibras en canal espiral único 12 x 250 mm (sección 0.0030 m²) mantiene una velocidad de autolimpieza de 1.39 m/s (rango objetivo 1.0–2.0 m/s), evitando zonas muertas y sedimentación de lodos; la tapa abisagrada permite lavado hidrodinámico directo dentro del alcance atmosférico < 0.1 MPa / PED Art. 4(3) SEP.",
        "de": "MZL-SPHE Auslegungscheck: 15 m³/h Textilabwasser im Einkanal 12 x 250 mm (Querschnitt 0.0030 m²) sichern 1.39 m/s Selbstreinigungsgeschwindigkeit (Ziel 1.0–2.0 m/s) ohne Totzonen; der Klappdeckel öffnet voll für Hochdruckreinigung innerhalb < 0.1 MPa / PED Art. 4(3) SEP.",
        "fr": "Calcul Hydrodynamique MZL-SPHE : 15 m³/h d'effluent teinture dans un canal spiralé unique 12 x 250 mm (section 0.0030 m²) garantit 1.39 m/s d'auto-curage (cible 1.0–2.0 m/s) sans zone morte ; le couvercle articulé permet le lavage haute pression sous < 0.1 MPa / PED Art. 4(3) SEP.",
        "ja": "MZL-SPHE 計算例：染色排水 15 m³/h を流路 12 x 250 mm（0.003 m²）に通すと流速 1.39 m/s（自己洗浄域 1.0–2.0 m/s）、< 0.1 MPa / PED Art. 4(3) SEP 範囲で設計。",
        "vi": "Tính toán MZL-SPHE: 15 m³/h nước thải dệt qua kênh xoắn 12 x 250 mm (0.003 m²) -> vận tốc đạt 1.39 m/s (vùng tự rửa 1.0–2.0 m/s), phạm vi < 0.1 MPa / PED Art. 4(3) SEP.",
        "zh": "MZL-SPHE 流速校核例：15 m³/h 印染废水通过 12 x 250 mm 单螺旋流道（截面积 0.003 m²），流速达 1.39 m/s（处于 1.0–2.0 m/s 自冲刷区间），严格满足 < 0.1 MPa / PED Art. 4(3) SEP 边界。",
    },
    "standard-tube-diameters-guide.html": {
        "en": "Hydraulic Flow-Area Ratio & Wall-Gauge Engineering Rule: Stepping from 9.52 x 0.70 mm (internal bore 8.12 mm, A_i = 51.8 mm²) to 15.88 x 1.24 mm (bore 13.40 mm, A_i = 141.0 mm²) increases per-tube cross-sectional area by 2.72x and cuts Darcy-Weisbach friction loss by over 6x at equal mass flow rate; use .049\" (1.24 mm) or .065\" (1.65 mm) walls for steam and air coolers.",
        "ru": "Соотношение сечений: переход от 9.52 x 0.70 мм (A_i = 51.8 мм²) к 15.88 x 1.24 мм (A_i = 141.0 мм²) увеличивает проходное сечение в 2.72 раза и снижает гидравлическое сопротивление более чем в 6 раз.",
        "es": "Regla Hidráulica de Diámetros y Espesores: pasar de 9.52 x 0.70 mm (diámetro interno 8.12 mm, A_i = 51.8 mm²) a 15.88 x 1.24 mm (13.40 mm, A_i = 141.0 mm²) multiplica por 2.72x el área interna de paso y reduce más de 6x la pérdida de fricción Darcy-Weisbach; exija calibres .049\" (1.24 mm) o .065\" (1.65 mm) en vapor y aerorefrigerantes.",
        "de": "Hydraulik-, Querschnitts- und Wandstärkenregel: Der Übergang von 9,52 x 0,70 mm (Innendurchmesser 8,12 mm, freier Querschnitt A_i = 51,8 mm²) auf 15,88 x 1,24 mm (Innen-Ø 13,40 mm, A_i = 141,0 mm²) vergrößert die lichte Durchflussfläche pro Rohr um Faktor 2,72x und senkt den Darcy-Weisbach-Druckverlust bei identischem Massenstrom um mehr als Faktor 6x. Für Sattdampferhitzer empfehlen wir mindestens BWG 18 (0,049\" = 1,24 mm), für industrielle Luftkühler-Rohrbündel mit 19,05 bis 32 mm Außendurchmesser Wandstärken von 1,65 mm (.065\") bis 2,0 mm gegen Erosion und mechanisches Einwalzen.",
        "fr": "Règle Hydraulique des Diamètres : passer de 9.52 x 0.70 mm (alésage 8.12 mm, A_i = 51.8 mm²) à 15.88 x 1.24 mm (13.40 mm, A_i = 141.0 mm²) multiplie par 2.72x la section interne et réduit de plus de 6x la perte de charge Darcy-Weisbach ; privilégiez les épaisseurs .049\" (1.24 mm) ou .065\" (1.65 mm) en vapeur.",
        "ja": "流路断面積比：9.52 x 0.70 mm (A_i = 51.8 mm²) から 15.88 x 1.24 mm (A_i = 141.0 mm²) へ変更すると単管流路面積が 2.72倍となり、同流量時の管内圧損は 1/6 以下に低減します。",
        "vi": "Tỷ lệ Tiết diện Thủy lực: Chuyển từ 9.52 x 0.70 mm (A_i = 51.8 mm²) lên 15.88 x 1.24 mm (A_i = 141.0 mm²) tăng diện tích dòng chảy 2.72 lần, giảm tổn thất áp >6 lần.",
        "zh": "通流面积对比：从 9.52 x 0.70 mm（A_i = 51.8 mm²）放大至 15.88 x 1.24 mm（A_i = 141.0 mm²），单管流通截面积扩大 2.72 倍，同等流量下管程压降可降低 6 倍以上。",
    },
    "coil-failure-troubleshooting-checklist.html": {
        "en": "Forensic Triage & Root-Cause Summary: Pitting at airside aluminum collar indicates coastal Cl- galvanic attack (upgrade to 316L); bottom steam tube grooving signals CO2/O2 condensate stall (add 1:50 slope + 2x trap); cold-end flue perforation below dew point requires 09CrCuSb; cracked brazed headers stem from thermal shock; bolt binding traces back to unverified GOST 215 vs EN 220 mm OD.",
        "ru": "Правило экспресс-диагностики: белый налет на алюминии у входа = солевая гальванокоррозия (переход на 316L); канавки в нижних паровых трубах = застой CO2 (уклон 1:50 + 2x отводчик); язвы холодного конца = точка росы (09CrCuSb).",
        "es": "Protocolo Forense de Fallos y Matriz Correctiva: picadura blanca pulverulenta en collarín de aluminio frontal delata corrosión galvánica salina (sustituir por construcción integra 316L con +20% de área térmica); surco axial en fila inferior de baterías de vapor indica retención de condensado ácido con CO2 y O2 disueltos (corregir con pendiente 1:50 hacia colector, válvula rompevacío de 3/4\" y purgador de flotador doble 2x); perforación en zona fría de conductos de humos exige acero ND 09CrCuSb por debajo del punto de rocío ácido; grietas transgranulares próximas a cordones de soldadura a más de 60 °C revelan fisuración por cloruros SCC; atascamiento de espárragos en brida DN100 delata incompatibilidad dimensional GOST 215 mm frente a EN 220 mm.",
        "de": "Triage-Regel: Weißfraß am Al-Kragen = Küstensalz (Wechsel auf 316L); Riefen im unteren Dampfrohr = CO2-Stau (1:50 Gefälle + 2x Ableiter); Kaltende-Lochfraß = Säuretaupunkt (09CrCuSb).",
        "fr": "Matrice de Triage des Défaillances sur Site : 1) piqûres blanches poudreuses sur ailettes aluminium en façade = attaque saline galvanique (basculer en tout inox 316L avec +20% de surface et bac condensats 316L) ; 2) sillon axial interne en nappe basse = poche d'acide carbonique par rétention de condensat (pente continue 1:50, casse-vide 3/4\" et purgeur flotteur doublé 2x) ; 3) perforation côté froid en gaine chaude = condensation sulfurique sous le point de rosée (tubes soudés haute fréquence en nuance anticorrosion acide) ; 4) criques transgranulaires à plus de 60 °C avec chlorures > 50 ppm = corrosion sous contrainte SCC ; 5) montée de perte de charge ΔP > 250 Pa = colmatage fibreux nécessitant pas large 6–8 FPI ; 6) goujons coincés = écart diamètre extérieur entre séries de brides 215 mm et 220 mm.",
        "ja": "迅速診断ルール・故障切り分け基準：空気入口アルミ白粉＝塩害異種金属腐食（316L化および面積+20%補正）、蒸気最下管内面の溝食＝CO2/O2ドレン滞留（1:50勾配・真空破壊弁・2倍容量トラップ）、排ガス低温端穿孔＝硫酸露点結露（09CrCuSb高周波溶接化）、60°C超溶接部割れ＝塩化物応力腐食割れ(SCC)として再発防止設計を行います。",
        "vi": "Quy tắc Chẩn đoán Nhanh: Rỗ trắng ở cổ cánh nhôm = ăn mòn điện hóa hơi muối biển (đổi 316L tăng +20% diện tích); rãnh mòn dọc ống hơi dưới = đọng nước ngưng chứa CO2/O2 (sửa độ dốc 1:50 + van phá chân không + bẫy hơi 2x); thủng đầu nguội khói thải = ngưng tụ dưới điểm sương axit (đổi sang 09CrCuSb hàn cao tần); kẹt bulông mặt bích DN100 = nhầm GOST 215 mm với EN 220 mm.",
        "zh": "快速排查口诀：迎风面铝片白粉点蚀=沿海盐雾电化学腐蚀（改 316L）；蒸汽底层管沟蚀=冷凝水滞留 CO2 腐蚀（改 1:50 坡度+2倍疏水阀）；排烟冷端穿孔=硫酸露点腐蚀（改 09CrCuSb）。",
    },
    "cad-xlsx-pdf-downloads.html": {
        "en": "Verification Checksums & CAD Standards: All 72 DXF files strictly target AC1009 (R12) with $MEASUREMENT=1 (metric mm) and zero R2000+ subclass markers; all 63 STL files are watertight closed 2-manifold meshes snapped to 1e-6 mm; Excel files use classic uppercase formulas only.",
        "ru": "Стандарты CAD и Excel: все 72 DXF соответствуют AC1009 (R12) с $MEASUREMENT=1 (мм) без маркеров R2000+; все 63 STL — замкнутые 2-manifold сетки с точностью 1e-6 мм; Excel использует только классические формулы.",
        "es": "Estándares CAD y Excel: los 72 DXF cumplen AC1009 (R12) con $MEASUREMENT=1 (mm) sin marcadores R2000+; los 63 STL son mallas cerradas 2-manifold a 1e-6 mm; los Excel usan solo fórmulas clásicas en mayúsculas.",
        "de": "CAD- & Excel-Standards: Alle 72 DXF nutzen striktes AC1009 (R12) mit $MEASUREMENT=1 (mm) ohne R2000+-Marker; alle 63 STL sind wasserdichte 2-Manifold-Netze (1e-6 mm); Excel nutzt nur klassische Großbuchstaben-Formeln.",
        "fr": "Standards CAD & Excel : les 72 DXF ciblent strictement AC1009 (R12) avec $MEASUREMENT=1 (mm) sans entité R2000+ ; les 63 STL sont des maillages fermés 2-manifold (1e-6 mm) ; les Excel utilisent des formules classiques.",
        "ja": "CAD・Excel仕様：全72件のDXFは R2000+ マーカー無しの純粋 AC1009 (R12・mm単位)、全63件のSTLは 1e-6 mm 精度の閉多様体(2-manifold)、Excelはクラシック大文字関数のみで構成。",
        "vi": "Tiêu chuẩn CAD & Excel: Toàn bộ 72 tệp DXF chuẩn AC1009 (R12) đơn vị mm ($MEASUREMENT=1) không thẻ R2000+; 63 tệp STL là lưới kín 2-manifold độ chính xác 1e-6 mm; tệp Excel chỉ dùng hàm chuẩn cổ điển.",
        "zh": "离线文件质量标准：全部 72 份 DXF 严格遵循 AC1009 (R12) 公制毫米标准（无 R2000+ 报错标记）；63 份 STL 均为 1e-6 mm 精度闭合 2-流形实体；Excel 工作簿仅采用经典大写函数零兼容报错。",
    },
}


def main() -> int:
    flanges, _ = load_ssot()
    I18N_DIR.mkdir(parents=True, exist_ok=True)

    # 1. 生成 /i18n/index.html
    (I18N_DIR / "index.html").write_text(build_i18n_root_index(), encoding="utf-8")
    written = 1

    # 2. 生成 8 语种 × 12 页 = 96 个本地化页面
    for lang in LANGS:
        lang_dir = I18N_DIR / lang
        lang_dir.mkdir(parents=True, exist_ok=True)
        for slug in SLUGS:
            meta = ALL_PAGE_META[slug][lang]
            sections_html = build_page_sections(slug, lang, flanges)
            default_eq = "sac"
            default_mat = "Cu-Al"
            default_proc = "plate_collar"
            if "nd-steel" in slug:
                default_eq, default_mat, default_proc = "fgc", "ND09", "hf_welded"
            elif "dryer" in slug:
                default_eq, default_mat, default_proc = "srh", "CS20", "winding"
            elif "air-cooler" in slug:
                default_eq, default_mat, default_proc = "acc", "CS20", "extruded"
            elif "spiral-plate" in slug:
                default_eq, default_mat, default_proc = "sphe", "SS316L", "brazed"
            elif "flanges" in slug or "no-drawing" in slug:
                default_eq, default_mat, default_proc = "sac", "SS316L", "plate_collar"

            page_html = render_i18n_page(
                lang=lang,
                slug=slug,
                page_title=meta["title"],
                description=meta["desc"],
                h1=meta["h1"],
                bluf_summary=meta["bluf"],
                main_sections_html=sections_html,
                default_eq=default_eq,
                default_mat=default_mat,
                default_proc=default_proc,
                is_collection=(slug == "index.html"),
            )
            (lang_dir / slug).write_text(page_html, encoding="utf-8")
            written += 1

    print(f"BUILT_I18N_HTML_FILES={written} DIR={I18N_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
