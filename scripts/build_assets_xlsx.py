#!/usr/bin/env python3
"""
Multi-sheet live-formula Excel (.xlsx) generator for MAZELU Heat Exchange.
Generates 2 workbooks under downloads/xlsx/:
  - mazelu-hx-engineering-suite-en.xlsx
  - mazelu-hx-engineering-suite-zh.xlsx

Uses ONLY classic uppercase Excel functions (SUM, IF, INDEX, MATCH, LN, PI, ROUND, MAX, MIN, ABS)
and explicit scalar composite helper key (=B2&"|"&C2) for INDEX/MATCH — zero CSE array
formulas and zero _xlfn.* functions. Zero price/cost formulas.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
MAT_JSON = ROOT / "data" / "finned_tube_6_processes_and_5_materials.json"
OUT_DIR = ROOT / "downloads" / "xlsx"

HDR_FILL = PatternFill("solid", fgColor="0B253A")
SUB_FILL = PatternFill("solid", fgColor="E0F2FE")
INPUT_FILL = PatternFill("solid", fgColor="FFFBEB")
OUT_FILL = PatternFill("solid", fgColor="DCFCE7")
HDR_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="0B253A")
BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="0F172A")
REG_FONT = Font(name="Calibri", size=10, color="0F172A")
THIN_SIDE = Side(border_style="thin", color="CBD5E1")
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def style_range(ws, min_col: int, min_row: int, max_col: int, max_row: int, fill=None, font=None):
    for r in range(min_row, max_row + 1):
        for c in range(min_col, max_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = CELL_BORDER
            if fill is not None:
                cell.fill = fill
            if font is not None:
                cell.font = font
            cell.alignment = Alignment(vertical="center", wrap_text=True)


def auto_fit(ws, min_width: int = 12, max_width: int = 44):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            val = str(cell.value or "")
            if val.startswith("="):
                val = "123456.78"
            max_len = max(max_len, min(max_width, len(val) + 3))
        ws.column_dimensions[col_letter].width = max(min_width, max_len)


def build_workbook(lang: str, flange_rows: List[Dict[str, Any]], mat_data: Dict[str, Any], out_path: Path) -> None:
    is_zh = lang == "zh"
    wb = openpyxl.Workbook()

    # ------------------------------------------------------------------
    # Sheet 1: Cover_SSOT
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Cover_SSOT"
    ws1["A1"] = (
        "玛泽路换热（MAZELU Heat Exchange）工业换热工程计算与审计套件"
        if is_zh
        else "MAZELU Heat Exchange — Industrial Thermal Engineering & Audit Suite"
    )
    ws1["A1"].font = TITLE_FONT
    ws1.merge_cells("A1:D1")

    cover_rows = [
        ("Field" if not is_zh else "规范条目", "Canonical SSOT Value" if not is_zh else "官方基准参数", "Scope / Notes" if not is_zh else "适用边界与说明"),
        ("Brand" if not is_zh else "品牌名称", "MAZELU Heat Exchange (玛泽路换热)", "Verified manufacturer brand" if not is_zh else "中英文统一官方品牌名"),
        ("Export Legal Entity" if not is_zh else "外贸出口主体", "Wuxi Mazelu Heat Exchange Technology Co., Ltd. (91320211MAE9BLQ11B)", "Founded 2025-01-07; parallel independent entity" if not is_zh else "成立于 2025-01-07；平行独立法人"),
        ("Domestic Legal Entity" if not is_zh else "国内主体", "Kunshan Mazelu Machinery Technology Co., Ltd. (91320583MA1MKWGX7C)", "Founded 2016-05-16; ICP Su-17044078-1" if not is_zh else "成立于 2016-05-16；苏ICP备17044078号-1"),
        ("Manufacturing Workshop" if not is_zh else "共享生产车间", "No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China", "Open Supply Hub ID: CN2026350XWG1S6" if not is_zh else "Open Supply Hub 车间编号: CN2026350XWG1S6"),
        ("Direct Engineering Desk" if not is_zh else "工程直连联系方式", "sales@wxjnhr.com | +86 187 9561 3962", "Official Site: https://www.wxjnhr.com/" if not is_zh else "官网: https://www.wxjnhr.com/"),
        ("Operating Pressure Scope" if not is_zh else "承压边界声明", "Atmospheric / < 0.1 MPa service only; EU PED 2014/68/EU Art. 4(3) SEP (no CE mark)", "No statutory pressure-vessel stamp claimed" if not is_zh else "非特种设备承压边界，未持有 ISO/ASME/CE 认证"),
        ("QA & Deliverables" if not is_zh else "出厂质检与交付", "Standard: 2D Approval Drawing before fabrication; Optional per spec: pressure-hold log, MTR, witness, ISPM-15 crate", "Budgetary quote target: 1 working day" if not is_zh else "常规预算报价目标 1 个工作日，制作前提供 2D 确认图"),
        ("5 Verified Materials" if not is_zh else "5 大白名单材质", "Copper (TP2), 304, 316L, 20# Carbon Steel, 09CrCuSb ND Steel", "Reference: data/finned_tube_6_processes_and_5_materials.json" if not is_zh else "见白名单数据集"),
        ("6 Verified Fin Processes" if not is_zh else "6 大白名单翅片工艺", "Tension-Wound, Plate Collar, G-Embedded, Bimetallic Extruded, HF Helical Welded, Brazed", "Zero unverified alloys or processes" if not is_zh else "严格限定 6 类成熟翅片成型工艺"),
    ]
    for r_idx, row_vals in enumerate(cover_rows, start=3):
        for c_idx, val in enumerate(row_vals, start=1):
            ws1.cell(row=r_idx, column=c_idx, value=val)
    style_range(ws1, 1, 3, 3, 3, fill=HDR_FILL, font=HDR_FONT)
    style_range(ws1, 1, 4, 3, 2 + len(cover_rows), font=REG_FONT)
    auto_fit(ws1, min_width=20, max_width=58)

    # ------------------------------------------------------------------
    # Sheet 2: Quote_Weight_Auditor (Zero Price/Cost Formulas)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Quote_Weight_Auditor")
    ws2["A1"] = (
        "翅片管换热器报价金属净重核验表（零价格公式，纯物理质量比对）"
        if is_zh
        else "Quote Weight Auditor — Physical Bare-Core Metal Mass & Area Comparison (Zero Price Formulas)"
    )
    ws2["A1"].font = TITLE_FONT
    ws2.merge_cells("A1:F1")

    q_headers = (
        ["序号", "工程参数", "单位", "甲方案（基准）", "乙方案（待核验）", "差值 (乙 - 甲)"]
        if is_zh
        else ["Item", "Engineering Parameter", "Unit", "Vendor A (Baseline)", "Vendor B (Candidate)", "Delta (B - A)"]
    )
    for c_idx, h in enumerate(q_headers, start=1):
        ws2.cell(row=3, column=c_idx, value=h)
    style_range(ws2, 1, 3, 6, 3, fill=HDR_FILL, font=HDR_FONT)

    q_inputs = [
        (1, "Tube Outside Diameter" if not is_zh else "基管外径", "mm", 15.88, 15.88),
        (2, "Tube Wall Thickness" if not is_zh else "基管壁厚", "mm", 1.2, 0.9),
        (3, "Effective Tube Length" if not is_zh else "单根有效管长", "m", 2.4, 2.4),
        (4, "Total Tube Count" if not is_zh else "总基管根数", "pcs", 60, 54),
        (5, "Tube Density (304=7930, Cu=8960, 20#/ND=7850)" if not is_zh else "基管密度 (304=7930, 铜=8960, 20#/ND=7850)", "kg/m3", 7930, 7930),
        (6, "Fin Outside Diameter" if not is_zh else "翅片外径", "mm", 35.0, 32.0),
        (7, "Fin Thickness" if not is_zh else "翅片厚度", "mm", 0.4, 0.3),
        (8, "Fin Pitch Density" if not is_zh else "翅片密度", "FPI", 10, 9),
        (9, "Fin Material Density (Al=2700, SS=7930, CS=7850)" if not is_zh else "翅片密度 (铝=2700, 不锈钢=7930, 碳钢=7850)", "kg/m3", 2700, 2700),
    ]
    for r_offset, (idx_n, pname, unit, va, vb) in enumerate(q_inputs, start=4):
        ws2.cell(row=r_offset, column=1, value=idx_n)
        ws2.cell(row=r_offset, column=2, value=pname)
        ws2.cell(row=r_offset, column=3, value=unit)
        ws2.cell(row=r_offset, column=4, value=va)
        ws2.cell(row=r_offset, column=5, value=vb)
        ws2.cell(row=r_offset, column=6, value=f"=ROUND(E{r_offset}-D{r_offset}, 3)")
    style_range(ws2, 1, 4, 6, 12, font=REG_FONT)
    style_range(ws2, 4, 4, 5, 12, fill=INPUT_FILL, font=BOLD_FONT)

    q_formulas = [
        (14, "T1", "Tube Cross-Section Metal Area" if not is_zh else "单根基管金属截面积", "mm2",
         "=ROUND(PI()*((D4/2)^2-((D4-2*D5)/2)^2), 3)",
         "=ROUND(PI()*((E4/2)^2-((E4-2*E5)/2)^2), 3)",
         "=ROUND(E14-D14, 3)"),
        (15, "T2", "Total Bare Tube Mass" if not is_zh else "基管总金属净重", "kg",
         "=ROUND((D14/1000000)*D6*D7*D8, 2)",
         "=ROUND((E14/1000000)*E6*E7*E8, 2)",
         "=ROUND(E15-D15, 2)"),
        (16, "F1", "Fin Count per Meter" if not is_zh else "每米翅片片数", "fins/m",
         "=ROUND(D11/0.0254, 1)",
         "=ROUND(E11/0.0254, 1)",
         "=ROUND(E16-D16, 1)"),
        (17, "F2", "Total Fin Metal Mass" if not is_zh else "翅片总金属净重", "kg",
         "=ROUND(PI()*((D9/2)^2-(D4/2)^2)/1000000*(D10/1000)*D16*D6*D7*D12, 2)",
         "=ROUND(PI()*((E9/2)^2-(E4/2)^2)/1000000*(E10/1000)*E16*E6*E7*E12, 2)",
         "=ROUND(E17-D17, 2)"),
        (18, "M1", "Total Bare-Core Metal Mass" if not is_zh else "换热芯体总金属净重", "kg",
         "=ROUND(SUM(D15,D17), 2)",
         "=ROUND(SUM(E15,E17), 2)",
         "=ROUND(E18-D18, 2)"),
        (19, "A1", "External Finned Heat-Transfer Area" if not is_zh else "外侧翅化总换热面积", "m2",
         "=ROUND(D7*D6*(PI()*D4/1000+D16*2*PI()*((D9/2)^2-(D4/2)^2)/1000000), 2)",
         "=ROUND(E7*E6*(PI()*E4/1000+E16*2*PI()*((E9/2)^2-(E4/2)^2)/1000000), 2)",
         "=ROUND(E19-D19, 2)"),
        (20, "K1", "Candidate vs Baseline Mass Variance" if not is_zh else "乙方案较甲方案重量偏差", "%",
         0.0,
         "=IF(D18>0, ROUND((E18-D18)/D18*100, 2), 0)",
         "=ROUND(E20-D20, 2)"),
        (21, "K2", "Core Weight Audit Verdict" if not is_zh else "芯体净重核验结论", "flag",
         "Baseline" if not is_zh else "基准",
         '=IF(D18>0, IF((D18-E18)/D18>0.10,"ALERT: Vendor B >10% lighter core","OK: Within 10% core mass band"), "N/A - Zero Base Mass")'
         if not is_zh
         else '=IF(D18>0, IF((D18-E18)/D18>0.10,"预警：乙方案核心金属偏轻超 10%","正常：芯体净重在 10% 区间内"), "不适用 - 基准净重为零")',
         ""),
    ]
    for r_num, code, desc, unit, f_d, f_e, f_f in q_formulas:
        ws2.cell(row=r_num, column=1, value=code)
        ws2.cell(row=r_num, column=2, value=desc)
        ws2.cell(row=r_num, column=3, value=unit)
        ws2.cell(row=r_num, column=4, value=f_d)
        ws2.cell(row=r_num, column=5, value=f_e)
        ws2.cell(row=r_num, column=6, value=f_f)
    style_range(ws2, 1, 14, 6, 21, fill=OUT_FILL, font=BOLD_FONT)
    auto_fit(ws2)

    # ------------------------------------------------------------------
    # Sheet 3: Acid_Dew_Point_ND_Steel
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Acid_Dew_Point_ND_Steel")
    ws3["A1"] = (
        "Verhoff-Banchero 烟气硫酸露点计算与 09CrCuSb (ND 钢) 选材模型（常压 < 0.1 MPa）"
        if is_zh
        else "Verhoff-Banchero Acid Dew Point & 09CrCuSb ND Steel Selector (< 0.1 MPa Atmospheric Service)"
    )
    ws3["A1"].font = TITLE_FONT
    ws3.merge_cells("A1:F1")

    adp_headers = (
        ["参数", "数值 / 公式", "单位", "工程依据与公共标准背景"]
        if is_zh
        else ["Parameter", "Value / Formula", "Unit", "Engineering Basis & Public Standard Context"]
    )
    for c_idx, h in enumerate(adp_headers, start=1):
        ws3.cell(row=3, column=c_idx, value=h)
    style_range(ws3, 1, 3, 4, 3, fill=HDR_FILL, font=HDR_FONT)

    adp_rows = [
        ("Flue Gas Moisture (H2O)" if not is_zh else "烟气水蒸气体积分数 (H2O)", 8.0, "vol %", "Typical humid exhaust input" if not is_zh else "典型含湿烟气输入"),
        ("Flue Gas SO3 Concentration" if not is_zh else "烟气三氧化硫浓度 (SO3)", 10.0, "ppmv", "Typical sulfur-bearing flue gas" if not is_zh else "典型含硫烟气输入"),
        ("Total Gas Pressure (< 0.1 MPa)" if not is_zh else "烟气总压（常压 < 0.1 MPa）", 760.0, "mmHg", "Atmospheric reference = 760 mmHg" if not is_zh else "标准大气压 760 mmHg"),
        ("Min Cold-End Tube Wall Temp" if not is_zh else "冷端最低管壁温度", 128.0, "deg C", "Measured / estimated tube skin temp" if not is_zh else "实测或估算冷端管壁温度"),
        ("Target Safety Margin" if not is_zh else "抗露点安全裕度要求", 15.0, "deg C", "Recommended wall buffer above Tdp" if not is_zh else "建议高于酸露点温度裕度"),
        ("Blank", "", "", ""),
        ("Partial Pressure P_H2O" if not is_zh else "水蒸气分压 P_H2O", "=ROUND((B4/100)*B6, 4)", "mmHg", "Formula: (H2O% / 100) * P_total"),
        ("Partial Pressure P_SO3" if not is_zh else "SO3 分压 P_SO3", "=ROUND((B5/1000000)*B6, 6)", "mmHg", "Formula: (SO3_ppmv / 1e6) * P_total"),
        ("Acid Dew Point Tdp (Verhoff-Banchero)" if not is_zh else "硫酸露点 Tdp (Verhoff-Banchero)",
         "=IF(AND(B10>0, B11>0), ROUND(1000/(2.276-0.02943*LN(B10)-0.0858*LN(B11)+0.0062*LN(B10)*LN(B11))-273.15, 2), 0)",
         "deg C", "8% H2O / 10 ppm SO3 -> ~135.16 deg C"),
        ("Wall Temperature Margin (T_wall - Tdp)" if not is_zh else "壁温安全余量 (T_wall - Tdp)",
         "=IF(AND(B10>0, B11>0), ROUND(B7-B12, 2), 0)", "deg C", "Negative = active acid condensation" if not is_zh else "负值表示处于硫酸露点冷凝区"),
        ("Recommended Tube Material" if not is_zh else "推荐管材",
         '=IF(AND(B10>0, B11>0), IF(B7<B12+B8,"09CrCuSb ND Steel (GB/T 41999)","20# Carbon Steel / 304 Stainless"), "Check H2O / SO3 / Pressure > 0")'
         if not is_zh
         else '=IF(AND(B10>0, B11>0), IF(B7<B12+B8,"09CrCuSb ND 钢 (GB/T 41999)","20# 碳钢 / 304 不锈钢"), "请确认 H2O / SO3 / 总压 > 0")',
         "selection",
         "Public standards: GB/T 41999, GB 150.2-2011, GB 3087, NB/T 47019, SH/T 3096 (50% H2SO4 at 70 deg C evaluation method)"
         if not is_zh
         else "公共标准背景：GB/T 41999、GB 150.2-2011、GB 3087、NB/T 47019、SH/T 3096（50% H2SO4 at 70°C 浸泡评价方法，非企业实测报告）"),
    ]
    for r_idx, (p, v, u, n) in enumerate(adp_rows, start=4):
        if p == "Blank":
            continue
        ws3.cell(row=r_idx, column=1, value=p)
        ws3.cell(row=r_idx, column=2, value=v)
        ws3.cell(row=r_idx, column=3, value=u)
        ws3.cell(row=r_idx, column=4, value=n)
    style_range(ws3, 1, 4, 4, 8, font=REG_FONT)
    style_range(ws3, 2, 4, 2, 8, fill=INPUT_FILL, font=BOLD_FONT)
    style_range(ws3, 1, 10, 4, 14, fill=OUT_FILL, font=BOLD_FONT)

    # Sensitivity Matrix (rows 17-23)
    sens_headers = (
        ["Case", "H2O (%)", "SO3 (ppmv)", "P_H2O (mmHg)", "P_SO3 (mmHg)", "Tdp (deg C)"]
        if not is_zh
        else ["工况", "H2O (%)", "SO3 (ppmv)", "P_H2O (mmHg)", "P_SO3 (mmHg)", "Tdp (deg C)"]
    )
    for c_idx, h in enumerate(sens_headers, start=1):
        ws3.cell(row=16, column=c_idx, value=h)
    style_range(ws3, 1, 16, 6, 16, fill=HDR_FILL, font=HDR_FONT)

    sens_cases = [
        ("Low S / Dry" if not is_zh else "低硫低湿", 5.0, 2.0),
        ("Standard 8%/10ppm" if not is_zh else "典型基准 8%/10ppm", 8.0, 10.0),
        ("Medium S" if not is_zh else "中硫烟气", 10.0, 20.0),
        ("High Moisture" if not is_zh else "高湿纺织/造纸排风", 14.0, 15.0),
        ("High Sulfur" if not is_zh else "高硫化工尾气", 10.0, 50.0),
    ]
    for idx_s, (cname, h2o_v, so3_v) in enumerate(sens_cases, start=17):
        ws3.cell(row=idx_s, column=1, value=cname)
        ws3.cell(row=idx_s, column=2, value=h2o_v)
        ws3.cell(row=idx_s, column=3, value=so3_v)
        ws3.cell(row=idx_s, column=4, value=f"=ROUND((B{idx_s}/100)*$B$6, 4)")
        ws3.cell(row=idx_s, column=5, value=f"=ROUND((C{idx_s}/1000000)*$B$6, 6)")
        ws3.cell(row=idx_s, column=6, value=f"=IF(AND(D{idx_s}>0, E{idx_s}>0), ROUND(1000/(2.276-0.02943*LN(D{idx_s})-0.0858*LN(E{idx_s})+0.0062*LN(D{idx_s})*LN(E{idx_s}))-273.15, 2), 0)")
    style_range(ws3, 1, 17, 6, 21, font=REG_FONT)
    auto_fit(ws3, min_width=14, max_width=56)

    # ------------------------------------------------------------------
    # Sheet 4: AHU_5Step_Survey
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("AHU_5Step_Survey")
    ws4["A1"] = (
        "AHU 无图旧件替换 5 步测绘表 (A×B×C×D + H/I/J/K) 与英制换算"
        if is_zh
        else "AHU No-Drawing 5-Step Field Survey (A x B x C x D + H/I/J/K) & Inch/FPI Converter"
    )
    ws4["A1"].font = TITLE_FONT
    ws4.merge_cells("A1:D1")

    ahu_headers = (
        ["测绘代号 / 项", "输入值 / 公式", "单位", "现场测量与门洞拆分说明"]
        if is_zh
        else ["Survey Code / Field", "Input / Formula", "Unit", "Field Measurement & Doorway Clearance Note"]
    )
    for c_idx, h in enumerate(ahu_headers, start=1):
        ws4.cell(row=3, column=c_idx, value=h)
    style_range(ws4, 1, 3, 4, 3, fill=HDR_FILL, font=HDR_FONT)

    ahu_rows = [
        ("A — Casing Height" if not is_zh else "A — 框体总高", 900.0, "mm", "Step 1: Measure outer flange-to-flange height" if not is_zh else "第 1 步：外框总高度"),
        ("B — Casing Length" if not is_zh else "B — 框体总长", 1650.0, "mm", "Step 1: Measure total length including header box" if not is_zh else "第 1 步：含集管箱总长度"),
        ("C — Casing Depth" if not is_zh else "C — 框体总深", 220.0, "mm", "Step 1: Airflow direction frame depth" if not is_zh else "第 1 步：迎风向框体深度"),
        ("D — Finned Length" if not is_zh else "D — 有效翅片长", 1550.0, "mm", "Step 2: Active airflow finned length" if not is_zh else "第 2 步：净迎风翅片长度"),
        ("Tube OD (Imperial)" if not is_zh else "管径 (英制)", 0.375, "inch", "3/8 in = 0.375; 1/2 in = 0.500; 5/8 in = 0.625"),
        ("Fin Density" if not is_zh else "翅片密度", 12.0, "FPI", "Count fins across 25.4 mm (1 inch)" if not is_zh else "测量 25.4 mm 内翅片片数"),
        ("Tube Rows Deep" if not is_zh else "管排数", 6, "rows", "Count rows along airflow" if not is_zh else "沿气流方向管排数"),
        ("Doorway Clear Width" if not is_zh else "机房门洞净宽", 820.0, "mm", "Minimum elevator / corridor bottleneck" if not is_zh else "走廊/电梯/机房门最窄净宽"),
        ("Handing O(0,0) View" if not is_zh else "接管左右向 O(0,0)", "LH", "LH / RH", "Step 3: Facing air inlet, headers on Left or Right" if not is_zh else "第 3 步：正对迎风面判定左进右出"),
        ("H/I/J/K — Nozzle Offsets" if not is_zh else "H/I/J/K — 接管偏移坐标", "H=120, I=110, J=140, K=110", "mm", "Step 4: Measure nozzle centers from O(0,0) frame corner" if not is_zh else "第 4 步：相对基准角点测量接管坐标"),
        ("Blank", "", "", ""),
        ("Converted Tube OD (mm)" if not is_zh else "换算基管外径 (mm)", "=ROUND(B8*25.4, 2)", "mm", "Formula: Tube_OD_in * 25.4"),
        ("Converted Fin Pitch (mm)" if not is_zh else "换算翅片节距 (mm)", "=IF(B9>0, ROUND(25.4/B9, 2), 0)", "mm", "Formula: 25.4 / FPI"),
        ("Face Airflow Area (m2)" if not is_zh else "迎风面截面积 (m2)", "=ROUND((B4/1000)*(B7/1000), 3)", "m2", "Formula: (A/1000) * (D/1000)"),
        ("Doorway Split-Coil Check" if not is_zh else "门洞分体拆卸判定",
         '=IF(MIN(B4,B6)>=B11-30,"SPLIT REQUIRED: 2-Section Modular Coil","SINGLE MODULE: Fits Doorway")'
         if not is_zh
         else '=IF(MIN(B4,B6)>=B11-30,"需要分体制作：建议拆分为上下两段模块","单台整装：可通过现有门洞")',
         "verdict", "Step 5: Verify clearance >= 30 mm margin" if not is_zh else "第 5 步：校验保留 >= 30 mm 搬运余量"),
        ("Suggested Rows per Split Section" if not is_zh else "分体参考单段高度 (mm)",
         "=IF(MIN(B4,B6)>=B11-30, ROUND(B4/2, 1), B4)", "mm", "Halved height for stacked split retrofit" if not is_zh else "上下拼接单段参考高度"),
    ]
    for r_idx, (f_name, val, unit, note) in enumerate(ahu_rows, start=4):
        if f_name == "Blank":
            continue
        ws4.cell(row=r_idx, column=1, value=f_name)
        ws4.cell(row=r_idx, column=2, value=val)
        ws4.cell(row=r_idx, column=3, value=unit)
        ws4.cell(row=r_idx, column=4, value=note)
    style_range(ws4, 1, 4, 4, 13, font=REG_FONT)
    style_range(ws4, 2, 4, 2, 13, fill=INPUT_FILL, font=BOLD_FONT)
    style_range(ws4, 1, 15, 4, 19, fill=OUT_FILL, font=BOLD_FONT)
    auto_fit(ws4, min_width=16, max_width=50)

    # ------------------------------------------------------------------
    # Sheet 5: Flange_60_Lookup (Explicit Scalar Composite Helper Key + INDEX/MATCH)
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Flange_60_Lookup")
    f_headers = (
        ["Composite_Key", "DN", "Standard", "NPS_Inch", "Pressure_Class", "OD_mm", "PCD_mm", "Bolt_Count", "Bolt_Hole_mm"]
        if not is_zh
        else ["复合主键", "通径DN", "标准体系", "英制/A制", "压力等级", "外径OD(mm)", "螺栓孔中心圆PCD(mm)", "孔数N", "孔径(mm)"]
    )
    for c_idx, h in enumerate(f_headers, start=1):
        ws5.cell(row=1, column=c_idx, value=h)
    style_range(ws5, 1, 1, 9, 1, fill=HDR_FILL, font=HDR_FONT)

    for idx_r, row in enumerate(flange_rows, start=2):
        ws5.cell(row=idx_r, column=1, value=f'=B{idx_r}&"|"&C{idx_r}')
        ws5.cell(row=idx_r, column=2, value=str(row["dn"]))
        ws5.cell(row=idx_r, column=3, value=str(row["standard"]))
        ws5.cell(row=idx_r, column=4, value=str(row["nps_inch"]))
        ws5.cell(row=idx_r, column=5, value=str(row["pressure_class"]))
        ws5.cell(row=idx_r, column=6, value=float(row["od_mm"]))
        ws5.cell(row=idx_r, column=7, value=float(row["pcd_mm"]))
        ws5.cell(row=idx_r, column=8, value=int(row["bolt_count"]))
        ws5.cell(row=idx_r, column=9, value=float(row["bolt_hole_mm"]))
    style_range(ws5, 1, 2, 9, 61, font=REG_FONT)

    # Non-CSE scalar INDEX/MATCH Lookup Block in K:L
    ws5["K1"] = "Flange Standard Lookup (Non-CSE Scalar INDEX/MATCH)" if not is_zh else "五大标准法兰速查（非数组 INDEX/MATCH）"
    ws5["K1"].font = HDR_FONT
    ws5["K1"].fill = HDR_FILL
    ws5["L1"].fill = HDR_FILL
    ws5.merge_cells("K1:L1")

    lookup_rows = [
        (3, "Input DN (e.g. DN100)" if not is_zh else "输入通径 (如 DN100)", "DN100"),
        (4, "Input Standard" if not is_zh else "输入法兰标准", "GOST 33259-2015"),
        (5, "Composite Lookup Key" if not is_zh else "复合查询键", '=L3&"|"&L4'),
        (6, "Matched Row Index (1-60)" if not is_zh else "匹配行号 (1-60)", "=MATCH(L5, A2:A61, 0)"),
        (7, "Flange OD (mm)" if not is_zh else "法兰外径 OD (mm)", "=INDEX(F2:F61, L6)"),
        (8, "Bolt Circle PCD (mm)" if not is_zh else "螺栓中心圆 PCD (mm)", "=INDEX(G2:G61, L6)"),
        (9, "Bolt Count (N)" if not is_zh else "螺栓孔数 (N)", "=INDEX(H2:H61, L6)"),
        (10, "Bolt Hole Dia. (mm)" if not is_zh else "螺栓孔径 (mm)", "=INDEX(I2:I61, L6)"),
        (11, "EN 1092-1 Reference OD (mm)" if not is_zh else "同口径欧标 EN 外径 (mm)", '=INDEX(F2:F61, MATCH(L3&"|EN 1092-1", A2:A61, 0))'),
        (12, "OD Delta vs EN 1092-1 (mm)" if not is_zh else "与欧标外径差值 (mm)", "=ROUND(L7-L11, 1)"),
        (13, "GOST -5mm / Field Trap Flag" if not is_zh else "GOST 缩径 5mm 陷阱告警",
         '=IF(ABS(L12+5)<0.1,"ALERT: GOST Row 1 OD is 5 mm smaller than EN 1092-1",IF(L12=0,"Matches EN 1092-1 OD","Divergent OD vs EN 1092-1"))'
         if not is_zh
         else '=IF(ABS(L12+5)<0.1,"告警：俄标一系外径比欧标小 5 mm",IF(L12=0,"外径与欧标一致","外径与欧标存在差异"))'),
    ]
    for r_idx, lbl, val in lookup_rows:
        ws5.cell(row=r_idx, column=11, value=lbl)
        ws5.cell(row=r_idx, column=12, value=val)
    style_range(ws5, 11, 3, 12, 4, fill=INPUT_FILL, font=BOLD_FONT)
    style_range(ws5, 11, 5, 12, 13, fill=OUT_FILL, font=BOLD_FONT)

    auto_fit(ws5, min_width=14, max_width=46)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)


def main() -> int:
    flange_rows = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    mat_data = json.loads(MAT_JSON.read_text(encoding="utf-8"))

    en_path = OUT_DIR / "mazelu-hx-engineering-suite-en.xlsx"
    zh_path = OUT_DIR / "mazelu-hx-engineering-suite-zh.xlsx"

    build_workbook("en", flange_rows, mat_data, en_path)
    build_workbook("zh", flange_rows, mat_data, zh_path)
    print(f"Generated {en_path.relative_to(ROOT)} and {zh_path.relative_to(ROOT)} cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
