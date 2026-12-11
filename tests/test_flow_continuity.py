"""Offline test suite for TASK-004: Flow Reference Continuity (product, hands, workflow, progression, clip review)."""

from __future__ import annotations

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
