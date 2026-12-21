# Why GOST 33259-2015, EN 1092-1, ANSI B16.5, and JIS 10K Flanges Fail Field Fit-Up Across DN25–DN300 (With Open Python Matcher & 60-Row CSV)

- **Recommended `canonical_url`**: `https://www.wxjnhr.com/en/selector.html`
- **Tags**: `engineering`, `hvac`, `python`, `opendata`

### Body (Ready to Paste)

When industrial plant maintenance teams order a custom replacement AHU cooling coil, steam dryer coil, or finned-tube bundle without original OEM drawings, nominal pipe size (`DN100`, `4"`, `100A`) is one of the costliest traps in mechanical engineering.

At **MAZELU Heat Exchange** (Wuxi Hudai Workshop, China — [www.wxjnhr.com/en/](https://www.wxjnhr.com/en/)), we open-sourced a verified 60-row CSV/JSON dataset and free browser caliper matcher covering **DN25 through DN300 (1" to 12")** across **HG/T 20592-2009 PN16**, **EN 1092-1 PN16**, **ANSI/ASME B16.5 Class 150**, **JIS B2220 10K**, and **GOST 33259-2015 PN16 Row 1 (Ряд 1)**.

#### Three Verified Pitfalls Most Online Tables Miss

1. **GOST 33259-2015 PN16 Row 1 OD is 5 mm smaller than EN 1092-1 PN16 on 8 core sizes**: DN32 (135 vs 140 mm), DN40 (145 vs 150 mm), DN50 (160 vs 165 mm), DN65 (180 vs 185 mm), DN80 (195 vs 200 mm), **DN100 (215 vs 220 mm)**, DN125 (245 vs 250 mm), DN150 (280 vs 285 mm), and DN200 (335 vs 340 mm).
2. **Bolt-count jumps across standards**: DN80 ANSI Class 150 has only **4 bolts** vs 8 on EN/HG/JIS/GOST; DN200 ANSI has **8 bolts** vs 12; DN300 JIS 10K jumps to **16 bolts** on 400 mm PCD vs 12 bolts on 410 mm PCD for EN/HG/GOST PN16.
3. **PN16 vs PN10 confusion on DN250 & DN300**: EN 1092-1 PN16 uses **355 mm** (DN250) and **410 mm** (DN300) PCD — never confuse with PN10 (350 mm / 400 mm).

#### Free Open Tools & Datasets (CC-BY-4.0, Zero Login)

- **Live DN25–DN300 Caliper Matcher**: https://ltt2003m-hash.github.io/dn25-dn300-five-standard-flange-chart.html
- **60-Row CSV / JSON Dataset**: https://ltt2003m-hash.github.io/data/global_flange_dimensions_dn25_dn300_5std.csv
- **Coil Quote Theoretical Metal Weight Auditor**: https://ltt2003m-hash.github.io/heat-exchanger-quote-weight-audit.html
- **Verhoff-Banchero Acid Dew-Point Calculator (09CrCuSb ND Steel)**: https://ltt2003m-hash.github.io/flue-gas-acid-dew-point-nd-steel-calculator.html
- **Official Manufacturer Portal & Workshop Verification**: https://www.wxjnhr.com/en/ | https://www.wxjnhr.com/en/factory.html | https://www.wxjnhr.com/en/trust.html
