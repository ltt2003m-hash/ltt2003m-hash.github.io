#!/usr/bin/env python3
"""
Strict ASCII DXF R12 (AC1009) generator for MAZELU Heat Exchange.
Generates 72 pure-ASCII R12 DXF files under downloads/dxf/:
  - 60 individual flange drawings: dn{dn}-{std_slug}.dxf
  - 12 five-standard overlay comparisons: dn{dn}-5std-overlay.dxf

Uses Python 3 stdlib only. Strictly avoids R2000+ markers (100 AcDb*, $INSUNITS)
and orphan ENDBLK lines so AutoCAD, FreeCAD, SolidWorks, and LibreCAD open cleanly.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
OUT_DIR = ROOT / "downloads" / "dxf"

DN_ORDER = [25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300]

STANDARD_ORDER = [
    "HG/T 20592-2009",
    "EN 1092-1",
    "ANSI/ASME B16.5",
    "JIS B2220",
    "GOST 33259-2015",
]

STD_SLUGS = {
    "HG/T 20592-2009": "hgt20592",
    "EN 1092-1": "en1092-1",
    "ANSI/ASME B16.5": "ansi-b16-5",
    "JIS B2220": "jis-b2220",
    "GOST 33259-2015": "gost-33259",
}

STD_ASCII_SHORT = {
    "HG/T 20592-2009": "HG/T 20592-2009 PN16",
    "EN 1092-1": "EN 1092-1 PN16",
    "ANSI/ASME B16.5": "ANSI/ASME B16.5 Class 150",
    "JIS B2220": "JIS B2220 10K",
    "GOST 33259-2015": "GOST 33259-2015 PN16 Row 1",
}

STD_LAYERS = {
    "HG/T 20592-2009": ("HGT20592", 5, "CONTINUOUS"),
    "EN 1092-1": ("EN1092_1", 4, "CONTINUOUS"),
    "ANSI/ASME B16.5": ("ANSI_B16_5", 2, "DASHDOT"),
    "JIS B2220": ("JIS_B2220", 3, "CONTINUOUS"),
    "GOST 33259-2015": ("GOST_33259", 1, "DASHDOT"),
}


def pair(code: int, value: Any) -> str:
    return f"{code}\n{value}"


def dxf_header(extmin: Tuple[float, float], extmax: Tuple[float, float]) -> List[str]:
    return [
        pair(0, "SECTION"),
        pair(2, "HEADER"),
        pair(9, "$ACADVER"),
        pair(1, "AC1009"),
        pair(9, "$MEASUREMENT"),
        pair(70, 1),
        pair(9, "$LUNITS"),
        pair(70, 2),
        pair(9, "$EXTMIN"),
        pair(10, f"{extmin[0]:.4f}"),
        pair(20, f"{extmin[1]:.4f}"),
        pair(30, "0.0"),
        pair(9, "$EXTMAX"),
        pair(10, f"{extmax[0]:.4f}"),
        pair(20, f"{extmax[1]:.4f}"),
        pair(30, "0.0"),
        pair(0, "ENDSEC"),
    ]


def dxf_tables(layers: List[Tuple[str, int, str]]) -> List[str]:
    lines: List[str] = [
        pair(0, "SECTION"),
        pair(2, "TABLES"),
        # LTYPE table
        pair(0, "TABLE"),
        pair(2, "LTYPE"),
        pair(70, 2),
        # CONTINUOUS
        pair(0, "LTYPE"),
        pair(2, "CONTINUOUS"),
        pair(70, 0),
        pair(3, "Solid line"),
        pair(72, 65),
        pair(73, 0),
        pair(40, "0.0"),
        # DASHDOT
        pair(0, "LTYPE"),
        pair(2, "DASHDOT"),
        pair(70, 0),
        pair(3, "Dash dot __ . __ . __"),
        pair(72, 65),
        pair(73, 4),
        pair(40, "15.0"),
        pair(49, "10.0"),
        pair(49, "-2.5"),
        pair(49, "0.0"),
        pair(49, "-2.5"),
        pair(0, "ENDTAB"),
        # LAYER table
        pair(0, "TABLE"),
        pair(2, "LAYER"),
        pair(70, len(layers)),
    ]
    for name, color, ltype in layers:
        lines.extend([
            pair(0, "LAYER"),
            pair(2, name),
            pair(70, 0),
            pair(62, color),
            pair(6, ltype),
        ])
    lines.extend([
        pair(0, "ENDTAB"),
        pair(0, "ENDSEC"),
    ])
    return lines


def dxf_blocks_empty() -> List[str]:
    return [
        pair(0, "SECTION"),
        pair(2, "BLOCKS"),
        pair(0, "ENDSEC"),
    ]


def entity_circle(layer: str, cx: float, cy: float, radius: float, color: int | None = None) -> List[str]:
    parts = [
        pair(0, "CIRCLE"),
        pair(8, layer),
    ]
    if color is not None:
        parts.append(pair(62, color))
    parts.extend([
        pair(10, f"{cx:.6f}"),
        pair(20, f"{cy:.6f}"),
        pair(30, "0.0"),
        pair(40, f"{radius:.6f}"),
    ])
    return parts


def entity_line(layer: str, x1: float, y1: float, x2: float, y2: float) -> List[str]:
    return [
        pair(0, "LINE"),
        pair(8, layer),
        pair(10, f"{x1:.6f}"),
        pair(20, f"{y1:.6f}"),
        pair(30, "0.0"),
        pair(11, f"{x2:.6f}"),
        pair(21, f"{y2:.6f}"),
        pair(31, "0.0"),
    ]


def entity_text(layer: str, x: float, y: float, height: float, text: str) -> List[str]:
    ascii_text = text.encode("ascii", "replace").decode("ascii")
    return [
        pair(0, "TEXT"),
        pair(8, layer),
        pair(10, f"{x:.4f}"),
        pair(20, f"{y:.4f}"),
        pair(30, "0.0"),
        pair(40, f"{height:.2f}"),
        pair(1, ascii_text),
    ]


def build_individual_dxf(row: Dict[str, Any]) -> str:
    dn_mm = int(row["dn_mm"])
    std = str(row["standard"])
    nps = str(row["nps_inch"]).replace('"', " in")
    od_mm = float(row["od_mm"])
    pcd_mm = float(row["pcd_mm"])
    bolt_count = int(row["bolt_count"])
    hole_mm = float(row["bolt_hole_mm"])
    pclass = str(row["pressure_class"])

    r_bore = dn_mm / 2.0
    r_od = od_mm / 2.0
    r_pcd = pcd_mm / 2.0
    r_hole = hole_mm / 2.0
    extent = r_od + 25.0

    layers = [
        ("0", 7, "CONTINUOUS"),
        ("OUTLINE", 7, "CONTINUOUS"),
        ("BORE", 4, "CONTINUOUS"),
        ("PCD", 1, "DASHDOT"),
        ("BOLT_HOLES", 3, "CONTINUOUS"),
        ("CENTERLINE", 8, "DASHDOT"),
        ("TITLEBLOCK", 2, "CONTINUOUS"),
    ]

    lines: List[str] = []
    lines.extend(dxf_header((-extent, -extent - 55.0), (extent, extent)))
    lines.extend(dxf_tables(layers))
    lines.extend(dxf_blocks_empty())

    lines.extend([pair(0, "SECTION"), pair(2, "ENTITIES")])
    # Centerlines
    lines.extend(entity_line("CENTERLINE", -r_od - 15.0, 0.0, r_od + 15.0, 0.0))
    lines.extend(entity_line("CENTERLINE", 0.0, -r_od - 15.0, 0.0, r_od + 15.0))

    # Concentric circles
    lines.extend(entity_circle("OUTLINE", 0.0, 0.0, r_od))
    lines.extend(entity_circle("BORE", 0.0, 0.0, r_bore))
    lines.extend(entity_circle("PCD", 0.0, 0.0, r_pcd))

    # Straddling bolt holes
    for i in range(bolt_count):
        theta = (2.0 * math.pi * i / bolt_count) + (math.pi / bolt_count)
        bx = r_pcd * math.cos(theta)
        by = r_pcd * math.sin(theta)
        lines.extend(entity_circle("BOLT_HOLES", bx, by, r_hole))

    # Pure ASCII title block
    tx = -r_od
    ty = -r_od - 18.0
    th = max(3.5, round(od_mm * 0.022, 2))
    step = th * 1.8
    lines.extend(entity_text("TITLEBLOCK", tx, ty, th, f"MAZELU Heat Exchange | DN{dn_mm} ({nps}) {std} {pclass}"))
    lines.extend(entity_text("TITLEBLOCK", tx, ty - step, th * 0.85, f"OD {od_mm:g} mm | Bore {dn_mm} mm | PCD {pcd_mm:g} mm | {bolt_count}x Dia.{hole_mm:g} mm"))
    lines.extend(entity_text("TITLEBLOCK", tx, ty - 2 * step, th * 0.8, "Wuxi Hudai Workshop (CN2026350XWG1S6) | sales@wxjnhr.com | +86 187 9561 3962"))
    lines.extend(entity_text("TITLEBLOCK", tx, ty - 3 * step, th * 0.75, "Scope: Atmospheric / < 0.1 MPa service | 2D Approval Drawing before fabrication"))

    lines.extend([pair(0, "ENDSEC"), pair(0, "EOF")])
    return "\n".join(lines) + "\n"


def build_overlay_dxf(dn_mm: int, rows_by_std: Dict[str, Dict[str, Any]]) -> str:
    max_od = max(float(r["od_mm"]) for r in rows_by_std.values())
    r_max = max_od / 2.0
    r_bore = dn_mm / 2.0
    extent = r_max + 30.0

    layers = [
        ("0", 7, "CONTINUOUS"),
        ("BORE", 7, "CONTINUOUS"),
        ("CENTERLINE", 8, "DASHDOT"),
        ("TITLEBLOCK", 7, "CONTINUOUS"),
    ]
    for std in STANDARD_ORDER:
        layers.append(STD_LAYERS[std])

    lines: List[str] = []
    lines.extend(dxf_header((-extent, -extent - 85.0), (extent, extent)))
    lines.extend(dxf_tables(layers))
    lines.extend(dxf_blocks_empty())

    lines.extend([pair(0, "SECTION"), pair(2, "ENTITIES")])
    lines.extend(entity_line("CENTERLINE", -r_max - 15.0, 0.0, r_max + 15.0, 0.0))
    lines.extend(entity_line("CENTERLINE", 0.0, -r_max - 15.0, 0.0, r_max + 15.0))
    lines.extend(entity_circle("BORE", 0.0, 0.0, r_bore))

    tx = -r_max
    ty = -r_max - 18.0
    th = max(3.5, round(max_od * 0.02, 2))
    step = th * 1.65

    lines.extend(entity_text("TITLEBLOCK", tx, ty, th, f"MAZELU Heat Exchange | DN{dn_mm} 5-Standard Overlay Comparison (mm)"))
    lines.extend(entity_text("TITLEBLOCK", tx, ty - step, th * 0.8, "Wuxi Hudai Workshop (CN2026350XWG1S6) | sales@wxjnhr.com | +86 187 9561 3962"))

    for idx, std in enumerate(STANDARD_ORDER):
        r = rows_by_std[std]
        layer_name, color, _ = STD_LAYERS[std]
        od_mm = float(r["od_mm"])
        pcd_mm = float(r["pcd_mm"])
        bolt_count = int(r["bolt_count"])
        hole_mm = float(r["bolt_hole_mm"])
        r_od = od_mm / 2.0
        r_pcd = pcd_mm / 2.0
        r_hole = hole_mm / 2.0

        lines.extend(entity_circle(layer_name, 0.0, 0.0, r_od, color=color))
        lines.extend(entity_circle(layer_name, 0.0, 0.0, r_pcd, color=color))
        for i in range(bolt_count):
            theta = (2.0 * math.pi * i / bolt_count) + (math.pi / bolt_count)
            bx = r_pcd * math.cos(theta)
            by = r_pcd * math.sin(theta)
            lines.extend(entity_circle(layer_name, bx, by, r_hole, color=color))

        lines.extend(
            entity_text(
                layer_name,
                tx,
                ty - (idx + 2) * step,
                th * 0.78,
                f"{STD_ASCII_SHORT[std]}: OD {od_mm:g} | PCD {pcd_mm:g} | {bolt_count}x Dia.{hole_mm:g} mm",
            )
        )

    lines.extend([pair(0, "ENDSEC"), pair(0, "EOF")])
    return "\n".join(lines) + "\n"


def main() -> int:
    rows: List[Dict[str, Any]] = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    grouped: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(int(row["dn_mm"]), {})[str(row["standard"])] = row

    assert sorted(grouped.keys()) == DN_ORDER
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    count = 0
    for dn_mm in DN_ORDER:
        for std in STANDARD_ORDER:
            row = grouped[dn_mm][std]
            out_path = OUT_DIR / f"dn{dn_mm}-{STD_SLUGS[std]}.dxf"
            out_path.write_text(build_individual_dxf(row), encoding="ascii")
            count += 1

        overlay_path = OUT_DIR / f"dn{dn_mm}-5std-overlay.dxf"
        overlay_path.write_text(build_overlay_dxf(dn_mm, grouped[dn_mm]), encoding="ascii")
        count += 1

    print(f"Generated {count} strict ASCII DXF R12 (AC1009) files in {OUT_DIR.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
