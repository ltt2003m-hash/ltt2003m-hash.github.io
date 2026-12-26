#!/usr/bin/env python3
"""MAZELU Heat Exchange 枢纽站自动化完整性、SVG 几何精度、合规红线、多语言与站外防重门禁测试。

注意：本文件仅使用 Python 3.12 标准库与 pytest，可在 GitHub Actions CI 中独立运行。
"""

import csv
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FLANGES_DIR = ROOT / "flanges"
FLANGES_STD_DIR = FLANGES_DIR / "standards"
GUIDES_DIR = ROOT / "guides"
I18N_DIR = ROOT / "i18n"
INDUSTRIES_DIR = ROOT / "industries"
COILS_DIR = ROOT / "coils"
TUBES_DIR = ROOT / "tubes"
TROUBLESHOOT_DIR = ROOT / "troubleshoot"
DOWNLOADS_DIR = ROOT / "downloads"
PUBLISHING_DIR = ROOT / "publishing_kit"

BASE_URL = "https://ltt2003m-hash.github.io"
HOLDOUT_PROMPTS_PATH = Path(
    r"C:\Users\lshy\.gemini\config\skills\mazelu-geo-engine\references\prompts_24_v2.json"
)

DN_SIZES = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]
CANONICAL_STANDARDS = (
    "HG/T 20592-2009",
    "EN 1092-1",
    "ANSI/ASME B16.5",
    "JIS B2220",
    "GOST 33259-2015",
)
STD_SLUGS = {
    "HG/T 20592-2009": "hgt20592",
    "EN 1092-1": "en1092-1",
    "ANSI/ASME B16.5": "ansi-b16-5",
    "JIS B2220": "jis-b2220",
    "GOST 33259-2015": "gost-33259",
}

ROOT_HTML_FILES = [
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

FLANGE_HTML_FILES = ["flanges/index.html"] + [f"flanges/dn{n}.html" for n in DN_SIZES]

GUIDE_HTML_FILES = [
    "guides/index.html",
    "guides/ru-gost-33259-nd-steel-flue-gas-preheater.html",
    "guides/eu-en1092-ped-sep-replacement-coils.html",
    "guides/coastal-316l-split-coil-ahu-retrofit.html",
    "guides/north-america-inch-fpi-laundry-steam-coils.html",
    "guides/sea-industrial-park-hvac-dryer-coils.html",
    "guides/industrial-coil-metallurgy-and-failure-forensics.html",
]

ALL_BASELINE_HTML_REL = ROOT_HTML_FILES + FLANGE_HTML_FILES + GUIDE_HTML_FILES

COMPANION_REPO_PREFIXES = (
    "/open-hx-studio",
    "/industrial-heat-exchanger-flange-and-survey-kit",
    "/dn100-five-standard-flange-gauge",
    "/ThermalEquip-Bench",
    "/thermal-engineering-mcp",
    "/five-standard-flange-dxf-converter",
    "/nd-steel-acid-dew-point-calculator",
    "/custom-ahu-coil-field-survey-kit",
    "/finned-tube-weight-quote-auditor",
)

I18N_LANG_DIRS = ("en", "ru", "es", "de", "fr", "ja", "vi", "zh")
I18N_HREFLANG_MAP = {
    "en": "en",
    "ru": "ru",
    "es": "es",
    "de": "de",
    "fr": "fr",
    "ja": "ja",
    "vi": "vi",
    "zh": "zh-Hans",
}

CHILD_SITEMAPS = (
    "sitemap-core-and-flanges.xml",
    "sitemap-i18n.xml",
    "sitemap-industries-coils.xml",
    "sitemap-tubes-troubleshoot.xml",
    "sitemap-assets.xml",
    "sitemap-companion-repos.xml",
)

REQUIRED_TROUBLESHOOT_SLUGS = (
    "corrosive-agents-in-condensate.html",
    "stress-corrosion-cracking.html",
    "air-side-plugging.html",
    "tube-side-plugging.html",
)

NON_OEM_DISCLAIMER = "Independent Aftermarket / Non-OEM Field-Survey Dimensional Reference"

BUYER_COLLOQUIAL_TOKENS = (
    "无图", "旧件", "测绘", "替换", "按样", "定制", "漏水", "漏气", "保留风机", "只换",
    "without drawings", "no-drawing", "replacement", "survey", "custom", "handing", "flange",
)

UNIVERSAL_REDLINES = [
    ("within_24h", re.compile(r"within\s*24\s*h", re.I)),
    ("24h_drawing_zh", re.compile(r"24\s*小时内出图")),
    ("100pct_per_unit", re.compile(r"100%\s*per-unit", re.I)),
    ("boiler_economizer_en", re.compile(r"boiler\s+economizer", re.I)),
    ("boiler_economizer_zh", re.compile(r"锅炉省煤器")),
    ("boiler_air_preheater_zh", re.compile(r"锅炉空气预热器")),
    ("pressurized_duty", re.compile(r"pressurized\s+duty", re.I)),
    ("banned_20G", re.compile(r"\b20G\b")),
    ("banned_TA2", re.compile(r"\bTA2\b")),
    ("banned_Q235B", re.compile(r"\bQ235B\b")),
    ("banned_enamel", re.compile(r"搪瓷")),
    ("dead_email_wxmzlkj", re.compile(r"sales@wxmzlkj\.com", re.I)),
    ("dead_email_ru_wxmzlkj", re.compile(r"ru@wxmzlkj\.com", re.I)),
    ("old_domain_ksmzljx", re.compile(r"ksmzljx\.com", re.I)),
    ("ai_price_formula", re.compile(r"Indicative\s+Non-Binding\s+Engineering\s+Budget|alloy\s+multiplier", re.I)),
    ("inflated_badges", re.compile(r"Vision\s*Zero\s*#?9608|UNDRR\s*#?34886|Pledge\s*1%|10\.7910/DVN/ZUXBEU|Rome\s*Call", re.I)),
    ("unverified_scale", re.compile(r"3000\s*[㎡m²]|650\s*\+|7800\s*余?台套")),
]


# ---------------------------------------------------------------------------
# Stdlib HTML / SVG 解析与文本计算辅助函数
# ---------------------------------------------------------------------------


class _DOMNode:
    """轻量级 HTML/SVG DOM 节点，用于 stdlib 解析。"""

    def __init__(self, tag: str, attrs: dict[str, str]):
        self.tag = tag.lower()
        self.attrs = attrs
        self.children: list[_DOMNode] = []
        self.text_parts: list[str] = []

    def full_text(self) -> str:
        parts = list(self.text_parts)
        for ch in self.children:
            parts.append(ch.full_text())
        return " ".join(p for p in parts if p).strip()

    def visible_text(self) -> str:
        if self.tag in ("script", "style", "noscript"):
            return ""
        parts = list(self.text_parts)
        for ch in self.children:
            vt = ch.visible_text()
            if vt:
                parts.append(vt)
        return " ".join(p for p in parts if p).strip()

    def visible_text_without_links(self) -> str:
        if self.tag in ("script", "style", "noscript", "a"):
            return ""
        if "breadcrumb" in self.classes():
            return ""
        parts = list(self.text_parts)
        for ch in self.children:
            vt = ch.visible_text_without_links()
            if vt:
                parts.append(vt)
        return " ".join(p for p in parts if p).strip()

    def iter_nodes(self):
        yield self
        for ch in self.children:
            yield from ch.iter_nodes()

    def classes(self) -> set[str]:
        return set(self.attrs.get("class", "").split())


class _DOMParser(HTMLParser):
    """基于 stdlib HTMLParser 的 HTML5/SVG 结构提取器。"""

    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _DOMNode("document", {})
        self.stack: list[_DOMNode] = [self.root]

    def handle_starttag(self, tag: str, attrs):
        tag_l = tag.lower()
        attr_dict = {k.lower(): (v if v is not None else "") for k, v in attrs}
        node = _DOMNode(tag_l, attr_dict)
        self.stack[-1].children.append(node)
        if tag_l not in self.VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs):
        tag_l = tag.lower()
        attr_dict = {k.lower(): (v if v is not None else "") for k, v in attrs}
        node = _DOMNode(tag_l, attr_dict)
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str):
        tag_l = tag.lower()
        for idx in range(len(self.stack) - 1, 0, -1):
            if self.stack[idx].tag == tag_l:
                del self.stack[idx:]
                break

    def handle_data(self, data: str):
        if data:
            self.stack[-1].text_parts.append(data)


def _discover_html_rel() -> list[str]:
    return sorted(
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*.html")
        if ".git" not in p.parts
    )


def _parse_html(path: Path) -> tuple[str, _DOMNode]:
    text = path.read_text(encoding="utf-8")
    parser = _DOMParser()
    parser.feed(text)
    parser.close()
    return text, parser.root


def _find_first(root: _DOMNode, tag: str) -> _DOMNode | None:
    tag_l = tag.lower()
    for node in root.iter_nodes():
        if node.tag == tag_l:
            return node
    return None


def _find_all(root: _DOMNode, tag: str) -> list[_DOMNode]:
    tag_l = tag.lower()
    return [n for n in root.iter_nodes() if n.tag == tag_l]


def _extract_jsonld_blocks(root: _DOMNode) -> list[dict]:
    blocks = []
    for node in _find_all(root, "script"):
        if node.attrs.get("type", "").strip().lower() == "application/ld+json":
            raw = "".join(node.text_parts).strip()
            blocks.append(json.loads(raw))
    return blocks


def _strip_urls_and_slugs(text: str) -> str:
    cleaned = re.sub(r"https?://[^\s\"'<>)\]]+", "", text)
    cleaned = re.sub(r"mazelu[-_a-z0-9]*", "", cleaned)
    return cleaned


def _find_bare_mazelu(text: str) -> list[str]:
    cleaned = _strip_urls_and_slugs(text)
    return re.findall(r"\bMAZELU\b(?!\s+Heat\s+Exchange)", cleaned)


def _check_redlines(text: str, label: str):
    for rule_id, pat in UNIVERSAL_REDLINES:
        m = pat.search(text)
        assert not m, f"Redline [{rule_id}] hit in {label}: {m.group(0)!r}"


def _check_no_placeholders(visible_text: str, raw_text: str, label: str):
    m_jinja = re.search(r"\{\{\s*[A-Za-z0-9_.-]+\s*\}\}", raw_text)
    assert not m_jinja, f"Template placeholder hit in {label}: {m_jinja.group(0)!r}"
    assert "{{" not in visible_text and "}}" not in visible_text, (
        f"Unrendered template braces in visible text of {label}"
    )
    m_marker = re.search(r"\b(?:TODO|TBD)\b|lorem\s+ipsum", visible_text, re.I if "lorem" in visible_text.lower() else 0)
    assert not m_marker, f"Placeholder token {m_marker.group(0)!r} in {label}"


def _load_blind_queries() -> list[str]:
    if not HOLDOUT_PROMPTS_PATH.is_file():
        return []
    pdata = json.loads(HOLDOUT_PROMPTS_PATH.read_text(encoding="utf-8"))
    return [q["query"] for q in pdata.get("prompts_24", []) if "盲测" in q.get("type", "")]


def _check_jsonld_urls(obj, label: str):
    """递归校验 JSON-LD 中 contentUrl / url / mainEntityOfPage 必须为绝对 https:// URL。"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("contentUrl", "url", "mainEntityOfPage"):
                if isinstance(v, str):
                    assert v.startswith("https://"), (
                        f"Non-canonical JSON-LD {k}={v!r} in {label} (must start with https://)"
                    )
                elif isinstance(v, dict):
                    target = v.get("@id") or v.get("url")
                    assert isinstance(target, str) and target.startswith("https://"), (
                        f"Non-canonical JSON-LD {k}={v!r} in {label}"
                    )
            _check_jsonld_urls(v, label)
    elif isinstance(obj, list):
        for item in obj:
            _check_jsonld_urls(item, label)


def _tokenize_simhash(text: str) -> list[str]:
    """多语言词元化：兼容英文/欧系拉丁/越南语/俄语西里尔、中文双字滑窗、日文假名滑窗。"""
    tokens = re.findall(r"[a-z\u00c0-\u024f\u0400-\u04ff\u1e00-\u1eff0-9_]+", text.lower())
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
        if len(run) == 1:
            tokens.append(run)
        else:
            for i in range(len(run) - 1):
                tokens.append(run[i : i + 2])
    for run in re.findall(r"[\u3040-\u30ff]+", text):
        if len(run) == 1:
            tokens.append(run)
        else:
            for i in range(len(run) - 1):
                tokens.append(run[i : i + 2])
    return tokens


def _simhash64(text: str) -> int:
    vec = [0] * 64
    for tok, weight in Counter(_tokenize_simhash(text)).items():
        digest = hashlib.md5(tok.encode("utf-8")).digest()[:8]
        h = int.from_bytes(digest, "big")
        for bit in range(64):
            vec[bit] += weight if ((h >> bit) & 1) else -weight
    fp = 0
    for bit in range(64):
        if vec[bit] > 0:
            fp |= 1 << bit
    return fp


def _char_3grams(text: str) -> Counter:
    norm = re.sub(r"\s+", "", text.lower())
    return Counter(norm[i : i + 3] for i in range(max(0, len(norm) - 2)))


def _jaccard_3gram(c1: Counter, c2: Counter) -> float:
    s1, s2 = set(c1), set(c2)
    union = s1 | s2
    return (len(s1 & s2) / len(union)) if union else 0.0


def _cosine_3gram(c1: Counter, c2: Counter) -> float:
    dot = sum(v * c2[k] for k, v in c1.items() if k in c2)
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    return (dot / (n1 * n2)) if (n1 and n2) else 0.0


def _resolve_local_url(raw_target: str, source_file: Path, repo_root_resolved: Path) -> Path | None:
    """将站内相对/绝对 URL 解析为本地文件路径；外链或 companion repo 返回 None。"""
    target = raw_target.strip()
    if not target or target.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None

    if target.startswith(("http://", "https://")):
        if target.startswith(BASE_URL + "/"):
            target = "/" + target[len(BASE_URL) + 1 :]
        elif target == BASE_URL:
            target = "/"
        else:
            return None

    clean_path = target.split("#", 1)[0].split("?", 1)[0]
    if not clean_path:
        return None

    if clean_path.startswith("/"):
        if any(
            clean_path == prefix or clean_path.startswith(prefix + "/")
            for prefix in COMPANION_REPO_PREFIXES
        ):
            return None
        sub = clean_path.lstrip("/")
        if not sub or clean_path.endswith("/"):
            resolved = (ROOT / sub / "index.html").resolve()
        else:
            cand = (ROOT / sub).resolve()
            resolved = (cand / "index.html") if cand.is_dir() else cand
    else:
        if clean_path.endswith("/"):
            resolved = (source_file.parent / clean_path / "index.html").resolve()
        else:
            cand = (source_file.parent / clean_path).resolve()
            resolved = (cand / "index.html") if cand.is_dir() else cand

    assert repo_root_resolved == resolved or repo_root_resolved in resolved.parents, (
        f"Internal link escapes repo root from {source_file}: {raw_target!r} -> {resolved}"
    )
    return resolved


# ---------------------------------------------------------------------------
# Suite 1: 60 条法兰记录（JSON + CSV）与 Verhoff-Banchero 酸露点公式校验
# ---------------------------------------------------------------------------


def test_flange_60_records_json_csv_parity_and_anchors():
    json_rows = json.loads((DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8"))
    assert len(json_rows) == 60

    with (DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.csv").open("r", encoding="utf-8", newline="") as fh:
        csv_rows = list(csv.DictReader(fh))
    assert len(csv_rows) == 60

    idx = {(r["dn"], r["standard"]): r for r in json_rows}
    assert len(idx) == 60

    for dn_num in DN_SIZES:
        dn_key = f"DN{dn_num}"
        for std in CANONICAL_STANDARDS:
            assert (dn_key, std) in idx, f"Missing ({dn_key}, {std}) in JSON"

    csv_idx = {(r["dn"], r["standard"]): r for r in csv_rows}
    assert set(csv_idx.keys()) == set(idx.keys())
    for key, jrow in idx.items():
        crow = csv_idx[key]
        assert int(crow["dn_mm"]) == int(jrow["dn_mm"])
        assert crow["nps_inch"] == jrow["nps_inch"]
        assert crow["pressure_class"] == jrow["pressure_class"]
        assert math.isclose(float(crow["od_mm"]), float(jrow["od_mm"]), abs_tol=1e-6)
        assert math.isclose(float(crow["pcd_mm"]), float(jrow["pcd_mm"]), abs_tol=1e-6)
        assert int(crow["bolt_count"]) == int(jrow["bolt_count"])
        assert math.isclose(float(crow["bolt_hole_mm"]), float(jrow["bolt_hole_mm"]), abs_tol=1e-6)

    assert idx[("DN100", "GOST 33259-2015")]["od_mm"] == 215.0
    assert idx[("DN100", "GOST 33259-2015")]["pcd_mm"] == 180.0
    assert idx[("DN100", "EN 1092-1")]["od_mm"] == 220.0
    assert idx[("DN100", "ANSI/ASME B16.5")]["pcd_mm"] == 190.5
    assert idx[("DN100", "JIS B2220")]["pcd_mm"] == 175.0
    assert idx[("DN250", "EN 1092-1")]["pcd_mm"] == 355.0
    assert idx[("DN300", "EN 1092-1")]["pcd_mm"] == 410.0
    assert idx[("DN80", "ANSI/ASME B16.5")]["bolt_count"] == 4
    assert idx[("DN200", "ANSI/ASME B16.5")]["bolt_count"] == 8
    assert idx[("DN300", "JIS B2220")]["bolt_count"] == 16
    assert idx[("DN125", "GOST 33259-2015")]["od_mm"] == 245.0
    assert idx[("DN200", "GOST 33259-2015")]["od_mm"] == 335.0


def test_verhoff_banchero_calibration():
    p_h2o = 0.08 * 760.0
    p_so3 = 10e-6 * 760.0
    inv_t = (
        2.276
        - 0.02943 * math.log(p_h2o)
        - 0.0858 * math.log(p_so3)
        + 0.0062 * math.log(p_h2o) * math.log(p_so3)
    )
    t_c = 1000.0 / inv_t - 273.15
    assert 134.5 <= t_c <= 135.8, f"Unexpected Verhoff-Banchero Tdp: {t_c}"


# ---------------------------------------------------------------------------
# Suite 2: 动态发现全站 HTML 页面（31 基线保留 + 250–350+ 扩展）、元数据、30 秒 RFQ 与 AI 发现文件
# ---------------------------------------------------------------------------


def test_all_html_pages_exist_metadata_and_rfq():
    actual_html = _discover_html_rel()
    actual_set = set(actual_html)
    baseline_set = set(ALL_BASELINE_HTML_REL)

    missing_baseline = sorted(baseline_set - actual_set)
    assert not missing_baseline, f"Baseline 31 HTML pages missing: {missing_baseline}"

    assert 250 <= len(actual_html) <= 400 and len(actual_html) >= 290, (
        f"Expected total static HTML count in 250–350+ (>= 290), got {len(actual_html)}"
    )

    baseline_root_set = set(ROOT_HTML_FILES)
    baseline_strict_set = set(FLANGE_HTML_FILES + GUIDE_HTML_FILES)
    svg_required_prefixes = ("industries/", "coils/", "tubes/", "troubleshoot/", "flanges/standards/")

    for rel in actual_html:
        fp = ROOT / rel
        raw, dom = _parse_html(fp)

        title_node = _find_first(dom, "title")
        assert title_node is not None and title_node.full_text(), f"Missing <title> in {rel}"
        title_text = title_node.full_text()

        h1_nodes = _find_all(dom, "h1")
        assert len(h1_nodes) == 1 and h1_nodes[0].full_text(), (
            f"Expected exactly 1 non-empty <h1> in {rel}, found {len(h1_nodes)}"
        )

        canonical_hrefs = [
            lnk.attrs.get("href", "")
            for lnk in _find_all(dom, "link")
            if "canonical" in lnk.attrs.get("rel", "").lower().split()
        ]
        assert len(canonical_hrefs) == 1, f"Expected 1 canonical link in {rel}, found {canonical_hrefs}"
        if rel == "index.html":
            allowed_canon = {f"{BASE_URL}/", f"{BASE_URL}/index.html"}
        elif rel.endswith("/index.html"):
            dir_part = rel[: -len("index.html")]
            allowed_canon = {f"{BASE_URL}/{dir_part}", f"{BASE_URL}/{rel}"}
        else:
            allowed_canon = {f"{BASE_URL}/{rel}"}
        assert canonical_hrefs[0] in allowed_canon, (
            f"Unexpected canonical in {rel}: {canonical_hrefs[0]!r}"
        )

        assert "sales@wxjnhr.com" in raw, f"Missing sales@wxjnhr.com in {rel}"
        assert "wa.me/8618795613962" in raw or "+86 187 9561 3962" in raw, (
            f"Missing official WhatsApp/phone in {rel}"
        )
        assert not re.search(r"email-protection|\[email\s*&#160;\s*protected\]|\[email\s+protected\]", raw, re.I), (
            f"Cloudflare email obfuscation detected in {rel}"
        )
        m_dbl = re.search(r"&amp;(?:amp|lt|gt|quot);", raw)
        assert not m_dbl, f"Double-escaped HTML entity {m_dbl.group(0)!r} in {rel}"

        if rel in baseline_root_set:
            assert ("2026-12-21" in raw or "2026-12-22" in raw), (
                f"Missing update date 2026-12-21/2026-12-22 in {rel}"
            )
        else:
            assert "2026-12-22" in raw, f"Page {rel} MUST include 2026-12-22"

        main_node = _find_first(dom, "main")
        assert main_node is not None, f"Missing <main> in {rel}"
        main_text = re.sub(r"\s+", " ", main_node.visible_text()).strip()
        _check_no_placeholders(main_text, raw, rel)

        # 全站所有页面 <main> 必须包含 30 秒极速 RFQ 选型生成器交互控件与一键发单入口
        main_hrefs = [a.attrs.get("href", "") for a in _find_all(main_node, "a")]
        assert _find_all(main_node, "select"), f"Missing 30-Sec RFQ <select> inside <main> of {rel}"
        assert _find_all(main_node, "input"), f"Missing 30-Sec RFQ <input> inside <main> of {rel}"
        assert _find_all(main_node, "button"), f"Missing 30-Sec RFQ <button> inside <main> of {rel}"
        assert any("wa.me/8618795613962" in h for h in main_hrefs), (
            f"Missing WhatsApp RFQ link inside <main> of {rel}"
        )
        assert any("mailto:sales@wxjnhr.com" in h for h in main_hrefs), (
            f"Missing mailto:sales@wxjnhr.com RFQ link inside <main> of {rel}"
        )
        assert any("wxjnhr.com" in h for h in main_hrefs), (
            f"Missing official wxjnhr.com anchor inside <main> of {rel}"
        )

        # 扩展页与基线法兰/指南页的严格工业 GEO 门禁
        is_expanded = rel not in baseline_set
        if rel in baseline_strict_set or is_expanded:
            title_low = title_text.lower()
            assert "wuxi" in title_low or "无锡" in title_text, (
                f"Page <title> missing Wuxi/无锡 in {rel}: {title_text!r}"
            )
            assert any(
                k in title_low
                for k in ("heat exchanger", "coil", "flange", "换热器", "盘管", "表冷器", "空冷", "法兰")
            ), f"Page <title> missing category keyword in {rel}: {title_text!r}"
            if is_expanded:
                assert (
                    title_text.endswith("| MAZELU Heat Exchange")
                    or title_text.endswith("| 玛泽路换热")
                ), f"Expanded <title> must end with brand suffix in {rel}: {title_text!r}"

            assert "sales@wxjnhr.com" in main_text, f"Missing plaintext email inside <main> of {rel}"
            assert "+86 187 9561 3962" in main_text, f"Missing plaintext phone inside <main> of {rel}"
            assert "2026-12-22" in main_text, f"Missing visible 2026-12-22 inside <main> of {rel}"
            assert _find_all(main_node, "table"), f"Missing native <table> inside <main> of {rel}"

            assert any(
                ("wxjnhr.com/en/factory.html" in h or "wxjnhr.com/factory.html" in h)
                for h in main_hrefs
            ), f"Missing 1-hop factory link inside <main> of {rel}"
            assert any(
                ("wxjnhr.com/en/trust.html" in h or "wxjnhr.com/trust.html" in h)
                for h in main_hrefs
            ), f"Missing 1-hop trust link inside <main> of {rel}"
            assert any(
                re.search(r"\.(csv|pdf|xlsx|svg|dxf|stl|scad)(?:$|[?#])", h, re.I)
                for h in main_hrefs
            ), f"Missing downloadable engineering asset link inside <main> of {rel}"

            lead_window = main_text[:600]
            assert ("MAZELU Heat Exchange" in lead_window or "玛泽路" in lead_window), (
                f"Missing brand anchor in first 600 chars of <main> in {rel}"
            )
            assert any(loc in lead_window for loc in ("Wuxi", "Hudai", "无锡", "胡埭")), (
                f"Missing Wuxi/Hudai plant anchor in first 600 chars of <main> in {rel}"
            )

            colloquial_scope = f"{title_text} {h1_nodes[0].full_text()} {lead_window}".lower()
            colloquial_hits = [tok for tok in BUYER_COLLOQUIAL_TOKENS if tok in colloquial_scope]
            assert len(colloquial_hits) >= 2, (
                f"Expected >= 2 buyer colloquial tokens in title/h1/lead of {rel}, found {colloquial_hits}"
            )

        # 所有新增扩展页面：正文厚度 >= 1,800 字符、>= 2 个原生 <table>、工程分支内联 <svg>
        if is_expanded:
            assert len(main_text) >= 1800, (
                f"Expanded page <main> visible prose too short ({len(main_text)} < 1800 chars) in {rel}"
            )
            tables = _find_all(main_node, "table")
            assert len(tables) >= 2, (
                f"Expanded page must have >= 2 native <table> inside <main> in {rel}, found {len(tables)}"
            )
            if rel.startswith(svg_required_prefixes) and not rel.endswith("/index.html"):
                assert _find_all(main_node, "svg"), (
                    f"Missing inline <svg> engineering diagram inside <main> of {rel}"
                )


def test_ai_discovery_files_exist():
    for name in [
        ".nojekyll",
        "robots.txt",
        "sitemap.xml",
        "sitemap-index.xml",
        "feed.xml",
        "llms.txt",
        "llms-full.txt",
        "BingSiteAuth.xml",
        "a7f9c4e21b8d40f39e6a2c5b8d1f4a70.txt",
    ]:
        p = ROOT / name
        assert p.is_file(), f"Missing {name}"

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    assert "Content-Signal: search=yes, ai-input=yes, ai-train=yes" in robots
    assert "OAI-SearchBot" in robots and "PerplexityBot" in robots
    assert "Disallow: /publishing_kit/" in robots
    assert f"Sitemap: {BASE_URL}/sitemap-index.xml" in robots
    assert f"Sitemap: {BASE_URL}/thermal-engineering-mcp/sitemap.xml" in robots

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    assert "DN300" in llms_full and "215" in llms_full
    for doc_name, content in (("llms.txt", llms), ("llms-full.txt", llms_full)):
        assert "/flanges/" in content, f"Missing /flanges/ reference in {doc_name}"
        assert "/guides/" in content, f"Missing /guides/ reference in {doc_name}"
        assert "knowledge-graph.jsonld" in content, f"Missing knowledge-graph.jsonld in {doc_name}"
        assert "openapi.json" in content, f"Missing openapi.json in {doc_name}"
        assert "thermal-engineering-mcp" in content, f"Missing thermal-engineering-mcp in {doc_name}"
        assert "GB/T 41999" in content, f"Missing GB/T 41999 in {doc_name}"

    # Root index.html 必须交叉链接 thermal-engineering-mcp 与 /downloads/
    index_raw = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "thermal-engineering-mcp" in index_raw, "index.html missing cross-link to thermal-engineering-mcp"
    assert "/downloads/" in index_raw or "downloads/index.html" in index_raw, "index.html missing /downloads/ link"


# ---------------------------------------------------------------------------
# Suite 3: /flanges/dn{N}.html SVG 几何精度反算 (<= 0.05 mm) 与 9.2px 标题字号门禁
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("dn_num", DN_SIZES)
def test_flange_svg_dimensional_accuracy(dn_num: int):
    flange_rows = json.loads(
        (DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8")
    )
    idx = {(r["dn"], r["standard"]): r for r in flange_rows}
    dn_key = f"DN{dn_num}"

    page_path = FLANGES_DIR / f"dn{dn_num}.html"
    assert page_path.is_file(), f"Missing flange blueprint page: {page_path}"
    _, dom = _parse_html(page_path)

    main_node = _find_first(dom, "main")
    assert main_node is not None, f"Missing <main> in {page_path.name}"

    svgs = [s for s in _find_all(main_node, "svg") if "data-scale" in s.attrs]
    assert len(svgs) == 1, f"Expected 1 scaled blueprint <svg> in {page_path.name}, found {len(svgs)}"
    svg = svgs[0]

    assert svg.attrs.get("data-dn") == dn_key
    scale = float(svg.attrs["data-scale"])
    cx = float(svg.attrs["data-cx"])
    cy = float(svg.attrs["data-cy"])
    assert scale > 0.0

    # 显式校验 SVG 底部说明文字 font-size="9.2" 未被回退
    caption_texts = [
        t for t in _find_all(svg, "text")
        if "True-to-Scale 2D Overlay" in t.full_text()
    ]
    assert len(caption_texts) == 1, f"Missing True-to-Scale SVG caption in {page_path.name}"
    assert caption_texts[0].attrs.get("font-size") == "9.2", (
        f"Expected font-size='9.2' on SVG footer caption in {page_path.name}, got {caption_texts[0].attrs.get('font-size')!r}"
    )

    bore_rings = [c for c in _find_all(svg, "circle") if "bore-ring" in c.classes()]
    assert len(bore_rings) == 1, f"Missing .bore-ring in {page_path.name}"
    bore_d_back = 2.0 * float(bore_rings[0].attrs["r"]) / scale
    assert abs(bore_d_back - dn_num) <= 0.05, (
        f"{dn_key} bore-ring back-projected {bore_d_back:.4f} mm != {dn_num} mm"
    )

    std_groups = [g for g in _find_all(svg, "g") if "flange-std" in g.classes()]
    assert len(std_groups) == 5, (
        f"Expected 5 <g class='flange-std'> groups in {page_path.name}, found {len(std_groups)}"
    )

    seen_stds = set()
    for grp in std_groups:
        std = grp.attrs.get("data-std", "")
        assert std in CANONICAL_STANDARDS, f"Unexpected data-std={std!r} in {page_path.name}"
        assert std not in seen_stds, f"Duplicate data-std={std!r} in {page_path.name}"
        seen_stds.add(std)

        expected = idx[(dn_key, std)]
        circles = _find_all(grp, "circle")

        od_rings = [c for c in circles if "od-ring" in c.classes()]
        pcd_rings = [c for c in circles if "pcd-ring" in c.classes()]
        bolt_holes = [c for c in circles if "bolt-hole" in c.classes()]

        assert len(od_rings) == 1, f"Expected 1 .od-ring for {dn_key}/{std}"
        assert len(pcd_rings) == 1, f"Expected 1 .pcd-ring for {dn_key}/{std}"
        assert len(bolt_holes) == expected["bolt_count"], (
            f"{dn_key}/{std} bolt count {len(bolt_holes)} != {expected['bolt_count']}"
        )

        assert abs(float(od_rings[0].attrs["cx"]) - cx) <= 0.05
        assert abs(float(od_rings[0].attrs["cy"]) - cy) <= 0.05
        od_back = 2.0 * float(od_rings[0].attrs["r"]) / scale
        assert abs(od_back - expected["od_mm"]) <= 0.05, (
            f"{dn_key}/{std} OD back-projected {od_back:.4f} mm != {expected['od_mm']} mm"
        )

        assert abs(float(pcd_rings[0].attrs["cx"]) - cx) <= 0.05
        assert abs(float(pcd_rings[0].attrs["cy"]) - cy) <= 0.05
        pcd_back = 2.0 * float(pcd_rings[0].attrs["r"]) / scale
        assert abs(pcd_back - expected["pcd_mm"]) <= 0.05, (
            f"{dn_key}/{std} PCD back-projected {pcd_back:.4f} mm != {expected['pcd_mm']} mm"
        )

        for hole in bolt_holes:
            hx = float(hole.attrs["cx"])
            hy = float(hole.attrs["cy"])
            hr = float(hole.attrs["r"])
            hole_d_back = 2.0 * hr / scale
            assert abs(hole_d_back - expected["bolt_hole_mm"]) <= 0.05, (
                f"{dn_key}/{std} bolt hole Ø back-projected {hole_d_back:.4f} mm != {expected['bolt_hole_mm']} mm"
            )
            pcd_from_bolt = 2.0 * math.hypot(hx - cx, hy - cy) / scale
            assert abs(pcd_from_bolt - expected["pcd_mm"]) <= 0.05, (
                f"{dn_key}/{std} bolt-center PCD back-projected {pcd_from_bolt:.4f} mm != {expected['pcd_mm']} mm"
            )

    assert seen_stds == set(CANONICAL_STANDARDS)


def test_build_flanges_generator_preserves_caption_font_size():
    gen_path = ROOT / "scripts" / "build_flanges.py"
    assert gen_path.is_file(), "Missing scripts/build_flanges.py"
    gen_text = gen_path.read_text(encoding="utf-8")
    assert 'font-size="9.2"' in gen_text, "scripts/build_flanges.py lost font-size='9.2' SVG caption"


# ---------------------------------------------------------------------------
# Suite 4: Guide 6 六大翅片工艺内联 SVG 图示门禁
# ---------------------------------------------------------------------------


def test_guide6_inline_svg_6_fin_processes():
    guide6 = GUIDES_DIR / "industrial-coil-metallurgy-and-failure-forensics.html"
    assert guide6.is_file(), f"Missing Guide 6: {guide6}"
    raw, dom = _parse_html(guide6)

    main_node = _find_first(dom, "main")
    assert main_node is not None
    svgs = _find_all(main_node, "svg")
    assert svgs, "Guide 6 must contain inline <svg> fin-bonding diagrams inside <main>"

    svg_text_corpus = []
    geom_count = 0
    for svg in svgs:
        svg_text_corpus.append(svg.full_text())
        for node in svg.iter_nodes():
            if node.tag in ("rect", "circle", "path", "line", "polygon", "polyline", "ellipse"):
                geom_count += 1
            for attr_key in ("aria-label", "data-process", "data-fin-process", "id"):
                if attr_key in node.attrs:
                    svg_text_corpus.append(node.attrs[attr_key])

    assert geom_count >= 12, f"Guide 6 SVGs appear trivial (only {geom_count} geometry primitives)"
    combined_svg = " ".join(svg_text_corpus).lower()

    fin_data = json.loads((DATA_DIR / "finned_tube_6_processes_and_5_materials.json").read_text(encoding="utf-8"))
    assert len(fin_data["verified_fin_processes_6"]) == 6

    required_svg_process_patterns = [
        ("winding", r"tension[- ]?wound|l\s*/\s*ll\s*/\s*kl|winding|缠绕"),
        ("plate_collar", r"plate\s*(?:fin|collar)|expanded|collar|套片|胀管"),
        ("embedded_g", r"g[- ]?(?:type|embedded)|embedded|镶嵌"),
        ("extruded", r"bimetallic|extruded|integral\s+rolling|整体轧制|双金属"),
        ("hf_welded", r"hf[- ]?welded|high[- ]?frequency|helical\s+welded|高频焊"),
        ("brazed", r"brazed|钎焊"),
    ]
    for proc_id, pat in required_svg_process_patterns:
        assert re.search(pat, combined_svg, re.I), (
            f"Guide 6 inline <svg> diagrams missing fin process coverage for {proc_id!r}"
        )

    for token in ("09CrCuSb", "316L", "304", "TP2", "20#", "GB 150.2", "GB 3087", "NB/T 47019", "SH/T 3096"):
        assert token in raw, f"Guide 6 missing required metallurgy/standard reference: {token}"


# ---------------------------------------------------------------------------
# Suite 5: JSON-LD、Knowledge Graph (>= 200 nodes) 与 OpenAPI 门禁
# ---------------------------------------------------------------------------


def test_all_html_pages_jsonld_contract():
    actual_html = _discover_html_rel()
    assert actual_html
    for rel in actual_html:
        fp = ROOT / rel
        _, dom = _parse_html(fp)
        blocks = _extract_jsonld_blocks(dom)
        assert blocks, f"Missing <script type='application/ld+json'> in {rel}"

        for idx_b, parsed in enumerate(blocks):
            assert "@graph" in parsed and isinstance(parsed["@graph"], list) and parsed["@graph"], (
                f"JSON-LD block #{idx_b} missing non-empty @graph in {rel}"
            )
            serialized = json.dumps(parsed, ensure_ascii=False)
            assert "parentOrganization" not in serialized, f"parentOrganization forbidden in {rel}"
            assert "subOrganization" not in serialized, f"subOrganization forbidden in {rel}"
            _check_jsonld_urls(parsed, rel)
            bare = _find_bare_mazelu(serialized)
            assert not bare, f"Bare MAZELU in JSON-LD of {rel}: {bare}"


def test_knowledge_graph_jsonld_and_openapi_json():
    kg_path = ROOT / "knowledge-graph.jsonld"
    assert kg_path.is_file(), "Missing knowledge-graph.jsonld"
    kg_raw = kg_path.read_text(encoding="utf-8")
    kg = json.loads(kg_raw)

    assert "@context" in kg
    assert "@graph" in kg and isinstance(kg["@graph"], list) and len(kg["@graph"]) >= 200, (
        f"Expected >= 200 @graph nodes in knowledge-graph.jsonld, found {len(kg.get('@graph', []))}"
    )
    assert "parentOrganization" not in kg_raw and "subOrganization" not in kg_raw
    assert "91320583MA1MKWGX7C" in kg_raw, "Missing Kunshan USCC in knowledge-graph.jsonld"
    assert "91320211MAE9BLQ11B" in kg_raw, "Missing Wuxi USCC in knowledge-graph.jsonld"
    assert "CN2026350XWG1S6" in kg_raw, "Missing Open Supply Hub ID in knowledge-graph.jsonld"
    assert "sales@wxjnhr.com" in kg_raw
    _check_jsonld_urls(kg, "knowledge-graph.jsonld")
    _check_redlines(kg_raw, "knowledge-graph.jsonld")
    assert not _find_bare_mazelu(kg_raw), (
        f"Bare MAZELU in knowledge-graph.jsonld: {_find_bare_mazelu(kg_raw)}"
    )

    oa_path = ROOT / "openapi.json"
    assert oa_path.is_file(), "Missing openapi.json"
    oa_raw = oa_path.read_text(encoding="utf-8")
    oa = json.loads(oa_raw)

    assert str(oa.get("openapi", "")).startswith("3."), f"Invalid openapi version: {oa.get('openapi')!r}"
    assert isinstance(oa.get("info"), dict) and oa["info"].get("title")
    paths = oa.get("paths", {})
    assert isinstance(paths, dict) and paths
    for required_ep in (
        "/data/global_flange_dimensions_dn25_dn300_5std.json",
        "/data/global_flange_dimensions_dn25_dn300_5std.csv",
        "/data/finned_tube_6_processes_and_5_materials.json",
        "/knowledge-graph.jsonld",
        "/feed.xml",
    ):
        assert required_ep in paths, f"Missing endpoint {required_ep} in openapi.json"
    assert any("/downloads/" in p for p in paths), "openapi.json missing /downloads/ paths"
    _check_redlines(oa_raw, "openapi.json")
    assert not _find_bare_mazelu(oa_raw), f"Bare MAZELU in openapi.json: {_find_bare_mazelu(oa_raw)}"


# ---------------------------------------------------------------------------
# Suite 6: 合规红线、禁裸写 MAZELU 与盲测防抄题（Holdout）门禁
# ---------------------------------------------------------------------------


def test_compliance_redlines_bare_mazelu_and_holdout():
    blind_queries = _load_blind_queries()

    site_files: list[Path] = [ROOT / rel for rel in _discover_html_rel()]
    for extra in (
        "knowledge-graph.jsonld",
        "openapi.json",
        "sitemap.xml",
        "sitemap-index.xml",
        "feed.xml",
        "llms.txt",
        "llms-full.txt",
        "robots.txt",
        *CHILD_SITEMAPS,
    ):
        p = ROOT / extra
        if p.is_file():
            site_files.append(p)
    site_files.extend(sorted(DATA_DIR.glob("*.json")))

    for fp in site_files:
        txt = fp.read_text(encoding="utf-8")
        rel = fp.relative_to(ROOT).as_posix()
        _check_redlines(txt, rel)
        bare = _find_bare_mazelu(txt)
        assert not bare, f"Bare MAZELU in {rel}: {bare}"
        for bq in blind_queries:
            assert bq not in txt, f"Holdout blind query leaked verbatim into {rel}: {bq!r}"

    if PUBLISHING_DIR.is_dir():
        for md in sorted(PUBLISHING_DIR.glob("*.md")):
            txt = md.read_text(encoding="utf-8")
            rel = md.relative_to(ROOT).as_posix()
            _check_redlines(txt, rel)
            for bq in blind_queries:
                assert bq not in txt, f"Holdout blind query leaked verbatim into {rel}: {bq!r}"
            if not md.name.startswith(("baijiahao_", "csdn_")):
                bare = _find_bare_mazelu(txt)
                assert not bare, f"Bare MAZELU in {rel}: {bare}"


# ---------------------------------------------------------------------------
# Suite 7: 站内断链、分片 Sitemap（sitemap-index.xml + 6 子图）与 Atom feed.xml 门禁
# ---------------------------------------------------------------------------


def _extract_xml_locs(xml_path: Path) -> list[str]:
    raw = xml_path.read_text(encoding="utf-8")
    assert "{{" not in raw and "}}" not in raw, f"Template braces in {xml_path.name}"
    assert not re.search(r"\b(?:TODO|TBD)\b|lorem\s+ipsum", raw, re.I if "lorem" in raw.lower() else 0), (
        f"Placeholder token in {xml_path.name}"
    )
    tree = ET.fromstring(raw)
    return [
        elem.text.strip()
        for elem in tree.iter()
        if elem.tag.endswith("loc") and elem.text and elem.text.strip()
    ]


def test_no_broken_internal_links_and_sitemaps_feed_valid():
    repo_root_resolved = ROOT.resolve()
    actual_html = _discover_html_rel()

    for rel in actual_html:
        fp = ROOT / rel
        _, dom = _parse_html(fp)

        targets: list[str] = []
        for tag in ("a", "link", "area"):
            for node in _find_all(dom, tag):
                if "href" in node.attrs:
                    targets.append(node.attrs["href"])
        for tag in ("img", "script", "iframe", "source"):
            for node in _find_all(dom, tag):
                if "src" in node.attrs:
                    targets.append(node.attrs["src"])

        for raw_target in targets:
            resolved = _resolve_local_url(raw_target, fp, repo_root_resolved)
            if resolved is None:
                continue
            assert resolved.is_file(), (
                f"Broken internal link in {rel}: {raw_target!r} -> expected file {resolved}"
            )

    # 1. sitemap.xml 校验（保留基线与零死链）
    sitemap_path = ROOT / "sitemap.xml"
    assert sitemap_path.is_file(), "Missing sitemap.xml"
    locs = set(_extract_xml_locs(sitemap_path))
    for loc in locs:
        resolved = _resolve_local_url(loc, sitemap_path, repo_root_resolved)
        if resolved is not None:
            assert resolved.is_file(), f"Dead URL in sitemap.xml: {loc} -> {resolved}"
    for rel in ALL_BASELINE_HTML_REL:
        if rel == "index.html":
            candidates = {f"{BASE_URL}/", f"{BASE_URL}/index.html"}
        elif rel.endswith("/index.html"):
            dir_part = rel[: -len("index.html")]
            candidates = {f"{BASE_URL}/{dir_part}", f"{BASE_URL}/{rel}"}
        else:
            candidates = {f"{BASE_URL}/{rel}"}
        assert locs & candidates, f"Baseline page {rel} missing from sitemap.xml"
    assert f"{BASE_URL}/knowledge-graph.jsonld" in locs
    assert f"{BASE_URL}/openapi.json" in locs

    # 2. sitemap-index.xml + 6 个子 Sitemap 校验
    sm_index_path = ROOT / "sitemap-index.xml"
    assert sm_index_path.is_file(), "Missing sitemap-index.xml"
    index_raw = sm_index_path.read_text(encoding="utf-8")
    assert "{{" not in index_raw and "}}" not in index_raw
    index_tree = ET.fromstring(index_raw)
    assert index_tree.tag.endswith("sitemapindex"), f"Unexpected root tag in sitemap-index.xml: {index_tree.tag}"
    index_locs = set(_extract_xml_locs(sm_index_path))
    expected_child_urls = {f"{BASE_URL}/{name}" for name in CHILD_SITEMAPS}
    assert expected_child_urls <= index_locs, (
        f"sitemap-index.xml missing child sitemaps: {sorted(expected_child_urls - index_locs)}"
    )

    all_child_locs: set[str] = set()
    for sm_name in CHILD_SITEMAPS:
        sm_file = ROOT / sm_name
        assert sm_file.is_file(), f"Missing child sitemap: {sm_name}"
        child_raw = sm_file.read_text(encoding="utf-8")
        child_tree = ET.fromstring(child_raw)
        assert child_tree.tag.endswith("urlset"), f"Unexpected root tag in {sm_name}: {child_tree.tag}"
        child_locs = _extract_xml_locs(sm_file)
        assert child_locs, f"Empty child sitemap: {sm_name}"
        assert len(child_locs) == len(set(child_locs)), f"Duplicate <loc> entries in {sm_name}"
        for loc in child_locs:
            resolved = _resolve_local_url(loc, sm_file, repo_root_resolved)
            if resolved is not None:
                assert resolved.is_file(), f"Dead local URL in {sm_name}: {loc} -> {resolved}"
        all_child_locs.update(child_locs)

    # 验证所有 HTML 页面均被分片 sitemap 收录
    for rel in actual_html:
        if rel == "index.html":
            candidates = {f"{BASE_URL}/", f"{BASE_URL}/index.html"}
        elif rel.endswith("/index.html"):
            dir_part = rel[: -len("index.html")]
            candidates = {f"{BASE_URL}/{dir_part}", f"{BASE_URL}/{rel}"}
        else:
            candidates = {f"{BASE_URL}/{rel}"}
        assert all_child_locs & candidates, f"HTML page {rel} missing from sharded child sitemaps"

    # 验证 8 大伴生仓库首页已在 sitemap-companion-repos.xml 收录
    companion_locs = set(_extract_xml_locs(ROOT / "sitemap-companion-repos.xml"))
    for prefix in COMPANION_REPO_PREFIXES:
        assert f"{BASE_URL}{prefix}/" in companion_locs or f"{BASE_URL}{prefix}" in companion_locs, (
            f"Missing companion repo URL {prefix} in sitemap-companion-repos.xml"
        )

    # 3. feed.xml (Atom 1.0) 校验
    feed_path = ROOT / "feed.xml"
    assert feed_path.is_file(), "Missing feed.xml"
    feed_raw = feed_path.read_text(encoding="utf-8")
    assert "{{" not in feed_raw and "}}" not in feed_raw, "Template braces in feed.xml"
    assert not re.search(r"\b(?:TODO|TBD)\b|lorem\s+ipsum", feed_raw, re.I if "lorem" in feed_raw.lower() else 0)
    feed_tree = ET.fromstring(feed_raw)
    assert feed_tree.tag == "{http://www.w3.org/2005/Atom}feed", (
        f"feed.xml must be Atom 1.0 (<feed xmlns='http://www.w3.org/2005/Atom'>), got {feed_tree.tag}"
    )
    atom_ns = {"a": "http://www.w3.org/2005/Atom"}
    entries = feed_tree.findall("a:entry", atom_ns)
    assert len(entries) >= 10, f"Expected >= 10 Atom <entry> items in feed.xml, found {len(entries)}"
    for idx_e, entry in enumerate(entries):
        title_el = entry.find("a:title", atom_ns)
        id_el = entry.find("a:id", atom_ns)
        upd_el = entry.find("a:updated", atom_ns)
        link_el = entry.find("a:link", atom_ns)
        assert title_el is not None and (title_el.text or "").strip(), f"feed.xml entry #{idx_e} missing title"
        assert id_el is not None and (id_el.text or "").strip(), f"feed.xml entry #{idx_e} missing id"
        assert upd_el is not None and (upd_el.text or "").strip(), f"feed.xml entry #{idx_e} missing updated"
        assert link_el is not None and link_el.attrib.get("href", "").startswith("https://"), (
            f"feed.xml entry #{idx_e} missing https:// link"
        )
        resolved = _resolve_local_url(link_el.attrib["href"], feed_path, repo_root_resolved)
        if resolved is not None:
            assert resolved.is_file(), f"Dead link in feed.xml entry #{idx_e}: {link_el.attrib['href']}"
    _check_redlines(feed_raw, "feed.xml")
    assert not _find_bare_mazelu(feed_raw), f"Bare MAZELU in feed.xml: {_find_bare_mazelu(feed_raw)}"


# ---------------------------------------------------------------------------
# Suite 8: 国内 publishing_kit/ 站外纯技术稿件合规与防重复门禁
# ---------------------------------------------------------------------------


def test_domestic_publishing_kit_dedup_and_offsite():
    assert PUBLISHING_DIR.is_dir(), "Missing publishing_kit/"
    domestic_files = sorted(
        list(PUBLISHING_DIR.glob("baijiahao_*.md")) + list(PUBLISHING_DIR.glob("csdn_*.md"))
    )
    assert len(domestic_files) >= 4, f"Expected >= 4 domestic articles, found {len(domestic_files)}"

    texts: dict[str, str] = {}
    simhashes: dict[str, int] = {}
    grams: dict[str, Counter] = {}

    for fp in domestic_files:
        txt = fp.read_text(encoding="utf-8")
        name = fp.name
        assert not re.search(r"https?://", txt, re.I), f"Offsite URL forbidden in domestic {name}"
        assert "sales@wxjnhr.com" not in txt.lower(), f"Email forbidden in domestic {name}"
        assert not re.search(r"187\s*9561\s*3962", txt), f"Phone forbidden in domestic {name}"
        assert not re.search(
            r"AI\s*辅助整理|AI\s*辅助创作|本文由\s*AI|AI-assisted", txt, re.I
        ), f"AI disclosure forbidden in domestic {name}"
        _check_redlines(txt, f"publishing_kit/{name}")

        texts[name] = txt
        simhashes[name] = _simhash64(txt)
        grams[name] = _char_3grams(txt)

    for a_name, b_name in combinations(sorted(texts.keys()), 2):
        hamming = (simhashes[a_name] ^ simhashes[b_name]).bit_count()
        cos = _cosine_3gram(grams[a_name], grams[b_name])
        jac = _jaccard_3gram(grams[a_name], grams[b_name])
        assert hamming > 20, (
            f"SimHash Hamming distance too low ({hamming} <= 20 bits) between {a_name} and {b_name}"
        )
        assert cos < 0.35, f"3-gram Cosine similarity too high ({cos:.4f} >= 0.35) between {a_name} and {b_name}"
        assert jac < 0.35, f"3-gram Jaccard similarity too high ({jac:.4f} >= 0.35) between {a_name} and {b_name}"


# ---------------------------------------------------------------------------
# Suite 9: 8 语言矩阵双向对称 hreflang、核心术语一致与真本土化门禁
# ---------------------------------------------------------------------------


def test_i18n_symmetric_hreflang_and_localization_parity():
    assert (I18N_DIR / "index.html").is_file(), "Missing i18n/index.html"

    lang_slugs: dict[str, list[str]] = {}
    for lang in I18N_LANG_DIRS:
        ldir = I18N_DIR / lang
        assert ldir.is_dir(), f"Missing i18n/{lang}/"
        pages = sorted(p.name for p in ldir.glob("*.html"))
        assert len(pages) == 12, f"Expected 12 pages in i18n/{lang}/, found {len(pages)}"
        lang_slugs[lang] = pages

    ref_slugs = lang_slugs["en"]
    for lang in I18N_LANG_DIRS:
        assert lang_slugs[lang] == ref_slugs, (
            f"Slug mismatch between i18n/en and i18n/{lang}: {set(ref_slugs) ^ set(lang_slugs[lang])}"
        )

    expected_hreflangs = set(I18N_HREFLANG_MAP.values()) | {"x-default"}
    en_h1_by_slug: dict[str, str] = {}
    en_th_by_slug: dict[str, tuple[str, ...]] = {}

    for slug in ref_slugs:
        _, en_dom = _parse_html(I18N_DIR / "en" / slug)
        en_h1_by_slug[slug] = _find_first(en_dom, "h1").full_text().strip()
        en_main = _find_first(en_dom, "main")
        en_th_by_slug[slug] = tuple(th.full_text().strip() for th in _find_all(en_main, "th"))

    cluster_corpus: dict[str, str] = {}
    for lang in I18N_LANG_DIRS:
        expected_html_lang = "zh-Hans" if lang == "zh" else lang
        texts_for_lang: list[str] = []

        for slug in ref_slugs:
            fp = I18N_DIR / lang / slug
            raw, dom = _parse_html(fp)
            html_node = _find_first(dom, "html")
            assert html_node is not None
            actual_html_lang = html_node.attrs.get("lang", "")
            assert actual_html_lang.lower().startswith(expected_html_lang.lower()[:2]), (
                f"Unexpected <html lang={actual_html_lang!r}> in i18n/{lang}/{slug}"
            )

            # 双向对称 hreflang 校验
            alternates: dict[str, str] = {}
            for lnk in _find_all(dom, "link"):
                rels = lnk.attrs.get("rel", "").lower().split()
                if "alternate" in rels and "hreflang" in lnk.attrs:
                    alternates[lnk.attrs["hreflang"]] = lnk.attrs.get("href", "")
            assert set(alternates.keys()) >= expected_hreflangs, (
                f"Missing hreflang keys in i18n/{lang}/{slug}: {sorted(expected_hreflangs - set(alternates.keys()))}"
            )
            for ldir, hcode in I18N_HREFLANG_MAP.items():
                expected_url = f"{BASE_URL}/i18n/{ldir}/{slug}"
                assert alternates.get(hcode) == expected_url, (
                    f"Broken hreflang[{hcode}] in i18n/{lang}/{slug}: {alternates.get(hcode)!r} != {expected_url!r}"
                )
            assert alternates.get("x-default") == f"{BASE_URL}/i18n/en/{slug}", (
                f"x-default must point to EN in i18n/{lang}/{slug}: {alternates.get('x-default')!r}"
            )

            main_node = _find_first(dom, "main")
            vis_main = re.sub(r"\s+", " ", main_node.visible_text()).strip()
            texts_for_lang.append(vis_main)

            # 真本土化校验（非英文假翻）
            if lang != "en":
                h1_txt = _find_first(dom, "h1").full_text().strip()
                assert h1_txt != en_h1_by_slug[slug], (
                    f"Non-English page i18n/{lang}/{slug} has untranslated EN <h1>"
                )
                ths = tuple(th.full_text().strip() for th in _find_all(main_node, "th"))
                assert ths != en_th_by_slug[slug], (
                    f"Non-English page i18n/{lang}/{slug} has untranslated EN table headers"
                )

                if lang == "ru":
                    assert len(re.findall(r"[\u0400-\u04FF]", vis_main)) >= 120, (
                        f"Insufficient Russian Cyrillic text in i18n/ru/{slug}"
                    )
                elif lang == "ja":
                    assert len(re.findall(r"[\u3040-\u309F\u30A0-\u30FF]", vis_main)) >= 60, (
                        f"Insufficient Japanese Kana text in i18n/ja/{slug}"
                    )
                elif lang == "zh":
                    assert len(re.findall(r"[\u4E00-\u9FFF]", vis_main)) >= 150, (
                        f"Insufficient Chinese CJK text in i18n/zh/{slug}"
                    )
                elif lang == "vi":
                    assert len(re.findall(r"[ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]", vis_main)) >= 30, (
                        f"Insufficient Vietnamese diacritic text in i18n/vi/{slug}"
                    )
                elif lang == "es":
                    assert len(re.findall(r"[áéíóúüñ¿¡]", vis_main, re.I)) >= 12, (
                        f"Insufficient Spanish diacritic text in i18n/es/{slug}"
                    )
                    assert re.search(r"intercambiador|brida|serpent[ií]n|acero|especificaci[oó]n", vis_main, re.I), (
                        f"Missing Spanish domain vocabulary in i18n/es/{slug}"
                    )
                elif lang == "de":
                    assert len(re.findall(r"[äöüß]", vis_main, re.I)) >= 10, (
                        f"Insufficient German diacritic text in i18n/de/{slug}"
                    )
                    assert re.search(r"w[aä]rmetauscher|flansch|register|stahl|auslegung", vis_main, re.I), (
                        f"Missing German domain vocabulary in i18n/de/{slug}"
                    )
                elif lang == "fr":
                    assert len(re.findall(r"[àâçéèêëîïôùûüÿœ]", vis_main, re.I)) >= 12, (
                        f"Insufficient French diacritic text in i18n/fr/{slug}"
                    )
                    assert re.search(r"[eé]changeur|bride|batterie|acier|sp[eé]cification", vis_main, re.I), (
                        f"Missing French domain vocabulary in i18n/fr/{slug}"
                    )

        cluster_corpus[lang] = " ".join(texts_for_lang)

    # 8 语言工程数字/核心术语一致性校验
    required_literals = (
        "215", "180", "9.52", "12.7", "15.88", "09CrCuSb",
        "GB/T 41999", "sales@wxjnhr.com", "+86 187 9561 3962", "MOQ 1", "PED",
    )
    for lang, corpus in cluster_corpus.items():
        for tok in required_literals:
            assert tok in corpus, f"i18n/{lang}/ cluster missing core engineering token {tok!r}"
        assert re.search(r"<\s*0\.1\s*MPa", corpus), (
            f"i18n/{lang}/ cluster missing '< 0.1 MPa' pressure-scope anchor"
        )


# ---------------------------------------------------------------------------
# Suite 10: 行业/盘管/管径/故障/单标准法兰/下载中心与 Non-OEM 声明门禁
# ---------------------------------------------------------------------------


def test_clusters_non_oem_and_troubleshoot_coverage():
    # 1. /industries/ (>= 25) + 材质表 Primary/highlight-row/Avoid 回归 & 翅片工艺表 highlight-row 校验
    ind_files = sorted(INDUSTRIES_DIR.glob("*.html")) if INDUSTRIES_DIR.is_dir() else []
    ind_pages = [p.name for p in ind_files]
    assert "index.html" in ind_pages and len(ind_pages) >= 25, (
        f"Expected >= 25 pages in /industries/, found {len(ind_pages)}"
    )
    mat_groups = (
        ("Cu-Al", "TP2", "Copper"),
        ("SS304", "304"),
        ("SS316L", "316L"),
        ("CS20", "20#", "Carbon Steel"),
        ("ND09", "09CrCuSb", "ND Steel"),
    )
    for ip in ind_files:
        if ip.name == "index.html":
            continue
        _, idom = _parse_html(ip)
        imain = _find_first(idom, "main")
        assert imain is not None
        bluf_divs = [d for d in _find_all(imain, "div") if "bluf-box" in d.classes()]
        bluf_txt = bluf_divs[0].full_text() if bluf_divs else imain.visible_text()[:600]
        m_base = re.search(r"Baseline\s+at\s+MAZELU\s+Heat\s+Exchange\s*:\s*([^+]+)\+", bluf_txt, re.I)
        bluf_mat_str = m_base.group(1).strip() if m_base else bluf_txt
        matched_mat_group = next(
            (grp for grp in mat_groups if any(tok.lower() in bluf_mat_str.lower() for tok in grp)),
            None,
        )
        assert matched_mat_group is not None, (
            f"Could not identify primary material in BLUF of industries/{ip.name}: {bluf_mat_str!r}"
        )

        tables = _find_all(imain, "table")
        mat_tables = [
            tb for tb in tables
            if any(th.full_text().strip() == "Alloy" for th in _find_all(tb, "th"))
        ]
        proc_tables = [
            tb for tb in tables
            if any(th.full_text().strip() == "Process" for th in _find_all(tb, "th"))
        ]
        assert len(mat_tables) == 1, f"Expected 1 Alloy material table in industries/{ip.name}"
        assert len(proc_tables) == 1, f"Expected 1 Process table in industries/{ip.name}"

        mat_tbody = _find_first(mat_tables[0], "tbody") or mat_tables[0]
        mat_rows = [tr for tr in _find_all(mat_tbody, "tr") if _find_all(tr, "td")]
        primary_rows = [tr for tr in mat_rows if re.search(r"\bPrimary\b", tr.full_text())]
        mat_hi_rows = [tr for tr in mat_rows if "highlight-row" in tr.classes()]
        assert len(primary_rows) == 1, (
            f"Expected exactly 1 'Primary' badge in Alloy table of industries/{ip.name}, found {len(primary_rows)}"
        )
        assert len(mat_hi_rows) == 1 and mat_hi_rows[0] is primary_rows[0], (
            f"Expected exactly 1 'highlight-row' matching Primary row in Alloy table of industries/{ip.name}"
        )
        primary_row_txt = primary_rows[0].full_text()
        assert not re.search(r"\bAvoid\b", primary_row_txt), (
            f"Primary material row must not have 'Avoid' badge in industries/{ip.name}"
        )
        assert any(tok.lower() in primary_row_txt.lower() for tok in matched_mat_group), (
            f"Primary row {primary_row_txt!r} does not match BLUF material {matched_mat_group} in industries/{ip.name}"
        )
        for tr in mat_rows:
            rt = tr.full_text()
            if any(tok.lower() in rt.lower() for tok in matched_mat_group):
                assert not re.search(r"\bAvoid\b", rt), (
                    f"BLUF primary material {matched_mat_group} marked 'Avoid' in industries/{ip.name}: {rt!r}"
                )

        proc_tbody = _find_first(proc_tables[0], "tbody") or proc_tables[0]
        proc_rows = [tr for tr in _find_all(proc_tbody, "tr") if _find_all(tr, "td")]
        proc_hi_rows = [tr for tr in proc_rows if "highlight-row" in tr.classes()]
        assert len(proc_hi_rows) == 1, (
            f"Expected exactly 1 'highlight-row' in Process table of industries/{ip.name}, found {len(proc_hi_rows)}"
        )

    # 2. /coils/ (>= 38) + Non-OEM 声明强制检查 (>= 12 非原厂测绘页)
    coil_files = sorted(COILS_DIR.glob("*.html")) if COILS_DIR.is_dir() else []
    coil_names = [p.name for p in coil_files]
    assert "index.html" in coil_names and len(coil_files) >= 38, (
        f"Expected >= 38 pages in /coils/, found {len(coil_files)}"
    )
    non_oem_count = 0
    for cp in coil_files:
        txt, dom = _parse_html(cp)
        title_node = _find_first(dom, "title")
        h1_node = _find_first(dom, "h1")
        main_node = _find_first(dom, "main")
        title_txt = title_node.full_text() if title_node else ""
        h1_txt = h1_node.full_text() if h1_node else ""
        main_no_links = main_node.visible_text_without_links() if main_node else ""
        main_vis = main_node.visible_text() if main_node else ""

        if cp.name != "index.html" and NON_OEM_DISCLAIMER in main_vis:
            non_oem_count += 1

        is_non_oem_survey = cp.name.startswith("non-oem-") or bool(
            re.search(
                r"aftermarket|non-oem|casing\s+envelope|field-survey\s+dimensional",
                f"{title_txt} {h1_txt} {main_no_links}",
                re.I,
            )
        )
        if is_non_oem_survey:
            assert NON_OEM_DISCLAIMER in main_vis, (
                f"Coils survey/aftermarket page {cp.name} missing mandatory Non-OEM disclaimer"
            )
            assert not re.search(
                r"authorized\s+oem|oem\s+authorized|official\s+oem\s+partner",
                f"{title_txt} {h1_txt} {main_vis}",
                re.I,
            ), f"Non-OEM page {cp.name} must never claim OEM authorization"
    assert non_oem_count >= 12, (
        f"Expected >= 12 Non-OEM survey pages under /coils/ with exact disclaimer, found {non_oem_count}"
    )

    # 3. /tubes/ (>= 14)
    tube_files = sorted(TUBES_DIR.glob("*.html")) if TUBES_DIR.is_dir() else []
    assert any(p.name == "index.html" for p in tube_files) and len(tube_files) >= 14, (
        f"Expected >= 14 pages in /tubes/, found {len(tube_files)}"
    )
    tubes_corpus = " ".join(p.read_text(encoding="utf-8") for p in tube_files)
    for od in ("9.52", "12.7", "15.88", "19.05", "25", "32", "38"):
        assert od in tubes_corpus, f"/tubes/ cluster missing standard tube OD {od} mm"

    # 4. /troubleshoot/ (>= 31) 与必含 4 个故障法医排查案例
    ts_files = sorted(TROUBLESHOOT_DIR.glob("*.html")) if TROUBLESHOOT_DIR.is_dir() else []
    ts_names = {p.name for p in ts_files}
    assert "index.html" in ts_names and len(ts_files) >= 31, (
        f"Expected >= 31 pages in /troubleshoot/, found {len(ts_files)}"
    )
    for req_slug in REQUIRED_TROUBLESHOOT_SLUGS:
        assert req_slug in ts_names, f"Missing required troubleshoot forensic case: {req_slug}"

    # 5. /flanges/standards/ (index.html + 60 单标准页面 = 61) 与 /downloads/index.html
    std_index = FLANGES_STD_DIR / "index.html"
    assert std_index.is_file(), "Missing /flanges/standards/index.html"
    assert "mm mm" not in std_index.read_text(encoding="utf-8"), "Duplicate unit 'mm mm' in flanges/standards/index.html"
    expected_std_pages = {
        f"dn{dn}-{slug}.html" for dn in DN_SIZES for slug in STD_SLUGS.values()
    }
    actual_std_pages = {p.name for p in FLANGES_STD_DIR.glob("*.html") if p.name != "index.html"}
    assert actual_std_pages == expected_std_pages, (
        f"Flange standards page mismatch. Missing: {sorted(expected_std_pages - actual_std_pages)}"
    )
    for pname in sorted(expected_std_pages):
        txt = (FLANGES_STD_DIR / pname).read_text(encoding="utf-8")
        assert "mm mm" not in txt, f"Duplicate unit 'mm mm' in flanges/standards/{pname}"
        stem = pname[:-5]
        assert f"{stem}.dxf" in txt, f"{pname} missing .dxf download link"
        assert f"{stem}.stl" in txt, f"{pname} missing .stl download link"
        assert f"{stem}.scad" in txt, f"{pname} missing .scad download link"
        for cad_tok in ("AutoCAD", "FreeCAD", "SolidWorks", "GrabCAD", "TraceParts", "3D ContentCentral", "CN2026350XWG1S6"):
            assert cad_tok in txt, f"{pname} missing CAD directory/interoperability token {cad_tok!r}"

    dl_index = DOWNLOADS_DIR / "index.html"
    assert dl_index.is_file(), "Missing /downloads/index.html"
    dl_txt = dl_index.read_text(encoding="utf-8")
    for tok in (".dxf", ".stl", ".scad", ".xlsx", ".pdf", "AutoCAD", "FreeCAD", "SolidWorks", "GrabCAD", "TraceParts", "3D ContentCentral", "CN2026350XWG1S6"):
        assert tok in dl_txt, f"/downloads/index.html missing {tok!r}"


# ---------------------------------------------------------------------------
# Suite 11: 集群内去重门禁 (Charikar 64-bit SimHash Hamming > 12 bits)
# ---------------------------------------------------------------------------


def test_intra_cluster_simhash_anti_duplication():
    clusters: dict[str, list[Path]] = {
        "industries": sorted(p for p in INDUSTRIES_DIR.glob("*.html") if p.name != "index.html"),
        "coils": sorted(p for p in COILS_DIR.glob("*.html") if p.name != "index.html"),
        "tubes": sorted(p for p in TUBES_DIR.glob("*.html") if p.name != "index.html"),
        "troubleshoot": sorted(p for p in TROUBLESHOOT_DIR.glob("*.html") if p.name != "index.html"),
    }
    for lang in I18N_LANG_DIRS:
        clusters[f"i18n/{lang}"] = sorted((I18N_DIR / lang).glob("*.html"))

    for cname, files in clusters.items():
        assert len(files) >= 10, f"Cluster {cname} unexpectedly small ({len(files)} files)"
        hashes: dict[str, int] = {}
        for fp in files:
            _, dom = _parse_html(fp)
            main_node = _find_first(dom, "main")
            vis_text = re.sub(r"\s+", " ", main_node.visible_text()).strip()
            hashes[fp.name] = _simhash64(vis_text)

        for a_name, b_name in combinations(sorted(hashes.keys()), 2):
            hamming = (hashes[a_name] ^ hashes[b_name]).bit_count()
            assert hamming > 12, (
                f"Intra-cluster SimHash Hamming distance <= 12 bits ({hamming}) in {cname}: {a_name} vs {b_name}"
            )
