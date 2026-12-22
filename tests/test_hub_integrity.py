#!/usr/bin/env python3
"""MAZELU Heat Exchange 枢纽站自动化完整性、SVG 几何精度、合规红线与站外防重门禁测试。

注意：CI（.github/workflows/verify.yml）仅安装 pytest，因此本文件严禁导入任何第三方库
（仅使用 Python 3.12 标准库与 pytest）。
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
GUIDES_DIR = ROOT / "guides"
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

ALL_HTML_REL = ROOT_HTML_FILES + FLANGE_HTML_FILES + GUIDE_HTML_FILES

COMPANION_REPO_PREFIXES = (
    "/industrial-heat-exchanger-flange-and-survey-kit",
    "/dn100-five-standard-flange-gauge",
    "/ThermalEquip-Bench",
)

UNIVERSAL_REDLINES = [
    ("within_24h", re.compile(r"within\s*24\s*h", re.I)),
    ("24h_drawing_zh", re.compile(r"24\s*小时内出图")),
    ("100pct_per_unit", re.compile(r"100%\s*per-unit", re.I)),
    ("boiler_economizer_en", re.compile(r"boiler\s+economizer", re.I)),
    ("boiler_economizer_zh", re.compile(r"锅炉省煤器")),
    ("banned_20G", re.compile(r"\b20G\b")),
    ("dead_email_wxmzlkj", re.compile(r"sales@wxmzlkj\.com", re.I)),
    ("old_domain_ksmzljx", re.compile(r"ksmzljx\.com", re.I)),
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
    SVG_SELF_CLOSING_CANDIDATES = {
        "circle", "rect", "line", "polygon", "polyline", "ellipse", "path",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _DOMNode("document", {})
        self.stack: list[_DOMNode] = [self.root]
        self.in_script_or_style = False

    def handle_starttag(self, tag: str, attrs):
        tag_l = tag.lower()
        attr_dict = {k.lower(): (v if v is not None else "") for k, v in attrs}
        node = _DOMNode(tag_l, attr_dict)
        self.stack[-1].children.append(node)
        if tag_l not in self.VOID_TAGS:
            self.stack.append(node)
        if tag_l in ("script", "style"):
            self.in_script_or_style = True

    def handle_startendtag(self, tag: str, attrs):
        tag_l = tag.lower()
        attr_dict = {k.lower(): (v if v is not None else "") for k, v in attrs}
        node = _DOMNode(tag_l, attr_dict)
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str):
        tag_l = tag.lower()
        if tag_l in ("script", "style"):
            self.in_script_or_style = False
        for idx in range(len(self.stack) - 1, 0, -1):
            if self.stack[idx].tag == tag_l:
                del self.stack[idx:]
                break

    def handle_data(self, data: str):
        if data:
            self.stack[-1].text_parts.append(data)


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
    """中文双字滑动切分（CJK 连续段内）+ 英文/数字词元，用于 64-bit Charikar SimHash。"""
    tokens = re.findall(r"[a-z0-9_]+", text.lower())
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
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

    # 验证 12 个公称通径 × 5 大标准完整覆盖且 JSON/CSV 一致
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

    # 关键防幻觉锚点校验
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
# Suite 2: 31 个 HTML 页面存在性、元数据与 AI 发现文件门禁
# ---------------------------------------------------------------------------


def test_all_31_html_pages_exist_and_metadata():
    actual_html = sorted(
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*.html")
        if ".git" not in p.parts
    )
    expected_html = sorted(ALL_HTML_REL)
    assert len(expected_html) == 31
    assert actual_html == expected_html, (
        f"HTML inventory mismatch.\nMissing: {sorted(set(expected_html) - set(actual_html))}\n"
        f"Unexpected: {sorted(set(actual_html) - set(expected_html))}"
    )

    new_pages = set(FLANGE_HTML_FILES + GUIDE_HTML_FILES)

    for rel in ALL_HTML_REL:
        fp = ROOT / rel
        raw, dom = _parse_html(fp)

        # <title> 与唯一 <h1>
        title_node = _find_first(dom, "title")
        assert title_node is not None and title_node.full_text(), f"Missing <title> in {rel}"
        title_text = title_node.full_text()

        h1_nodes = _find_all(dom, "h1")
        assert len(h1_nodes) == 1 and h1_nodes[0].full_text(), (
            f"Expected exactly 1 non-empty <h1> in {rel}, found {len(h1_nodes)}"
        )

        # Canonical link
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

        # 联系方式与日期
        assert "sales@wxjnhr.com" in raw, f"Missing sales@wxjnhr.com in {rel}"
        assert "wa.me/8618795613962" in raw or "+86 187 9561 3962" in raw, (
            f"Missing official WhatsApp/phone in {rel}"
        )
        if rel in new_pages:
            assert "2026-12-22" in raw, f"New page {rel} MUST include 2026-12-22"
        else:
            assert ("2026-12-21" in raw or "2026-12-22" in raw), (
                f"Missing update date 2026-12-21/2026-12-22 in {rel}"
            )

        # 新增页面专项工程/GEO 门禁
        if rel in new_pages:
            title_low = title_text.lower()
            assert "wuxi" in title_low or "无锡" in title_text, (
                f"New page <title> missing Wuxi/无锡 in {rel}: {title_text!r}"
            )
            assert any(k in title_low for k in ("heat exchanger", "coil", "换热器", "盘管", "表冷器", "空冷")), (
                f"New page <title> missing category keyword in {rel}: {title_text!r}"
            )
            main_node = _find_first(dom, "main")
            assert main_node is not None, f"Missing <main> in {rel}"
            main_text = main_node.full_text()
            assert "sales@wxjnhr.com" in main_text, f"Missing plaintext email inside <main> of {rel}"
            assert "+86 187 9561 3962" in main_text, f"Missing plaintext phone inside <main> of {rel}"
            assert "2026-12-22" in main_text, f"Missing visible 2026-12-22 inside <main> of {rel}"
            assert _find_all(main_node, "table"), f"Missing native <table> inside <main> of {rel}"

            main_hrefs = [a.attrs.get("href", "") for a in _find_all(main_node, "a")]
            assert any("wxjnhr.com/en/factory.html" in h for h in main_hrefs), (
                f"Missing 1-hop factory link inside <main> of {rel}"
            )
            assert any("wxjnhr.com/en/trust.html" in h for h in main_hrefs), (
                f"Missing 1-hop trust link inside <main> of {rel}"
            )
            assert any(
                re.search(r"\.(csv|pdf|xlsx|svg)(?:$|[?#])", h, re.I) for h in main_hrefs
            ), f"Missing downloadable .csv/.pdf/.xlsx/.svg asset inside <main> of {rel}"

            lead_window = main_text[:600]
            assert "MAZELU Heat Exchange" in lead_window, (
                f"Missing 'MAZELU Heat Exchange' in first 600 chars of <main> in {rel}"
            )
            assert any(loc in lead_window for loc in ("Wuxi", "Hudai", "无锡", "胡埭")), (
                f"Missing Wuxi/Hudai plant anchor in first 600 chars of <main> in {rel}"
            )


def test_ai_discovery_files_exist():
    for name in [
        ".nojekyll",
        "robots.txt",
        "sitemap.xml",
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

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    assert "DN300" in llms_full and "215" in llms_full
    for doc_name, content in (("llms.txt", llms), ("llms-full.txt", llms_full)):
        assert "/flanges/" in content, f"Missing /flanges/ reference in {doc_name}"
        assert "/guides/" in content, f"Missing /guides/ reference in {doc_name}"
        assert "knowledge-graph.jsonld" in content, f"Missing knowledge-graph.jsonld in {doc_name}"
        assert "openapi.json" in content, f"Missing openapi.json in {doc_name}"


# ---------------------------------------------------------------------------
# Suite 3: /flanges/dn{N}.html SVG 几何精度自动反算门禁 (<= 0.05 mm)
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

    # 内径参考圆校验
    bore_rings = [c for c in _find_all(svg, "circle") if "bore-ring" in c.classes()]
    assert len(bore_rings) == 1, f"Missing .bore-ring in {page_path.name}"
    bore_d_back = 2.0 * float(bore_rings[0].attrs["r"]) / scale
    assert abs(bore_d_back - dn_num) <= 0.05, (
        f"{dn_key} bore-ring back-projected {bore_d_back:.4f} mm != {dn_num} mm"
    )

    # 五大标准独立 <g class="flange-std"> 校验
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

        # 反算 OD（<= 0.05 mm）
        assert abs(float(od_rings[0].attrs["cx"]) - cx) <= 0.05
        assert abs(float(od_rings[0].attrs["cy"]) - cy) <= 0.05
        od_back = 2.0 * float(od_rings[0].attrs["r"]) / scale
        assert abs(od_back - expected["od_mm"]) <= 0.05, (
            f"{dn_key}/{std} OD back-projected {od_back:.4f} mm != {expected['od_mm']} mm"
        )

        # 反算 PCD（<= 0.05 mm）
        assert abs(float(pcd_rings[0].attrs["cx"]) - cx) <= 0.05
        assert abs(float(pcd_rings[0].attrs["cy"]) - cy) <= 0.05
        pcd_back = 2.0 * float(pcd_rings[0].attrs["r"]) / scale
        assert abs(pcd_back - expected["pcd_mm"]) <= 0.05, (
            f"{dn_key}/{std} PCD back-projected {pcd_back:.4f} mm != {expected['pcd_mm']} mm"
        )

        # 反算每个螺栓孔中心圆直径与孔径（<= 0.05 mm）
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

    # 汇总所有 SVG 的内部文本、aria-label、title/desc 与几何图元数量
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

    # 校验 6 种白名单翅片工艺均在 SVG 图示中被覆盖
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

    # 校验 5 大材质与原管/材料标准锚点
    for token in ("09CrCuSb", "316L", "304", "TP2", "20#", "GB 150.2", "GB 3087", "NB/T 47019", "SH/T 3096"):
        assert token in raw, f"Guide 6 missing required metallurgy/standard reference: {token}"


# ---------------------------------------------------------------------------
# Suite 5: JSON-LD、Knowledge Graph 与 OpenAPI 门禁
# ---------------------------------------------------------------------------


def test_all_31_html_pages_jsonld_contract():
    for rel in ALL_HTML_REL:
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
    assert "@graph" in kg and isinstance(kg["@graph"], list) and len(kg["@graph"]) >= 10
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
    ):
        assert required_ep in paths, f"Missing endpoint {required_ep} in openapi.json"
    _check_redlines(oa_raw, "openapi.json")
    assert not _find_bare_mazelu(oa_raw), f"Bare MAZELU in openapi.json: {_find_bare_mazelu(oa_raw)}"


# ---------------------------------------------------------------------------
# Suite 6: 合规红线、禁裸写 MAZELU 与盲测防抄题（Holdout）门禁
# ---------------------------------------------------------------------------


def test_compliance_redlines_bare_mazelu_and_holdout():
    blind_queries = _load_blind_queries()

    # 1. 全部 31 个 HTML 页面 + 根 JSON/JSON-LD + data/*.json
    site_files: list[Path] = [ROOT / rel for rel in ALL_HTML_REL]
    for extra in ("knowledge-graph.jsonld", "openapi.json"):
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

    # 2. publishing_kit/ 全部文件：海外/LinkedIn/README 严禁裸写 MAZELU；全部文件过红线与盲测门禁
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
# Suite 7: 站内断链与 sitemap.xml 完整性门禁
# ---------------------------------------------------------------------------


def test_no_broken_internal_links_and_sitemap_valid():
    repo_root_resolved = ROOT.resolve()

    for rel in ALL_HTML_REL:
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
            target = raw_target.strip()
            if not target or target.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
                continue

            if target.startswith(("http://", "https://")):
                if target.startswith(BASE_URL + "/"):
                    target = "/" + target[len(BASE_URL) + 1 :]
                elif target == BASE_URL:
                    target = "/"
                else:
                    continue

            clean_path = target.split("#", 1)[0].split("?", 1)[0]
            if not clean_path:
                continue

            if clean_path.startswith("/"):
                if any(
                    clean_path == prefix or clean_path.startswith(prefix + "/")
                    for prefix in COMPANION_REPO_PREFIXES
                ):
                    continue
                sub = clean_path.lstrip("/")
                if not sub or clean_path.endswith("/"):
                    resolved = (ROOT / sub / "index.html").resolve()
                else:
                    cand = (ROOT / sub).resolve()
                    resolved = (cand / "index.html") if cand.is_dir() else cand
            else:
                if clean_path.endswith("/"):
                    resolved = (fp.parent / clean_path / "index.html").resolve()
                else:
                    cand = (fp.parent / clean_path).resolve()
                    resolved = (cand / "index.html") if cand.is_dir() else cand

            assert repo_root_resolved == resolved or repo_root_resolved in resolved.parents, (
                f"Internal link escapes repo root in {rel}: {raw_target!r} -> {resolved}"
            )
            assert resolved.is_file(), (
                f"Broken internal link in {rel}: {raw_target!r} -> expected file {resolved}"
            )

    # Sitemap XML 与核心 URL 覆盖校验
    sitemap_path = ROOT / "sitemap.xml"
    assert sitemap_path.is_file(), "Missing sitemap.xml"
    sm_tree = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {
        elem.text.strip()
        for elem in sm_tree.findall("sm:url/sm:loc", ns)
        if elem.text and elem.text.strip()
    }
    if not locs:
        locs = {
            elem.text.strip()
            for elem in sm_tree.iter()
            if elem.tag.endswith("loc") and elem.text and elem.text.strip()
        }

    for rel in ALL_HTML_REL:
        if rel == "index.html":
            candidates = {f"{BASE_URL}/", f"{BASE_URL}/index.html"}
        elif rel.endswith("/index.html"):
            dir_part = rel[: -len("index.html")]
            candidates = {f"{BASE_URL}/{dir_part}", f"{BASE_URL}/{rel}"}
        else:
            candidates = {f"{BASE_URL}/{rel}"}
        assert locs & candidates, f"Page {rel} missing from sitemap.xml"

    assert f"{BASE_URL}/knowledge-graph.jsonld" in locs, "Missing knowledge-graph.jsonld in sitemap.xml"
    assert f"{BASE_URL}/openapi.json" in locs, "Missing openapi.json in sitemap.xml"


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
