"""Automated end-to-end tests for AffiliStudio v2.0."""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app import db
from app.intelligence import (
    CATEGORIES,
    POV_SETTINGS,
    build_cost_estimate,
    calculate_win_index,
    check_tiktok_vn_compliance,
    generate_offline_plan,
)
from app.main import app
from app.providers import (
    _clean_tts_text,
    build_runware_image_payload,
    build_runware_poll_payload,
    build_runware_upload_payload,
    build_runware_video_payload,
    synthesize_voiceover_edge_tts,
)
from app.video_engine import (
    _fit_tiktok_caption_layout,
    create_ken_burns_clip,
    create_reverse_clip,
    create_smoke_brand_outro,
    detect_audio_levels,
    ensure_default_bgm,
    extract_last_frame,
    normalize_and_upscale_clip,
    render_tiktok_text_overlay_png,
    run_ffmpeg,
    stitch_final_video,
    write_srt_and_posting_pack,
)


def test_db_persistence_resume_and_costs(tmp_path: Path) -> None:
    test_db = tmp_path / "test_affili_v2.db"
    db.init_db(test_db)

    proj = db.create_project(
        {
            "name": "Bánh Trung Thu Khoai Môn Mochi",
            "brand_name": "Tiệm Bánh",
            "category": "food",
            "pov_setting": "snack_shop",
            "voice_style": "female_young",
            "mode": "google_flow_135k",
            "cost_tier": "google_flow_135k",
            "product_price_vnd": 129000,
            "commission_pct": 15.0,
        },
        db_path=test_db,
    )
    pid = proj["id"]
    assert proj["category"] == "food"
    assert proj["pov_setting"] == "snack_shop"

    scenes = db.replace_project_scenes(
        pid,
        [
            {"scene_index": 1, "role": "Scene 1", "duration_sec": 8.0, "render_mode": "ken_burns_0d", "prompt_flow": "POV food"},
            {"scene_index": 2, "role": "Scene 2", "duration_sec": 8.0, "render_mode": "ken_burns_0d", "prompt_flow": "POV cut"},
        ],
        db_path=test_db,
    )
    assert len(scenes) == 2
    assert scenes[0]["prompt_flow"] == "POV food"

    db.log_cost(pid, "image_generation", "runware", "bfl:flux@3-image-klein", 0.005, 25500, scenes[0]["id"], test_db)
    db.log_cost(pid, "video_generation", "runware", "minimax:4@1", 0.05, 25500, scenes[0]["id"], test_db)

    reloaded = db.get_project(pid, db_path=test_db)
    assert reloaded is not None
    expected_vnd = round(0.005 * 25500) + round(0.05 * 25500)
    assert reloaded["actual_cost_vnd"] == expected_vnd
    assert reloaded["scenes"][0]["cost_vnd"] == expected_vnd


def test_multiniche_pov_plans_and_cost_estimator() -> None:
    assert len(CATEGORIES) >= 7
    assert "makeup" in CATEGORIES
    assert len(POV_SETTINGS) == 13
    assert "cafe" in POV_SETTINGS

    for cat in ("food", "beauty", "makeup", "home", "tech", "fashion", "general"):
        for tier in ("google_flow_135k", "zero_cost", "anua_tvc"):
            plan = generate_offline_plan(
                product_name=f"Test {cat}",
                brand_name="BrandX",
                price_vnd=150000,
                props_text="",
                deal_text="",
                theme_color="sky",
                mode=tier,
                cost_tier=tier,
                category=cat,
                pov_setting="convenience_store",
                voice_style="female_young",
            )
            assert len(plan["scenes"]) == 3
            assert all(s["render_mode"] != "smoke_outro_0d" for s in plan["scenes"])
            assert all(s["prompt_flow"] for s in plan["scenes"])
            assert "hands-only" in plan["scenes"][0]["prompt_flow"].lower()
            assert "no human face" in plan["scenes"][0]["prompt_flow"].lower()
            assert "cheek" not in plan["scenes"][1]["prompt_flow"].lower()
            assert "convenience store" in plan["scenes"][0]["prompt_flow"].lower()

    # Universal Spatial Lock across ALL 13 POV_SETTINGS
    for skey, scfg in POV_SETTINGS.items():
        assert scfg.get("layout_lock_en", "").startswith("FIXED LAYOUT LOCK")
        assert "UPPER-LEFT" in scfg["layout_lock_en"]
        assert "UPPER-RIGHT" in scfg["layout_lock_en"]
        assert scfg.get("layout_lock_vi", "").strip()
        p_lock = generate_offline_plan(
            product_name="Bánh Mochi",
            brand_name="Tiệm Bánh",
            price_vnd=129000,
            props_text="cắt đôi kéo sợi",
            deal_text="",
            theme_color="peach",
            mode="google_flow_135k",
            cost_tier="google_flow_135k",
            category="food",
            pov_setting=skey,
        )
        for sc in p_lock["scenes"]:
            assert scfg["layout_lock_en"] in sc["prompt_flow"]
            assert scfg["layout_lock_en"] in sc["prompt_image"]

    # Lipstick/makeup plan (both explicit 'makeup' AND auto-routed from 'beauty')
    for chosen_cat in ("makeup", "beauty"):
        lip_plan = generate_offline_plan(
            product_name="Son Kem Bùn 3CE Hazy Lip Clay",
            brand_name="3CE",
            price_vnd=321000,
            props_text="chất son lì mịn như nhung, tán nhẹ lên màu chuẩn",
            deal_text="",
            theme_color="rose",
            mode="google_flow_135k",
            cost_tier="google_flow_135k",
            category=chosen_cat,
            pov_setting="rattan_mat",
        )
        vo_lower = lip_plan["voiceover_vi"].lower()
        assert "321 nghìn" in vo_lower
        assert "đổ dầu" not in vo_lower
        assert "lên bọt" not in vo_lower
        s1_flow = lip_plan["scenes"][0]["prompt_flow"].lower()
        s2_flow = lip_plan["scenes"][1]["prompt_flow"].lower()
        s3_flow = lip_plan["scenes"][2]["prompt_flow"].lower()
        assert "one open tube stands upright" in s1_flow and "no cap click" in s1_flow
        assert "tán nhẹ" not in s1_flow and "tán nhẹ" not in s2_flow
        assert "0–3s:" in s2_flow and "6.5–8s:" in s2_flow
        assert "same finished swatch" in s3_flow and "do not point at cart" in s3_flow
        assert "upper-left" in s1_flow and "upper-right" in s1_flow

    assert "321 nghìn" in _clean_tts_text("Giá tầm 321k thôi ạ")

    win = calculate_win_index(329000, 12.0, 8, 9, 4.9, 8, 6000)
    assert win["score"] >= 80
    bad = check_tiktok_vn_compliance("trị dứt điểm 100% rẻ nhất Shopee")
    assert not bad["is_clean"]

    est_flow = build_cost_estimate("google_flow_135k", "google_flow_135k", 25500)
    assert est_flow["with_reserve_vnd"] == 0


def test_runware_payload_builders(tmp_path: Path) -> None:
    img_path = tmp_path / "sample.png"
    Image.new("RGB", (64, 64), (255, 200, 180)).save(img_path, "PNG")
    up = build_runware_upload_payload(img_path, "uuid-up")
    assert up[0]["taskType"] == "imageUpload"
    im = build_runware_image_payload("food", "bfl:flux@3-image-klein", ref_image_id="ref-uuid")
    assert im[0]["referenceImages"] == ["ref-uuid"]
    vid = build_runware_video_payload("cut cake", "minimax:4@1", "first-uuid")
    assert vid[0]["inputs"]["frameImages"][0]["frame"] == "first"
    assert build_runware_poll_payload("u")[0]["taskType"] == "getResponse"


def test_end_to_end_audio_loudness_smoke_and_clip_audio(tmp_path: Path) -> None:
    colors = [(245, 210, 195), (235, 195, 180), (210, 235, 250)]
    imgs: list[Path] = []
    for i, col in enumerate(colors, start=1):
        p = tmp_path / f"frame_{i}.png"
        im = Image.new("RGB", (540, 960), col)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((140, 300, 400, 680), radius=30, fill=(255, 248, 245), outline=(120, 160, 220), width=4)
        d.text((200, 480), f"POV #{i}", fill=(40, 60, 100))
        im.save(p, "PNG")
        imgs.append(p)

    s1 = create_ken_burns_clip(imgs[0], tmp_path / "s1.mp4", duration_sec=3.5, zoom_direction="in")
    s2 = create_ken_burns_clip(imgs[1], tmp_path / "s2.mp4", duration_sec=3.5, zoom_direction="out")
    s4_rev = create_reverse_clip(s1, tmp_path / "s4_rev.mp4", trim_sec=2.5)
    last_png = extract_last_frame(s4_rev, tmp_path / "last.png")
    s4_smoke = create_smoke_brand_outro(
        base_image_path=last_png,
        dest_path=tmp_path / "s4_smoke.mp4",
        brand_name="AWSOOYOR",
        deal_text="Làm sạch dịu nhẹ • Không khô căng",
        theme_color="sky",
        duration_sec=3.5,
    )
    # Extract smoke mid-frame to verify smoke rendering visually
    smoke_mid = extract_last_frame(s4_smoke, tmp_path / "smoke_check.png")
    assert smoke_mid.exists()

    bgms = ensure_default_bgm()
    bgm_levels = detect_audio_levels(bgms["soft_tvc"])
    assert bgm_levels["mean_volume_db"] is not None and bgm_levels["mean_volume_db"] > -20.0

    # Local offline synthesized speech-envelope fixture so test_pipeline runs 100% offline
    vo_path = tmp_path / "vo.wav"
    run_ffmpeg(
        [
            "-f", "lavfi", "-t", "10.0",
            "-i", "sine=frequency=220:sample_rate=44100",
            "-af", "volume=1.0",
            str(vo_path),
        ]
    )
    assert vo_path.exists() and vo_path.stat().st_size > 2000

    final_mp4 = tmp_path / "final_output.mp4"
    thumb_jpg = tmp_path / "thumbnail.jpg"
    info = stitch_final_video(
        segment_paths=[s1, s2, s4_rev, s4_smoke],
        segment_captions=["", "Bọt mịn dày mềm", "", ""],
        output_mp4=final_mp4,
        thumbnail_jpg=thumb_jpg,
        bgm_path=bgms["soft_tvc"],
        voiceover_path=vo_path,
        anti_duplicate=False,
        keep_clip_audio=False,
    )
    assert final_mp4.exists()
    assert info["width"] == 1080 and info["height"] == 1920
    assert info["has_audio"] is True
    assert info["mean_volume_db"] is not None and info["mean_volume_db"] >= -20.0

    # Also verify keep_clip_audio=True (for Google Flow / handheld clips with native speech)
    flow_clip_1 = tmp_path / "flow1.mp4"
    flow_clip_2 = tmp_path / "flow2.mp4"
    run_ffmpeg(["-i", str(s1), "-f", "lavfi", "-t", "3.5", "-i", "sine=frequency=440:sample_rate=44100", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", str(flow_clip_1)])
    run_ffmpeg(["-i", str(s2), "-f", "lavfi", "-t", "3.5", "-i", "sine=frequency=550:sample_rate=44100", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", str(flow_clip_2)])
    n1 = normalize_and_upscale_clip(flow_clip_1, tmp_path / "n1.mp4", keep_audio=True)
    n2 = normalize_and_upscale_clip(flow_clip_2, tmp_path / "n2.mp4", keep_audio=True)
    flow_final = tmp_path / "flow_final.mp4"
    flow_info = stitch_final_video(
        segment_paths=[n1, n2],
        segment_captions=["Cảnh 1 POV", "Cảnh 2 POV"],
        output_mp4=flow_final,
        thumbnail_jpg=tmp_path / "flow_thumb.jpg",
        bgm_path=bgms["soft_tvc"],
        keep_clip_audio=True,
    )
    assert flow_info["has_audio"] is True
    assert flow_info["mean_volume_db"] is not None and flow_info["mean_volume_db"] >= -20.0

    srt, pack = write_srt_and_posting_pack(tmp_path, ["A", "B"], [3.0, 3.0], {"caption": "OK", "hashtags": ["#pov"]})
    assert srt.exists() and pack.exists()


def test_fastapi_v2_endpoints(tmp_path: Path) -> None:
    with TestClient(app) as client:
        r_idx = client.get("/")
        assert r_idx.status_code == 200
        assert "no-store" in r_idx.headers.get("cache-control", "")

        r_js = client.get("/static/app.js?v=2.3")
        assert r_js.status_code == 200
        assert "no-store" in r_js.headers.get("cache-control", "")

        r_health = client.get("/api/health")
        assert r_health.status_code == 200
        h = r_health.json()
        assert h["version"] == "2.2.0"
        assert len(h["categories"]) >= 7
        assert "makeup" in h["categories"]
        assert len(h["pov_settings"]) == 13
        for k in ("cafe", "grocery_store", "street_stall", "picnic", "car_interior", "convenience_store", "living_room", "desk", "snack_shop", "kitchen_table"):
            assert k in h["pov_settings"]
        assert "omni_flash" in h["flow_models"]

        # Verify long TikTok caption overlay never drops trailing words
        ov_path = tmp_path / "ov_long.png"
        long_cap = "Giỏ hàng mình để ngay góc trái, tranh thủ săn màu hot ngay hôm nay"
        render_tiktok_text_overlay_png(long_cap, ov_path)
        assert ov_path.exists()
        with Image.open(ov_path) as ov_img:
            assert ov_img.size == (1080, 1920)
            ov_draw = ImageDraw.Draw(ov_img)
            _, wrapped_out, _ = _fit_tiktok_caption_layout(ov_draw, long_cap)
            assert "ngay hôm nay" in wrapped_out.replace("\n", " ")

        # Create project with scene_count=4 and test multi-image append + single delete + flow-pack export
        p = client.post(
            "/api/projects",
            json={
                "name": "Bánh Trung Thu Test",
                "category": "food",
                "pov_setting": "grocery_store",
                "scene_count": 4,
                "clip_duration_sec": 8,
                "aspect_ratio": "9:16",
                "flow_model": "omni_flash",
            },
        ).json()
        pid = p["id"]
        try:
            img_a = tmp_path / "a.png"
            img_b = tmp_path / "b.png"
            Image.new("RGB", (64, 64), (255, 220, 180)).save(img_a, "PNG")
            Image.new("RGB", (64, 64), (220, 180, 255)).save(img_b, "PNG")

            with open(img_a, "rb") as fa:
                r1 = client.post(f"/api/projects/{pid}/upload-products", files=[("files", ("a.png", fa, "image/png"))])
            assert len(r1.json()["product_image_urls"]) == 1

            with open(img_b, "rb") as fb:
                r2 = client.post(f"/api/projects/{pid}/upload-products", files=[("files", ("b.png", fb, "image/png"))])
            assert len(r2.json()["product_image_urls"]) == 2

            r_del = client.delete(f"/api/projects/{pid}/product-images/0")
            assert len(r_del.json()["product_image_urls"]) == 1

            plan = client.post(f"/api/projects/{pid}/generate-plan").json()
            assert len(plan["scenes"]) == 4
            assert "[Omni Flash | 9:16 | 8s]" in plan["scenes"][0]["prompt_flow"]

            pack = client.get(f"/api/projects/{pid}/export-flow-pack")
            assert pack.status_code == 200
            assert "Quán tạp hóa" in pack.text
            assert "Omni Flash" in pack.text

            # Verify 1-click last-frame PNG extraction endpoint for Frames-to-Video continuity
            sid1 = plan["scenes"][0]["id"]
            assert client.get(f"/api/projects/{pid}/scenes/{sid1}/last-frame").status_code == 400
            r_gen = client.post(f"/api/projects/{pid}/scenes/{sid1}/generate-video")
            assert r_gen.status_code == 200
            r_lf = client.get(f"/api/projects/{pid}/scenes/{sid1}/last-frame")
            assert r_lf.status_code == 200
            assert r_lf.headers.get("content-type", "").startswith("image/png")
            lf_path = tmp_path / "extracted_last.png"
            lf_path.write_bytes(r_lf.content)
            with Image.open(lf_path) as lf_img:
                assert lf_img.size == (1080, 1920)
        finally:
            client.delete(f"/api/projects/{pid}")
