// MAZELU Heat Exchange Parametric 3D Flange Model
// Workshop: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China (CN2026350XWG1S6)
// Direct Engineering Desk: sales@wxjnhr.com | Tel / WhatsApp: +86 187 9561 3962
// Scope: Atmospheric / < 0.1 MPa service | 2D Approval Drawing before fabrication
// Compatibility: AutoCAD / FreeCAD / SolidWorks / OpenSCAD | GrabCAD / TraceParts / 3D ContentCentral ready

dn_mm = 300;
od_mm = 482.6;
pcd_mm = 431.8;
bolt_count = 12;
bolt_hole_mm = 25.4;
flange_thickness_mm = 28;
standard_label = "ANSI/ASME B16.5 (Class 150)";

module flange_300_ansi-b16-5($fn = 96) {
    linear_extrude(height = flange_thickness_mm) {
        difference() {
            circle(d = od_mm);
            circle(d = dn_mm);
            for (i = [0 : bolt_count - 1]) {
                theta = (360 / bolt_count) * i + (180 / bolt_count);
                rotate([0, 0, theta])
                    translate([pcd_mm / 2, 0, 0])
                        circle(d = bolt_hole_mm);
            }
        }
    }
}

flange_300_ansi-b16-5();
