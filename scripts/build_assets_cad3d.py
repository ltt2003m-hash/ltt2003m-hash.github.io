#!/usr/bin/env python3
"""
Watertight 2-manifold ASCII STL and parametric OpenSCAD (.scad) generator
for MAZELU Heat Exchange (Python 3 stdlib only).

Generates 63 .stl + 63 .scad files under downloads/cad3d/:
  - 60 flange ring 3D models: dn{dn}-{std_slug}.{stl,scad}
    Constructed via N-sector geometric decomposition with round(coord, 6)
    shared-boundary vertex snapping (zero cracks, zero T-junctions, closed 2-manifold).
  - 3 representative finned-tube bundle 3D models:
    - finned-tube-bundle-9.52mm-ahu.{stl,scad}
    - finned-tube-bundle-15.88mm-steam.{stl,scad}
    - finned-tube-bundle-25mm-nd09-flue.{stl,scad}
    Constructed as non-overlapping closed 2-manifold sub-solids.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "global_flange_dimensions_dn25_dn300_5std.json"
OUT_DIR = ROOT / "downloads" / "cad3d"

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

FLANGE_THICKNESS_MM = {
    25: 18.0,
    32: 18.0,
    40: 18.0,
    50: 20.0,
    65: 20.0,
    80: 20.0,
    100: 22.0,
    125: 22.0,
    150: 24.0,
    200: 24.0,
    250: 26.0,
    300: 28.0,
}

Point3 = Tuple[float, float, float]
Tri = Tuple[Point3, Point3, Point3]


def snap3(x: float, y: float, z: float) -> Point3:
    sx = round(x, 6)
    sy = round(y, 6)
    sz = round(z, 6)
    return (0.0 if sx == -0.0 else sx, 0.0 if sy == -0.0 else sy, 0.0 if sz == -0.0 else sz)


def snap2(x: float, y: float) -> Tuple[float, float]:
    sx = round(x, 6)
    sy = round(y, 6)
    return (0.0 if sx == -0.0 else sx, 0.0 if sy == -0.0 else sy)


def tri_normal(p0: Point3, p1: Point3, p2: Point3) -> Point3:
    ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    mag = math.sqrt(nx * nx + ny * ny + nz * nz)
    if mag <= 1e-12:
        raise ValueError(f"Degenerate triangle encountered: {p0}, {p1}, {p2}")
    return (nx / mag, ny / mag, nz / mag)


def format_ascii_stl(solid_name: str, triangles: List[Tri]) -> str:
    lines: List[str] = [f"solid {solid_name}"]
    for p0, p1, p2 in triangles:
        nx, ny, nz = tri_normal(p0, p1, p2)
        lines.append(f"  facet normal {nx:.6f} {ny:.6f} {nz:.6f}")
        lines.append("    outer loop")
        lines.append(f"      vertex {p0[0]:.6f} {p0[1]:.6f} {p0[2]:.6f}")
        lines.append(f"      vertex {p1[0]:.6f} {p1[1]:.6f} {p1[2]:.6f}")
        lines.append(f"      vertex {p2[0]:.6f} {p2[1]:.6f} {p2[2]:.6f}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append(f"endsolid {solid_name}")
    return "\n".join(lines) + "\n"


def build_flange_triangles(row: Dict[str, Any]) -> List[Tri]:
    dn_mm = int(row["dn_mm"])
    od_mm = float(row["od_mm"])
    pcd_mm = float(row["pcd_mm"])
    n_bolts = int(row["bolt_count"])
    hole_mm = float(row["bolt_hole_mm"])
    thickness = FLANGE_THICKNESS_MM[dn_mm]

    r_bore = dn_mm / 2.0
    r_od = od_mm / 2.0
    r_pcd = pcd_mm / 2.0
    r_hole = hole_mm / 2.0

    k_arc = 8
    k_spoke = 4
    spoke_fracs = [s / float(k_spoke) for s in range(k_spoke)]  # [0.0, 0.25, 0.5, 0.75]

    def polar_on_spoke(r_val: float, k_idx: int) -> Tuple[float, float]:
        k_wrap = k_idx % n_bolts
        ang = 2.0 * math.pi * k_wrap / float(n_bolts)
        return snap2(r_val * math.cos(ang), r_val * math.sin(ang))

    def polar_on_arc(r_val: float, sector_idx: int, step_idx: int) -> Tuple[float, float]:
        if step_idx == 0:
            return polar_on_spoke(r_val, sector_idx)
        if step_idx == k_arc:
            return polar_on_spoke(r_val, sector_idx + 1)
        ang = 2.0 * math.pi * (sector_idx + step_idx / float(k_arc)) / float(n_bolts)
        return snap2(r_val * math.cos(ang), r_val * math.sin(ang))

    triangles: List[Tri] = []

    for i in range(n_bolts):
        theta_h = 2.0 * math.pi * i / float(n_bolts) + math.pi / float(n_bolts)
        hx = r_pcd * math.cos(theta_h)
        hy = r_pcd * math.sin(theta_h)

        # Build 24 perimeter vertices in CCW order around (hx, hy)
        perim: List[Tuple[float, float]] = []
        # 1. Left spoke (Bore -> Outer, k=i)
        for frac in spoke_fracs:
            r_val = r_bore + (r_od - r_bore) * frac
            perim.append(polar_on_spoke(r_val, i))
        # 2. Outer arc (step 0..k_arc-1)
        for s in range(k_arc):
            perim.append(polar_on_arc(r_od, i, s))
        # 3. Right spoke (Outer -> Bore, k=i+1)
        for frac in [1.0 - f for f in spoke_fracs]:
            r_val = r_bore + (r_od - r_bore) * frac
            perim.append(polar_on_spoke(r_val, i + 1))
        # 4. Bore arc (step k_arc down to 1)
        for s in range(k_arc, 0, -1):
            perim.append(polar_on_arc(r_bore, i, s))

        n_perim = len(perim)  # 24
        hole_pts: List[Tuple[float, float]] = []
        for px, py in perim:
            alpha = math.atan2(py - hy, px - hx)
            hole_pts.append(snap2(hx + r_hole * math.cos(alpha), hy + r_hole * math.sin(alpha)))

        # Top and bottom cap quads between perim[m] and hole_pts[m]
        for m in range(n_perim):
            mn = (m + 1) % n_perim
            pm_t = snap3(perim[m][0], perim[m][1], thickness)
            pmn_t = snap3(perim[mn][0], perim[mn][1], thickness)
            qm_t = snap3(hole_pts[m][0], hole_pts[m][1], thickness)
            qmn_t = snap3(hole_pts[mn][0], hole_pts[mn][1], thickness)

            pm_b = snap3(perim[m][0], perim[m][1], 0.0)
            pmn_b = snap3(perim[mn][0], perim[mn][1], 0.0)
            qm_b = snap3(hole_pts[m][0], hole_pts[m][1], 0.0)
            qmn_b = snap3(hole_pts[mn][0], hole_pts[mn][1], 0.0)

            # Top cap (normal +Z)
            triangles.append((pm_t, pmn_t, qmn_t))
            triangles.append((pm_t, qmn_t, qm_t))

            # Bottom cap (normal -Z)
            triangles.append((pm_b, qmn_b, pmn_b))
            triangles.append((pm_b, qm_b, qmn_b))

            # Bolt hole inner wall (outward normal into hole)
            triangles.append((qmn_b, qm_b, qm_t))
            triangles.append((qmn_b, qm_t, qmn_t))

            # Outer arc vertical wall (m in 4..11) and Bore arc vertical wall (m in 16..23)
            if (k_spoke <= m < k_spoke + k_arc) or (2 * k_spoke + k_arc <= m < n_perim):
                triangles.append((pm_b, pmn_b, pmn_t))
                triangles.append((pm_b, pmn_t, pm_t))

    return triangles


def build_flange_scad(row: Dict[str, Any]) -> str:
    dn_mm = int(row["dn_mm"])
    std = str(row["standard"])
    pclass = str(row["pressure_class"])
    od_mm = float(row["od_mm"])
    pcd_mm = float(row["pcd_mm"])
    n_bolts = int(row["bolt_count"])
    hole_mm = float(row["bolt_hole_mm"])
    thickness = FLANGE_THICKNESS_MM[dn_mm]
    slug = STD_SLUGS[std]
    return f"""// MAZELU Heat Exchange Parametric 3D Flange Model
// Workshop: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)
// Direct Engineering Desk: sales@wxjnhr.com | Tel / WhatsApp: +86 187 9561 3962
// Scope: Atmospheric / < 0.1 MPa service | 2D Approval Drawing before fabrication
// Compatibility: AutoCAD / FreeCAD / SolidWorks / OpenSCAD | GrabCAD / TraceParts / 3D ContentCentral ready

dn_mm = {dn_mm};
od_mm = {od_mm:g};
pcd_mm = {pcd_mm:g};
bolt_count = {n_bolts};
bolt_hole_mm = {hole_mm:g};
flange_thickness_mm = {thickness:g};
standard_label = "{std} ({pclass})";

module flange_{dn_mm}_{slug}($fn = 96) {{
    linear_extrude(height = flange_thickness_mm) {{
        difference() {{
            circle(d = od_mm);
            circle(d = dn_mm);
            for (i = [0 : bolt_count - 1]) {{
                theta = (360 / bolt_count) * i + (180 / bolt_count);
                rotate([0, 0, theta])
                    translate([pcd_mm / 2, 0, 0])
                        circle(d = bolt_hole_mm);
            }}
        }}
    }}
}}

flange_{dn_mm}_{slug}();
"""


# ---------------------------------------------------------------------------
# 3 Representative Finned-Tube Bundles (Disjoint Watertight 2-Manifold Solids)
# ---------------------------------------------------------------------------


def make_box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> List[Tri]:
    p000 = snap3(x0, y0, z0)
    p100 = snap3(x1, y0, z0)
    p110 = snap3(x1, y1, z0)
    p010 = snap3(x0, y1, z0)
    p001 = snap3(x0, y0, z1)
    p101 = snap3(x1, y0, z1)
    p111 = snap3(x1, y1, z1)
    p011 = snap3(x0, y1, z1)
    return [
        # Bottom (-Z)
        (p000, p010, p110),
        (p000, p110, p100),
        # Top (+Z)
        (p001, p101, p111),
        (p001, p111, p011),
        # Front (-Y)
        (p000, p100, p101),
        (p000, p101, p001),
        # Back (+Y)
        (p010, p011, p111),
        (p010, p111, p110),
        # Left (-X)
        (p000, p001, p011),
        (p000, p011, p010),
        # Right (+X)
        (p100, p110, p111),
        (p100, p111, p101),
    ]


def make_cylinder_x(x0: float, x1: float, cy: float, cz: float, radius: float, segs: int = 20) -> List[Tri]:
    tris: List[Tri] = []
    c0 = snap3(x0, cy, cz)
    c1 = snap3(x1, cy, cz)
    ring0: List[Point3] = []
    ring1: List[Point3] = []
    for k in range(segs):
        ang = 2.0 * math.pi * k / float(segs)
        py = cy + radius * math.cos(ang)
        pz = cz + radius * math.sin(ang)
        ring0.append(snap3(x0, py, pz))
        ring1.append(snap3(x1, py, pz))

    for k in range(segs):
        kn = (k + 1) % segs
        # Left cap (-X)
        tris.append((c0, ring0[kn], ring0[k]))
        # Right cap (+X)
        tris.append((c1, ring1[k], ring1[kn]))
        # Lateral wall
        tris.append((ring0[k], ring0[kn], ring1[kn]))
        tris.append((ring0[k], ring1[kn], ring1[k]))
    return tris


def make_annulus_x(x0: float, x1: float, cy: float, cz: float, r_in: float, r_out: float, segs: int = 20) -> List[Tri]:
    tris: List[Tri] = []
    in0: List[Point3] = []
    in1: List[Point3] = []
    out0: List[Point3] = []
    out1: List[Point3] = []
    for k in range(segs):
        ang = 2.0 * math.pi * k / float(segs)
        ca, sa = math.cos(ang), math.sin(ang)
        in0.append(snap3(x0, cy + r_in * ca, cz + r_in * sa))
        in1.append(snap3(x1, cy + r_in * ca, cz + r_in * sa))
        out0.append(snap3(x0, cy + r_out * ca, cz + r_out * sa))
        out1.append(snap3(x1, cy + r_out * ca, cz + r_out * sa))

    for k in range(segs):
        kn = (k + 1) % segs
        # Left annular cap (-X)
        tris.append((in0[k], out0[kn], out0[k]))
        tris.append((in0[k], in0[kn], out0[kn]))
        # Right annular cap (+X)
        tris.append((in1[k], out1[k], out1[kn]))
        tris.append((in1[k], out1[kn], in1[kn]))
        # Outer wall
        tris.append((out0[k], out0[kn], out1[kn]))
        tris.append((out0[k], out1[kn], out1[k]))
        # Inner wall
        tris.append((in0[kn], in0[k], in1[k]))
        tris.append((in0[kn], in1[k], in1[kn]))
    return tris


BUNDLE_SPECS: List[Dict[str, Any]] = [
    {
        "slug": "finned-tube-bundle-9.52mm-ahu",
        "title": "9.52 mm Copper Tube + Plate-Collar Aluminum Fin AHU Coil Bundle",
        "material": "Copper Tube (TP2) + Aluminum Fins (Plate Collar)",
        "tube_od_mm": 9.52,
        "fin_od_mm": 21.0,
        "fin_thick_mm": 0.4,
        "fin_count": 24,
        "rows": 2,
        "tubes_per_row": 4,
        "pitch_y_mm": 25.4,
        "pitch_z_mm": 22.0,
        "length_mm": 300.0,
        "sheet_thick_mm": 3.0,
    },
    {
        "slug": "finned-tube-bundle-15.88mm-steam",
        "title": "15.88 mm Carbon/304 Tube + Tension-Wound Fin Steam Air Heater Bundle",
        "material": "20# Carbon Steel / 304 Stainless Tube + Tension-Wound L/KL Fins",
        "tube_od_mm": 15.88,
        "fin_od_mm": 35.0,
        "fin_thick_mm": 0.6,
        "fin_count": 22,
        "rows": 2,
        "tubes_per_row": 3,
        "pitch_y_mm": 40.0,
        "pitch_z_mm": 36.0,
        "length_mm": 400.0,
        "sheet_thick_mm": 5.0,
    },
    {
        "slug": "finned-tube-bundle-25mm-nd09-flue",
        "title": "25 mm 09CrCuSb ND Steel + HF-Welded Helical Fin Flue-Gas Air Preheater Bundle",
        "material": "09CrCuSb ND Steel (GB/T 41999) + HF Helical Welded Fins",
        "tube_od_mm": 25.0,
        "fin_od_mm": 50.0,
        "fin_thick_mm": 1.2,
        "fin_count": 20,
        "rows": 2,
        "tubes_per_row": 3,
        "pitch_y_mm": 58.0,
        "pitch_z_mm": 52.0,
        "length_mm": 500.0,
        "sheet_thick_mm": 8.0,
    },
]


def build_bundle_triangles(spec: Dict[str, Any]) -> List[Tri]:
    tube_r = spec["tube_od_mm"] / 2.0
    fin_r_in = tube_r + 0.05
    fin_r_out = spec["fin_od_mm"] / 2.0
    fin_t = spec["fin_thick_mm"]
    n_fins = spec["fin_count"]
    rows = spec["rows"]
    tpr = spec["tubes_per_row"]
    py = spec["pitch_y_mm"]
    pz = spec["pitch_z_mm"]
    length = spec["length_mm"]
    sheet_t = spec["sheet_thick_mm"]

    tris: List[Tri] = []

    # Tube centers centered in Y and Z
    y_span = (tpr - 1) * py
    z_span = (rows - 1) * pz
    tube_centers: List[Tuple[float, float]] = []
    for r_i in range(rows):
        z_c = -z_span / 2.0 + r_i * pz
        for t_i in range(tpr):
            y_c = -y_span / 2.0 + t_i * py
            tube_centers.append((y_c, z_c))

    # Tubes run from x = sheet_t + 0.5 to length - sheet_t - 0.5 (strictly disjoint from end sheets)
    tx0 = sheet_t + 0.5
    tx1 = length - sheet_t - 0.5
    for cy, cz in tube_centers:
        tris.extend(make_cylinder_x(tx0, tx1, cy, cz, tube_r, segs=20))

    # Fin annular rings evenly spaced inside [tx0 + 10, tx1 - 10]
    fin_start = tx0 + 12.0
    fin_end = tx1 - 12.0 - fin_t
    fin_step = (fin_end - fin_start) / float(max(1, n_fins - 1))
    for cy, cz in tube_centers:
        for f_i in range(n_fins):
            fx0 = fin_start + f_i * fin_step
            fx1 = fx0 + fin_t
            tris.extend(make_annulus_x(fx0, fx1, cy, cz, fin_r_in, fin_r_out, segs=20))

    # Disjoint end tube-sheets at x in [0, sheet_t] and [length - sheet_t, length]
    env_y = y_span / 2.0 + fin_r_out + 10.0
    env_z = z_span / 2.0 + fin_r_out + 10.0
    tris.extend(make_box(0.0, sheet_t, -env_y, env_y, -env_z, env_z))
    tris.extend(make_box(length - sheet_t, length, -env_y, env_y, -env_z, env_z))

    # Disjoint top and bottom casing flange rails along length [0, length]
    rail_x0 = sheet_t + 0.5
    rail_x1 = length - sheet_t - 0.5
    rail_h = 4.0
    tris.extend(make_box(rail_x0, rail_x1, -env_y, env_y, env_z - rail_h, env_z))
    tris.extend(make_box(rail_x0, rail_x1, -env_y, env_y, -env_z, -env_z + rail_h))

    return tris


def build_bundle_scad(spec: Dict[str, Any]) -> str:
    slug_id = spec["slug"].replace("-", "_").replace(".", "_")
    return f"""// MAZELU Heat Exchange Finned-Tube Bundle 3D Reference Model
// Model: {spec["title"]}
// Material/Process: {spec["material"]}
// Workshop: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)
// Direct Engineering Desk: sales@wxjnhr.com | Tel / WhatsApp: +86 187 9561 3962
// Scope: Atmospheric / < 0.1 MPa service | 2D Approval Drawing before fabrication

tube_od_mm = {spec["tube_od_mm"]:g};
fin_od_mm = {spec["fin_od_mm"]:g};
fin_thick_mm = {spec["fin_thick_mm"]:g};
fin_count = {spec["fin_count"]};
rows = {spec["rows"]};
tubes_per_row = {spec["tubes_per_row"]};
pitch_y_mm = {spec["pitch_y_mm"]:g};
pitch_z_mm = {spec["pitch_z_mm"]:g};
bundle_length_mm = {spec["length_mm"]:g};
sheet_thick_mm = {spec["sheet_thick_mm"]:g};

module {slug_id}($fn = 36) {{
    y_span = (tubes_per_row - 1) * pitch_y_mm;
    z_span = (rows - 1) * pitch_z_mm;
    env_y = y_span / 2 + fin_od_mm / 2 + 10;
    env_z = z_span / 2 + fin_od_mm / 2 + 10;

    union() {{
        // End tube-sheets
        translate([0, -env_y, -env_z])
            cube([sheet_thick_mm, 2 * env_y, 2 * env_z]);
        translate([bundle_length_mm - sheet_thick_mm, -env_y, -env_z])
            cube([sheet_thick_mm, 2 * env_y, 2 * env_z]);

        // Tubes and fin rings
        for (r = [0 : rows - 1]) {{
            zc = -z_span / 2 + r * pitch_z_mm;
            for (t = [0 : tubes_per_row - 1]) {{
                yc = -y_span / 2 + t * pitch_y_mm;
                translate([sheet_thick_mm, yc, zc])
                    rotate([0, 90, 0])
                        cylinder(h = bundle_length_mm - 2 * sheet_thick_mm, d = tube_od_mm);

                fin_start = sheet_thick_mm + 12;
                fin_step = (bundle_length_mm - 2 * sheet_thick_mm - 24) / max(1, fin_count - 1);
                for (f = [0 : fin_count - 1]) {{
                    translate([fin_start + f * fin_step, yc, zc])
                        rotate([0, 90, 0])
                            difference() {{
                                cylinder(h = fin_thick_mm, d = fin_od_mm);
                                translate([0, 0, -0.1])
                                    cylinder(h = fin_thick_mm + 0.2, d = tube_od_mm);
                            }}
                }}
            }}
        }}
    }}
}}

{slug_id}();
"""


def main() -> int:
    rows: List[Dict[str, Any]] = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    grouped: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(int(row["dn_mm"]), {})[str(row["standard"])] = row

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    stl_count = 0
    scad_count = 0

    for dn_mm in DN_ORDER:
        for std in STANDARD_ORDER:
            row = grouped[dn_mm][std]
            slug = STD_SLUGS[std]
            stem = f"dn{dn_mm}-{slug}"
            tris = build_flange_triangles(row)
            stl_text = format_ascii_stl(f"mazelu_{stem.replace('-', '_')}", tris)
            (OUT_DIR / f"{stem}.stl").write_text(stl_text, encoding="ascii")
            (OUT_DIR / f"{stem}.scad").write_text(build_flange_scad(row), encoding="ascii")
            stl_count += 1
            scad_count += 1

    for spec in BUNDLE_SPECS:
        stem = spec["slug"]
        tris = build_bundle_triangles(spec)
        stl_text = format_ascii_stl(f"mazelu_{stem.replace('-', '_').replace('.', '_')}", tris)
        (OUT_DIR / f"{stem}.stl").write_text(stl_text, encoding="ascii")
        (OUT_DIR / f"{stem}.scad").write_text(build_bundle_scad(spec), encoding="ascii")
        stl_count += 1
        scad_count += 1

    print(f"Generated {stl_count} watertight ASCII .stl and {scad_count} .scad files in {OUT_DIR.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
