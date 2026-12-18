"""Offline regression tests for TASK-007: concise Flow dialogue, clean simple actions, zero fabrication, and continuity."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, main  # noqa: E402
from app.intelligence import (  # noqa: E402
    CATEGORIES,
    POV_SETTINGS,
    _extract_dialogue_line,
    estimate_speech_duration_vi,
    generate_offline_plan,
)


def _setup_client(tmp_path: Path, monkeypatch) -> TestClient:
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()
    return TestClient(main.app)


def _png_bytes(color: str = "red") -> bytes:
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


def test_1_boss_makeup_fixture_concise_dialogue_and_clean_3_scene_prompts(
    tmp_path: Path, monkeypatch
) -> None:
    """BOSS fixture (3CE Hazy Lip Clay 4g, long props, 246000 VND, 3x8s, female_north, auto) yields <=18 spoken units/scene, >=1s silent tail, exact price, clean actions, matching SFX, minimalist background, and valid copy/export."""
    client = _setup_client(tmp_path, monkeypatch)
    r_create = client.post(
        "/api/projects",
        json={
            "name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
            "brand_name": "3CE",
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "flow_model": "omni_flash",
            "product_price_vnd": 246000,
            "props_text": "chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh",
            "deal_text": "",
        },
    )
    assert r_create.status_code == 200
    pid = r_create.json()["id"]

    r_up = client.post(
        f"/api/projects/{pid}/upload-products",
        files=[("files", ("3ce_lip.png", _png_bytes("crimson"), "image/png"))],
    )
    assert r_up.status_code == 200

    planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    assert planned["script"]["speech_warnings"] == []
    assert "không bảo đảm" in planned["script"]["voice_disclaimer_vi"].lower()
    assert "not a start frame" in planned["scenes"][1]["prompt_flow"].lower()
    assert "not a start frame" in planned["scenes"][2]["prompt_flow"].lower()
    assert "không gọi đây là start frame" in planned["script"]["flow_workflow_guidance_vi"].lower()

    vp = client.get(f"/api/projects/{pid}/validated-flow-prompts")
    assert vp.status_code == 200, vp.text
    pack = client.get(f"/api/projects/{pid}/export-flow-pack")
    assert pack.status_code == 200, pack.text
    assert "không phải start frame" in pack.text.lower() or "không gọi là start frame" in pack.text.lower()

    scenes = planned["scenes"]
    assert len(scenes) == 3
    for sc in scenes:
        line = _extract_dialogue_line(sc["prompt_flow"])
        est = estimate_speech_duration_vi(line, 8, f"Cảnh {sc['scene_index']}", voice_style="female_north")
        assert not est["is_over_estimate"], (sc["scene_index"], line, est)
        assert est["spoken_units"] <= 18, (sc["scene_index"], line, est["spoken_units"])
        assert est["estimated_sec_high"] <= 7.0, (sc["scene_index"], line, est["estimated_sec_high"])
        assert "max 2 hands" in sc["prompt_flow"].lower()
        assert "no mirrors, bottles, mugs" in sc["prompt_flow"].lower()

    s1_low = scenes[0]["prompt_flow"].lower()
    s2_low = scenes[1]["prompt_flow"].lower()
    s3_low = scenes[2]["prompt_flow"].lower()

    # Scene 1: liquid-wand lipstick in Ingredients mode keeps uncapped tube upright at upper left + smooth oval doe-foot wand + palm down, no cap click
    assert "one uncapped lip tube stands upright and still on the upper-left tabletop" in s1_low and "no cap click" in s1_low
    assert "slightly flattened oval doe-foot tip with a smooth, fine velvet surface" in s1_low
    assert "open the cap" not in s1_low
    assert "outside the crop" not in s1_low
    # Scene 2: timed swatch beats on back of left hand keeping tube upright at upper left, NO fingertip blend, NO duplicate dialogue
    assert "0–3s: say “mình quẹt nhẹ một nét thôi.” left hand still. lower the flat tip to bare skin on the center of the back of the left hand (mid-hand, well below the knuckles) at 1s." in s2_low
    assert "4–6.5s: hold the wand at frame right. with the finished swatch visible, say “một lớp trên tay mình đây.”" in s2_low
    assert "outside the crop" not in s2_low
    assert "tán nhẹ" not in s2_low and "open the cap" not in s2_low
    # Scene 3: keeps tube upright at upper left and wand fixed, gently tilts left hand to show swatch, NO blend/re-swatch, NO cap sound, NO cart pointing
    assert "one uncapped lip tube stands upright and still on the upper-left tabletop" in s3_low and "keep the stripe unchanged" in s3_low
    assert "outside the crop" not in s3_low
    assert "no blending" in s3_low and "do not point at cart" in s3_low
    assert "no cap click or second swatch sound" in s3_low
    # Exact price preserved in Scene 3 dialogue & voiceover_vi
    assert "246 nghìn đồng" in _extract_dialogue_line(scenes[2]["prompt_flow"]).lower()
    assert "246 nghìn đồng" in planned["script"]["voiceover_vi"].lower()


def test_2_no_fabrication_when_props_and_deal_blank_across_all_7_categories() -> None:
    """When props_text and deal_text are blank, zero example_props, zero example_deal, and zero unverified 'chính hãng'/'chuẩn hãng' may appear."""
    for cat_key, cat_cfg in CATEGORIES.items():
        plan = generate_offline_plan(
            product_name=f"Mẫu Thử {cat_key.upper()}",
            brand_name="TestBrand",
            price_vnd=150000,
            props_text="",
            deal_text="",
            theme_color="sky",
            mode="google_flow_135k",
            cost_tier="google_flow_135k",
            category=cat_key,
            pov_setting="auto",
            voice_style="female_north",
            scene_count=3,
            clip_duration_sec=8,
        )
        all_vi_text = " ".join(
            [
                plan["hook_text"],
                plan["voiceover_vi"],
                plan["posting_pack"]["caption"],
                plan["posting_pack"]["pinned_comment"],
                *(sc["caption_vi"] for sc in plan["scenes"]),
            ]
        ).lower()
        assert cat_cfg["example_props"].lower() not in all_vi_text
        assert cat_cfg["example_deal"].lower() not in all_vi_text
        assert "chính hãng" not in all_vi_text
        assert "chuẩn hãng" not in all_vi_text
        assert "chất son kem bùn mịn lì" not in all_vi_text


def test_3_matrix_2_to_5_scenes_4_to_10s_asmr_no_speech_and_long_price_cta() -> None:
    """Matrix check across 2-5 scenes, 4-10s durations, all 7 categories, asmr_soft, no_speech, and long price switching safely to cart CTA."""
    for dur in (4, 5, 6, 8, 10):
        for vstyle in ("female_north", "asmr_soft", "no_speech"):
            for sc_cnt in (2, 3, 4, 5):
                plan = generate_offline_plan(
                    product_name="Tinh Chất Dưỡng Ẩm Test",
                    brand_name="DermaTest",
                    price_vnd=199000,
                    props_text="",
                    deal_text="",
                    theme_color="mint",
                    mode="google_flow_135k",
                    cost_tier="google_flow_135k",
                    category="beauty",
                    pov_setting="auto",
                    voice_style=vstyle,
                    scene_count=sc_cnt,
                    clip_duration_sec=dur,
                )
                assert len(plan["scenes"]) == sc_cnt
                assert plan["speech_warnings"] == [], (dur, vstyle, sc_cnt, plan["speech_warnings"])
                if vstyle == "no_speech":
                    assert plan["voiceover_vi"] == ""
                    assert all("No spoken dialogue." in s["prompt_flow"] for s in plan["scenes"])
                else:
                    for est in plan["scene_speech_estimates"]:
                        assert not est["is_over_estimate"], (dur, vstyle, est)
                    # Check no mid-word cut
                    assert "…" not in plan["voiceover_vi"]

    # Long price on 4s switches cleanly to CTA without inventing a rounded/false price
    p_long_price = generate_offline_plan(
        product_name="Máy Hút Bụi Cầm Tay Mini",
        brand_name="HomeClean",
        price_vnd=12_450_500,
        props_text="",
        deal_text="",
        theme_color="sky",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="home",
        scene_count=3,
        clip_duration_sec=4,
    )
    s3_line = _extract_dialogue_line(p_long_price["scenes"][2]["prompt_flow"]).lower()
    assert "giỏ" in s3_line
    assert "12.4" not in s3_line and "12.5" not in s3_line and "13 triệu" not in s3_line


def test_4_gemini_mock_overlong_dialogue_fallback_manual_edit_gate_and_one_click_render(
    tmp_path: Path, monkeypatch
) -> None:
    """Gemini returning overlong Scene 2 dialogue auto-shortens & syncs; manual edit over length fails HTTP 400 while valid short edit passes & syncs; already-uploaded 3x8s clips still render 1-click cleanly."""
    client = _setup_client(tmp_path, monkeypatch)
    r_create = client.post(
        "/api/projects",
        json={
            "name": "Son Dưỡng Có Màu Test",
            "brand_name": "LipLab",
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "product_price_vnd": 185000,
        },
    )
    pid = r_create.json()["id"]
    layout_lock = POV_SETTINGS["auto"]["layout_lock_en"]

    overlong_payload = {
        "voiceover_vi": "Quá dài",
        "voiceover_en": "Review",
        "caption": "Caption",
        "pinned_comment": "Link giỏ góc trái.",
        "scenes": [
            {
                "scene_index": 1,
                "prompt_image": f"Photo {layout_lock} Son Dưỡng Có Màu Test",
                "prompt_video": "Rotate closed Son Dưỡng Có Màu Test",
                "prompt_flow": f'{layout_lock} Son Dưỡng Có Màu Test. Dialogue: "Xem cận vỏ Son Dưỡng Có Màu Test nhé."',
                "caption_vi": "Cảnh 1",
            },
            {
                "scene_index": 2,
                "prompt_image": f"Photo {layout_lock} Son Dưỡng Có Màu Test",
                "prompt_video": "Open and swatch once Son Dưỡng Có Màu Test",
                "prompt_flow": (
                    f'{layout_lock} Son Dưỡng Có Màu Test. '
                    'Dialogue: "Bây giờ mình mở nắp quệt thử một nét lên mu bàn tay rồi kể thật chi tiết về chất son mịn lì lâu trôi thơm dịu không khô môi suốt tám tiếng cho mọi người xem nha."'
                ),
                "caption_vi": "Cảnh 2",
            },
            {
                "scene_index": 3,
                "prompt_image": f"Photo {layout_lock} Son Dưỡng Có Màu Test",
                "prompt_video": "Tilt tested swatch Son Dưỡng Có Màu Test",
                "prompt_flow": f'{layout_lock} Son Dưỡng Có Màu Test. Dialogue: "Giá khoảng 185 nghìn đồng ở giỏ góc trái nhé."',
                "caption_vi": "Cảnh 3",
            },
        ],
    }

    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": json.dumps(overlong_payload)}]}}]}

    db.update_settings({"gemini_api_key": "mock-gemini", "gemini_model": "gemini-3.5-flash-lite"})
    with patch("app.providers.httpx.AsyncClient.post", new=AsyncMock(return_value=FakeResp())):
        planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": False}).json()

    assert planned["script"]["speech_warnings"] == []
    s2_line = _extract_dialogue_line(planned["scenes"][1]["prompt_flow"])
    assert not estimate_speech_duration_vi(s2_line, 8, voice_style="female_north")["is_over_estimate"]
    assert s2_line in planned["script"]["voiceover_vi"]

    # Manual edit exceeding 8s spoken budget -> HTTP 400
    s2_id = planned["scenes"][1]["id"]
    orig_s2_flow = planned["scenes"][1]["prompt_flow"]
    too_long_edit = orig_s2_flow.replace(
        s2_line,
        "Mình mở nắp quệt thử lên tay rồi phân tích cực kỳ dài dòng chi tiết từng thành phần dưỡng ẩm và bảng màu suốt cả ngày nhé mọi người ơi.",
    )
    r_bad_edit = client.put(f"/api/projects/{pid}/scenes/{s2_id}", json={"prompt_flow": too_long_edit})
    assert r_bad_edit.status_code == 400
    assert "dễ bị cụt lời" in r_bad_edit.json()["detail"]

    # Valid concise manual edit -> HTTP 200 & synced to voiceover_vi + export
    short_edit = orig_s2_flow.replace(s2_line, "Quệt thử một nét lên tay cho mọi người xem nhé.")
    r_ok_edit = client.put(f"/api/projects/{pid}/scenes/{s2_id}", json={"prompt_flow": short_edit})
    assert r_ok_edit.status_code == 200, r_ok_edit.text
    assert "Quệt thử một nét lên tay cho mọi người xem nhé." in r_ok_edit.json()["script"]["voiceover_vi"]

    # Upload 3x8s synthetic clips -> TASK-006 one-click export STILL works without mandatory review and keeps 720 frames / 24s / native audio
    for idx, sc in enumerate(r_ok_edit.json()["scenes"], start=1):
        cpath = tmp_path / f"t7_{idx}.mp4"
        _make_small_mp4(cpath, freq=430 + idx * 50, duration=8.0)
        with cpath.open("rb") as fh:
            assert (
                client.post(
                    f"/api/projects/{pid}/scenes/{sc['id']}/upload-video",
                    files={"file": (f"t7_{idx}.mp4", fh, "video/mp4")},
                ).status_code
                == 200
            )
    r_render = client.post(f"/api/projects/{pid}/render-final", json={})
    assert r_render.status_code == 200, r_render.text
    fin = r_render.json()
    assert fin["final_probe"]["width"] == 1080 and fin["final_probe"]["height"] == 1920
    assert fin["final_probe"]["fps"] == 30.0
    assert fin["final_probe"]["video_frames"] == 720
    assert fin["final_probe"]["video_duration_sec"] == 24.0
    assert fin["audio_report"]["keep_clip_audio"] is True
    assert Path(fin["output_video_path"]).with_name("subtitles.srt").is_file()


def test_5_reference_assets_roles_explicit_pov_preserved_and_reload(
    tmp_path: Path, monkeypatch
) -> None:
    """Zero images works safely without claiming 100%; 3 multi-role images route secondary details strictly to matching scenes; explicit pov_setting (rattan_mat) is preserved across reload."""
    client = _setup_client(tmp_path, monkeypatch)

    # Zero-image project
    p0 = client.post(
        "/api/projects",
        json={"name": "Chưa Tải Ảnh SP", "brand_name": "B0", "category": "general", "pov_setting": "rattan_mat"},
    ).json()["id"]
    pl0 = client.post(f"/api/projects/{p0}/generate-plan", json={"offline_only": True}).json()
    assert POV_SETTINGS["rattan_mat"]["layout_lock_en"] in pl0["scenes"][0]["prompt_flow"]
    assert "bảo đảm" not in pl0["script"]["voice_disclaimer_vi"] or "không bảo đảm" in pl0["script"]["voice_disclaimer_vi"].lower()

    # 3-image multi-role project
    p3 = client.post(
        "/api/projects",
        json={"name": "Son Thỏi Đa Ảnh", "brand_name": "B3", "category": "makeup", "pov_setting": "vanity_bath"},
    ).json()["id"]
    up3 = client.post(
        f"/api/projects/{p3}/upload-products",
        files=[
            ("files", ("anchor_main.png", _png_bytes("red"), "image/png")),
            ("files", ("swatch_tex.png", _png_bytes("orange"), "image/png")),
            ("files", ("result_end.png", _png_bytes("pink"), "image/png")),
        ],
    ).json()
    assets = up3["continuity_profile"]["reference_assets"]
    assets[1]["role"] = "texture_inside"
    assets[2]["role"] = "test_result"
    client.put(f"/api/projects/{p3}", json={"continuity_profile": {**up3["continuity_profile"], "reference_assets": assets}})

    pl3 = client.post(f"/api/projects/{p3}/generate-plan", json={"offline_only": True}).json()
    s1, s2, s3 = pl3["scenes"]
    anchor_file = pl3["continuity_profile"]["primary_anchor_filename"]
    assert anchor_file in s1["prompt_flow"] and anchor_file in s2["prompt_flow"] and anchor_file in s3["prompt_flow"]
    assert "texture_inside" not in s1["prompt_flow"]
    assert "texture_inside" in s2["prompt_flow"]
    assert "test_result" in s3["prompt_flow"]

    reloaded = client.get(f"/api/projects/{p3}").json()
    assert reloaded["pov_setting"] == "vanity_bath"
    assert len(reloaded["continuity_profile"]["reference_assets"]) == 3
