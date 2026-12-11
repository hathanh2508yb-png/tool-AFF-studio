"""Offline test suite for TASK-004: Flow Reference Continuity (product, hands, workflow, progression, clip review)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, main  # noqa: E402
from app.intelligence import (  # noqa: E402
    CATEGORIES,
    SCENE_PROGRESSIONS,
    normalize_continuity_profile,
    validate_project_flow_prompts,
)


def _setup_temp_workspace(tmp_path: Path, monkeypatch) -> TestClient:
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()
    return TestClient(main.app)


def _make_png_bytes(color: str = "pink") -> bytes:
    from PIL import Image
    import io

    img = Image.new("RGB", (64, 64), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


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


def test_1_continuity_profile_persisted_primary_anchor_never_rotated_and_no_fabrication(
    tmp_path: Path, monkeypatch
):
    """Anchor #1 stays pinned across ALL scenes; blank continuity attributes remain honest 'chưa xác minh' without fabrication."""
    client = _setup_temp_workspace(tmp_path, monkeypatch)

    r_create = client.post(
        "/api/projects",
        json={
            "name": "Son Kem Lì Velvet 02",
            "brand_name": "MerzyTest",
            "category": "makeup",
            "pov_setting": "desk",
            "voice_style": "female_north",
            "flow_model": "omni_flash",
            "scene_count": 3,
            "continuity_profile": {
                "variant_shade": "",
                "packaging_details": "Thỏi vuông nhám nắp đen",
                "label_logo_text": "",
                "dimensions_scale": "",
                "hand_style": "Tay nữ sáng, móng ngắn không sơn",
                "workflow_mode": "ingredients_voice_ref",
                "voice_ref_name": "GiongChinhReview",
                "voice_ref_status": "unverified",
            },
        },
    )
    assert r_create.status_code == 200
    pid = r_create.json()["id"]

    # Upload 3 product photos (#1 primary anchor + #2 back label + #3 texture swatch)
    r_up = client.post(
        f"/api/projects/{pid}/upload-products",
        files=[
            ("files", ("anchor_box.png", _make_png_bytes("red"), "image/png")),
            ("files", ("back_label.png", _make_png_bytes("blue"), "image/png")),
            ("files", ("swatch_hand.png", _make_png_bytes("orange"), "image/png")),
        ],
    )
    assert r_up.status_code == 200
    proj_up = r_up.json()
    assets = proj_up["continuity_profile"]["reference_assets"]
    assert len(assets) == 3
    assert assets[0]["role"] == "primary_anchor"
    assert "do not invent" in "chưa xác minh".lower() or len(proj_up["continuity_profile"]["unverified_fields"]) >= 3
    assert "Phiên bản / màu / dung tích" in proj_up["continuity_profile"]["unverified_fields"]

    # Assign specific roles to #2 and #3
    assets[1]["role"] = "back_label"
    assets[2]["role"] = "texture_inside"
    r_role = client.put(
        f"/api/projects/{pid}",
        json={"continuity_profile": {**proj_up["continuity_profile"], "reference_assets": assets}},
    )
    assert r_role.status_code == 200

    # Generate 3-scene plan -> ALL scenes MUST reference Anchor #1 image_path, NEVER rotate product_1 -> product_2 -> product_3
    r_plan = client.post(f"/api/projects/{pid}/generate-plan")
    assert r_plan.status_code == 200
    planned = r_plan.json()
    scenes = planned["scenes"]
    assert len(scenes) == 3
    anchor_file = planned["continuity_profile"]["primary_anchor_filename"]
    assert anchor_file and "product_1_" in anchor_file
    assert {sc["image_url"] for sc in scenes} == {planned["product_image_urls"][0]}
    for idx, sc in enumerate(scenes, start=1):
        pf = sc["prompt_flow"]
        assert f"CONTINUITY LOCK (Scene {idx})" in pf
        assert anchor_file in pf
        assert "Thỏi vuông nhám nắp đen" in pf
        assert "Tay nữ sáng, móng ngắn không sơn" in pf
        assert "do NOT invent shade" in pf  # unverified field must not fabricate shade

    # Reload via GET persists continuity_profile cleanly
    reloaded = client.get(f"/api/projects/{pid}").json()
    assert reloaded["continuity_profile"]["packaging_details"] == "Thỏi vuông nhám nắp đen"
    assert reloaded["continuity_profile"]["reference_assets"][1]["role"] == "back_label"


def test_2_workflow_modes_voice_ref_fallback_and_frames_isolation():
    """Voice Reference (@Voice) only emitted for Omni Flash + speech; auto-fallback on Veo 3.1 / unavailable / no_speech / frames_to_video."""
    # Case A: Omni Flash + female_north + ingredients_voice_ref + unverified -> effective @Voice
    p_omni = normalize_continuity_profile(
        {"workflow_mode": "ingredients_voice_ref", "voice_ref_name": "BacNu01", "voice_ref_status": "unverified"},
        product_name="Serum HA",
        pov_setting="auto",
        voice_style="female_north",
        flow_model="omni_flash",
        product_images=["/tmp/p1.png"],
    )
    assert p_omni["effective_workflow_mode"] == "ingredients_voice_ref"
    assert p_omni["voice_ref_effective"] is True
    assert any("Voice Reference" in f for f in p_omni["unverified_fields"])

    # Case B: Veo 3.1 Fast -> fallback prompt_only_ingredients, NO @Voice
    p_veo = normalize_continuity_profile(
        {"workflow_mode": "ingredients_voice_ref", "voice_ref_name": "BacNu01", "voice_ref_status": "confirmed"},
        product_name="Serum HA",
        pov_setting="auto",
        voice_style="female_north",
        flow_model="veo3_fast",
        product_images=["/tmp/p1.png"],
    )
    assert p_veo["effective_workflow_mode"] == "prompt_only_ingredients"
    assert p_veo["voice_ref_effective"] is False
    assert "Omni Flash" in p_veo["workflow_fallback_reason"]

    # Case C: unavailable Voices -> fallback prompt_only_ingredients
    p_unavail = normalize_continuity_profile(
        {"workflow_mode": "ingredients_voice_ref", "voice_ref_name": "BacNu01", "voice_ref_status": "unavailable"},
        product_name="Serum HA",
        pov_setting="auto",
        voice_style="female_north",
        flow_model="omni_flash",
        product_images=["/tmp/p1.png"],
    )
    assert p_unavail["effective_workflow_mode"] == "prompt_only_ingredients"
    assert p_unavail["voice_ref_effective"] is False

    # Case D: no_speech -> NEVER emits @Voice
    p_silent = normalize_continuity_profile(
        {"workflow_mode": "ingredients_voice_ref", "voice_ref_name": "BacNu01", "voice_ref_status": "confirmed"},
        product_name="Serum HA",
        pov_setting="auto",
        voice_style="no_speech",
        flow_model="omni_flash",
        product_images=["/tmp/p1.png"],
    )
    assert p_silent["voice_ref_effective"] is False

    # Case E: frames_to_video -> standalone, NEVER combined with VoiceRef
    p_frames = normalize_continuity_profile(
        {"workflow_mode": "frames_to_video", "voice_ref_name": "BacNu01", "voice_ref_status": "confirmed"},
        product_name="Serum HA",
        pov_setting="auto",
        voice_style="female_north",
        flow_model="omni_flash",
        product_images=["/tmp/p1.png"],
    )
    assert p_frames["effective_workflow_mode"] == "frames_to_video"
    assert p_frames["voice_ref_effective"] is False


def test_3_all_categories_state_progression_and_no_voice_ref_in_no_speech(tmp_path: Path, monkeypatch):
    """All 7 categories encode non-repeating 5-scene progression; no_speech forbids @Voice even if Gemini injects it."""
    assert set(CATEGORIES.keys()).issubset(set(SCENE_PROGRESSIONS.keys()))
    for cat_key, progs in SCENE_PROGRESSIONS.items():
        assert len(progs) == 5, f"{cat_key} must cover scenes 1..5"
        for sc in progs:
            assert sc["start"] and sc["action"] and sc["end"] and sc["forbidden"]

    client = _setup_temp_workspace(tmp_path, monkeypatch)
    r_create = client.post(
        "/api/projects",
        json={
            "name": "Bánh Mochi Trứng Muối",
            "brand_name": "Tiệm Nhà",
            "category": "food",
            "voice_style": "no_speech",
            "flow_model": "omni_flash",
            "scene_count": 4,
            "continuity_profile": {
                "workflow_mode": "ingredients_voice_ref",
                "voice_ref_name": "BadVoiceTag",
                "voice_ref_status": "confirmed",
            },
        },
    )
    pid = r_create.json()["id"]

    # Mock Gemini returning forbidden @BadVoiceTag in no_speech -> must reject & fallback cleanly without @BadVoiceTag
    db.update_settings({"gemini_api_key": "mock-gemini", "gemini_model": "gemini-2.5-flash"})
    bad_gemini_payload = {
        "voiceover_vi": "",
        "voiceover_en": "",
        "caption": "Bánh ngon",
        "pinned_comment": "Xem giỏ hàng",
        "scenes": [
            {
                "scene_index": 1,
                "prompt_flow": "Bánh Mochi Trứng Muối held in hand @BadVoiceTag FIXED LAYOUT LOCK... AUDIO LOCK (STRICT NO-SPEECH): ...",
                "prompt_image": "Bánh Mochi Trứng Muối close-up",
                "prompt_video": "rotate pack",
                "caption_vi": "Cảnh 1",
            }
        ],
    }

    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": json.dumps(bad_gemini_payload)}]}}]}

    with patch("app.providers.httpx.AsyncClient.post", new=AsyncMock(return_value=FakeResp())):
        r_plan = client.post(f"/api/projects/{pid}/generate-plan")
    assert r_plan.status_code == 200
    planned = r_plan.json()
    assert len(planned["scenes"]) == 4
    for sc in planned["scenes"]:
        assert "@BadVoiceTag" not in sc["prompt_flow"]
        assert "AUDIO LOCK (STRICT NO-SPEECH)" in sc["prompt_flow"]

    # Trying to manually save a prompt with @BadVoiceTag or deleting CONTINUITY LOCK must return HTTP 400
    s1_id = planned["scenes"][0]["id"]
    r_bad_save = client.put(
        f"/api/projects/{pid}/scenes/{s1_id}",
        json={"prompt_flow": planned["scenes"][0]["prompt_flow"] + " @UnauthorizedVoice"},
    )
    assert r_bad_save.status_code == 400


def test_4_stale_change_blocks_copy_export_while_preserving_clips_and_export_guide(
    tmp_path: Path, monkeypatch
):
    """Changing continuity_profile or flow_model marks stale (400 on copy/export) while keeping uploaded clips; fresh plan exports complete guide."""
    client = _setup_temp_workspace(tmp_path, monkeypatch)
    r_create = client.post(
        "/api/projects",
        json={
            "name": "Sữa Rửa Mặt Tràm Trà",
            "brand_name": "CleanLab",
            "category": "beauty",
            "pov_setting": "desk",
            "voice_style": "female_north",
            "flow_model": "omni_flash",
            "continuity_profile": {
                "variant_shade": "Tuýp xanh 100g",
                "workflow_mode": "ingredients_voice_ref",
                "voice_ref_name": "GiongBacChinh",
                "voice_ref_status": "unverified",
            },
        },
    )
    pid = r_create.json()["id"]
    client.post(
        f"/api/projects/{pid}/upload-products",
        files=[("files", ("cleanser_1.png", _make_png_bytes("green"), "image/png"))],
    )
    planned = client.post(f"/api/projects/{pid}/generate-plan").json()
    s1, s2, s3 = planned["scenes"]

    # Upload real tiny clip on scene 2 before changing workflow/model
    clip_tmp = tmp_path / "src_s2.mp4"
    _make_small_mp4(clip_tmp, freq=520, duration=1.5)
    with clip_tmp.open("rb") as fh:
        r_upv = client.post(
            f"/api/projects/{pid}/scenes/{s2['id']}/upload-video",
            files={"file": ("s2.mp4", fh, "video/mp4")},
        )
    assert r_upv.status_code == 200

    # Export passes right now and contains structured continuity sections
    r_exp_ok = client.get(f"/api/projects/{pid}/export-flow-pack")
    assert r_exp_ok.status_code == 200
    txt = r_exp_ok.text
    assert "=== DANH SÁCH TÀI NGUYÊN THAM CHIẾU (INGREDIENTS) ===" in txt
    assert "=== BẢNG CHUYỂN TIẾP TRẠNG THÁI (START -> ACTION ONCE -> END) ===" in txt
    assert "=== CHECKLIST DUYỆT TỪNG CLIP TRƯỚC KHI GHÉP ===" in txt
    assert "Tuýp xanh 100g" in txt
    assert "MỤC CHƯA XÁC MINH" in txt
    assert "@GiongBacChinh" in txt

    # Switch to veo3_fast + change packaging_details -> must become stale, block copy/export (400), AND preserve Scene 2 video!
    r_chg = client.put(
        f"/api/projects/{pid}",
        json={
            "flow_model": "veo3_fast",
            "continuity_profile": {
                **planned["continuity_profile"],
                "packaging_details": "Tuýp xanh nắp bật trắng",
                "workflow_mode": "frames_to_video",
            },
        },
    )
    assert r_chg.status_code == 200
    stale_proj = r_chg.json()
    assert stale_proj["script"].get("continuity_plan_stale") is True
    assert stale_proj["script"].get("clip_continuity_mismatch_warning")
    assert stale_proj["scenes"][1]["video_url"]  # Scene 2 uploaded clip was preserved!

    assert client.get(f"/api/projects/{pid}/validated-flow-prompts").status_code == 400
    assert client.get(f"/api/projects/{pid}/export-flow-pack").status_code == 400


def test_5_single_scene_clip_review_and_isolated_replacement(tmp_path: Path, monkeypatch):
    """Per-scene review checklist persists per scene; replacing scene 2 resets ONLY scene 2 review and preserves scenes 1 & 3."""
    client = _setup_temp_workspace(tmp_path, monkeypatch)
    proj = client.post(
        "/api/projects",
        json={"name": "Phấn Nước Cushion 01", "brand_name": "Aura", "category": "makeup", "scene_count": 3},
    ).json()
    pid = proj["id"]
    planned = client.post(f"/api/projects/{pid}/generate-plan").json()
    s1, s2, s3 = planned["scenes"]

    # Upload 3 clips (tiny 1.5s)
    for idx, sc in enumerate((s1, s2, s3), start=1):
        cpath = tmp_path / f"clip_{idx}.mp4"
        _make_small_mp4(cpath, freq=400 + idx * 50, duration=1.5)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"clip_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )

    # Approve Scene 1 & Scene 3, mark Scene 2 as replace_needed
    assert (
        client.put(
            f"/api/projects/{pid}/scenes/{s1['id']}/clip-review",
            json={
                "product_match": True,
                "logo_color_match": True,
                "hands_bg_match": True,
                "voice_match": True,
                "motion_continuity_match": True,
                "decision": "approved",
                "notes": "Cảnh 1 chuẩn",
            },
        ).status_code
        == 200
    )
    assert (
        client.put(
            f"/api/projects/{pid}/scenes/{s2['id']}/clip-review",
            json={
                "product_match": False,
                "logo_color_match": True,
                "hands_bg_match": True,
                "voice_match": True,
                "motion_continuity_match": False,
                "decision": "replace_needed",
                "notes": "Cảnh 2 bị lặp thao tác đóng nắp",
            },
        ).status_code
        == 200
    )
    r_s3 = client.put(
        f"/api/projects/{pid}/scenes/{s3['id']}/clip-review",
        json={
            "product_match": True,
            "logo_color_match": True,
            "hands_bg_match": True,
            "voice_match": True,
            "motion_continuity_match": True,
            "decision": "approved",
            "notes": "Cảnh 3 khớp màu",
        },
    )
    assert r_s3.status_code == 200

    # Replace ONLY Scene 2 video clip
    new_c2 = tmp_path / "clip_2_v2.mp4"
    _make_small_mp4(new_c2, freq=700, duration=1.5)
    with new_c2.open("rb") as fh:
        after_replace = client.post(
            f"/api/projects/{pid}/scenes/{s2['id']}/upload-video",
            files={"file": ("clip_2_v2.mp4", fh, "video/mp4")},
        ).json()

    by_idx = {sc["scene_index"]: sc for sc in after_replace["scenes"]}
    assert by_idx[1]["clip_review"]["decision"] == "approved"
    assert by_idx[1]["clip_review"]["notes"] == "Cảnh 1 chuẩn"
    assert by_idx[3]["clip_review"]["decision"] == "approved"
    assert by_idx[3]["clip_review"]["notes"] == "Cảnh 3 khớp màu"
    # Scene 2 review reset cleanly to pending for re-check after single-clip replacement
    assert by_idx[2]["clip_review"]["decision"] == "pending"
    assert "chờ kiểm tra lại" in by_idx[2]["clip_review"]["notes"]
    assert by_idx[1]["video_url"] and by_idx[2]["video_url"] and by_idx[3]["video_url"]


def _approve_scene(client: TestClient, pid: str, sid: str, note: str = "Đạt") -> dict:
    r = client.put(
        f"/api/projects/{pid}/scenes/{sid}/clip-review",
        json={
            "product_match": True,
            "logo_color_match": True,
            "hands_bg_match": True,
            "voice_match": True,
            "motion_continuity_match": True,
            "decision": "approved",
            "notes": note,
        },
    )
    assert r.status_code == 200, r.text
    return r.json()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_6_regenerate_compatible_preserves_clips_hashes_final_and_respects_offline_only(
    tmp_path: Path, monkeypatch
):
    """TASK-004 r2 (3a, 3c): Regenerating compatible plan preserves scene IDs, clip paths/SHA-256, prior final video, marks reviews stale, skips network Gemini in offline_only, and preserves all data on plan error."""
    client = _setup_temp_workspace(tmp_path, monkeypatch)
    # Create 3x8s project
    proj = client.post(
        "/api/projects",
        json={
            "name": "Kem Chống Nắng Nâng Tông",
            "brand_name": "SunSafe",
            "category": "beauty",
            "pov_setting": "desk",
            "voice_style": "female_north",
            "flow_model": "omni_flash",
            "scene_count": 3,
            "clip_duration_sec": 8,
        },
    ).json()
    pid = proj["id"]
    client.post(
        f"/api/projects/{pid}/upload-products",
        files=[("files", ("sun_anchor.png", _make_png_bytes("white"), "image/png"))],
    )
    planned = client.post(f"/api/projects/{pid}/generate-plan").json()
    old_scene_ids = [sc["id"] for sc in planned["scenes"]]

    # Upload 3 valid 8.0s clips and approve all 3 -> commercial render succeeds (720 frames / 24.0s)
    for idx, sc in enumerate(planned["scenes"], start=1):
        clip_src = tmp_path / f"s{idx}_8s.mp4"
        _make_small_mp4(clip_src, freq=420 + idx * 40, duration=8.0)
        with clip_src.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"s{idx}_8s.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )
        _approve_scene(client, pid, sc["id"], f"Duyệt {idx}")

    rendered = client.post(
        f"/api/projects/{pid}/render-final",
        json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
    )
    assert rendered.status_code == 200, rendered.text
    r_data = rendered.json()
    assert r_data["final_probe"]["video_frames"] == 720
    assert r_data["final_probe"]["video_duration_sec"] == 24.0
    assert r_data["final_probe"]["width"] == 1080 and r_data["final_probe"]["height"] == 1920
    assert r_data["final_probe"]["fps"] == 30.0
    final_mp4 = Path(r_data["output_video_path"])
    final_bytes = final_mp4.read_bytes()
    srt_file = final_mp4.parent / "subtitles.srt"
    assert srt_file.is_file() and "00:00:16,000 --> 00:00:24,000" in srt_file.read_text(encoding="utf-8")

    # Record exact scene clip paths and SHA-256 digests before regeneration
    pre_scenes = r_data["scenes"]
    pre_clip_paths = [Path(sc["video_path"]) for sc in pre_scenes]
    pre_clip_hashes = [_sha256(p) for p in pre_clip_paths]

    # (3c) Simulated failure mid-regeneration must preserve ALL scenes, clip links, reviews, and prior final video
    with patch("app.main.generate_plan_with_gemini", new=AsyncMock(side_effect=RuntimeError("simulated planner crash"))):
        r_err = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": False})
        assert r_err.status_code == 500
    after_err = client.get(f"/api/projects/{pid}").json()
    assert [sc["id"] for sc in after_err["scenes"]] == old_scene_ids
    assert [_sha256(Path(sc["video_path"])) for sc in after_err["scenes"]] == pre_clip_hashes
    assert all(sc["clip_review"]["decision"] == "approved" for sc in after_err["scenes"])
    assert final_mp4.read_bytes() == final_bytes

    # Switch profile & voice_style (marks stale) and set a fake Gemini API key -> offline_only MUST NOT hit network!
    db.update_settings({"gemini_api_key": "mock-gemini", "gemini_model": "gemini-2.5-flash"})
    r_upd = client.put(
        f"/api/projects/{pid}",
        json={
            "voice_style": "male_north",
            "continuity_profile": {
                **after_err["continuity_profile"],
                "packaging_details": "Tuýp cam trắng 50ml",
            },
        },
    )
    assert r_upd.status_code == 200
    stale_view = r_upd.json()
    assert stale_view["script"]["continuity_plan_stale"] is True
    assert all(sc["clip_review"]["stale"] is True for sc in stale_view["scenes"])

    with patch("app.providers.httpx.AsyncClient.post", side_effect=AssertionError("offline_only called network!")):
        r_regen = client.post(
            f"/api/projects/{pid}/generate-plan",
            json={"offline_only": True},
        )
    assert r_regen.status_code == 200, r_regen.text
    regen = r_regen.json()
    assert regen["script"]["planner_source"] == "offline_template"
    reloaded = client.get(f"/api/projects/{pid}").json()

    # Compatible structure preserved scene IDs, clip paths, clip SHA-256 digests, and final output bytes!
    assert [sc["id"] for sc in reloaded["scenes"]] == old_scene_ids
    assert [Path(sc["video_path"]) for sc in reloaded["scenes"]] == pre_clip_paths
    assert [_sha256(Path(sc["video_path"])) for sc in reloaded["scenes"]] == pre_clip_hashes
    assert final_mp4.read_bytes() == final_bytes
    assert all(sc["clip_review"]["decision"] == "pending" for sc in reloaded["scenes"])
    assert all(sc["clip_review"]["stale"] is True for sc in reloaded["scenes"])
    assert reloaded["script"]["clip_continuity_mismatch_warning"]


def test_7_structural_change_blocks_with_409_and_clones_backup_safely(
    tmp_path: Path, monkeypatch
):
    """TASK-004 r2 (3b): Changing scene_count or clip_duration_sec when clips exist blocks with 409 unless confirmed; confirmed reset clones backup with all media intact."""
    client = _setup_temp_workspace(tmp_path, monkeypatch)
    proj = client.post(
        "/api/projects",
        json={"name": "Nồi Chiên Mini 2L", "brand_name": "HomePro", "category": "home", "scene_count": 3, "clip_duration_sec": 8},
    ).json()
    pid = proj["id"]
    planned = client.post(f"/api/projects/{pid}/generate-plan").json()
    c1 = tmp_path / "home1.mp4"
    _make_small_mp4(c1, freq=480, duration=1.5)
    with c1.open("rb") as fh:
        assert (
            client.post(
                f"/api/projects/{pid}/scenes/{planned['scenes'][0]['id']}/upload-video",
                files={"file": ("home1.mp4", fh, "video/mp4")},
            ).status_code
            == 200
        )
    pre_clip_sha = _sha256(Path(client.get(f"/api/projects/{pid}").json()["scenes"][0]["video_path"]))

    # Change scene_count 3 -> 4 (structural change)
    client.put(f"/api/projects/{pid}", json={"scene_count": 4})
    r_conflict = client.post(f"/api/projects/{pid}/generate-plan")
    assert r_conflict.status_code == 409
    assert "clip" in r_conflict.json()["detail"].lower()

    # Original scenes and uploaded clip remain completely untouched after 409
    still_intact = client.get(f"/api/projects/{pid}").json()
    assert len(still_intact["scenes"]) == 3
    assert _sha256(Path(still_intact["scenes"][0]["video_path"])) == pre_clip_sha

    # Confirm reset with automatic backup clone -> creates backup project preserving 3 scenes & original clip SHA-256
    r_confirmed = client.post(
        f"/api/projects/{pid}/generate-plan",
        json={"offline_only": True, "allow_structural_reset": True, "preserve_backup_project": True},
    )
    assert r_confirmed.status_code == 200, r_confirmed.text
    confirmed_data = r_confirmed.json()
    backup_id = confirmed_data.get("backup_project_id")
    assert backup_id
    assert len(confirmed_data["scenes"]) == 4

    backup_proj = client.get(f"/api/projects/{backup_id}").json()
    assert len(backup_proj["scenes"]) == 3
    assert _sha256(Path(backup_proj["scenes"][0]["video_path"])) == pre_clip_sha


def test_8_one_click_export_without_mandatory_review_gate_draft_and_single_replace(
    tmp_path: Path, monkeypatch
):
    """TASK-006 (updating TASK-004 r2 semantics per BOSS directive): PUT /clip-review still prevents fake approval without clip/5 checks, but final /render-final exports in one click even on replace_needed/pending (emitting non-blocking review_warnings without auto-approving), keeps optional draft isolated, and preserves other clips when replacing one scene."""
    client = _setup_temp_workspace(tmp_path, monkeypatch)
    proj = client.post(
        "/api/projects",
        json={"name": "Son Thỏi Lì Matte 05", "brand_name": "LuxeVN", "category": "makeup", "scene_count": 3, "clip_duration_sec": 8},
    ).json()
    pid = proj["id"]
    planned = client.post(f"/api/projects/{pid}/generate-plan").json()
    s1, s2, s3 = planned["scenes"]

    # 1. Optional manual review endpoint still rejects fake approval before clip exists on disk
    r_no_clip = client.put(
        f"/api/projects/{pid}/scenes/{s1['id']}/clip-review",
        json={
            "product_match": True,
            "logo_color_match": True,
            "hands_bg_match": True,
            "voice_match": True,
            "motion_continuity_match": True,
            "decision": "approved",
        },
    )
    assert r_no_clip.status_code == 400

    # Upload 3x8s clips
    for idx, sc in enumerate((s1, s2, s3), start=1):
        cpath = tmp_path / f"mk_{idx}.mp4"
        _make_small_mp4(cpath, freq=410 + idx * 60, duration=8.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"mk_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )

    # 2. Optional manual review endpoint still rejects fake approval when one checklist tick is False
    r_missing_tick = client.put(
        f"/api/projects/{pid}/scenes/{s1['id']}/clip-review",
        json={
            "product_match": True,
            "logo_color_match": True,
            "hands_bg_match": False,
            "voice_match": True,
            "motion_continuity_match": True,
            "decision": "approved",
        },
    )
    assert r_missing_tick.status_code == 400

    # Approve Scene 1 and Scene 3 optionally, mark Scene 2 replace_needed
    _approve_scene(client, pid, s1["id"], "Cảnh 1 OK")
    _approve_scene(client, pid, s3["id"], "Cảnh 3 OK")
    assert (
        client.put(
            f"/api/projects/{pid}/scenes/{s2['id']}/clip-review",
            json={
                "product_match": True,
                "logo_color_match": False,
                "hands_bg_match": True,
                "voice_match": True,
                "motion_continuity_match": False,
                "decision": "replace_needed",
                "notes": "Cảnh 2 sai màu nắp & mở lặp",
            },
        ).status_code
        == 200
    )

    # 3. TASK-006: Optional draft preview still outputs separately into draft_preview_9_16.mp4 WITHOUT overwriting final
    r_draft = client.post(
        f"/api/projects/{pid}/render-final",
        json={"voice_option": "keep_clip_audio", "bgm_choice": "none", "is_draft": True},
    )
    assert r_draft.status_code == 200, r_draft.text
    d_draft = r_draft.json()
    assert d_draft["is_draft"] is True
    assert d_draft["draft_video_url"]
    assert not d_draft["output_video_url"]
    assert d_draft["status"] != "completed"
    assert d_draft["commercial_quality_verified"] is False
    assert any("Cảnh 2" in w for w in d_draft.get("review_warnings", []))

    # 4. TASK-006: Final export is NO LONGER blocked by replace_needed — succeeds in one click with non-blocking warning and never auto-approves
    r_warn_export = client.post(
        f"/api/projects/{pid}/render-final",
        json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
    )
    assert r_warn_export.status_code == 200, r_warn_export.text
    d_warn = r_warn_export.json()
    assert d_warn["status"] == "completed"
    assert d_warn["output_video_url"]
    assert d_warn["commercial_quality_verified"] is False
    assert any("Cảnh 2" in w and "cần thay clip" in w for w in d_warn.get("review_warnings", []))
    by_idx_before_rep = {sc["scene_index"]: sc for sc in d_warn["scenes"]}
    assert by_idx_before_rep[2]["clip_review"]["decision"] == "replace_needed"

    # 5. Replace ONLY Scene 2 -> Scenes 1 & 3 remain untouched/approved; Scene 2 resets to pending; one-click final export succeeds while Scene 2 stays pending
    c2_v2 = tmp_path / "mk_2_v2.mp4"
    _make_small_mp4(c2_v2, freq=680, duration=8.0)
    with c2_v2.open("rb") as fh:
        after_rep = client.post(
            f"/api/projects/{pid}/scenes/{s2['id']}/upload-video",
            files={"file": ("mk_2_v2.mp4", fh, "video/mp4")},
        ).json()
    by_idx = {sc["scene_index"]: sc for sc in after_rep["scenes"]}
    assert by_idx[1]["clip_review"]["decision"] == "approved"
    assert by_idx[3]["clip_review"]["decision"] == "approved"
    assert by_idx[2]["clip_review"]["decision"] == "pending"

    r_final_ok = client.post(
        f"/api/projects/{pid}/render-final",
        json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
    )
    assert r_final_ok.status_code == 200, r_final_ok.text
    final_data = r_final_ok.json()
    assert final_data["status"] == "completed"
    assert final_data["commercial_quality_verified"] is False
    assert final_data["final_probe"]["video_frames"] == 720
    assert final_data["final_probe"]["video_duration_sec"] == 24.0
    assert final_data["final_probe"]["width"] == 1080 and final_data["final_probe"]["height"] == 1920
    assert final_data["final_probe"]["fps"] == 30.0
    assert final_data["audio_report"]["keep_clip_audio"] is True
    assert Path(final_data["output_video_path"]).with_name("subtitles.srt").is_file()
    by_idx_after = {sc["scene_index"]: sc for sc in final_data["scenes"]}
    assert by_idx_after[2]["clip_review"]["decision"] == "pending"
