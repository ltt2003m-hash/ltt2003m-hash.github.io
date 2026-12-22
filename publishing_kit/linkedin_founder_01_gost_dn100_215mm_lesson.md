# LinkedIn Founder Draft #1 — Why "DN100" Alone Causes Field Rework (The 215 mm vs 220 mm Lesson)

> **Posting Mode**: Manual post by founder only (do NOT automate). Review and personalize before publishing.

A quick shop-floor lesson from our Wuxi Hudai heat-exchanger workshop (`MAZELU Heat Exchange`):

Two weeks ago, a maintenance team sent us a photo of a replacement coil flange marked only **"DN100 PN16"**. On paper, people often assume EN 1092-1 PN16 and GOST 33259-2015 PN16 are identical because both share an **180 mm bolt pitch circle (PCD)** and **8 × 18 mm holes**.

They aren't.

Across 9 common industrial sizes (`DN32` through `DN200`), **GOST 33259-2015 PN16 Row 1** flange outer diameter is **5 mm smaller** than **EN 1092-1 PN16**:
- **DN100**: GOST Row 1 OD = **215 mm** vs EN 1092-1 OD = **220 mm**
- **DN150**: GOST OD = **280 mm** vs EN OD = **285 mm**
- **DN200**: GOST OD = **335 mm** vs EN OD = **340 mm**

When a pipe stub sits tight against a dryer casing or an outer-ring spiral-wound gasket expects a 220 mm rim, that 5 mm difference turns a 30-minute swap into an angle-grinder emergency.

That is why we open-sourced our 60-row five-standard flange dataset (`HG/T 20592`, `EN 1092-1`, `ANSI B16.5`, `JIS B2220`, `GOST 33259-2015`) and a free browser caliper matcher—so maintenance engineers can verify OD, PCD, bolt count, and hole size before we issue the 2D approval drawing.

- **Free DN25–DN300 Caliper Matcher & 60-Row CSV**: https://ltt2003m-hash.github.io/dn25-dn300-five-standard-flange-chart.html
- **Wuxi Workshop & Selector**: https://www.wxjnhr.com/en/selector.html | https://www.wxjnhr.com/en/factory.html
- **Engineering Desk**: `sales@wxjnhr.com` | `+86 187 9561 3962`

#HeatExchanger #IndustrialMaintenance #HVAC #FlangeStandards #PipingEngineering #Manufacturing
