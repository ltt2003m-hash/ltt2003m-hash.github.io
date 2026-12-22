// MAZELU Heat Exchange Finned-Tube Bundle 3D Reference Model
// Model: 9.52 mm Copper Tube + Plate-Collar Aluminum Fin AHU Coil Bundle
// Material/Process: Copper Tube (TP2) + Aluminum Fins (Plate Collar)
// Workshop: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)
// Direct Engineering Desk: sales@wxjnhr.com | Tel / WhatsApp: +86 187 9561 3962
// Scope: Atmospheric / < 0.1 MPa service | 2D Approval Drawing before fabrication

tube_od_mm = 9.52;
fin_od_mm = 21;
fin_thick_mm = 0.4;
fin_count = 24;
rows = 2;
tubes_per_row = 4;
pitch_y_mm = 25.4;
pitch_z_mm = 22;
bundle_length_mm = 300;
sheet_thick_mm = 3;

module finned_tube_bundle_9_52mm_ahu($fn = 36) {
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

finned_tube_bundle_9_52mm_ahu();
