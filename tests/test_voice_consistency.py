"""Offline tests for TASK-003: Northern Vietnamese voice lock, Gemini enforcement, speech duration estimates & API consistency."""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from app import db
from app.intelligence import (
    CATEGORIES,
    DEFAULT_VOICE_STYLE,
    POV_SETTINGS,
    VOICE_STYLES,
    format_price_spoken_vi,
    generate_offline_plan,
)
from app.main import app
from app.providers import generate_plan_with_gemini
from app.video_engine import run_ffmpeg


def _make_synth_clip(dest: Path, duration_sec: float, color: str = "red", freq_hz: int = 440) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(
        [
            "-f", "lavfi", "-i", f"color=c={color}:s=1080x1920:r=30:d={duration_sec:.3f}",
            "-f", "lavfi", "-i", f"sine=frequency={freq_hz}:sample_rate=44100:duration={duration_sec:.3f}",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest",
            str(dest),
        ]
    )
    return dest


def _make_wav(dest: Path, duration_sec: float, freq_hz: int = 260) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(
        [
            "-f", "lavfi", "-t", f"{duration_sec:.3f}",
            "-i", f"sine=frequency={freq_hz}:sample_rate=44100",
            "-af", "volume=0.7",
            str(dest),
        ]
    )
    return dest


def test_1_default_northern_female_across_2_to_5_scenes_and_categories() -> None:
    assert DEFAULT_VOICE_STYLE == "female_north"
    expected_lock = VOICE_STYLES["female_north"]["voice_lock_en"]
    layout_lock = POV_SETTINGS["rattan_mat"]["layout_lock_en"]

    forbidden_claims_or_southern = (
        "trợ giá sâu",
        "kẻo hết mã",
        "bám màu ổn áp",
        "quá trời",
        "mê liền",
        "khui liền",
        "lụm ngay",
    )

    for cat in ("food", "beauty", "makeup", "home", "tech", "fashion", "general"):
        for scene_count in (2, 3, 4, 5):
            plan = generate_offline_plan(
                product_name=f"Sản phẩm {cat.upper()} Test",
                brand_name="ThuongHieuX",
                price_vnd=189000,
                props_text="kết cấu rõ nét thực tế",
                deal_text="",
                theme_color="sky",
                mode="google_flow_135k",
                cost_tier="google_flow_135k",
                category=cat,
                pov_setting="rattan_mat",
                scene_count=scene_count,
                clip_duration_sec=8,
            )
            assert plan["voice_style"] == "female_north"
            assert plan["voice_profile"]["speaker_id"] == "VN-NORTH-F1"
            assert plan["voice_profile"]["dialect"] == "northern_vietnamese"
            assert len(plan["scenes"]) == scene_count

            combined_vi = f"{plan['voiceover_vi']} {plan['posting_pack']['caption']} {plan['posting_pack']['pinned_comment']}".lower()
            assert f"sản phẩm {cat} test" in plan["voiceover_vi"].lower()
            if scene_count >= 3:
                assert "189 nghìn đồng" in plan["voiceover_vi"].lower()
            assert "189k" in combined_vi
            for bad in forbidden_claims_or_southern:
                assert bad not in combined_vi, f"Unexpected phrase '{bad}' in {cat}/{scene_count}"

            for sc in plan["scenes"]:
                pflow = sc["prompt_flow"]
                assert expected_lock in pflow
                assert layout_lock in pflow
                assert layout_lock in sc["prompt_image"]
                assert 'Dialogue (' in pflow
                assert "100% locked" not in pflow


def test_2_male_north_asmr_no_speech_and_legacy_preservation(tmp_path: Path) -> None:
    # Male North
    p_male = generate_offline_plan(
        product_name="Tai Nghe Pro M1",
        brand_name="TechViet",
        price_vnd=259000,
        props_text="hộp sạc nhám gọn",
        deal_text="",
        theme_color="desk" if "desk" in POV_SETTINGS else "sky",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="tech",
        pov_setting="desk",
        voice_style="male_north",
        scene_count=3,
    )
    assert p_male["voice_profile"]["speaker_id"] == "VN-NORTH-M1"
    assert p_male["voice_profile"]["gender"] == "male"
    assert all(VOICE_STYLES["male_north"]["voice_lock_en"] in s["prompt_flow"] for s in p_male["scenes"])

    # ASMR soft Northern
    p_asmr = generate_offline_plan(
        product_name="Sữa Rửa Mặt Dịu Nhẹ",
        brand_name="SkincareX",
        price_vnd=145000,
        props_text="bọt mịn nhẹ",
        deal_text="",
        theme_color="mint",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="beauty",
        pov_setting="vanity_bath",
        voice_style="asmr_soft",
        scene_count=3,
    )
    assert p_asmr["voice_profile"]["speaker_id"] == "VN-NORTH-ASMR1"
    assert all(VOICE_STYLES["asmr_soft"]["voice_lock_en"] in s["prompt_flow"] for s in p_asmr["scenes"])

    # Strict no_speech -> NO dialogue cues anywhere
    p_nospeech = generate_offline_plan(
        product_name="Bánh Mochi",
        brand_name="Tiệm Bánh",
        price_vnd=99000,
        props_text="nhân chảy",
        deal_text="",
        theme_color="peach",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="food",
        pov_setting="snack_shop",
        voice_style="no_speech",
        scene_count=4,
    )
    assert p_nospeech["voiceover_vi"] == ""
    assert p_nospeech["voiceover_en"] == ""
    assert p_nospeech["speech_warnings"] == []
    for sc in p_nospeech["scenes"]:
        assert VOICE_STYLES["no_speech"]["voice_lock_en"] in sc["prompt_flow"]
        assert "No spoken dialogue." in sc["prompt_flow"]
        assert "Dialogue (" not in sc["prompt_flow"]

    # Legacy DB preservation (male_south / female_young stay intact on reload!)
    test_db = tmp_path / "legacy.db"
    db.init_db(test_db)
    legacy_proj = db.create_project(
        {
            "name": "Legacy Project South",
            "brand_name": "OldBrand",
            "voice_style": "male_south",
            "mode": "google_flow_135k",
            "cost_tier": "google_flow_135k",
        },
        db_path=test_db,
    )
    reloaded = db.get_project(legacy_proj["id"], db_path=test_db)
    assert reloaded is not None and reloaded["voice_style"] == "male_south"
    p_legacy = generate_offline_plan(
        product_name=reloaded["name"],
        brand_name=reloaded["brand_name"],
        price_vnd=120000,
        props_text="",
        deal_text="",
        theme_color="sky",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        voice_style=reloaded["voice_style"],
    )
    assert p_legacy["voice_style"] == "male_south"
    assert all(VOICE_STYLES["male_south"]["voice_lock_en"] in s["prompt_flow"] for s in p_legacy["scenes"])


def test_3_long_prices_and_speech_duration_estimate_warnings() -> None:
    """TASK-007 (updating TASK-003 semantics): offline planner proactively selects concise complete lines & cart CTA when prices are too long for clip duration, while estimate_speech_duration_vi still conservatively flags overlong text/numbers."""
    from app.intelligence import _extract_dialogue_line, estimate_speech_duration_vi

    assert format_price_spoken_vi(950) == "950 đồng"
    assert format_price_spoken_vi(129000) == "129 nghìn đồng"
    assert format_price_spoken_vi(129500) == "129 nghìn 500 đồng"
    assert format_price_spoken_vi(1_500_000) == "1 triệu 500 nghìn đồng"
    assert format_price_spoken_vi(12_450_500) == "12 triệu 450 nghìn 500 đồng"

    # Proactive concise selection on 4s clip: picks clean complete short lines & switches 12_450_500 price to cart CTA without distorting price
    long_plan = generate_offline_plan(
        product_name="Combo Máy Xay Cầm Tay Đa Năng Công Suất Lớn Kèm Cối Thủy Tinh Cao Cấp",
        brand_name="GiaDungViet",
        price_vnd=12_450_500,
        props_text="xay nhuyễn nhanh, lưỡi dao sáu cánh dày dặn tháo rời vệ sinh rất tiện lợi trong căn bếp nhỏ",
        deal_text="",
        theme_color="gold",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="home",
        pov_setting="kitchen_table",
        voice_style="female_north",
        scene_count=3,
        clip_duration_sec=4,
    )
    assert long_plan["speech_warnings"] == []
    assert all(est["is_audio_measurement"] is False for est in long_plan["scene_speech_estimates"])
    assert all(not est["is_over_estimate"] for est in long_plan["scene_speech_estimates"])
    for sc in long_plan["scenes"]:
        line = _extract_dialogue_line(sc["prompt_flow"])
        assert line and not line.endswith("…")
    assert "giỏ" in _extract_dialogue_line(long_plan["scenes"][2]["prompt_flow"]).lower()
    assert "12.5" not in long_plan["voiceover_vi"]

    # Direct conservative duration estimator counts numbers, acronyms, and warns on overlong lines
    overlong_est = estimate_speech_duration_vi(
        "Thỏi 3CE Hazy Lip Clay 246 nghìn đồng này có chất kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn không lộ rãnh môi ạ.",
        target_duration_sec=8,
        scene_label="Cảnh 2",
    )
    assert overlong_est["is_over_estimate"] is True
    assert overlong_est["is_audio_measurement"] is False
    assert overlong_est["spoken_units"] > overlong_est["recommended_max_units"]
    assert "ước tính" in overlong_est["warning"].lower()


def test_4_gemini_mock_enforces_missing_locks_and_fallbacks_on_contradictions() -> None:
    layout_lock = POV_SETTINGS["rattan_mat"]["layout_lock_en"]
    female_lock = VOICE_STYLES["female_north"]["voice_lock_en"]
    nospeech_lock = VOICE_STYLES["no_speech"]["voice_lock_en"]

    def _run_with_mock_response(raw_text: str, voice_style: str = "female_north") -> dict:
        class FakeResp:
            def raise_for_status(self) -> None:
                return None

            def json(self) -> dict:
                return {"candidates": [{"content": {"parts": [{"text": raw_text}]}}]}

        class FakeClient:
            def __init__(self, *args, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def post(self, *args, **kwargs):
                return FakeResp()

        async def _go():
            with patch("app.providers.httpx.AsyncClient", FakeClient):
                return await generate_plan_with_gemini(
                    api_key="mock-gemini",
                    gemini_model="gemini-2.5-flash",
                    product_name="Serum B5 Phục Hồi",
                    brand_name="SkinLab",
                    price_vnd=245000,
                    props_text="thấm nhanh nhẹ mặt",
                    deal_text="",
                    theme_color="sky",
                    mode="google_flow_135k",
                    cost_tier="google_flow_135k",
                    category="beauty",
                    pov_setting="rattan_mat",
                    voice_style=voice_style,
                    scene_count=3,
                    clip_duration_sec=8,
                )

        return asyncio.run(_go())

    # (a) Gemini omits voice_lock_en and layout_lock_en -> deterministically re-injected!
    payload_missing_locks = {
        "voiceover_vi": "Mọi người xem kỹ em Serum B5 Phục Hồi trên tay mình nhé.",
        "voiceover_en": "Reviewing Serum B5.",
        "caption": "Serum B5 Phục Hồi SkinLab",
        "pinned_comment": "Link giỏ hàng góc trái ạ.",
        "scenes": [
            {
                "scene_index": i,
                "prompt_image": f"Hands-only photo of Serum B5 Phục Hồi scene {i}",
                "prompt_video": "Tilting Serum B5 Phục Hồi gently",
                "prompt_flow": f'POV Serum B5 Phục Hồi scene {i}. Dialogue: "Mình cầm Serum B5 Phục Hồi quay cận cảnh {i} đây nhé."',
                "caption_vi": f"Cảnh {i}",
            }
            for i in (1, 2, 3)
        ],
    }
    res_reinjected = _run_with_mock_response(json.dumps(payload_missing_locks), "female_north")
    assert res_reinjected["planner_source"] == "gemini:gemini-2.5-flash"
    for sc in res_reinjected["scenes"]:
        assert female_lock in sc["prompt_flow"]
        assert layout_lock in sc["prompt_flow"]
        assert layout_lock in sc["prompt_image"]
        assert "CONSISTENCY LOCK:" in sc["prompt_flow"]

    # (b) Gemini injects contradictory Southern accent -> fallback safely!
    payload_south_conflict = json.loads(json.dumps(payload_missing_locks))
    payload_south_conflict["scenes"][1]["prompt_flow"] = (
        'POV Serum B5 Phục Hồi with Southern Vietnamese Saigon accent. Dialogue: "Xem nè mọi người ơi."'
    )
    res_south = _run_with_mock_response(json.dumps(payload_south_conflict), "female_north")
    for sc in res_south["scenes"]:
        assert female_lock in sc["prompt_flow"]
        assert "saigon accent" not in sc["prompt_flow"].lower()

    # (c) Gemini injects contradictory male voice -> fallback safely!
    payload_male_conflict = json.loads(json.dumps(payload_missing_locks))
    payload_male_conflict["scenes"][0]["prompt_flow"] = (
        'POV Serum B5 Phục Hồi spoken in a male voice. Dialogue: "Chào anh em."'
    )
    res_male_conflict = _run_with_mock_response(json.dumps(payload_male_conflict), "female_north")
    assert all(female_lock in sc["prompt_flow"] for sc in res_male_conflict["scenes"])
    assert "male voice" not in res_male_conflict["scenes"][0]["prompt_flow"].lower()

    # (d) Gemini injects Dialogue when voice_style == no_speech -> strips voiceover & enforces strict silence!
    payload_nospeech_conflict = json.loads(json.dumps(payload_missing_locks))
    res_nospeech = _run_with_mock_response(json.dumps(payload_nospeech_conflict), "no_speech")
    assert res_nospeech["voiceover_vi"] == ""
    assert res_nospeech["voiceover_en"] == ""
    for sc in res_nospeech["scenes"]:
        assert nospeech_lock in sc["prompt_flow"]
        assert "No spoken dialogue." in sc["prompt_flow"]
        assert "Dialogue" not in sc["prompt_flow"]

    # (e) Invalid JSON -> safe offline fallback!
    res_invalid = _run_with_mock_response("{not valid json", "female_north")
    assert res_invalid["planner_source"].startswith("offline_fallback")
    assert all(female_lock in sc["prompt_flow"] for sc in res_invalid["scenes"])


def test_5_api_reload_export_flow_pack_and_timeline_720_regression(tmp_path: Path) -> None:
    s1 = _make_synth_clip(tmp_path / "v1.mp4", 8.0, color="red", freq_hz=440)
    s2 = _make_synth_clip(tmp_path / "v2.mp4", 8.0, color="green", freq_hz=550)
    s3 = _make_synth_clip(tmp_path / "v3.mp4", 8.0, color="blue", freq_hz=660)
    tts_wav = _make_wav(tmp_path / "tts_ok.wav", 6.0, freq_hz=300)

    with TestClient(app) as client:
        # New google_flow_135k project must default to female_north
        created = client.post(
            "/api/projects",
            json={
                "name": "Kem Dưỡng Ẩm B5",
                "brand_name": "DermaLocal",
                "category": "beauty",
                "pov_setting": "vanity_bath",
                "mode": "google_flow_135k",
                "cost_tier": "google_flow_135k",
                "scene_count": 3,
                "clip_duration_sec": 8,
            },
        ).json()
        pid = created["id"]
        try:
            assert created["voice_style"] == "female_north"
            plan = client.post(f"/api/projects/{pid}/generate-plan").json()
            assert plan["script"]["voice_style"] == "female_north"
            assert VOICE_STYLES["female_north"]["voice_lock_en"] in plan["script"]["voice_lock_en"]

            # Reload project and confirm voice lock & layout lock persisted
            reloaded = client.get(f"/api/projects/{pid}").json()
            assert reloaded["voice_style"] == "female_north"
            for sc in reloaded["scenes"]:
                assert VOICE_STYLES["female_north"]["voice_lock_en"] in sc["prompt_flow"]
                assert POV_SETTINGS["vanity_bath"]["layout_lock_en"] in sc["prompt_flow"]

            # Export Flow Pack includes Voice Lock, Speaker ID, honest guidance, no 100% guarantee
            pack = client.get(f"/api/projects/{pid}/export-flow-pack")
            assert pack.status_code == 200
            assert "VN-NORTH-F1" in pack.text
            assert VOICE_STYLES["female_north"]["voice_lock_en"] in pack.text
            assert POV_SETTINGS["vanity_bath"]["layout_lock_en"] in pack.text
            assert "không đảm bảo google flow đọc đúng 100%" in pack.text.lower()
            assert "KHÓA ĐỒNG NHẤT 100%" not in pack.text

            # Upload 3x8s clips and verify keep_clip_audio keeps native audio + 720 frames / 24.0s
            for idx, clip_p in enumerate((s1, s2, s3)):
                sid = reloaded["scenes"][idx]["id"]
                with open(clip_p, "rb") as fh:
                    assert client.post(
                        f"/api/projects/{pid}/scenes/{sid}/upload-video",
                        files={"file": (clip_p.name, fh, "video/mp4")},
                    ).status_code == 200
                assert client.put(
                    f"/api/projects/{pid}/scenes/{sid}/clip-review",
                    json={
                        "product_match": True,
                        "logo_color_match": True,
                        "hands_bg_match": True,
                        "voice_match": True,
                        "motion_continuity_match": True,
                        "decision": "approved",
                    },
                ).status_code == 200

            r_native = client.post(
                f"/api/projects/{pid}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_native.status_code == 200
            d_native = r_native.json()
            assert d_native["final_probe"]["video_frames"] == 720
            assert d_native["final_probe"]["video_duration_sec"] == 24.0
            assert d_native["audio_report"]["keep_clip_audio"] is True

            # Only when user explicitly selects TTS does render use TTS, keeping exact 720 frames
            async def fake_tts(text: str, voice: str, dest: Path):
                shutil.copy2(tts_wav, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_tts):
                r_tts = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Lời thoại kiểm thử", "bgm_choice": "soft_tvc"},
                )
            assert r_tts.status_code == 200
            d_tts = r_tts.json()
            assert d_tts["final_probe"]["video_frames"] == 720
            assert d_tts["final_probe"]["video_duration_sec"] == 24.0
            assert d_tts["audio_report"]["voiceover_ok"] is True
        finally:
            client.delete(f"/api/projects/{pid}")


def test_6_voice_change_marks_stale_blocks_export_copy_and_preserves_media(tmp_path: Path) -> None:
    s1 = _make_synth_clip(tmp_path / "m1.mp4", 8.0, color="red", freq_hz=440)
    s2 = _make_synth_clip(tmp_path / "m2.mp4", 8.0, color="green", freq_hz=550)
    s3 = _make_synth_clip(tmp_path / "m3.mp4", 8.0, color="blue", freq_hz=660)
    img = tmp_path / "prod.png"
    Image.new("RGB", (64, 64), (240, 210, 190)).save(img, "PNG")

    with TestClient(app) as client:
        created = client.post(
            "/api/projects",
            json={
                "name": "Sữa Rửa Mặt Bọt Mịn",
                "brand_name": "CleanViet",
                "category": "beauty",
                "pov_setting": "desk",
                "voice_style": "female_north",
                "scene_count": 3,
                "clip_duration_sec": 8,
            },
        ).json()
        pid = created["id"]
        try:
            with open(img, "rb") as imf:
                assert client.post(
                    f"/api/projects/{pid}/upload-products",
                    files=[("files", ("prod.png", imf, "image/png"))],
                ).status_code == 200
            planned = client.post(f"/api/projects/{pid}/generate-plan").json()
            scene_ids = [sc["id"] for sc in planned["scenes"]]
            for idx, cp in enumerate((s1, s2, s3)):
                with open(cp, "rb") as cf:
                    assert client.post(
                        f"/api/projects/{pid}/scenes/{scene_ids[idx]}/upload-video",
                        files={"file": (cp.name, cf, "video/mp4")},
                    ).status_code == 200
                assert client.put(
                    f"/api/projects/{pid}/scenes/{scene_ids[idx]}/clip-review",
                    json={
                        "product_match": True,
                        "logo_color_match": True,
                        "hands_bg_match": True,
                        "voice_match": True,
                        "motion_continuity_match": True,
                        "decision": "approved",
                    },
                ).status_code == 200
            rendered = client.post(
                f"/api/projects/{pid}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert rendered.status_code == 200
            out_video = Path(rendered.json()["output_video_path"])
            prior_out_bytes = out_video.read_bytes()

            # Switch voice_style from female_north -> male_north after plan & clips exist!
            upd_male = client.put(f"/api/projects/{pid}", json={"voice_style": "male_north"}).json()
            assert upd_male["script"]["voice_plan_stale"] is True
            assert "clip" in upd_male["script"]["clip_voice_mismatch_warning"].lower()
            assert len(upd_male["scenes"]) == 3
            assert len(upd_male["product_image_urls"]) == 1
            assert all(sc["video_url"] for sc in upd_male["scenes"])
            assert out_video.read_bytes() == prior_out_bytes

            # ALL prompt export/copy gates MUST reject (HTTP 400) instead of appending male lock to female prompt!
            assert client.get(f"/api/projects/{pid}/validated-flow-prompts").status_code == 400
            assert client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": scene_ids[0]}).status_code == 400
            assert client.get(f"/api/projects/{pid}/export-flow-pack").status_code == 400

            # Switch to no_speech -> still blocked until plan regenerated
            client.put(f"/api/projects/{pid}", json={"voice_style": "no_speech"})
            assert client.get(f"/api/projects/{pid}/validated-flow-prompts").status_code == 400
            assert client.get(f"/api/projects/{pid}/export-flow-pack").status_code == 400

            # Regenerate offline plan under no_speech -> clean strict NO-SPEECH only, empty voiceover_vi
            client.post(f"/api/projects/{pid}/generate-plan")
            vp_ns = client.get(f"/api/projects/{pid}/validated-flow-prompts")
            pack_ns = client.get(f"/api/projects/{pid}/export-flow-pack")
            assert vp_ns.status_code == 200 and pack_ns.status_code == 200
            assert "AUDIO LOCK (STRICT NO-SPEECH)" in vp_ns.json()["copy_all_text"]
            assert "VN-NORTH-F1" not in pack_ns.text
            assert "Dialogue (" not in pack_ns.text

            # Regenerate under male_north -> ONLY VN-NORTH-M1, zero VN-NORTH-F1!
            client.put(f"/api/projects/{pid}", json={"voice_style": "male_north"})
            client.post(f"/api/projects/{pid}/generate-plan")
            vp_male = client.get(f"/api/projects/{pid}/validated-flow-prompts")
            pack_male = client.get(f"/api/projects/{pid}/export-flow-pack")
            assert vp_male.status_code == 200 and pack_male.status_code == 200
            assert "VN-NORTH-M1" in pack_male.text
            assert "VN-NORTH-F1" not in pack_male.text
            assert "NO-SPEECH" not in pack_male.text
            assert out_video.read_bytes() == prior_out_bytes
        finally:
            client.delete(f"/api/projects/{pid}")


def test_7_manual_scene_edit_gate_legacy_reload_and_voiceover_sync() -> None:
    female_lock = VOICE_STYLES["female_north"]["voice_lock_en"]
    male_lock = VOICE_STYLES["male_north"]["voice_lock_en"]
    layout_lock = POV_SETTINGS["cafe"]["layout_lock_en"]

    with TestClient(app) as client:
        # 1. Reload legacy male_south project -> keeps male_south & passes export/copy cleanly
        p_leg = client.post(
            "/api/projects",
            json={"name": "Cà Phê Sữa Đá", "category": "food", "pov_setting": "cafe", "voice_style": "male_south"},
        ).json()
        pid_leg = p_leg["id"]
        # 2. Create active female_north project for manual scene-edit gate tests
        p_cur = client.post(
            "/api/projects",
            json={"name": "Son Dưỡng Lì", "category": "makeup", "pov_setting": "cafe", "voice_style": "female_north"},
        ).json()
        pid_cur = p_cur["id"]
        try:
            client.post(f"/api/projects/{pid_leg}/generate-plan")
            leg_reloaded = client.get(f"/api/projects/{pid_leg}").json()
            assert leg_reloaded["voice_style"] == "male_south"
            assert client.get(f"/api/projects/{pid_leg}/validated-flow-prompts").status_code == 200
            assert "VN-LEGACY-MS1" in client.get(f"/api/projects/{pid_leg}/export-flow-pack").text

            plan = client.post(f"/api/projects/{pid_cur}/generate-plan").json()
            sc1 = plan["scenes"][0]
            sid1 = sc1["id"]
            orig_flow = sc1["prompt_flow"]

            # Reject stripped lock
            r_no_lock = client.put(
                f"/api/projects/{pid_cur}/scenes/{sid1}",
                json={"prompt_flow": orig_flow.replace(female_lock, "")},
            )
            assert r_no_lock.status_code == 400
            assert client.get(f"/api/projects/{pid_cur}").json()["scenes"][0]["prompt_flow"] == orig_flow

            # Reject duplicate lock (e.g. old + new or doubled lock)
            r_dup = client.put(
                f"/api/projects/{pid_cur}/scenes/{sid1}",
                json={"prompt_flow": f"{orig_flow} {male_lock}"},
            )
            assert r_dup.status_code == 400

            # Reject same gender + Northern dialect wrong speaker ID (VN-NORTH-F2 or VN-LEGACY-F1)
            r_wrong_spk = client.put(
                f"/api/projects/{pid_cur}/scenes/{sid1}",
                json={"prompt_flow": orig_flow.replace("VN-NORTH-F1", "VN-NORTH-F2")},
            )
            assert r_wrong_spk.status_code == 400

            # Reject missing spoken Dialogue in active spoken profile
            r_missing_dlg = client.put(
                f"/api/projects/{pid_cur}/scenes/{sid1}",
                json={"prompt_flow": orig_flow.split("Dialogue")[0]},
            )
            assert r_missing_dlg.status_code == 400

            # Valid edit keeping exact female_lock & layout_lock -> HTTP 200 AND re-syncs voiceover_vi & estimates!
            new_line = "Thỏi Son Dưỡng Lì này nhìn vỏ chắc tay lắm mọi người ạ."
            prefix = orig_flow.split('Dialogue (')[0]
            valid_edited = f'{prefix}Dialogue ({VOICE_STYLES["female_north"]["flow_prompt"]}): "{new_line}"'
            assert female_lock in valid_edited and layout_lock in valid_edited
            r_ok = client.put(
                f"/api/projects/{pid_cur}/scenes/{sid1}",
                json={"prompt_flow": valid_edited},
            )
            assert r_ok.status_code == 200, r_ok.text
            synced = r_ok.json()
            assert new_line in synced["script"]["voiceover_vi"]
            vp_ok = client.get(f"/api/projects/{pid_cur}/validated-flow-prompts", params={"scene_id": sid1})
            assert vp_ok.status_code == 200
            assert new_line in vp_ok.json()["prompt_flow"]

            # Reject spoken dialogue injected into no_speech scene
            client.put(f"/api/projects/{pid_cur}", json={"voice_style": "no_speech"})
            ns_plan = client.post(f"/api/projects/{pid_cur}/generate-plan").json()
            ns_sid = ns_plan["scenes"][0]["id"]
            ns_flow = ns_plan["scenes"][0]["prompt_flow"]
            r_ns_talk = client.put(
                f"/api/projects/{pid_cur}/scenes/{ns_sid}",
                json={"prompt_flow": f'{ns_flow} Dialogue: "Nói chèn vào không lời"'},
            )
            assert r_ns_talk.status_code == 400
        finally:
            client.delete(f"/api/projects/{pid_leg}")
            client.delete(f"/api/projects/{pid_cur}")


def test_8_gemini_mock_rejects_same_gender_dialect_foreign_speaker_lock() -> None:
    layout_lock = POV_SETTINGS["desk"]["layout_lock_en"]
    female_lock = VOICE_STYLES["female_north"]["voice_lock_en"]
    foreign_north_female_lock = (
        "VOICE CONSISTENCY LOCK (SPEAKER VN-NORTH-F2 — DO NOT CHANGE SPEAKER OR ACCENT ACROSS SCENES): "
        "Single consistent young Northern Vietnamese (Hanoi) female reviewer voice."
    )

    payload = {
        "voiceover_vi": "Mọi người xem kỹ sản phẩm Bút Kẻ Mắt trên tay mình nhé.",
        "voiceover_en": "Reviewing eyeliner.",
        "caption": "Bút Kẻ Mắt",
        "pinned_comment": "Link giỏ hàng góc trái ạ.",
        "scenes": [
            {
                "scene_index": 1,
                "prompt_image": f"Hands-only POV photo of Bút Kẻ Mắt {layout_lock}",
                "prompt_video": "Tilting Bút Kẻ Mắt",
                "prompt_flow": (
                    f'{layout_lock} Subject: Bút Kẻ Mắt. {foreign_north_female_lock} '
                    f'Dialogue: "Xem Bút Kẻ Mắt trên tay mình nhé."'
                ),
                "caption_vi": "Cảnh 1",
            },
            {
                "scene_index": 2,
                "prompt_image": f"Hands-only POV photo of Bút Kẻ Mắt {layout_lock}",
                "prompt_video": "Testing Bút Kẻ Mắt",
                "prompt_flow": (
                    f'{layout_lock} Subject: Bút Kẻ Mắt. '
                    f'Dialogue: "Nét vẽ Bút Kẻ Mắt rất mảnh nhé."'
                ),
                "caption_vi": "Cảnh 2",
            },
        ],
    }

    class FakeResp:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"candidates": [{"content": {"parts": [{"text": json.dumps(payload)}]}}]}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, *args, **kwargs):
            return FakeResp()

    async def _go():
        with patch("app.providers.httpx.AsyncClient", FakeClient):
            return await generate_plan_with_gemini(
                api_key="mock-gemini",
                gemini_model="gemini-2.5-flash",
                product_name="Bút Kẻ Mắt",
                brand_name="BrandEye",
                price_vnd=99000,
                props_text="nét mảnh",
                deal_text="",
                theme_color="sky",
                mode="google_flow_135k",
                cost_tier="google_flow_135k",
                category="makeup",
                pov_setting="desk",
                voice_style="female_north",
                scene_count=2,
                clip_duration_sec=8,
            )

    res = asyncio.run(_go())
    # Scene 1 MUST reject VN-NORTH-F2 (same gender + dialect, different speaker ID) and fallback to VN-NORTH-F1
    for sc in res["scenes"]:
        assert female_lock in sc["prompt_flow"]
        assert "VN-NORTH-F2" not in sc["prompt_flow"]
        assert sc["prompt_flow"].upper().count("VOICE CONSISTENCY LOCK") == 1


def test_9_frontend_app_js_copy_and_export_gate_via_jsc() -> None:
    jsc = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc")
    assert jsc.is_file(), "macOS JavaScriptCore CLI not found"
    app_js = Path(__file__).resolve().parent.parent / "static" / "app.js"
    harness = f"""
const clipboardWrites = [];
const toastLogs = [];
const fetchCalls = [];
let mockResponses = [];
const mockEl = () => ({{
  value: "",
  textContent: "",
  innerHTML: "",
  className: "",
  src: "",
  href: "",
  options: [{{ value: "female_north" }}],
  classList: {{ add(){{}}, remove(){{}}, toggle(){{}} }},
  appendChild(){{}},
  removeAttribute(){{}},
  addEventListener(){{}},
  click(){{}},
  remove(){{}},
  setAttribute(){{}},
  querySelector(){{ return mockEl(); }},
}});
const toastEl = mockEl();
Object.defineProperty(toastEl, "textContent", {{
  set(v) {{ toastLogs.push(v); }},
  get() {{ return toastLogs[toastLogs.length - 1] || ""; }},
}});
const elCache = {{
  toast: toastEl,
  btnGeneratePlan: null,
  inpVoiceStyle: Object.assign(mockEl(), {{ value: "female_north" }}),
}};
let fakeTextareas = [];
var window = {{ _toastTimer: null, addEventListener(){{}} }};
var document = {{
  getElementById: (id) => (id in elCache ? elCache[id] : (elCache[id] = mockEl())),
  querySelectorAll: (sel) => sel.indexOf("sc-pflow") >= 0 ? fakeTextareas : [],
  createElement: () => mockEl(),
  body: mockEl(),
}};
var navigator = {{
  clipboard: {{
    writeText: (txt) => {{ clipboardWrites.push(txt); return Promise.resolve(); }}
  }}
}};
var URL = {{ createObjectURL: () => "blob:mock", revokeObjectURL(){{}} }};
function setTimeout(fn) {{ return 0; }}
function clearTimeout() {{}}
function fetch(url, opts) {{
  if (url.indexOf("/api/compliance-check") >= 0) {{
    return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ is_clean: true, flag_count: 0, flags: [] }}) }});
  }}
  if (url.indexOf("/api/cost-estimate") >= 0) {{
    return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ with_reserve_vnd: 0, base_cost_vnd: 0, ai_images_count: 0, ai_video_seconds: 0, target_duration_sec: 24, resolution: "1080p", under_10k_vnd: true }}) }});
  }}
  if (url.indexOf("/api/win-index") >= 0) {{
    return Promise.resolve({{ ok: true, status: 200, json: () => Promise.resolve({{ score: 85, badge: "win", commission_per_order_vnd: 15000, break_even_orders: 0, verdict: "OK" }}) }});
  }}
  fetchCalls.push({{ url, method: (opts && opts.method) || "GET", body: opts && opts.body }});
  const next = mockResponses.shift() || {{ ok: true, status: 200, jsonData: {{}}, textData: "", blobData: {{}} }};
  return Promise.resolve({{
    ok: next.ok,
    status: next.status,
    json: () => Promise.resolve(next.jsonData),
    text: () => Promise.resolve(next.textData || ""),
    blob: () => Promise.resolve(next.blobData || {{}}),
  }});
}}

load("{app_js.as_posix()}");

const baseProj = {{
  id: "p1",
  name: "SP",
  category: "food",
  pov_setting: "auto",
  voice_style: "female_north",
  script: {{ voiceover_vi: "ok", speech_warnings: [] }},
  posting_pack: {{}},
  scenes: [
    {{ id: "s1", scene_index: 1, role: "Cảnh 1", prompt_flow: "SAVED_S1" }},
    {{ id: "s2", scene_index: 2, role: "Cảnh 2", prompt_flow: "SAVED_S2" }},
  ],
}};

async function runTests() {{
  // Case A: Edited textarea awaits PUT before GET /validated-flow-prompts and copies verified text
  state.project = JSON.parse(JSON.stringify(baseProj));
  const updatedProj = JSON.parse(JSON.stringify(baseProj));
  updatedProj.scenes[0].prompt_flow = "VERIFIED_AFTER_PUT_S1";
  mockResponses = [
    {{ ok: true, status: 200, jsonData: updatedProj }},
    {{ ok: true, status: 200, jsonData: {{ ok: true, prompt_flow: "VERIFIED_AFTER_PUT_S1" }} }},
  ];
  const okA = await copyValidatedSceneFlow("s1", "DIRTY_EDITED_S1");
  if (!okA || clipboardWrites.length !== 1 || clipboardWrites[0] !== "VERIFIED_AFTER_PUT_S1") {{
    throw new Error("Case A clipboard mismatch");
  }}
  if (fetchCalls[0].method !== "PUT" || fetchCalls[1].url.indexOf("validated-flow-prompts?scene_id=s1") < 0) {{
    throw new Error("Case A ordering mismatch");
  }}

  // Case B: PUT fails HTTP 400 (stripped lock) -> zero clipboard writes!
  clipboardWrites.length = 0; fetchCalls.length = 0; toastLogs.length = 0;
  state.project = JSON.parse(JSON.stringify(baseProj));
  mockResponses = [
    {{ ok: false, status: 400, jsonData: {{ detail: "Thiếu khối khóa giọng chuẩn" }} }},
  ];
  const okB = await copyValidatedSceneFlow("s1", "STRIPPED_LOCK_S1");
  if (okB !== false || clipboardWrites.length !== 0 || toastLogs.length === 0 || toastLogs[0].indexOf("Không thể copy") < 0) {{
    throw new Error("Case B false clipboard write");
  }}

  // Case C: copyAllValidatedFlow flushes dirty textarea then blocks on 400 stale error without copying stale state.project.scenes
  clipboardWrites.length = 0; fetchCalls.length = 0; toastLogs.length = 0;
  state.project = JSON.parse(JSON.stringify(baseProj));
  fakeTextareas = [{{ getAttribute: () => "s1", value: "SAVED_S1" }}];
  mockResponses = [
    {{ ok: false, status: 400, jsonData: {{ detail: "Kịch bản lệch hồ sơ giọng" }} }},
  ];
  const okC1 = await copyAllValidatedFlow();
  if (okC1 !== false || clipboardWrites.length !== 0) {{
    throw new Error("Case C1 stale copy leaked");
  }}
  // Now Case C2: backend returns 200 verified copy_all_text
  mockResponses = [
    {{ ok: true, status: 200, jsonData: {{ ok: true, copy_all_text: "VERIFIED_ALL_SCENES" }} }},
  ];
  const okC2 = await copyAllValidatedFlow();
  if (!okC2 || clipboardWrites.length !== 1 || clipboardWrites[0] !== "VERIFIED_ALL_SCENES") {{
    throw new Error("Case C2 verified copy all failed");
  }}

  // Case D: downloadValidatedFlowPack rejects HTTP 400 with clear Vietnamese toast
  toastLogs.length = 0; fetchCalls.length = 0;
  mockResponses = [
    {{ ok: false, status: 400, jsonData: {{ detail: "Stale lock blocked" }} }},
  ];
  const okD = await downloadValidatedFlowPack({{ preventDefault(){{}} }});
  if (okD !== false || toastLogs.length === 0 || toastLogs[0].indexOf("Không thể xuất") < 0) {{
    throw new Error("Case D export error not caught");
  }}
  print("JSC_ALL_4_CASES_PASS");
}}

runTests().catch((err) => {{
  print("JSC_ERROR: " + err.message);
}});
drainMicrotasks();
"""
    proc = subprocess.run(
        [str(jsc), "-e", harness],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout
    assert "JSC_ALL_4_CASES_PASS" in proc.stdout, proc.stdout

