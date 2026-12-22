#!/usr/bin/env python3
"""MAZELU Heat Exchange 数字工程资产（DXF R12 / ASCII STL & SCAD / XLSX 活公式 / PDF 挂图）完整性与 VETO 门禁测试。

使用 Python 3.12 标准库 + pytest + openpyxl + pypdf；
本地优先调用 mazelu-geo-engine/scripts/ssot_veto_guard.py，CI 无外部路径时自动启用同源内置 VETO 策略兜底。
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import openpyxl
import pytest
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.worksheet.formula import ArrayFormula
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOWNLOADS_DIR = ROOT / "downloads"
DXF_DIR = DOWNLOADS_DIR / "dxf"
CAD3D_DIR = DOWNLOADS_DIR / "cad3d"
XLSX_DIR = DOWNLOADS_DIR / "xlsx"
PDF_DIR = DOWNLOADS_DIR / "pdf"

SSOT_GUARD_PATH = Path(
    r"C:\Users\lshy\.gemini\config\skills\mazelu-geo-engine\scripts\ssot_veto_guard.py"
)

DN_SIZES = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]
STD_SLUGS = {
    "HG/T 20592-2009": "hgt20592",
    "EN 1092-1": "en1092-1",
    "ANSI/ASME B16.5": "ansi-b16-5",
    "JIS B2220": "jis-b2220",
    "GOST 33259-2015": "gost-33259",
}
BUNDLE_STEMS = (
    "finned-tube-bundle-9.52mm-ahu",
    "finned-tube-bundle-15.88mm-steam",
    "finned-tube-bundle-25mm-nd09-flue",
)
XLSX_FILES = (
    "mazelu-hx-engineering-suite-en.xlsx",
    "mazelu-hx-engineering-suite-zh.xlsx",
)
XLSX_REQUIRED_SHEETS = (
    "Cover_SSOT",
    "Quote_Weight_Auditor",
    "Acid_Dew_Point_ND_Steel",
    "AHU_5Step_Survey",
    "Flange_60_Lookup",
)
PDF_FILES = (
    "mazelu-dn25-dn300-five-standard-flange-wall-chart-a3.pdf",
    "mazelu-ahu-no-drawing-5step-survey-form-a4.pdf",
    "mazelu-5materials-6processes-selection-wall-chart-a3.pdf",
)

FALLBACK_VETO_RULES = [
    {"id": "V01_DEAD_EMAIL", "pattern": r"sales@wxmzlkj\.com", "msg": "禁止旧邮箱 sales@wxmzlkj.com"},
    {"id": "V02_OLD_DOMAIN_REF", "pattern": r"ksmzljx\.com", "msg": "禁止旧域 ksmzljx.com"},
    {"id": "V03_BOILER_ECONOMIZER", "pattern": r"锅炉省煤器|锅炉空气预热器|boiler\s+economizer", "msg": "TSG 11-2020 禁区"},
    {"id": "V04_PRESSURIZED_DUTY", "pattern": r"可做承压设备|带压承压工况|pressurized\s+duty|高压反应釜", "msg": "无压力容器制造许可"},
    {"id": "V05_BANNED_MATERIALS", "pattern": r"\b20G\b|\bTA2\b|\bQ235B\b|搪瓷|钛材|钛管", "msg": "命中禁用材质"},
    {"id": "V06_UNVERIFIED_NUMBERS", "pattern": r"3000\s*[㎡m²]|650\s*\+|7800\s*余?台套|15家直属", "msg": "未经确认规模数字"},
    {"id": "V07_ABSOLUTE_CLAIMS", "pattern": r"杜绝冻裂|零水耗|1:1\s*无图必可替换|出口熏蒸木托", "msg": "绝对化或违规包装承诺"},
    {"id": "V08_INFLATED_BADGES", "pattern": r"梵蒂冈|Rome\s*Call|日内瓦秘书处|联合国减灾生态|总经理刘涛涛|企业技术带头人国际档案|10\.7910/DVN/ZUXBEU", "msg": "夸大背书或无效 DOI"},
    {"id": "V09_SCHEMA_PARENT_SUB", "pattern": r"parentOrganization|subOrganization", "msg": "严禁互标母子公司"},
    {"id": "V10_UNPROVEN_CERT_CLAIM", "pattern": r"通过\s*ISO\s*9001|持有\s*ASME|已获\s*PED|CE\s*认证齐全|SGS\s*认证工厂", "msg": "禁止肯定式宣称持证"},
    {"id": "V11_CLOUDFLARE_OBFUSCATED_EMAIL", "pattern": r"\[email&#160;protected\]|\[email\s+protected\]|/cdn-cgi/l/email-protection", "msg": "Cloudflare 邮箱遮蔽"},
]

EXCEL_ERRORS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!")


# ---------------------------------------------------------------------------
# 通用辅助：SSOT VETO、裸写 MAZELU 与标准法兰 JSON 加载
# ---------------------------------------------------------------------------


def _load_flange_ssot() -> dict[tuple[str, str], dict[str, Any]]:
    rows = json.loads(
        (DATA_DIR / "global_flange_dimensions_dn25_dn300_5std.json").read_text(encoding="utf-8")
    )
    return {(r["dn"], r["standard"]): r for r in rows}


def _strip_urls_and_slugs(text: str) -> str:
    cleaned = re.sub(r"https?://[^\s\"'<>)\]]+", "", text)
    cleaned = re.sub(r"mazelu[-_a-z0-9]*", "", cleaned)
    return cleaned


def _find_bare_mazelu(text: str) -> list[str]:
    cleaned = _strip_urls_and_slugs(text)
    return re.findall(r"\bMAZELU\b(?!\s+Heat\s+Exchange)", cleaned)


def _run_ssot_veto_scan(text: str, label: str) -> list[dict[str, Any]]:
    if SSOT_GUARD_PATH.is_file():
        spec = importlib.util.spec_from_file_location("ssot_veto_guard", SSOT_GUARD_PATH)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        policy = mod.load_policy()
        rules = mod.collect_rules(policy, "site")
        return mod.scan_text(text, rules, label)

    # CI 兜底（与 ssot_policy.json universal_critical 及 is_safe_negation_context 对齐）
    neg_markers = (
        "不接", "严禁", "禁止", "不得", "不承接", "不包含", "排除", "并非", "不是",
        "无现行", "未持有", "不存在", "不要", "not ", "no active", "excluded", "never ",
    )
    hits = []
    for idx, line in enumerate(text.splitlines(), start=1):
        low = line.lower()
        for rule in FALLBACK_VETO_RULES:
            m = re.search(rule["pattern"], line, flags=re.IGNORECASE)
            if m:
                if rule["id"] in ("V03_BOILER_ECONOMIZER", "V04_PRESSURIZED_DUTY", "V10_UNPROVEN_CERT_CLAIM", "V05_BANNED_MATERIALS"):
                    if any(mk in low for mk in neg_markers):
                        continue
                hits.append({"file": label, "line": idx, "rule_id": rule["id"], "match": m.group(0)})
    return hits


# ---------------------------------------------------------------------------
# Suite 1: 72 个纯 Python ASCII 2D DXF R12 (AC1009) 几何与文法门禁
# ---------------------------------------------------------------------------


def _parse_dxf_pairs(raw: str) -> list[tuple[int, str]]:
    lines = raw.splitlines()
    assert len(lines) % 2 == 0 and len(lines) >= 4, f"DXF line count must be even, got {len(lines)}"
    pairs: list[tuple[int, str]] = []
    for i in range(0, len(lines), 2):
        code_str = lines[i].strip()
        val_str = lines[i + 1].strip()
        code = int(code_str)
        pairs.append((code, val_str))
    return pairs


def _split_dxf_sections(pairs: list[tuple[int, str]]) -> dict[str, list[tuple[int, str]]]:
    sections: dict[str, list[tuple[int, str]]] = {}
    i = 0
    while i < len(pairs):
        code, val = pairs[i]
        if code == 0 and val == "SECTION":
            assert i + 1 < len(pairs) and pairs[i + 1][0] == 2, "SECTION missing group 2 name"
            sec_name = pairs[i + 1][1]
            i += 2
            body: list[tuple[int, str]] = []
            closed = False
            while i < len(pairs):
                if pairs[i] == (0, "ENDSEC"):
                    closed = True
                    i += 1
                    break
                body.append(pairs[i])
                i += 1
            assert closed, f"Unclosed DXF section: {sec_name}"
            sections[sec_name] = body
        elif code == 0 and val == "EOF":
            assert i == len(pairs) - 1, "Trailing data after DXF EOF"
            i += 1
        else:
            raise AssertionError(f"Unexpected top-level DXF pair at {i}: {(code, val)}")
    return sections


def _extract_dxf_entities(entities_pairs: list[tuple[int, str]]) -> list[tuple[str, list[tuple[int, str]]]]:
    entities: list[tuple[str, list[tuple[int, str]]]] = []
    cur_type: str | None = None
    cur_pairs: list[tuple[int, str]] = []
    for code, val in entities_pairs:
        if code == 0:
            if cur_type is not None:
                entities.append((cur_type, cur_pairs))
            cur_type = val
            cur_pairs = []
        else:
            cur_pairs.append((code, val))
    if cur_type is not None:
        entities.append((cur_type, cur_pairs))
    return entities


def test_dxf_72_r12_grammar_and_geometry():
    assert DXF_DIR.is_dir(), "Missing downloads/dxf/"
    actual_dxf = sorted(p.name for p in DXF_DIR.glob("*.dxf"))
    expected_single = [f"dn{dn}-{slug}.dxf" for dn in DN_SIZES for slug in STD_SLUGS.values()]
    expected_overlay = [f"dn{dn}-5std-overlay.dxf" for dn in DN_SIZES]
    expected_all = sorted(expected_single + expected_overlay)
    assert actual_dxf == expected_all, (
        f"Expected 72 DXF files, mismatch.\nMissing: {sorted(set(expected_all) - set(actual_dxf))}\n"
        f"Extra: {sorted(set(actual_dxf) - set(expected_all))}"
    )

    ssot = _load_flange_ssot()
    slug_to_std = {v: k for k, v in STD_SLUGS.items()}

    for fname in actual_dxf:
        fp = DXF_DIR / fname
        raw = fp.read_text(encoding="utf-8")
        # 必须为纯 ASCII
        raw.encode("ascii")

        pairs = _parse_dxf_pairs(raw)
        assert pairs[-1] == (0, "EOF"), f"{fname} must end with 0/EOF, got {pairs[-1]}"
        assert all(code != 100 for code, _ in pairs), f"R2000+ group code 100 forbidden in R12 {fname}"

        sections = _split_dxf_sections(pairs)
        for req_sec in ("HEADER", "TABLES", "BLOCKS", "ENTITIES"):
            assert req_sec in sections, f"Missing {req_sec} section in {fname}"

        # HEADER 校验
        header = sections["HEADER"]
        header_vars: dict[str, list[tuple[int, str]]] = {}
        cur_var: str | None = None
        for code, val in header:
            if code == 9:
                cur_var = val
                header_vars[cur_var] = []
            elif cur_var is not None:
                header_vars[cur_var].append((code, val))

        assert "$INSUNITS" not in header_vars, f"R2000+ $INSUNITS forbidden in R12 {fname}"
        assert header_vars.get("$ACADVER") == [(1, "AC1009")], f"Invalid $ACADVER in {fname}: {header_vars.get('$ACADVER')}"
        assert header_vars.get("$MEASUREMENT") == [(70, "1")], f"Invalid $MEASUREMENT in {fname}"
        assert header_vars.get("$LUNITS") == [(70, "2")], f"Invalid $LUNITS in {fname}"
        assert "$EXTMIN" in header_vars and "$EXTMAX" in header_vars, f"Missing $EXTMIN/$EXTMAX in {fname}"

        # TABLES 校验
        tables = sections["TABLES"]
        table_names = [
            tables[i + 1][1]
            for i in range(len(tables) - 1)
            if tables[i] == (0, "TABLE") and tables[i + 1][0] == 2
        ]
        assert "LTYPE" in table_names and "LAYER" in table_names, f"Missing LTYPE/LAYER tables in {fname}"
        endtab_count = sum(1 for p in tables if p == (0, "ENDTAB"))
        assert endtab_count == len(table_names), f"Mismatched TABLE/ENDTAB counts in {fname}"
        ltype_codes = {code for code, _ in tables}
        assert {72, 73, 40, 49} <= ltype_codes, f"Incomplete LTYPE definition codes in {fname}"
        assert {70, 62, 6} <= ltype_codes, f"Incomplete LAYER definition codes in {fname}"

        # BLOCKS 校验（禁孤立 ENDBLK）
        blocks = sections["BLOCKS"]
        block_cnt = sum(1 for p in blocks if p == (0, "BLOCK"))
        endblk_cnt = sum(1 for p in blocks if p == (0, "ENDBLK"))
        assert block_cnt == endblk_cnt, f"Orphan ENDBLK/BLOCK mismatch in {fname} ({block_cnt} vs {endblk_cnt})"

        # ENTITIES 抽取与几何反算校验 (<= 0.001 mm)
        entities = _extract_dxf_entities(sections["ENTITIES"])
        circles: list[tuple[float, float, float, str]] = []
        texts: list[str] = []
        has_line = False
        for etype, epairs in entities:
            edict = {c: v for c, v in epairs}
            if etype == "CIRCLE":
                circles.append((float(edict[10]), float(edict[20]), float(edict[40]), edict.get(8, "")))
            elif etype == "LINE":
                has_line = True
            elif etype == "TEXT":
                texts.append(edict.get(1, ""))

        assert has_line, f"Missing centerline LINE entities in {fname}"
        joined_text = " ".join(texts)
        assert "MAZELU Heat Exchange" in joined_text, f"Missing MAZELU Heat Exchange TEXT block in {fname}"
        assert "sales@wxjnhr.com" in joined_text, f"Missing sales@wxjnhr.com TEXT block in {fname}"

        # 确定圆心（取直径最大的外径圆圆心）
        max_circle = max(circles, key=lambda c: c[2])
        cx0, cy0 = max_circle[0], max_circle[1]

        concentric_diams = [
            2.0 * r for cx, cy, r, _ in circles if math.hypot(cx - cx0, cy - cy0) <= 1e-4
        ]
        bolt_circles = [
            (2.0 * math.hypot(cx - cx0, cy - cy0), 2.0 * r, layer)
            for cx, cy, r, layer in circles
            if math.hypot(cx - cx0, cy - cy0) > 1e-4
        ]

        if fname.endswith("-5std-overlay.dxf"):
            dn_num = int(fname.split("-")[0][2:])
            dn_key = f"DN{dn_num}"
            assert any(abs(d - dn_num) <= 0.001 for d in concentric_diams), (
                f"{fname} missing bore circle DN{dn_num}"
            )
            for std in STD_SLUGS:
                row = ssot[(dn_key, std)]
                assert any(abs(d - row["od_mm"]) <= 0.001 for d in concentric_diams), (
                    f"{fname} missing OD={row['od_mm']} for {std}"
                )
                assert any(abs(d - row["pcd_mm"]) <= 0.001 for d in concentric_diams), (
                    f"{fname} missing PCD={row['pcd_mm']} for {std}"
                )
                matching_bolts = [
                    b for b in bolt_circles
                    if abs(b[0] - row["pcd_mm"]) <= 0.001 and abs(b[1] - row["bolt_hole_mm"]) <= 0.001
                ]
                assert len(matching_bolts) >= row["bolt_count"], (
                    f"{fname} missing bolt holes for {std}: expected {row['bolt_count']}, found {len(matching_bolts)}"
                )
        else:
            stem = fname[:-4]
            dn_part, slug_part = stem.split("-", 1)
            dn_num = int(dn_part[2:])
            dn_key = f"DN{dn_num}"
            std = slug_to_std[slug_part]
            row = ssot[(dn_key, std)]

            assert len(concentric_diams) == 3, (
                f"{fname} expected 3 concentric circles (bore/PCD/OD), found {len(concentric_diams)}"
            )
            for target_d in (float(dn_num), float(row["pcd_mm"]), float(row["od_mm"])):
                assert any(abs(d - target_d) <= 0.001 for d in concentric_diams), (
                    f"{fname} concentric circle {target_d} mm outside 0.001 mm tolerance: {concentric_diams}"
                )
            assert len(bolt_circles) == row["bolt_count"], (
                f"{fname} expected {row['bolt_count']} bolt holes, found {len(bolt_circles)}"
            )
            for pcd_d, hole_d, _ in bolt_circles:
                assert abs(pcd_d - row["pcd_mm"]) <= 0.001, (
                    f"{fname} bolt PCD {pcd_d:.6f} != {row['pcd_mm']}"
                )
                assert abs(hole_d - row["bolt_hole_mm"]) <= 0.001, (
                    f"{fname} bolt hole {hole_d:.6f} != {row['bolt_hole_mm']}"
                )


# ---------------------------------------------------------------------------
# Suite 2: 63 个 ASCII .stl (闭合 2-流形边孪生校验) & 63 个 .scad 门禁
# ---------------------------------------------------------------------------


def _parse_ascii_stl(path: Path) -> list[tuple[tuple[float, float, float], tuple[tuple[float, float, float], ...]]]:
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) >= 9, f"STL too short: {path.name}"
    assert lines[0].startswith("solid "), f"{path.name} missing ASCII 'solid' header"
    assert lines[-1].startswith("endsolid"), f"{path.name} missing 'endsolid' footer"

    facets = []
    i = 1
    end_idx = len(lines) - 1
    while i < end_idx:
        m_n = re.match(r"^facet\s+normal\s+(\S+)\s+(\S+)\s+(\S+)$", lines[i])
        assert m_n, f"{path.name} invalid facet header at non-blank line {i + 1}: {lines[i]!r}"
        normal = tuple(float(m_n.group(k)) for k in (1, 2, 3))
        assert all(math.isfinite(c) for c in normal), f"Non-finite normal in {path.name}"

        assert lines[i + 1] == "outer loop", f"{path.name} expected 'outer loop', got {lines[i + 1]!r}"
        verts = []
        for k in range(3):
            m_v = re.match(r"^vertex\s+(\S+)\s+(\S+)\s+(\S+)$", lines[i + 2 + k])
            assert m_v, f"{path.name} invalid vertex line: {lines[i + 2 + k]!r}"
            pt = tuple(float(m_v.group(g)) for g in (1, 2, 3))
            assert all(math.isfinite(c) for c in pt), f"Non-finite vertex in {path.name}"
            verts.append(pt)
        assert lines[i + 5] == "endloop", f"{path.name} expected 'endloop', got {lines[i + 5]!r}"
        assert lines[i + 6] == "endfacet", f"{path.name} expected 'endfacet', got {lines[i + 6]!r}"
        facets.append((normal, tuple(verts)))
        i += 7

    assert facets, f"Zero triangles in {path.name}"
    return facets


def _snap6(pt: tuple[float, float, float]) -> tuple[float, float, float]:
    return (round(pt[0], 6) + 0.0, round(pt[1], 6) + 0.0, round(pt[2], 6) + 0.0)


def _check_balanced_scad_delims(text: str, label: str):
    # 剔除 // 单行注释、/* */ 多行注释和 "..." 字符串后检查括号配对
    cleaned = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    cleaned = re.sub(r"//[^\n]*", "", cleaned)
    cleaned = re.sub(r'"(?:\\.|[^"\\])*"', '""', cleaned)
    pairs = {"{": "}", "(": ")", "[": "]"}
    closing = set(pairs.values())
    stack: list[str] = []
    for ch in cleaned:
        if ch in pairs:
            stack.append(pairs[ch])
        elif ch in closing:
            assert stack and stack.pop() == ch, f"Unbalanced delimiter {ch!r} in {label}"
    assert not stack, f"Unclosed delimiters in {label}: {stack}"


def test_cad3d_63_stl_manifold_and_63_scad():
    assert CAD3D_DIR.is_dir(), "Missing downloads/cad3d/"
    expected_stems = sorted(
        [f"dn{dn}-{slug}" for dn in DN_SIZES for slug in STD_SLUGS.values()] + list(BUNDLE_STEMS)
    )
    actual_stl = sorted(p.name for p in CAD3D_DIR.glob("*.stl"))
    actual_scad = sorted(p.name for p in CAD3D_DIR.glob("*.scad"))
    assert actual_stl == [f"{s}.stl" for s in expected_stems], (
        f"Expected 63 .stl files, mismatch: {set(actual_stl) ^ {f'{s}.stl' for s in expected_stems}}"
    )
    assert actual_scad == [f"{s}.scad" for s in expected_stems], (
        f"Expected 63 .scad files, mismatch: {set(actual_scad) ^ {f'{s}.scad' for s in expected_stems}}"
    )

    ssot = _load_flange_ssot()
    slug_to_std = {v: k for k, v in STD_SLUGS.items()}

    for stem in expected_stems:
        stl_path = CAD3D_DIR / f"{stem}.stl"
        facets = _parse_ascii_stl(stl_path)

        edge_counts: Counter[tuple[tuple[float, float, float], tuple[float, float, float]]] = Counter()
        xs: list[float] = []
        ys: list[float] = []
        zs: list[float] = []

        for normal, (v0, v1, v2) in facets:
            ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
            vx, vy, vz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
            cx = uy * vz - uz * vy
            cy = uz * vx - ux * vz
            cz = ux * vy - uy * vx
            cross_len = math.sqrt(cx * cx + cy * cy + cz * cz)
            area = 0.5 * cross_len
            assert area > 1e-6, f"Degenerate triangle (area={area}) in {stl_path.name}"

            n_len = math.sqrt(normal[0] ** 2 + normal[1] ** 2 + normal[2] ** 2)
            assert n_len > 1e-9 and abs(n_len - 1.0) <= 1e-3, (
                f"Invalid non-unit normal {normal} in {stl_path.name}"
            )
            dot = normal[0] * cx + normal[1] * cy + normal[2] * cz
            assert dot > 0.0, f"Inverted facet normal in {stl_path.name}"

            s0, s1, s2 = _snap6(v0), _snap6(v1), _snap6(v2)
            for a, b in ((s0, s1), (s1, s2), (s2, s0)):
                assert a != b, f"Zero-length snapped edge in {stl_path.name}"
                edge_counts[(a, b)] += 1

            for pt in (v0, v1, v2):
                xs.append(pt[0])
                ys.append(pt[1])
                zs.append(pt[2])

        # 闭合 2-流形有向边孪生校验：每条有向边 (u, v) 恰好出现 1 次且孪生边 (v, u) 恰好出现 1 次
        for (u, v), cnt in edge_counts.items():
            assert cnt == 1, f"Non-manifold duplicate directed edge ({cnt}x) in {stl_path.name}"
            assert edge_counts.get((v, u), 0) == 1, (
                f"Open boundary or non-manifold edge missing twin (v, u) in {stl_path.name}: {u} -> {v}"
            )

        dx = max(xs) - min(xs)
        dy = max(ys) - min(ys)
        dz = max(zs) - min(zs)
        if stem.startswith("dn"):
            dn_part, slug_part = stem.split("-", 1)
            dn_key = f"DN{int(dn_part[2:])}"
            row = ssot[(dn_key, slug_to_std[slug_part])]
            assert abs(dx - row["od_mm"]) <= 0.1, f"{stl_path.name} X span {dx:.4f} != OD {row['od_mm']}"
            assert abs(dy - row["od_mm"]) <= 0.1, f"{stl_path.name} Y span {dy:.4f} != OD {row['od_mm']}"
            assert 18.0 <= dz <= 28.0, f"{stl_path.name} Z thickness {dz:.4f} outside 18..28 mm"
        else:
            assert dx > 10.0 and dy > 10.0 and dz > 10.0, (
                f"Bundle STL {stl_path.name} bounding box unexpectedly small: {(dx, dy, dz)}"
            )

        # OpenSCAD 文件校验
        scad_path = CAD3D_DIR / f"{stem}.scad"
        scad_raw = scad_path.read_text(encoding="utf-8")
        _check_balanced_scad_delims(scad_raw, scad_path.name)
        assert "module " in scad_raw, f"Missing 'module' in {scad_path.name}"
        assert any(p in scad_raw for p in ("difference()", "union()", "cylinder(", "linear_extrude(", "cube(")), (
            f"Missing OpenSCAD primitives in {scad_path.name}"
        )
        assert "MAZELU Heat Exchange" in scad_raw, f"Missing brand header in {scad_path.name}"
        assert "sales@wxjnhr.com" in scad_raw, f"Missing sales@wxjnhr.com in {scad_path.name}"


# ---------------------------------------------------------------------------
# Suite 3: 2 个 openpyxl 多工作表活公式 .xlsx 工作簿与纯 Python 自包含公式求值门禁
# ---------------------------------------------------------------------------


def _excel_str(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _excel_num(v: Any) -> float:
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and v.strip():
        return float(v.strip())
    if v is None:
        return 0.0
    raise ValueError(f"Cannot coerce {v!r} to number")


def _excel_eq(a: Any, b: Any) -> bool:
    if isinstance(a, str) and isinstance(b, str):
        return a.lower() == b.lower()
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)
    return _excel_str(a).lower() == _excel_str(b).lower()


def _tokenize_excel_formula(expr: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue
        if ch == '"':
            j = i + 1
            buf = []
            while j < n:
                if expr[j] == '"':
                    if j + 1 < n and expr[j + 1] == '"':
                        buf.append('"')
                        j += 2
                    else:
                        j += 1
                        break
                else:
                    buf.append(expr[j])
                    j += 1
            tokens.append(("STR", "".join(buf)))
            i = j
            continue
        if ch == "'":
            j = i + 1
            buf = []
            while j < n and expr[j] != "'":
                buf.append(expr[j])
                j += 1
            j += 1
            sheet_name = "".join(buf)
            if j < n and expr[j] == "!":
                j += 1
                m_ref = re.match(r"(\$?[A-Za-z]{1,3}\$?\d+(?::\$?[A-Za-z]{1,3}\$?\d+)?)", expr[j:])
                assert m_ref, f"Invalid quoted sheet ref after {sheet_name!r} in {expr!r}"
                tokens.append(("REF", f"{sheet_name}!{m_ref.group(1)}"))
                i = j + len(m_ref.group(1))
                continue
        if expr[i : i + 2] in ("<=", ">=", "<>"):
            tokens.append(("OP", expr[i : i + 2]))
            i += 2
            continue
        if ch in "+-*/^&=<>(),:":
            tokens.append((ch if ch in "(),:" else "OP", ch))
            i += 1
            continue
        m_num = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?", expr[i:])
        if m_num:
            tokens.append(("NUM", m_num.group(0)))
            i += len(m_num.group(0))
            continue
        m_id = re.match(r"(?:[A-Za-z0-9_]+!)?\$?[A-Za-z0-9_$.]+", expr[i:])
        if m_id:
            tok = m_id.group(0)
            k = i + len(tok)
            while k < n and expr[k].isspace():
                k += 1
            if k < n and expr[k] == "(":
                tokens.append(("FUNC", tok.upper()))
            elif re.fullmatch(r"(?:[A-Za-z0-9_]+!)?\$?[A-Za-z]{1,3}\$?\d+", tok):
                tokens.append(("REF", tok))
            elif tok.upper() in ("TRUE", "FALSE"):
                tokens.append(("BOOL", tok.upper()))
            else:
                tokens.append(("IDENT", tok))
            i += len(tok)
            continue
        raise AssertionError(f"Unexpected token at pos {i} in formula {expr!r}")
    return tokens


class WorkbookEvaluator:
    """纯 Python + openpyxl Excel 2007+ 经典公式求值器（用于 CI 零外部依赖校验）。"""

    def __init__(self, wb: openpyxl.Workbook):
        self.wb = wb
        self.raw_values: dict[tuple[str, str], Any] = {}
        self.cache: dict[tuple[str, str], Any] = {}
        self.visiting: set[tuple[str, str]] = set()
        for sname in wb.sheetnames:
            ws = wb[sname]
            for row in ws.iter_rows():
                for cell in row:
                    self.raw_values[(sname, cell.coordinate)] = cell.value

    def set_cell(self, sheet: str, coord: str, value: Any):
        self.raw_values[(sheet, coord.upper())] = value
        self.cache.clear()

    def _expand_range(self, cur_sheet: str, ref_str: str) -> list[list[tuple[str, str]]]:
        if "!" in ref_str:
            sheet, rng = ref_str.split("!", 1)
        else:
            sheet, rng = cur_sheet, ref_str
        rng = rng.replace("$", "").upper()
        if ":" not in rng:
            return [[(sheet, rng)]]
        start_c, end_c = rng.split(":", 1)
        m1 = re.fullmatch(r"([A-Z]+)(\d+)", start_c)
        m2 = re.fullmatch(r"([A-Z]+)(\d+)", end_c)
        assert m1 and m2, f"Invalid range {ref_str!r}"
        c1, r1 = column_index_from_string(m1.group(1)), int(m1.group(2))
        c2, r2 = column_index_from_string(m2.group(1)), int(m2.group(2))
        grid = []
        for r in range(min(r1, r2), max(r1, r2) + 1):
            grid.append([(sheet, f"{get_column_letter(c)}{r}") for c in range(min(c1, c2), max(c1, c2) + 1)])
        return grid

    def eval_cell(self, sheet: str, coord: str) -> Any:
        key = (sheet, coord.replace("$", "").upper())
        if key in self.cache:
            return self.cache[key]
        if key in self.visiting:
            raise AssertionError(f"Circular formula reference at {key}")
        raw = self.raw_values.get(key)
        if not (isinstance(raw, str) and raw.startswith("=")):
            self.cache[key] = raw
            return raw

        self.visiting.add(key)
        try:
            tokens = _tokenize_excel_formula(raw[1:])
            ast, pos = self._parse_cmp(tokens, 0)
            assert pos == len(tokens), f"Unparsed tokens in {key}: {raw!r} at {pos}"
            val = self._eval_ast(ast, sheet)
            self.cache[key] = val
            return val
        finally:
            self.visiting.discard(key)

    # --- 递归下降解析器 ---

    def _parse_cmp(self, toks, pos):
        node, pos = self._parse_concat(toks, pos)
        while pos < len(toks) and toks[pos][0] == "OP" and toks[pos][1] in ("=", "<>", "<", "<=", ">", ">="):
            op = toks[pos][1]
            rhs, pos = self._parse_concat(toks, pos + 1)
            node = ("BIN", op, node, rhs)
        return node, pos

    def _parse_concat(self, toks, pos):
        node, pos = self._parse_add(toks, pos)
        while pos < len(toks) and toks[pos] == ("OP", "&"):
            rhs, pos = self._parse_add(toks, pos + 1)
            node = ("BIN", "&", node, rhs)
        return node, pos

    def _parse_add(self, toks, pos):
        node, pos = self._parse_mul(toks, pos)
        while pos < len(toks) and toks[pos][0] == "OP" and toks[pos][1] in ("+", "-"):
            op = toks[pos][1]
            rhs, pos = self._parse_mul(toks, pos + 1)
            node = ("BIN", op, node, rhs)
        return node, pos

    def _parse_mul(self, toks, pos):
        node, pos = self._parse_pow(toks, pos)
        while pos < len(toks) and toks[pos][0] == "OP" and toks[pos][1] in ("*", "/"):
            op = toks[pos][1]
            rhs, pos = self._parse_pow(toks, pos + 1)
            node = ("BIN", op, node, rhs)
        return node, pos

    def _parse_pow(self, toks, pos):
        node, pos = self._parse_unary(toks, pos)
        if pos < len(toks) and toks[pos] == ("OP", "^"):
            rhs, pos = self._parse_pow(toks, pos + 1)
            node = ("BIN", "^", node, rhs)
        return node, pos

    def _parse_unary(self, toks, pos):
        if pos < len(toks) and toks[pos][0] == "OP" and toks[pos][1] in ("+", "-"):
            op = toks[pos][1]
            operand, pos = self._parse_unary(toks, pos + 1)
            return ("UNARY", op, operand), pos
        return self._parse_primary(toks, pos)

    def _parse_primary(self, toks, pos):
        assert pos < len(toks), "Unexpected end of formula"
        ttype, tval = toks[pos]
        if ttype == "(":
            node, pos = self._parse_cmp(toks, pos + 1)
            assert pos < len(toks) and toks[pos][0] == ")", "Missing closing ')'"
            return node, pos + 1
        if ttype == "NUM":
            return ("LIT", float(tval)), pos + 1
        if ttype == "STR":
            return ("LIT", tval), pos + 1
        if ttype == "BOOL":
            return ("LIT", tval == "TRUE"), pos + 1
        if ttype == "FUNC":
            assert pos + 1 < len(toks) and toks[pos + 1][0] == "(", f"Expected '(' after {tval}"
            pos += 2
            args = []
            if pos < len(toks) and toks[pos][0] != ")":
                while True:
                    arg, pos = self._parse_cmp(toks, pos)
                    args.append(arg)
                    if pos < len(toks) and toks[pos][0] == ",":
                        pos += 1
                    else:
                        break
            assert pos < len(toks) and toks[pos][0] == ")", f"Missing ')' closing {tval}"
            return ("CALL", tval, args), pos + 1
        if ttype == "REF":
            if pos + 2 < len(toks) and toks[pos + 1][0] == ":" and toks[pos + 2][0] == "REF":
                end_ref = toks[pos + 2][1]
                return ("RANGE", f"{tval}:{end_ref}"), pos + 3
            return ("CELL", tval), pos + 1
        raise AssertionError(f"Unsupported token in formula: {(ttype, tval)!r}")

    def _eval_range_values(self, ast, cur_sheet: str) -> list[list[Any]]:
        if ast[0] == "RANGE":
            grid = self._expand_range(cur_sheet, ast[1])
            return [[self.eval_cell(sh, cd) for sh, cd in row] for row in grid]
        if ast[0] == "CELL":
            grid = self._expand_range(cur_sheet, ast[1])
            return [[self.eval_cell(sh, cd) for sh, cd in row] for row in grid]
        return [[self._eval_ast(ast, cur_sheet)]]

    def _eval_ast(self, ast, cur_sheet: str) -> Any:
        kind = ast[0]
        if kind == "LIT":
            return ast[1]
        if kind == "CELL":
            ref = ast[1]
            if "!" in ref:
                sh, cd = ref.split("!", 1)
            else:
                sh, cd = cur_sheet, ref
            return self.eval_cell(sh, cd)
        if kind == "RANGE":
            raise AssertionError(f"Bare range {ast[1]!r} used in scalar context")
        if kind == "UNARY":
            val = _excel_num(self._eval_ast(ast[2], cur_sheet))
            return -val if ast[1] == "-" else val
        if kind == "BIN":
            op, lhs, rhs = ast[1], ast[2], ast[3]
            lv = self._eval_ast(lhs, cur_sheet)
            rv = self._eval_ast(rhs, cur_sheet)
            if op == "&":
                return _excel_str(lv) + _excel_str(rv)
            if op == "+":
                return _excel_num(lv) + _excel_num(rv)
            if op == "-":
                return _excel_num(lv) - _excel_num(rv)
            if op == "*":
                return _excel_num(lv) * _excel_num(rv)
            if op == "/":
                denom = _excel_num(rv)
                if denom == 0.0:
                    raise ZeroDivisionError(f"Division by zero in {cur_sheet}")
                return _excel_num(lv) / denom
            if op == "^":
                return _excel_num(lv) ** _excel_num(rv)
            if op == "=":
                return _excel_eq(lv, rv)
            if op == "<>":
                return not _excel_eq(lv, rv)
            if op in ("<", "<=", ">", ">="):
                ln, rn = _excel_num(lv), _excel_num(rv)
                return {"<": ln < rn, "<=": ln <= rn, ">": ln > rn, ">=": ln >= rn}[op]
        if kind == "CALL":
            fn, args = ast[1], ast[2]
            if fn == "PI":
                return math.pi
            if fn == "IF":
                cond = bool(self._eval_ast(args[0], cur_sheet))
                if cond:
                    return self._eval_ast(args[1], cur_sheet)
                return self._eval_ast(args[2], cur_sheet) if len(args) > 2 else False
            if fn == "IFERROR":
                try:
                    return self._eval_ast(args[0], cur_sheet)
                except ZeroDivisionError:
                    return self._eval_ast(args[1], cur_sheet)
            if fn == "AND":
                return all(bool(self._eval_ast(a, cur_sheet)) for a in args)
            if fn == "OR":
                return any(bool(self._eval_ast(a, cur_sheet)) for a in args)
            if fn == "NOT":
                return not bool(self._eval_ast(args[0], cur_sheet))
            if fn == "LN":
                val = _excel_num(self._eval_ast(args[0], cur_sheet))
                assert val > 0.0, f"LN domain error ({val}) in {cur_sheet}"
                return math.log(val)
            if fn == "LOG10":
                val = _excel_num(self._eval_ast(args[0], cur_sheet))
                assert val > 0.0
                return math.log10(val)
            if fn == "EXP":
                return math.exp(_excel_num(self._eval_ast(args[0], cur_sheet)))
            if fn == "SQRT":
                val = _excel_num(self._eval_ast(args[0], cur_sheet))
                assert val >= 0.0
                return math.sqrt(val)
            if fn == "ABS":
                return abs(_excel_num(self._eval_ast(args[0], cur_sheet)))
            if fn == "ROUND":
                val = _excel_num(self._eval_ast(args[0], cur_sheet))
                digits = int(_excel_num(self._eval_ast(args[1], cur_sheet)))
                return round(val, digits)
            if fn in ("SUM", "MAX", "MIN", "AVERAGE", "COUNT", "COUNTA"):
                flat: list[Any] = []
                for a in args:
                    for row in self._eval_range_values(a, cur_sheet):
                        flat.extend(row)
                nums = [float(x) for x in flat if isinstance(x, (int, float)) and not isinstance(x, bool)]
                if fn == "SUM":
                    return sum(nums)
                if fn == "MAX":
                    return max(nums) if nums else 0.0
                if fn == "MIN":
                    return min(nums) if nums else 0.0
                if fn == "AVERAGE":
                    if not nums:
                        raise ZeroDivisionError("AVERAGE over empty numeric range")
                    return sum(nums) / len(nums)
                if fn == "COUNT":
                    return len(nums)
                if fn == "COUNTA":
                    return sum(1 for x in flat if x is not None and x != "")
            if fn == "INDEX":
                grid = self._eval_range_values(args[0], cur_sheet)
                r_idx = int(_excel_num(self._eval_ast(args[1], cur_sheet)))
                c_idx = int(_excel_num(self._eval_ast(args[2], cur_sheet))) if len(args) > 2 else 1
                assert 1 <= r_idx <= len(grid) and 1 <= c_idx <= len(grid[0]), (
                    f"INDEX out of bounds ({r_idx}, {c_idx})"
                )
                return grid[r_idx - 1][c_idx - 1]
            if fn == "MATCH":
                lookup_val = self._eval_ast(args[0], cur_sheet)
                grid = self._eval_range_values(args[1], cur_sheet)
                match_type = int(_excel_num(self._eval_ast(args[2], cur_sheet))) if len(args) > 2 else 1
                flat = [cell for row in grid for cell in row]
                assert match_type == 0, f"Expected exact MATCH(..., 0), got match_type={match_type}"
                for idx_m, item in enumerate(flat, start=1):
                    if _excel_eq(lookup_val, item):
                        return idx_m
                raise AssertionError(f"MATCH #N/A for lookup={lookup_val!r}")
        raise AssertionError(f"Unsupported Excel function: {ast}")


def test_xlsx_2_workbooks_formulas_and_evaluator():
    assert XLSX_DIR.is_dir(), "Missing downloads/xlsx/"
    actual_xlsx = sorted(p.name for p in XLSX_DIR.glob("*.xlsx"))
    assert actual_xlsx == sorted(XLSX_FILES), f"Expected {XLSX_FILES}, got {actual_xlsx}"

    for xname in XLSX_FILES:
        xp = XLSX_DIR / xname
        wb = openpyxl.load_workbook(xp, data_only=False)
        assert tuple(wb.sheetnames) == XLSX_REQUIRED_SHEETS, (
            f"{xname} sheets {wb.sheetnames} != {XLSX_REQUIRED_SHEETS}"
        )

        formula_count = 0
        for sname in wb.sheetnames:
            ws = wb[sname]
            for row in ws.iter_rows():
                for cell in row:
                    val = cell.value
                    assert not isinstance(val, ArrayFormula), (
                        f"CSE ArrayFormula forbidden in {xname}!{sname}!{cell.coordinate}"
                    )
                    if isinstance(val, str):
                        for err in EXCEL_ERRORS:
                            assert err not in val, f"Excel error literal {err} in {xname}!{sname}!{cell.coordinate}: {val!r}"
                        if val.startswith("="):
                            formula_count += 1
                            assert "_xlfn." not in val.lower(), (
                                f"_xlfn.* modern-only formula forbidden in {xname}!{sname}!{cell.coordinate}: {val!r}"
                            )

        assert formula_count >= 25, f"{xname} has only {formula_count} formulas (expected >= 25)"

        # 用自包含求值器逐一计算全部活公式（零除零错误）
        ev = WorkbookEvaluator(wb)
        eval_results: dict[str, dict[str, Any]] = {}
        for sname in ("Quote_Weight_Auditor", "Acid_Dew_Point_ND_Steel", "AHU_5Step_Survey", "Flange_60_Lookup"):
            ws = wb[sname]
            eval_results[sname] = {}
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        res = ev.eval_cell(sname, cell.coordinate)
                        assert not (isinstance(res, float) and (math.isnan(res) or math.isinf(res))), (
                            f"NaN/Inf result in {xname}!{sname}!{cell.coordinate}"
                        )
                        eval_results[sname][cell.coordinate] = res

        # 1. Acid_Dew_Point_ND_Steel: Verhoff-Banchero (8% H2O, 10 ppm SO3 -> 135.1 ± 0.6 °C)
        dew_nums = [
            v for v in eval_results["Acid_Dew_Point_ND_Steel"].values()
            if isinstance(v, (int, float)) and not isinstance(v, bool) and 134.5 <= float(v) <= 135.7
        ]
        assert dew_nums, (
            f"{xname}!Acid_Dew_Point_ND_Steel missing Verhoff-Banchero 8% H2O / 10 ppm SO3 result in 134.5..135.7 °C; "
            f"evaluated values={list(eval_results['Acid_Dew_Point_ND_Steel'].values())}"
        )

        # 2. Flange_60_Lookup: 60 条复合主键 + INDEX/MATCH 命中 DN100|GOST 33259-2015 -> 215.0 mm OD
        flange_ws = wb["Flange_60_Lookup"]
        composite_vals = {
            str(v) for v in eval_results["Flange_60_Lookup"].values() if isinstance(v, str) and "|" in v
        }
        assert len(composite_vals) >= 60, (
            f"{xname}!Flange_60_Lookup expected 60 composite DN|Standard keys, found {len(composite_vals)}"
        )
        assert "DN100|GOST 33259-2015" in composite_vals
        # 若默认查询并非 DN100 + GOST 33259-2015，验证默认或显式存在 215.0 mm 结果
        flange_nums = [
            float(v) for v in eval_results["Flange_60_Lookup"].values()
            if isinstance(v, (int, float)) and not isinstance(v, bool)
        ]
        if not any(math.isclose(n, 215.0, abs_tol=0.01) for n in flange_nums):
            # 在查找输入区定位包含 DN/GOST 下拉的单元格并置为 DN100 / GOST 33259-2015 后重算
            for row in flange_ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("DN") and "|" not in cell.value:
                        ev.set_cell("Flange_60_Lookup", cell.coordinate, "DN100")
                    elif isinstance(cell.value, str) and any(
                        s in cell.value for s in ("EN 1092-1", "HG/T 20592", "ANSI/ASME", "JIS B2220", "GOST 33259")
                    ) and not cell.value.startswith("="):
                        # 仅改写非明细表区的输入单元格（列 > F 或行 <= 10）
                        if cell.column > 6 or cell.row <= 10:
                            ev.set_cell("Flange_60_Lookup", cell.coordinate, "GOST 33259-2015")
            re_vals = [
                ev.eval_cell("Flange_60_Lookup", c.coordinate)
                for r in flange_ws.iter_rows()
                for c in r
                if isinstance(c.value, str) and c.value.startswith("=")
            ]
            flange_nums = [float(v) for v in re_vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
        assert any(math.isclose(n, 215.0, abs_tol=0.01) for n in flange_nums), (
            f"{xname}!Flange_60_Lookup INDEX/MATCH failed to return 215.0 mm for DN100|GOST 33259-2015"
        )

        # 3. Quote_Weight_Auditor: 裸芯净重 > 0（且严禁包含报价/价格公式）
        weight_nums = [
            float(v) for v in eval_results["Quote_Weight_Auditor"].values()
            if isinstance(v, (int, float)) and not isinstance(v, bool)
        ]
        assert any(n > 0.0 for n in weight_nums), f"{xname}!Quote_Weight_Auditor core mass must be > 0"
        qw_text = " ".join(
            str(c.value) for r in wb["Quote_Weight_Auditor"].iter_rows() for c in r if c.value is not None
        ).lower()
        assert "alloy multiplier" not in qw_text and "indicative non-binding engineering budget" not in qw_text

        # 4. AHU_5Step_Survey: mm 换算 > 0 且包含门洞拆分 IF 字符串判定
        ahu_vals = list(eval_results["AHU_5Step_Survey"].values())
        assert any(isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0.0 for v in ahu_vals), (
            f"{xname}!AHU_5Step_Survey mm conversion formulas returned no positive numbers"
        )
        assert any(isinstance(v, str) and len(v.strip()) > 0 for v in ahu_vals), (
            f"{xname}!AHU_5Step_Survey doorway clearance IF formula returned no string verdict"
        )


# ---------------------------------------------------------------------------
# Suite 4: 3 份 reportlab 车间挂图 PDF (pypdf 解析与防乱码门禁)
# ---------------------------------------------------------------------------


def test_pdf_3_wall_charts_pypdf():
    assert PDF_DIR.is_dir(), "Missing downloads/pdf/"
    actual_pdf = sorted(p.name for p in PDF_DIR.glob("*.pdf"))
    assert actual_pdf == sorted(PDF_FILES), f"Expected {PDF_FILES}, got {actual_pdf}"

    for pname in PDF_FILES:
        reader = PdfReader(str(PDF_DIR / pname))
        assert len(reader.pages) >= 1, f"{pname} has 0 pages"

        page_texts: list[str] = []
        for idx_p, page in enumerate(reader.pages):
            txt = page.extract_text() or ""
            non_ws = re.sub(r"\s+", "", txt)
            assert len(non_ws) >= 200, (
                f"{pname} page #{idx_p + 1} appears blank/sparse ({len(non_ws)} < 200 non-ws chars)"
            )
            assert "\ufffd" not in txt, f"Replacement char U+FFFD found in {pname} page #{idx_p + 1}"
            assert not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", txt), (
                f"Garbled control characters in {pname} page #{idx_p + 1}"
            )
            page_texts.append(txt)

        full_pdf_text = "\n".join(page_texts)
        for token in ("MAZELU Heat Exchange", "sales@wxjnhr.com", "+86 187 9561 3962"):
            assert token in full_pdf_text, f"{pname} missing required SSOT contact/brand token {token!r}"

        if "flange-wall-chart" in pname:
            for tok in ("DN100", "215", "GOST 33259", "EN 1092-1"):
                assert tok in full_pdf_text, f"{pname} missing flange data token {tok!r}"
        elif "survey-form" in pname:
            for tok in ("MOQ 1", "LH", "RH", "9.52"):
                assert tok in full_pdf_text, f"{pname} missing survey token {tok!r}"
        elif "selection-wall-chart" in pname:
            for tok in ("09CrCuSb", "GB/T 41999", "316L"):
                assert tok in full_pdf_text, f"{pname} missing metallurgy token {tok!r}"


# ---------------------------------------------------------------------------
# Suite 5: 全量数字资产（DXF/STL/SCAD/XLSX/PDF）文本提取 + SSOT VETO & 禁裸写 MAZELU 门禁
# ---------------------------------------------------------------------------


def test_all_digital_assets_ssot_veto_and_no_bare_mazelu():
    extracted_docs: list[tuple[str, str]] = []

    for p in sorted(DXF_DIR.glob("*.dxf")):
        extracted_docs.append((f"downloads/dxf/{p.name}", p.read_text(encoding="utf-8")))

    for p in sorted(CAD3D_DIR.glob("*.stl")):
        # 抽取 STL 非坐标文本行（solid/endsolid 与任何注释）
        non_geom = [
            ln for ln in p.read_text(encoding="utf-8").splitlines()
            if not ln.lstrip().startswith(("vertex ", "facet normal ", "outer loop", "endloop", "endfacet"))
        ]
        extracted_docs.append((f"downloads/cad3d/{p.name}", "\n".join(non_geom)))

    for p in sorted(CAD3D_DIR.glob("*.scad")):
        extracted_docs.append((f"downloads/cad3d/{p.name}", p.read_text(encoding="utf-8")))

    for p in sorted(XLSX_DIR.glob("*.xlsx")):
        wb = openpyxl.load_workbook(p, data_only=False)
        chunks = list(wb.sheetnames)
        for sname in wb.sheetnames:
            ws = wb[sname]
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str):
                        chunks.append(cell.value)
        extracted_docs.append((f"downloads/xlsx/{p.name}", "\n".join(chunks)))

    for p in sorted(PDF_DIR.glob("*.pdf")):
        reader = PdfReader(str(p))
        extracted_docs.append((
            f"downloads/pdf/{p.name}",
            "\n".join((pg.extract_text() or "") for pg in reader.pages),
        ))

    assert len(extracted_docs) == 72 + 63 + 63 + 2 + 3, (
        f"Unexpected total digital assets scanned: {len(extracted_docs)}"
    )

    for label, text in extracted_docs:
        hits = _run_ssot_veto_scan(text, label)
        assert not hits, f"SSOT VETO hit in {label}: {hits}"
        bare = _find_bare_mazelu(text)
        assert not bare, f"Bare MAZELU hit in {label}: {bare}"
