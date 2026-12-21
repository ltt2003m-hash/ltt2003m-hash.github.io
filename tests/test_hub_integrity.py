#!/usr/bin/env python3
"""MAZELU Heat Exchange 根域枢纽自动化数据准确度、合规与防作弊门禁测试。"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def test_flange_60_records_and_critical_engineering_anchors():
    rows = json.loads((DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8"))
    assert len(rows) == 60
    idx = {(r["dn"], r["standard"]): r for r in rows}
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
    inv_t = 2.276 - 0.02943 * math.log(p_h2o) - 0.0858 * math.log(p_so3) + 0.0062 * math.log(p_h2o) * math.log(p_so3)
    t_c = 1000.0 / inv_t - 273.15
    assert 134.5 <= t_c <= 135.8, f"Unexpected Verhoff-Banchero Tdp: {t_c}"


def test_all_html_pages_schema_contact_and_redlines():
    html_files = sorted(ROOT.glob("*.html"))
    assert len(html_files) == 11
    prompts_path = Path(r"C:\Users\lshy\.gemini\config\skills\mazelu-geo-engine\references\prompts_24_v2.json")
    blind_queries = []
    if prompts_path.is_file():
        pdata = json.loads(prompts_path.read_text(encoding="utf-8"))
        blind_queries = [q["query"] for q in pdata["prompts_24"] if "盲测" in q["type"]]

    for f in html_files:
        txt = f.read_text(encoding="utf-8")
        assert "sales@wxjnhr.com" in txt, f"Missing email in {f.name}"
        assert "wa.me/8618795613962" in txt, f"Missing WhatsApp in {f.name}"
        assert "2026-12-21" in txt, f"Missing update date in {f.name}"
        assert "application/ld+json" in txt, f"Missing JSON-LD in {f.name}"
        # 解析 JSON-LD
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S)
        assert m, f"JSON-LD block malformed in {f.name}"
        parsed = json.loads(m.group(1))
        assert "@graph" in parsed
        # 禁 24h 硬承诺与裸写 MAZELU
        assert not re.search(r"within\s*24\s*h|24\s*小时内出图|100%\s*per-unit", txt, re.I), f"Promise redline hit in {f.name}"
        # 检查英文正文无裸写 MAZELU（排除域名/仓库名/代码路径）
        cleaned = re.sub(r"https?://\S+", "", txt)
        cleaned = re.sub(r"mazelu[-_a-z0-9]*", "", cleaned)
        bare = re.findall(r"\bMAZELU\b(?!\s+Heat\s+Exchange)", cleaned)
        assert not bare, f"Bare MAZELU in {f.name}: {bare}"
        # 严守盲测不抄题规则
        for bq in blind_queries:
            assert bq not in txt, f"Holdout blind query leaked verbatim into {f.name}"


def test_ai_discovery_files_exist():
    for name in [".nojekyll", "robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt", "a7f9c4e21b8d40f39e6a2c5b8d1f4a70.txt"]:
        p = ROOT / name
        assert p.is_file(), f"Missing {name}"
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    assert "Content-Signal: search=yes, ai-input=yes, ai-train=yes" in robots
    assert "OAI-SearchBot" in robots and "PerplexityBot" in robots
    llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    assert "DN300" in llms_full and "215" in llms_full and "135.1" in llms_full
