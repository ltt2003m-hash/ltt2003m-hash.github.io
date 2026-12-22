// MAZELU Heat Exchange Finned-Tube Bundle 3D Reference Model
// Model: 25 mm 09CrCuSb ND Steel + HF-Welded Helical Fin Flue-Gas Air Preheater Bundle
// Material/Process: 09CrCuSb ND Steel (GB/T 41999) + HF Helical Welded Fins
// Workshop: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)
// Direct Engineering Desk: sales@wxjnhr.com | Tel / WhatsApp: +86 187 9561 3962
// Scope: Atmospheric / < 0.1 MPa service | 2D Approval Drawing before fabrication

tube_od_mm = 25;
fin_od_mm = 50;
fin_thick_mm = 1.2;
fin_count = 20;
rows = 2;
tubes_per_row = 3;
pitch_y_mm = 58;
pitch_z_mm = 52;
bundle_length_mm = 500;
sheet_thick_mm = 8;

module finned_tube_bundle_25mm_nd09_flue($fn = 36) {
    y_span = (tubes_per_row - 1) * pitch_y_mm;
    z_span = (rows - 1) * pitch_z_mm;
    env_y = y_span / 2 + fin_od_mm / 2 + 10;
    env_z = z_span / 2 + fin_od_mm / 2 + 10;

    union() {
        // End tube-sheets
        translate([0, -env_y, -env_z])
            cube([sheet_thick_mm, 2 * env_y, 2 * env_z]);
        translate([bundle_length_mm - sheet_thick_mm, -env_y, -env_z])
            cube([sheet_thick_mm, 2 * env_y, 2 * env_z]);

        // Tubes and fin rings
        for (r = [0 : rows - 1]) {
            zc = -z_span / 2 + r * pitch_z_mm;
            for (t = [0 : tubes_per_row - 1]) {
                yc = -y_span / 2 + t * pitch_y_mm;
                translate([sheet_thick_mm, yc, zc])
                    rotate([0, 90, 0])
                        cylinder(h = bundle_length_mm - 2 * sheet_thick_mm, d = tube_od_mm);

                fin_start = sheet_thick_mm + 12;
                fin_step = (bundle_length_mm - 2 * sheet_thick_mm - 24) / max(1, fin_count - 1);
                for (f = [0 : fin_count - 1]) {
                    translate([fin_start + f * fin_step, yc, zc])
                        rotate([0, 90, 0])
                            difference() {
                                cylinder(h = fin_thick_mm, d = fin_od_mm);
                                translate([0, 0, -0.1])
                                    cylinder(h = fin_thick_mm + 0.2, d = tube_od_mm);
                            }
                }
            }
        }
    }
}

finned_tube_bundle_25mm_nd09_flue();
