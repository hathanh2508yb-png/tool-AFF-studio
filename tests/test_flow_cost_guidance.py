"""Offline regression tests for TASK-008: Flow model cost guidance, Omni vs Lite prompts, and quota/native-audio resilience."""

from __future__ import annotations

import io
import json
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
    """Omni is NOT labeled cheapest; Lite reflects observed 10 cr/scene (~30/3) as lower cost while noting unverified quality; default model remains omni_flash and no fake balance/UI widgets are added."""
    omni_label = FLOW_MODELS["omni_flash"]["label"].lower()
    lite_label = FLOW_MODELS["veo3_lite"]["label"].lower()
    assert "tiết kiệm credit nhất" not in omni_label
    assert "rẻ nhất" not in omni_label
    assert "24" in omni_label and "48" in omni_label

    assert "10" in lite_label and "chưa kiểm chứng" in lite_label
    assert "thấp hơn" in lite_label

    g_low = FLOW_COST_GUIDANCE_VI.lower()
    for token in ("720p", "8s", "x1", "10", "30", "24", "72", "48", "144", "không cộng dồn", "có thể thay đổi", "đọc số credit", "chưa kiểm chứng"):
        assert token in g_low, f"Missing guidance token: {token}"
    assert "đảm bảo 100%" not in g_low

    client = _setup_client(tmp_path, monkeypatch)
    health = client.get("/api/health").json()
    assert health["ui_build"] == "2.5"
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
    assert 'id="inpFlowBudgetLimit"' not in html_src
    assert "app.js?v=2.5" in html_src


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

        assert FLOW_MODELS[model_key]["label"] in pack.text
        assert FLOW_COST_GUIDANCE_VI in pack.text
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
