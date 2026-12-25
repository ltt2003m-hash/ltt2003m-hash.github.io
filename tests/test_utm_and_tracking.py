#!/usr/bin/env python3
"""MAZELU Heat Exchange — UTM 回链规范与第一方跨站事件追踪门禁测试。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
TRACK_JS = ROOT / "assets" / "js" / "mazelu-track.js"
WEBMCP_JS = ROOT / "assets" / "js" / "webmcp-rfq.js"

ANCHOR_HREF_RE = re.compile(
    r"""<a\b[^>]*\bhref\s*=\s*(['"])(https?://(?:www\.)?wxjnhr\.com[^'"]*)\1""",
    re.IGNORECASE,
)
JSONLD_SCRIPT_RE = re.compile(
    r"""<script\b[^>]*type\s*=\s*['"]application/ld\+json['"][^>]*>(.*?)</script>""",
    re.IGNORECASE | re.DOTALL,
)


def test_mazelu_track_js_contract_and_zero_pii():
    assert TRACK_JS.is_file(), "Missing assets/js/mazelu-track.js"
    js = TRACK_JS.read_text(encoding="utf-8")

    assert "https://www.wxjnhr.com/api/track" in js
    assert "sendBeacon" in js
    assert 'type: "text/plain"' in js
    assert 'keepalive: true' in js
    for ev in ("page_view", "asset_download", "wxjnhr_click", "whatsapp_click", "mailto_click", "wechat_copy"):
        assert ev in js, f"Missing event {ev!r} in mazelu-track.js"

    # 零 console.error 与零静态 PII 泄露
    assert "console.error" not in js
    assert "console.warn" not in js
    assert "sales@wxjnhr.com" not in js
    assert "18795613962" not in js
    assert "187 9561 3962" not in js

    # 禁止裸写 MAZELU
    cleaned = re.sub(r"https?://[^\s\"'<>)\]]+", "", js)
    cleaned = re.sub(r"mazelu[-_a-z0-9]*", "", cleaned)
    assert not re.findall(r"\bMAZELU\b(?!\s+Heat\s+Exchange)", cleaned)

    assert WEBMCP_JS.is_file()
    wjs = WEBMCP_JS.read_text(encoding="utf-8")
    assert "utm_source=github_hub" in wjs


def test_all_html_pages_have_utm_backlinks_and_tracking_script():
    html_files = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    assert len(html_files) >= 330

    total_wx_links = 0
    for fp in html_files:
        rel = fp.relative_to(ROOT).as_posix()
        raw = fp.read_text(encoding="utf-8")

        assert '<script src="/assets/js/mazelu-track.js" defer></script>' in raw, (
            f"Missing /assets/js/mazelu-track.js in {rel}"
        )

        # JSON-LD 不得被污染 UTM 参数
        for m in JSONLD_SCRIPT_RE.finditer(raw):
            block = m.group(1)
            assert "utm_source" not in block, f"JSON-LD polluted with utm_source in {rel}"
            json.loads(block)

        # 全站指向 www.wxjnhr.com 的商业转化回链均须含 utm_source=github_hub / utm_medium=tool / utm_campaign
        for m in ANCHOR_HREF_RE.finditer(raw):
            url = m.group(2)
            total_wx_links += 1
            qs = parse_qs(urlsplit(url).query)
            assert qs.get("utm_source") == ["github_hub"], f"Missing utm_source=github_hub in {rel}: {url}"
            assert qs.get("utm_medium") == ["tool"], f"Missing utm_medium=tool in {rel}: {url}"
            assert qs.get("utm_campaign") and qs["utm_campaign"][0], (
                f"Missing utm_campaign in {rel}: {url}"
            )

    assert total_wx_links >= 2000, f"Unexpectedly few wxjnhr.com conversion links: {total_wx_links}"
