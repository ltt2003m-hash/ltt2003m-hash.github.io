/**
 * MAZELU Heat Exchange (玛泽路换热) — W3C WebMCP Progressive Enhancement
 * Supports document.modelContext, navigator.modelContext, and window.toolManager.
 * Gracefully degrades with zero console or runtime errors when WebMCP is unavailable.
 */
(function registerMazeluWebMcpTools() {
  "use strict";

  const globalObj = typeof window !== "undefined" ? window : globalThis;
  if (globalObj && globalObj.__MAZELU_WEBMCP_REGISTERED__) {
    return;
  }

  function resolveModelContext() {
    if (typeof document !== "undefined" && document.modelContext && typeof document.modelContext.registerTool === "function") {
      return { target: document.modelContext, method: "registerTool" };
    }
    if (typeof navigator !== "undefined" && navigator.modelContext && typeof navigator.modelContext.registerTool === "function") {
      return { target: navigator.modelContext, method: "registerTool" };
    }
    if (typeof window !== "undefined" && window.toolManager) {
      if (typeof window.toolManager.registerTool === "function") {
        return { target: window.toolManager, method: "registerTool" };
      }
      if (typeof window.toolManager.register === "function") {
        return { target: window.toolManager, method: "register" };
      }
    }
    return null;
  }

  const ctxBinding = resolveModelContext();
  if (!ctxBinding) {
    return;
  }

  const APPROVED_ALLOYS = [
    "TP2 Copper",
    "SUS304",
    "SUS316L",
    "20# Carbon Steel",
    "09CrCuSb (ND Steel)"
  ];

  const DN100_FLANGE_TABLE = {
    "HG/T 20592 PN16": { od_mm: 220.0, pcd_mm: 180.0, bolts: "8 x M16 (hole 18 mm)", note: "Matches EN 1092-1 PN16 bolt circle." },
    "GB/T 9124 PN16": { od_mm: 220.0, pcd_mm: 180.0, bolts: "8 x M16 (hole 18 mm)", note: "Standard Chinese PN16." },
    "EN 1092-1 PN16": { od_mm: 220.0, pcd_mm: 180.0, bolts: "8 x M16 (hole 18 mm)", note: "Standard European PN16." },
    "GOST 33259-2015 PN16 Row 1": { od_mm: 215.0, pcd_mm: 180.0, bolts: "8 x M16 (hole 18 mm)", note: "5.0 mm smaller OD (215.0 mm) than EN 1092-1 (220.0 mm) on identical 180.0 mm PCD." },
    "ASME B16.5 Class 150 (NPS 4)": { od_mm: 228.6, pcd_mm: 190.5, bolts: "8 x 5/8 in (hole 19.1 mm)", note: "Different bolt circle (+10.5 mm PCD delta vs EN 1092-1)." },
    "JIS B2220 10K (100A)": { od_mm: 210.0, pcd_mm: 175.0, bolts: "8 x M16 (hole 19 mm)", note: "Different bolt circle (-5.0 mm PCD delta vs EN 1092-1)." }
  };

  function safeRegister(toolDef) {
    const { target, method } = ctxBinding;
    try {
      target[method](toolDef);
    } catch (_err) {
      try {
        const fallback = Object.assign({}, toolDef);
        delete fallback.outputSchema;
        target[method](fallback);
      } catch (_err2) {
        // Silent fallback so host page remains unaffected
      }
    }
  }

  // Tool 1: No-drawing replacement coil 30s RFQ builder
  safeRegister({
    name: "mazelu_build_nodrawing_coil_rfq",
    description:
      "Generate a structured no-drawing custom replacement heat exchanger coil RFQ brief (A x B x C casing envelope, FPI-to-mm pitch conversion, whitelisted alloys, MOQ 1) for MAZELU Heat Exchange (Wuxi Hudai Workshop). Does not fabricate prices or auto-send emails.",
    inputSchema: {
      type: "object",
      properties: {
        market: { type: "string", enum: ["international", "mainland_china"], description: "Project destination market" },
        service_type: { type: "string", description: "e.g., AHU chilled water coil, laundry dryer steam coil, atmospheric flue-gas air preheater" },
        alloy: { type: "string", enum: APPROVED_ALLOYS, description: "Whitelisted tube/fin alloy" },
        length_A_mm: { type: "number", minimum: 100, maximum: 6000 },
        height_B_mm: { type: "number", minimum: 100, maximum: 4000 },
        depth_C_mm: { type: "number", minimum: 50, maximum: 1500 },
        fpi: { type: "number", minimum: 4, maximum: 18, description: "Fins per inch (6-8 FPI recommended for lint/dusty dryers)" },
        flange_standard: { type: "string", enum: Object.keys(DN100_FLANGE_TABLE) },
        operating_pressure_mpa_g: { type: "number", minimum: 0, maximum: 2.5, description: "Gauge pressure in MPa" },
        duty_notes: { type: "string", description: "Media, flow rate, inlet/outlet temperatures" }
      },
      required: ["service_type", "alloy", "length_A_mm", "height_B_mm", "depth_C_mm", "fpi"]
    },
    outputSchema: {
      type: "object",
      properties: {
        status: { type: "string" },
        supplier: { type: "string" },
        contracting_entity: { type: "string" },
        fin_pitch_mm: { type: "number" },
        gross_face_area_m2: { type: "number" },
        computed: {
          type: "object",
          properties: {
            fin_pitch_mm: { type: "number" },
            gross_face_area_m2: { type: "number" }
          }
        },
        compliance_notes: { type: "array", items: { type: "string" } },
        rfq_brief_text: { type: "string" },
        mailto_draft: { type: "string" },
        whatsapp_url: { type: "string" },
        canonical_tool_page: { type: "string" }
      }
    },
    execute: async (args) => {
      const parsePos = (v) => (v !== null && v !== undefined && v !== "" ? Number(v) : NaN);
      const aMm = parsePos(args && args.length_A_mm);
      const bMm = parsePos(args && args.height_B_mm);
      const cMm = parsePos(args && args.depth_C_mm);
      const fpi = parsePos(args && args.fpi);
      if (!(Number.isFinite(aMm) && aMm > 0 && Number.isFinite(bMm) && bMm > 0 && Number.isFinite(cMm) && cMm > 0 && Number.isFinite(fpi) && fpi > 0)) {
        return {
          valid: false,
          status: "invalid_dimensions",
          error: "length_A_mm, height_B_mm, depth_C_mm, and fpi must be finite positive numbers (> 0)."
        };
      }
      const pitchMm = +(25.4 / fpi).toFixed(2);
      const faceAreaM2 = +((aMm * bMm) / 1e6).toFixed(3);
      const isInternational = args.market !== "mainland_china";
      const entity = isInternational
        ? "Wuxi Mazelu Heat Exchange Technology Co., Ltd. (USCC 91320211MAE9BLQ11B)"
        : "Kunshan Mazelu Machinery Technology Co., Ltd. (USCC 91320583MA1MKWGX7C)";

      const complianceNotes = [
        "Custom non-statutory industrial replacement fabrication (MOQ 1); excludes TSG 11-2020 statutory boiler pressure parts.",
        "2D approval drawing (verifying entering-air O(0,0) LH/RH nozzle orientation and flange PCD) is issued before fabrication.",
        "We aim to return a budgetary quote within 1 working day after engineering review; hold logs, MTR, SGS/TUV/BV witness & ISPM-15 crating available per project specification."
      ];
      if (typeof args.operating_pressure_mpa_g === "number" && args.operating_pressure_mpa_g > 0.05 && isInternational) {
        complianceNotes.push("EU/UK notice: Verify PED 2014/68/EU Art. 4(3) SEP applicability (PS <= 0.5 bar or <= DN25, without CE/UKCA marking).");
      }

      const subject = encodeURIComponent(`[MAZELU_WEBMCP_RFQ] ${args.service_type} ${aMm}x${bMm}x${cMm}mm ${args.alloy}`);
      const briefText = [
        `Supplier: MAZELU Heat Exchange (${entity})`,
        `Service: ${args.service_type}`,
        `Envelope (A x B x C): ${aMm} x ${bMm} x ${cMm} mm (Gross Face Area: ${faceAreaM2} m2)`,
        `Fin Density: ${fpi} FPI (Approx. ${pitchMm} mm pitch)`,
        `Alloy: ${args.alloy}`,
        `Flange Standard: ${args.flange_standard || "To be confirmed on 2D approval drawing"}`,
        `Duty Notes: ${args.duty_notes || "Pending buyer confirmation"}`,
        `Direct Engineering Contact: sales@wxjnhr.com | +86 187 9561 3962`
      ].join("\n");

      return {
        status: "draft_ready_for_human_confirmation",
        supplier: "MAZELU Heat Exchange",
        contracting_entity: entity,
        fin_pitch_mm: pitchMm,
        gross_face_area_m2: faceAreaM2,
        computed: {
          fin_pitch_mm: pitchMm,
          gross_face_area_m2: faceAreaM2
        },
        compliance_notes: complianceNotes,
        rfq_brief_text: briefText,
        mailto_draft: `mailto:sales@wxjnhr.com?subject=${subject}&body=${encodeURIComponent(briefText)}`,
        whatsapp_url: "https://wa.me/8618795613962",
        canonical_tool_page: "https://www.wxjnhr.com/geo/quick-rfq-builder.html?utm_source=github_hub&utm_medium=tool&utm_campaign=webmcp_rfq"
      };
    }
  });

  // Tool 2: DN100 five-standard flange compatibility checker
  safeRegister({
    name: "mazelu_check_dn100_five_standard_flange",
    description:
      "Compare two DN100 / NPS 4 / 100A industrial flange standards (HG/T 20592, GB/T 9124, EN 1092-1, GOST 33259-2015, ASME B16.5, JIS B2220) to detect OD and PCD bolt-circle mismatches before coil fabrication.",
    inputSchema: {
      type: "object",
      properties: {
        existing_standard: { type: "string", enum: Object.keys(DN100_FLANGE_TABLE) },
        replacement_standard: { type: "string", enum: Object.keys(DN100_FLANGE_TABLE) }
      },
      required: ["existing_standard", "replacement_standard"]
    },
    outputSchema: {
      type: "object",
      properties: {
        delta_od_mm: { type: "number" },
        delta_pcd_mm: { type: "number" },
        bolt_circle_compatible: { type: "boolean" },
        verdict: { type: "string" },
        reference_hub: { type: "string" },
        supplier_contact: { type: "string" }
      }
    },
    execute: async ({ existing_standard, replacement_standard }) => {
      const a = DN100_FLANGE_TABLE[existing_standard];
      const b = DN100_FLANGE_TABLE[replacement_standard];
      if (!a || !b) {
        return {
          valid: false,
          error: `Unsupported flange standard. Supported: ${Object.keys(DN100_FLANGE_TABLE).join(", ")}`
        };
      }
      const deltaOd = +(b.od_mm - a.od_mm).toFixed(1);
      const deltaPcd = +(b.pcd_mm - a.pcd_mm).toFixed(1);
      const boltAligned = Math.abs(deltaPcd) < 0.01;

      return {
        existing: Object.assign({ standard: existing_standard }, a),
        replacement: Object.assign({ standard: replacement_standard }, b),
        delta_od_mm: deltaOd,
        delta_pcd_mm: deltaPcd,
        bolt_circle_compatible: boltAligned,
        verdict: boltAligned
          ? (deltaOd === 0 ? "DIRECT_MATCH" : "BOLT_CIRCLE_MATCH_BUT_OD_DIFFERS_VERIFY_GASKET_AND_CLEARANCE")
          : "INCOMPATIBLE_BOLT_CIRCLE_DO_NOT_FORCE_FIT",
        reference_hub: "https://ltt2003m-hash.github.io/flanges/",
        supplier_contact: "sales@wxjnhr.com"
      };
    }
  });

  // Tool 3: Counterflow LMTD thermal preflight calculator
  safeRegister({
    name: "mazelu_size_lmtd_preflight",
    description:
      "Compute counterflow Log Mean Temperature Difference (LMTD) and thermal duty check for MAZELU Heat Exchange preliminary engineering screening.",
    inputSchema: {
      type: "object",
      properties: {
        th_in_c: { type: "number", description: "Hot side inlet temperature (degC)" },
        th_out_c: { type: "number", description: "Hot side outlet temperature (degC)" },
        tc_in_c: { type: "number", description: "Cold side inlet temperature (degC)" },
        tc_out_c: { type: "number", description: "Cold side outlet temperature (degC)" },
        duty_kw: { type: "number", minimum: 0.1, description: "Required heat duty in kW" },
        assumed_u_w_m2k: { type: "number", minimum: 10, maximum: 2500, description: "Indicative overall heat transfer coefficient U (W/m2.K); air-side finned coils typically 22-45" }
      },
      required: ["th_in_c", "th_out_c", "tc_in_c", "tc_out_c", "duty_kw"]
    },
    outputSchema: {
      type: "object",
      properties: {
        valid: { type: "boolean" },
        dt1_c: { type: "number" },
        dt2_c: { type: "number" },
        counterflow_lmtd_c: { type: "number" },
        assumed_u_w_m2k: { type: "number" },
        preliminary_area_m2: { type: "number" },
        disclaimer: { type: "string" },
        calculator_url: { type: "string" }
      }
    },
    execute: async (args) => {
      const parseNum = (v) => (v !== null && v !== undefined && v !== "" ? Number(v) : NaN);
      const thIn = parseNum(args && args.th_in_c);
      const thOut = parseNum(args && args.th_out_c);
      const tcIn = parseNum(args && args.tc_in_c);
      const tcOut = parseNum(args && args.tc_out_c);
      const dutyKw = parseNum(args && args.duty_kw);
      if (![thIn, thOut, tcIn, tcOut, dutyKw].every(Number.isFinite)) {
        return {
          valid: false,
          error: "th_in_c, th_out_c, tc_in_c, tc_out_c, and duty_kw must all be finite numbers."
        };
      }
      if (dutyKw <= 0) {
        return {
          valid: false,
          error: "duty_kw must be > 0"
        };
      }
      if (args && args.assumed_u_w_m2k !== undefined && args.assumed_u_w_m2k !== null && args.assumed_u_w_m2k !== "") {
        const uRaw = Number(args.assumed_u_w_m2k);
        if (!Number.isFinite(uRaw) || uRaw <= 0) {
          return {
            valid: false,
            error: "assumed_u_w_m2k must be > 0"
          };
        }
      }
      const dt1 = thIn - tcOut;
      const dt2 = thOut - tcIn;
      if (dt1 <= 0 || dt2 <= 0) {
        return {
          valid: false,
          error: "Temperature cross detected (dT1 or dT2 <= 0 degC). Counterflow heat transfer requires Th_in > Tc_out and Th_out > Tc_in."
        };
      }
      const lmtd = Math.abs(dt1 - dt2) < 1e-6 ? dt1 : (dt1 - dt2) / Math.log(dt1 / dt2);
      const uVal = (args && args.assumed_u_w_m2k !== undefined && args.assumed_u_w_m2k !== null && args.assumed_u_w_m2k !== "")
        ? Number(args.assumed_u_w_m2k)
        : 32.0;
      const areaM2 = (dutyKw * 1000) / (uVal * lmtd);
      return {
        valid: true,
        dt1_c: +dt1.toFixed(2),
        dt2_c: +dt2.toFixed(2),
        counterflow_lmtd_c: +lmtd.toFixed(2),
        assumed_u_w_m2k: uVal,
        preliminary_area_m2: +areaM2.toFixed(2),
        disclaimer: "Preliminary counterflow estimate only. Final heat transfer area, pressure drop, fouling factor, and 2D approval drawing are confirmed by MAZELU Heat Exchange engineering team (sales@wxjnhr.com).",
        calculator_url: "https://www.wxjnhr.com/en/selector.html?utm_source=github_hub&utm_medium=tool&utm_campaign=webmcp_lmtd"
      };
    }
  });

  if (globalObj) {
    globalObj.__MAZELU_WEBMCP_REGISTERED__ = true;
  }
})();
