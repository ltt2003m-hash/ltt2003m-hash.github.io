#!/usr/bin/env python3
"""Gate 2 独立红队回归测试：XLSX 零输入边界防护、STL 有向体积与分壳水密性、DXF R12 段序。"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
import pytest

from test_assets_integrity import (
    CAD3D_DIR,
    DXF_DIR,
    EXCEL_ERRORS,
    XLSX_DIR,
    XLSX_FILES,
    WorkbookEvaluator,
    _parse_ascii_stl,
    _parse_dxf_pairs,
    _snap6,
)


@pytest.mark.parametrize("xname", XLSX_FILES)
def test_xlsx_zero_input_guards_no_div0_or_ln_error(xname: str):
    """边界回归：输入单元置零时不得触发 #DIV/0! 或 LN(0) (#NUM!)。"""
    wb = openpyxl.load_workbook(XLSX_DIR / xname, data_only=False)

    # 1. Quote_Weight_Auditor: 基管有效长度 D6=0 / 根数 D7=0 时，E20/F20/E21 必须受 IF(D18>0,...) 保护
    for zero_coord in ("D6", "D7"):
        ev = WorkbookEvaluator(wb)
        ev.set_cell("Quote_Weight_Auditor", zero_coord, 0)
        for coord in ("E20", "F20", "E21"):
            res = ev.eval_cell("Quote_Weight_Auditor", coord)
            assert not (isinstance(res, str) and any(e in res for e in EXCEL_ERRORS)), (
                f"{xname}!Quote_Weight_Auditor!{coord} returned Excel error on {zero_coord}=0: {res!r}"
            )

    # 2. AHU_5Step_Survey: 翅片密度 B9=0 时，B16 (=25.4/B9) 必须受 IF(B9>0,...) 保护
    ev_ahu = WorkbookEvaluator(wb)
    ev_ahu.set_cell("AHU_5Step_Survey", "B9", 0)
    res_b16 = ev_ahu.eval_cell("AHU_5Step_Survey", "B16")
    assert not (isinstance(res_b16, str) and any(e in res_b16 for e in EXCEL_ERRORS)), (
        f"{xname}!AHU_5Step_Survey!B16 returned Excel error on B9=0: {res_b16!r}"
    )

    # 3. Acid_Dew_Point_ND_Steel: H2O B4=0 或 SO3 B5=0 或总压 B6=0 时，LN() 公式不得崩溃
    for zero_coord in ("B4", "B5", "B6"):
        ev_adp = WorkbookEvaluator(wb)
        ev_adp.set_cell("Acid_Dew_Point_ND_Steel", zero_coord, 0)
        for coord in ("B12", "B13", "B14"):
            res = ev_adp.eval_cell("Acid_Dew_Point_ND_Steel", coord)
            assert not (isinstance(res, str) and any(e in res for e in EXCEL_ERRORS)), (
                f"{xname}!Acid_Dew_Point_ND_Steel!{coord} returned Excel error on {zero_coord}=0: {res!r}"
            )


def test_stl_63_positive_signed_volume_and_per_shell_watertight():
    """63 份 ASCII STL（含 60 法兰 + 3 翅片管束）总体与各独立封闭壳体有向体积严格 > 0 且无开放边。"""
    stl_files = sorted(CAD3D_DIR.glob("*.stl"))
    assert len(stl_files) == 63

    for fp in stl_files:
        facets = _parse_ascii_stl(fp)
        edge_counts: Counter[tuple[tuple[float, float, float], tuple[float, float, float]]] = Counter()
        parent: dict[tuple[float, float, float], tuple[float, float, float]] = {}

        def find(x):
            while parent.get(x, x) != x:
                parent[x] = parent.get(parent[x], parent[x])
                x = parent[x]
            return x

        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[ry] = rx

        tris = []
        for _, (v0, v1, v2) in facets:
            a, b, c = _snap6(v0), _snap6(v1), _snap6(v2)
            tris.append((a, b, c))
            union(a, b)
            union(b, c)
            for u, v in ((a, b), (b, c), (c, a)):
                edge_counts[(u, v)] += 1

        for (u, v), cnt in edge_counts.items():
            assert cnt == 1 and edge_counts.get((v, u), 0) == 1, (
                f"Non-watertight or non-manifold edge in {fp.name}"
            )

        shell_vols: dict[tuple[float, float, float], float] = defaultdict(float)
        total_vol = 0.0
        for a, b, c in tris:
            cx = b[1] * c[2] - b[2] * c[1]
            cy = b[2] * c[0] - b[0] * c[2]
            cz = b[0] * c[1] - b[1] * c[0]
            dv = (a[0] * cx + a[1] * cy + a[2] * cz) / 6.0
            total_vol += dv
            shell_vols[find(a)] += dv

        assert total_vol > 0.0, f"{fp.name} signed volume <= 0 ({total_vol})"
        assert all(v > 0.0 for v in shell_vols.values()), (
            f"{fp.name} has inside-out shell with signed volume <= 0: {min(shell_vols.values())}"
        )


def test_dxf_r12_section_order_and_gost_dn100():
    """校验所有 72 份 DXF 严格遵循 HEADER->TABLES->BLOCKS->ENTITIES->EOF 段序及 GOST DN100 基准值。"""
    dxf_files = sorted(DXF_DIR.glob("*.dxf"))
    assert len(dxf_files) == 72

    for fp in dxf_files:
        pairs = _parse_dxf_pairs(fp.read_text(encoding="utf-8"))
        sec_order = [
            pairs[i + 1][1]
            for i in range(len(pairs) - 1)
            if pairs[i] == (0, "SECTION") and pairs[i + 1][0] == 2
        ]
        assert sec_order == ["HEADER", "TABLES", "BLOCKS", "ENTITIES"], (
            f"{fp.name} invalid R12 section order: {sec_order}"
        )
        assert pairs[-1] == (0, "EOF")

    gost100_pairs = _parse_dxf_pairs((DXF_DIR / "dn100-gost-33259.dxf").read_text(encoding="utf-8"))
    circles = []
    i = 0
    in_ent = False
    while i < len(gost100_pairs):
        if gost100_pairs[i] == (0, "SECTION") and gost100_pairs[i + 1] == (2, "ENTITIES"):
            in_ent = True
            i += 2
            continue
        if in_ent and gost100_pairs[i] == (0, "ENDSEC"):
            break
        if in_ent and gost100_pairs[i] == (0, "CIRCLE"):
            i += 1
            d = {}
            while i < len(gost100_pairs) and gost100_pairs[i][0] != 0:
                d[gost100_pairs[i][0]] = gost100_pairs[i][1]
                i += 1
            circles.append((float(d[10]), float(d[20]), float(d[40])))
            continue
        i += 1

    max_c = max(circles, key=lambda c: c[2])
    cx0, cy0 = max_c[0], max_c[1]
    concentric = sorted(round(2 * r, 3) for cx, cy, r in circles if math.hypot(cx - cx0, cy - cy0) < 1e-4)
    holes = [c for c in circles if math.hypot(c[0] - cx0, c[1] - cy0) > 1e-4]
    assert concentric == [100.0, 180.0, 215.0]
    assert len(holes) == 8
