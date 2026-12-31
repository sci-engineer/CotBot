// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/* CotBot™ v02.00 Robot Configurator — Pure Static HTML/JS Client & Live SVG Blueprint Engine */

const state = {
  store: null,
  mode: "config",          // "config" | "module"
  priceMode: "app",        // "app" | "upload"
  bomTab: "electronic",    // "electronic" | "mechanical"
  viewMode: "split",       // "split" | "blueprint" | "render"
  uploadedProfile: null,   // { filename: string, text: string } | null
  lastResult: null,
};

const el = (id) => document.getElementById(id);

function init() {
  try {
    if (!window.COTBOT_DATA || !window.CotBotEngine) {
      throw new Error("Catalog bundle (catalog_data.js) or engine (engine.js) failed to load.");
    }
    state.store = window.CotBotEngine.createStore(window.COTBOT_DATA);

    const uploadHint = el("uploadPartCountHint");
    if (uploadHint && state.store.part_count) {
      uploadHint.innerHTML =
        `Override all <strong>${state.store.part_count}</strong> ${state.store.release_version} parts or just a handful of <code>part_id</code> rows — omitted parts fall back to the regional profile above.`;
    }

    populateSelectors();
    bindEvents();
    syncOptionVisibility(true);
    updateModuleDesc();
    updateSeedDownloadLinks();
    refreshConfiguration();
  } catch (err) {
    showError(`Failed to initialize CotBot Configurator: ${err && err.message ? err.message : err}`);
  }
}

function populateSelectors() {
  const cfgSel = el("configSelect");
  cfgSel.innerHTML = "";
  for (const c of state.store.configs) {
    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = c.name;
    cfgSel.appendChild(opt);
  }
  const hasTabletop = state.store.configs.some((c) => c.id === "tabletop_am200");
  cfgSel.value = hasTabletop ? "tabletop_am200" : (state.store.configs[0]?.id || "");

  const modSel = el("moduleSelect");
  modSel.innerHTML = "";
  const groups = {};
  for (const m of state.store.modules) {
    const g = m.category_group || "other";
    (groups[g] = groups[g] || []).push(m);
  }
  const groupLabels = {
    head: "Robot Heads (Flagship ard-mod & Low-Cost mcu-mod)",
    base: "Core Hybrid Base, 100% 3DP MCU Base & Adapter Plinths",
    plinth: "Modular Hybrid Plinths",
    power: "External 12 V SMPS & Desktop DC Power Supplies",
    arms: "AM-ARM200 Manipulators (6+1 DOF)",
    tabletop: "Single-Plate Tabletop Calibration Rigs",
    mobility: "Diff-Drive Mobility Base, Scissor Lift & Arm Towers",
  };
  for (const [gk, items] of Object.entries(groups)) {
    const og = document.createElement("optgroup");
    og.label = groupLabels[gk] || gk;
    for (const m of items) {
      const opt = document.createElement("option");
      opt.value = m.id;
      opt.textContent = m.name;
      og.appendChild(opt);
    }
    modSel.appendChild(og);
  }

  const seedSel = el("seedProfileSelect");
  seedSel.innerHTML = "";
  for (const p of state.store.seed_profiles) {
    const opt = document.createElement("option");
    opt.value = p.id;
    opt.textContent = `${p.name} — ${p.symbol}`;
    seedSel.appendChild(opt);
  }
  const hasUsd = state.store.seed_profiles.some((p) => p.id === "us_usd");
  seedSel.value = hasUsd ? "us_usd" : (state.store.seed_profiles[0]?.id || "");
}

function triggerBlobDownload(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function triggerTextDownload(text, filename, mimeType) {
  triggerBlobDownload(new Blob([text], { type: mimeType }), filename);
}

function readFileAsText(file) {
  if (typeof file.text === "function") {
    return file.text();
  }
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(new Error("Could not read selected file."));
    reader.readAsText(file, "utf-8");
  });
}

function bindEvents() {
  // Mode tabs
  for (const btn of [el("tabModeConfig"), el("tabModeModule")]) {
    if (!btn) continue;
    btn.addEventListener("click", () => {
      state.mode = btn.dataset.mode;
      el("tabModeConfig")?.classList.toggle("active", state.mode === "config");
      el("tabModeModule")?.classList.toggle("active", state.mode === "module");
      el("panelModeConfig")?.classList.toggle("hidden", state.mode !== "config");
      el("panelModeModule")?.classList.toggle("hidden", state.mode !== "module");
      updateModuleDesc();
      refreshConfiguration();
    });
  }

  // Price source tabs
  for (const btn of [el("tabPriceApp"), el("tabPriceUpload")]) {
    if (!btn) continue;
    btn.addEventListener("click", () => {
      state.priceMode = btn.dataset.priceMode;
      el("tabPriceApp")?.classList.toggle("active", state.priceMode === "app");
      el("tabPriceUpload")?.classList.toggle("active", state.priceMode === "upload");
      el("uploadPricePanel")?.classList.toggle("hidden", state.priceMode !== "upload");
      const lbl = el("seedProfileLabel");
      if (lbl) {
        lbl.textContent =
          state.priceMode === "upload"
            ? "Fallback Regional Profile (for un-overridden parts)"
            : "Regional Seed Price Profile";
      }
      refreshConfiguration();
    });
  }

  // View tabs
  for (const btn of [el("tabViewSplit"), el("tabViewBlueprint"), el("tabViewRender")]) {
    if (!btn) continue;
    btn.addEventListener("click", () => {
      state.viewMode = btn.dataset.view;
      el("tabViewSplit")?.classList.toggle("active", state.viewMode === "split");
      el("tabViewBlueprint")?.classList.toggle("active", state.viewMode === "blueprint");
      el("tabViewRender")?.classList.toggle("active", state.viewMode === "render");
      const grid = el("visualGrid");
      if (grid) {
        grid.classList.remove("view-split", "view-blueprint", "view-render");
        grid.classList.add(`view-${state.viewMode}`);
      }
    });
  }

  // BOM tabs
  for (const btn of [el("tabBomElec"), el("tabBomMech")]) {
    if (!btn) continue;
    btn.addEventListener("click", () => {
      state.bomTab = btn.dataset.bom;
      el("tabBomElec")?.classList.toggle("active", state.bomTab === "electronic");
      el("tabBomMech")?.classList.toggle("active", state.bomTab === "mechanical");
      renderBomTable();
    });
  }

  el("configSelect")?.addEventListener("change", () => {
    syncOptionVisibility(true);
    refreshConfiguration();
  });

  el("moduleSelect")?.addEventListener("change", () => {
    updateModuleDesc();
    refreshConfiguration();
  });

  for (const id of ["headSelect", "armModeSelect", "sbcFullSelect", "sbcAudioSelect", "batteryPackSelect", "psu12vSelect", "scissorLiftSelect"]) {
    el(id)?.addEventListener("change", () => refreshConfiguration());
  }

  const qtyInput = el("moduleQty");
  if (qtyInput) {
    const onQtyChange = () => {
      const raw = parseInt(qtyInput.value, 10);
      if (Number.isNaN(raw) || raw < 1) return;
      if (raw > 20) qtyInput.value = "20";
      refreshConfiguration();
    };
    qtyInput.addEventListener("change", () => {
      const raw = parseInt(qtyInput.value, 10);
      qtyInput.value = String(Math.min(20, Math.max(1, Number.isNaN(raw) ? 1 : raw)));
      refreshConfiguration();
    });
    qtyInput.addEventListener("input", onQtyChange);
  }

  el("seedProfileSelect")?.addEventListener("change", () => {
    updateSeedDownloadLinks();
    refreshConfiguration();
  });

  // Client-side seed & template downloads (works seamlessly over both file:// and HTTP)
  el("linkDownloadSeedCsv")?.addEventListener("click", (e) => {
    e.preventDefault();
    const pid = el("seedProfileSelect")?.value || "us_usd";
    triggerTextDownload(
      state.store.exportSeedCsv(pid),
      `cotbot-v02-price-profile-${pid}.csv`,
      "text/csv; charset=utf-8"
    );
  });

  el("linkDownloadSeedJson")?.addEventListener("click", (e) => {
    e.preventDefault();
    const pid = el("seedProfileSelect")?.value || "us_usd";
    triggerTextDownload(
      state.store.exportSeedJson(pid),
      `cotbot-v02-price-profile-${pid}.json`,
      "application/json; charset=utf-8"
    );
  });

  el("linkTemplateFullCsv")?.addEventListener("click", (e) => {
    e.preventDefault();
    triggerTextDownload(
      state.store.exportUserTemplateCsv(),
      "user-price-profile.csv",
      "text/csv; charset=utf-8"
    );
  });

  el("linkTemplateFullJson")?.addEventListener("click", (e) => {
    e.preventDefault();
    triggerTextDownload(
      state.store.exportUserTemplateJson(),
      "user-price-profile.json",
      "application/json; charset=utf-8"
    );
  });

  el("linkTemplatePartialCsv")?.addEventListener("click", (e) => {
    e.preventDefault();
    triggerTextDownload(
      state.store.exportPartialExampleCsv(),
      "user-price-profile-partial-example.csv",
      "text/csv; charset=utf-8"
    );
  });

  // Client-side user-price-profile upload reader
  el("userPriceFile")?.addEventListener("change", async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) {
      state.uploadedProfile = null;
      refreshConfiguration();
      return;
    }
    try {
      const text = await readFileAsText(file);
      state.uploadedProfile = { filename: file.name, text };
      refreshConfiguration();
    } catch (err) {
      state.uploadedProfile = null;
      showError(`Failed to read uploaded file: ${err && err.message ? err.message : err}`);
      setZipButtonsDisabled(true);
    }
  });

  el("bomSearch")?.addEventListener("input", () => renderBomTable());

  el("btnDownloadZip")?.addEventListener("click", downloadBomZip);
  el("btnDownloadZipTop")?.addEventListener("click", downloadBomZip);
  el("btnDownloadSchematic")?.addEventListener("click", downloadSchematicMd);
  el("btnDownloadSchematicTop")?.addEventListener("click", downloadSchematicMd);
  el("linkDownloadMasterSchematic")?.addEventListener("click", (e) => {
    e.preventDefault();
    downloadMasterSchematicMd();
  });

  const img = el("cadRenderImg");
  if (img) {
    img.addEventListener("error", () => {
      const cap = el("renderCaption");
      if (cap) cap.textContent = "Preview image failed to load — verify static/renders/ files are present alongside index.html.";
    });
  }
}

function getSelectedConfigSpec() {
  const cid = el("configSelect")?.value;
  return state.store?.configs?.find((c) => c.id === cid) || null;
}

function updateModuleDesc() {
  const mid = el("moduleSelect")?.value;
  const spec = state.store?.modules?.find((m) => m.id === mid);
  const desc = el("moduleDesc");
  if (desc) desc.textContent = spec ? spec.description : "";
}

function syncOptionVisibility(resetDefaults = false) {
  const spec = getSelectedConfigSpec();
  if (!spec) return;
  const cfgDesc = el("configDesc");
  if (cfgDesc) cfgDesc.textContent = spec.description || "";

  // Head selector
  const allowedHeads = spec.allowed_heads || [];
  const headGroup = el("optHeadGroup");
  const headSel = el("headSelect");
  const headNote = el("headLockNote");
  if (headGroup && headSel) {
    if (allowedHeads.length > 0) {
      headGroup.classList.remove("hidden");
      const prev = headSel.value;
      headSel.innerHTML = "";
      const labels = {
        ard: 'ard-mod — Arduino UNO Q + Media Carrier + 5" LCD + 72 mm Stereo + CAN-FD',
        mcu: 'mcu-mod — Low-Cost ESP32-P4-NANO + 4.3" LCD + OV5647 (100% 3DP Base)',
      };
      for (const h of allowedHeads) {
        const opt = document.createElement("option");
        opt.value = h;
        opt.textContent = labels[h] || h;
        headSel.appendChild(opt);
      }
      headSel.value = !resetDefaults && allowedHeads.includes(prev) ? prev : (spec.default_head || allowedHeads[0]);
      if (allowedHeads.length === 1) {
        headSel.disabled = true;
        if (headNote) {
          headNote.textContent = allowedHeads[0] === "mcu"
            ? 'Low-cost Core-only option uses the ESP32-P4 4.3" head on the 100% 3D-printed monolithic base (zero laser cutting).'
            : 'Hybrid CotBot™ builds standardize on the Arduino UNO Q 5" Stereo Head (ard-mod).';
          headNote.classList.remove("hidden");
        }
      } else {
        headSel.disabled = false;
        headNote?.classList.add("hidden");
      }
    } else {
      headGroup.classList.add("hidden");
    }
  }

  // AM-ARM200 arm mode selector (dual / single / none)
  const armModes = spec.allowed_arm_modes || [];
  const armGroup = el("optArmModeGroup");
  const armSel = el("armModeSelect");
  if (armGroup && armSel) {
    if (armModes.length > 0) {
      armGroup.classList.remove("hidden");
      const prev = armSel.value;
      armSel.innerHTML = "";
      const armLabels = {
        dual: "Dual AM-ARM200 — Left + Right Pair (14 Servos · 6× STS3095 + 8× STS3215)",
        single: "Single AM-ARM200 — 1× Arm (7 Servos · 3× STS3095 + 4× STS3215)",
        none: "No Arms — Torso & Rig Ready (Add AM-ARM200 Arms Anytime)",
      };
      for (const m of armModes) {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = armLabels[m] || m;
        armSel.appendChild(opt);
      }
      armSel.value = !resetDefaults && armModes.includes(prev) ? prev : (spec.default_arm_mode || armModes[0]);
    } else {
      armGroup.classList.add("hidden");
    }
  }

  // Optional SBC Plinth Full Cooling & Pmod Kit vs Minimal
  const sbcFullGroup = el("optSbcFullGroup");
  const sbcFullSel = el("sbcFullSelect");
  if (sbcFullGroup && sbcFullSel) {
    if (spec.optional_sbc_full) {
      sbcFullGroup.classList.remove("hidden");
      const prev = sbcFullSel.value;
      sbcFullSel.innerHTML = "";
      const opts = [
        ["false", "Minimal — Speakers/Amp + Buck-Boost DC-DC Only (No SBC Fan/Pmods)"],
        ["true", "Full Edge-AI Ready — Adds Rear 4010 PWM Fan + Dual 12-Pin Pmods (Excl. User SBC)"],
      ];
      for (const [val, label] of opts) {
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = label;
        sbcFullSel.appendChild(opt);
      }
      const defVal = spec.default_sbc_full ? "true" : "false";
      sbcFullSel.value = !resetDefaults && (prev === "true" || prev === "false") ? prev : defVal;
    } else {
      sbcFullGroup.classList.add("hidden");
    }
  }

  // Optional SBC Plinth HRI Stereo Audio Kit selector
  const audioGroup = el("optSbcAudioGroup");
  const audioSel = el("sbcAudioSelect");
  if (audioGroup && audioSel) {
    if (spec.optional_sbc_audio) {
      audioGroup.classList.remove("hidden");
      const prev = audioSel.value;
      audioSel.innerHTML = "";
      const audioOpts = [
        ["true", "HRI Stereo Audio Kit — 2× 52 mm 10 W + 12 V TPA3110 Amp (Zero USB DAC)"],
        ["false", "Omitted — Pre-Cut Front Speaker Grilles & Center Air Duct Ready"],
      ];
      for (const [val, label] of audioOpts) {
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = label;
        audioSel.appendChild(opt);
      }
      const defVal = spec.default_sbc_audio ? "true" : "false";
      audioSel.value = !resetDefaults && (prev === "true" || prev === "false") ? prev : defVal;
    } else {
      audioGroup.classList.add("hidden");
    }
  }

  // Optional 4S LiFePO4 Battery Pack + LVC/V-I Circuits vs Tethered Rockers & Protection Only
  const batGroup = el("optBatteryPackGroup");
  const batSel = el("batteryPackSelect");
  if (batGroup && batSel) {
    if (spec.optional_battery_pack) {
      batGroup.classList.remove("hidden");
      const prev = batSel.value;
      const batQty = spec.battery_pack_qty || 1;
      batSel.innerHTML = "";
      const batOpts = [
        ["false", `Tethered — Rockers & Protection Only (${batQty === 2 ? "2× Shells · " : ""}12 V SMPS via Rear XT60, No Batteries)`],
        ["true", `Cordless — ${batQty}× 4S 18–24 Ah LiFePO4 Pack + LVC/MOSFET Pilot + INA226 V/I`],
      ];
      for (const [val, label] of batOpts) {
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = label;
        batSel.appendChild(opt);
      }
      const defVal = spec.default_battery_pack ? "true" : "false";
      batSel.value = !resetDefaults && (prev === "true" || prev === "false") ? prev : defVal;
    } else {
      batGroup.classList.add("hidden");
    }
  }

  // Optional 12 V AC-DC Power Supply
  const psuGroup = el("optPsu12vGroup");
  const psuSel = el("psu12vSelect");
  const psuHint = el("psu12vHint");
  if (psuGroup && psuSel) {
    if (spec.optional_psu_12v) {
      psuGroup.classList.remove("hidden");
      const prev = psuSel.value;
      const pmod = spec.psu_12v_module || "psu_12v_smps_150w";
      const psuLabels = {
        psu_12v_smps_350w: "Include Mean Well LRS-350-12 — 12 V 29 A (350 W) SMPS + Dual XT60",
        psu_12v_smps_150w: "Include Mean Well LRS-150-12 — 12 V 12.5 A (150 W) SMPS + XT60",
        psu_12v_mcu_8a: "Include 12 V 8 A (96 W) Desktop Barrel Adapter (5.5×2.1 mm)",
      };
      const psuHints = {
        psu_12v_smps_350w: "Feeds batt #1/#2 rear XT60E-M inlets cleanly for tethered dual AM-ARM200 (LRS-200-12 17 A suffices for single arm; omit if cordless).",
        psu_12v_smps_150w: "Feeds batt rear XT60E-M for tethered Desktop Core operation without a 4S battery pack (omit if cordless or using a bench PSU).",
        psu_12v_mcu_8a: "UL/CE-listed 12 V 6–8 A (e.g., Mean Well GST90A12 6.67 A or 12 V 8 A brick) plugging directly into base_shell rear DC-099 jack J1.",
      };
      psuSel.innerHTML = "";
      for (const [val, label] of [
        ["true", psuLabels[pmod] || "Include 12 V Power Supply"],
        ["false", "Omit — Cordless Battery Mode or User-Supplied 12 V PSU"],
      ]) {
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = label;
        psuSel.appendChild(opt);
      }
      if (psuHint) psuHint.textContent = psuHints[pmod] || "";
      const defVal = spec.default_psu_12v ? "true" : "false";
      psuSel.value = !resetDefaults && (prev === "true" || prev === "false") ? prev : defVal;
    } else {
      psuGroup.classList.add("hidden");
    }
  }

  // Optional Motorized Double-X Scissor Lift (standalone mobile_base)
  const liftGroup = el("optScissorLiftGroup");
  const liftSel = el("scissorLiftSelect");
  if (liftGroup && liftSel) {
    if (spec.optional_scissor_lift) {
      liftGroup.classList.remove("hidden");
      const prev = liftSel.value;
      liftSel.innerHTML = "";
      for (const [val, label] of [
        ["false", "Mobile Base Only — 2-Deck up to Sensor Plate (230 mm Tall · 180 mm Bay)"],
        ["true", "Mobile Base + 6× 60 mm Standoffs + Scissor Lift w/ Baseplate (536–891 mm)"],
      ]) {
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = label;
        liftSel.appendChild(opt);
      }
      const defVal = spec.default_scissor_lift ? "true" : "false";
      liftSel.value = !resetDefaults && (prev === "true" || prev === "false") ? prev : defVal;
    } else {
      liftGroup.classList.add("hidden");
    }
  }
}

function updateSeedDownloadLinks() {
  const pid = el("seedProfileSelect")?.value || "us_usd";
  const prof = state.store?.seed_profiles?.find((p) => p.id === pid);
  const desc = el("seedProfileDesc");
  if (desc) desc.textContent = prof ? prof.description : "";
  const csvLink = el("linkDownloadSeedCsv");
  const jsonLink = el("linkDownloadSeedJson");
  if (csvLink) {
    csvLink.href = `seed_profiles/${pid}.csv`;
    csvLink.download = `cotbot-v02-price-profile-${pid}.csv`;
  }
  if (jsonLink) {
    jsonLink.href = `seed_profiles/${pid}.json`;
    jsonLink.download = `cotbot-v02-price-profile-${pid}.json`;
  }
}

function hasUploadedPriceFile() {
  return Boolean(state.uploadedProfile && state.uploadedProfile.text !== undefined);
}

function buildConfigParams(overridePriceMode = null) {
  const effectivePriceMode = overridePriceMode || state.priceMode;
  const params = {
    mode: state.mode,
    price_mode: effectivePriceMode,
    price_profile: el("seedProfileSelect").value,
  };

  if (state.mode === "module") {
    params.module_id = el("moduleSelect").value;
    const qtyRaw = parseInt(el("moduleQty")?.value || "1", 10);
    params.qty = Math.min(20, Math.max(1, Number.isNaN(qtyRaw) ? 1 : qtyRaw));
  } else {
    const spec = getSelectedConfigSpec();
    if (spec) {
      params.config_id = spec.id;
      if ((spec.allowed_heads || []).length > 0 && el("headSelect")) {
        params.head = el("headSelect").value;
      }
      if ((spec.allowed_arm_modes || []).length > 0 && el("armModeSelect")) {
        params.arms = el("armModeSelect").value;
      }
      if (spec.optional_sbc_full && el("sbcFullSelect")) {
        params.sbc_full = el("sbcFullSelect").value;
      }
      if (spec.optional_sbc_audio && el("sbcAudioSelect")) {
        params.sbc_audio = el("sbcAudioSelect").value;
      }
      if (spec.optional_battery_pack && el("batteryPackSelect")) {
        params.battery_pack = el("batteryPackSelect").value;
      }
      if (spec.optional_psu_12v && el("psu12vSelect")) {
        params.psu_12v = el("psu12vSelect").value;
      }
      if (spec.optional_scissor_lift && el("scissorLiftSelect")) {
        params.scissor_lift = el("scissorLiftSelect").value;
      }
    }
  }

  if (effectivePriceMode === "upload" && hasUploadedPriceFile()) {
    params.user_price_content = state.uploadedProfile.text;
    params.user_price_filename = state.uploadedProfile.filename;
  }
  return params;
}

function showError(msg) {
  const b = el("errorBanner");
  if (!b) return;
  if (!msg) {
    b.classList.add("hidden");
    b.textContent = "";
    return;
  }
  b.textContent = msg;
  b.classList.remove("hidden");
}

function showWarnings(warnings) {
  const b = el("warningBanner");
  if (!b) return;
  if (!warnings || warnings.length === 0) {
    b.classList.add("hidden");
    b.textContent = "";
    return;
  }
  b.textContent = "Price Profile Notice: " + warnings.join(" • ");
  b.classList.remove("hidden");
}

function setZipButtonsDisabled(disabled) {
  const b1 = el("btnDownloadZip");
  const b2 = el("btnDownloadZipTop");
  if (b1) b1.disabled = disabled;
  if (b2) b2.disabled = disabled;
}

function refreshConfiguration() {
  showError("");
  showWarnings([]);

  const awaitingUpload = state.priceMode === "upload" && !hasUploadedPriceFile();
  const st = el("uploadStatus");
  if (awaitingUpload) {
    if (st) {
      st.textContent =
        "No custom file selected yet — live preview uses the fallback regional profile above. Choose a .csv or .json file to apply custom prices.";
      st.classList.add("upload-pending");
      st.classList.remove("hidden");
    }
  } else if (state.priceMode === "app" && st) {
    st.classList.add("hidden");
    st.classList.remove("upload-pending");
  }

  try {
    const params = buildConfigParams(awaitingUpload ? "app" : state.priceMode);
    const result = state.store.resolveBom(params);
    setZipButtonsDisabled(awaitingUpload);
    state.lastResult = result;
    renderResult(result, awaitingUpload);
  } catch (err) {
    showError(err && err.message ? err.message : "Configuration validation failed.");
    setZipButtonsDisabled(true);
  }
}

function renderResult(res, awaitingUpload = false) {
  el("buildTitle").textContent = res.title;
  el("buildDescription").textContent = res.description;

  const prof = res.price_profile;
  const v = res.visual;
  showWarnings(prof.warnings || []);

  // Active option badges
  const badgesBox = el("activeConfigBadges");
  const badges = v.active_badges || [];
  if (badgesBox) {
    if (badges.length > 0) {
      badgesBox.innerHTML = badges.map((b) => `<span class="active-badge">${escapeHtml(b)}</span>`).join("");
      badgesBox.classList.remove("hidden");
    } else {
      badgesBox.innerHTML = "";
      badgesBox.classList.add("hidden");
    }
  }

  // Walkthrough & schematic download labels
  const wt = el("walkthroughBadge");
  const sch = state.store.getSchematicForResult(res);
  if (wt) {
    if (v.walkthrough) {
      wt.textContent = `📖 ${v.walkthrough} · ⚡ ${sch.filename}`;
      wt.classList.remove("hidden");
    } else if (sch && sch.filename) {
      wt.textContent = `⚡ Electrical Schematic: ${sch.label} (${sch.filename})`;
      wt.classList.remove("hidden");
    } else {
      wt.classList.add("hidden");
    }
  }
  const zipSchName = el("zipSchematicName");
  if (zipSchName && sch && sch.filename) {
    zipSchName.textContent = `schematic_${sch.filename}`;
  }
  const hasSch = Boolean(sch && sch.content);
  for (const btnId of ["btnDownloadSchematic", "btnDownloadSchematicTop"]) {
    const b = el(btnId);
    if (!b) continue;
    b.disabled = !hasSch;
    b.title = hasSch
      ? `Download ${sch.label} (${sch.filename})`
      : "Schematic Markdown unavailable in catalog bundle";
  }
  const cardSchBtn = el("btnDownloadSchematic");
  if (cardSchBtn && hasSch) {
    cardSchBtn.textContent = `⚡ Download Schematic (${sch.filename})`;
  }

  if (prof.source === "user_upload" && !awaitingUpload) {
    const st = el("uploadStatus");
    if (st) {
      st.textContent = `Active: ${prof.profile_name} (${prof.override_count} part overrides · ${prof.currency})`;
      st.classList.remove("upload-pending");
      st.classList.remove("hidden");
    }
  }

  // KPI cards
  const t = res.totals;
  el("kpiElecTotal").textContent = t.electronic_formatted;
  el("kpiElecCount").textContent = `${t.electronic_count} unique parts`;
  el("kpiMechTotal").textContent = t.mechanical_formatted;
  el("kpiMechCount").textContent = `${t.mechanical_count} unique parts`;
  el("kpiGrandTotal").textContent = t.grand_total_formatted;
  const refUsd = t.reference_catalog_costs.total.USD;
  el("kpiGrandSub").textContent =
    prof.currency === "USD" && prof.source === "app_seed"
      ? `${t.total_unique_parts} total unique parts`
      : `${t.total_unique_parts} unique parts · Catalog ref: $${Number(refUsd).toFixed(2)} USD`;

  // Release v02.00 6-pill spec strip
  el("specHeight").textContent = v.height_label || (v.height_mm ? `~${v.height_mm} mm` : "Sub-Assembly");
  el("specFootprint").textContent = v.footprint;
  el("specPetg").textContent = v.petg_summary || "—";
  el("specLaser").textContent = v.laser_summary || "—";
  el("specDof").textContent = v.dof_summary || "—";
  el("specPriceSource").textContent = awaitingUpload
    ? `${prof.profile_name} (Fallback)`
    : prof.source === "user_upload"
      ? `Custom (${prof.currency})`
      : `${prof.profile_name}`;

  // Policy notes
  const pbox = el("policyNotesBox");
  const notes = v.policy_notes || [];
  if (pbox) {
    if (notes.length > 0) {
      pbox.innerHTML = `<ul>${notes.map((n) => `<li>${escapeHtml(n)}</li>`).join("")}</ul>`;
      pbox.classList.remove("hidden");
    } else {
      pbox.classList.add("hidden");
    }
  }

  // Studio CAD render
  const img = el("cadRenderImg");
  if (img) {
    img.src = v.render_url;
    img.alt = `${res.title} — ${v.render_file}`;
  }
  const cap = el("renderCaption");
  if (cap) {
    cap.textContent = v.render_caption || `Release v02.00 Studio Render (${v.render_file})`;
  }

  // Live Interactive SVG Blueprint
  el("svgStage").innerHTML = renderSvgBlueprint(res);

  // BOM badges & table
  el("badgeElecCount").textContent = res.electronic_bom.length;
  el("badgeMechCount").textContent = res.mechanical_bom.length;
  renderBomTable();
}

function renderBomTable() {
  const body = el("bomTableBody");
  if (!body) return;
  if (!state.lastResult) {
    body.innerHTML = "";
    return;
  }
  const rows = state.bomTab === "electronic"
    ? state.lastResult.electronic_bom
    : state.lastResult.mechanical_bom;

  const q = (el("bomSearch")?.value || "").trim().toLowerCase();
  const filtered = q
    ? rows.filter((r) =>
        `${r.part_id} ${r.module} ${r.name} ${r.spec} ${r.sourcing}`.toLowerCase().includes(q)
      )
    : rows;

  if (filtered.length === 0) {
    body.innerHTML = `<tr><td colspan="7" style="text-align:center;color:#94a3b8;padding:1.2rem;">No matching parts in this section.</td></tr>`;
    return;
  }

  body.innerHTML = filtered
    .map(
      (r) => `
      <tr>
        <td><code>${escapeHtml(r.part_id)}</code></td>
        <td><code>${escapeHtml(r.module)}</code></td>
        <td>
          <strong>${escapeHtml(r.name)}</strong>
          ${r.is_overridden ? `<span class="badge-custom">Custom</span>` : ""}
          <span class="spec-sub">${escapeHtml(r.spec)}</span>
        </td>
        <td class="num">${r.qty}</td>
        <td class="num">${escapeHtml(r.unit_formatted)}</td>
        <td class="num"><strong>${escapeHtml(r.total_formatted)}</strong></td>
        <td>${escapeHtml(r.sourcing)}</td>
      </tr>`
    )
    .join("");
}

function escapeHtml(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function downloadSchematicMd() {
  showError("");
  try {
    const result = state.lastResult || state.store.resolveBom(buildConfigParams("app"));
    const sch = state.store.getSchematicForResult(result);
    if (!sch || !sch.content) {
      showError("No Markdown schematic was bundled for the selected configuration.");
      return;
    }
    triggerTextDownload(sch.content, sch.download_name, "text/markdown; charset=utf-8");
  } catch (err) {
    showError(`Schematic download failed: ${err && err.message ? err.message : err}`);
  }
}

function downloadMasterSchematicMd() {
  showError("");
  try {
    const result = state.lastResult || state.store.resolveBom(buildConfigParams("app"));
    const sch = state.store.getSchematicForResult(result);
    if (!sch || !sch.master_content) {
      showError("Master schematics index Markdown is unavailable in the catalog bundle.");
      return;
    }
    triggerTextDownload(sch.master_content, sch.master_download_name, "text/markdown; charset=utf-8");
  } catch (err) {
    showError(`Master schematic download failed: ${err && err.message ? err.message : err}`);
  }
}

function downloadBomZip() {
  showError("");
  if (state.priceMode === "upload" && !hasUploadedPriceFile()) {
    showError("Please choose a .csv or .json user-price-profile file (or switch to App Regional Prices) before downloading the ZIP.");
    return;
  }

  try {
    const params = buildConfigParams();
    const result = state.store.resolveBom(params);
    const { filename, blob } = state.store.buildBomZip(result);
    triggerBlobDownload(blob, filename);
  } catch (err) {
    showError(`ZIP download failed: ${err && err.message ? err.message : err}`);
  }
}

/* ============================================================================
   LIVE INTERACTIVE v02.00 SVG BLUEPRINT ENGINE
   ============================================================================ */

function svgShell(inner, footerText, qtyBadge = 1) {
  const badge = qtyBadge > 1
    ? `<g transform="translate(384,12)">
         <rect x="0" y="0" width="62" height="20" rx="10" fill="#0284c7" stroke="#7dd3fc" stroke-width="1"/>
         <text x="31" y="13.5" fill="#ffffff" font-size="9" text-anchor="middle" font-weight="800">QTY ×${qtyBadge}</text>
       </g>`
    : "";
  return `
  <svg viewBox="0 0 460 350" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <pattern id="gridV02" width="20" height="20" patternUnits="userSpaceOnUse">
        <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.8"/>
      </pattern>
    </defs>
    <rect width="460" height="350" fill="url(#gridV02)" rx="8"/>
    <line x1="22" y1="318" x2="438" y2="318" stroke="#475569" stroke-width="1.5" stroke-dasharray="5 4"/>
    ${inner}
    ${badge}
    <text x="230" y="338" fill="#94a3b8" font-size="7.8" text-anchor="middle">${escapeHtml(footerText)}</text>
  </svg>`;
}

function renderSvgBlueprint(res) {
  const v = res.visual;
  if (v.has_mobility_base && v.has_scissor_lift && v.has_base) {
    return renderFullMobileSvg(v);
  }
  if (v.has_mobility_base && v.has_scissor_lift && !v.has_base) {
    return renderMobileBaseWithLiftSvg(v);
  }
  if (v.has_mobility_base && !v.has_base) {
    return renderStandaloneMobilityBaseSvg(v);
  }
  if (v.has_scissor_lift && !v.has_base) {
    return renderStandaloneScissorLiftSvg(v);
  }
  return renderDesktopOrTabletopSvg(v);
}

function renderMobileBaseWithLiftSvg(v) {
  const cx = 206;
  const floorY = 314;
  const p = [];

  // 1. 3-Deck Diff-Drive Mobility Base (bottom portion)
  p.push(`<circle cx="${cx - 122}" cy="${floorY - 26}" r="26" fill="#f59e0b" stroke="#334155" stroke-width="7"/>`);
  p.push(`<circle cx="${cx + 122}" cy="${floorY - 26}" r="26" fill="#f59e0b" stroke="#334155" stroke-width="7"/>`);
  p.push(`<circle cx="${cx - 88}" cy="${floorY - 12}" r="12" fill="#1e293b" stroke="#94a3b8" stroke-width="2.5"/>`);
  p.push(`<circle cx="${cx + 88}" cy="${floorY - 12}" r="12" fill="#1e293b" stroke="#94a3b8" stroke-width="2.5"/>`);

  // Lower power/drive bay
  p.push(`<rect x="${cx - 110}" y="${floorY - 74}" width="220" height="44" rx="4" fill="#334155" stroke="#cbd5e1" stroke-width="1.4"/>`);
  p.push(`<circle cx="${cx}" cy="${floorY - 52}" r="14" fill="#0f172a" stroke="#64748b" stroke-width="1.8"/>`);
  p.push(`<text x="${cx}" y="${floorY - 50}" fill="#94a3b8" font-size="6.2" text-anchor="middle">80mm</text>`);
  p.push(`<text x="${cx - 58}" y="${floorY - 49}" fill="#e2e8f0" font-size="7.2" text-anchor="middle" font-weight="700">24V LiFePO4</text>`);
  p.push(`<text x="${cx + 58}" y="${floorY - 49}" fill="#e2e8f0" font-size="7.2" text-anchor="middle" font-weight="700">BLDC+MCU</text>`);

  // 60 mm Open Sensor Mezzanine (6x 60 mm 2020 mounting standoffs joining base to scissor baseplate!)
  p.push(`<rect x="${cx - 110}" y="${floorY - 108}" width="220" height="34" fill="rgba(56,189,248,0.08)" stroke="#38bdf8" stroke-dasharray="4 3"/>`);
  p.push(`<rect x="${cx - 106}" y="${floorY - 108}" width="7" height="34" fill="#cbd5e1"/>`);
  p.push(`<rect x="${cx + 99}" y="${floorY - 108}" width="7" height="34" fill="#cbd5e1"/>`);
  p.push(`<text x="${cx}" y="${floorY - 93}" fill="#7dd3fc" font-size="6.9" text-anchor="middle" font-weight="700">6× 60 mm 2020 MOUNTING STANDOFFS</text>`);
  p.push(`<text x="${cx}" y="${floorY - 82}" fill="#94a3b8" font-size="6.0" text-anchor="middle">60 mm Open Sensor Mezzanine (User Sensors Excl.)</text>`);
  // Scissor lift's lower mounting baseplate (mobility_upper_deck @ Z=230..235 mm)
  p.push(`<rect x="${cx - 114}" y="${floorY - 114}" width="228" height="6" rx="1.5" fill="#e2e8f0"/>`);

  // 2. Zero-Bending Motorized Double-X Scissor Lift on Deck 3
  const scBot = floorY - 114;
  const scTop = 58;
  const scMid = (scBot + scTop) / 2;
  p.push(`<rect x="${cx - 98}" y="${scBot - 10}" width="196" height="10" fill="#64748b" stroke="#94a3b8"/>`);
  p.push(`<rect x="${cx - 98}" y="${scTop}" width="196" height="10" fill="#64748b" stroke="#94a3b8"/>`);
  p.push(`<line x1="${cx - 84}" y1="${scBot - 8}" x2="${cx + 84}" y2="${scMid}" stroke="#06b6d4" stroke-width="7" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx + 84}" y1="${scBot - 8}" x2="${cx - 84}" y2="${scMid}" stroke="#38bdf8" stroke-width="7" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx - 84}" y1="${scMid}" x2="${cx + 84}" y2="${scTop + 8}" stroke="#38bdf8" stroke-width="7" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx + 84}" y1="${scMid}" x2="${cx - 84}" y2="${scTop + 8}" stroke="#06b6d4" stroke-width="7" stroke-linecap="round"/>`);
  for (const [x, y] of [[cx, (scBot + scMid) / 2 - 4], [cx, (scTop + scMid) / 2 + 4], [cx - 84, scMid], [cx + 84, scMid]]) {
    p.push(`<circle cx="${x}" cy="${y}" r="4.8" fill="#0f172a" stroke="#e2e8f0" stroke-width="1.6"/>`);
  }
  p.push(`<rect x="${cx - 22}" y="${scBot - 16}" width="44" height="10" rx="2" fill="#f59e0b" stroke="#fde68a"/>`);
  p.push(`<text x="${cx}" y="${scBot - 8.8}" fill="#0f172a" font-size="6.4" text-anchor="middle" font-weight="800">TR12×2</text>`);

  // Top scissor_mount_plate (480x390 mm)
  p.push(`<rect x="${cx - 116}" y="${scTop - 8}" width="232" height="8" rx="2" fill="#e2e8f0"/>`);
  p.push(`<text x="${cx}" y="30" fill="#7dd3fc" font-size="8.4" text-anchor="middle" font-weight="700">3-DECK DIFF-DRIVE BASE + TR12×2 SCISSOR LIFT</text>`);
  p.push(`<text x="${cx}" y="42" fill="#94a3b8" font-size="6.8" text-anchor="middle">480×390 mm Top Payload Plate · 355 mm Stroke · 300+ kgf Self-Locking Hold</text>`);

  // Height dimension callout on right margin
  p.push(`<line x1="436" y1="${scTop - 8}" x2="436" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<line x1="431" y1="${scTop - 8}" x2="441" y2="${scTop - 8}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<line x1="431" y1="${floorY}" x2="441" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<text x="429" y="156" fill="#7dd3fc" font-size="7.8" text-anchor="end" font-weight="700">536–891 mm</text>`);
  p.push(`<text x="429" y="168" fill="#94a3b8" font-size="6.6" text-anchor="end">355 mm Lift</text>`);

  return svgShell(p.join("\n"), `MOBILE BASE + SCISSOR LIFT · FOOTPRINT: ${v.footprint} · ${v.dof}-DOF`);
}

function renderFullMobileSvg(v) {
  const cx = 205;
  const floorY = 318;
  const p = [];

  // 1. 3-Deck Diff-Drive Mobility Base (Y = 258..318)
  p.push(`<circle cx="${cx - 94}" cy="${floorY - 14}" r="14" fill="#f59e0b" stroke="#475569" stroke-width="4.5"/>`);
  p.push(`<circle cx="${cx + 94}" cy="${floorY - 14}" r="14" fill="#f59e0b" stroke="#475569" stroke-width="4.5"/>`);
  p.push(`<circle cx="${cx - 64}" cy="${floorY - 8}" r="7.5" fill="#1e293b" stroke="#94a3b8" stroke-width="2"/>`);
  p.push(`<circle cx="${cx + 64}" cy="${floorY - 8}" r="7.5" fill="#1e293b" stroke="#94a3b8" stroke-width="2"/>`);

  // Lower deck + Power bay + 80 mm front fan
  p.push(`<rect x="${cx - 86}" y="${floorY - 40}" width="172" height="24" rx="3" fill="#334155" stroke="#cbd5e1" stroke-width="1.2"/>`);
  p.push(`<circle cx="${cx}" cy="${floorY - 28}" r="8.5" fill="#0f172a" stroke="#64748b" stroke-width="1.4"/>`);
  p.push(`<text x="${cx - 44}" y="${floorY - 25}" fill="#cbd5e1" font-size="6.4" text-anchor="middle">24V LiFePO4</text>`);
  p.push(`<text x="${cx + 44}" y="${floorY - 25}" fill="#cbd5e1" font-size="6.4" text-anchor="middle">BLDC+MCU</text>`);

  // 60 mm Open Sensor Mezzanine
  p.push(`<rect x="${cx - 86}" y="${floorY - 56}" width="172" height="16" fill="rgba(56,189,248,0.08)" stroke="#64748b" stroke-dasharray="3 2"/>`);
  p.push(`<line x1="${cx - 83}" y1="${floorY - 56}" x2="${cx - 83}" y2="${floorY - 40}" stroke="#cbd5e1" stroke-width="3.2"/>`);
  p.push(`<line x1="${cx + 83}" y1="${floorY - 56}" x2="${cx + 83}" y2="${floorY - 40}" stroke="#cbd5e1" stroke-width="3.2"/>`);
  p.push(`<text x="${cx}" y="${floorY - 46}" fill="#7dd3fc" font-size="6.2" text-anchor="middle" font-weight="600">60 mm MEZZANINE (20×20 M3 GRID)</text>`);
  // Upper deck
  p.push(`<rect x="${cx - 88}" y="${floorY - 60}" width="176" height="4.5" rx="1.5" fill="#cbd5e1"/>`);

  // 2. Zero-Bending Double-X Scissor Lift
  const scBot = floorY - 60;
  const scTop = scBot - 52;
  const scMid = (scBot + scTop) / 2;
  p.push(`<rect x="${cx - 76}" y="${scBot - 5}" width="152" height="5" fill="#64748b"/>`);
  p.push(`<rect x="${cx - 76}" y="${scTop}" width="152" height="5" fill="#64748b"/>`);
  p.push(`<line x1="${cx - 64}" y1="${scBot - 4}" x2="${cx + 64}" y2="${scMid}" stroke="#06b6d4" stroke-width="4.5" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx + 64}" y1="${scBot - 4}" x2="${cx - 64}" y2="${scMid}" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx - 64}" y1="${scMid}" x2="${cx + 64}" y2="${scTop + 4}" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx + 64}" y1="${scMid}" x2="${cx - 64}" y2="${scTop + 4}" stroke="#06b6d4" stroke-width="4.5" stroke-linecap="round"/>`);
  p.push(`<circle cx="${cx}" cy="${(scBot + scMid) / 2 - 2}" r="3" fill="#0f172a" stroke="#e2e8f0" stroke-width="1"/>`);
  p.push(`<circle cx="${cx}" cy="${(scTop + scMid) / 2 + 2}" r="3" fill="#0f172a" stroke="#e2e8f0" stroke-width="1"/>`);
  p.push(`<text x="${cx + 88}" y="${scMid + 1}" fill="#67e8f9" font-size="6.8" font-weight="700">TR12×2</text>`);
  p.push(`<text x="${cx + 88}" y="${scMid + 10}" fill="#94a3b8" font-size="6.2">355 mm Lift</text>`);
  // Scissor mount plate
  p.push(`<rect x="${cx - 94}" y="${scTop - 5}" width="188" height="5" rx="1.5" fill="#e2e8f0"/>`);

  // 3. plinth_mobility + Elevated +210 mm Arm Towers + 5-Tier Hybrid Torso
  let y = scTop - 5;
  const towerH = 54;
  p.push(drawPedestalTowerSvg(cx - 82, y, towerH, 34, "+210"));
  p.push(drawPedestalTowerSvg(cx + 82, y, towerH, 34, "+210"));
  if (v.arm_count >= 2) p.push(drawAm200ArmSvg(cx - 82, y - towerH, -1, 0.84));
  if (v.arm_count >= 1) p.push(drawAm200ArmSvg(cx + 82, y - towerH, 1, 0.84));
  if (v.arm_count === 0) {
    p.push(`<text x="${cx - 82}" y="${y - towerH - 8}" fill="#94a3b8" font-size="5.6" text-anchor="middle">ARM-READY</text>`);
    p.push(`<text x="${cx + 82}" y="${y - towerH - 8}" fill="#94a3b8" font-size="5.6" text-anchor="middle">ARM-READY</text>`);
  }

  // plinth_mobility
  p.push(`<rect x="${cx - 44}" y="${y - 10}" width="88" height="10" rx="2" fill="#0284c7" stroke="#7dd3fc" stroke-width="1"/>`);
  p.push(`<text x="${cx}" y="${y - 3}" fill="#ffffff" font-size="5.7" text-anchor="middle" font-weight="700">PLINTH_MOBILITY · 12×M6</text>`);
  y -= 11;

  // 5-tier hybrid torso above plinth_mobility
  const tiers = [
    { tag: "BAT2", sub: "4S Pack #2", fill: "#b45309", stroke: "#fbbf24", sw: true },
    { tag: "BAT1", sub: "4S + 2×SW", fill: "#d97706", stroke: "#fcd34d", sw: true },
    { tag: "DCDC", sub: "3×LTC+2×6015", fill: "#0e7490", stroke: "#22d3ee", sw: false },
    { tag: "SBC", sub: v.has_sbc_audio ? "2×52mm" : "Edge AI (REQ)", fill: "#6d28d9", stroke: "#a78bfa", audio: v.has_sbc_audio, sw: false },
    { tag: "BASE", sub: "P4+Mic+Radar", fill: "#1d4ed8", stroke: "#d6b88d", sw: false },
  ];
  for (const t of tiers) {
    const th = 18;
    const ty = y - th;
    p.push(`<rect x="${cx - 44}" y="${ty}" width="88" height="${th}" rx="2.5" fill="${t.fill}" stroke="${t.stroke}" stroke-width="1"/>`);
    p.push(`<text x="${cx - 39}" y="${ty + 11.5}" fill="#ffffff" font-size="6.2" font-weight="800">${t.tag}</text>`);
    if (t.audio) {
      p.push(`<circle cx="${cx - 4}" cy="${ty + 9}" r="4.5" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>`);
      p.push(`<circle cx="${cx + 14}" cy="${ty + 9}" r="4.5" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>`);
    } else {
      p.push(`<text x="${cx + 8}" y="${ty + 11.5}" fill="#e2e8f0" font-size="5.9" text-anchor="middle">${t.sub}</text>`);
    }
    if (t.sw) {
      p.push(`<rect x="${cx + 35}" y="${ty + 4}" width="5" height="9" rx="1" fill="#ef4444"/>`);
    }
    y = ty - 1;
  }

  // Birch top plate
  p.push(`<rect x="${cx - 45}" y="${y - 3}" width="90" height="3.5" rx="1" fill="#d6b88d"/>`);
  y -= 4;

  // Neck yoke + Head
  p.push(`<path d="M ${cx - 34} ${y - 24} L ${cx - 34} ${y - 3} Q ${cx - 34} ${y} ${cx - 28} ${y} L ${cx + 28} ${y} Q ${cx + 34} ${y} ${cx + 34} ${y - 3} L ${cx + 34} ${y - 24}" fill="none" stroke="#3b82f6" stroke-width="5.5" stroke-linecap="round"/>`);
  p.push(drawHeadSvg(cx, Math.max(10, y - 40), v.head, 0.66));

  // Height dimension callout cleanly on right margin
  p.push(`<line x1="436" y1="16" x2="436" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<line x1="431" y1="16" x2="441" y2="16" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<line x1="431" y1="${floorY}" x2="441" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<text x="429" y="156" fill="#7dd3fc" font-size="7.8" text-anchor="end" font-weight="700">1,197–1,552 mm</text>`);
  p.push(`<text x="429" y="167" fill="#94a3b8" font-size="6.5" text-anchor="end">Bed → High Shelf</text>`);

  return svgShell(p.join("\n"), `FULL MOBILE v02.00 · FOOTPRINT: ${v.footprint} · ${v.dof}-DOF`);
}

function renderStandaloneMobilityBaseSvg(v) {
  const cx = 208;
  const floorY = 294;
  const p = [];
  p.push(`<circle cx="${cx - 135}" cy="${floorY - 34}" r="34" fill="#f59e0b" stroke="#334155" stroke-width="9"/>`);
  p.push(`<circle cx="${cx + 135}" cy="${floorY - 34}" r="34" fill="#f59e0b" stroke="#334155" stroke-width="9"/>`);
  p.push(`<rect x="${cx - 115}" y="${floorY - 96}" width="18" height="44" fill="#94a3b8" stroke="#cbd5e1"/>`);
  p.push(`<rect x="${cx + 97}" y="${floorY - 96}" width="18" height="44" fill="#94a3b8" stroke="#cbd5e1"/>`);
  p.push(`<circle cx="${cx - 106}" cy="${floorY - 16}" r="16" fill="#1e293b" stroke="#94a3b8" stroke-width="3"/>`);
  p.push(`<circle cx="${cx + 106}" cy="${floorY - 16}" r="16" fill="#1e293b" stroke="#94a3b8" stroke-width="3"/>`);
  // Lower deck (Deck 1 @ Z=40..45) + 180 mm Power/Drive Bay
  p.push(`<rect x="${cx - 124}" y="${floorY - 108}" width="248" height="62" rx="4" fill="#334155" stroke="#cbd5e1" stroke-width="1.6"/>`);
  p.push(`<circle cx="${cx}" cy="${floorY - 77}" r="20" fill="#0f172a" stroke="#64748b" stroke-width="2"/>`);
  p.push(`<text x="${cx}" y="${floorY - 74}" fill="#94a3b8" font-size="7.5" text-anchor="middle">80 mm FAN</text>`);
  p.push(`<text x="${cx - 68}" y="${floorY - 74}" fill="#e2e8f0" font-size="8" text-anchor="middle" font-weight="700">24V LiFePO4</text>`);
  p.push(`<text x="${cx + 68}" y="${floorY - 74}" fill="#e2e8f0" font-size="8" text-anchor="middle" font-weight="700">BLDC+MCU</text>`);
  // Top Sensor Deck (Deck 2 @ Z=225..230 — top surface of standalone 2-deck Mobile Base!)
  p.push(`<rect x="${cx - 128}" y="${floorY - 117}" width="256" height="9" rx="2" fill="#cbd5e1" stroke="#f8fafc" stroke-width="1"/>`);
  // Optional user-supplied LiDAR / sensor outline on open sensor plate
  p.push(`<rect x="${cx - 24}" y="${floorY - 144}" width="48" height="27" rx="4" fill="rgba(56,189,248,0.12)" stroke="#38bdf8" stroke-dasharray="3 2" stroke-width="1.4"/>`);
  p.push(`<text x="${cx}" y="${floorY - 128}" fill="#7dd3fc" font-size="6.4" text-anchor="middle" font-weight="700">OPT. LIDAR</text>`);
  p.push(`<text x="${cx}" y="${floorY - 166}" fill="#7dd3fc" font-size="8.6" text-anchor="middle" font-weight="700">OPEN SENSOR PLATE TOP (Z = 230 mm · 20×20 M3 GRID)</text>`);
  p.push(`<text x="${cx}" y="${floorY - 153}" fill="#94a3b8" font-size="7.0" text-anchor="middle">2-Deck BLDC Hub Base (14× 5 mm Al · 180 mm Bay) · Rib L-Shelves · User Sensors Excl.</text>`);
  p.push(`<text x="${cx}" y="${floorY - 184}" fill="#cbd5e1" font-size="8.2" text-anchor="middle" font-weight="700">480 × 480 mm · 5.0 mm 6061-T6 Al (PRE-DRILLED FOR 60 mm STANDOFFS + LIFT)</text>`);
  // Right-side 230 mm height dimension bar
  p.push(`<line x1="436" y1="${floorY - 117}" x2="436" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<line x1="431" y1="${floorY - 117}" x2="441" y2="${floorY - 117}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<line x1="431" y1="${floorY}" x2="441" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
  p.push(`<text x="429" y="${floorY - 58}" fill="#7dd3fc" font-size="8.0" text-anchor="end" font-weight="700">230 mm</text>`);
  p.push(`<text x="429" y="${floorY - 47}" fill="#94a3b8" font-size="6.4" text-anchor="end">Sensor Plate</text>`);
  return svgShell(p.join("\n"), `2-DECK COMPLIANT ROCKER DIFF-DRIVE BASE · ${v.footprint}`, v.module_qty || 1);
}

function renderStandaloneScissorLiftSvg(v) {
  const cx = 230;
  const bot = 285;
  const top = 75;
  const mid = (bot + top) / 2;
  const p = [];
  p.push(`<rect x="${cx - 135}" y="${bot}" width="270" height="10" rx="2" fill="#e2e8f0"/>`);
  p.push(`<rect x="${cx - 120}" y="${bot - 14}" width="240" height="14" fill="#64748b" stroke="#94a3b8"/>`);
  p.push(`<rect x="${cx - 135}" y="${top - 10}" width="270" height="10" rx="2" fill="#e2e8f0"/>`);
  p.push(`<rect x="${cx - 120}" y="${top}" width="240" height="14" fill="#64748b" stroke="#94a3b8"/>`);
  p.push(`<line x1="${cx - 105}" y1="${bot - 12}" x2="${cx + 105}" y2="${mid}" stroke="#06b6d4" stroke-width="9" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx + 105}" y1="${bot - 12}" x2="${cx - 105}" y2="${mid}" stroke="#38bdf8" stroke-width="9" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx - 105}" y1="${mid}" x2="${cx + 105}" y2="${top + 12}" stroke="#38bdf8" stroke-width="9" stroke-linecap="round"/>`);
  p.push(`<line x1="${cx + 105}" y1="${mid}" x2="${cx - 105}" y2="${top + 12}" stroke="#06b6d4" stroke-width="9" stroke-linecap="round"/>`);
  for (const [x, y] of [[cx, (bot + mid) / 2 - 6], [cx, (top + mid) / 2 + 6], [cx - 105, mid], [cx + 105, mid]]) {
    p.push(`<circle cx="${x}" cy="${y}" r="6" fill="#0f172a" stroke="#e2e8f0" stroke-width="2"/>`);
  }
  p.push(`<rect x="${cx - 24}" y="${bot - 22}" width="48" height="12" rx="2" fill="#f59e0b" stroke="#fde68a"/>`);
  p.push(`<text x="${cx}" y="${bot - 13.5}" fill="#0f172a" font-size="7.2" text-anchor="middle" font-weight="800">TR12×2</text>`);
  p.push(`<text x="${cx}" y="46" fill="#7dd3fc" font-size="9.2" text-anchor="middle" font-weight="700">ZERO-BENDING MOTORIZED DOUBLE-X SCISSOR LIFT</text>`);
  p.push(`<text x="${cx}" y="58" fill="#94a3b8" font-size="7.4" text-anchor="middle">4× 380 mm 2020 Rails · 310 mm 2040 Crossbeam · Twin 51101 Thrust · 355 mm Stroke</text>`);
  return svgShell(p.join("\n"), `SELF-LOCKING TR12×2 (300+ kgf HOLD) · ${v.height_label}`, v.module_qty || 1);
}

function renderDesktopOrTabletopSvg(v) {
  const isTabletop = Boolean(v.has_tabletop_rig);
  const cx = isTabletop ? 204 : 216;
  const floorY = 314;
  let y = floorY;
  const p = [];

  // 1. Tabletop 600x330 Calibration Plate OR Mobile Towers standalone OR 19 mm Hybrid Desk Cover
  if (isTabletop) {
    for (const fx of [-144, 0, 144]) {
      p.push(`<rect x="${cx + fx - 7}" y="${y - 6}" width="14" height="6" rx="2" fill="#1e293b" stroke="#64748b"/>`);
    }
    y -= 6;
    p.push(`<rect x="${cx - 158}" y="${y - 9}" width="316" height="9" rx="2.5" fill="#cbd5e1" stroke="#f8fafc" stroke-width="1"/>`);
    p.push(`<text x="${cx}" y="${y - 2}" fill="#0f172a" font-size="6.9" text-anchor="middle" font-weight="800">600 × 330 × 5.0 mm 6061-T6 CALIBRATION PLATE (±0.1 mm)</text>`);
    y -= 9;

    const th = 64;
    const lbl = `+${v.tabletop_tower_mm || 210}mm`;
    p.push(drawPedestalTowerSvg(cx - 114, y, th, 42, lbl));
    p.push(drawPedestalTowerSvg(cx + 114, y, th, 42, lbl));
    if (v.arm_count >= 2) p.push(drawAm200ArmSvg(cx - 114, y - th, -1, 0.92));
    if (v.arm_count >= 1) p.push(drawAm200ArmSvg(cx + 114, y - th, 1, 0.92));
    if (v.arm_count === 0) {
      p.push(`<text x="${cx - 114}" y="${y - th - 10}" fill="#94a3b8" font-size="6.1" text-anchor="middle" font-weight="600">ARM-READY</text>`);
      p.push(`<text x="${cx + 114}" y="${y - th - 10}" fill="#94a3b8" font-size="6.1" text-anchor="middle" font-weight="600">ARM-READY</text>`);
    }
  } else if (v.has_mobile_towers && !v.has_base) {
    p.push(drawPedestalTowerSvg(cx - 105, y - 8, 120, 62, "+210 mm"));
    p.push(drawPedestalTowerSvg(cx + 105, y - 8, 120, 62, "+210 mm"));
    p.push(`<rect x="${cx - 138}" y="${y - 128}" width="276" height="8" rx="2" fill="#e2e8f0"/>`);
    p.push(`<text x="${cx}" y="120" fill="#7dd3fc" font-size="9.2" text-anchor="middle" font-weight="700">ELEVATED +210 mm BOLTED ARM PORTAL TOWERS</text>`);
    p.push(`<text x="${cx}" y="135" fill="#94a3b8" font-size="7.5" text-anchor="middle">8× 205 mm 2020 Extrusions · 16× M5×16 SHCS · 6× 5 mm Shear Webs · 4× PETG Collars</text>`);
    return svgShell(p.join("\n"), `CLOSED-PORTAL ARM PEDESTAL TOWERS · ${v.footprint}`, v.module_qty || 1);
  } else if (v.has_bottom_cover) {
    p.push(`<rect x="${cx - 72}" y="${y - 11}" width="144" height="11" rx="2.5" fill="#475569" stroke="#cbd5e1" stroke-width="1"/>`);
    p.push(`<text x="${cx}" y="${y - 3}" fill="#e2e8f0" font-size="6.5" text-anchor="middle" font-weight="700">${v.is_3dp_monolithic ? "19 mm 3DP HOLELESS BOTTOM COVER" : "19 mm HYBRID HOLELESS DESK COVER"}</text>`);
    y -= 12;
  } else if (v.arm_count > 0 && !v.has_base) {
    if (v.arm_count === 1) {
      p.push(drawAm200ArmSvg(cx, floorY - 36, 1, 1.45));
    } else {
      p.push(drawAm200ArmSvg(cx - 88, floorY - 36, -1, 1.32));
      p.push(drawAm200ArmSvg(cx + 88, floorY - 36, 1, 1.32));
    }
    p.push(`<text x="${cx}" y="52" fill="#7dd3fc" font-size="9.2" text-anchor="middle" font-weight="700">${v.arm_count === 1 ? "SINGLE" : `${v.arm_count}×`} AM-ARM200 (6+1 DOF · 52 cm · 1 kg)</text>`);
    p.push(`<text x="${cx}" y="66" fill="#94a3b8" font-size="7.6" text-anchor="middle">${v.arm_count * 3}× Feetech STS3095 (95 kg·cm) + ${v.arm_count * 4}× Feetech STS3215 (30 kg·cm)</text>`);
    return svgShell(p.join("\n"), `OPEN-SOURCE AM-ARM200 MANIPULATOR · ${v.footprint}`, v.module_qty || 1);
  }

  // 2. plinth_mobility
  if (v.has_plinth_mobility) {
    const pmH = v.has_base ? 15 : 36;
    p.push(`<rect x="${cx - 70}" y="${y - pmH}" width="140" height="${pmH}" rx="3" fill="#0284c7" stroke="#7dd3fc" stroke-width="1.3"/>`);
    p.push(`<text x="${cx}" y="${y - pmH / 2 + 2.8}" fill="#ffffff" font-size="${v.has_base ? 6.6 : 8.2}" text-anchor="middle" font-weight="800">PLINTH_MOBILITY · 12×M6 · 8×M5</text>`);
    y -= pmH + 2;
  }

  // 3. Hybrid Plinth Stack (bottom to top: batt -> dcdc -> sbc -> base) OR 100% 3DP Monolithic Base
  const plinthStack = [];
  if (v.bat_count >= 2) {
    plinthStack.push({
      tag: "BAT2",
      sub: v.has_battery_pack ? "4S LiFePO4 (86mm)" : "Tethered · 12V SMPS",
      h: 27,
      fill: v.has_battery_pack ? "#b45309" : "#78350f",
      stroke: "#fbbf24",
      sw: true,
    });
  }
  if (v.bat_count >= 1) {
    plinthStack.push({
      tag: "BATT",
      sub: v.has_battery_pack ? "4S + KCD4 + XT60" : "KCD4 · 12V SMPS",
      h: 28,
      fill: v.has_battery_pack ? "#d97706" : "#92400e",
      stroke: "#fcd34d",
      sw: true,
    });
  }
  if (v.has_dcdc) plinthStack.push({ tag: "DCDC", sub: "3×LTC3780 · 2×6015", h: 27, fill: "#0e7490", stroke: "#22d3ee", sw: false });
  if (v.has_sbc || v.has_sbc_audio) {
    const sbcSub = v.has_sbc_audio
      ? (v.has_sbc_full ? "2×52mm · Edge AI" : "2×52mm · Amp+DCDC")
      : (v.has_sbc_full ? "Edge AI · Fan + Duct" : "DC-DC Ready (No SBC)");
    plinthStack.push({
      tag: v.has_sbc ? "SBC" : "AUDIO",
      sub: sbcSub,
      h: v.has_sbc ? 29 : 46,
      fill: "#6d28d9",
      stroke: "#a78bfa",
      sw: false,
      audio: v.has_sbc_audio,
    });
  }
  if (v.has_base) {
    plinthStack.push(
      v.is_3dp_monolithic
        ? { tag: "3DP", sub: "Monolithic Base · 12V", h: 42, fill: "#475569", stroke: "#34d399", sw: true, hybridTop: false }
        : { tag: "BASE", sub: "ESP32-P4 · 2×Mic+Radar", h: 33, fill: "#334155", stroke: "#e2e8f0", sw: false, hybridTop: true }
    );
  }

  const scale = plinthStack.length >= 4 ? 0.84 : 1.0;
  for (const tier of plinthStack) {
    const th = Math.round(tier.h * scale);
    const ty = y - th;
    p.push(`<rect x="${cx - 72}" y="${ty}" width="144" height="${th}" rx="3.5" fill="#e2e8f0" stroke="#94a3b8" stroke-width="1"/>`);
    p.push(`<rect x="${cx - 64}" y="${ty + 1.5}" width="128" height="${th - 3}" rx="2" fill="${tier.fill}" stroke="${tier.stroke}" stroke-width="1"/>`);
    p.push(`<rect x="${cx - 61}" y="${ty + 3.5}" width="32" height="${Math.max(10, th - 7)}" rx="2" fill="rgba(15,23,42,0.42)"/>`);
    p.push(`<text x="${cx - 45}" y="${ty + th / 2 + 2.6}" fill="#ffffff" font-size="7.1" text-anchor="middle" font-weight="800">${tier.tag}</text>`);
    if (tier.audio) {
      const sr = Math.min(9.0, Math.max(5.8, th * 0.32));
      for (const sx of [cx - 4, cx + 22]) {
        p.push(`<circle cx="${sx}" cy="${ty + th / 2}" r="${sr}" fill="#0f172a" stroke="#38bdf8" stroke-width="1.2"/>`);
        p.push(`<line x1="${sx - sr * 0.45}" y1="${ty + th / 2 - sr * 0.65}" x2="${sx - sr * 0.45}" y2="${ty + th / 2 + sr * 0.65}" stroke="#64748b" stroke-width="1"/>`);
        p.push(`<line x1="${sx}" y1="${ty + th / 2 - sr * 0.78}" x2="${sx}" y2="${ty + th / 2 + sr * 0.78}" stroke="#64748b" stroke-width="1"/>`);
        p.push(`<line x1="${sx + sr * 0.45}" y1="${ty + th / 2 - sr * 0.65}" x2="${sx + sr * 0.45}" y2="${ty + th / 2 + sr * 0.65}" stroke="#64748b" stroke-width="1"/>`);
      }
    } else {
      const textCx = tier.sw ? cx + 10 : cx + 14;
      p.push(`<text x="${textCx}" y="${ty + th / 2 + 2.6}" fill="#f1f5f9" font-size="6.4" text-anchor="middle">${tier.sub}</text>`);
    }
    if (tier.sw) {
      p.push(`<rect x="${cx + 52}" y="${ty + 4}" width="7" height="${Math.max(8, th - 8)}" rx="1.5" fill="#ef4444" stroke="#fecaca" stroke-width="0.7"/>`);
    }
    if (tier.hybridTop) {
      p.push(`<rect x="${cx - 73}" y="${ty - 4}" width="146" height="4.5" rx="1.5" fill="#d6b88d" stroke="#f5deb3" stroke-width="0.8"/>`);
      y = ty - 5;
    } else {
      y = ty - 2;
    }
  }

  // 4. Unified 250 mm Support-Free Neck Yoke (blue PETG-HS)
  if (v.has_base) {
    const yokeBaseY = y;
    p.push(`<path d="M ${cx - 56} ${yokeBaseY - 38} L ${cx - 56} ${yokeBaseY - 5} Q ${cx - 56} ${yokeBaseY} ${cx - 46} ${yokeBaseY} L ${cx + 46} ${yokeBaseY} Q ${cx + 56} ${yokeBaseY} ${cx + 56} ${yokeBaseY - 5} L ${cx + 56} ${yokeBaseY - 38}" fill="none" stroke="#3b82f6" stroke-width="8.5" stroke-linecap="round"/>`);
    y = yokeBaseY - 22;
  } else if (v.head) {
    y = 200;
  }

  // 5. Head (ard-mod 5" stereo vs mcu-mod 4.3")
  let topDimY = y;
  if (v.head) {
    const hy = Math.max(16, y - 50);
    topDimY = hy;
    p.push(drawHeadSvg(cx, hy, v.head, 1.0));
  } else if (plinthStack.length > 0) {
    topDimY = Math.max(24, y);
  }

  // Right-side height dimension callout
  if (v.height_mm > 0) {
    const dimX = 438;
    const shortDim = v.height_mm ? `~${v.height_mm} mm` : v.height_label;
    p.push(`<line x1="${dimX}" y1="${topDimY}" x2="${dimX}" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
    p.push(`<line x1="${dimX - 5}" y1="${topDimY}" x2="${dimX + 5}" y2="${topDimY}" stroke="#38bdf8" stroke-width="1.1"/>`);
    p.push(`<line x1="${dimX - 5}" y1="${floorY}" x2="${dimX + 5}" y2="${floorY}" stroke="#38bdf8" stroke-width="1.1"/>`);
    const lblY = isTabletop ? Math.max(36, topDimY + 24) : (topDimY + floorY) / 2;
    p.push(`<text x="${dimX - 7}" y="${lblY}" fill="#7dd3fc" font-size="8.2" text-anchor="end" font-weight="700">${escapeHtml(shortDim)}</text>`);
  }

  return svgShell(p.join("\n"), `FRONT VIEW · FOOTPRINT: ${v.footprint} · ${v.dof_summary}`, v.module_qty || 1);
}

function drawHeadSvg(cx, hy, head, sc = 1.0) {
  if (head === "ard") {
    return `
      <g transform="translate(${cx},${hy}) scale(${sc})">
        <rect x="-46" y="0" width="92" height="64" rx="11" fill="#f1f5f9" stroke="#38bdf8" stroke-width="1.8"/>
        <rect x="-36" y="18" width="72" height="33" rx="4.5" fill="#0f172a" stroke="#38bdf8" stroke-width="1.3"/>
        <circle cx="-14" cy="34.5" r="5" fill="#38bdf8"/>
        <circle cx="14" cy="34.5" r="5" fill="#38bdf8"/>
        <rect x="-34" y="5" width="12" height="8" rx="2" fill="#f97316"/>
        <rect x="22" y="5" width="12" height="8" rx="2" fill="#f97316"/>
        <rect x="-6" y="6" width="12" height="6" rx="1.5" fill="#38bdf8"/>
        <text x="0" y="60" fill="#0f172a" font-size="6.1" text-anchor="middle" font-weight="800">ARD-MOD 5" STEREO</text>
      </g>`;
  }
  return `
    <g transform="translate(${cx},${hy}) scale(${sc})">
      <rect x="-40" y="0" width="80" height="58" rx="10" fill="#f1f5f9" stroke="#34d399" stroke-width="1.8"/>
      <rect x="-30" y="16" width="60" height="29" rx="4" fill="#0f172a" stroke="#38bdf8" stroke-width="1.3"/>
      <circle cx="-11" cy="30.5" r="4.5" fill="#38bdf8"/>
      <circle cx="11" cy="30.5" r="4.5" fill="#38bdf8"/>
      <rect x="-6" y="5" width="12" height="7" rx="2" fill="#f97316"/>
      <text x="0" y="53.5" fill="#0f172a" font-size="6.0" text-anchor="middle" font-weight="800">MCU-MOD 4.3" P4</text>
    </g>`;
}

function drawPedestalTowerSvg(x, baseY, h, w, label) {
  const topY = baseY - h;
  const hw = w / 2;
  return `
    <g>
      <rect x="${x - hw}" y="${baseY - 6}" width="${w}" height="6" rx="1.5" fill="#475569"/>
      <rect x="${x - hw + 3}" y="${topY + 6}" width="5" height="${h - 12}" fill="#cbd5e1"/>
      <rect x="${x + hw - 8}" y="${topY + 6}" width="5" height="${h - 12}" fill="#cbd5e1"/>
      <rect x="${x - hw + 9}" y="${topY + 8}" width="${w - 18}" height="${h - 16}" fill="#334155" stroke="#64748b" stroke-width="0.9"/>
      <rect x="${x - hw}" y="${topY}" width="${w}" height="6" rx="1.5" fill="#475569"/>
      <rect x="${x - hw - 6}" y="${topY - 4}" width="${w + 12}" height="4" rx="1.5" fill="#e2e8f0"/>
      <text x="${x}" y="${topY + h / 2 + 2}" fill="#cbd5e1" font-size="6.2" text-anchor="middle" font-weight="700">${escapeHtml(label)}</text>
    </g>`;
}

function drawAm200ArmSvg(x, y, dir, sc = 1.0) {
  const sx = dir * sc;
  return `
    <g transform="translate(${x},${y - 4}) scale(${sx},${sc})">
      <rect x="-15" y="-15" width="30" height="15" rx="3" fill="#f1f5f9" stroke="#64748b" stroke-width="1.2"/>
      <line x1="0" y1="-15" x2="18" y2="-56" stroke="#334155" stroke-width="8.5" stroke-linecap="round"/>
      <circle cx="0" cy="-15" r="6" fill="#0f172a" stroke="#06b6d4" stroke-width="1.8"/>
      <line x1="18" y1="-56" x2="48" y2="-32" stroke="#475569" stroke-width="6.5" stroke-linecap="round"/>
      <circle cx="18" cy="-56" r="5.5" fill="#0f172a" stroke="#06b6d4" stroke-width="1.8"/>
      <circle cx="48" cy="-32" r="4.2" fill="#0f172a" stroke="#38bdf8" stroke-width="1.5"/>
      <path d="M 50 -36 L 62 -42 M 50 -28 L 62 -22" stroke="#e2e8f0" stroke-width="2.6" stroke-linecap="round"/>
    </g>
  `;
}

document.addEventListener("DOMContentLoaded", init);
