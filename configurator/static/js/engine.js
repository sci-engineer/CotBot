// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/* CotBot™ v02.00 Pure-JavaScript Configuration, Pricing, Visual Metadata & Export Engine.
 *
 * 1:1 client-side port of:
 *   - robot-configure/python/cotbot_configure/engine.py
 *   - Regional & custom user-price-profile overlay engine (CSV & JSON)
 *   - Markdown, Electronics CSV, Mechanical CSV, JSON & ZIP BOM exporter
 *
 * Zero server required — works identically over file:// and any static HTTP host.
 */
(function (global) {
  "use strict";

  const CURRENCY_SYMBOLS = {
    USD: ["$", 2],
    CAD: ["CA$", 2],
    INR: ["₹", 0],
    EUR: ["€", 2],
    GBP: ["£", 2],
    AUD: ["A$", 2],
    JPY: ["¥", 0],
    SGD: ["S$", 2],
    CHF: ["CHF ", 2],
  };

  class ConfigError extends Error {
    constructor(message) {
      super(message);
      this.name = "ConfigError";
    }
  }

  class PriceProfileError extends Error {
    constructor(message) {
      super(message);
      this.name = "PriceProfileError";
    }
  }

  function roundVal(val, decimals) {
    const n = Number(val);
    if (decimals === 0) return Math.round(n);
    const factor = Math.pow(10, decimals);
    return Number((Math.round((n + Number.EPSILON) * factor) / factor).toFixed(decimals));
  }

  function formatMoney(amount, symbol, decimals) {
    const n = Number(amount);
    const rounded = roundVal(n, decimals);
    const fixed = decimals === 0 ? String(Math.round(rounded)) : rounded.toFixed(decimals);
    const parts = fixed.split(".");
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return symbol + (parts.length > 1 ? `${parts[0]}.${parts[1]}` : parts[0]);
  }

  function formatNumberInt(n) {
    return String(Math.round(Number(n))).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  function basename(pathStr) {
    const s = String(pathStr || "upload.csv");
    const parts = s.split(/[\\/]/);
    return parts[parts.length - 1] || s;
  }

  function parseOptBool(val) {
    if (val === null || val === undefined || val === "") return null;
    if (typeof val === "boolean") return val;
    const s = String(val).trim().toLowerCase();
    if (["true", "1", "yes", "on"].includes(s)) return true;
    if (["false", "0", "no", "off"].includes(s)) return false;
    return null;
  }

  function normalizeArmMode(val) {
    if (typeof val === "boolean") return val ? "dual" : "none";
    if (typeof val === "number") {
      if (val === 2) return "dual";
      if (val === 1) return "single";
      if (val === 0) return "none";
      return String(val);
    }
    const s = String(val).trim().toLowerCase();
    if (["dual", "true", "yes", "on", "2"].includes(s)) return "dual";
    if (["single", "1"].includes(s)) return "single";
    if (["none", "false", "no", "off", "0"].includes(s)) return "none";
    return s;
  }

  function parseOptArms(val) {
    if (val === null || val === undefined || val === "") return null;
    return normalizeArmMode(val);
  }

  function parseOptStr(val) {
    if (val === null || val === undefined) return null;
    const s = String(val).trim();
    return s ? s : null;
  }

  /* ---- RFC-4180 CSV parser & serializer ---- */

  function parseCsvRows(text) {
    const src = String(text || "").replace(/^\uFEFF/, "");
    const rows = [];
    let row = [];
    let field = "";
    let inQuotes = false;

    for (let i = 0; i < src.length; i++) {
      const ch = src[i];
      if (inQuotes) {
        if (ch === '"') {
          if (src[i + 1] === '"') {
            field += '"';
            i++;
          } else {
            inQuotes = false;
          }
        } else {
          field += ch;
        }
      } else if (ch === '"') {
        inQuotes = true;
      } else if (ch === ",") {
        row.push(field);
        field = "";
      } else if (ch === "\r") {
        if (src[i + 1] === "\n") i++;
        row.push(field);
        rows.push(row);
        row = [];
        field = "";
      } else if (ch === "\n") {
        row.push(field);
        rows.push(row);
        row = [];
        field = "";
      } else {
        field += ch;
      }
    }

    if (field.length > 0 || row.length > 0) {
      row.push(field);
      rows.push(row);
    }
    return rows;
  }

  function csvEscape(val) {
    const s = String(val ?? "");
    if (s.includes(",") || s.includes('"') || s.includes("\n") || s.includes("\r")) {
      return `"${s.replaceAll('"', '""')}"`;
    }
    return s;
  }

  function serializeCsv(headers, rows) {
    const lines = [headers.map(csvEscape).join(",")];
    for (const r of rows) {
      lines.push(r.map(csvEscape).join(","));
    }
    return lines.join("\n") + "\n";
  }

  /* ---- Configurator Store ---- */

  function createStore(data) {
    if (!data || !Array.isArray(data.configs) || !Array.isArray(data.modules) || !Array.isArray(data.parts)) {
      throw new Error("Invalid CotBot catalog data bundle (missing configs/modules/parts).");
    }

    const releaseVersion = data.release_version || "v02.00";
    const configsById = new Map();
    for (const c of data.configs) configsById.set(c.id, c);

    const modulesById = new Map();
    for (const m of data.modules) modulesById.set(m.id, m);

    const partsByModule = new Map();
    const knownPartIds = new Set();
    for (const p of data.parts) {
      knownPartIds.add(p.part_id);
      if (!partsByModule.has(p.module)) partsByModule.set(p.module, []);
      partsByModule.get(p.module).push(p);
    }

    const availableRenders = new Set(data.available_renders || []);

    const seedIndex = [];
    const seedProfiles = new Map();
    for (const raw of data.seed_profiles || []) {
      seedIndex.push({
        id: raw.id,
        name: raw.name,
        region: raw.region,
        currency: raw.currency,
        symbol: raw.symbol,
        decimals: raw.decimals,
        description: raw.description,
        csv_file: raw.csv_file,
        json_file: raw.json_file,
        part_count: raw.part_count,
      });

      const prices = new Map();
      const rawPrices = raw.prices || {};
      for (const [pid, entry] of Object.entries(rawPrices)) {
        prices.set(pid, {
          part_id: pid,
          unit_price: Number(entry.unit_price),
          sourcing: entry.sourcing ? String(entry.sourcing).trim() : null,
          notes: entry.notes ? String(entry.notes).trim() : null,
        });
      }

      seedProfiles.set(raw.id, {
        profile_id: raw.id,
        profile_name: raw.name,
        region: raw.region,
        currency: raw.currency,
        symbol: raw.symbol,
        decimals: Number(raw.decimals ?? 2),
        source: "app_seed",
        description: raw.description || "",
        prices,
        overridden_ids: new Set(),
        warnings: [],
      });
    }

    function expandModules(moduleList) {
      const counts = new Map();

      function visit(modId, mult, stack) {
        if (!modulesById.has(modId)) {
          throw new ConfigError(`Unknown module '${modId}'. Valid modules: ${Array.from(modulesById.keys()).join(", ")}`);
        }
        if (stack.includes(modId)) {
          throw new ConfigError(`Circular module include detected: ${stack.concat([modId]).join(" -> ")}`);
        }
        const spec = modulesById.get(modId);
        const includes = spec.includes || [];
        if (includes.length > 0) {
          for (const inc of includes) {
            visit(inc.module, mult * Number(inc.qty ?? 1), stack.concat([modId]));
          }
        }
        if (partsByModule.has(modId) || includes.length === 0) {
          counts.set(modId, (counts.get(modId) || 0) + mult);
        }
      }

      for (const [mid, qty] of moduleList) {
        if (qty < 1) {
          throw new ConfigError(`Quantity for module '${mid}' must be >= 1, got ${qty}`);
        }
        visit(mid, qty, []);
      }

      return Array.from(counts.entries());
    }

    function aggregateBom(targetType, targetId, title, description, options, moduleList) {
      const expanded = expandModules(moduleList);
      const merged = new Map();

      for (const [modId, mult] of expanded) {
        const modParts = partsByModule.get(modId) || [];
        for (const p of modParts) {
          const addQty = p.qty * mult;
          if (merged.has(p.part_id)) {
            const prev = merged.get(p.part_id);
            const newQty = prev.qty + addQty;
            merged.set(p.part_id, {
              ...prev,
              qty: newQty,
              total_usd: prev.unit_usd * newQty,
              total_cad: prev.unit_cad * newQty,
              total_inr: prev.unit_inr * newQty,
            });
          } else {
            merged.set(p.part_id, {
              part_id: p.part_id,
              module: p.module,
              category: p.category,
              name: p.name,
              spec: p.spec,
              qty: addQty,
              unit_usd: Number(p.unit_usd),
              unit_cad: Number(p.unit_cad),
              unit_inr: Number(p.unit_inr),
              total_usd: Number(p.unit_usd) * addQty,
              total_cad: Number(p.unit_cad) * addQty,
              total_inr: Number(p.unit_inr) * addQty,
              sourcing: p.sourcing,
              notes: p.notes,
            });
          }
        }
      }

      const allLines = Array.from(merged.values());
      const elec = allLines.filter((l) => l.category === "electronic");
      const mech = allLines.filter((l) => l.category === "mechanical");

      const sumCost = (lines) => ({
        USD: roundVal(lines.reduce((acc, x) => acc + x.total_usd, 0), 2),
        CAD: roundVal(lines.reduce((acc, x) => acc + x.total_cad, 0), 2),
        INR: roundVal(lines.reduce((acc, x) => acc + x.total_inr, 0), 2),
      });

      const eCost = sumCost(elec);
      const mCost = sumCost(mech);
      const tCost = {
        USD: roundVal(eCost.USD + mCost.USD, 2),
        CAD: roundVal(eCost.CAD + mCost.CAD, 2),
        INR: roundVal(eCost.INR + mCost.INR, 2),
      };

      return {
        target_type: targetType,
        target_id: targetId,
        title,
        description,
        options,
        modules: expanded,
        electronic_bom: elec,
        mechanical_bom: mech,
        electronic_cost: eCost,
        mechanical_cost: mCost,
        total_cost: tCost,
      };
    }

    function configure(configId, opts = {}) {
      if (!configsById.has(configId)) {
        throw new ConfigError(
          `Unknown config '${configId}'. Valid configs: ${Array.from(configsById.keys()).join(", ")}`
        );
      }

      const spec = configsById.get(configId);
      const mods = (spec.base_modules || []).map((m) => [m.module, Number(m.qty)]);
      const resolvedOpts = {};

      const head = parseOptStr(opts.head);
      const arms = parseOptArms(opts.arms);
      const sbcAudio = parseOptBool(opts.sbc_audio);
      const sbcFull = parseOptBool(opts.sbc_full);
      const batteryPack = parseOptBool(opts.battery_pack);
      const psu12v = parseOptBool(opts.psu_12v);
      const scissorLift = parseOptBool(opts.scissor_lift);
      const aluBase = parseOptBool(opts.alu_base);
      const drive = parseOptStr(opts.drive);
      const chassis = parseOptStr(opts.chassis);

      // 1. Head validation
      const allowedHeads = spec.allowed_heads || [];
      if (allowedHeads.length > 0) {
        const chosenHead = head === null ? (spec.default_head || allowedHeads[0]) : head;
        if (!allowedHeads.includes(chosenHead)) {
          throw new ConfigError(
            `Config '${configId}' does not allow head='${chosenHead}'. Allowed: [${allowedHeads.join(", ")}]`
          );
        }
        resolvedOpts.head = chosenHead;
        mods.push([`head_${chosenHead}`, 1]);
      } else if (head !== null) {
        throw new ConfigError(`Config '${configId}' does not take a robot head (got head='${head}').`);
      }

      // 2. Optional arms (dual / single / none + boolean aliases)
      let allowedArmModes = Array.isArray(spec.allowed_arm_modes) ? [...spec.allowed_arm_modes] : [];
      if (allowedArmModes.length === 0 && spec.optional_arms) {
        allowedArmModes = ["dual", "none"];
      }
      if (allowedArmModes.length > 0) {
        let chosenArmMode;
        if (arms === null) {
          const defMode = spec.default_arm_mode !== undefined
            ? spec.default_arm_mode
            : (spec.default_arms === false ? "none" : "dual");
          chosenArmMode = normalizeArmMode(defMode);
        } else {
          chosenArmMode = normalizeArmMode(arms);
        }
        if (!allowedArmModes.includes(chosenArmMode)) {
          throw new ConfigError(
            `Config '${configId}' does not allow arms='${chosenArmMode}'. Allowed: [${allowedArmModes.join(", ")}]`
          );
        }
        resolvedOpts.arms = chosenArmMode;
        if (chosenArmMode === "dual") {
          mods.push([spec.arm_dual_module || "arm_am200_dual", 1]);
        } else if (chosenArmMode === "single") {
          mods.push([spec.arm_single_module || "arm_am200_single", 1]);
        }
      } else if (arms !== null) {
        throw new ConfigError(`Config '${configId}' has fixed arm configuration; 'arms' option is not applicable.`);
      }

      // 2b. Optional HRI Stereo Audio Kit inside plinth_sbc
      if (spec.optional_sbc_audio) {
        const chosenAudio = sbcAudio === null ? Boolean(spec.default_sbc_audio) : Boolean(sbcAudio);
        resolvedOpts.sbc_audio = chosenAudio;
        if (chosenAudio) mods.push(["plinth_sbc_audio", 1]);
      } else if (sbcAudio !== null) {
        throw new ConfigError(`Config '${configId}' has no SBC plinth; 'sbc_audio' option is not applicable.`);
      }

      // 2c. Optional Full Edge-AI SBC Cooling & Pmod Kit
      if (spec.optional_sbc_full) {
        const chosenSbcFull = sbcFull === null ? Boolean(spec.default_sbc_full) : Boolean(sbcFull);
        resolvedOpts.sbc_full = chosenSbcFull;
        if (chosenSbcFull) mods.push(["plinth_sbc_io_fan", 1]);
      } else if (sbcFull !== null) {
        throw new ConfigError(`Config '${configId}' has fixed full SBC plinth; 'sbc_full' option is not applicable.`);
      }

      // 2d. Optional 4S LiFePO4 Battery Pack + LVC/V-I Circuits
      if (spec.optional_battery_pack) {
        const chosenBat = batteryPack === null ? Boolean(spec.default_battery_pack) : Boolean(batteryPack);
        resolvedOpts.battery_pack = chosenBat;
        if (chosenBat) {
          const batQty = Number(spec.battery_pack_qty || 1);
          mods.push(["plinth_bat_pack", batQty]);
        }
      } else if (batteryPack !== null) {
        throw new ConfigError(`Config '${configId}' has fixed battery packs; 'battery_pack' option is not applicable.`);
      }

      // 2e. Optional 12 V AC-DC SMPS / Desktop Power Supply
      if (spec.optional_psu_12v) {
        const chosenPsu = psu12v === null ? Boolean(spec.default_psu_12v) : Boolean(psu12v);
        resolvedOpts.psu_12v = chosenPsu;
        if (chosenPsu) {
          mods.push([spec.psu_12v_module || "psu_12v_smps_150w", 1]);
        }
      } else if (psu12v !== null) {
        throw new ConfigError(
          `Config '${configId}' does not take a tethered 12V AC-DC PSU; 'psu_12v' option is not applicable.`
        );
      }

      // 2f. Optional Motorized Double-X Scissor Lift + 60 mm Mounting Standoffs (standalone mobile_base)
      if (spec.optional_scissor_lift) {
        const chosenLift = scissorLift === null ? Boolean(spec.default_scissor_lift) : Boolean(scissorLift);
        resolvedOpts.scissor_lift = chosenLift;
        if (chosenLift) {
          mods.push(["mobility_lift_standoffs", 1]);
          mods.push(["scissor_lift", 1]);
        }
      } else if (scissorLift !== null) {
        throw new ConfigError(
          `Config '${configId}' has fixed scissor lift configuration; 'scissor_lift' option is not applicable.`
        );
      }

      // 3. Optional tabletop aluminum baseplate
      if (spec.optional_alu_base) {
        const chosenAlu = aluBase === null ? (spec.default_alu_base !== false) : Boolean(aluBase);
        resolvedOpts.alu_base = chosenAlu;
        if (chosenAlu) mods.push(["tabletop_alu_base", 1]);
      } else if (aluBase !== null) {
        throw new ConfigError(`Config '${configId}' has fixed baseplate; 'alu_base' option is not applicable.`);
      }

      // 4. Mobile drive kinematics
      const allowedDrives = spec.allowed_drives || [];
      if (allowedDrives.length > 0) {
        const chosenDrive = drive === null ? (spec.default_drive || allowedDrives[0]) : drive;
        if (!allowedDrives.includes(chosenDrive)) {
          throw new ConfigError(
            `Config '${configId}' does not allow drive='${chosenDrive}'. Allowed: [${allowedDrives.join(", ")}]`
          );
        }
        resolvedOpts.drive = chosenDrive;
        mods.push([`mobile_drive_${chosenDrive}`, 1]);
      } else if (drive !== null) {
        throw new ConfigError(`Config '${configId}' is not a mobile base; 'drive' option is not applicable.`);
      }

      // 5. Mobile chassis plate style
      const allowedChassis = spec.allowed_chassis || [];
      if (allowedChassis.length > 0) {
        const chosenChassis = chassis === null ? (spec.default_chassis || allowedChassis[0]) : chassis;
        if (!allowedChassis.includes(chosenChassis)) {
          throw new ConfigError(
            `Config '${configId}' does not allow chassis='${chosenChassis}'. Allowed: [${allowedChassis.join(", ")}]`
          );
        }
        resolvedOpts.chassis = chosenChassis;
        mods.push([`mobile_fixed_chassis_${chosenChassis}`, 1]);
      } else if (chassis !== null) {
        throw new ConfigError(`Config '${configId}' does not support 'chassis' selection.`);
      }

      return aggregateBom("config", configId, spec.name, spec.description || "", resolvedOpts, mods);
    }

    function configureModule(moduleId, qty = 1) {
      if (!modulesById.has(moduleId)) {
        throw new ConfigError(
          `Unknown module '${moduleId}'. Valid modules: ${Array.from(modulesById.keys()).join(", ")}`
        );
      }
      const qInt = Number(qty);
      if (!Number.isInteger(qInt) || qInt < 1) {
        throw new ConfigError(`Invalid quantity '${qty}'.`);
      }
      const spec = modulesById.get(moduleId);
      return aggregateBom("module", moduleId, spec.name, spec.description || "", { qty: qInt }, [[moduleId, qInt]]);
    }

    function getSeedProfile(profileId) {
      const pid = String(profileId || "us_usd").trim();
      if (!seedProfiles.has(pid)) {
        throw new PriceProfileError(
          `Unknown seed price profile '${pid}'. Available: ${Array.from(seedProfiles.keys()).join(", ")}`
        );
      }
      return seedProfiles.get(pid);
    }

    function mergeOverrides(rows, profileName, region, currency, symbol, decimals, base, filename) {
      const merged = new Map();
      for (const [pid, e] of base.prices.entries()) {
        merged.set(pid, { ...e });
      }
      const overridden = new Set();
      const warnings = [];
      const fname = basename(filename);

      if (currency !== base.currency) {
        warnings.push(
          `Uploaded profile uses ${currency}; any part IDs omitted from '${fname}' ` +
            `fall back to ${base.profile_name} numeric values.`
        );
      }

      const priceKeyPriority = [
        "unit_price",
        "price",
        `unit_${currency.toLowerCase()}`,
        "unit_usd",
        "unit_cad",
        "unit_inr",
      ];

      for (let i = 0; i < rows.length; i++) {
        const row = rows[i];
        if (!row || typeof row !== "object" || Array.isArray(row)) {
          throw new PriceProfileError(`Entry #${i + 1} is not a valid record.`);
        }
        const pid = String(row.part_id ?? "").trim();
        if (!pid) {
          throw new PriceProfileError(`Entry #${i + 1} is missing 'part_id'.`);
        }

        let valRaw = null;
        for (const k of priceKeyPriority) {
          if (k in row && row[k] !== null && row[k] !== undefined && String(row[k]).trim() !== "") {
            valRaw = row[k];
            break;
          }
        }
        if (valRaw === null) {
          throw new PriceProfileError(`Part '${pid}' is missing a numeric unit_price.`);
        }

        const priceStr = String(valRaw).replaceAll(",", "").trim();
        const priceVal = Number(priceStr);
        if (!priceStr || Number.isNaN(priceVal) || !Number.isFinite(priceVal)) {
          throw new PriceProfileError(`Invalid price '${valRaw}' for part '${pid}'.`);
        }
        if (priceVal < 0) {
          throw new PriceProfileError(`Negative price (${priceVal}) is not allowed for part '${pid}'.`);
        }

        if (!knownPartIds.has(pid)) {
          warnings.push(`Ignored unknown part_id '${pid}' from uploaded file.`);
          continue;
        }

        const prev = merged.get(pid);
        const sourcing = String(row.sourcing ?? "").trim() || (prev ? prev.sourcing : null);
        const notes = String(row.notes ?? "").trim() || (prev ? prev.notes : null);
        merged.set(pid, { part_id: pid, unit_price: priceVal, sourcing, notes });
        overridden.add(pid);
      }

      if (overridden.size === 0) {
        throw new PriceProfileError(
          "Uploaded file did not match any known CotBot part_id values (e.g., COM-001, ARD-001, AM2-001)."
        );
      }

      return {
        profile_id: "user_upload",
        profile_name: profileName,
        region,
        currency,
        symbol,
        decimals,
        source: "user_upload",
        description: `Custom uploaded pricing from ${fname} (${overridden.size} part overrides; fallback: ${base.profile_name}).`,
        prices: merged,
        overridden_ids: overridden,
        warnings,
      };
    }

    function parseUserJson(text, filename, base) {
      let parsed;
      try {
        parsed = JSON.parse(text);
      } catch (exc) {
        throw new PriceProfileError(`Invalid JSON in '${filename}': ${exc.message}`);
      }

      let rows;
      let meta = {};
      if (Array.isArray(parsed)) {
        rows = parsed;
      } else if (parsed && typeof parsed === "object") {
        meta = parsed;
        rows = parsed.prices || parsed.parts;
        if (!Array.isArray(rows)) {
          throw new PriceProfileError("JSON profile must contain a 'prices' (or 'parts') array.");
        }
      } else {
        throw new PriceProfileError("JSON profile must be an object or array of part price entries.");
      }

      let currency = String(meta.currency || "").trim().toUpperCase();
      if (!currency) {
        for (const r of rows) {
          if (r && typeof r === "object" && r.currency) {
            currency = String(r.currency).trim().toUpperCase();
            break;
          }
        }
      }
      if (!currency) currency = base.currency;

      const [defaultSym, defaultDec] = CURRENCY_SYMBOLS[currency] || [`${currency} `, 2];
      const symbol = String(meta.symbol || (currency === base.currency ? base.symbol : defaultSym));
      const decimals = meta.decimals !== undefined && meta.decimals !== null
        ? Number(meta.decimals)
        : (currency === base.currency ? base.decimals : defaultDec);
      const profileName = String(meta.profile_name || `User Profile (${basename(filename)})`);
      const region = String(meta.region || "Custom Upload");

      return mergeOverrides(rows, profileName, region, currency, symbol, decimals, base, filename);
    }

    function parseUserCsv(text, filename, base) {
      const grid = parseCsvRows(text);
      if (grid.length === 0 || grid[0].every((c) => !String(c).trim())) {
        throw new PriceProfileError("CSV file has no header row.");
      }

      const rawHeaders = grid[0].map((h) => String(h || "").trim().toLowerCase());
      const headerSet = new Set(rawHeaders.filter(Boolean));
      if (!headerSet.has("part_id")) {
        throw new PriceProfileError("CSV file must include a 'part_id' column.");
      }

      const priceCols = ["unit_price", "price", "unit_usd", "unit_cad", "unit_inr"];
      if (!priceCols.some((c) => headerSet.has(c))) {
        throw new PriceProfileError(
          "CSV file must include 'unit_price' (or 'unit_usd'/'unit_cad'/'unit_inr')."
        );
      }

      const rows = [];
      let detectedCurrency = "";
      for (let i = 1; i < grid.length; i++) {
        const line = grid[i];
        const norm = {};
        let hasAny = false;
        for (let c = 0; c < rawHeaders.length; c++) {
          const key = rawHeaders[c];
          if (!key) continue;
          const val = String(line[c] ?? "").trim();
          if (val) hasAny = true;
          norm[key] = val;
        }
        if (!hasAny) continue;
        if (!norm.part_id) {
          throw new PriceProfileError(`Row ${i + 1} is missing 'part_id'.`);
        }
        if (!detectedCurrency && norm.currency) {
          detectedCurrency = norm.currency.toUpperCase();
        }
        rows.push(norm);
      }

      if (rows.length === 0) {
        throw new PriceProfileError("CSV file contained zero part rows.");
      }

      const currency = detectedCurrency || base.currency;
      const [defaultSym, defaultDec] = CURRENCY_SYMBOLS[currency] || [`${currency} `, 2];
      const symbol = currency === base.currency ? base.symbol : defaultSym;
      const decimals = currency === base.currency ? base.decimals : defaultDec;

      return mergeOverrides(
        rows,
        `User Profile (${basename(filename)})`,
        "Custom Upload",
        currency,
        symbol,
        decimals,
        base,
        filename
      );
    }

    function parseUserProfile(text, filename, baseProfileId = "us_usd") {
      const cleaned = String(text ?? "").replace(/^\uFEFF/, "");
      if (!cleaned.trim()) {
        throw new PriceProfileError("Uploaded price profile file is empty.");
      }
      const base = getSeedProfile(baseProfileId);
      const fname = String(filename || "upload.csv");
      const trimmedStart = cleaned.trimStart();
      if (fname.toLowerCase().endsWith(".json") || trimmedStart.startsWith("{") || trimmedStart.startsWith("[")) {
        return parseUserJson(cleaned, fname, base);
      }
      return parseUserCsv(cleaned, fname, base);
    }

    function existingRender(primary, fallback) {
      if (availableRenders.has(primary)) return primary;
      return fallback;
    }

    function pickRenderImage(targetType, targetId, flags) {
      if (targetType === "module") {
        const modMap = {
          head_ard: ["cotbot_ard_head_closeup.png", "cotbot_ard_head_closeup.png"],
          head_mcu: ["cotbot_head_closeup.png", "cotbot_desktop_core.png"],
          base_core: ["cotbot_hybrid_core_ard.png", "cotbot_hybrid_core_ard.png"],
          base_core_3dp_mcu: ["cotbot_desktop_core.png", "cotbot_desktop_core.png"],
          plinth_bottom_cover: ["module_plinth_bottom_cover.png", "cotbot_hybrid_core_ard.png"],
          plinth_mobility: ["module_plinth_mobility.png", "cotbot_tabletop_am200.png"],
          plinth_dcdc: ["module_plinth_dcdc.png", "cotbot_hybrid_core_ard.png"],
          plinth_sbc_min: ["plinth_internals.png", "plinth_internals.png"],
          plinth_sbc_io_fan: ["plinth_internals.png", "plinth_internals.png"],
          plinth_sbc: ["plinth_internals.png", "plinth_internals.png"],
          plinth_sbc_audio: ["plinth_sbc_audio_internals.png", "plinth_sbc_audio_internals.png"],
          plinth_bat_tethered: ["module_plinth_bat.png", "cotbot_hybrid_core_ard.png"],
          plinth_bat_pack: ["module_plinth_bat.png", "cotbot_hybrid_core_ard.png"],
          plinth_bat: ["module_plinth_bat.png", "cotbot_hybrid_stack2_ard.png"],
          arm_am200_single: ["module_arm_am200_single.png", "cotbot_tabletop_am200.png"],
          arm_am200_dual: ["module_arm_am200_dual.png", "cotbot_tabletop_am200.png"],
          tabletop_am200_rig: ["module_tabletop_am200_rig.png", "cotbot_tabletop_am200.png"],
          mobility_diff_base: ["cotbot_mobility_diff_base.png", "cotbot_mobility_diff_base.png"],
          mobility_lift_standoffs: ["cotbot_mobility_base_scissor_lift.png", "cotbot_mobility_diff_base.png"],
          scissor_lift: ["cotbot_scissor_lift_desk.png", "cotbot_scissor_lift_desk.png"],
          arm_towers_mobile: ["module_arm_towers_mobile.png", "cotbot_mobile_am200_desk.png"],
          psu_12v_smps_350w: ["cotbot_tabletop_am200.png", "cotbot_tabletop_am200.png"],
          psu_12v_smps_150w: ["cotbot_hybrid_core_ard.png", "cotbot_hybrid_core_ard.png"],
          psu_12v_mcu_8a: ["cotbot_desktop_core.png", "cotbot_desktop_core.png"],
        };
        const [primary, fallback] = modMap[targetId] || ["cotbot_v02_family_hero.png", "cotbot_v02_family_hero.png"];
        return existingRender(primary, fallback);
      }

      if (flags.is_3dp_monolithic || flags.head === "mcu") {
        return existingRender("cotbot_desktop_core.png", "cotbot_v02_family_hero.png");
      }

      if (flags.has_mobility_base && !flags.has_base) {
        if (flags.has_scissor_lift) {
          return existingRender("cotbot_mobility_base_scissor_lift.png", "cotbot_scissor_lift_desk.png");
        }
        return existingRender("cotbot_mobility_diff_base.png", "cotbot_mobility_diff_base.png");
      }

      const h = "ard";
      const am = ["dual", "single", "none"].includes(flags.arm_mode) ? flags.arm_mode : "dual";

      if (flags.has_mobility_base && flags.has_scissor_lift) {
        if (am === "dual" && !flags.has_sbc_audio) return "cotbot_mobile_am200_desk.png";
        const audTag = flags.has_sbc_audio ? "_audio" : "";
        return existingRender(`cotbot_mobile_am200${audTag}_${am}_${h}.png`, "cotbot_mobile_am200_desk.png");
      }

      if (flags.has_tabletop_rig) {
        if (am === "dual" && !flags.has_sbc_audio) return "cotbot_tabletop_am200.png";
        const audTag = flags.has_sbc_audio ? "_audio" : "";
        return existingRender(`cotbot_tabletop_am200_sbc${audTag}_${am}_${h}.png`, "cotbot_tabletop_am200.png");
      }

      if (!flags.has_sbc_full && !flags.has_battery_pack && flags.has_sbc_audio) {
        return existingRender("cotbot_hybrid_core_ard.png", "cotbot_hybrid_sbc_audio_ard.png");
      }
      if (flags.has_sbc_audio) {
        return existingRender("cotbot_hybrid_sbc_audio_ard.png", "cotbot_hybrid_core_ard.png");
      }
      return existingRender("cotbot_hybrid_sbc_ard.png", "cotbot_hybrid_core_ard.png");
    }

    function buildVisualMetadata(bom) {
      const mods = {};
      for (const [m, q] of bom.modules) mods[m] = Number(q);

      const headArdQty = mods.head_ard || 0;
      const headMcuQty = mods.head_mcu || 0;
      const head = headArdQty > 0 ? "ard" : (headMcuQty > 0 ? "mcu" : null);

      const baseQty = mods.base_core || 0;
      const base3dpQty = mods.base_core_3dp_mcu || 0;
      const bottomCoverQty = mods.plinth_bottom_cover || 0;
      const plinthMobQty = mods.plinth_mobility || 0;
      const sbcQty = mods.plinth_sbc_min || 0;
      const sbcIoFanQty = mods.plinth_sbc_io_fan || 0;
      const sbcAudioQty = mods.plinth_sbc_audio || 0;
      const batCount = mods.plinth_bat_tethered || 0;
      const batPackCount = mods.plinth_bat_pack || 0;
      const dcdcQty = mods.plinth_dcdc || 0;
      const armCount = mods.arm_am200_single || 0;
      const tabletopRigQty = mods.tabletop_am200_rig || 0;
      const mobilityBaseQty = mods.mobility_diff_base || 0;
      const liftStandoffsQty = mods.mobility_lift_standoffs || 0;
      const scissorLiftQty = mods.scissor_lift || 0;
      const mobileTowersQty = mods.arm_towers_mobile || 0;
      const psu350Qty = mods.psu_12v_smps_350w || 0;
      const psu150Qty = mods.psu_12v_smps_150w || 0;
      const psuMcuQty = mods.psu_12v_mcu_8a || 0;

      const hasBase = (baseQty + base3dpQty) > 0;
      const is3dpMonolithic = base3dpQty > 0;
      const hasBottomCover = bottomCoverQty > 0 || is3dpMonolithic;
      const hasPlinthMobility = plinthMobQty > 0;
      const hasSbc = sbcQty > 0;
      const hasSbcFull = sbcIoFanQty > 0;
      const hasSbcAudio = sbcAudioQty > 0;
      const hasBatteryPack = batPackCount > 0;
      const hasPsu12v = (psu350Qty + psu150Qty + psuMcuQty) > 0;
      const hasDcdc = dcdcQty > 0;
      const hasTabletopRig = tabletopRigQty > 0;
      const tabletopTowerMm = hasTabletopRig ? 210 : 0;
      const hasMobilityBase = mobilityBaseQty > 0;
      const hasLiftStandoffs = liftStandoffsQty > 0;
      const hasScissorLift = scissorLiftQty > 0;
      const hasMobileTowers = mobileTowersQty > 0;
      const moduleQty = bom.target_type === "module" ? Number(bom.options.qty || 1) : 1;

      let heightMm = 0;
      let heightLabel = "Sub-Assembly";
      let footprint = "240 × 220 mm";

      if (hasMobilityBase && hasScissorLift && hasBase) {
        heightMm = 1552;
        heightLabel = "1,197–1,552 mm (355 mm lift)";
        footprint = "592 × 508 mm (480×480 base · 544 mm track)";
      } else if (hasMobilityBase && hasScissorLift) {
        heightMm = 891;
        heightLabel = "536–891 mm (355 mm lift)";
        footprint = "592 × 508 mm (480×480 base · 544 mm track)";
      } else if (hasTabletopRig && hasBase) {
        heightMm = 692;
        heightLabel = `~${heightMm} mm (w/ 18 mm feet · +210 mm towers)`;
        footprint = "600 × 330 × 5 mm 6061-T6 Al";
      } else if (is3dpMonolithic) {
        heightMm = head === "mcu" ? 314 : 220;
        heightLabel = `~${heightMm} mm (100% 3DP Monolithic)`;
        footprint = "240 × 220 mm (Zero Laser Cutting)";
      } else if (hasMobilityBase) {
        heightMm = 230;
        heightLabel = "230 mm (2-Deck Base up to Sensor Plate)";
        footprint = "592 × 508 mm (480×480 decks · 544 mm track)";
      } else if (hasScissorLift) {
        heightMm = 596;
        heightLabel = "241–596 mm (incl. Lower Baseplate · 355 mm stroke)";
        footprint = "480 × 480 mm base · 480 × 390 mm top deck";
      } else if (bom.target_type === "module" && bom.target_id === "mobility_lift_standoffs") {
        heightMm = 60;
        heightLabel = "60 mm Open Sensor Mezzanine Standoffs";
        footprint = "6× 60 mm 2020 Extrusions + 12× M5×16";
      } else if (hasTabletopRig) {
        heightMm = 238;
        heightLabel = "~238 mm (+210 mm unified towers)";
        footprint = "600 × 330 × 5 mm 6061-T6 Al";
      } else if (hasMobileTowers) {
        heightMm = 215;
        heightLabel = "+210 mm Elevated Towers";
        footprint = "480 × 300 mm portal span";
      } else if (bom.target_type === "module" && (bom.target_id === "head_ard" || bom.target_id === "head_mcu")) {
        heightMm = 150;
        heightLabel = "150 mm (Head Shell)";
        footprint = "140 × 96 mm (Head Clamshell)";
      } else if (bom.target_type === "module" && bom.target_id === "plinth_sbc_audio") {
        heightMm = 57;
        heightLabel = "Fits inside 90 mm SBC Plinth";
        footprint = "156 × 32 mm Twin Enclosure + Amp Tray";
      } else if (bom.target_type === "module" && bom.target_id === "plinth_sbc_io_fan") {
        heightMm = 40;
        heightLabel = "Fits inside 90 mm SBC Plinth";
        footprint = "40 × 40 × 10 mm Rear Fan + 2× Pmod";
      } else if (bom.target_type === "module" && bom.target_id === "plinth_bat_pack") {
        heightMm = 76;
        heightLabel = "Fits inside 86 mm Battery Plinth";
        footprint = "174 × 114 × 76 mm Pack + LVC/V-I";
      } else if (bom.target_type === "module" && bom.target_id.startsWith("psu_12v_")) {
        heightMm = 0;
        heightLabel = "External AC-DC 12 V Power Supply";
        footprint = "Desktop / Workbench PSU";
      } else {
        if (hasBase) heightMm += head === "ard" ? 285 : 210;
        else if (head) heightMm += 150;
        heightMm += sbcQty * 90;
        heightMm += batCount * 86;
        heightMm += dcdcQty * 78;
        if (hasPlinthMobility) {
          heightMm += plinthMobQty * 44;
          footprint = "240 × 247 mm (plinth_mobility)";
        }
        heightMm += bottomCoverQty * 19;
        if (heightMm > 0) {
          heightLabel = `~${heightMm} mm`;
        } else if (armCount > 0) {
          heightLabel = "522.5 mm max reach";
          footprint = "138 × 126 mm base (80×60 M5)";
        }
      }

      // Exact v02.00 PETG-HS filament & support estimates (OrcaSlicer verified)
      let petgG = 0;
      let supG = 0.0;
      petgG += baseQty * 1150;
      supG += baseQty * 2.55;
      petgG += base3dpQty * 1120;
      supG += base3dpQty * 2.55;
      petgG += bottomCoverQty * 73;
      petgG += headArdQty * 105;
      petgG += headMcuQty * 106;
      petgG += sbcQty * 195 + sbcIoFanQty * 75;
      petgG += sbcAudioQty * 100;
      petgG += batCount * 165 + batPackCount * 60;
      petgG += dcdcQty * 230;
      petgG += plinthMobQty * 438;
      petgG += mobileTowersQty * 378;
      petgG += mobilityBaseQty * 480;
      supG += mobilityBaseQty * 42.92;
      petgG += scissorLiftQty * 140;
      petgG += armCount * 660;
      supG += armCount * 88.65;

      let petgSummary;
      if (petgG > 0) {
        const spools = Math.max(1, Math.floor((petgG * 1.12 + 999) / 1000));
        const supStr = supG < 10 ? supG.toFixed(2) : Math.round(supG).toFixed(0);
        petgSummary = `~${formatNumberInt(petgG)} g (${spools}× 1 kg · ${supStr} g sup)`;
      } else {
        petgSummary = "0 g (Electronics / Power Supply Kit)";
      }

      // Laser-cut panel count summary
      let panels3mm = 0;
      panels3mm += baseQty * 5;
      panels3mm += bottomCoverQty * 3;
      panels3mm += sbcQty * 3;
      panels3mm += batCount * 3;
      panels3mm += dcdcQty * 3;

      let plates5mm = 0;
      plates5mm += tabletopRigQty * 1;
      plates5mm += mobilityBaseQty * 14;
      plates5mm += scissorLiftQty * 14;
      plates5mm += mobileTowersQty * 9;

      const laserParts = [];
      if (panels3mm) laserParts.push(`${panels3mm}× 3 mm Birch/Acrylic`);
      if (plates5mm) laserParts.push(`${plates5mm}× 5 mm 6061-T6 Al`);
      const laserSummary = laserParts.length > 0
        ? laserParts.join(" + ")
        : (is3dpMonolithic ? "None — 100% 3D-Printed (Zero Laser Cutting)" : "None (3D-Printed / COTS only)");

      // DOF & ROS 2 URDF summary
      let dof = 0;
      if (hasBase) dof += 2 * (baseQty + base3dpQty);
      dof += armCount * 7;
      if (hasMobilityBase) dof += 2 * mobilityBaseQty;
      if (hasScissorLift) dof += 1 * scissorLiftQty;

      let urdf = null;
      let walkthrough = "";
      let walkthroughPath = "";
      let dofSummary = "";

      if (bom.target_type === "config") {
        if (hasMobilityBase && hasScissorLift && hasBase) {
          urdf = "cotbot_mobile_am200_ard";
          walkthrough = "Mobile 5-Tier CotBot — Diff-Drive + Scissor Lift + AM-ARM200";
          walkthroughPath = "design/mechanical.md";
        } else if (hasMobilityBase && hasScissorLift) {
          urdf = "cotbot_mobility_base_lift";
          walkthrough = "2-Deck Diff-Drive Base + 60 mm Standoffs + TR12×2 Scissor Lift";
          walkthroughPath = "docs/mobility-base/README.md";
        } else if (hasMobilityBase) {
          urdf = "cotbot_mobility_base";
          walkthrough = "Standalone 2-Deck Diff-Drive Mobile Base (Up to Sensor Plate)";
          walkthroughPath = "docs/mobility-base/README.md";
        } else if (hasTabletopRig) {
          urdf = "cotbot_tabletop_am200_ard";
          walkthrough = "Single-Plate 600×330 Tabletop AM-ARM200 (Unified 5-Tier Torso)";
          walkthroughPath = "design/mechanical.md";
        } else if (is3dpMonolithic) {
          urdf = "cotbot_desktop_mcu";
          walkthrough = "Low-Cost Core-Only 100% 3D-Printed ESP32-P4 Desktop";
          walkthroughPath = "cotbot-mcu-core/README.md";
        } else {
          urdf = "cotbot_desktop_ard";
          walkthrough = "Core Hybrid Desktop (4-Tier Stack: Head + Base + SBC + DCDC + Battery)";
          walkthroughPath = "design/circuit.md";
        }
        dofSummary = `${dof}-DOF · URDF: ${urdf}`;
      } else {
        walkthrough = "CotBot v02.00 Standalone Sub-Assembly";
        walkthroughPath = ["head_mcu", "base_core_3dp_mcu", "psu_12v_mcu_8a"].includes(bom.target_id)
          ? "cotbot-mcu-core/README.md"
          : "design/mechanical.md";
        dofSummary = dof > 0 ? `${dof}-DOF Sub-Assembly` : "Structural / Power Module";
      }

      // Dynamic active-option badges
      const activeBadges = [];
      if (bom.target_type === "config") {
        if (head === "ard") activeBadges.push("ard-mod · UNO Q + Media Carrier (72 mm Stereo)");
        else if (head === "mcu") activeBadges.push('mcu-mod · ESP32-P4-NANO 4.3" Single-Cam (100% 3DP Base)');

        if ("arms" in bom.options) {
          const am = String(bom.options.arms);
          if (am === "dual") activeBadges.push("Dual AM-ARM200 (2× Arms · 14 Servos)");
          else if (am === "single") activeBadges.push("Single AM-ARM200 (1× Arm · 7 Servos)");
          else activeBadges.push("No Arms (Arm-Ready Towers)");
        }
        if ("sbc_full" in bom.options) {
          activeBadges.push(
            bom.options.sbc_full
              ? "SBC Plinth: Full Edge-AI Ready (+4010 Fan & Pmods)"
              : "SBC Plinth: Minimal (Audio/DC-DC Ready — SBC Optional)"
          );
        }
        if ("sbc_audio" in bom.options) {
          activeBadges.push(
            bom.options.sbc_audio
              ? "HRI Stereo Audio Kit (2× 52 mm + TPA3110)"
              : "Stereo Audio Omitted (Pre-Cut Grilles Ready)"
          );
        }
        if (batCount === 2) {
          activeBadges.push(
            hasBatteryPack
              ? "2× Isolated 4S LiFePO4 Batteries (Cordless)"
              : "2× Battery Plinths: Tethered (Rockers + Protection Only)"
          );
        } else if (batCount === 1) {
          activeBadges.push(
            hasBatteryPack
              ? "1× 4S LiFePO4 + LVC/MOSFET + V/I + Rockers"
              : "Tethered Battery Plinth (Rockers + Fuse/Diode Only)"
          );
        }
        if (psu350Qty > 0) activeBadges.push("12 V 29 A (350 W) Mean Well LRS-350-12 SMPS");
        else if (psu150Qty > 0) activeBadges.push("12 V 12.5 A (150 W) Mean Well LRS-150-12 SMPS");
        else if (psuMcuQty > 0) activeBadges.push("12 V 8 A (96 W) Barrel DC Adapter (5.5×2.1 mm)");
        if (hasMobilityBase && !hasBase) {
          activeBadges.push("2-Deck BLDC Hub AMR Base (480×480 mm · 180 mm Bay · 4× 608-2RS)");
          if ("scissor_lift" in bom.options) {
            activeBadges.push(
              bom.options.scissor_lift
                ? "6× 60 mm Standoffs + NEMA 23 TR12×2 Scissor Lift w/ Baseplate (536–891 mm)"
                : "Base Only — Up to Sensor Plate (230 mm Tall · No Scissor Lift)"
            );
          }
        }
      } else {
        activeBadges.push(`Standalone Module: ${bom.target_id}`);
        if (moduleQty > 1) activeBadges.push(`Quantity ×${moduleQty}`);
      }

      // Policy notes
      const policyNotes = [];
      if (is3dpMonolithic) {
        policyNotes.push(
          'Low-Cost 100% 3D-Printed Core-Only Option (cotbot-mcu-core/): Zero laser cutting required! Uses 23 self-contained .3mf files (older monolithic base_shell + base_top_plate + 19 mm plinth_bottom_cover + 4.3" ESP32-P4 head) + 18 shared common/ .3mf files. Strictly Core-only (no plinths, no arms, no mobility).'
        );
        policyNotes.push(
          "12 V DC Wall Power (PSU-003): Recommended 12 V 6–8 A (72–96 W, e.g., Mean Well GST90A12 6.67 A or standard 12 V 8 A UL/CE brick) with 5.5 × 2.1 mm center-positive barrel plug straight into base_shell rear DC-099 jack J1 (<6 A worst-case pan+tilt stall + head draw)."
        );
      } else if (hasBase) {
        policyNotes.push(
          "Quiet Base Acoustic Zone: Base (98 mm) has ZERO rockers, ZERO speakers, and ZERO fans — Waveshare ESP32-P4-Core + 74AHCT126 drives all 3 servo buses while 2× INMP441 stereo mics (112 mm) + HLK-LD2420 radar sit cleanly behind the front panel."
        );
      }
      if (hasSbc) {
        if (hasSbcFull) {
          policyNotes.push(
            "Full Edge-AI SBC Plinth (User SBC Excluded): plinth_sbc (90 mm) uses universal common_panel_base_grid.dxf + zero-insert tray_sbc_grid_adapter (RPi 5 / Jetson Orin / UNO Q / VENTUNO Q) + right Buck-Boost + rear 4010 PWM fan + dual Pmods — add your chosen SBC separately."
          );
        } else {
          policyNotes.push(
            "Minimal SBC Plinth Mode (90 mm Shell Included): Keeps the standard torso geometry & right-corridor Buck-Boost DC-DC (plus optional twin 52 mm speakers & TPA3110 amp) with ZERO user SBC board, rear 4010 fan, or Pmod headers required until you upgrade."
          );
        }
      }
      if (hasSbcAudio) {
        policyNotes.push(
          "HRI Stereo Audio Kit: 2× 52 mm 4-Ohm 5–10 W neodymium speakers in overhang-free airtight twin-chamber sbc_speaker_enclosure (8× straight-down M3 inserts + open 30×44.6 mm central intake duct) + 90°-rotated 12 V TPA3110 amp fed directly by Head shielded stereo line-out (zero USB DAC needed!)."
        );
      }
      if (batCount >= 1 && !hasBatteryPack) {
        if (hasTabletopRig) {
          policyNotes.push(
            "Tethered Tabletop 12 V SMPS Power Option: Both 4S LiFePO4 battery packs & LVC/V-I circuits are optional on Tabletop! Power the dual AM-ARM200 rig from a Mean Well LRS-350-12 (12 V 29 A 350 W SMPS, 3× V+/V- terminals → dual 12 AWG XT60 leads into batt #1/#2 rear XT60E-M; use LRS-200-12 17 A for single arm, or LRS-450-12 w/ AGX Orin)."
          );
        } else {
          policyNotes.push(
            "Tethered Battery/Switch Plinth Mode: Keeps ONLY the 86 mm hybrid shell, single KCD4-203 front rocker (SW1: BATT / OFF / WALL XT60), 25 A blade fuse + 10SQ045 diode + 7.5 A charge fuse/cap, and rear XT60E-M wall power inlet — power from a 12 V 10–12.5 A SMPS (e.g., Mean Well LRS-150-12 150 W) with NO 4S LiFePO4 pack, LVC, or INA226 circuits needed!"
          );
        }
      }
      if (hasMobilityBase) {
        if (hasScissorLift || hasLiftStandoffs) {
          policyNotes.push(
            "Sensor Mezzanine Policy (6× 60 mm 2020 Standoffs Included): Combining the 2-Deck Mobile Base + Scissor Lift adds 6× 60 mm outboard/middle 2020 standoffs (12× M5×16 SHCS, zero upper-deck CSK) forming the 60 mm Open Sensor Mezzanine beneath the scissor lift's lower baseplate (mobility_upper_deck); LiDARs & RGB-D cameras are user-supplied and excluded from the BOM."
          );
        } else {
          policyNotes.push(
            "Open Sensor Plate Top (Z = 230 mm · 180 mm Battery Bay · User Sensors Excluded): Standalone 2-Deck Mobile Base ends at mobility_sensor_deck (universal 20×20 mm M3 standoff grid + vertical rib M3 rack grid for rigid L-shelves + aligned Power/Signal chimneys) — mount LiDARs, RGB-D cameras, or custom payloads straight on top with 360° sky view!"
          );
        }
        if (hasBase) {
          policyNotes.push(
            "Mandatory Mobile Torso (5 Plinth Tiers · 482 mm): Both plinth_sbc (90 mm) and 2× plinth_bat (86 mm each) are required on Mobile; consolidating arm power + cooling into single 78 mm plinth_dcdc lowers CG by -54 mm. BLDC hub rocker pods use 4× 608-2RS pivot bearings + 10 mm stacked metal axle clamps."
          );
        } else if (hasScissorLift) {
          policyNotes.push(
            "Zero-Bending Motorized Scissor Lift (355 mm Stroke · 536–891 mm): Includes its lower 480×480 mm mounting plate (mobility_upper_deck) + flat 5.0 mm 6061-T6 Al bars + 4× 380 mm 2020 backbones + 2040 crossbeam + NEMA 23 2.5:1 spur gears + self-locking TR12×2 leadscrew (300+ kgf power-off hold) + horizontal KW12 bed-to-max limits & 3 aligned wire grommets!"
          );
        } else {
          policyNotes.push(
            "Upgrade-Ready to Scissor Lift: mobility_sensor_deck is pre-drilled with 6× Ø5.5 mm mounts & 3 aligned wire grommets so adding the 60 mm 2020 Standoff Kit + Motorized Scissor Lift (which includes its lower baseplate mobility_upper_deck) requires zero re-cutting. BLDC hub rocker pods use 4× 608-2RS pivot bearings."
          );
        }
      } else if (hasTabletopRig) {
        policyNotes.push(
          "Unified 5-Tier Torso & +210 mm Arm Towers: Tabletop carries the EXACT SAME 5-tier hybrid torso shells and +210 mm European 2020 arm pedestal towers as Mobile — add 2× 4S LiFePO4 packs + SBC anytime for a 100% zero-waste 1:1 upgrade onto scissor_mount_plate!"
        );
      }
      if (panels3mm > 0) {
        policyNotes.push(
          "Unified-Grid Hybrid Fabrication: Zero brass inserts on base/plinth shells (DIN 934 steel hex nuts). All active tiers share ONE common_panel_base_grid.dxf (75× M3). Laser-cut 3.0 mm Birch Ply, Cast Acrylic, or POM — NEVER ABS or PVC."
        );
      }

      const armMode = "arms" in bom.options ? String(bom.options.arms) : null;
      const renderFile = pickRenderImage(bom.target_type, bom.target_id, {
        head,
        arm_mode: armMode,
        has_base: hasBase,
        is_3dp_monolithic: is3dpMonolithic,
        has_sbc: hasSbc,
        has_sbc_full: hasSbcFull,
        has_sbc_audio: hasSbcAudio,
        bat_count: batCount,
        has_battery_pack: hasBatteryPack,
        has_tabletop_rig: hasTabletopRig,
        has_mobility_base: hasMobilityBase,
        has_lift_standoffs: hasLiftStandoffs,
        has_scissor_lift: hasScissorLift,
      });

      // Relative path works both via file:// and any HTTP/GitHub Pages base URL
      const renderUrl = `static/renders/${renderFile}`;
      const captionBits = activeBadges.filter((b) => !b.startsWith("Quantity "));
      const renderCaption = captionBits.length > 0
        ? `Studio CAD Render: ${captionBits.join(" · ")} (${renderFile})`
        : `CotBot ${releaseVersion} Studio Render (${renderFile})`;

      return {
        release_version: releaseVersion,
        render_url: renderUrl,
        render_file: renderFile,
        render_caption: renderCaption,
        active_badges: activeBadges,
        module_qty: moduleQty,
        head,
        has_base: hasBase,
        is_3dp_monolithic: is3dpMonolithic,
        has_bottom_cover: hasBottomCover,
        has_plinth_mobility: hasPlinthMobility,
        has_sbc: hasSbc,
        has_sbc_full: hasSbcFull,
        has_sbc_audio: hasSbcAudio,
        bat_count: batCount,
        bat_pack_count: batPackCount,
        has_battery_pack: hasBatteryPack,
        has_psu_12v: hasPsu12v,
        has_dcdc: hasDcdc,
        arm_count: armCount,
        has_tabletop_rig: hasTabletopRig,
        tabletop_tower_mm: tabletopTowerMm,
        has_mobility_base: hasMobilityBase,
        has_lift_standoffs: hasLiftStandoffs,
        has_scissor_lift: hasScissorLift,
        has_mobile_towers: hasMobileTowers,
        height_mm: heightMm,
        height_label: heightLabel,
        footprint,
        petg_grams: petgG,
        support_grams: roundVal(supG, 2),
        petg_summary: petgSummary,
        panels_3mm: panels3mm,
        plates_5mm: plates5mm,
        laser_summary: laserSummary,
        dof,
        dof_summary: dofSummary,
        ros2_urdf: urdf,
        walkthrough,
        walkthrough_path: walkthroughPath,
        policy_notes: policyNotes,
      };
    }

    function priceLines(lines, profile) {
      return lines.map((ln) => {
        const entry = profile.prices.get(ln.part_id);
        const unitP = entry ? entry.unit_price : ln.unit_usd;
        const totalP = unitP * ln.qty;
        const sourcing = (entry && entry.sourcing) ? entry.sourcing : ln.sourcing;
        const notes = (entry && entry.notes) ? entry.notes : ln.notes;
        const isOverridden = profile.overridden_ids.has(ln.part_id);
        return {
          part_id: ln.part_id,
          module: ln.module,
          category: ln.category,
          name: ln.name,
          spec: ln.spec,
          qty: ln.qty,
          currency: profile.currency,
          symbol: profile.symbol,
          decimals: profile.decimals,
          unit_price: roundVal(unitP, profile.decimals),
          total_price: roundVal(totalP, profile.decimals),
          _raw_unit: unitP,
          _raw_total: totalP,
          unit_formatted: formatMoney(unitP, profile.symbol, profile.decimals),
          total_formatted: formatMoney(totalP, profile.symbol, profile.decimals),
          sourcing,
          notes,
          is_overridden: isOverridden,
          price_source: isOverridden ? "user_upload" : "app_seed",
          ref_total_usd: roundVal(ln.total_usd, 2),
        };
      });
    }

    function resolveBom(params) {
      const mode = String(params.mode || "config").trim().toLowerCase();
      let bom;
      if (mode === "module") {
        const mid = parseOptStr(params.module_id);
        if (!mid) throw new ConfigError("Please select a standalone module.");
        const qtyRaw = params.qty !== undefined && params.qty !== null && params.qty !== "" ? params.qty : 1;
        const qty = Number(qtyRaw);
        if (!Number.isInteger(qty)) throw new ConfigError(`Invalid quantity '${qtyRaw}'.`);
        bom = configureModule(mid, qty);
      } else {
        const cid = parseOptStr(params.config_id);
        if (!cid) throw new ConfigError("Please select a robot configuration.");
        bom = configure(cid, {
          head: params.head,
          arms: params.arms,
          sbc_audio: params.sbc_audio,
          sbc_full: params.sbc_full,
          battery_pack: params.battery_pack,
          psu_12v: params.psu_12v,
          scissor_lift: params.scissor_lift,
          alu_base: params.alu_base,
          drive: params.drive,
          chassis: params.chassis,
        });
      }

      const priceMode = String(params.price_mode || "app").trim().toLowerCase();
      const seedId = String(params.price_profile || "us_usd").trim();
      let profile;
      if (params.profile) {
        profile = params.profile;
      } else if (priceMode === "upload") {
        if (!params.user_price_content) {
          throw new PriceProfileError(
            "Price source is set to 'Upload Custom Profile', but no CSV/JSON price file was uploaded."
          );
        }
        profile = parseUserProfile(
          params.user_price_content,
          params.user_price_filename || "user-price-profile.csv",
          seedId
        );
      } else {
        profile = getSeedProfile(seedId);
      }

      const elecLines = priceLines(bom.electronic_bom, profile);
      const mechLines = priceLines(bom.mechanical_bom, profile);
      const elecTot = elecLines.reduce((acc, x) => acc + x._raw_total, 0);
      const mechTot = mechLines.reduce((acc, x) => acc + x._raw_total, 0);
      const grandTot = elecTot + mechTot;
      const visual = buildVisualMetadata(bom);

      const cleanLine = (l) => {
        const { _raw_unit, _raw_total, symbol, decimals, ...pub } = l;
        return pub;
      };

      return {
        release_version: releaseVersion,
        target_type: bom.target_type,
        target_id: bom.target_id,
        title: bom.title,
        description: bom.description,
        options: bom.options,
        modules: bom.modules.map(([m, q]) => ({ module: m, qty: q })),
        price_profile: {
          profile_id: profile.profile_id,
          profile_name: profile.profile_name,
          region: profile.region,
          currency: profile.currency,
          symbol: profile.symbol,
          decimals: profile.decimals,
          source: profile.source,
          description: profile.description,
          override_count: profile.overridden_ids.size,
          warnings: [...profile.warnings],
        },
        totals: {
          currency: profile.currency,
          symbol: profile.symbol,
          decimals: profile.decimals,
          electronic: roundVal(elecTot, profile.decimals),
          mechanical: roundVal(mechTot, profile.decimals),
          grand_total: roundVal(grandTot, profile.decimals),
          electronic_formatted: formatMoney(elecTot, profile.symbol, profile.decimals),
          mechanical_formatted: formatMoney(mechTot, profile.symbol, profile.decimals),
          grand_total_formatted: formatMoney(grandTot, profile.symbol, profile.decimals),
          electronic_count: elecLines.length,
          mechanical_count: mechLines.length,
          total_unique_parts: elecLines.length + mechLines.length,
          reference_catalog_costs: {
            electronic: bom.electronic_cost,
            mechanical: bom.mechanical_cost,
            total: bom.total_cost,
          },
        },
        visual,
        electronic_bom: elecLines.map(cleanLine),
        mechanical_bom: mechLines.map(cleanLine),
      };
    }

    /* ---- Exporters (Markdown, CSV, ZIP, Seed & Template Generators) ---- */

    function mdTable(lines, currency) {
      if (!lines || lines.length === 0) return "_None_\n";
      const hdr = `| Part ID | Module | Name | Spec | Qty | Unit (${currency}) | Total (${currency}) | Source | Sourcing |`;
      const sep = "| :--- | :--- | :--- | :--- | ---: | ---: | ---: | :--- | :--- |";
      const rows = [hdr, sep];
      for (const x of lines) {
        const srcBadge = x.is_overridden ? "Custom" : "App";
        rows.push(
          `| \`${x.part_id}\` | \`${x.module}\` | ${x.name} | ${x.spec} | ${x.qty} | ${x.unit_formatted} | ${x.total_formatted} | ${srcBadge} | ${x.sourcing} |`
        );
      }
      return rows.join("\n") + "\n";
    }

    function renderMarkdown(result) {
      const prof = result.price_profile;
      const vis = result.visual;
      const tot = result.totals;
      const cur = prof.currency;
      const refCosts = tot.reference_catalog_costs;

      const optEntries = Object.entries(result.options || {});
      const optsStr = optEntries.length > 0
        ? optEntries.map(([k, v]) => `\`${k}=${v}\``).join(", ")
        : "_default_";
      const modsStr = (result.modules || []).map((m) => `\`${m.module}\` ×${m.qty}`).join(", ");

      const out = [
        `# CotBot™ \`${result.release_version}\` BOM — ${result.title}`,
        "",
        `> ${result.description}`,
        "",
        `- **Release:** \`CotBot™ ${result.release_version}\` by \`sci.engineer™\``,
        `- **Target (${result.target_type}):** \`${result.target_id}\``,
        `- **Walkthrough / Reference:** ${vis.walkthrough || ""} (\`${vis.walkthrough_path || ""}\`)`,
        `- **Options:** ${optsStr}`,
        `- **Included Modules:** ${modsStr}`,
        `- **Price Profile:** ${prof.profile_name} (\`${cur}\` · source: \`${prof.source}\`)`,
        `- **Footprint / Height:** ${vis.footprint} · ${vis.height_label || "—"}`,
        `- **3D Print Budget (PETG-HS):** ${vis.petg_summary || "—"}`,
        `- **Laser-Cut Flat Plates:** ${vis.laser_summary || "—"}`,
        `- **Kinematics / ROS 2:** ${vis.dof_summary || "—"}`,
        "",
      ];

      const policyNotes = vis.policy_notes || [];
      if (policyNotes.length > 0) {
        out.push(`> **Release \`${result.release_version}\` Build Notes:**`);
        for (const note of policyNotes) out.push(`> - ${note}`);
        out.push("");
      }

      if (prof.warnings && prof.warnings.length > 0) {
        out.push("> **Price Profile Notes:**");
        for (const w of prof.warnings) out.push(`> - ${w}`);
        out.push("");
      }

      out.push(
        "## Cost Summary",
        "",
        `| BOM Section | Unique Parts | Total (${cur}) | Reference Total (USD) |`,
        "| :--- | ---: | ---: | ---: |",
        `| **Electronic BOM** | ${tot.electronic_count} | ${tot.electronic_formatted} | ${formatMoney(refCosts.electronic.USD, "$", 2)} |`,
        `| **Mechanical BOM** | ${tot.mechanical_count} | ${tot.mechanical_formatted} | ${formatMoney(refCosts.mechanical.USD, "$", 2)} |`,
        `| **Grand Total** | **${tot.total_unique_parts}** | **${tot.grand_total_formatted}** | **${formatMoney(refCosts.total.USD, "$", 2)}** |`,
        "",
        "## Electronic BOM",
        "",
        mdTable(result.electronic_bom, cur).trimEnd(),
        "",
        "## Mechanical BOM",
        "",
        mdTable(result.mechanical_bom, cur).trimEnd(),
        ""
      );

      return out.join("\n");
    }

    function renderBomCsv(lines, decimals) {
      const headers = [
        "part_id",
        "module",
        "category",
        "name",
        "spec",
        "qty",
        "currency",
        "unit_price",
        "total_price",
        "price_source",
        "sourcing",
        "notes",
      ];
      const rows = lines.map((x) => [
        x.part_id,
        x.module,
        x.category,
        x.name,
        x.spec,
        x.qty,
        x.currency,
        Number(x.unit_price).toFixed(decimals),
        Number(x.total_price).toFixed(decimals),
        x.is_overridden ? "user_upload" : "app_seed",
        x.sourcing,
        x.notes,
      ]);
      return serializeCsv(headers, rows);
    }

    const CONFIG_SCHEMATIC_MAP = {
      core: { filename: "01-core-hybrid-desktop.md", label: "Schematic 01 — Core Hybrid Desktop" },
      tabletop_am200: { filename: "02-tabletop-dual-am200.md", label: "Schematic 02 — Tabletop Dual AM-ARM200" },
      mobile_base: { filename: "03-mobile-base-and-scissor-lift.md", label: "Schematic 03 — Mobile Base ± Scissor Lift" },
      mobile_am200: { filename: "04-full-mobile-am200.md", label: "Schematic 04 — Full Mobile AM-ARM200 (19-DOF)" },
      mcu_core: { filename: "05-low-cost-mcu-core-3dp.md", label: "Schematic 05 — Low-Cost 100% 3DP MCU Core" },
    };

    const MODULE_SCHEMATIC_MAP = {
      head_mcu: CONFIG_SCHEMATIC_MAP.mcu_core,
      base_core_3dp_mcu: CONFIG_SCHEMATIC_MAP.mcu_core,
      psu_12v_mcu_8a: CONFIG_SCHEMATIC_MAP.mcu_core,
      mobility_diff_base: CONFIG_SCHEMATIC_MAP.mobile_base,
      mobility_lift_standoffs: CONFIG_SCHEMATIC_MAP.mobile_base,
      scissor_lift: CONFIG_SCHEMATIC_MAP.mobile_base,
      plinth_mobility: CONFIG_SCHEMATIC_MAP.mobile_am200,
      arm_am200_single: CONFIG_SCHEMATIC_MAP.tabletop_am200,
      arm_am200_dual: CONFIG_SCHEMATIC_MAP.tabletop_am200,
      tabletop_am200_rig: CONFIG_SCHEMATIC_MAP.tabletop_am200,
      arm_towers_mobile: CONFIG_SCHEMATIC_MAP.tabletop_am200,
      psu_12v_smps_350w: CONFIG_SCHEMATIC_MAP.tabletop_am200,
    };

    function getSchematicMeta(targetType, targetId) {
      if (targetType === "config" && CONFIG_SCHEMATIC_MAP[targetId]) {
        return CONFIG_SCHEMATIC_MAP[targetId];
      }
      if (targetType === "module" && MODULE_SCHEMATIC_MAP[targetId]) {
        return MODULE_SCHEMATIC_MAP[targetId];
      }
      if (targetType === "module") {
        return CONFIG_SCHEMATIC_MAP.core;
      }
      return { filename: "README.md", label: "Master Schematics Index & I2C Map" };
    }

    function getSchematicForResult(result) {
      const schematics = data.schematics || {};
      const meta = getSchematicMeta(result?.target_type, result?.target_id);
      const filename = schematics[meta.filename] ? meta.filename : "README.md";
      const content = schematics[filename] || "";
      return {
        filename,
        download_name: `cotbot-${releaseVersion}-schematic-${filename}`,
        label: meta.label,
        content,
        master_filename: "README.md",
        master_download_name: `cotbot-${releaseVersion}-schematics-index-and-i2c-map.md`,
        master_content: schematics["README.md"] || "",
      };
    }

    function buildBomZip(result) {
      if (!global.CotBotZip) {
        throw new Error("CotBotZip library is not loaded.");
      }
      const decimals = result.price_profile.decimals;
      const mdText = renderMarkdown(result);
      const elecCsv = renderBomCsv(result.electronic_bom, decimals);
      const mechCsv = renderBomCsv(result.mechanical_bom, decimals);
      const summaryJson = JSON.stringify(result, null, 2) + "\n";

      const slugParts = ["cotbot", result.release_version, result.target_id];
      for (const [k, v] of Object.entries(result.options || {})) {
        slugParts.push(`${k}-${String(v).toLowerCase()}`);
      }
      slugParts.push(result.price_profile.profile_id);
      const zipName = slugParts.join("_").replaceAll(" ", "_") + ".zip";

      const files = [
        { name: "bom_report.md", data: mdText },
        { name: "electronics_bom.csv", data: elecCsv },
        { name: "mechanical_bom.csv", data: mechCsv },
        { name: "config_summary.json", data: summaryJson },
      ];
      const sch = getSchematicForResult(result);
      if (sch && sch.content) {
        files.push({ name: `schematic_${sch.filename}`, data: sch.content });
      }
      if (sch && sch.master_content && sch.filename !== "README.md") {
        files.push({ name: "schematic_00-index-and-i2c-map.md", data: sch.master_content });
      }

      const bytes = global.CotBotZip.createZipUint8Array(files);
      const blob = new Blob([bytes], { type: "application/zip" });
      return { filename: zipName, bytes, blob };
    }

    function buildSeedRows(profileId) {
      const prof = getSeedProfile(profileId);
      return data.parts.map((p) => {
        const entry = prof.prices.get(p.part_id);
        const unitPrice = entry ? entry.unit_price : p.unit_usd;
        const priceVal = prof.decimals === 0 ? Math.round(unitPrice) : roundVal(unitPrice, prof.decimals);
        return {
          part_id: p.part_id,
          name: p.name,
          module: p.module,
          category: p.category,
          currency: prof.currency,
          unit_price: priceVal,
          sourcing: (entry && entry.sourcing) ? entry.sourcing : p.sourcing,
          notes: p.notes,
        };
      });
    }

    function exportSeedCsv(profileId) {
      const rows = buildSeedRows(profileId);
      const headers = ["part_id", "name", "module", "category", "currency", "unit_price", "sourcing", "notes"];
      return serializeCsv(
        headers,
        rows.map((r) => headers.map((h) => r[h]))
      );
    }

    function exportSeedJson(profileId, customMeta = null) {
      const prof = getSeedProfile(profileId);
      const rows = buildSeedRows(profileId);
      const payload = {
        profile_id: customMeta ? customMeta.id : prof.profile_id,
        profile_name: customMeta ? customMeta.name : prof.profile_name,
        region: prof.region,
        currency: prof.currency,
        symbol: prof.symbol,
        decimals: prof.decimals,
        description: customMeta ? customMeta.description : prof.description,
        part_count: rows.length,
        prices: rows,
      };
      return JSON.stringify(payload, null, 2) + "\n";
    }

    function exportUserTemplateCsv() {
      return exportSeedCsv("us_usd");
    }

    function exportUserTemplateJson() {
      return exportSeedJson("us_usd", {
        id: "user_custom",
        name: "My Custom CotBot Price Profile (Editable Template)",
        description: "Edit any unit_price, currency, or sourcing rows and upload into the CotBot Configurator.",
      });
    }

    function exportPartialExampleCsv() {
      return data.partial_example_csv || "";
    }

    return {
      release_version: releaseVersion,
      part_count: data.parts.length,
      configs: data.configs,
      modules: data.modules,
      seed_profiles: seedIndex,
      configure,
      configureModule,
      getSeedProfile,
      parseUserProfile,
      resolveBom,
      renderMarkdown,
      renderBomCsv,
      getSchematicForResult,
      buildBomZip,
      exportSeedCsv,
      exportSeedJson,
      exportUserTemplateCsv,
      exportUserTemplateJson,
      exportPartialExampleCsv,
    };
  }

  global.CotBotEngine = {
    ConfigError,
    PriceProfileError,
    CURRENCY_SYMBOLS,
    formatMoney,
    parseCsvRows,
    createStore,
  };
})(window);
