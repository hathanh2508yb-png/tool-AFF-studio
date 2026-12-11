"""Offline FFmpeg tests for TASK-002: exact hard-cut timeline, 1080x1920 SAR 1:1 30fps, audio, SRT, and strict validation."""

from __future__ import annotations

import shutil
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.video_engine import (
    ensure_default_bgm,
    inspect_audio_pcm,
    inspect_media_exact,
    run_ffmpeg,
    stitch_final_video,
    write_srt_and_posting_pack,
)


def _make_synth_clip(
    dest: Path,
    duration_sec: float,
    color: str = "red",
    freq_hz: int | None = 440,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if freq_hz is not None:
        run_ffmpeg(
            [
                "-f", "lavfi", "-i", f"color=c={color}:s={width}x{height}:r={fps}:d={duration_sec:.3f}",
                "-f", "lavfi", "-i", f"sine=frequency={freq_hz}:sample_rate=44100:duration={duration_sec:.3f}",
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest",
                str(dest),
            ]
        )
    else:
        run_ffmpeg(
            [
                "-f", "lavfi", "-i", f"color=c={color}:s={width}x{height}:r={fps}:d={duration_sec:.3f}",
                "-an", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                str(dest),
            ]
        )
    return dest


def _make_wav(dest: Path, duration_sec: float, freq_hz: int = 240) -> Path:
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


def _make_segmented_wav(
    dest: Path,
    silence_head_sec: float,
    tone_sec: float,
    freq_hz: int = 520,
    silence_tail_sec: float = 0.0,
) -> Path:
    """Synthesize a multi-segment WAV (silence -> audible tone -> optional trailing silence)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    args: list[str] = []
    streams: list[str] = []
    idx = 0
    if silence_head_sec > 0:
        args.extend(["-f", "lavfi", "-t", f"{silence_head_sec:.3f}", "-i", "anullsrc=r=44100:cl=stereo"])
        streams.append(f"[{idx}:a]")
        idx += 1
    args.extend(["-f", "lavfi", "-t", f"{tone_sec:.3f}", "-i", f"sine=frequency={freq_hz}:sample_rate=44100"])
    args_filter_tone = f"[{idx}:a]aformat=channel_layouts=stereo,volume=0.7[t_{idx}]"
    streams.append(f"[t_{idx}]")
    idx += 1
    extra_filters = [args_filter_tone]
    if silence_tail_sec > 0:
        args.extend(["-f", "lavfi", "-t", f"{silence_tail_sec:.3f}", "-i", "anullsrc=r=44100:cl=stereo"])
        streams.append(f"[{idx}:a]")
    fc = ";".join([*extra_filters, f"{''.join(streams)}concat=n={len(streams)}:v=0:a=1[a]"])
    run_ffmpeg([*args, "-filter_complex", fc, "-map", "[a]", str(dest)])
    return dest


def _make_custom_av_clip(
    dest: Path,
    video_dur_sec: float,
    audio_wav: Path,
    color: str = "blue",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
) -> Path:
    """Synthesize an MP4 with exact independent video duration and custom audio track."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(
        [
            "-f", "lavfi", "-i", f"color=c={color}:s={width}x{height}:r={fps}:d={video_dur_sec:.3f}",
            "-i", str(audio_wav),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100", "-ac", "2",
            str(dest),
        ]
    )
    return dest


def _approve_scene_clip(client: TestClient, pid: str, sid: str) -> None:
    rv = client.put(
        f"/api/projects/{pid}/scenes/{sid}/clip-review",
        json={
            "product_match": True,
            "logo_color_match": True,
            "hands_bg_match": True,
            "voice_match": True,
            "motion_continuity_match": True,
            "decision": "approved",
            "notes": "Timeline test fixture approved",
        },
    )
    assert rv.status_code == 200, rv.text


def _create_flow_project_with_clips(
    client: TestClient,
    clip_specs: list[tuple[Path, float]],
    scene_count: int,
    clip_duration_sec: int,
) -> str:
    proj = client.post(
        "/api/projects",
        json={
            "name": "Test Exact Timeline",
            "category": "food",
            "pov_setting": "desk",
            "mode": "google_flow_135k",
            "cost_tier": "google_flow_135k",
            "scene_count": scene_count,
            "clip_duration_sec": clip_duration_sec,
        },
    ).json()
    pid = proj["id"]
    plan = client.post(f"/api/projects/{pid}/generate-plan").json()
    for idx, (clip_path, _dur) in enumerate(clip_specs):
        sid = plan["scenes"][idx]["id"]
        with open(clip_path, "rb") as fh:
            up = client.post(
                f"/api/projects/{pid}/scenes/{sid}/upload-video",
                files={"file": (clip_path.name, fh, "video/mp4")},
            )
        assert up.status_code == 200, up.text
        _approve_scene_clip(client, pid, sid)
    return pid


def test_1_exact_3x8s_hard_cut_720_frames_and_srt(tmp_path: Path) -> None:
    segs = [
        _make_synth_clip(tmp_path / "c1.mp4", 8.0, color="red", freq_hz=440),
        _make_synth_clip(tmp_path / "c2.mp4", 8.0, color="green", freq_hz=550),
        _make_synth_clip(tmp_path / "c3.mp4", 8.0, color="blue", freq_hz=660),
    ]
    out_mp4 = tmp_path / "out_24s.mp4"
    info = stitch_final_video(
        segment_paths=segs,
        segment_captions=["Cảnh 1", "Cảnh 2", "Cảnh 3"],
        output_mp4=out_mp4,
        thumbnail_jpg=tmp_path / "thumb.jpg",
        bgm_path=None,
        keep_clip_audio=True,
        segment_target_durations=[8.0, 8.0, 8.0],
        exact_timeline=True,
    )
    assert info["width"] == 1080 and info["height"] == 1920
    assert info["sar"] == "1:1"
    assert info["fps"] == 30.0
    assert info["video_frames"] == 720
    assert info["video_duration_sec"] == 24.0
    assert abs(info["audio_duration_sec"] - 24.0) <= (1.0 / 30.0 + 0.005)
    assert info["sample_rate"] == 44100
    assert info["audio_channels"] == 2
    assert info["transition_mode"] == "hard_cut"
    assert info["mean_volume_db"] is not None and info["mean_volume_db"] > -30.0

    srt, _ = write_srt_and_posting_pack(
        tmp_path,
        ["Cảnh 1", "Cảnh 2", "Cảnh 3"],
        info["timeline_durations"],
        {"caption": "ok", "hashtags": []},
        max_duration_sec=info["expected_duration_sec"],
    )
    srt_txt = srt.read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:08,000" in srt_txt
    assert "00:00:08,000 --> 00:00:16,000" in srt_txt
    assert "00:00:16,000 --> 00:00:24,000" in srt_txt


def test_2_variable_scene_counts_2_to_5_and_durations(tmp_path: Path) -> None:
    configs = [
        (2, 5.0, 300, 10.0),
        (4, 6.0, 720, 24.0),
        (5, 4.0, 600, 20.0),
    ]
    colors = ["red", "green", "blue", "yellow", "purple"]
    for count, dur_each, exp_frames, exp_sec in configs:
        sub = tmp_path / f"cfg_{count}x{int(dur_each)}"
        segs = [
            _make_synth_clip(sub / f"s{i}.mp4", dur_each, color=colors[i], freq_hz=330 + i * 80)
            for i in range(count)
        ]
        out = sub / "out.mp4"
        info = stitch_final_video(
            segment_paths=segs,
            segment_captions=[f"Mốc {i + 1}" for i in range(count)],
            output_mp4=out,
            thumbnail_jpg=sub / "t.jpg",
            keep_clip_audio=True,
            segment_target_durations=[dur_each] * count,
            exact_timeline=True,
        )
        assert info["video_frames"] == exp_frames
        assert info["video_duration_sec"] == exp_sec
        assert info["sar"] == "1:1" and info["fps"] == 30.0
        assert abs(info["audio_duration_sec"] - exp_sec) <= (1.0 / 30.0 + 0.005)


def test_3_anti_duplicate_preserves_exact_720_frames_and_overlay_toggle(tmp_path: Path) -> None:
    segs = [
        _make_synth_clip(tmp_path / "a1.mp4", 8.0, color="red", freq_hz=440),
        _make_synth_clip(tmp_path / "a2.mp4", 8.0, color="green", freq_hz=550),
        _make_synth_clip(tmp_path / "a3.mp4", 8.0, color="blue", freq_hz=660),
    ]
    out_antidup = tmp_path / "antidup.mp4"
    info = stitch_final_video(
        segment_paths=segs,
        segment_captions=["Cap 1", "Cap 2", "Cap 3"],
        output_mp4=out_antidup,
        thumbnail_jpg=tmp_path / "t1.jpg",
        keep_clip_audio=True,
        anti_duplicate=True,
        segment_target_durations=[8.0, 8.0, 8.0],
        exact_timeline=True,
        render_overlays=False,
    )
    assert info["video_frames"] == 720
    assert info["video_duration_sec"] == 24.0
    assert info["sar"] == "1:1" and info["fps"] == 30.0
    assert abs(info["audio_duration_sec"] - 24.0) <= (1.0 / 30.0 + 0.005)
    assert info["render_overlays"] is False


def test_4_mixed_silent_audio_bgm_toggle_and_short_pad_warning(tmp_path: Path) -> None:
    segs = [
        _make_synth_clip(tmp_path / "m1.mp4", 8.0, color="red", freq_hz=440),
        _make_synth_clip(tmp_path / "m2_noaudio.mp4", 7.6, color="green", freq_hz=None),  # silent & slightly short
        _make_synth_clip(tmp_path / "m3.mp4", 8.0, color="blue", freq_hz=660),
    ]
    bgms = ensure_default_bgm()

    # With BGM
    out_bgm = tmp_path / "mixed_bgm.mp4"
    info_bgm = stitch_final_video(
        segment_paths=segs,
        segment_captions=["", "", ""],
        output_mp4=out_bgm,
        thumbnail_jpg=tmp_path / "tb1.jpg",
        bgm_path=bgms["soft_tvc"],
        keep_clip_audio=True,
        segment_target_durations=[8.0, 8.0, 8.0],
        exact_timeline=True,
    )
    assert info_bgm["video_frames"] == 720
    assert info_bgm["sample_rate"] == 44100 and info_bgm["audio_channels"] == 2
    assert any("Cảnh 2" in w and "hơi ngắn" in w for w in info_bgm["timeline_warnings"])
    assert any("Cảnh 2" in w and "âm thanh" in w for w in info_bgm["timeline_warnings"])

    # Without BGM (bgm=None)
    out_nobgm = tmp_path / "mixed_nobgm.mp4"
    info_nobgm = stitch_final_video(
        segment_paths=segs,
        segment_captions=["", "", ""],
        output_mp4=out_nobgm,
        thumbnail_jpg=tmp_path / "tb2.jpg",
        bgm_path=None,
        keep_clip_audio=True,
        segment_target_durations=[8.0, 8.0, 8.0],
        exact_timeline=True,
    )
    assert info_nobgm["video_frames"] == 720
    assert abs(info_nobgm["audio_duration_sec"] - 24.0) <= (1.0 / 30.0 + 0.005)


def test_5_reject_missing_duplicate_corrupt_too_short_too_long_and_preserve_prior_output(tmp_path: Path) -> None:
    c1 = _make_synth_clip(tmp_path / "ok1.mp4", 4.0, color="red", freq_hz=440)
    c2 = _make_synth_clip(tmp_path / "ok2.mp4", 4.0, color="green", freq_hz=550)
    c3 = _make_synth_clip(tmp_path / "ok3.mp4", 4.0, color="blue", freq_hz=660)
    c_short = _make_synth_clip(tmp_path / "short.mp4", 2.0, color="yellow", freq_hz=440)
    c_long = _make_synth_clip(tmp_path / "long.mp4", 6.5, color="purple", freq_hz=440)
    corrupt = tmp_path / "corrupt.mp4"
    corrupt.write_bytes(b"not a real mp4 stream")

    with TestClient(app) as client:
        # 1. Missing clip (only 2/3 scenes uploaded) -> HTTP 400
        pid_missing = _create_flow_project_with_clips(client, [(c1, 4.0), (c2, 4.0)], scene_count=3, clip_duration_sec=4)
        try:
            r_miss = client.post(
                f"/api/projects/{pid_missing}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_miss.status_code == 400
            assert "Cảnh 3" in r_miss.json()["detail"]
            assert client.get(f"/api/projects/{pid_missing}").json()["status"] != "completed"
        finally:
            client.delete(f"/api/projects/{pid_missing}")

        # 2. Duplicate clip content across Scene 1 and Scene 2 -> HTTP 400
        c1_dup = tmp_path / "ok1_copy.mp4"
        shutil.copy2(c1, c1_dup)
        pid_dup = _create_flow_project_with_clips(client, [(c1, 4.0), (c1_dup, 4.0)], scene_count=2, clip_duration_sec=4)
        try:
            r_dup = client.post(
                f"/api/projects/{pid_dup}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_dup.status_code == 400
            assert "trùng" in r_dup.json()["detail"].lower() or "giống hệt" in r_dup.json()["detail"].lower()
        finally:
            client.delete(f"/api/projects/{pid_dup}")

        # 3. Corrupt clip upload -> HTTP 400; plus valid output #1 preserved when a later render fails!
        pid_preserve = _create_flow_project_with_clips(client, [(c1, 4.0), (c2, 4.0), (c3, 4.0)], scene_count=3, clip_duration_sec=4)
        try:
            r_ok = client.post(
                f"/api/projects/{pid_preserve}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "soft_tvc"},
            )
            assert r_ok.status_code == 200
            p_data = r_ok.json()
            assert p_data["final_probe"]["video_frames"] == 360
            out_file = Path(p_data["output_video_path"])
            prior_bytes = out_file.read_bytes()

            sid2 = p_data["scenes"][1]["id"]
            with open(corrupt, "rb") as cf:
                r_bad_up = client.post(
                    f"/api/projects/{pid_preserve}/scenes/{sid2}/upload-video",
                    files={"file": ("corrupt.mp4", cf, "video/mp4")},
                )
            assert r_bad_up.status_code == 400

            # Too short clip uploaded to Scene 2 -> render fails 400 at FFmpeg timeline check, prior valid output stays untouched!
            with open(c_short, "rb") as sf:
                assert client.post(
                    f"/api/projects/{pid_preserve}/scenes/{sid2}/upload-video",
                    files={"file": ("short.mp4", sf, "video/mp4")},
                ).status_code == 200
            _approve_scene_clip(client, pid_preserve, sid2)
            r_short = client.post(
                f"/api/projects/{pid_preserve}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_short.status_code == 400
            assert out_file.read_bytes() == prior_bytes

            # Too long clip uploaded to Scene 2 -> render fails 400 at FFmpeg timeline check, prior valid output stays untouched!
            with open(c_long, "rb") as lf:
                assert client.post(
                    f"/api/projects/{pid_preserve}/scenes/{sid2}/upload-video",
                    files={"file": ("long.mp4", lf, "video/mp4")},
                ).status_code == 200
            _approve_scene_clip(client, pid_preserve, sid2)
            r_long = client.post(
                f"/api/projects/{pid_preserve}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_long.status_code == 400
            assert out_file.read_bytes() == prior_bytes
        finally:
            client.delete(f"/api/projects/{pid_preserve}")


def test_6_tts_failure_overlong_tts_and_valid_mock_tts(tmp_path: Path) -> None:
    s1 = _make_synth_clip(tmp_path / "t1.mp4", 5.0, color="red", freq_hz=440)
    s2 = _make_synth_clip(tmp_path / "t2.mp4", 5.0, color="green", freq_hz=550)
    overlong_wav = _make_wav(tmp_path / "overlong.wav", 12.0, freq_hz=260)
    valid_wav = _make_wav(tmp_path / "valid_6s.wav", 6.0, freq_hz=260)

    with TestClient(app) as client:
        pid = _create_flow_project_with_clips(client, [(s1, 5.0), (s2, 5.0)], scene_count=2, clip_duration_sec=5)
        try:
            # 1. TTS fails -> HTTP 502, NOT marked completed!
            async def fake_tts_fail(text: str, voice: str, dest: Path):
                return {"ok": False, "bytes": 0, "reason": "simulated offline network error"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_tts_fail):
                r_fail = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Xin chào mọi người", "bgm_choice": "soft_tvc"},
                )
            assert r_fail.status_code == 502
            assert client.get(f"/api/projects/{pid}").json()["status"] != "completed"

            # 2. Overlong TTS (12s > 10s timeline) -> HTTP 400 (never truncate!)
            async def fake_tts_long(text: str, voice: str, dest: Path):
                shutil.copy2(overlong_wav, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_tts_long):
                r_long = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Lời thoại quá dài", "bgm_choice": "none"},
                )
            assert r_long.status_code == 400
            assert "vượt quá" in r_long.json()["detail"].lower()

            # 3. Valid mock TTS (6s <= 10s) -> HTTP 200, exact 300 frames, completed!
            async def fake_tts_ok(text: str, voice: str, dest: Path):
                shutil.copy2(valid_wav, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_tts_ok):
                r_ok = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Lời thoại vừa vặn", "bgm_choice": "soft_tvc"},
                )
            assert r_ok.status_code == 200
            data = r_ok.json()
            assert data["status"] == "completed"
            assert data["final_probe"]["video_frames"] == 300
            assert data["final_probe"]["video_duration_sec"] == 10.0
            assert data["audio_report"]["voiceover_ok"] is True
        finally:
            client.delete(f"/api/projects/{pid}")


def test_7_reject_overlong_speech_tail_clips_and_preserve_prior_output(tmp_path: Path) -> None:
    s1 = _make_synth_clip(tmp_path / "base1.mp4", 8.0, color="red", freq_hz=440)
    s2 = _make_synth_clip(tmp_path / "base2.mp4", 8.0, color="green", freq_hz=550)
    # Scene 3 ends with a distinct audible tone in [7.75s .. 8.00s]
    s3_wav = _make_segmented_wav(tmp_path / "s3_tail.wav", silence_head_sec=7.75, tone_sec=0.25, freq_hz=660)
    s3 = _make_custom_av_clip(tmp_path / "base3.mp4", video_dur_sec=8.0, audio_wav=s3_wav, color="blue")

    # Subcase A: 8.2s clip with audible speech/tone in [8.00s .. 8.20s]
    over_82_wav = _make_segmented_wav(tmp_path / "over_82.wav", silence_head_sec=7.85, tone_sec=0.35, freq_hz=580)
    over_82 = _make_custom_av_clip(tmp_path / "over_82.mp4", video_dur_sec=8.2, audio_wav=over_82_wav, color="yellow")

    # Subcase B: 8.0s video + 8.25s audio with audible speech/tone in [8.00s .. 8.25s]
    over_audio_wav = _make_segmented_wav(tmp_path / "over_audio.wav", silence_head_sec=7.95, tone_sec=0.30, freq_hz=700)
    over_8v_a825 = _make_custom_av_clip(tmp_path / "over_8v_a825.mp4", video_dur_sec=8.0, audio_wav=over_audio_wav, color="purple")

    with TestClient(app) as client:
        pid = _create_flow_project_with_clips(client, [(s1, 8.0), (s2, 8.0), (s3, 8.0)], scene_count=3, clip_duration_sec=8)
        pid_fresh_a = _create_flow_project_with_clips(client, [(s1, 8.0), (over_82, 8.0), (s3, 8.0)], scene_count=3, clip_duration_sec=8)
        try:
            r_ok = client.post(
                f"/api/projects/{pid}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_ok.status_code == 200, r_ok.text
            p_data = r_ok.json()
            assert p_data["final_probe"]["video_frames"] == 720
            assert p_data["final_probe"]["video_duration_sec"] == 24.0
            out_file = Path(p_data["output_video_path"])
            prior_bytes = out_file.read_bytes()

            # Verify Scene 3's final 0.25s speech tail [23.75s .. 23.98s] survived intact
            tail_pcm = inspect_audio_pcm(
                out_file,
                window_start_sample=int(23.77 * 44100),
                window_end_sample=int(23.98 * 44100),
            )
            assert tail_pcm["decodable"] is True
            assert tail_pcm["window_peak_db"] > -25.0

            # Subcase A: 8.2s clip with audible tail in [8.0, 8.2] MUST be rejected (HTTP 400)
            sid2 = p_data["scenes"][1]["id"]
            with open(over_82, "rb") as fh:
                assert client.post(
                    f"/api/projects/{pid}/scenes/{sid2}/upload-video",
                    files={"file": ("over_82.mp4", fh, "video/mp4")},
                ).status_code == 200
            _approve_scene_clip(client, pid, sid2)
            r_82 = client.post(
                f"/api/projects/{pid}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_82.status_code == 400
            assert "Cảnh 2" in r_82.json()["detail"]
            assert out_file.read_bytes() == prior_bytes

            # Fresh project must NOT become completed when 8.2s speech-tail clip is rejected
            r_fresh = client.post(
                f"/api/projects/{pid_fresh_a}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_fresh.status_code == 400
            assert client.get(f"/api/projects/{pid_fresh_a}").json()["status"] != "completed"

            # Subcase B: 8.0s video + 8.25s audio MUST be rejected (HTTP 400), prior output untouched
            with open(over_8v_a825, "rb") as fh:
                assert client.post(
                    f"/api/projects/{pid}/scenes/{sid2}/upload-video",
                    files={"file": ("over_8v_a825.mp4", fh, "video/mp4")},
                ).status_code == 200
            _approve_scene_clip(client, pid, sid2)
            r_av = client.post(
                f"/api/projects/{pid}/render-final",
                json={"voice_option": "keep_clip_audio", "bgm_choice": "none"},
            )
            assert r_av.status_code == 400
            assert "Cảnh 2" in r_av.json()["detail"]
            assert out_file.read_bytes() == prior_bytes
        finally:
            client.delete(f"/api/projects/{pid}")
            client.delete(f"/api/projects/{pid_fresh_a}")


def test_8_reject_marginal_overlong_tts_and_preserve_near_fit_tts_tail(tmp_path: Path) -> None:
    s1 = _make_synth_clip(tmp_path / "tts_s1.mp4", 5.0, color="red", freq_hz=440)
    s2 = _make_synth_clip(tmp_path / "tts_s2.mp4", 5.0, color="green", freq_hz=550)
    valid_6s = _make_wav(tmp_path / "valid_6s.wav", 6.0, freq_hz=260)
    # 10.02s & 10.05s WAVs with audible tone extending right past 10.000s (previously allowed by +0.05s tolerance!)
    tts_1002 = _make_segmented_wav(tmp_path / "tts_1002.wav", silence_head_sec=9.80, tone_sec=0.22, freq_hz=520)
    tts_1005 = _make_segmented_wav(tmp_path / "tts_1005.wav", silence_head_sec=9.80, tone_sec=0.25, freq_hz=520)
    # Near-fit 9.85s WAV with audible tail [9.55s .. 9.85s]: adelay=350ms would clip it to 10.20s if not set to 0ms
    tts_985 = _make_segmented_wav(tmp_path / "tts_985.wav", silence_head_sec=9.55, tone_sec=0.30, freq_hz=520)

    with TestClient(app) as client:
        pid = _create_flow_project_with_clips(client, [(s1, 5.0), (s2, 5.0)], scene_count=2, clip_duration_sec=5)
        pid_fresh = _create_flow_project_with_clips(client, [(s1, 5.0), (s2, 5.0)], scene_count=2, clip_duration_sec=5)
        try:
            async def fake_ok(text: str, voice: str, dest: Path):
                shutil.copy2(valid_6s, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_ok):
                r_ok = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Mở đầu vừa vặn", "bgm_choice": "none"},
                )
            assert r_ok.status_code == 200
            out_file = Path(r_ok.json()["output_video_path"])
            prior_bytes = out_file.read_bytes()

            # Subcase A: +0.02s audible tail rejected (HTTP 400), prior output untouched, fresh stays incomplete
            async def fake_1002(text: str, voice: str, dest: Path):
                shutil.copy2(tts_1002, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_1002):
                r_1002 = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Dư 20ms lời", "bgm_choice": "none"},
                )
                r_fresh_1002 = client.post(
                    f"/api/projects/{pid_fresh}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Dư 20ms lời", "bgm_choice": "none"},
                )
            assert r_1002.status_code == 400
            assert "vượt quá" in r_1002.json()["detail"].lower()
            assert out_file.read_bytes() == prior_bytes
            assert r_fresh_1002.status_code == 400
            assert client.get(f"/api/projects/{pid_fresh}").json()["status"] != "completed"

            # Subcase B: +0.05s audible tail rejected (HTTP 400), prior output untouched
            async def fake_1005(text: str, voice: str, dest: Path):
                shutil.copy2(tts_1005, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_1005):
                r_1005 = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Dư 50ms lời", "bgm_choice": "none"},
                )
            assert r_1005.status_code == 400
            assert "vượt quá" in r_1005.json()["detail"].lower()
            assert out_file.read_bytes() == prior_bytes

            # Subcase C: Corrupt/unreadable TTS file -> fail safely (HTTP 400), prior output untouched
            async def fake_corrupt(text: str, voice: str, dest: Path):
                dest.write_bytes(b"corrupt audio stream not decodable")
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_corrupt):
                r_corrupt = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "File lỗi", "bgm_choice": "none"},
                )
            assert r_corrupt.status_code == 400
            assert out_file.read_bytes() == prior_bytes

            # Subcase D: Near-fit 9.85s TTS -> drops adelay cleanly to 0ms so tail [9.60s .. 9.83s] survives intact
            async def fake_985(text: str, voice: str, dest: Path):
                shutil.copy2(tts_985, dest)
                return {"ok": True, "bytes": dest.stat().st_size, "reason": "mock"}

            with patch("app.main.synthesize_voiceover_edge_tts", side_effect=fake_985):
                r_985 = client.post(
                    f"/api/projects/{pid}/render-final",
                    json={"voice_option": "vi-VN-HoaiMyNeural", "voice_text": "Vừa sát 9.85 giây", "bgm_choice": "soft_tvc"},
                )
            assert r_985.status_code == 200, r_985.text
            d985 = r_985.json()
            assert d985["final_probe"]["video_frames"] == 300
            assert d985["final_probe"]["video_duration_sec"] == 10.0
            tail_985 = inspect_audio_pcm(
                Path(d985["output_video_path"]),
                window_start_sample=int(9.60 * 44100),
                window_end_sample=int(9.83 * 44100),
            )
            assert tail_985["decodable"] is True
            assert tail_985["window_peak_db"] > -25.0
        finally:
            client.delete(f"/api/projects/{pid}")
            client.delete(f"/api/projects/{pid_fresh}")


def test_9_shorter_audio_pad_and_proven_silent_tail_padding(tmp_path: Path) -> None:
    # Scene 1: 8.0s video + 7.4s shorter audio -> pads silence on [7.4s .. 8.0s], keeps sync
    s1_wav = _make_wav(tmp_path / "s1_74.wav", 7.4, freq_hz=440)
    s1 = _make_custom_av_clip(tmp_path / "sc1_short_a.mp4", video_dur_sec=8.0, audio_wav=s1_wav, color="red")

    # Scene 2: mildly short clip 7.6s video + 7.6s audio -> padded cleanly to 8.0s with warning
    s2 = _make_synth_clip(tmp_path / "sc2_76.mp4", 7.6, color="green", freq_hz=550)

    # Scene 3: 8.0s video + 8.15s audio where [7.70 .. 8.00] is audible 660Hz tone and [8.00 .. 8.15] is pure silence padding
    s3_wav = _make_segmented_wav(
        tmp_path / "s3_pad.wav",
        silence_head_sec=7.70,
        tone_sec=0.30,
        freq_hz=660,
        silence_tail_sec=0.15,
    )
    s3 = _make_custom_av_clip(tmp_path / "sc3_silent_tail.mp4", video_dur_sec=8.0, audio_wav=s3_wav, color="blue")

    out_mp4 = tmp_path / "out_tail_ok.mp4"
    info = stitch_final_video(
        segment_paths=[s1, s2, s3],
        segment_captions=["Mở", "Giữa", "Kết"],
        output_mp4=out_mp4,
        thumbnail_jpg=tmp_path / "thumb_ok.jpg",
        bgm_path=None,
        keep_clip_audio=True,
        segment_target_durations=[8.0, 8.0, 8.0],
        exact_timeline=True,
    )
    assert info["width"] == 1080 and info["height"] == 1920
    assert info["sar"] == "1:1" and info["fps"] == 30.0
    assert info["video_frames"] == 720
    assert info["video_duration_sec"] == 24.0
    assert abs(info["audio_duration_sec"] - 24.0) <= (1.0 / 30.0 + 0.005)
    assert any("Cảnh 1" in w and "âm thanh gốc ngắn hơn" in w for w in info["timeline_warnings"])
    assert any("Cảnh 2" in w and "hơi ngắn" in w for w in info["timeline_warnings"])
    assert any("Cảnh 3" in w and "khoảng lặng/padding codec" in w for w in info["timeline_warnings"])

    # Scene 1 padded tail [7.55s .. 7.95s] must be silent, while Scene 3 audible tail [23.75s .. 23.95s] must be audible
    s1_pad = inspect_audio_pcm(out_mp4, window_start_sample=int(7.55 * 44100), window_end_sample=int(7.95 * 44100))
    s3_tail = inspect_audio_pcm(out_mp4, window_start_sample=int(23.75 * 44100), window_end_sample=int(23.95 * 44100))
    assert s1_pad["window_peak_db"] <= -45.0
    assert s3_tail["window_peak_db"] > -25.0

    srt, _ = write_srt_and_posting_pack(
        tmp_path,
        ["Mở", "Giữa", "Kết"],
        info["timeline_durations"],
        {"caption": "ok", "hashtags": []},
        max_duration_sec=info["expected_duration_sec"],
    )
    srt_txt = srt.read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:08,000" in srt_txt
    assert "00:00:08,000 --> 00:00:16,000" in srt_txt
    assert "00:00:16,000 --> 00:00:24,000" in srt_txt
