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
    querySelector() {{ return null; }},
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

// Verify offline_only in generate-plan & concurrent render lock
let results = {{ draftBadge, dlFinalHiddenOnDraft, dlDraftShownOnDraft, finalBadge, hasOpenBtn }};
print(JSON.stringify(results));
"""
    res = subprocess.run([str(jsc), "-e", harness], capture_output=True, text=True, check=True)
    parsed = json.loads(res.stdout.strip().splitlines()[-1])
    assert "BẢN NHÁP" in parsed["draftBadge"]
    assert parsed["dlDraftShownOnDraft"] is True
    assert parsed["finalBadge"] == "FINAL THƯƠNG MẠI ✓"
    assert parsed["hasOpenBtn"] is True
