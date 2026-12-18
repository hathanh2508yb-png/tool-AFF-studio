/* AffiliStudio v2.1 Frontend Controller (TOOL TND 01/02/03 POV Workflow) */

const state = {
  project: null,
  projects: [],
  categories: {},
  povSettings: {},
  voiceStyles: {},
  flowModels: {},
  flowCostGuidance: "",
  flowWorkflowModes: {},
  referenceAssetRoles: {},
  clipReviewChecklist: [],
  tiers: {},
  selectedTier: "google_flow_135k",
  pendingFiles: [],
  isRendering: false,
  previewMode: "final",
};

const $ = (id) => document.getElementById(id);

function fmtVnd(n) {
  return `${Math.round(n || 0).toLocaleString("vi-VN")}đ`;
}

function showToast(msg, ms = 3200) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), ms);
}

async function api(path, options = {}) {
  const res = await fetch(path, options);
  if (!res.ok) {
    let errText = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      errText = data.detail || JSON.stringify(data);
    } catch {
      errText = await res.text();
    }
    const err = new Error(errText);
    err.status = res.status;
    throw err;
  }
  return res.json();
}

function switchStep(stepNum) {
  document.querySelectorAll(".step-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.step === String(stepNum));
  });
  document.querySelectorAll(".step-panel").forEach((p) => {
    p.classList.toggle("active", p.id === `step-${stepNum}`);
  });
}

async function refreshGlobalStats() {
  const summary = await api("/api/costs/summary");
  $("globalTotalVnd").textContent = fmtVnd(summary.total_vnd);
}

async function refreshProjectList() {
  state.projects = await api("/api/projects");
  const sel = $("projectSelector");
  sel.innerHTML = `<option value="">+ Dự án mới (${state.projects.length} đã lưu)</option>`;
  state.projects.forEach((p) => {
    const opt = document.createElement("option");
    opt.value = p.id;
    opt.textContent = `${p.name} — ${fmtVnd(p.actual_cost_vnd)} (${p.status})`;
    if (state.project && state.project.id === p.id) opt.selected = true;
    sel.appendChild(opt);
  });
}

function populateSelects() {
  const catSel = $("inpCategory");
  catSel.innerHTML = "";
  Object.entries(state.categories).forEach(([k, v]) => {
    const opt = document.createElement("option");
    opt.value = k;
    opt.textContent = v.label;
    catSel.appendChild(opt);
  });

  const povSel = $("inpPovSetting");
  povSel.innerHTML = "";
  Object.entries(state.povSettings).forEach(([k, v]) => {
    const opt = document.createElement("option");
    opt.value = k;
    opt.textContent = v.label;
    povSel.appendChild(opt);
  });
  updatePovLockPreview();

  const voiceSel = $("inpVoiceStyle");
  voiceSel.innerHTML = "";
  Object.entries(state.voiceStyles)
    .filter(([, v]) => !v.is_legacy)
    .forEach(([k, v]) => {
      const opt = document.createElement("option");
      opt.value = k;
      opt.textContent = v.label;
      voiceSel.appendChild(opt);
    });
  if (state.voiceStyles["female_north"]) {
    voiceSel.value = "female_north";
  }
  updateVoiceLockPreview();

  const flowSel = $("inpFlowModel");
  flowSel.innerHTML = "";
  Object.entries(state.flowModels).forEach(([k, v]) => {
    const opt = document.createElement("option");
    opt.value = k;
    opt.textContent = v.label;
    flowSel.appendChild(opt);
  });
  updateFlowModelCostHint();

  const wfSel = $("inpFlowWorkflowMode");
  if (wfSel) {
    wfSel.innerHTML = "";
    Object.entries(state.flowWorkflowModes).forEach(([k, v]) => {
      const opt = document.createElement("option");
      opt.value = k;
      opt.textContent = v.label;
      wfSel.appendChild(opt);
    });
  }
  updateContinuityPreview();
}

function renderTiers() {
  const wrap = $("tierList");
  wrap.innerHTML = "";
  const order = ["google_flow_135k", "zero_cost", "ultra_budget", "anua_tvc", "mixed_pipeline", "premium_720p"];
  order.forEach((key) => {
    const t = state.tiers[key];
    if (!t) return;
    const div = document.createElement("div");
    div.className = `tier-item ${state.selectedTier === key ? "selected" : ""}`;
    div.innerHTML = `
      <div>
        <div class="tier-title">${t.label}</div>
        <div class="tier-sub">${t.description}</div>
      </div>
    `;
    div.onclick = () => {
      state.selectedTier = key;
      renderTiers();
      updateEstimates();
    };
    wrap.appendChild(div);
  });
}

async function updateEstimates() {
  const mode = state.selectedTier === "mixed_pipeline"
    ? "mixed_pipeline"
    : (state.selectedTier === "zero_cost" ? "zero_cost" : (state.selectedTier === "google_flow_135k" ? "google_flow_135k" : "anua_tvc"));

  const est = await api("/api/cost-estimate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mode, cost_tier: state.selectedTier }),
  });

  if (state.selectedTier === "google_flow_135k") {
    $("estPriceText").textContent = "0đ phát sinh";
    $("estBadge").textContent = "Dùng gói 135k sẵn có ✓";
    $("estBadge").className = "badge badge-green";
  } else if (est.with_reserve_vnd === 0) {
    $("estPriceText").textContent = "0đ / clip";
    $("estBadge").textContent = "Miễn phí 100% ✓";
    $("estBadge").className = "badge badge-green";
  } else {
    $("estPriceText").textContent = `~${fmtVnd(est.base_cost_vnd)} – ${fmtVnd(est.with_reserve_vnd)}`;
    $("estBadge").textContent = est.under_10k_vnd ? "Dưới 10.000đ ✓" : "Gói 720p cao cấp";
    $("estBadge").className = `badge ${est.under_10k_vnd ? "badge-green" : "badge-amber"}`;
  }
  const nScenes = Number($("inpSceneCount").value || 3);
  const clipDur = Number($("inpClipDuration").value || 8);
  const aspectRatio = ($("inpAspectRatio") && $("inpAspectRatio").value) || "9:16";
  $("estDescText").textContent = state.selectedTier === "google_flow_135k"
    ? (
        clipDur === 8 && aspectRatio === "9:16"
          ? `Xuất ${nScenes} Prompt POV (${clipDur}s/cảnh, tỷ lệ ${aspectRatio}) → trên Flow đặt 720p, 8s, x1 và đọc số credit trước khi tạo → ghép mượt giữ nguyên tiếng nói.`
          : `Xuất ${nScenes} Prompt POV (${clipDur}s/cảnh, tỷ lệ ${aspectRatio}) → Dự án ${clipDur} giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo → ghép mượt giữ nguyên tiếng nói.`
      )
    : `${est.ai_images_count} ảnh AI + ${est.ai_video_seconds}s video AI (${est.resolution}) → xuất clip ~${est.target_duration_sec}s.`;

  const price = Number($("inpPrice").value);
  if (price < 1000) {
    $("winBadge").textContent = price > 0 ? "Giá dưới 1.000đ" : "Chưa có giá";
    $("winBadge").className = "badge";
    for (const id of ["winCommVnd", "winBreakEven", "winVerdict"]) $(id).textContent = "—";
    return;
  }
  const win = await api("/api/win-index", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      price_vnd: price,
      commission_pct: Number($("inpCommission").value || 12),
      pain_point_score: Number($("winPain").value || 8),
      visual_score: Number($("winVisual").value || 8),
      est_video_cost_vnd: Math.max(0, est.with_reserve_vnd),
    }),
  });
  if (Number($("inpPrice").value) !== price) return;
  $("winBadge").textContent = `${win.score}/100`;
  $("winBadge").className = `badge ${win.badge === "win" ? "badge-green" : (win.badge === "good" ? "badge-amber" : "badge-red")}`;
  $("winCommVnd").textContent = fmtVnd(win.commission_per_order_vnd);
  $("winBreakEven").textContent = est.with_reserve_vnd === 0 ? "0 đơn (lãi ngay)" : `${win.break_even_orders} đơn`;
  $("winVerdict").textContent = win.verdict;
}

async function runComplianceCheck() {
  const combined = `${$("inpVoiceVi").value}\n${$("inpDeal").value}\n${$("outCaption").value}\n${$("outPinnedComment").value}`;
  const res = await api("/api/compliance-check", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: combined }),
  });
  const badge = $("complianceBadge");
  const box = $("complianceBox");
  if (res.is_clean) {
    badge.textContent = "An toàn TikTok Shop VN ✓";
    badge.className = "badge badge-green";
    box.classList.add("hidden");
    box.innerHTML = "";
  } else {
    badge.textContent = `Cảnh báo ${res.flag_count} từ nhạy cảm!`;
    badge.className = "badge badge-red";
    box.classList.remove("hidden");
    box.innerHTML = res.flags
      .map((f) => `<div>⚠️ <strong>"${f.word}"</strong>: ${f.reason} → <em>Nên đổi thành: ${f.suggestion}</em></div>`)
      .join("");
  }
}

function renderMultiGallery() {
  const wrap = $("multiProductGallery");
  wrap.innerHTML = "";

  const items = [];
  if (state.project && state.project.product_image_urls && state.project.product_image_urls.length) {
    state.project.product_image_urls.forEach((u, idx) => {
      items.push({ url: `${u}?t=${Date.now()}`, remoteIdx: idx });
    });
  } else if (state.project && state.project.product_image_url) {
    items.push({ url: `${state.project.product_image_url}?t=${Date.now()}`, remoteIdx: 0 });
  } else {
    state.pendingFiles.forEach((f, idx) => {
      items.push({ url: URL.createObjectURL(f), pendingIdx: idx });
    });
  }

  const refAssets = (state.project && state.project.continuity_profile && state.project.continuity_profile.reference_assets) || [];
  items.forEach((item, i) => {
    const tile = document.createElement("div");
    tile.className = "thumb-tile";
    const assetInfo = refAssets[i] || {};
    const roleOptions = Object.entries(state.referenceAssetRoles || {})
      .filter(([rk]) => rk !== "primary_anchor")
      .map(([rk, rl]) => `<option value="${rk}" ${assetInfo.role === rk ? "selected" : ""}>${rl}</option>`)
      .join("");
    const roleFooter = i === 0
      ? `<div class="muted small" style="font-size:10px;padding:2px 4px;text-align:center;">🔒 #1 Gốc</div>`
      : (item.remoteIdx !== undefined && state.project && roleOptions
        ? `<select class="thumb-role" style="width:100%;font-size:10px;padding:2px;">${roleOptions}</select>`
        : `<div class="muted small" style="font-size:10px;padding:2px 4px;text-align:center;">#${i + 1} Phụ</div>`);
    tile.innerHTML = `
      <img src="${item.url}" alt="SP #${i + 1}" />
      <span class="thumb-idx">#${i + 1}</span>
      <button type="button" class="thumb-del" title="Xóa ảnh này">✕</button>
      ${roleFooter}
    `;
    const roleSel = tile.querySelector(".thumb-role");
    if (roleSel && state.project) {
      roleSel.addEventListener("change", async (e) => {
        const nextAssets = refAssets.map((a, idx) => (idx === i ? { ...a, role: e.target.value } : a));
        const curProfile = readContinuityProfileFromUI();
        curProfile.reference_assets = nextAssets;
        const updated = await api(`/api/projects/${state.project.id}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ continuity_profile: curProfile }),
        });
        hydrateProjectToUI(updated);
      });
    }
    tile.querySelector(".thumb-del").onclick = async (e) => {
      e.stopPropagation();
      if (item.remoteIdx !== undefined && state.project) {
        const updated = await api(`/api/projects/${state.project.id}/product-images/${item.remoteIdx}`, { method: "DELETE" });
        hydrateProjectToUI(updated);
      } else if (item.pendingIdx !== undefined) {
        state.pendingFiles.splice(item.pendingIdx, 1);
        renderMultiGallery();
      }
    };
    wrap.appendChild(tile);
  });

  if (items.length < 6) {
    const addBtn = document.createElement("button");
    addBtn.type = "button";
    addBtn.className = "add-tile";
    addBtn.innerHTML = `<span style="font-size:22px;">+</span><span>Thêm ảnh</span>`;
    addBtn.onclick = () => $("productFileInput").click();
    wrap.appendChild(addBtn);
  }
}

function updatePovLockPreview() {
  const el = $("povLockPreview");
  if (!el) return;
  const key = $("inpPovSetting").value || "auto";
  const cfg = state.povSettings[key] || state.povSettings["auto"];
  el.textContent = cfg && cfg.layout_lock_vi
    ? `🔒 Khóa vị trí cố định mọi cảnh: ${cfg.layout_lock_vi}`
    : "";
}

function updateVoiceLockPreview() {
  const el = $("voiceLockPreview");
  if (!el) return;
  const key = $("inpVoiceStyle").value || "female_north";
  const cfg = state.voiceStyles[key] || state.voiceStyles["female_north"];
  el.textContent = cfg && cfg.voice_lock_vi
    ? `🎙️ ${cfg.voice_lock_vi}`
    : "";
}

function readContinuityProfileFromUI() {
  const prevAssets = (state.project && state.project.continuity_profile && state.project.continuity_profile.reference_assets) || [];
  return {
    workflow_mode: $("inpFlowWorkflowMode") ? ($("inpFlowWorkflowMode").value || "ingredients_voice_ref") : "ingredients_voice_ref",
    voice_ref_name: $("inpVoiceRefName") ? ($("inpVoiceRefName").value.trim() || "GiongChinhReview") : "GiongChinhReview",
    voice_ref_status: $("inpVoiceRefStatus") ? ($("inpVoiceRefStatus").value || "unverified") : "unverified",
    variant_shade: $("inpVariantShade") ? $("inpVariantShade").value.trim() : "",
    packaging_details: $("inpPackagingDetails") ? $("inpPackagingDetails").value.trim() : "",
    label_logo_text: $("inpLabelLogoText") ? $("inpLabelLogoText").value.trim() : "",
    dimensions_scale: $("inpDimensionsScale") ? $("inpDimensionsScale").value.trim() : "",
    hand_style: $("inpHandStyle") ? $("inpHandStyle").value.trim() : "",
    reference_assets: prevAssets,
  };
}

function buildFlowCostHintText(flowModel, sceneCount, clipDur, aspectRatio) {
  const key = state.flowModels[flowModel] ? flowModel : "omni_flash";
  const n = Math.max(1, Number(sceneCount || 3));
  const dur = Math.max(1, Number(clipDur || 8));
  const ar = String(aspectRatio || "9:16").trim() || "9:16";
  const tail = "Hạn mức ngày không cộng dồn, giá có thể thay đổi — đọc số credit trên Flow trước khi tạo.";
  const unverifiedPrefix = `Dự án ${dur} giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo.`;
  const unverifiedTail = "Hạn mức ngày không cộng dồn, giá có thể thay đổi.";
  const isObserved8s = dur === 8 && ar === "9:16";

  if (key === "omni_flash") {
    if (isObserved8s) {
      return `Gợi ý Flow (${n}×8s, 9:16): đặt 720p, 8s, x1. Omni Flash ước tính ~24 cr/cảnh (~${24 * n} cr/${n} cảnh), x2 ~48 cr/2 kq (~${48 * n} cr/${n} cảnh); hỗ trợ Voices nếu tài khoản có. ${tail}`;
    }
    return `${unverifiedPrefix} Omni Flash (${n} cảnh, ${ar}, gợi ý 720p, x1): hỗ trợ Voices nếu tài khoản có. ${unverifiedTail}`;
  }
  if (key === "veo3_lite") {
    if (isObserved8s) {
      return `Gợi ý Flow (${n}×8s, 9:16): đặt 720p, 8s, x1. Veo 3.1 Lite tham khảo 10 cr/cảnh (~${10 * n} cr/${n} cảnh, thấp hơn Omni theo quan sát 17/12/2026, chưa kiểm chứng giọng/hình); hỗ trợ Frames to Video (4/6/8s) và Ingredients (8s). ${tail}`;
    }
    return `${unverifiedPrefix} Veo 3.1 Lite (${n} cảnh, ${ar}, gợi ý 720p, x1): hỗ trợ Frames to Video và Ingredients, chưa kiểm chứng giọng/hình. ${unverifiedTail}`;
  }
  if (isObserved8s) {
    return `Gợi ý Flow (${n}×8s, 9:16): đặt 720p, 8s, x1. Veo 3.1 Fast có tiếng, chỉ Ingredients ảnh (chưa có mốc credit cố định). ${tail}`;
  }
  return `${unverifiedPrefix} Veo 3.1 Fast (${n} cảnh, ${ar}, gợi ý 720p, x1): có tiếng, chỉ Ingredients ảnh. ${unverifiedTail}`;
}

function updateFlowModelCostHint() {
  const el = $("flowModelCostHint");
  if (!el) return;
  const key = ($("inpFlowModel") && $("inpFlowModel").value) || "omni_flash";
  const nScenes = ($("inpSceneCount") && $("inpSceneCount").value) || 3;
  const clipDur = ($("inpClipDuration") && $("inpClipDuration").value) || 8;
  const aspectRatio = ($("inpAspectRatio") && $("inpAspectRatio").value) || "9:16";
  el.textContent = buildFlowCostHintText(key, nScenes, clipDur, aspectRatio);
}

function updateContinuityPreview() {
  const el = $("continuityPreview");
  if (!el) return;
  const wfKey = $("inpFlowWorkflowMode") ? ($("inpFlowWorkflowMode").value || "ingredients_voice_ref") : "ingredients_voice_ref";
  const flowModel = $("inpFlowModel") ? ($("inpFlowModel").value || "omni_flash") : "omni_flash";
  const vStatus = $("inpVoiceRefStatus") ? ($("inpVoiceRefStatus").value || "unverified") : "unverified";
  const vStyle = $("inpVoiceStyle") ? ($("inpVoiceStyle").value || "female_north") : "female_north";
  const wfCfg = state.flowWorkflowModes[wfKey];
  let note = wfCfg ? wfCfg.guide_vi : "";
  if (wfKey === "ingredients_voice_ref" && vStyle === "no_speech") {
    note = "⚠️ Đang chọn Không lời thoại (no_speech): hệ thống tự tắt @Voice.";
  } else if (wfKey === "ingredients_voice_ref" && flowModel !== "omni_flash") {
    note = "⚠️ Veo 3.1 không hỗ trợ @Voice như Omni Flash — sẽ tự fallback sang Ingredients Ảnh #1 + Prompt Lock.";
  } else if (wfKey === "ingredients_voice_ref" && vStatus === "unavailable") {
    note = "ℹ️ Tài khoản chưa khả dụng Voices — đã chuyển sang Prompt-Only Ingredients (Ảnh #1).";
  }
  el.textContent = note ? `🔗 ${note}` : "";
}

function renderSpeechWarnings(scriptData) {
  const box = $("speechEstimateBox");
  if (!box) return;
  const msgs = [];
  if (Array.isArray(scriptData)) {
    scriptData.forEach((w) => {
      if (w) msgs.push(`⏱️ ${w}`);
    });
  } else if (scriptData && typeof scriptData === "object") {
    if (scriptData.voice_stale_reason) {
      msgs.push(`⚠️ ${scriptData.voice_stale_reason}`);
    }
    if (scriptData.continuity_stale_reason) {
      msgs.push(`⚠️ ${scriptData.continuity_stale_reason}`);
    }
    if (scriptData.clip_voice_mismatch_warning) {
      msgs.push(`🎧 ${scriptData.clip_voice_mismatch_warning}`);
    }
    if (scriptData.clip_continuity_mismatch_warning) {
      msgs.push(`🎞️ ${scriptData.clip_continuity_mismatch_warning}`);
    }
    if (Array.isArray(scriptData.speech_warnings)) {
      scriptData.speech_warnings.forEach((w) => {
        if (w) msgs.push(`⏱️ ${w}`);
      });
    }
  }
  if (!msgs.length) {
    box.classList.add("hidden");
    box.innerHTML = "";
    return;
  }
  box.classList.remove("hidden");
  box.innerHTML = msgs.map((m) => `<div>${m}</div>`).join("");
}

async function saveScenePromptFlow(projectId, sceneId, newPromptFlow) {
  const updated = await api(`/api/projects/${projectId}/scenes/${sceneId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt_flow: newPromptFlow }),
  });
  hydrateProjectToUI(updated);
  return updated;
}

async function flushEditedScenePrompts(projectId) {
  const scenes = (state.project && state.project.scenes) || [];
  if (typeof document === "undefined" || typeof document.querySelectorAll !== "function") {
    return;
  }
  const textareas = Array.from(document.querySelectorAll(".sc-pflow[data-scene-id]"));
  for (const el of textareas) {
    const sid = el.getAttribute("data-scene-id") || (el.dataset && el.dataset.sceneId) || "";
    const cur = scenes.find((x) => String(x.id) === String(sid));
    if (sid && cur && el.value !== (cur.prompt_flow || "")) {
      await saveScenePromptFlow(projectId, sid, el.value);
    }
  }
}

async function copyValidatedSceneFlow(sceneId, textareaValue, frameContinue = false) {
  if (!state.project) return false;
  try {
    const cur = ((state.project && state.project.scenes) || []).find((x) => String(x.id) === String(sceneId));
    let res;
    if (frameContinue) {
      res = await api(`/api/projects/${state.project.id}/validated-flow-prompts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          scene_id: String(sceneId),
          draft_prompt_flow: textareaValue !== undefined ? textareaValue : (cur ? cur.prompt_flow || "" : ""),
          frame_continue: true,
        }),
      });
    } else {
      if (cur && textareaValue !== undefined && textareaValue !== (cur.prompt_flow || "")) {
        await saveScenePromptFlow(state.project.id, sceneId, textareaValue);
      }
      res = await api(
        `/api/projects/${state.project.id}/validated-flow-prompts?scene_id=${encodeURIComponent(sceneId)}`
      );
    }
    await navigator.clipboard.writeText(res.prompt_flow);
    const label = frameContinue
      ? `Prompt nối cảnh Cảnh ${cur ? cur.scene_index : ""} (từ khung cuối cảnh trước)`
      : `Prompt Cảnh ${cur ? cur.scene_index : ""}`;
    showToast(`Đã kiểm khóa giọng & copy ${label}! Dán sang labs.google/fx/tools/flow nhé.`);
    return true;
  } catch (err) {
    showToast(`Không thể copy prompt: ${err.message}`, 5500);
    return false;
  }
}

async function copyAllValidatedFlow() {
  if (!state.project || !state.project.scenes || !state.project.scenes.length) return false;
  try {
    await flushEditedScenePrompts(state.project.id);
    const res = await api(`/api/projects/${state.project.id}/validated-flow-prompts`);
    await navigator.clipboard.writeText(res.copy_all_text);
    showToast("Đã kiểm khóa giọng & copy toàn bộ Prompt tất cả các cảnh!");
    return true;
  } catch (err) {
    showToast(`Không thể copy toàn bộ prompt: ${err.message}`, 5500);
    return false;
  }
}

async function downloadValidatedFlowPack(e) {
  if (e && typeof e.preventDefault === "function") e.preventDefault();
  if (!state.project) return false;
  try {
    await flushEditedScenePrompts(state.project.id);
    const res = await fetch(`/api/projects/${state.project.id}/export-flow-pack`);
    if (!res.ok) {
      let errText = `HTTP ${res.status}`;
      try {
        const data = await res.json();
        errText = data.detail || JSON.stringify(data);
      } catch {
        errText = await res.text();
      }
      throw new Error(errText);
    }
    const blob = await res.blob();
    if (typeof URL !== "undefined" && typeof URL.createObjectURL === "function" && typeof document !== "undefined") {
      const dlUrl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = dlUrl;
      a.download = `google_flow_workflow_${state.project.id}.txt`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(dlUrl);
    }
    showToast("Đã kiểm khóa giọng & tải bộ Prompt (.txt)!");
    return true;
  } catch (err) {
    showToast(`Không thể xuất file Workflow: ${err.message}`, 5500);
    return false;
  }
}

function formatPlannerSourceNotice(source) {
  if (typeof source !== "string") return "";
  const s = source.trim();
  if (!s) return "";
  if (s === "offline_fallback (no compatible model)") {
    return "Google chưa liệt kê model Flash-Lite phù hợp. Chưa gửi ảnh. Kịch bản dùng mẫu dự phòng.";
  }
  const catalog = /^offline_fallback \(models HTTP ([1-5]\d{2})\)$/.exec(s);
  if (catalog) {
    return "Không lấy được danh sách model Gemini (HTTP " + catalog[1] + "). Chưa gửi ảnh. Kịch bản dùng mẫu dự phòng.";
  }
  const model404 = /^offline_fallback \(HTTP 404 (gemini-[0-9]\.[0-9]-flash-lite)\)$/.exec(s);
  if (model404) {
    return "Gemini lỗi HTTP 404 khi tạo kịch bản với " + model404[1] + ". Đang dùng mẫu dự phòng.";
  }
  const httpMatch = /^offline_fallback \(HTTP (\d{3})\)$/.exec(s);
  if (httpMatch) {
    const code = Number(httpMatch[1]);
    if (code >= 100 && code <= 599) {
      return `Gemini lỗi HTTP ${code}. Kịch bản đang dùng mẫu dự phòng.`;
    }
  }
  if (s === "offline_fallback (HTTPStatusError)") {
    return "Gemini gặp lỗi HTTP. Bản cũ chưa lưu mã lỗi.";
  }
  const chosen = /^gemini_photo(?:_partial)?:(gemini-[0-9]\.[0-9]-flash-lite)$/.exec(s);
  const model = chosen ? " (" + chosen[1] + ")" : "";
  if (s.startsWith("gemini_photo:")) {
    return "Gemini" + model + " đã phân tích ảnh để viết mô tả và lời thoại. Hãy đối chiếu với ảnh gốc.";
  }
  if (s.startsWith("gemini_photo_partial:")) {
    return "Gemini" + model + " đã phân tích ảnh. Một phần lời thoại đang dùng mẫu dự phòng.";
  }
  if (s.startsWith("gemini:")) {
    return "Kịch bản được tạo bằng Gemini.";
  }
  if (s === "offline_template") {
    return "Kịch bản đang dùng mẫu offline có sẵn (chưa có phân tích ảnh từ Gemini).";
  }
  if (s.startsWith("offline")) {
    return "Kịch bản đang dùng mẫu dự phòng offline (chưa có phân tích ảnh từ Gemini).";
  }
  return "";
}

function hydrateProjectToUI(proj) {
  state.project = proj;
  $("inpCategory").value = proj.category || "food";
  $("inpPovSetting").value = proj.pov_setting || "auto";
  updatePovLockPreview();
  const voiceSel = $("inpVoiceStyle");
  const projVoice = proj.voice_style || "female_north";
  if (projVoice && !Array.from(voiceSel.options).some((o) => o.value === projVoice)) {
    const legacyCfg = state.voiceStyles[projVoice];
    const opt = document.createElement("option");
    opt.value = projVoice;
    opt.textContent = (legacyCfg && legacyCfg.label) || `${projVoice} (Dự án cũ)`;
    voiceSel.appendChild(opt);
  }
  voiceSel.value = projVoice;
  updateVoiceLockPreview();
  $("inpSceneCount").value = String(proj.scene_count || 3);
  $("inpClipDuration").value = String(proj.clip_duration_sec || 8);
  $("inpAspectRatio").value = proj.aspect_ratio || "9:16";
  $("inpFlowModel").value = proj.flow_model || "omni_flash";
  updateFlowModelCostHint();
  $("inpName").value = proj.name || "";
  $("inpBrand").value = proj.brand_name || "";
  $("inpPrice").value = proj.product_price_vnd || "";
  $("inpCommission").value = proj.commission_pct || 12;
  $("inpProps").value = proj.props_text || "";
  $("inpDeal").value = proj.deal_text || "";
  const cp = proj.continuity_profile || {};
  if ($("inpFlowWorkflowMode") && cp.workflow_mode) $("inpFlowWorkflowMode").value = cp.workflow_mode;
  if ($("inpVoiceRefName")) $("inpVoiceRefName").value = cp.voice_ref_name || "GiongChinhReview";
  if ($("inpVoiceRefStatus")) $("inpVoiceRefStatus").value = cp.voice_ref_status || "unverified";
  if ($("inpVariantShade")) $("inpVariantShade").value = cp.variant_shade || "";
  if ($("inpPackagingDetails")) $("inpPackagingDetails").value = cp.packaging_details || "";
  if ($("inpLabelLogoText")) $("inpLabelLogoText").value = cp.label_logo_text || "";
  if ($("inpDimensionsScale")) $("inpDimensionsScale").value = cp.dimensions_scale || "";
  if ($("inpHandStyle")) $("inpHandStyle").value = cp.hand_style || "";
  updateContinuityPreview();

  const cBanner = $("continuityGuideBanner");
  if (cBanner) {
    if (proj.scenes && proj.scenes.length) {
      const wfLabel = (state.flowWorkflowModes[cp.effective_workflow_mode] && state.flowWorkflowModes[cp.effective_workflow_mode].label) || cp.effective_workflow_mode || "";
      const anchorName = cp.primary_anchor_filename || "Chưa tải Ảnh gốc #1";
      const unv = Array.isArray(cp.unverified_fields) && cp.unverified_fields.length
        ? ` • <strong>Chưa xác minh:</strong> ${cp.unverified_fields.join(", ")}`
        : "";
      const fb = cp.workflow_fallback_reason ? ` • ⚠️ ${cp.workflow_fallback_reason}` : "";
      cBanner.innerHTML = `🔒 <strong>Khóa đồng nhất:</strong> Ảnh gốc #1 = <code>${anchorName}</code> • <strong>Workflow:</strong> ${wfLabel}${fb}${unv}`;
      cBanner.classList.remove("hidden");
    } else {
      cBanner.classList.add("hidden");
    }
  }

  state.selectedTier = proj.cost_tier || "google_flow_135k";
  renderTiers();
  renderMultiGallery();

  const sc = proj.script || {};
  $("inpVoiceVi").value = sc.voiceover_vi || "";
  $("inpVoiceEn").value = sc.voiceover_en || "";
  renderSpeechWarnings(sc);
  const pp = proj.posting_pack || {};
  $("outCaption").value = pp.caption || "";
  $("outPinnedComment").value = pp.pinned_comment || "";

  const dlFlow = $("btnDownloadFlowPack");
  if (proj.scenes && proj.scenes.length) {
    dlFlow.href = `/api/projects/${proj.id}/export-flow-pack`;
    dlFlow.classList.remove("hidden");
  } else {
    dlFlow.classList.add("hidden");
  }

  const isFlowProject = proj.cost_tier === "google_flow_135k" || proj.mode === "google_flow_135k";
  const savedAudioPrefs = (sc && sc.render_audio_prefs && typeof sc.render_audio_prefs === "object")
    ? sc.render_audio_prefs
    : null;
  if ($("inpVoiceChoice")) {
    $("inpVoiceChoice").value = (savedAudioPrefs && savedAudioPrefs.voice_option)
      ? savedAudioPrefs.voice_option
      : (isFlowProject ? "keep_clip_audio" : ($("inpVoiceChoice").value || "keep_clip_audio"));
  }
  if ($("inpBgmChoice")) {
    $("inpBgmChoice").value = (savedAudioPrefs && savedAudioPrefs.bgm_choice)
      ? savedAudioPrefs.bgm_choice
      : (isFlowProject ? "none" : "soft_tvc");
  }

  const bkBanner = $("backupProjectBanner");
  if (bkBanner) {
    const bkId = sc.last_backup_project_id || proj.backup_project_id || "";
    const bkName = sc.last_backup_project_name || proj.backup_project_name || bkId;
    if (bkId) {
      bkBanner.innerHTML = `💾 <strong>Bản sao bảo toàn media cũ:</strong> <code>${bkName}</code> (${bkId}) <button type="button" class="btn btn-ghost small-btn" id="btnOpenBackupProj">↗ Mở bản sao giữ clip cũ</button>`;
      bkBanner.classList.remove("hidden");
      const openBtn = $("btnOpenBackupProj");
      if (openBtn) {
        openBtn.onclick = async () => {
          try {
            const bkProj = await api(`/api/projects/${bkId}`);
            hydrateProjectToUI(bkProj);
            if ($("projectSelector")) $("projectSelector").value = bkId;
            showToast("Đã mở lại bản sao giữ clip cũ!");
          } catch (err) {
            showToast(err.message, 5000);
          }
        };
      }
    } else {
      bkBanner.classList.add("hidden");
      bkBanner.innerHTML = "";
    }
  }

  const plannerBanner = $("plannerStatusBanner");
  if (plannerBanner) {
    const notice = formatPlannerSourceNotice(sc.planner_source || "");
    if (notice) {
      plannerBanner.textContent = notice;
      plannerBanner.classList.remove("hidden");
    } else {
      plannerBanner.textContent = "";
      plannerBanner.classList.add("hidden");
    }
  }

  updatePreviewPlayer(proj, (state.previewMode === "draft" && proj.draft_video_url) ? "draft" : "final");

  renderScenesStep2();
  renderScenesStep3();
  runComplianceCheck();
  updateEstimates();
}

function updatePreviewPlayer(proj, preferMode = "final") {
  const player = $("finalVideoPlayer");
  const emptyBox = $("emptyFinalPreview");
  const dlFinal = $("btnDownloadFinal");
  const dlDraft = $("btnDownloadDraft");
  const btnFinal = $("btnPreviewFinal");
  const btnDraft = $("btnPreviewDraft");
  const badge = $("previewModeBadge");
  const info = $("finalVideoInfo");
  if (!player || !emptyBox || !dlFinal) return;

  const hasFinal = !!(proj && proj.output_video_url);
  const hasDraft = !!(proj && proj.draft_video_url);
  let active = null;
  if (preferMode === "draft" && hasDraft) active = "draft";
  else if (hasFinal && preferMode !== "draft") active = "final";
  else if (hasDraft) active = "draft";
  state.previewMode = active || "final";

  if (btnFinal) btnFinal.classList.toggle("hidden", !(hasFinal && active === "draft"));
  if (btnDraft) btnDraft.classList.toggle("hidden", !(hasDraft && active === "final"));
  if (dlDraft) {
    if (hasDraft) {
      dlDraft.href = proj.draft_video_url;
      dlDraft.classList.remove("hidden");
    } else {
      dlDraft.classList.add("hidden");
    }
  }
  if (hasFinal) {
    dlFinal.href = proj.output_video_url;
    dlFinal.classList.remove("hidden");
  } else {
    dlFinal.classList.add("hidden");
  }

  if (active === "draft") {
    player.src = `${proj.draft_video_url}?t=${Date.now()}`;
    emptyBox.classList.add("hidden");
    if (badge) {
      badge.textContent = "BẢN NHÁP (file riêng)";
      badge.className = "badge badge-amber";
    }
    if (info && !info.textContent.includes("BẢN NHÁP")) {
      info.textContent = hasFinal
        ? "Đang xem Bản nháp riêng (video đã xuất chính thức vẫn bảo toàn)"
        : "Đang xem Bản nháp riêng";
    }
  } else if (active === "final") {
    player.src = `${proj.output_video_url}?t=${Date.now()}`;
    emptyBox.classList.add("hidden");
    if (badge) {
      badge.textContent = "ĐÃ XUẤT VIDEO ✓";
      badge.className = "badge badge-green";
    }
    if (info) {
      info.textContent = `Đã xuất MP4 (chưa tự chứng nhận chất lượng — hãy xem/nghe trực tiếp) • Chi API: ${fmtVnd(proj.actual_cost_vnd)}`;
    }
  } else {
    player.removeAttribute("src");
    emptyBox.classList.remove("hidden");
    if (badge) badge.classList.add("hidden");
    if (info) info.textContent = "Chưa xuất video";
  }
}

function resolveStep2ScenePreview(proj, sc, scenes) {
  const prodUrls = (proj && proj.product_image_urls) || [];
  const cp = (proj && proj.continuity_profile) || {};
  const isFtv = (cp.effective_workflow_mode || cp.workflow_mode) === "frames_to_video";
  const idx = Number(sc.scene_index || 1);

  if (isFtv) {
    if (idx === 1) {
      const url1 = prodUrls[0] || sc.image_url || "";
      return {
        refBadge: "Khung đầu: Ảnh SP #1 (khớp tư thế & bố cục đầu)",
        previewUrls: url1 ? [{ url: url1, tag: "Ảnh SP #1" }] : [],
        emptyNote: "Chưa gắn Ảnh SP #1 (cần khớp tư thế và bố cục đầu).",
      };
    }
    const prevSc = (scenes || []).find((x) => Number(x.scene_index) === idx - 1);
    const hasPrevClip = Boolean(prevSc && prevSc.video_status === "done");
    const lastFrameUrl = hasPrevClip && proj && proj.id
      ? `/api/projects/${proj.id}/scenes/${prevSc.id}/last-frame`
      : "";
    return {
      refBadge: `Khung đầu: Tách khung cuối tốt từ Cảnh ${idx - 1}`,
      previewUrls: lastFrameUrl ? [{ url: lastFrameUrl, tag: `Khung cuối Cảnh ${idx - 1}` }] : [],
      emptyNote: `Chưa có khung cuối Cảnh ${idx - 1}. Nạp clip Cảnh ${idx - 1} ở Bước 3 rồi bấm "Tách ảnh cuối" để làm khung đầu (không dùng ảnh SP thay thế).`,
    };
  }

  const pf = String(sc.prompt_flow || "");
  const usesImg2 = prodUrls.length >= 2 && /(?:image\s*#2|ảnh\s*#2|\bto\s+#2\b)/i.test(pf);
  if (usesImg2) {
    return {
      refBadge: "Đính kèm Ảnh SP #1 + #2 (đúng thứ tự)",
      previewUrls: [
        { url: prodUrls[0], tag: "#1" },
        { url: prodUrls[1], tag: "#2" },
      ],
      emptyNote: "Chưa gắn ảnh sản phẩm.",
    };
  }
  const singleUrl = prodUrls[0] || sc.image_url || "";
  return {
    refBadge: "Đính kèm Ảnh SP #1",
    previewUrls: singleUrl ? [{ url: singleUrl, tag: "Ảnh SP #1" }] : [],
    emptyNote: "Chưa gắn Ảnh SP #1.",
  };
}

function renderScenesStep2() {
  const wrap = $("scenesStep2");
  const scenes = (state.project && state.project.scenes) || [];
  if (!scenes.length) {
    wrap.innerHTML = `<div class="muted">Chưa có kịch bản. Hãy bấm "Tạo Kịch Bản &amp; Xuất Bộ Prompt POV" ở Bước 1 trước.</div>`;
    return;
  }
  wrap.innerHTML = "";
  const bust = Date.now();
  scenes.forEach((sc) => {
    const card = document.createElement("div");
    card.className = "scene-card";
    const prev = resolveStep2ScenePreview(state.project, sc, scenes);
    const imgHtml = prev.previewUrls.length === 2
      ? `<div style="display:flex;gap:6px;width:100%;height:100%;">${prev.previewUrls.map((it) => `<div style="position:relative;flex:1;min-width:0;"><img src="${it.url}?t=${bust}" alt="${it.tag}" style="width:100%;height:100%;object-fit:cover;border-radius:6px;" /><span class="badge" style="position:absolute;top:4px;left:4px;font-size:11px;">${it.tag}</span></div>`).join("")}</div>`
      : prev.previewUrls.length === 1
        ? `<img src="${prev.previewUrls[0].url}?t=${bust}" alt="${prev.previewUrls[0].tag}" />`
        : `<div class="muted small" style="padding:12px;text-align:center;">${prev.emptyNote}</div>`;

    const cp = (state.project && state.project.continuity_profile) || {};
    const isFtvMode = (cp.effective_workflow_mode || cp.workflow_mode) === "frames_to_video";
    const refBadge = prev.refBadge;

    card.innerHTML = `
      <div class="row-between">
        <strong>${sc.role}</strong>
        <span class="badge ${sc.image_approved ? "badge-green" : "badge-amber"}">${sc.image_approved ? "Đã duyệt ✓" : "Chờ duyệt"}</span>
      </div>
      <div class="scene-media">${imgHtml}</div>
      <div class="flow-box">
        <div class="row-between">
          <strong class="small" style="color:#93c5fd;">Prompt chuẩn Google Flow • ${refBadge}</strong>
          <div class="row-gap">
            <button class="btn btn-primary small-btn btn-copy-flow">📋 Copy</button>
            ${Number(sc.scene_index) >= 2 && !isFtvMode ? `<button class="btn btn-secondary small-btn btn-copy-frame-continue" title="Copy nối cảnh dùng khung cuối cảnh trước làm Start Frame (không gọi Ảnh #1/#2)">🔗 Copy nối cảnh</button>` : ""}
          </div>
        </div>
        <textarea class="sc-pflow" data-scene-id="${sc.id}" rows="4">${sc.prompt_flow || ""}</textarea>
      </div>
      <label>Chữ hiện trên màn hình (Tiếng Việt)
        <input type="text" class="sc-cap" value="${(sc.caption_vi || "").replace(/"/g, "&quot;")}" />
      </label>
      <label>Prompt tạo ảnh Runware (tuỳ chọn)
        <textarea class="sc-pimg" rows="2">${sc.prompt_image || ""}</textarea>
      </label>
      <div class="row-gap">
        <button class="btn btn-secondary small-btn btn-gen-img">🖼 Tạo ảnh AI</button>
        <label class="btn btn-ghost small-btn">📤 Tải ảnh lên (0đ)
          <input type="file" class="inp-up-img" accept="image/*" hidden />
        </label>
        <button class="btn btn-primary small-btn btn-approve-img">${sc.image_approved ? "✓ Đã duyệt" : "Duyệt ảnh ✓"}</button>
      </div>
    `;

    const copyFlowBtn = card.querySelector(".btn-copy-flow");
    const copyFrameBtn = card.querySelector(".btn-copy-frame-continue");
    const pflowEl = card.querySelector(".sc-pflow");
    let skipNextDraftSave = false;
    copyFlowBtn.onclick = async () => {
      await copyValidatedSceneFlow(sc.id, pflowEl.value, false);
    };
    if (copyFrameBtn) {
      const markSkipSave = () => { skipNextDraftSave = true; };
      copyFrameBtn.addEventListener("pointerdown", markSkipSave);
      copyFrameBtn.addEventListener("mousedown", markSkipSave);
      copyFrameBtn.onclick = async () => {
        skipNextDraftSave = false;
        await copyValidatedSceneFlow(sc.id, pflowEl.value, true);
      };
    }
    pflowEl.addEventListener("change", async () => {
      if (skipNextDraftSave) {
        skipNextDraftSave = false;
        return;
      }
      try {
        await saveScenePromptFlow(state.project.id, sc.id, pflowEl.value);
        showToast(`Đã lưu Prompt Cảnh ${sc.scene_index} (khớp khóa giọng ✓)`);
      } catch (err) {
        showToast(`Chỉnh sửa Cảnh ${sc.scene_index} bị từ chối: ${err.message}`, 5500);
      }
    });

    const capEl = card.querySelector(".sc-cap");
    capEl.addEventListener("change", async () => {
      const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ caption_vi: capEl.value }),
      });
      hydrateProjectToUI(updated);
    });

    const pimgEl = card.querySelector(".sc-pimg");
    pimgEl.addEventListener("change", async () => {
      await api(`/api/projects/${state.project.id}/scenes/${sc.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt_image: pimgEl.value }),
      });
    });

    card.querySelector(".btn-gen-img").onclick = async (e) => {
      const btn = e.currentTarget;
      btn.disabled = true;
      btn.textContent = "Đang vẽ...";
      try {
        await api(`/api/projects/${state.project.id}/scenes/${sc.id}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ prompt_image: pimgEl.value }),
        });
        const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}/generate-image`, { method: "POST" });
        hydrateProjectToUI(updated);
        refreshGlobalStats();
        showToast(`Đã tạo xong ảnh Cảnh ${sc.scene_index}!`);
      } catch (err) {
        showToast(err.message, 5000);
      } finally {
        btn.disabled = false;
        btn.textContent = "🖼 Tạo ảnh AI";
      }
    };

    card.querySelector(".inp-up-img").addEventListener("change", async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const fd = new FormData();
      fd.append("file", file);
      const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}/upload-image`, {
        method: "POST",
        body: fd,
      });
      hydrateProjectToUI(updated);
      showToast(`Đã tải ảnh Cảnh ${sc.scene_index} (0đ)!`);
    });

    card.querySelector(".btn-approve-img").onclick = async () => {
      const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image_approved: 1 }),
      });
      hydrateProjectToUI(updated);
    };

    wrap.appendChild(card);
  });
}

function renderScenesStep3() {
  const wrap = $("scenesStep3");
  const scenes = (state.project && state.project.scenes) || [];
  if (!scenes.length) {
    wrap.innerHTML = `<div class="muted">Chưa có cảnh nào.</div>`;
    return;
  }
  wrap.innerHTML = "";
  scenes.forEach((sc) => {
    const modeBadges = {
      ai_video: "Runware AI Video (trả phí)",
      ken_burns_0d: "Ken Burns Zoom (0đ) hoặc Nạp clip Flow",
      reverse_scene1: "Tua ngược Cảnh 1 (0đ)",
    };
    const card = document.createElement("div");
    card.className = "scene-card";
    const mediaHtml = sc.video_url
      ? `<video src="${sc.video_url}?t=${Date.now()}" controls playsinline></video>`
      : (sc.image_url ? `<img src="${sc.image_url}?t=${Date.now()}" />` : `<div class="muted small">Chưa có clip</div>`);

    card.innerHTML = `
      <div class="row-between">
        <strong>Cảnh ${sc.scene_index} (${sc.duration_sec}s)</strong>
        <span class="badge ${sc.video_status === "done" ? "badge-green" : "badge-amber"}">${sc.video_status === "done" ? "Xong ✓" : sc.video_status}</span>
      </div>
      <div class="muted small">${modeBadges[sc.render_mode] || sc.render_mode} • Đã chi: <strong>${fmtVnd(sc.cost_vnd)}</strong></div>
      <div class="scene-media">${mediaHtml}</div>
      <label>Chế độ render nếu chưa nạp clip ngoài
        <select class="sc-rmode">
          <option value="ken_burns_0d" ${sc.render_mode === "ken_burns_0d" ? "selected" : ""}>Ảnh động Ken Burns (0đ)</option>
          <option value="ai_video" ${sc.render_mode === "ai_video" ? "selected" : ""}>Render AI Video (Runware)</option>
          <option value="reverse_scene1" ${sc.render_mode === "reverse_scene1" ? "selected" : ""}>Tua ngược Cảnh 1 (0đ)</option>
        </select>
      </label>
      <div class="row-gap">
        <label class="btn btn-primary small-btn">📤 Nạp / Thay clip Flow
          <input type="file" class="inp-up-vid" accept="video/*" hidden />
        </label>
        <button class="btn btn-secondary small-btn btn-render-sc">▶ Render tự động</button>
        ${sc.video_url
          ? `<a class="btn btn-secondary small-btn" href="/api/projects/${state.project.id}/scenes/${sc.id}/last-frame?t=${Date.now()}" download="scene_${sc.scene_index}_last_frame.png" title="Tách đúng khung hình cuối 1080×1920 để nạp làm ảnh đầu Cảnh ${sc.scene_index + 1} trên Google Flow (Frames to Video)">${sc.scene_index < scenes.length ? `📸 Tách ảnh cuối (→ Cảnh ${sc.scene_index + 1})` : "📸 Tách ảnh cuối"}</a>`
          : ""}
      </div>
      <details class="review-optional mt-8" style="border-top:1px dashed rgba(255,255,255,0.12);padding-top:8px;">
        <summary class="row-between muted small" style="cursor:pointer;list-style:none;">
          <span>📝 Ghi chú kiểm tra thủ công (tùy chọn — không chặn xuất)</span>
          ${(sc.clip_review && sc.clip_review.decision === "approved")
            ? `<span class="badge badge-green">Đã ghi nhận đạt</span>`
            : ((sc.clip_review && sc.clip_review.decision === "replace_needed")
              ? `<span class="badge badge-amber">Cần thay clip</span>`
              : (sc.clip_review && sc.clip_review.stale ? `<span class="badge badge-amber">Cũ</span>` : ""))}
        </summary>
        <div class="mt-8">
          ${(sc.clip_review && sc.clip_review.stale && sc.clip_review.stale_reason) ? `<div class="small" style="color:#f59e0b;margin-bottom:4px;">⚠️ ${sc.clip_review.stale_reason}</div>` : ""}
          <div class="small muted" style="display:grid;grid-template-columns:1fr 1fr;gap:4px;">
            <label><input type="checkbox" class="rv-chk" data-k="product_match" ${(sc.clip_review && sc.clip_review.product_match) ? "checked" : ""} /> Đúng SP Ảnh #1</label>
            <label><input type="checkbox" class="rv-chk" data-k="logo_color_match" ${(sc.clip_review && sc.clip_review.logo_color_match) ? "checked" : ""} /> Đúng logo/màu</label>
            <label><input type="checkbox" class="rv-chk" data-k="hands_bg_match" ${(sc.clip_review && sc.clip_review.hands_bg_match) ? "checked" : ""} /> Đúng tay &amp; nền</label>
            <label><input type="checkbox" class="rv-chk" data-k="voice_match" ${(sc.clip_review && sc.clip_review.voice_match) ? "checked" : ""} /> Đúng giọng đọc</label>
            <label style="grid-column:1 / -1;"><input type="checkbox" class="rv-chk" data-k="motion_continuity_match" ${(sc.clip_review && sc.clip_review.motion_continuity_match) ? "checked" : ""} /> Không mở/bôi/cắt lặp lại</label>
          </div>
          <div class="form-grid compact mt-4">
            <select class="rv-dec">
              <option value="pending" ${(!sc.clip_review || sc.clip_review.decision === "pending") ? "selected" : ""}>Chờ duyệt</option>
              <option value="approved" ${(sc.clip_review && sc.clip_review.decision === "approved") ? "selected" : ""}>Đạt — Giữ clip này ✓</option>
              <option value="replace_needed" ${(sc.clip_review && sc.clip_review.decision === "replace_needed") ? "selected" : ""}>Cần tạo &amp; nạp lại riêng cảnh này</option>
            </select>
            <input type="text" class="rv-note" value="${String((sc.clip_review && sc.clip_review.notes) || "").replace(/"/g, "&quot;")}" placeholder="Ghi chú lỗi nếu cần thay..." />
          </div>
          <button type="button" class="btn btn-ghost small-btn mt-4 btn-save-review">💾 Lưu ghi chú Cảnh ${sc.scene_index}</button>
        </div>
      </details>
    `;

    card.querySelector(".btn-save-review").onclick = async () => {
      const payload = {
        decision: card.querySelector(".rv-dec").value,
        notes: card.querySelector(".rv-note").value.trim(),
      };
      card.querySelectorAll(".rv-chk").forEach((el) => {
        payload[el.dataset.k] = !!el.checked;
      });
      try {
        const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}/clip-review`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        hydrateProjectToUI(updated);
        showToast(`Đã lưu kiểm tra Cảnh ${sc.scene_index}!`);
      } catch (err) {
        showToast(err.message, 5500);
      }
    };

    card.querySelector(".sc-rmode").addEventListener("change", async (e) => {
      const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ render_mode: e.target.value }),
      });
      hydrateProjectToUI(updated);
    });
    card.querySelector(".btn-render-sc").onclick = async (e) => {
      const btn = e.currentTarget;
      btn.disabled = true;
      btn.textContent = "Đang render...";
      try {
        const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}/generate-video`, { method: "POST" });
        hydrateProjectToUI(updated);
        refreshGlobalStats();
        refreshProjectList();
        showToast(`Xong Cảnh ${sc.scene_index}!`);
      } catch (err) {
        showToast(err.message, 5500);
      } finally {
        btn.disabled = false;
        btn.textContent = "▶ Render tự động";
      }
    };
    card.querySelector(".inp-up-vid").addEventListener("change", async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const fd = new FormData();
      fd.append("file", file);
      showToast(`Đang chuẩn hóa & giữ âm thanh gốc Cảnh ${sc.scene_index}...`);
      const updated = await api(`/api/projects/${state.project.id}/scenes/${sc.id}/upload-video`, {
        method: "POST",
        body: fd,
      });
      hydrateProjectToUI(updated);
      showToast(`Đã nạp clip Cảnh ${sc.scene_index} (0đ, giữ nguyên tiếng gốc)!`);
    });
    wrap.appendChild(card);
  });
}

async function ensureProjectSaved() {
  const mode = state.selectedTier === "mixed_pipeline"
    ? "mixed_pipeline"
    : (state.selectedTier === "zero_cost" ? "zero_cost" : (state.selectedTier === "google_flow_135k" ? "google_flow_135k" : "anua_tvc"));
  const payload = {
    name: $("inpName").value.trim() || "Sản phẩm POV mới",
    brand_name: $("inpBrand").value.trim() || "Brand",
    category: $("inpCategory").value,
    pov_setting: $("inpPovSetting").value,
    voice_style: $("inpVoiceStyle").value,
    scene_count: Number($("inpSceneCount").value || 3),
    clip_duration_sec: Number($("inpClipDuration").value || 8),
    aspect_ratio: $("inpAspectRatio").value || "9:16",
    flow_model: $("inpFlowModel").value || "omni_flash",
    mode,
    cost_tier: state.selectedTier,
    product_price_vnd: Number($("inpPrice").value || 0),
    commission_pct: Number($("inpCommission").value || 12),
    theme_color: "sky",
    props_text: $("inpProps").value.trim(),
    deal_text: $("inpDeal").value.trim(),
    continuity_profile: readContinuityProfileFromUI(),
  };

  let proj;
  if (!state.project) {
    proj = await api("/api/projects", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  } else {
    proj = await api(`/api/projects/${state.project.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  }

  if (state.pendingFiles.length) {
    const fd = new FormData();
    state.pendingFiles.slice(0, 6).forEach((f) => fd.append("files", f));
    proj = await api(`/api/projects/${proj.id}/upload-products`, { method: "POST", body: fd });
    state.pendingFiles = [];
  }
  state.project = proj;
  return proj;
}

async function init() {
  const health = await api("/api/health");
  state.categories = health.categories || {};
  state.povSettings = health.pov_settings || {};
  state.voiceStyles = health.voice_styles || {};
  state.flowModels = health.flow_models || {};
  state.flowCostGuidance = health.flow_cost_guidance_vi || "";
  state.flowWorkflowModes = health.flow_workflow_modes || {};
  state.referenceAssetRoles = health.reference_asset_roles || {};
  state.clipReviewChecklist = health.clip_review_checklist || [];
  state.tiers = health.cost_tiers || {};

  populateSelects();
  renderTiers();
  renderMultiGallery();
  await updateEstimates();
  await refreshGlobalStats();
  await refreshProjectList();

  $("inpCategory").onchange = (e) => {
    const cat = state.categories[e.target.value];
    if (!cat || state.project) return;
    $("inpName").value = cat.example_name;
    $("inpProps").value = cat.example_props;
    $("inpDeal").value = cat.example_deal;
    showToast(`Đã nạp mẫu POV ngành: ${cat.label}`);
  };

  ["inpSceneCount", "inpClipDuration", "inpAspectRatio"].forEach((id) => {
    $(id).addEventListener("change", () => {
      updateFlowModelCostHint();
      updateEstimates();
    });
  });
  const syncProjectContinuityIfExists = async () => {
    updateFlowModelCostHint();
    updateContinuityPreview();
    updatePovLockPreview();
    if (!state.project) return;
    try {
      const updated = await api(`/api/projects/${state.project.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          pov_setting: $("inpPovSetting").value,
          flow_model: $("inpFlowModel").value || "omni_flash",
          continuity_profile: readContinuityProfileFromUI(),
        }),
      });
      hydrateProjectToUI(updated);
    } catch (err) {
      showToast(err.message, 5000);
    }
  };
  ["inpFlowModel", "inpFlowWorkflowMode", "inpVoiceRefStatus", "inpVoiceRefName", "inpPovSetting"].forEach((id) => {
    if ($(id)) $(id).addEventListener("change", syncProjectContinuityIfExists);
  });
  $("inpVoiceStyle").addEventListener("change", async () => {
    updateVoiceLockPreview();
    updateContinuityPreview();
    if (state.project) {
      try {
        const updated = await api(`/api/projects/${state.project.id}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ voice_style: $("inpVoiceStyle").value }),
        });
        hydrateProjectToUI(updated);
      } catch (err) {
        showToast(err.message, 5000);
      }
    }
  });

  document.querySelectorAll(".step-tab").forEach((b) => {
    b.onclick = () => switchStep(b.dataset.step);
  });

  ["inpPrice", "inpCommission", "winPain", "winVisual"].forEach((id) => {
    $(id).addEventListener("input", updateEstimates);
  });

  ["inpVoiceVi", "inpDeal", "outCaption", "outPinnedComment"].forEach((id) => {
    $(id).addEventListener("input", runComplianceCheck);
  });

  $("productFileInput").onchange = async (e) => {
    const files = Array.from(e.target.files || []);
    e.target.value = "";
    if (!files.length) return;
    if (state.project) {
      const fd = new FormData();
      files.forEach((f) => fd.append("files", f));
      const updated = await api(`/api/projects/${state.project.id}/upload-products`, { method: "POST", body: fd });
      hydrateProjectToUI(updated);
      showToast(`Đã thêm ${files.length} ảnh vào danh sách sản phẩm!`);
    } else {
      state.pendingFiles = [...state.pendingFiles, ...files].slice(0, 6);
      renderMultiGallery();
      showToast(`Đã chọn ${state.pendingFiles.length} ảnh sản phẩm!`);
    }
  };

  $("btnGeneratePlan").onclick = async () => {
    const btn = $("btnGeneratePlan");
    btn.disabled = true;
    btn.textContent = "Đang viết kịch bản & Prompt POV...";
    const offlineOnly = Boolean($("chkPlanOfflineOnly") && $("chkPlanOfflineOnly").checked);
    try {
      const proj = await ensureProjectSaved();
      let planned;
      try {
        planned = await api(`/api/projects/${proj.id}/generate-plan`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ offline_only: offlineOnly }),
        });
      } catch (err) {
        if (err.status === 409 && (typeof confirm !== "function" || confirm(`${err.message}\n\nBạn có muốn hệ thống TỰ ĐỘNG SAO LƯU dự án cũ (giữ toàn bộ clip/ảnh) rồi tạo kịch bản mới không?`))) {
          planned = await api(`/api/projects/${proj.id}/generate-plan`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              offline_only: offlineOnly,
              allow_structural_reset: true,
              preserve_backup_project: true,
            }),
          });
        } else {
          throw err;
        }
      }
      hydrateProjectToUI(planned);
      await refreshProjectList();
      switchStep(2);
      const status = formatPlannerSourceNotice(planned.script?.planner_source || "") || "Đã tạo kịch bản.";
      showToast((planned.backup_project_id ? "Đã sao lưu dự án cũ. " : "") + status, 6000);
    } catch (err) {
      showToast(err.message, 6000);
    } finally {
      btn.disabled = false;
      btn.textContent = "✨ Tạo Kịch Bản & Xuất Bộ Prompt POV →";
    }
  };

  $("btnCopyAllFlow").onclick = copyAllValidatedFlow;
  if ($("btnDownloadFlowPack")) {
    $("btnDownloadFlowPack").onclick = downloadValidatedFlowPack;
  }

  $("btnRenderAllScenes").onclick = async () => {
    if (!state.project) return;
    for (const sc of state.project.scenes) {
      const fresh = state.project.scenes.find((x) => x.id === sc.id);
      if (!fresh || fresh.video_status === "done") continue;
      try {
        showToast(`Đang render Cảnh ${fresh.scene_index}...`);
        const updated = await api(`/api/projects/${state.project.id}/scenes/${fresh.id}/generate-video`, { method: "POST" });
        hydrateProjectToUI(updated);
      } catch (err) {
        showToast(`Cảnh ${fresh.scene_index}: ${err.message}`, 5500);
        break;
      }
    }
    refreshGlobalStats();
    refreshProjectList();
  };

  $("btnGoStep3").onclick = () => switchStep(3);
  $("btnGoStep4").onclick = () => switchStep(4);

  const persistAudioPrefsIfProject = async () => {
    if (!state.project) return;
    const nextPrefs = {
      voice_option: $("inpVoiceChoice") ? ($("inpVoiceChoice").value || "keep_clip_audio") : "keep_clip_audio",
      bgm_choice: $("inpBgmChoice") ? ($("inpBgmChoice").value || "none") : "none",
    };
    const nextScript = { ...(state.project.script || {}), render_audio_prefs: nextPrefs };
    try {
      const updated = await api(`/api/projects/${state.project.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ script: nextScript }),
      });
      state.project = updated;
    } catch (err) {
      showToast(err.message, 5000);
    }
  };
  if ($("inpVoiceChoice")) $("inpVoiceChoice").addEventListener("change", persistAudioPrefsIfProject);
  if ($("inpBgmChoice")) $("inpBgmChoice").addEventListener("change", persistAudioPrefsIfProject);

  $("bgmFileInput").onchange = async (e) => {
    if (!state.project) return showToast("Hãy tạo dự án ở Bước 1 trước.");
    const file = e.target.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    await api(`/api/projects/${state.project.id}/upload-bgm`, { method: "POST", body: fd });
    $("inpBgmChoice").value = "custom";
    await persistAudioPrefsIfProject();
    showToast("Đã tải nhạc nền riêng thành công!");
  };

  const runRenderOrDraft = async (isDraft) => {
    if (!state.project || state.isRendering) return;
    const btnFinal = $("btnRenderFinal");
    const btnDraft = $("btnRenderDraft");
    const btn = isDraft ? btnDraft : btnFinal;
    if (!btn) return;
    const prevLabel = btn.textContent;
    state.isRendering = true;
    if (btnFinal) btnFinal.disabled = true;
    if (btnDraft) btnDraft.disabled = true;
    btn.textContent = isDraft ? "Đang ghép bản nháp riêng..." : "Đang ghép video 9:16 + âm thanh (0đ)...";
    try {
      const voiceOpt = $("inpVoiceChoice").value;
      const voText = voiceOpt.startsWith("en-") ? $("inpVoiceEn").value : $("inpVoiceVi").value;
      const updated = await api(`/api/projects/${state.project.id}/render-final`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          voice_option: voiceOpt,
          voice_text: voText,
          bgm_choice: $("inpBgmChoice").value,
          anti_duplicate: $("chkAntiDup").checked,
          keep_clip_audio: voiceOpt === "keep_clip_audio",
          burn_captions: $("chkBurnCaptions") ? $("chkBurnCaptions").checked : true,
          is_draft: !!isDraft,
        }),
      });
      state.previewMode = isDraft ? "draft" : "final";
      hydrateProjectToUI(updated);
      updatePreviewPlayer(updated, isDraft ? "draft" : "final");
      refreshProjectList();
      const p = updated.final_probe || {};
      const ar = updated.audio_report || {};
      const reportBox = $("audioReportBox");
      reportBox.classList.remove("hidden", "warn");
      const allWarns = [
        ...(Array.isArray(updated.timeline_warnings) ? updated.timeline_warnings : []),
        ...(Array.isArray(updated.review_warnings) ? updated.review_warnings : []),
      ];
      if (!ar.keep_clip_audio && voiceOpt !== "none" && !ar.voiceover_ok) {
        reportBox.classList.add("warn");
        reportBox.textContent = `⚠️ Giọng đọc Edge-TTS gặp lỗi mạng (${ar.voiceover_reason}) nên video chỉ có nhạc nền (${ar.final_mean_db} dB).`;
      } else {
        const voStatus = ar.keep_clip_audio
          ? "Giữ giọng nói gốc trong clip ✓"
          : (ar.voiceover_ok ? `Giọng đọc Edge-TTS ✓ (${Math.round((ar.voiceover_bytes || 0) / 1024)} KB)` : "Chỉ nhạc nền");
        const warns = allWarns.length ? ` • ⚠️ ${allWarns.join(" | ")}` : "";
        if (warns || isDraft) reportBox.classList.add("warn");
        const prefix = isDraft ? "👁 BẢN NHÁP RIÊNG • " : "";
        reportBox.textContent = `${prefix}🔊 ${voStatus} • Âm lượng trung bình: ${ar.final_mean_db ?? "?"} dB (${p.video_frames ?? "?"} frames)${warns}`;
      }
      if (isDraft && updated.draft_video_url) {
        $("finalVideoInfo").textContent = `BẢN NHÁP • ${p.width}×${p.height} • ${p.duration}s (video chính thức vẫn bảo toàn)`;
        showToast("Đã ghép xong bản nháp riêng!");
      } else {
        $("finalVideoInfo").textContent = `Đã xuất ${p.width}×${p.height} • ${p.duration}s (hãy xem/nghe kiểm chất lượng) • Chi API: ${fmtVnd(updated.actual_cost_vnd)}`;
        showToast("Đã xuất video 9:16! Hãy xem trước và tải MP4 ngay.");
      }
    } catch (err) {
      showToast(err.message, 6000);
    } finally {
      state.isRendering = false;
      if (btnFinal) btnFinal.disabled = false;
      if (btnDraft) btnDraft.disabled = false;
      btn.textContent = prevLabel;
    }
  };

  $("btnRenderFinal").onclick = () => runRenderOrDraft(false);
  if ($("btnRenderDraft")) {
    $("btnRenderDraft").onclick = () => runRenderOrDraft(true);
  }
  if ($("btnPreviewFinal")) {
    $("btnPreviewFinal").onclick = () => state.project && updatePreviewPlayer(state.project, "final");
  }
  if ($("btnPreviewDraft")) {
    $("btnPreviewDraft").onclick = () => state.project && updatePreviewPlayer(state.project, "draft");
  }

  $("chkSafeZone").onchange = (e) => {
    $("safeZoneOverlay").classList.toggle("hidden", !e.target.checked);
  };

  $("btnCopyCaption").onclick = () => {
    navigator.clipboard.writeText($("outCaption").value);
    showToast("Đã copy Caption!");
  };
  $("btnCopyComment").onclick = () => {
    navigator.clipboard.writeText($("outPinnedComment").value);
    showToast("Đã copy Bình luận ghim!");
  };

  $("projectSelector").onchange = async (e) => {
    if (!e.target.value) {
      state.project = null;
      state.pendingFiles = [];
      $("inpPrice").value = "";
      updateEstimates();
      if ($("inpVoiceChoice")) $("inpVoiceChoice").value = "keep_clip_audio";
      if ($("inpBgmChoice")) $("inpBgmChoice").value = "none";
      renderMultiGallery();
      switchStep(1);
      return;
    }
    const proj = await api(`/api/projects/${e.target.value}`);
    hydrateProjectToUI(proj);
    showToast(`Đã mở lại dự án: ${proj.name}`);
  };
  $("btnNewProject").onclick = () => {
    state.project = null;
    state.pendingFiles = [];
    $("inpPrice").value = "";
    updateEstimates();
    if ($("inpVoiceChoice")) $("inpVoiceChoice").value = "keep_clip_audio";
    if ($("inpBgmChoice")) $("inpBgmChoice").value = "none";
    renderMultiGallery();
    $("projectSelector").value = "";
    switchStep(1);
    showToast("Sẵn sàng tạo dự án POV mới!");
  };

  // Settings Modal
  $("btnOpenSettings").onclick = async () => {
    const s = await api("/api/settings");
    $("statusRunware").textContent = s.has_runware_api_key ? `(Đã lưu: ${s.runware_api_key_masked})` : "(Chưa có)";
    $("statusGemini").textContent = s.has_gemini_api_key ? `(Đã lưu: ${s.gemini_api_key_masked})` : "(Chưa có)";
    $("statusPexels").textContent = s.has_pexels_api_key ? `(Đã lưu: ${s.pexels_api_key_masked})` : "(Chưa có)";
    $("setImgModel").value = s.runware_image_model || "bfl:flux@3-image-klein";
    $("setVidLite").value = s.runware_video_model_lite || "minimax:4@1";
    $("setVidStd").value = s.runware_video_model_standard || "alibaba:wan@2.2";
    $("setRate").value = s.usd_vnd_rate || 25500;
    $("settingsModal").classList.remove("hidden");
  };
  $("btnCloseSettings").onclick = () => $("settingsModal").classList.add("hidden");
  $("btnSaveSettings").onclick = async () => {
    const payload = {
      runware_image_model: $("setImgModel").value.trim(),
      runware_video_model_lite: $("setVidLite").value.trim(),
      runware_video_model_standard: $("setVidStd").value.trim(),
      usd_vnd_rate: Number($("setRate").value || 25500),
    };
    if ($("setRunwareKey").value.trim()) payload.runware_api_key = $("setRunwareKey").value.trim();
    if ($("setGeminiKey").value.trim()) payload.gemini_api_key = $("setGeminiKey").value.trim();
    if ($("setPexelsKey").value.trim()) payload.pexels_api_key = $("setPexelsKey").value.trim();
    await api("/api/settings", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("setRunwareKey").value = "";
    $("setGeminiKey").value = "";
    $("setPexelsKey").value = "";
    $("settingsModal").classList.add("hidden");
    updateEstimates();
    showToast("Đã lưu cài đặt API thành công!");
  };

  // Pexels Modal
  $("btnOpenPexels").onclick = () => {
    const sel = $("pexelsTargetScene");
    sel.innerHTML = "";
    ((state.project && state.project.scenes) || []).forEach((s) => {
      const opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = `Gắn vào Cảnh ${s.scene_index}`;
      sel.appendChild(opt);
    });
    $("pexelsModal").classList.remove("hidden");
  };
  $("btnClosePexels").onclick = () => $("pexelsModal").classList.add("hidden");
  $("btnSearchPexels").onclick = async () => {
    const q = encodeURIComponent($("pexelsQuery").value.trim() || "food dessert");
    const res = await api(`/api/stock/search?q=${q}`);
    const grid = $("pexelsResults");
    if (!res.videos.length) {
      grid.innerHTML = `<div class="muted">${res.note || "Không tìm thấy clip."}</div>`;
      return;
    }
    grid.innerHTML = "";
    res.videos.forEach((v) => {
      const item = document.createElement("div");
      item.className = "pexels-item";
      item.innerHTML = `
        <img src="${v.image}" />
        <div class="small muted mt-8">${v.duration}s (${v.width}×${v.height})</div>
        <button class="btn btn-primary small-btn mt-8 full-btn">Dùng clip này (0đ)</button>
      `;
      item.querySelector("button").onclick = async () => {
        const sid = $("pexelsTargetScene").value;
        if (!state.project || !sid) return;
        const updated = await api(
          `/api/projects/${state.project.id}/scenes/${sid}/import-stock?url=${encodeURIComponent(v.download_url)}`,
          { method: "POST" }
        );
        hydrateProjectToUI(updated);
        $("pexelsModal").classList.add("hidden");
        showToast("Đã nhập clip Pexels 0đ thành công!");
      };
      grid.appendChild(item);
    });
  };
}

if (typeof window !== "undefined" && typeof document !== "undefined" && document.getElementById("btnGeneratePlan")) {
  init().catch((err) => showToast("Lỗi khởi tạo: " + err.message, 6000));
}
