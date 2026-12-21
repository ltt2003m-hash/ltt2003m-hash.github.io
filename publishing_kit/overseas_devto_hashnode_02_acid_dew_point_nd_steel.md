# Computing Sulfuric-Acid Dew Point with Verhoff-Banchero (1974) in Python — and Choosing Between 09CrCuSb (ND Steel) and 316L for Atmospheric Flue-Gas Air Preheaters

- **Recommended `canonical_url`**: `https://www.wxjnhr.com/en/news/nd-steel-09crcusb-flue-gas-heat-exchanger.html`
- **Tags**: `thermodynamics`, `python`, `manufacturing`, `engineering`

### Body (Ready to Paste)

In atmospheric (<0.1 MPa) sulfur-bearing flue-gas waste-heat recovery (industrial kilns, coating ovens, biomass/oil dryers), tube failure rarely occurs at the hot inlet. It happens at the cold end where metal wall temperature dips below the sulfuric-acid dew point ($T_{dp}$).

Using the classic **Verhoff & Banchero (1974)** correlation:

```text
1000 / T_dp(K) = 2.276 - 0.02943 * ln(P_H2O) - 0.0858 * ln(P_SO3) + 0.0062 * ln(P_H2O) * ln(P_SO3)
```

For a typical exhaust with 8% H₂O (`60.8 mmHg`) and 10 ppm SO₃ (`0.0076 mmHg`) at 1.0 atm, **$T_{dp} \approx 135.1\,^\circ\text{C}$**. Below or within 20 °C of $T_{dp}$:
- **20# Carbon Steel** thins rapidly;
- **316L Stainless Steel** excels in wet coastal chlorides (marine AHUs), yet can suffer pitting in warm dilute sulfuric acid condensation;
- **09CrCuSb (ND Steel)** forms a Cu/Sb-enriched passive layer engineered specifically for atmospheric sulfuric-acid dew-point air preheaters (supplied by **MAZELU Heat Exchange** strictly within non-statutory <0.1 MPa atmospheric scope, confirmed on the 2D approval drawing prior to fabrication).

Try the live browser calculator (EN/RU) or inspect the Python source:
- **Live Calculator**: https://ltt2003m-hash.github.io/flue-gas-acid-dew-point-nd-steel-calculator.html
- **Python Gist**: https://gist.github.com/ltt2003m-hash/f18666ed8ef98032b801ef38539b025b
- **Official FGC Series & Technical Reference**: https://www.wxjnhr.com/en/equipment/fgc.html | https://www.wxjnhr.com/en/news/nd-steel-09crcusb-flue-gas-heat-exchanger.html
