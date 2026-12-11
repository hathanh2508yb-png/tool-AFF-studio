"""Offline tests for TASK-003: Northern Vietnamese voice lock, Gemini enforcement, speech duration estimates & API consistency."""

from __future__ import annotations

import asyncio
import json
import shutil
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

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
    assert format_price_spoken_vi(950) == "950 đồng"
    assert format_price_spoken_vi(129000) == "129 nghìn đồng"
    assert format_price_spoken_vi(129500) == "129 nghìn 500 đồng"
    assert format_price_spoken_vi(1_500_000) == "1 triệu 500 nghìn đồng"
    assert format_price_spoken_vi(12_450_500) == "12 triệu 450 nghìn 500 đồng"

    long_plan = generate_offline_plan(
        product_name="Combo Máy Xay Cầm Tay Đa Năng Công Suất Lớn Kèm Cối Thủy Tinh Cao Cấp",
        brand_name="GiaDungChinhHang",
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
    assert long_plan["speech_warnings"], "Expected duration estimate warning for long spoken text on 4s clip"
    assert all("ước tính" in w.lower() for w in long_plan["speech_warnings"])
    assert all(est["is_audio_measurement"] is False for est in long_plan["scene_speech_estimates"])
    # Verify dialogue still keeps full product name and price without truncation
    assert "12 triệu 450 nghìn 500 đồng" in long_plan["voiceover_vi"]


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
