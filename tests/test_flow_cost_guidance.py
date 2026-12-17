"""Offline regression tests for TASK-008: Flow model cost guidance, Omni vs Lite prompts, and quota/native-audio resilience."""

from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, main  # noqa: E402
from app.intelligence import (  # noqa: E402
    FLOW_COST_GUIDANCE_VI,
    FLOW_MODELS,
    _extract_dialogue_line,
    build_flow_cost_guidance_vi,
    estimate_speech_duration_vi,
)


def _setup_client(tmp_path: Path, monkeypatch) -> TestClient:
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()
    return TestClient(main.app)


def _png_bytes(color: str = "pink") -> bytes:
    img = Image.new("RGB", (64, 64), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_small_mp4(dest: Path, freq: int = 440, duration: float = 8.0) -> None:
    import imageio_ffmpeg

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ff,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=#336699:s=320x568:r=24:d={duration}",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency={freq}:sample_rate=44100:duration={duration}",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-shortest",
            str(dest),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def test_1_flow_model_labels_and_cost_guidance_honesty(tmp_path: Path, monkeypatch) -> None:
    """Omni is NOT labeled cheapest; labels stay short without repeating credit figures; guidance matches 3x8s Omni default and persisted model choices remain untouched."""
    omni_label = FLOW_MODELS["omni_flash"]["label"].lower()
    lite_label = FLOW_MODELS["veo3_lite"]["label"].lower()
    assert "tiết kiệm credit nhất" not in omni_label
    assert "rẻ nhất" not in omni_label
    for price_tok in ("24 cr", "48 cr", "72 cr", "144 cr"):
        assert price_tok not in omni_label

    assert "chi phí thấp hơn" in lite_label and "chưa kiểm chứng" in lite_label
    for price_tok in ("10 cr", "30 cr"):
        assert price_tok not in lite_label

    assert FLOW_COST_GUIDANCE_VI == build_flow_cost_guidance_vi("omni_flash", 3, 8, "9:16")
    g_low = FLOW_COST_GUIDANCE_VI.lower()
    for token in (
        "3×8s",
        "9:16",
        "720p",
        "8s",
        "x1",
        "24 cr/cảnh",
        "72 cr/3 cảnh",
        "48 cr/2 kq",
        "144 cr/3 cảnh",
        "không cộng dồn",
        "có thể thay đổi",
        "đọc số credit",
    ):
        assert token in g_low, f"Missing guidance token: {token}"
    assert "10 cr" not in g_low and "30 cr" not in g_low
    assert "đảm bảo 100%" not in g_low

    client = _setup_client(tmp_path, monkeypatch)
    health = client.get("/api/health").json()
    assert health["ui_build"] == "2.7"
    assert health["flow_cost_guidance_vi"] == FLOW_COST_GUIDANCE_VI

    # Default model stays omni_flash; explicitly saved lite/fast selection stays untouched across reload
    p_default = client.post("/api/projects", json={"name": "Default Model Test"}).json()
    assert p_default["flow_model"] == "omni_flash"

    for chosen in ("veo3_lite", "veo3_fast", "omni_flash"):
        created = client.post("/api/projects", json={"name": f"Saved {chosen}", "flow_model": chosen}).json()
        reloaded = client.get(f"/api/projects/{created['id']}").json()
        assert reloaded["flow_model"] == chosen

    html_src = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    assert "flowModelCostHint" in html_src
    assert FLOW_COST_GUIDANCE_VI in html_src
    assert 'id="inpFlowBudgetLimit"' not in html_src
    assert "app.js?v=2.7" in html_src


def test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite(
    tmp_path: Path, monkeypatch
) -> None:
    """Offline 3x8s POV 9:16 female_north comparison for both Omni Flash and Veo 3.1 Lite preserves TASK-007 concise dialogue/locks, keeps @Voice off on Lite, and matches model headers on copy & export."""
    client = _setup_client(tmp_path, monkeypatch)

    results = {}
    for model_key, expected_header, expect_voice_ref in (
        ("omni_flash", "[Omni Flash | 9:16 | 8s]", True),
        ("veo3_lite", "[Veo 3.1 Lite | 9:16 | 8s]", False),
    ):
        proj = client.post(
            "/api/projects",
            json={
                "name": "Son Kem Lì Test Model",
                "brand_name": "CosVN",
                "category": "makeup",
                "pov_setting": "auto",
                "voice_style": "female_north",
                "scene_count": 3,
                "clip_duration_sec": 8,
                "aspect_ratio": "9:16",
                "flow_model": model_key,
                "product_price_vnd": 246000,
                "continuity_profile": {
                    "workflow_mode": "ingredients_voice_ref",
                    "voice_ref_name": "GiongChinhReview",
                    "voice_ref_status": "unverified",
                },
            },
        ).json()
        pid = proj["id"]
        assert (
            client.post(
                f"/api/projects/{pid}/upload-products",
                files=[("files", ("anchor_1.png", _png_bytes("crimson"), "image/png"))],
            ).status_code
            == 200
        )

        planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
        assert planned["script"]["speech_warnings"] == []
        anchor_file = planned["continuity_profile"]["primary_anchor_filename"]
        assert anchor_file

        if expect_voice_ref:
            assert planned["continuity_profile"]["voice_ref_effective"] is True
        else:
            assert planned["continuity_profile"]["effective_workflow_mode"] == "prompt_only_ingredients"
            assert planned["continuity_profile"]["voice_ref_effective"] is False

        vp = client.get(f"/api/projects/{pid}/validated-flow-prompts")
        assert vp.status_code == 200, vp.text
        pack = client.get(f"/api/projects/{pid}/export-flow-pack")
        assert pack.status_code == 200, pack.text

        expected_guidance = build_flow_cost_guidance_vi(model_key, 3, 8, "9:16")
        assert FLOW_MODELS[model_key]["label"] in pack.text
        assert expected_guidance in pack.text
        if model_key == "omni_flash":
            assert pack.text.count("24 cr/cảnh") == 1
            assert pack.text.count("72 cr/3 cảnh") == 1
            assert "10 cr/cảnh" not in pack.text
        else:
            assert pack.text.count("10 cr/cảnh") == 1
            assert pack.text.count("30 cr/3 cảnh") == 1
            assert "24 cr/cảnh" not in pack.text
        assert "không đảm bảo google flow đọc đúng 100%" in pack.text.lower()

        for sc in planned["scenes"]:
            pf = sc["prompt_flow"]
            assert pf.startswith(expected_header), pf[:80]
            assert anchor_file in pf
            assert "SPEAKER VN-NORTH-F1" in pf
            assert "max 2 hands" in pf.lower()
            line = _extract_dialogue_line(pf)
            est = estimate_speech_duration_vi(line, 8, f"Cảnh {sc['scene_index']}", voice_style="female_north")
            assert not est["is_over_estimate"] and est["spoken_units"] <= 18
            if sc["scene_index"] >= 2:
                assert "not a start frame" in pf.lower()
            if expect_voice_ref:
                assert "@GiongChinhReview" in pf
            else:
                assert "@" not in pf

        if not expect_voice_ref:
            assert "@" not in vp.json()["copy_all_text"]
            assert "@GiongChinhReview" not in pack.text
            assert "TẮT (không dùng @Voice)" in pack.text

        results[model_key] = planned


def test_3_single_scene_replace_one_click_export_native_audio_and_quota_resilience(
    tmp_path: Path, monkeypatch
) -> None:
    """When Flow quota is exhausted/uncalled, valid existing clips (including single-scene replacement) still export cleanly in 1 click preserving native Flow audio, sibling clips, and 1080x1920 30fps 720f/24s timeline."""
    client = _setup_client(tmp_path, monkeypatch)
    proj = client.post(
        "/api/projects",
        json={
            "name": "Son Lì Lite Fixture",
            "brand_name": "LiteVN",
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "flow_model": "veo3_lite",
            "scene_count": 3,
            "clip_duration_sec": 8,
        },
    ).json()
    pid = proj["id"]
    plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    s1, s2, s3 = plan["scenes"]

    for idx, sc in enumerate((s1, s2, s3), start=1):
        cpath = tmp_path / f"lite_{idx}.mp4"
        _make_small_mp4(cpath, freq=420 + idx * 50, duration=8.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"lite_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )

    with patch("app.main.synthesize_voiceover_edge_tts", side_effect=AssertionError("TTS must NOT run")):
        r1 = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r1.status_code == 200, r1.text
    d1 = r1.json()
    assert d1["audio_report"]["keep_clip_audio"] is True
    assert d1["audio_report"]["bgm_choice"] == "none"
    assert d1["final_probe"]["width"] == 1080 and d1["final_probe"]["height"] == 1920
    assert d1["final_probe"]["fps"] == 30.0
    assert d1["final_probe"]["video_frames"] == 720
    assert d1["final_probe"]["video_duration_sec"] == 24.0
    assert Path(d1["output_video_path"]).with_name("subtitles.srt").is_file()

    # Replace ONLY Scene 2 -> Scene 1 & Scene 3 clip bytes stay identical; 1-click export keeps working cleanly
    s1_bytes = Path(d1["scenes"][0]["video_path"]).read_bytes()
    s3_bytes = Path(d1["scenes"][2]["video_path"]).read_bytes()
    c2_v2 = tmp_path / "lite_2_v2.mp4"
    _make_small_mp4(c2_v2, freq=690, duration=8.0)
    with c2_v2.open("rb") as fh:
        assert (
            client.post(
                f"/api/projects/{pid}/scenes/{s2['id']}/upload-video",
                files={"file": ("lite_2_v2.mp4", fh, "video/mp4")},
            ).status_code
            == 200
        )
    assert Path(d1["scenes"][0]["video_path"]).read_bytes() == s1_bytes
    assert Path(d1["scenes"][2]["video_path"]).read_bytes() == s3_bytes

    with patch("app.main.synthesize_voiceover_edge_tts", side_effect=AssertionError("TTS must NOT run")):
        r2 = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r2.status_code == 200, r2.text
    d2 = r2.json()
    assert d2["final_probe"]["video_frames"] == 720
    assert d2["final_probe"]["video_duration_sec"] == 24.0
    assert d2["audio_report"]["keep_clip_audio"] is True


def test_4_config_matched_cost_guidance_ui_and_txt_offline(tmp_path: Path, monkeypatch) -> None:
    """Offline TXT export, saved-project reload, and UI JS cost/duration guidance match 3x8s, 3x5s, 4x8s, 5x8s, and 4x5s without repeating credit prices or leaking 8s onto 5s."""
    client = _setup_client(tmp_path, monkeypatch)
    health = client.get("/api/health").json()
    assert health["ui_build"] == "2.7"

    # 1. Offline TXT & saved-project reload across 3x8s, 3x5s, 4x8s, 5x8s, 4x5s + model switching
    unverified_5s_sentence = "Dự án 5 giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo."
    txt_cases = [
        (3, 8, "9:16", "omni_flash", ["~24 cr/cảnh", "~72 cr/3 cảnh", "~144 cr/3 cảnh"], ["10 cr", "30 cr"]),
        (3, 8, "9:16", "veo3_lite", ["10 cr/cảnh", "~30 cr/3 cảnh"], ["24 cr", "72 cr", "144 cr"]),
        (3, 8, "9:16", "veo3_fast", ["chưa có mốc credit cố định"], ["24 cr", "72 cr", "10 cr", "30 cr"]),
        (3, 5, "9:16", "omni_flash", [unverified_5s_sentence, "3 cảnh, 9:16, gợi ý 720p, x1"], ["đặt 720p, 5s", "đặt 5s", "8s", "24 cr", "48 cr", "72 cr", "144 cr", "10 cr", "30 cr"]),
        (3, 5, "9:16", "veo3_lite", [unverified_5s_sentence, "3 cảnh, 9:16, gợi ý 720p, x1"], ["đặt 720p, 5s", "đặt 5s", "8s", "24 cr", "72 cr", "10 cr", "30 cr"]),
        (3, 5, "9:16", "veo3_fast", [unverified_5s_sentence, "3 cảnh, 9:16, gợi ý 720p, x1"], ["đặt 720p, 5s", "đặt 5s", "8s", "24 cr", "10 cr"]),
        (4, 8, "9:16", "omni_flash", ["4×8s, 9:16", "~24 cr/cảnh", "~96 cr/4 cảnh", "~192 cr/4 cảnh"], ["3 cảnh", "10 cr"]),
        (4, 8, "9:16", "veo3_lite", ["4×8s, 9:16", "10 cr/cảnh", "~40 cr/4 cảnh"], ["3 cảnh", "24 cr"]),
        (5, 8, "9:16", "omni_flash", ["5×8s, 9:16", "~24 cr/cảnh", "~120 cr/5 cảnh", "~240 cr/5 cảnh"], ["3 cảnh", "10 cr"]),
        (5, 8, "9:16", "veo3_lite", ["5×8s, 9:16", "10 cr/cảnh", "~50 cr/5 cảnh"], ["3 cảnh", "24 cr"]),
        (4, 5, "9:16", "veo3_fast", [unverified_5s_sentence, "4 cảnh, 9:16, gợi ý 720p, x1"], ["đặt 720p, 5s", "đặt 5s", "8s", "24 cr", "10 cr"]),
    ]

    proj = client.post(
        "/api/projects",
        json={
            "name": "Fixture Đa Cấu Hình",
            "brand_name": "CosVN",
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "aspect_ratio": "9:16",
            "flow_model": "omni_flash",
        },
    ).json()
    pid = proj["id"]
    assert (
        client.post(
            f"/api/projects/{pid}/upload-products",
            files=[("files", ("anchor_1.png", _png_bytes("coral"), "image/png"))],
        ).status_code
        == 200
    )

    for scenes_n, dur_s, ar, model_k, must_have, must_not in txt_cases:
        updated = client.put(
            f"/api/projects/{pid}",
            json={
                "scene_count": scenes_n,
                "clip_duration_sec": dur_s,
                "aspect_ratio": ar,
                "flow_model": model_k,
            },
        )
        assert updated.status_code == 200, updated.text
        reopened = client.get(f"/api/projects/{pid}").json()
        assert reopened["flow_model"] == model_k
        assert reopened["scene_count"] == scenes_n
        assert reopened["clip_duration_sec"] == dur_s

        plan_resp = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True})
        assert plan_resp.status_code == 200, plan_resp.text
        pack_resp = client.get(f"/api/projects/{pid}/export-flow-pack")
        assert pack_resp.status_code == 200, pack_resp.text
        pack_text = pack_resp.text

        expected_line = f"- Ghi chú chi phí Flow (tham khảo): {build_flow_cost_guidance_vi(model_k, scenes_n, dur_s, ar)}"
        assert expected_line in pack_text, f"Missing expected guidance line for {(scenes_n, dur_s, model_k)}"
        assert f"- Cấu hình: {scenes_n} cảnh | Tỷ lệ {ar} | {dur_s}s/cảnh" in pack_text

        header_lines = "\n".join(
            ln
            for ln in pack_text.splitlines()
            if ln.startswith("- Model Google Flow:")
            or ln.startswith("- Ghi chú chi phí Flow")
            or ln.startswith("- Cấu hình:")
        )
        for tok in must_have:
            assert tok in header_lines, f"Missing token {tok!r} in header for {(scenes_n, dur_s, model_k)}: {header_lines}"
            assert header_lines.count(tok) == 1, f"Repeated token {tok!r} in header for {(scenes_n, dur_s, model_k)}: {header_lines}"
        for bad in must_not:
            assert bad not in header_lines, f"Unexpected {bad!r} in header for {(scenes_n, dur_s, model_k)}: {header_lines}"

    # 2. Frontend static/app.js execution in Apple jsc (UI cost hint + estDescText + model switch & reopen)
    jsc = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc")
    engine = str(jsc) if jsc.is_file() else shutil.which("node")
    assert engine, "UI test needs JavaScriptCore or Node.js"
    app_js_src = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    flow_models_json = json.dumps(FLOW_MODELS, ensure_ascii=False)
    ui_cases = [
        ("omni_flash", 3, 8, "9:16"),
        ("veo3_lite", 3, 8, "9:16"),
        ("omni_flash", 3, 5, "9:16"),
        ("veo3_lite", 3, 5, "9:16"),
        ("veo3_fast", 3, 5, "9:16"),
        ("omni_flash", 4, 8, "9:16"),
        ("veo3_lite", 4, 8, "9:16"),
        ("omni_flash", 5, 8, "9:16"),
        ("veo3_lite", 4, 5, "9:16"),
    ]
    ui_cases_json = json.dumps(ui_cases, ensure_ascii=False)

    harness = f"""
const elements = {{}};
function makeEl(id, extra = {{}}) {{
  return Object.assign({{
    id, value: "", textContent: "", innerHTML: "", href: "", src: "", disabled: false, checked: false,
    className: "",
    classList: {{
      _set: new Set(),
      add(c) {{ this._set.add(c); }},
      remove(c) {{ this._set.delete(c); }},
      toggle(c, f) {{ f ? this._set.add(c) : this._set.delete(c); }},
      contains(c) {{ return this._set.has(c); }},
    }},
    options: [],
    listeners: {{}},
    addEventListener(ev, fn) {{ this.listeners[ev] = fn; }},
    querySelectorAll() {{ return []; }},
    querySelector(sel) {{ return makeEl(sel || "q"); }},
    appendChild() {{}},
    removeAttribute(a) {{ this[a] = ""; }},
  }}, extra);
}}
[
  "inpCategory","inpPovSetting","inpVoiceStyle","inpFlowModel","inpFlowWorkflowMode",
  "inpVoiceRefName","inpVoiceRefStatus","inpVariantShade","inpPackagingDetails","inpLabelLogoText",
  "inpDimensionsScale","inpHandStyle","inpSceneCount","inpClipDuration","inpAspectRatio",
  "inpName","inpBrand","inpPrice","inpCommission","inpProps","inpDeal","inpVoiceVi","inpVoiceEn",
  "outCaption","outPinnedComment","inpVoiceChoice","inpBgmChoice","chkAntiDup","chkBurnCaptions",
  "chkSafeZone","safeZoneOverlay","tierList","multiProductGallery","estPriceText","estBadge",
  "estDescText","flowModelCostHint","winBadge","winCommVnd","winBreakEven","winVerdict","globalTotalVnd","projectSelector",
  "povLockPreview","voiceLockPreview","continuityPreview","continuityGuideBanner","backupProjectBanner",
  "complianceBox","complianceBadge","speechEstimateBox","btnDownloadFlowPack","finalVideoPlayer",
  "emptyFinalPreview","btnDownloadFinal","btnDownloadDraft","btnPreviewFinal","btnPreviewDraft",
  "previewModeBadge","finalVideoInfo","audioReportBox","scenesStep2","scenesStep3","toast",
  "btnGeneratePlan","btnCopyAllFlow","btnRenderAllScenes","btnGoStep3","btnGoStep4","bgmFileInput",
  "btnRenderFinal","btnRenderDraft","btnCopyCaption","btnCopyComment","btnNewProject","btnOpenSettings",
  "btnCloseSettings","btnSaveSettings","btnOpenPexels","btnClosePexels","btnSearchPexels","productFileInput"
].forEach(id => {{ elements[id] = makeEl(id); }});
elements["inpSceneCount"].value = "3";
elements["inpClipDuration"].value = "8";
elements["inpAspectRatio"].value = "9:16";
elements["inpFlowModel"].value = "omni_flash";
elements["inpPrice"].value = "199000";
elements["inpCommission"].value = "12";
elements["winPain"] = makeEl("winPain", {{ value: "8" }});
elements["winVisual"] = makeEl("winVisual", {{ value: "8" }});

var window = {{}};
var document = {{
  getElementById(id) {{ return id === "btnGeneratePlan" ? null : (elements[id] || null); }},
  querySelectorAll() {{ return []; }},
  createElement(tag) {{ return makeEl(tag); }},
}};
function fetch(url) {{
  if (url === "/api/compliance-check") return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ is_clean: true, findings: [] }}) }});
  if (url === "/api/cost-estimate") {{
    return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ base_cost_vnd: 0, with_reserve_vnd: 0, under_10k_vnd: true, ai_images_count: 0, ai_video_seconds: 0, resolution: "720p/1080p", target_duration_sec: 24 }}) }});
  }}
  if (url === "/api/win-index") {{
    return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ verdict: "Rất tốt", commission_per_order_vnd: 23880, break_even_orders: 0, win_index: 90 }}) }});
  }}
  return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{}}) }});
}}
function setTimeout() {{ return 1; }}
function clearTimeout() {{}}
function confirm() {{ return true; }}

{app_js_src}

state.flowModels = {flow_models_json};
state.selectedTier = "google_flow_135k";
state.flowCostGuidance = buildFlowCostHintText("omni_flash", 3, 8, "9:16");

(async () => {{
  const cases = {ui_cases_json};
  const out = [];
  for (const [m, n, d, ar] of cases) {{
    // Simulate reopen / hydrateProjectToUI + live estimate & hint update
    hydrateProjectToUI({{
      id: "ui_test",
      name: "UI Test",
      cost_tier: "google_flow_135k",
      mode: "google_flow_135k",
      flow_model: m,
      scene_count: n,
      clip_duration_sec: d,
      aspect_ratio: ar,
      scenes: [],
      script: {{}},
      continuity_profile: {{}},
    }});
    await updateEstimates();
    if (elements["inpPrice"].value !== "" || elements["winCommVnd"].textContent !== "—") {{
      throw Error("Empty project price must stay blank and hide the commission.");
    }}
    out.push({{
      model: m,
      scene_count: n,
      clip_duration_sec: d,
      aspect_ratio: ar,
      hint: elements["flowModelCostHint"].textContent,
      est_desc: elements["estDescText"].textContent,
    }});
  }}
  print(JSON.stringify(out));
}})().catch((e) => {{ print("JS_ERR:" + e.message); }});
"""
    if not jsc.is_file():
        harness = "const print = console.log;\n" + harness
    res = subprocess.run([engine, "-e", harness], capture_output=True, text=True, check=True)
    last_line = res.stdout.strip().splitlines()[-1]
    assert not last_line.startswith("JS_ERR:"), last_line
    ui_results = json.loads(last_line)
    assert len(ui_results) == len(ui_cases)

    for row in ui_results:
        expected_hint = build_flow_cost_guidance_vi(
            row["model"], row["scene_count"], row["clip_duration_sec"], row["aspect_ratio"]
        )
        assert row["hint"] == expected_hint
        n = row["scene_count"]
        dur = row["clip_duration_sec"]
        ar = row["aspect_ratio"]
        assert f"{n} Prompt POV ({dur}s/cảnh, tỷ lệ {ar})" in row["est_desc"]
        if dur == 8 and ar == "9:16":
            assert "720p, 8s, x1" in row["est_desc"]
        if dur == 5:
            assert unverified_5s_sentence in row["hint"], row["hint"]
            assert unverified_5s_sentence.rstrip(".") in row["est_desc"], row["est_desc"]
            for forbidden in ("đặt 720p, 5s", "đặt 5s", "8s"):
                assert forbidden not in row["hint"], row["hint"]
                assert forbidden not in row["est_desc"], row["est_desc"]
            for cr in ("24 cr", "48 cr", "72 cr", "144 cr", "10 cr", "30 cr"):
                assert cr not in row["hint"], row["hint"]
        if dur == 8 and row["model"] == "omni_flash":
            assert row["hint"].count("~24 cr/cảnh") == 1
            assert row["hint"].count(f"~{24 * n} cr/{n} cảnh") == 1
        if dur == 8 and row["model"] == "veo3_lite":
            assert row["hint"].count("10 cr/cảnh") == 1
            assert row["hint"].count(f"~{10 * n} cr/{n} cảnh") == 1

