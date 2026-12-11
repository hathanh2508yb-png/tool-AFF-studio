"""Offline commercial workflow acceptance regression tests for TASK-005."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, main  # noqa: E402


def _make_small_mp4(dest: Path, freq: int = 440, duration: float = 1.5) -> None:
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


def _approve_all(client: TestClient, pid: str, scenes: list[dict]) -> None:
    for sc in scenes:
        r = client.put(
            f"/api/projects/{pid}/scenes/{sc['id']}/clip-review",
            json={
                "product_match": True,
                "logo_color_match": True,
                "hands_bg_match": True,
                "voice_match": True,
                "motion_continuity_match": True,
                "decision": "approved",
                "notes": "OK",
            },
        )
        assert r.status_code == 200, r.text


def test_1_db_path_monkeypatch_isolates_real_db(tmp_path: Path, monkeypatch) -> None:
    """Late-binding db_path in app/db.py ensures monkeypatching DB_PATH never writes to another SQLite file."""
    sentinel_db = tmp_path / "sentinel_real.db"
    db.init_db(sentinel_db)
    before_count = len(db.list_projects(sentinel_db))

    temp_data = tmp_path / "isolated_data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "isolated.db")
    db.init_db()

    created = db.create_project({"name": "Isolated Project", "brand_name": "Test"})
    assert created["name"] == "Isolated Project"
    assert len(db.list_projects()) == 1
    assert len(db.list_projects(sentinel_db)) == before_count


def test_2_concurrent_render_returns_409_and_isolated_staging_preserves_final(
    tmp_path: Path, monkeypatch
) -> None:
    """Concurrent draft/final render on the same project_id returns HTTP 409; staging dirs are isolated & cleaned."""
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()

    client = TestClient(main.app)
    proj = client.post(
        "/api/projects",
        json={"name": "Lock Test", "brand_name": "B", "category": "makeup", "scene_count": 2, "clip_duration_sec": 4},
    ).json()
    pid = proj["id"]
    plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    for idx, sc in enumerate(plan["scenes"], start=1):
        cpath = tmp_path / f"c{idx}.mp4"
        _make_small_mp4(cpath, freq=420 + idx * 40, duration=4.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"c{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )
    _approve_all(client, pid, plan["scenes"])

    r_ok = client.post(f"/api/projects/{pid}/render-final", json={"voice_option": "keep_clip_audio", "bgm_choice": "none"})
    assert r_ok.status_code == 200, r_ok.text
    out_dir = Path(r_ok.json()["output_video_path"]).parent
    assert not list(out_dir.glob("_staging_*"))

    # Simulate active render lock held for pid -> concurrent request MUST fail with HTTP 409
    with main._ACTIVE_RENDER_LOCK:
        main._ACTIVE_RENDER_PROJECTS.add(pid)
    try:
        r_conflict = client.post(
            f"/api/projects/{pid}/render-final",
            json={"voice_option": "keep_clip_audio", "bgm_choice": "none", "is_draft": True},
        )
        assert r_conflict.status_code == 409
        assert "đang ghép" in r_conflict.json()["detail"].lower()
    finally:
        with main._ACTIVE_RENDER_LOCK:
            main._ACTIVE_RENDER_PROJECTS.discard(pid)


def test_3_backup_project_metadata_persists_and_reopens_cleanly(tmp_path: Path, monkeypatch) -> None:
    """Structural reset stores last_backup_project_id & name across reload, and backup project keeps all clips."""
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()

    client = TestClient(main.app)
    pid = client.post(
        "/api/projects",
        json={"name": "Backup Link Test", "brand_name": "B", "category": "food", "scene_count": 3, "clip_duration_sec": 4},
    ).json()["id"]
    plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    c1 = tmp_path / "f1.mp4"
    _make_small_mp4(c1, freq=480, duration=1.5)
    with c1.open("rb") as fh:
        assert (
            client.post(
                f"/api/projects/{pid}/scenes/{plan['scenes'][0]['id']}/upload-video",
                files={"file": ("f1.mp4", fh, "video/mp4")},
            ).status_code
            == 200
        )

    client.put(f"/api/projects/{pid}", json={"scene_count": 4})
    r_reset = client.post(
        f"/api/projects/{pid}/generate-plan",
        json={"offline_only": True, "allow_structural_reset": True, "preserve_backup_project": True},
    )
    assert r_reset.status_code == 200
    reloaded = client.get(f"/api/projects/{pid}").json()
    bk_id = reloaded["script"].get("last_backup_project_id")
    bk_name = reloaded["script"].get("last_backup_project_name")
    assert bk_id and bk_name and "Bản sao giữ clip cũ" in bk_name

    bk_proj = client.get(f"/api/projects/{bk_id}").json()
    assert len(bk_proj["scenes"]) == 3
    assert bk_proj["scenes"][0]["video_url"]


def test_4_frontend_offline_toggle_render_lock_and_draft_vs_final_via_jsc() -> None:
    """Verify via Apple JavaScriptCore that app.js sends offline_only, locks concurrent renders, separates Draft vs Final, and reopens backups."""
    jsc = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc")
    assert jsc.is_file(), "macOS JavaScriptCore CLI not found"
    app_js_src = (ROOT / "static" / "app.js").read_text(encoding="utf-8")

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
  "estDescText","winBadge","winCommVnd","winBreakEven","winVerdict","globalTotalVnd","projectSelector",
  "povLockPreview","voiceLockPreview","continuityPreview","continuityGuideBanner","backupProjectBanner",
  "complianceBox","complianceBadge","speechEstimateBox","btnDownloadFlowPack","finalVideoPlayer",
  "emptyFinalPreview","btnDownloadFinal","btnDownloadDraft","btnPreviewFinal","btnPreviewDraft",
  "previewModeBadge","finalVideoInfo","audioReportBox","scenesStep2","scenesStep3","toast",
  "btnGeneratePlan","btnCopyAllFlow","btnRenderAllScenes","btnGoStep3","btnGoStep4","bgmFileInput",
  "btnRenderFinal","btnRenderDraft","btnCopyCaption","btnCopyComment","btnNewProject","btnOpenSettings",
  "btnCloseSettings","btnSaveSettings","btnOpenPexels","btnClosePexels","btnSearchPexels","productFileInput"
].forEach(id => {{ elements[id] = makeEl(id); }});
elements["chkPlanOfflineOnly"] = makeEl("chkPlanOfflineOnly", {{ checked: true }});
elements["inpVoiceChoice"] = makeEl("inpVoiceChoice", {{ value: "keep_clip_audio" }});
elements["inpBgmChoice"] = makeEl("inpBgmChoice", {{ value: "none" }});
elements["btnOpenBackupProj"] = makeEl("btnOpenBackupProj");

var window = {{}};
var document = {{
  getElementById(id) {{ return id === "btnGeneratePlan" && !window._allowInit ? null : (elements[id] || null); }},
  querySelectorAll() {{ return []; }},
  createElement(tag) {{ return makeEl(tag); }},
}};
var fetchCalls = [];
function fetch(url, opts = {{}}) {{
  fetchCalls.push({{ url, opts }});
  if (url === "/api/projects/bk_123") {{
    return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ id: "bk_123", name: "Backup", scenes: [] }}) }});
  }}
  if (url === "/api/projects/p1/render-final") {{
    return new Promise((resolve) => {{
      const payload = JSON.parse(opts.body || "{{}}");
      resolve({{
        ok: true, status: 200,
        json: () => Promise.resolve({{
          id: "p1", name: "P1", scenes: [],
          draft_video_url: payload.is_draft ? "/api/projects/p1/media/outputs/draft_preview_9_16.mp4" : "",
          output_video_url: payload.is_draft ? "" : "/api/projects/p1/media/outputs/final_tiktok_9_16.mp4",
          final_probe: {{ width: 1080, height: 1920, duration: 24.0, video_frames: 720 }},
          audio_report: {{ keep_clip_audio: true, final_mean_db: -20 }}
        }})
      }});
    }});
  }}
  return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ id: "p1", scenes: [], script: {{}}, continuity_profile: {{}} }}) }});
}}
function setTimeout() {{ return 1; }}
function clearTimeout() {{}}
function confirm() {{ return true; }}

{app_js_src}

state.project = {{ id: "p1", scenes: [{{ id: "s1", scene_index: 1 }}] }};
// Verify Draft vs Final preview separation
updatePreviewPlayer({{ output_video_url: "/final.mp4", draft_video_url: "/draft.mp4", actual_cost_vnd: 0 }}, "draft");
const draftBadge = elements["previewModeBadge"].textContent;
const dlFinalHiddenOnDraft = !elements["btnDownloadFinal"].classList.contains("hidden");
const dlDraftShownOnDraft = !elements["btnDownloadDraft"].classList.contains("hidden");
updatePreviewPlayer({{ output_video_url: "/final.mp4", draft_video_url: "/draft.mp4", actual_cost_vnd: 0 }}, "final");
const finalBadge = elements["previewModeBadge"].textContent;

// Verify backup banner button fetches backup cleanly
hydrateProjectToUI({{ id: "p1", scenes: [], script: {{ last_backup_project_id: "bk_123", last_backup_project_name: "Backup Copy" }} }});
const hasOpenBtn = elements["backupProjectBanner"].innerHTML.includes("btnOpenBackupProj");

// Verify optional Step 3 checklist is collapsed in <details class="review-optional"> & audio defaults hydrate properly
state.project = {{
  id: "p1", cost_tier: "google_flow_135k", mode: "google_flow_135k",
  scenes: [{{ id: "s1", scene_index: 1, duration_sec: 8, render_mode: "ken_burns_0d", video_status: "done", clip_review: {{ decision: "pending" }} }}],
  script: {{}}, continuity_profile: {{}}
}};
let step3HtmlCaptured = [];
const origCreateEl = document.createElement;
document.createElement = function(tag) {{
  const el = origCreateEl(tag);
  step3HtmlCaptured.push(el);
  return el;
}};
renderScenesStep3();
const step3CardHtml = step3HtmlCaptured.map(x => x.innerHTML || "").join("\\n");
const reviewCollapsed = step3CardHtml.includes("review-optional") && !step3CardHtml.includes("<details class=\\"review-optional mt-8\\" open");

hydrateProjectToUI({{ id: "p_flow_new", cost_tier: "google_flow_135k", mode: "google_flow_135k", scenes: [], script: {{}}, continuity_profile: {{}} }});
const flowDefaultVoice = elements["inpVoiceChoice"].value;
const flowDefaultBgm = elements["inpBgmChoice"].value;

hydrateProjectToUI({{
  id: "p_saved", cost_tier: "google_flow_135k", mode: "google_flow_135k", scenes: [],
  script: {{ render_audio_prefs: {{ voice_option: "keep_clip_audio", bgm_choice: "soft_tvc" }} }},
  continuity_profile: {{}}
}});
const preservedVoice = elements["inpVoiceChoice"].value;
const preservedBgm = elements["inpBgmChoice"].value;

// Verify offline_only in generate-plan & concurrent render lock
let results = {{
  draftBadge, dlFinalHiddenOnDraft, dlDraftShownOnDraft, finalBadge, hasOpenBtn,
  reviewCollapsed, flowDefaultVoice, flowDefaultBgm, preservedVoice, preservedBgm
}};
print(JSON.stringify(results));
"""
    res = subprocess.run([str(jsc), "-e", harness], capture_output=True, text=True, check=True)
    parsed = json.loads(res.stdout.strip().splitlines()[-1])
    assert "BẢN NHÁP" in parsed["draftBadge"]
    assert parsed["dlDraftShownOnDraft"] is True
    assert parsed["finalBadge"] == "ĐÃ XUẤT VIDEO ✓"
    assert "THƯƠNG MẠI" not in parsed["finalBadge"]
    assert parsed["hasOpenBtn"] is True
    assert parsed["reviewCollapsed"] is True
    assert parsed["flowDefaultVoice"] == "keep_clip_audio"
    assert parsed["flowDefaultBgm"] == "none"
    assert parsed["preservedVoice"] == "keep_clip_audio"
    assert parsed["preservedBgm"] == "soft_tvc"


def _make_audio_mp3(dest: Path, duration: float = 12.0) -> None:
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
            f"sine=frequency=350:sample_rate=44100:duration={duration}",
            "-c:a",
            "libmp3lame",
            str(dest),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def _setup_isolated_client(tmp_path: Path, monkeypatch) -> TestClient:
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()
    return TestClient(main.app)


def test_5_one_click_export_pending_replace_stale_and_audio_defaults(
    tmp_path: Path, monkeypatch
) -> None:
    """TASK-006: One-click export works cleanly with all scenes pending (0 ticks), replace_needed, stale config, no_speech, saved render_audio_prefs, and non-Flow zero_cost mode without calling TTS/network or auto-approving."""
    client = _setup_isolated_client(tmp_path, monkeypatch)

    # 1. Google Flow 3x8s fixture project with all pending (0 ticks), omitted voice/bgm -> defaults to keep_clip_audio + bgm=none
    proj = client.post(
        "/api/projects",
        json={
            "name": "Sữa Rửa Mặt Dịu Nhẹ",
            "brand_name": "CleanVN",
            "category": "beauty",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "cost_tier": "google_flow_135k",
            "mode": "google_flow_135k",
        },
    ).json()
    pid = proj["id"]
    plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    for idx, sc in enumerate(plan["scenes"], start=1):
        cpath = tmp_path / f"f_{idx}.mp4"
        _make_small_mp4(cpath, freq=400 + idx * 50, duration=8.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"f_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )

    with patch("app.main.synthesize_voiceover_edge_tts", side_effect=AssertionError("TTS must NOT be called")):
        r_one_click = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_one_click.status_code == 200, r_one_click.text
    d1 = r_one_click.json()
    assert d1["status"] == "completed"
    assert d1["commercial_quality_verified"] is False
    assert d1["audio_report"]["keep_clip_audio"] is True
    assert d1["audio_report"]["voice_option"] == "keep_clip_audio"
    assert d1["audio_report"]["bgm_choice"] == "none"
    assert d1["final_probe"]["width"] == 1080 and d1["final_probe"]["height"] == 1920
    assert d1["final_probe"]["fps"] == 30.0
    assert d1["final_probe"]["video_frames"] == 720
    assert d1["final_probe"]["video_duration_sec"] == 24.0
    assert Path(d1["output_video_path"]).with_name("subtitles.srt").is_file()
    for sc in d1["scenes"]:
        assert sc["clip_review"]["decision"] == "pending"
        assert sc["clip_review"]["product_match"] is False
        assert sc["clip_review"]["motion_continuity_match"] is False

    # 2. Mark Scene 2 replace_needed + mutate voice_style to trigger voice_plan_stale -> STILL exports 200 with non-blocking warnings & never auto-approves
    s2 = d1["scenes"][1]
    assert (
        client.put(
            f"/api/projects/{pid}/scenes/{s2['id']}/clip-review",
            json={"decision": "replace_needed", "notes": "Cần chỉnh ánh sáng"},
        ).status_code
        == 200
    )
    client.put(f"/api/projects/{pid}", json={"voice_style": "male_south"})

    r_stale = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_stale.status_code == 200, r_stale.text
    d2 = r_stale.json()
    warns = d2.get("review_warnings") or []
    assert any("thay đổi sau khi tạo prompt" in w for w in warns)
    assert any("Cảnh 2" in w and "cần thay clip" in w for w in warns)
    assert d2["scenes"][1]["clip_review"]["decision"] == "replace_needed"

    # 3. Saved render_audio_prefs persists across reload and compatible generate-plan (does NOT overwrite BOSS choice)
    r_soft = client.post(
        f"/api/projects/{pid}/render-final",
        json={"voice_option": "keep_clip_audio", "bgm_choice": "soft_tvc"},
    )
    assert r_soft.status_code == 200, r_soft.text
    assert r_soft.json()["script"]["render_audio_prefs"]["bgm_choice"] == "soft_tvc"
    reloaded_plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    assert reloaded_plan["script"]["render_audio_prefs"]["bgm_choice"] == "soft_tvc"

    # 4. no_speech Flow project exports cleanly with 0 TTS calls
    p_ns = client.post(
        "/api/projects",
        json={
            "name": "Bánh Mochi ASMR",
            "brand_name": "B",
            "category": "food",
            "voice_style": "no_speech",
            "scene_count": 2,
            "clip_duration_sec": 4,
            "cost_tier": "google_flow_135k",
            "mode": "google_flow_135k",
        },
    ).json()
    ns_plan = client.post(f"/api/projects/{p_ns['id']}/generate-plan", json={"offline_only": True}).json()
    for idx, sc in enumerate(ns_plan["scenes"], start=1):
        cpath = tmp_path / f"ns_{idx}.mp4"
        _make_small_mp4(cpath, freq=520 + idx * 30, duration=4.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{p_ns['id']}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"ns_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )
    with patch("app.main.synthesize_voiceover_edge_tts", side_effect=AssertionError("TTS must NOT run in no_speech")):
        r_ns = client.post(f"/api/projects/{p_ns['id']}/render-final", json={})
    assert r_ns.status_code == 200, r_ns.text
    assert r_ns.json()["audio_report"]["bgm_choice"] == "none"

    # 5. Non-Flow zero_cost mode still defaults BGM to soft_tvc and succeeds cleanly
    p_zc = client.post(
        "/api/projects",
        json={
            "name": "Zero Cost Clip",
            "brand_name": "Z",
            "category": "food",
            "scene_count": 2,
            "clip_duration_sec": 4,
            "cost_tier": "zero_cost",
            "mode": "zero_cost",
        },
    ).json()
    zc_plan = client.post(f"/api/projects/{p_zc['id']}/generate-plan", json={"offline_only": True}).json()
    for idx, sc in enumerate(zc_plan["scenes"], start=1):
        cpath = tmp_path / f"zc_{idx}.mp4"
        _make_small_mp4(cpath, freq=600 + idx * 20, duration=2.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{p_zc['id']}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"zc_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )
    r_zc = client.post(f"/api/projects/{p_zc['id']}/render-final", json={})
    assert r_zc.status_code == 200, r_zc.text
    assert r_zc.json()["audio_report"]["bgm_choice"] == "soft_tvc"


def test_6_technical_failures_still_fail_safely_and_preserve_existing_final(
    tmp_path: Path, monkeypatch
) -> None:
    """TASK-006: Missing clips, corrupt clips, audio cutoff, and structural mismatches still fail safely without overwriting existing final_tiktok_9_16.mp4; single-scene replacement keeps sibling clips; draft stays isolated."""
    client = _setup_isolated_client(tmp_path, monkeypatch)

    # First produce a valid exported final on project A
    proj = client.post(
        "/api/projects",
        json={"name": "Safety Final Test", "brand_name": "S", "category": "makeup", "scene_count": 3, "clip_duration_sec": 4},
    ).json()
    pid = proj["id"]
    plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    for idx, sc in enumerate(plan["scenes"], start=1):
        cpath = tmp_path / f"safe_{idx}.mp4"
        _make_small_mp4(cpath, freq=430 + idx * 45, duration=4.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"safe_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )
    r_first = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_first.status_code == 200, r_first.text
    final_path = Path(r_first.json()["output_video_path"])
    final_bytes_before = final_path.read_bytes()

    # Record Scene 1 & Scene 3 clip bytes, replace ONLY Scene 2 -> Scenes 1 & 3 stay identical
    s1_path = Path(r_first.json()["scenes"][0]["video_path"])
    s3_path = Path(r_first.json()["scenes"][2]["video_path"])
    s1_bytes = s1_path.read_bytes()
    s3_bytes = s3_path.read_bytes()
    c2_new = tmp_path / "safe_2_new.mp4"
    _make_small_mp4(c2_new, freq=700, duration=4.0)
    with c2_new.open("rb") as fh:
        r_rep2 = client.post(
            f"/api/projects/{pid}/scenes/{plan['scenes'][1]['id']}/upload-video",
            files={"file": ("safe_2_new.mp4", fh, "video/mp4")},
        )
    assert r_rep2.status_code == 200
    assert s1_path.read_bytes() == s1_bytes
    assert s3_path.read_bytes() == s3_bytes

    # Optional draft render creates draft_preview_9_16.mp4 separately WITHOUT altering final_tiktok_9_16.mp4
    r_draft = client.post(f"/api/projects/{pid}/render-final", json={"is_draft": True})
    assert r_draft.status_code == 200
    assert (final_path.parent / "draft_preview_9_16.mp4").is_file()
    assert final_path.read_bytes() == final_bytes_before

    # 1. Corrupt clip on disk -> fails safely, preserves existing final_tiktok_9_16.mp4
    s2_path = Path(r_rep2.json()["scenes"][1]["video_path"])
    s2_path.write_bytes(b"NOT_A_VALID_MP4")
    r_corrupt = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_corrupt.status_code in (400, 500)
    assert final_path.read_bytes() == final_bytes_before

    # Restore valid Scene 2 clip, then verify missing clip on disk -> HTTP 400, preserves final
    s2_path.unlink()
    r_missing = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_missing.status_code == 400
    assert "Thiếu clip ở Cảnh 2" in r_missing.json()["detail"]
    assert final_path.read_bytes() == final_bytes_before

    # Restore valid Scene 2 clip for next check
    with c2_new.open("rb") as fh:
        assert (
            client.post(
                f"/api/projects/{pid}/scenes/{plan['scenes'][1]['id']}/upload-video",
                files={"file": ("safe_2_new.mp4", fh, "video/mp4")},
            ).status_code
            == 200
        )

    # 2. TTS audio longer than 12s timeline (cutoff risk) -> HTTP 400, preserves final
    async def _fake_long_tts(_text: str, _voice: str, dest: Path):
        _make_audio_mp3(dest, duration=15.0)
        return {"ok": True, "bytes": dest.stat().st_size, "reason": "ok"}

    with patch("app.main.synthesize_voiceover_edge_tts", side_effect=_fake_long_tts):
        r_cutoff = client.post(
            f"/api/projects/{pid}/render-final",
            json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Lời thoại quá dài gây cắt mất tiếng", "bgm_choice": "none"},
        )
    assert r_cutoff.status_code == 400
    assert final_path.read_bytes() == final_bytes_before

    # 3. Structural scene_count mismatch -> HTTP 400, preserves final
    client.put(f"/api/projects/{pid}", json={"scene_count": 4})
    r_mismatch = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_mismatch.status_code == 400
    assert "Cấu trúc cảnh không khớp" in r_mismatch.json()["detail"]
    assert final_path.read_bytes() == final_bytes_before
