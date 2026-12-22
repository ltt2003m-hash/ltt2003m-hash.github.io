#!/usr/bin/env python3
"""Integrate Wave-1 M3 multilingual solutions (30 HTML) and M4 R3 Open Pack (94 files)
into ltt2003m-hash.github.io cleanly while enforcing CI page-count bounds (<= 400).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE_ROOT = Path(r"c:\Users\lshy\Desktop\网页玛泽路\frontier_acquisition_engine_20261222")
M3_MANIFEST = ENGINE_ROOT / "outputs" / "kb_r2" / "manifest.json"
M4_MANIFEST = ENGINE_ROOT / "colab_1800cu_suite" / "local_outputs" / "manifest.json"
M4_LOCAL_OUT = M4_MANIFEST.parent


def integrate_r2_solutions() -> int:
    manifest = json.loads(M3_MANIFEST.read_text(encoding="utf-8"))
    items = manifest["items"]
    assert len(items) == 30, f"Expected 30 M3 solutions pages, got {len(items)}"

    copied = 0
    for item in items:
        src = ENGINE_ROOT / item["html_source_path"]
        dst = ROOT / item["target_rel_path"]
        assert src.is_file(), f"Missing M3 HTML source: {src}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1
    return copied


def integrate_r3_open_pack() -> int:
    manifest = json.loads(M4_MANIFEST.read_text(encoding="utf-8"))
    files = manifest["files"]
    target_root = ROOT / "downloads" / "r3-open-pack"
    copied = 0
    for entry in files:
        rel = entry["relative_path"]
        src = M4_LOCAL_OUT / rel
        dst = target_root / rel
        assert src.is_file(), f"Missing M4 local_outputs file: {src}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1
    # Also sync manifest.json so public /downloads/r3-open-pack/manifest.json stays current
    shutil.copy2(M4_MANIFEST, target_root / "manifest.json")
    copied += 1
    return copied


def main() -> int:
    r2_cnt = integrate_r2_solutions()
    r3_cnt = integrate_r3_open_pack()
    html_total = len([p for p in ROOT.rglob("*.html") if ".git" not in p.parts])
    assert 250 <= html_total <= 400, f"HTML count {html_total} out of CI range [250, 400]"
    print(f"Integrated {r2_cnt} R2 solutions HTML pages and {r3_cnt} R3 Open Pack files. Total HTML: {html_total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
