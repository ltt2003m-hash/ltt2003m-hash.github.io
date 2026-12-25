#!/usr/bin/env python3
"""MAZELU Heat Exchange — 统一全站 wxjnhr.com UTM 回链与第一方跨站事件追踪脚本注入工具。

特性：
1. 仅重写静态 HTML <a> 标签中指向 https://www.wxjnhr.com/...（含 wxjnhr.com）的商业转化回链，
   在不破坏既有查询参数与锚点片段的前提下补充 utm_source=github_hub、utm_medium=tool 及按目录分类的 utm_campaign；
2. 绝不改动 JSON-LD (<script type="application/ld+json">)、canonical、feed.xml、sitemap 或非 <a> 代码块；
3. 为全站 HTML 页面统一在 </body> 前挂载共享非阻塞脚本 /assets/js/mazelu-track.js（幂等，不重复注入）。
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
TRACK_SCRIPT_TAG = '<script src="/assets/js/mazelu-track.js" defer></script>'

CALCULATOR_FILES = {
    "dn25-dn300-five-standard-flange-chart.html",
    "heat-exchanger-quote-weight-audit.html",
    "flue-gas-acid-dew-point-nd-steel-calculator.html",
}

ANCHOR_TAG_RE = re.compile(r"<a\b([^>]*)>", re.IGNORECASE)
HREF_ATTR_RE = re.compile(
    r"""(\bhref\s*=\s*)(['"])(https?://(?:www\.)?wxjnhr\.com(?:/[^'"]*)?)\2""",
    re.IGNORECASE,
)


def classify_campaign(rel_posix: str) -> str:
    """根据页面相对路径生成标准化页面类型 utm_campaign。"""
    low = rel_posix.lower()
    if low == "index.html":
        return "hub_home"
    if low == "zh-industrial-coil-engineering-hub.html":
        return "hub_zh"
    if low in CALCULATOR_FILES:
        return "hub_calculator"
    if "/" not in low:
        return "hub_guide"
    top = low.split("/", 1)[0]
    if top == "i18n":
        parts = low.split("/")
        if len(parts) >= 3 and parts[2] != "index.html":
            return f"i18n_{parts[1]}"
        return "i18n"
    if top in {"guides", "industries", "coils", "tubes", "troubleshoot", "flanges", "solutions", "downloads"}:
        return top
    return "hub_other"


def add_utm_to_url(raw_url: str, campaign: str) -> str:
    """保留既有 query 参数与 #fragment，补充标准归因 UTM 参数。"""
    parts = urlsplit(raw_url)
    host = parts.netloc.lower()
    if host not in {"www.wxjnhr.com", "wxjnhr.com"}:
        return raw_url

    path = parts.path or "/"
    q_items = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k not in {"utm_source", "utm_medium", "utm_campaign"}
    ]
    q_items.extend(
        [
            ("utm_source", "github_hub"),
            ("utm_medium", "tool"),
            ("utm_campaign", campaign),
        ]
    )
    new_query = urlencode(q_items)
    return urlunsplit((parts.scheme, parts.netloc, path, new_query, parts.fragment))


def process_html_text(text: str, rel_posix: str) -> tuple[str, int, bool]:
    """处理单个 HTML 文本，返回 (新文本, 更新的 UTM 链接数, 是否新注入了追踪脚本)。"""
    campaign = classify_campaign(rel_posix)
    utm_count = 0

    def _replace_anchor(match: re.Match[str]) -> str:
        nonlocal utm_count
        attrs = match.group(1)

        def _replace_href(href_match: re.Match[str]) -> str:
            nonlocal utm_count
            prefix, quote, url = href_match.group(1), href_match.group(2), href_match.group(3)
            new_url = add_utm_to_url(url, campaign)
            if new_url != url:
                utm_count += 1
            return f"{prefix}{quote}{new_url}{quote}"

        new_attrs = HREF_ATTR_RE.sub(_replace_href, attrs)
        return f"<a{new_attrs}>"

    updated = ANCHOR_TAG_RE.sub(_replace_anchor, text)

    script_added = False
    if "/assets/js/mazelu-track.js" not in updated:
        body_close = re.search(r"</body>", updated, re.IGNORECASE)
        if body_close:
            idx = body_close.start()
            prefix_nl = "" if idx == 0 or updated[idx - 1] == "\n" else "\n"
            updated = f"{updated[:idx]}{prefix_nl}{TRACK_SCRIPT_TAG}\n{updated[idx:]}"
            script_added = True

    return updated, utm_count, script_added


def main() -> int:
    html_files = sorted(
        p for p in ROOT.rglob("*.html") if ".git" not in p.parts
    )
    changed_files = 0
    total_utm_links = 0
    total_script_injected = 0

    for fp in html_files:
        rel_posix = fp.relative_to(ROOT).as_posix()
        orig = fp.read_text(encoding="utf-8")
        new_text, utm_cnt, scr_added = process_html_text(orig, rel_posix)
        if new_text != orig:
            fp.write_text(new_text, encoding="utf-8")
            changed_files += 1
        total_utm_links += utm_cnt
        if scr_added:
            total_script_injected += 1

    print(
        f"Processed {len(html_files)} HTML files: "
        f"changed={changed_files}, utm_links_updated={total_utm_links}, "
        f"tracking_script_injected={total_script_injected}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
