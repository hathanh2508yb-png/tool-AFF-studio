"""Cost-killer local video engine using bundled Apple Silicon FFmpeg and Pillow (v2.0).

Fixes & Upgrades:
- Pleasant arpeggiated electric-piano/plucked ambient BGM normalized to ~-14 dB (no more quiet -24 dB buzz)
- Multi-layer curling pastel mist clouds in Smoke Brand Outro (clearly visible wisps + crisp logo)
- Optional clip-audio preservation (for Google Flow Omni Flash / Veo 3 & real handheld clips with voice!)
- Safe-zone Pillow overlays + 480p->1080p Lanczos upscale + gentle slow-mo + Ken Burns + Reverse
"""

from __future__ import annotations

import array
import hashlib
import math
import re
import struct
import subprocess
import sys
import textwrap
import wave
from pathlib import Path
from typing import Any

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from app.intelligence import THEME_VISUALS

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

TARGET_W = 1080
TARGET_H = 1920
TARGET_FPS = 30
TARGET_SAMPLE_RATE = 44100
EXACT_TOLERANCE_SEC = 0.08
SHORT_PAD_MAX_DEFICIT_SEC = 0.75
OVERLONG_TOLERANCE_SEC = 0.35
SILENCE_TAIL_PEAK_DB = -45.0
SILENCE_TAIL_RMS_DB = -55.0
SILENCE_AMP_THRESHOLD = int(round(32768 * (10.0 ** (SILENCE_TAIL_PEAK_DB / 20.0))))
TTS_PREFERRED_DELAY_MS = 350

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def get_ffmpeg_exe() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def run_ffmpeg(args: list[str], stdin_bytes: bytes | None = None) -> None:
    cmd = [get_ffmpeg_exe(), "-y", *args]
    proc = subprocess.run(
        cmd,
        input=stdin_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="ignore")[-1200:]
        raise RuntimeError(f"FFmpeg failed (code {proc.returncode}): {err}")


def _parse_hhmmss(h: str, m: str, s: str) -> float:
    return int(h) * 3600 + int(m) * 60 + float(s)


def probe_video_info(video_path: Path, count_frames: bool = False) -> dict[str, Any]:
    """Read resolution, FPS, SAR, duration, and audio metadata (optionally decoding exact frames)."""
    proc = subprocess.run(
        [get_ffmpeg_exe(), "-i", str(video_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    info = proc.stderr
    dur_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", info)
    duration = _parse_hhmmss(*dur_match.groups()) if dur_match else 0.0

    size_match = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", info)
    width = int(size_match.group(1)) if size_match else 0
    height = int(size_match.group(2)) if size_match else 0
    has_video = bool(size_match and width > 0 and height > 0)

    fps_match = re.search(r"Video:.*?,\s*(\d+(?:\.\d+)?)\s+(?:fps|tbr)", info)
    fps = float(fps_match.group(1)) if fps_match else 0.0
    sar_match = re.search(r"SAR\s+(\d+:\d+)", info)
    sar = sar_match.group(1) if sar_match else ""

    audio_match = re.search(r"Audio:\s*([^\n]+)", info)
    has_audio = audio_match is not None
    sample_rate = 0
    audio_channels = 0
    if audio_match:
        sr_m = re.search(r"(\d+)\s+Hz", audio_match.group(1))
        if sr_m:
            sample_rate = int(sr_m.group(1))
        a_line = audio_match.group(1).lower()
        if "mono" in a_line:
            audio_channels = 1
        elif "stereo" in a_line or "2 channels" in a_line:
            audio_channels = 2
        else:
            ch_m = re.search(r"(\d+)\s+channels", a_line)
            if ch_m:
                audio_channels = int(ch_m.group(1))

    result: dict[str, Any] = {
        "duration": round(duration, 3),
        "width": width,
        "height": height,
        "fps": round(fps, 3),
        "sar": sar,
        "has_video": has_video,
        "has_audio": has_audio,
        "sample_rate": sample_rate,
        "audio_channels": audio_channels,
        "video_frames": 0,
        "video_duration_sec": 0.0,
        "audio_duration_sec": 0.0,
        "audio_samples": 0,
        "audio_last_audible_sample": 0,
        "decodable": False,
    }
    if not count_frames:
        result["decodable"] = has_video
        return result

    if not has_video:
        return result

    v_proc = subprocess.run(
        [get_ffmpeg_exe(), "-v", "info", "-i", str(video_path), "-map", "0:v:0", "-f", "null", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    frame_matches = re.findall(r"frame=\s*(\d+)", v_proc.stderr)
    v_frames = int(frame_matches[-1]) if frame_matches else 0
    v_fps = fps if fps > 0 else float(TARGET_FPS)
    v_dur = round(v_frames / v_fps, 4) if v_frames > 0 else 0.0

    a_ok = True
    a_dur = 0.0
    a_samples = 0
    a_last_audible = 0
    if has_audio:
        pcm = inspect_audio_pcm(video_path)
        a_ok = bool(pcm["decodable"] and int(pcm["sample_frames"]) > 0)
        a_samples = int(pcm["sample_frames"]) if a_ok else 0
        a_last_audible = int(pcm["last_audible_sample"]) if a_ok else 0
        a_dur = round(float(pcm["duration_sec"]), 4) if a_ok else 0.0

    result["video_frames"] = v_frames
    result["video_duration_sec"] = v_dur
    result["audio_duration_sec"] = a_dur
    result["audio_samples"] = a_samples
    result["audio_last_audible_sample"] = a_last_audible
    result["decodable"] = v_proc.returncode == 0 and v_frames > 0 and a_ok
    return result


def compute_quantized_timeline(target_durations: list[float]) -> dict[str, Any]:
    """Quantize scene durations onto exact frame/sample boundaries at TARGET_FPS and TARGET_SAMPLE_RATE."""
    per_scene_frames = [max(1, int(round(float(d) * TARGET_FPS))) for d in target_durations]
    per_scene_sec = [round(f / float(TARGET_FPS), 4) for f in per_scene_frames]
    per_scene_samples = [int(round(f * TARGET_SAMPLE_RATE / TARGET_FPS)) for f in per_scene_frames]
    total_frames = sum(per_scene_frames)
    total_samples = sum(per_scene_samples)
    total_sec = total_frames / float(TARGET_FPS)
    return {
        "per_scene_frames": per_scene_frames,
        "per_scene_sec": per_scene_sec,
        "per_scene_samples": per_scene_samples,
        "total_frames": total_frames,
        "total_samples": total_samples,
        "total_sec": total_sec,
    }


def _slice_pcm_stats(samples: array.array, start_frame: int, end_frame: int) -> tuple[int, float, float]:
    """Return (peak_amp, peak_db, rms_db) across stereo sample frame slice [start_frame, end_frame)."""
    lo = max(0, start_frame) * 2
    hi = min(len(samples) // 2, end_frame) * 2
    if hi <= lo:
        return 0, -120.0, -120.0
    peak_amp = 0
    sum_sq = 0.0
    count = hi - lo
    for val in samples[lo:hi]:
        aval = -val if val < 0 else val
        if aval > peak_amp:
            peak_amp = aval
        sum_sq += float(val) * float(val)
    peak_db = round(20.0 * math.log10(peak_amp / 32768.0), 2) if peak_amp > 0 else -120.0
    rms = math.sqrt(sum_sq / count) if count > 0 else 0.0
    rms_db = round(20.0 * math.log10(rms / 32768.0), 2) if rms > 0 else -120.0
    return peak_amp, peak_db, rms_db


def inspect_audio_pcm(
    media_path: Path,
    target_samples: int | None = None,
    window_start_sample: int | None = None,
    window_end_sample: int | None = None,
) -> dict[str, Any]:
    """Decode audio stream 0:a:0 to exact 44100Hz stereo s16le PCM and inspect tail/window signal levels."""
    if not media_path.is_file() or media_path.stat().st_size <= 0:
        return {
            "decodable": False,
            "sample_frames": 0,
            "duration_sec": 0.0,
            "last_audible_sample": 0,
            "tail_samples": 0,
            "tail_duration_sec": 0.0,
            "tail_peak_amp": 0,
            "tail_peak_db": -120.0,
            "tail_rms_db": -120.0,
            "tail_is_silence": False,
            "error": "file rỗng hoặc không tồn tại",
        }
    proc = subprocess.run(
        [
            get_ffmpeg_exe(),
            "-v",
            "error",
            "-i",
            str(media_path),
            "-map",
            "0:a:0",
            "-ar",
            str(TARGET_SAMPLE_RATE),
            "-ac",
            "2",
            "-f",
            "s16le",
            "pipe:1",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if proc.returncode != 0 or len(proc.stdout) < 4:
        return {
            "decodable": False,
            "sample_frames": 0,
            "duration_sec": 0.0,
            "last_audible_sample": 0,
            "tail_samples": 0,
            "tail_duration_sec": 0.0,
            "tail_peak_amp": 0,
            "tail_peak_db": -120.0,
            "tail_rms_db": -120.0,
            "tail_is_silence": False,
            "error": proc.stderr.decode("utf-8", errors="ignore")[-400:].strip() or "không giải mã được audio PCM",
        }

    raw = proc.stdout[: (len(proc.stdout) // 4) * 4]
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    sample_frames = len(samples) // 2
    duration_sec = round(sample_frames / float(TARGET_SAMPLE_RATE), 6)

    last_audible_sample = 0
    for frame_idx in range(sample_frames - 1, -1, -1):
        l_val = samples[frame_idx * 2]
        r_val = samples[frame_idx * 2 + 1]
        if (l_val if l_val >= 0 else -l_val) > SILENCE_AMP_THRESHOLD or (
            r_val if r_val >= 0 else -r_val
        ) > SILENCE_AMP_THRESHOLD:
            last_audible_sample = frame_idx + 1
            break

    if target_samples is not None and sample_frames > target_samples:
        tail_samples = sample_frames - target_samples
        tail_duration_sec = round(tail_samples / float(TARGET_SAMPLE_RATE), 6)
        tail_peak_amp, tail_peak_db, tail_rms_db = _slice_pcm_stats(samples, target_samples, sample_frames)
        tail_is_silence = tail_peak_db <= SILENCE_TAIL_PEAK_DB and tail_rms_db <= SILENCE_TAIL_RMS_DB
    else:
        tail_samples = 0
        tail_duration_sec = 0.0
        tail_peak_amp = 0
        tail_peak_db = -120.0
        tail_rms_db = -120.0
        tail_is_silence = True

    out: dict[str, Any] = {
        "decodable": True,
        "sample_frames": sample_frames,
        "duration_sec": duration_sec,
        "last_audible_sample": last_audible_sample,
        "tail_samples": tail_samples,
        "tail_duration_sec": tail_duration_sec,
        "tail_peak_amp": tail_peak_amp,
        "tail_peak_db": tail_peak_db,
        "tail_rms_db": tail_rms_db,
        "tail_is_silence": tail_is_silence,
    }
    if window_start_sample is not None:
        w_end = window_end_sample if window_end_sample is not None else sample_frames
        w_amp, w_peak_db, w_rms_db = _slice_pcm_stats(samples, window_start_sample, w_end)
        out["window_peak_amp"] = w_amp
        out["window_peak_db"] = w_peak_db
        out["window_rms_db"] = w_rms_db
    return out


def inspect_media_exact(video_path: Path) -> dict[str, Any]:
    """Decode streams via FFmpeg null muxer to return verified frame count, FPS, SAR, audio & duration."""
    return probe_video_info(video_path, count_frames=True)


def probe_audio_duration(audio_path: Path) -> float:
    """Measure exact decoded PCM audio duration (seconds) of a standalone audio file via FFmpeg."""
    if not audio_path.is_file() or audio_path.stat().st_size <= 0:
        raise ValueError(f"File âm thanh không tồn tại hoặc rỗng: {audio_path.name}")
    pcm = inspect_audio_pcm(audio_path)
    if not pcm.get("decodable") or int(pcm.get("sample_frames") or 0) <= 0:
        raise ValueError(f"Không thể giải mã tin cậy file âm thanh: {audio_path.name}")
    return round(float(pcm["duration_sec"]), 4)


def validate_voiceover_for_timeline(
    voiceover_path: Path,
    total_samples: int,
    preferred_delay_ms: int = TTS_PREFERRED_DELAY_MS,
) -> dict[str, Any]:
    """Ensure TTS audio has no audible signal beyond quantized timeline (including after adelay)."""
    pcm = inspect_audio_pcm(voiceover_path, target_samples=total_samples)
    if not pcm.get("decodable") or int(pcm.get("sample_frames") or 0) <= 0:
        raise ValueError(
            f"Không thể giải mã tin cậy file giọng đọc TTS ({voiceover_path.name}). "
            f"Đã dừng an toàn để tránh cắt hoặc mất lời thoại."
        )

    total_sec = total_samples / float(TARGET_SAMPLE_RATE)
    sample_frames = int(pcm["sample_frames"])
    vo_dur = float(pcm["duration_sec"])
    last_audible = int(pcm["last_audible_sample"])

    if sample_frames > total_samples:
        if not pcm["tail_is_silence"] or last_audible > total_samples:
            raise ValueError(
                f"Giọng đọc TTS dài {vo_dur:.3f}s vượt quá timeline video {total_sec:.3f}s "
                f"(phần đuôi +{pcm['tail_duration_sec']:.3f}s còn tín hiệu âm thanh {pcm['tail_peak_db']:.1f} dB). "
                f"Hệ thống không tự cắt cụt lời nói; vui lòng rút ngắn kịch bản lời thoại."
            )
        if float(pcm["tail_duration_sec"]) > OVERLONG_TOLERANCE_SEC:
            raise ValueError(
                f"Giọng đọc TTS dài {vo_dur:.3f}s vượt quá timeline video {total_sec:.3f}s "
                f"(+{pcm['tail_duration_sec']:.3f}s). Vui lòng rút ngắn kịch bản lời thoại."
            )

    pref_delay_samples = int(round((max(0, preferred_delay_ms) / 1000.0) * TARGET_SAMPLE_RATE))
    effective_delay_ms = 0
    if pref_delay_samples > 0:
        if sample_frames + pref_delay_samples <= total_samples:
            effective_delay_ms = preferred_delay_ms
        elif last_audible + pref_delay_samples <= total_samples:
            shifted_cut = max(0, total_samples - pref_delay_samples)
            shifted_pcm = inspect_audio_pcm(voiceover_path, target_samples=shifted_cut)
            if (
                shifted_pcm.get("decodable")
                and shifted_pcm.get("tail_is_silence")
                and float(shifted_pcm.get("tail_duration_sec") or 0.0) <= OVERLONG_TOLERANCE_SEC
            ):
                effective_delay_ms = preferred_delay_ms

    return {
        "sample_frames": sample_frames,
        "duration_sec": vo_dur,
        "last_audible_sample": last_audible,
        "total_samples": total_samples,
        "total_sec": total_sec,
        "effective_delay_ms": effective_delay_ms,
        "tail_samples": int(pcm["tail_samples"]),
        "tail_is_silence": bool(pcm["tail_is_silence"]),
    }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def validate_timeline_segments(
    segment_paths: list[Path],
    target_durations: list[float],
    scene_labels: list[str] | None = None,
    keep_clip_audio: bool = False,
) -> dict[str, Any]:
    """Strictly verify all scene clips (existence, uniqueness, decode, duration bounds without speed shift)."""
    if not segment_paths:
        raise ValueError("Chưa có đoạn video nào để ghép.")
    if len(segment_paths) != len(target_durations):
        raise ValueError(
            f"Số lượng clip ({len(segment_paths)}) không khớp số cảnh mục tiêu ({len(target_durations)})."
        )

    labels = scene_labels or [f"Cảnh {i + 1}" for i in range(len(segment_paths))]
    seen_paths: dict[Path, str] = {}
    seen_hashes: dict[str, str] = {}
    validated: list[dict[str, Any]] = []
    warnings: list[str] = []

    for idx, (seg_path, raw_target) in enumerate(zip(segment_paths, target_durations)):
        label = labels[idx]
        target_sec = float(raw_target)
        if target_sec <= 0:
            raise ValueError(f"Thời lượng mục tiêu của {label} phải > 0 giây.")
        if not seg_path.is_file() or seg_path.stat().st_size <= 0:
            raise ValueError(f"Thiếu file video hợp lệ cho {label}: {seg_path.name}")

        resolved = seg_path.resolve()
        if resolved in seen_paths:
            raise ValueError(
                f"Phát hiện clip trùng lặp giữa {seen_paths[resolved]} và {label} ({seg_path.name}). "
                f"Mỗi cảnh cần một clip riêng."
            )
        seen_paths[resolved] = label

        file_hash = _sha256_file(resolved)
        if file_hash in seen_hashes:
            raise ValueError(
                f"Phát hiện nội dung clip giống hệt nhau giữa {seen_hashes[file_hash]} và {label} ({seg_path.name}). "
                f"Vui lòng nạp clip khác nhau cho từng cảnh."
            )
        seen_hashes[file_hash] = label

        probe = inspect_media_exact(resolved)
        video_frames = int(probe.get("video_frames") or 0)
        video_dur = float(probe.get("video_duration_sec") or 0.0)
        has_audio = bool(probe.get("has_audio"))
        audio_samples = int(probe.get("audio_samples") or 0)
        audio_dur = float(probe.get("audio_duration_sec") or 0.0)

        if not probe.get("decodable") or not probe.get("has_video") or video_frames <= 0:
            raise ValueError(f"{label} bị lỗi không thể giải mã video ({seg_path.name}). Vui lòng nạp lại clip hợp lệ.")
        if keep_clip_audio and has_audio and audio_samples <= 0:
            raise ValueError(
                f"{label} có track âm thanh nhưng không thể giải mã tin cậy ({seg_path.name}). Vui lòng nạp lại clip hợp lệ."
            )

        q_scene = compute_quantized_timeline([target_sec])
        target_frames = int(q_scene["per_scene_frames"][0])
        quantized_target_sec = float(q_scene["per_scene_sec"][0])
        target_samples = int(q_scene["per_scene_samples"][0])

        if video_dur < quantized_target_sec - SHORT_PAD_MAX_DEFICIT_SEC:
            raise ValueError(
                f"{label} quá ngắn ({video_dur:.2f}s so với mục tiêu {quantized_target_sec:.2f}s). "
                f"Hệ thống không tự kéo giãn tốc độ để tránh giật/mất tự nhiên; vui lòng tạo clip khoảng {quantized_target_sec:.1f}s."
            )
        if video_dur > quantized_target_sec + OVERLONG_TOLERANCE_SEC:
            raise ValueError(
                f"{label} dài hơn mục tiêu ({video_dur:.2f}s so với {quantized_target_sec:.2f}s), "
                f"cắt bớt có nguy cơ mất lời thoại/nội dung. Vui lòng dùng clip đúng {quantized_target_sec:.1f}s."
            )

        if keep_clip_audio and has_audio:
            if audio_samples > target_samples:
                a_tail = inspect_audio_pcm(resolved, target_samples=target_samples)
                if not a_tail.get("decodable"):
                    raise ValueError(
                        f"{label} không thể kiểm tra tin cậy phần đuôi âm thanh ({seg_path.name}). Đã dừng an toàn."
                    )
                excess_sec = float(a_tail["tail_duration_sec"])
                if not a_tail["tail_is_silence"] or int(a_tail["last_audible_sample"]) > target_samples:
                    raise ValueError(
                        f"{label} có âm thanh/lời thoại dài {audio_dur:.3f}s (hình {video_dur:.3f}s) vượt timeline mục tiêu {quantized_target_sec:.3f}s "
                        f"(phần đuôi +{excess_sec:.3f}s còn tín hiệu {a_tail['tail_peak_db']:.1f} dB). "
                        f"Hệ thống từ chối để không cắt mất lời thoại cuối clip; vui lòng nạp clip đúng {quantized_target_sec:.1f}s."
                    )
                if excess_sec > OVERLONG_TOLERANCE_SEC:
                    raise ValueError(
                        f"{label} có track âm thanh dài {audio_dur:.3f}s vượt timeline mục tiêu {quantized_target_sec:.3f}s (+{excess_sec:.3f}s). "
                        f"Vui lòng nạp clip đúng {quantized_target_sec:.1f}s."
                    )
                if excess_sec > 0.025:
                    warnings.append(
                        f"{label} có phần đuôi âm thanh dư nhẹ (+{excess_sec:.3f}s) đã xác minh là khoảng lặng/padding codec "
                        f"({a_tail['tail_peak_db']:.1f} dB <= {SILENCE_TAIL_PEAK_DB:.0f} dB): đã cắt gọn phần lặng về đúng {quantized_target_sec:.2f}s."
                    )
            elif audio_samples < target_samples and (target_samples - audio_samples) / float(TARGET_SAMPLE_RATE) > EXACT_TOLERANCE_SEC:
                warnings.append(
                    f"{label} có âm thanh gốc ngắn hơn timeline ({audio_dur:.2f}s < {quantized_target_sec:.2f}s): "
                    f"đã giữ nguyên tốc độ và chèn khoảng lặng cuối đoạn để giữ đồng bộ."
                )

        needs_pad = video_dur < (quantized_target_sec - EXACT_TOLERANCE_SEC)
        needs_trim = video_frames > target_frames and video_dur > (quantized_target_sec + EXACT_TOLERANCE_SEC)
        if needs_pad:
            warnings.append(
                f"{label} hơi ngắn ({video_dur:.2f}s < {quantized_target_sec:.2f}s): đã giữ nguyên tốc độ gốc và nối thêm frame cuối + khoảng lặng để khớp timeline."
            )
        elif needs_trim:
            warnings.append(
                f"{label} dư nhẹ khung hình ({video_dur:.2f}s > {quantized_target_sec:.2f}s, không có tín hiệu lời thoại vượt timeline): đã cắt gọn khung hình dư về đúng {quantized_target_sec:.2f}s."
            )

        if keep_clip_audio and not has_audio:
            warnings.append(
                f"{label} không có track âm thanh gốc — đã chèn khoảng lặng chuẩn {TARGET_SAMPLE_RATE}Hz stereo để giữ đồng bộ timeline."
            )

        validated.append(
            {
                "path": resolved,
                "label": label,
                "probe": probe,
                "actual_dur": video_dur,
                "audio_dur": audio_dur,
                "audio_samples": audio_samples,
                "target_sec": quantized_target_sec,
                "target_frames": target_frames,
                "target_samples": target_samples,
                "needs_pad": needs_pad or video_frames < target_frames,
                "needs_trim": needs_trim,
            }
        )

    return {"segments": validated, "warnings": warnings}


def detect_audio_levels(media_path: Path) -> dict[str, float | None]:
    """Measure mean_volume and max_volume (dB) via FFmpeg volumedetect."""
    proc = subprocess.run(
        [get_ffmpeg_exe(), "-i", str(media_path), "-af", "volumedetect", "-f", "null", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", proc.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", proc.stderr)
    return {
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
    }


def ensure_default_bgm() -> dict[str, Path]:
    """Synthesize two pleasant, loud-and-clear arpeggiated ambient WAV tracks (v2)."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    soft_path = ASSETS_DIR / "bgm_soft_tvc_v2.wav"
    upbeat_path = ASSETS_DIR / "bgm_upbeat_deal_v2.wav"

    if not soft_path.exists():
        _write_musical_bgm_wav(soft_path, duration_sec=24.0, tempo_mode="soft")
    if not upbeat_path.exists():
        _write_musical_bgm_wav(upbeat_path, duration_sec=24.0, tempo_mode="upbeat")

    return {"soft_tvc": soft_path, "upbeat_deal": upbeat_path}


def _write_musical_bgm_wav(dest: Path, duration_sec: float, tempo_mode: str) -> None:
    """Generate a clean plucked electric-piano arpeggio + bass WAV normalized to -2 dB peak."""
    sr = 44100
    n_samples = int(sr * duration_sec)
    # Pleasant lofi/TVC chords: Fmaj7 -> G6 -> Em7 -> Am7
    chords = [
        (87.31, [261.63, 329.63, 392.00, 440.00]),
        (98.00, [293.66, 392.00, 440.00, 493.88]),
        (82.41, [246.94, 293.66, 392.00, 493.88]),
        (110.00, [261.63, 329.63, 392.00, 523.25]),
    ]
    step_sec = 0.375 if tempo_mode == "soft" else 0.25
    chord_sec = 3.0 if tempo_mode == "soft" else 2.0

    raw_samples: list[float] = []
    peak = 1e-6

    for i in range(n_samples):
        t = i / sr
        chord_idx = int(t // chord_sec) % len(chords)
        bass_freq, notes = chords[chord_idx]
        t_in_chord = t % chord_sec

        # Warm electric bass pulse
        bass_env = math.exp(-t_in_chord * 1.4)
        bass = (
            math.sin(2 * math.pi * bass_freq * t) * 0.45
            + math.sin(2 * math.pi * bass_freq * 2 * t) * 0.14
        ) * bass_env

        # Soft sustained pad
        pad_env = math.sin(math.pi * min(1.0, t_in_chord / chord_sec)) ** 0.5
        pad = sum(math.sin(2 * math.pi * nf * t) for nf in notes[:3]) * 0.11 * pad_env

        # Crisp plucked arpeggio melody
        step_idx = int(t // step_sec)
        t_step = t % step_sec
        mel_freq = notes[step_idx % len(notes)] * (2.0 if (step_idx % 8 == 6) else 1.0)
        pluck_env = math.exp(-t_step * (6.5 if tempo_mode == "soft" else 8.5))
        pluck = (
            math.sin(2 * math.pi * mel_freq * t) * 0.55
            + math.sin(2 * math.pi * mel_freq * 2 * t) * 0.18 * math.exp(-t_step * 14.0)
        ) * pluck_env

        # Subtle soft hi-hat click on upbeat mode
        perc = 0.0
        if tempo_mode == "upbeat" and t_step < 0.015:
            perc = math.sin(2 * math.pi * 1800 * t_step) * math.exp(-t_step * 220) * 0.18

        fade = min(1.0, t / 0.6, (duration_sec - t) / 0.8)
        val = (bass + pad + pluck + perc) * fade
        raw_samples.append(val)
        if abs(val) > peak:
            peak = abs(val)

    # Normalize to ~0.78 peak (~ -2.1 dB peak, ~ -13 dB mean)
    gain = 0.78 / peak
    buf = bytearray()
    for val in raw_samples:
        s = max(-0.98, min(0.98, val * gain))
        buf.extend(struct.pack("<h", int(s * 32767)))

    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))


def _fit_cover_9_16(img: Image.Image, w: int = TARGET_W, h: int = TARGET_H) -> Image.Image:
    rgb = img.convert("RGB")
    sw, sh = rgb.size
    scale = max(w / sw, h / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return resized.crop((left, top, left + w, top + h))


def create_ken_burns_clip(
    image_path: Path,
    dest_path: Path,
    duration_sec: float = 4.5,
    zoom_direction: str = "in",
) -> Path:
    """Animate a still image into a smooth 1080x1920 30fps MP4 via FFmpeg zoompan."""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    frames = max(30, int(round(duration_sec * TARGET_FPS)))
    prepared = dest_path.with_suffix(".prep.png")
    img = Image.open(image_path)
    hi = _fit_cover_9_16(img, TARGET_W * 2, TARGET_H * 2)
    hi.save(prepared, "PNG")

    if zoom_direction == "out":
        z_expr = f"max(1.0, 1.10 - 0.10*on/{frames})"
    else:
        z_expr = f"min(1.10, 1.0 + 0.10*on/{frames})"

    vf = (
        f"zoompan=z='{z_expr}':"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={TARGET_W}x{TARGET_H}:fps={TARGET_FPS},"
        f"format=yuv420p,setsar=1"
    )
    try:
        run_ffmpeg(
            [
                "-loop",
                "1",
                "-i",
                str(prepared),
                "-vf",
                vf,
                "-t",
                f"{duration_sec:.2f}",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                str(dest_path),
            ]
        )
    finally:
        prepared.unlink(missing_ok=True)
    return dest_path


def normalize_and_upscale_clip(
    src_video: Path,
    dest_path: Path,
    slow_factor: float = 1.0,
    max_duration: float | None = None,
    keep_audio: bool = False,
) -> Path:
    """Normalize any clip to 1080x1920 30fps yuv420p + gentle sharpen; optionally preserve audio."""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    info = probe_video_info(src_video)
    pts_mult = 1.0 / max(0.55, min(1.5, slow_factor))
    v_filters = [
        f"scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase:flags=lanczos",
        f"crop={TARGET_W}:{TARGET_H}",
        "unsharp=5:5:0.45:3:3:0.2",
        f"setpts={pts_mult:.4f}*(PTS-STARTPTS)",
        f"fps={TARGET_FPS}",
        "format=yuv420p",
        "setsar=1",
    ]
    args = ["-i", str(src_video), "-vf", ",".join(v_filters)]
    if keep_audio and info.get("has_audio"):
        args.extend(["-ar", "44100", "-ac", "2", "-c:a", "aac", "-b:a", "160k"])
    else:
        args.append("-an")
    if max_duration and max_duration > 0:
        args.extend(["-t", f"{max_duration:.2f}"])
    args.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(dest_path),
        ]
    )
    run_ffmpeg(args)
    return dest_path


def create_reverse_clip(
    scene1_video: Path,
    dest_path: Path,
    trim_sec: float = 3.0,
) -> Path:
    """Reverse Scene 1 cleanly to create closing motion at 0 VND."""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={TARGET_W}:{TARGET_H},"
        f"trim=duration={trim_sec:.2f},setpts=PTS-STARTPTS,reverse,setpts=PTS-STARTPTS,"
        f"fps={TARGET_FPS},format=yuv420p,setsar=1"
    )
    run_ffmpeg(
        [
            "-i",
            str(scene1_video),
            "-an",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(dest_path),
        ]
    )
    return dest_path


def extract_last_frame(video_path: Path, dest_png: Path) -> Path:
    dest_png.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(
        [
            "-sseof",
            "-0.15",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            "-vf",
            f"scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase,crop={TARGET_W}:{TARGET_H}",
            str(dest_png),
        ]
    )
    return dest_png


def create_smoke_brand_outro(
    base_image_path: Path | None,
    dest_path: Path,
    brand_name: str,
    deal_text: str = "",
    theme_color: str = "peach",
    duration_sec: float = 3.5,
) -> Path:
    """Render Anua-style visible curling vapor clouds + razor-sharp brand logo outro at 0 VND."""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    theme = THEME_VISUALS.get(theme_color, THEME_VISUALS["peach"])
    smoke_rgb = theme["smoke_rgb"]
    bg_rgb = theme["bg_rgb"]
    dark_bg = (max(18, bg_rgb[0] // 4), max(22, bg_rgb[1] // 4), max(30, bg_rgb[2] // 4))

    if base_image_path and base_image_path.exists():
        base_img = _fit_cover_9_16(Image.open(base_image_path)).convert("RGBA")
    else:
        base_img = Image.new("RGBA", (TARGET_W, TARGET_H), (*bg_rgb, 255))

    # Richer gradient-like dark/tinted canvas so white & pastel curling vapor wisps stand out clearly!
    pastel_canvas = Image.new("RGBA", (TARGET_W, TARGET_H), (*dark_bg, 255))
    glow = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((140, 520, 940, 1400), fill=(*smoke_rgb, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=140))
    pastel_canvas = Image.alpha_composite(pastel_canvas, glow)

    # Layer 1 & 2: Padded swirling smoke clouds (1480x2320) so shifting never clips a straight edge!
    pad = 200
    cw, ch = TARGET_W + pad * 2, TARGET_H + pad * 2
    cloud_wisp_a = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    da = ImageDraw.Draw(cloud_wisp_a)
    for cx, cy, rx, ry, alpha in [
        (360, 1380, 240, 170, 200),
        (560, 1220, 210, 150, 215),
        (780, 1320, 260, 180, 205),
        (980, 1160, 220, 160, 195),
        (480, 1020, 200, 145, 190),
        (860, 980, 230, 160, 200),
        (680, 1140, 260, 180, 220),
    ]:
        da.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, alpha))
    cloud_wisp_a = cloud_wisp_a.filter(ImageFilter.GaussianBlur(radius=65))

    cloud_wisp_b = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    db_draw = ImageDraw.Draw(cloud_wisp_b)
    for cx, cy, rx, ry, alpha in [
        (420, 1120, 230, 145, 210),
        (980, 1260, 240, 155, 210),
        (740, 1440, 280, 170, 205),
        (640, 920, 220, 145, 195),
        (820, 1180, 200, 130, 215),
    ]:
        db_draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(*smoke_rgb, alpha))
    cloud_wisp_b = cloud_wisp_b.filter(ImageFilter.GaussianBlur(radius=58))

    # Crisp Brand Logo + Deal subtitle
    text_layer = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(text_layer)
    brand_display = (brand_name or "Studio").strip()
    font_size = 126 if len(brand_display) <= 6 else 98
    brand_font = load_font(font_size)
    bbox = tdraw.textbbox((0, 0), brand_display, font=brand_font)
    while (bbox[2] - bbox[0]) > (TARGET_W - 140) and font_size > 52:
        font_size -= 6
        brand_font = load_font(font_size)
        bbox = tdraw.textbbox((0, 0), brand_display, font=brand_font)

    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bx = (TARGET_W - tw) // 2 - bbox[0]
    by = (TARGET_H - th) // 2 - 70 - bbox[1]
    tdraw.text((bx + 4, by + 6), brand_display, font=brand_font, fill=(10, 12, 18, 165))
    tdraw.text((bx, by), brand_display, font=brand_font, fill=(255, 255, 255, 255))

    if deal_text.strip():
        sub_font = load_font(42)
        sub_wrapped = "\n".join(textwrap.wrap(deal_text.strip(), width=26)[:2])
        sb = tdraw.multiline_textbbox((0, 0), sub_wrapped, font=sub_font, align="center", spacing=10)
        sw = sb[2] - sb[0]
        sx = (TARGET_W - sw) // 2 - sb[0]
        sy = by + bbox[3] + 58
        pad_x, pad_y = 32, 18
        tdraw.rounded_rectangle(
            (sx + sb[0] - pad_x, sy + sb[1] - pad_y, sx + sb[2] + pad_x, sy + sb[3] + pad_y),
            radius=26,
            fill=(15, 18, 26, 190),
        )
        tdraw.multiline_text((sx, sy), sub_wrapped, font=sub_font, fill=(255, 255, 255, 255), align="center", spacing=10)

    total_frames = max(30, int(round(duration_sec * TARGET_FPS)))
    raw_frames = bytearray()

    work_w, work_h = 540, 960
    work_pad = pad // 2
    base_s = base_img.resize((work_w, work_h), Image.Resampling.BILINEAR)
    pastel_s = pastel_canvas.resize((work_w, work_h), Image.Resampling.BILINEAR)
    ca_s = cloud_wisp_a.resize((work_w + work_pad * 2, work_h + work_pad * 2), Image.Resampling.BILINEAR)
    cb_s = cloud_wisp_b.resize((work_w + work_pad * 2, work_h + work_pad * 2), Image.Resampling.BILINEAR)
    txt_s = text_layer.resize((work_w, work_h), Image.Resampling.LANCZOS)

    for idx in range(total_frames):
        p = idx / max(1, total_frames - 1)
        bg_mix = max(0.0, min(1.0, (p - 0.12) / 0.50))
        frame = Image.blend(base_s, pastel_s, bg_mix)

        # Billowing curling motion cropped from padded cloud canvas (zero clipped borders!)
        mist_alpha = min(1.0, math.sin(min(1.0, p * 1.15) * math.pi) * 1.15 + 0.18)
        shift_y_a = int((0.5 - p) * 90)
        shift_x_a = int(math.sin(p * math.pi * 1.5) * 65)
        shift_y_b = int((p - 0.5) * 80)
        shift_x_b = int(-math.cos(p * math.pi) * 75)

        cx_a = max(0, min(work_pad * 2, work_pad - shift_x_a))
        cy_a = max(0, min(work_pad * 2, work_pad - shift_y_a))
        cx_b = max(0, min(work_pad * 2, work_pad - shift_x_b))
        cy_b = max(0, min(work_pad * 2, work_pad - shift_y_b))

        ca_shifted = ca_s.crop((cx_a, cy_a, cx_a + work_w, cy_a + work_h))
        cb_shifted = cb_s.crop((cx_b, cy_b, cx_b + work_w, cy_b + work_h))

        ca_mod = ca_shifted.copy()
        ca_mod.putalpha(ca_mod.getchannel("A").point(lambda v: int(v * mist_alpha * 0.85)))
        frame = Image.alpha_composite(frame, ca_mod)

        cb_mod = cb_shifted.copy()
        cb_mod.putalpha(cb_mod.getchannel("A").point(lambda v: int(v * mist_alpha * 0.85)))
        frame = Image.alpha_composite(frame, cb_mod)

        txt_alpha = max(0.0, min(1.0, (p - 0.36) / 0.28))
        if txt_alpha > 0.01:
            t_mod = txt_s.copy()
            t_mod.putalpha(t_mod.getchannel("A").point(lambda v: int(v * txt_alpha)))
            frame = Image.alpha_composite(frame, t_mod)

        raw_frames.extend(frame.convert("RGB").tobytes())

    run_ffmpeg(
        [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{work_w}x{work_h}",
            "-r",
            str(TARGET_FPS),
            "-i",
            "-",
            "-vf",
            f"scale={TARGET_W}:{TARGET_H}:flags=lanczos,format=yuv420p,setsar=1",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            str(dest_path),
        ],
        stdin_bytes=bytes(raw_frames),
    )
    return dest_path


def _fit_tiktok_caption_layout(
    draw: ImageDraw.ImageDraw,
    clean: str,
    max_text_w: int = TARGET_W - 220,
) -> tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, str, tuple[int, int, int, int]]:
    """Choose the largest adaptive font & word-wrap without ever dropping trailing words."""
    candidates = [(44, 28), (40, 32), (36, 36), (32, 40)]
    for font_size, wrap_w in candidates:
        font = load_font(font_size)
        wrapped = "\n".join(
            textwrap.wrap(clean, width=wrap_w, break_long_words=False, break_on_hyphens=False)
        )
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, align="center", spacing=10)
        tw = bbox[2] - bbox[0]
        line_count = wrapped.count("\n") + 1
        if tw <= max_text_w and line_count <= 3:
            return font, wrapped, bbox

    fallback_font = load_font(30)
    fallback_wrapped = "\n".join(
        textwrap.wrap(clean, width=44, break_long_words=False, break_on_hyphens=False)
    )
    fallback_bbox = draw.multiline_textbbox((0, 0), fallback_wrapped, font=fallback_font, align="center", spacing=10)
    return fallback_font, fallback_wrapped, fallback_bbox


def render_tiktok_text_overlay_png(
    text: str,
    dest_png: Path,
    position: str = "safe_lower",
) -> Path:
    """Render TikTok-safe Vietnamese + emoji overlay text onto transparent 1080x1920 PNG."""
    dest_png.parent.mkdir(parents=True, exist_ok=True)
    canvas = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        canvas.save(dest_png, "PNG")
        return dest_png

    draw = ImageDraw.Draw(canvas)
    max_text_w = TARGET_W - 220  # 860px: leaves 80px left & 140px right to clear TikTok right icons
    font, wrapped, bbox = _fit_tiktok_caption_layout(draw, clean, max_text_w=max_text_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    # Center within safe horizontal zone [80 .. TARGET_W - 140]
    safe_center_x = 80 + max_text_w // 2
    x = max(80, safe_center_x - tw // 2)
    if position == "top":
        y = 260
    elif position == "center":
        y = (TARGET_H - th) // 2 - 40
    else:
        y = TARGET_H - th - 360

    bx = x - bbox[0]
    by = y - bbox[1]
    pad_x, pad_y = 24, 14
    draw.rounded_rectangle(
        (x - pad_x, y - pad_y, x + tw + pad_x, y + th + pad_y),
        radius=20,
        fill=(16, 18, 24, 150),
    )
    draw.multiline_text(
        (bx, by),
        wrapped,
        font=font,
        fill=(255, 255, 255, 255),
        align="center",
        spacing=10,
        stroke_width=2,
        stroke_fill=(0, 0, 0, 200),
    )
    canvas.save(dest_png, "PNG")
    return dest_png


SPEECH_GATE_NOISE_DB = -35
SPEECH_GATE_MIN_SILENCE = 0.3
SPEECH_GATE_MIN_SPEECH = 0.7
SPEECH_GATE_PAD = 0.12


def detect_speech_keep_ranges(media: Path, total_dur: float) -> list[tuple[float, float]] | None:
    """Return sound ranges long enough to be speech. Short blips (breaths, groans, clicks) are dropped.

    Returns None when detection fails, so callers keep the original audio untouched.
    """
    try:
        proc = subprocess.run(
            [get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(media), "-vn",
             "-af", f"silencedetect=noise={SPEECH_GATE_NOISE_DB}dB:d={SPEECH_GATE_MIN_SILENCE}",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=120,
        )
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", proc.stderr)]
    silences = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else total_dur
        silences.append((max(0.0, s), min(total_dur, e)))
    sounds: list[tuple[float, float]] = []
    cursor = 0.0
    for s, e in silences:
        if s > cursor:
            sounds.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < total_dur:
        sounds.append((cursor, total_dur))
    return [
        (max(0.0, a - SPEECH_GATE_PAD), min(total_dur, b + SPEECH_GATE_PAD))
        for a, b in sounds
        if b - a >= SPEECH_GATE_MIN_SPEECH
    ]


def speech_gate_filter(ranges: list[tuple[float, float]] | None) -> str:
    """FFmpeg volume filter that keeps only speech ranges and mutes every gap."""
    if ranges is None:
        return ""
    if not ranges:
        return "volume=0,"
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in ranges)
    return f"volume='gt({expr},0)':eval=frame,"


def _mix_final_audio_and_mux(
    stitched_base: Path,
    output_mp4: Path,
    final_dur: float,
    total_samples: int | None,
    bgm_path: Path | None,
    voiceover_path: Path | None,
    keep_clip_audio: bool,
) -> None:
    """Mix clip/voiceover/BGM cleanly into stereo 44100Hz AAC without clipping or timeline drift."""
    has_bgm = bgm_path is not None and bgm_path.exists() and bgm_path.stat().st_size > 1000
    has_vo = (not keep_clip_audio) and voiceover_path is not None and voiceover_path.exists() and voiceover_path.stat().st_size > 1000

    vo_delay_ms = TTS_PREFERRED_DELAY_MS
    if has_vo and total_samples is not None and voiceover_path is not None:
        vo_check = validate_voiceover_for_timeline(
            voiceover_path=voiceover_path,
            total_samples=total_samples,
            preferred_delay_ms=TTS_PREFERRED_DELAY_MS,
        )
        vo_delay_ms = int(vo_check["effective_delay_ms"])
    delay_filter = f"adelay={vo_delay_ms}|{vo_delay_ms}," if vo_delay_ms > 0 else ""

    tail_clamp = (
        f",aresample={TARGET_SAMPLE_RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,"
        f"apad,atrim=start_sample=0:end_sample={total_samples},asetpts=PTS-STARTPTS"
        if total_samples is not None
        else f",aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo"
    )
    t_args = [] if total_samples is not None else ["-t", f"{final_dur:.3f}"]

    gate = speech_gate_filter(detect_speech_keep_ranges(stitched_base, final_dur)) if keep_clip_audio else ""

    if keep_clip_audio and has_bgm:
        af = (
            f"[0:a]{gate}aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo,volume=1.65[clip_a];"
            f"[1:a]aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo,volume=0.30,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, final_dur - 1.0):.2f}:d=1.0[bgm];"
            f"[clip_a][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95{tail_clamp}[aout]"
        )
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                *t_args,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif keep_clip_audio:
        af = f"[0:a]{gate}volume=1.25{tail_clamp}[aout]"
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                *t_args,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif has_bgm and has_vo:
        af = (
            f"[1:a]aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo,volume=0.38,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, final_dur - 1.2):.2f}:d=1.2[bgm];"
            f"[2:a]aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo,{delay_filter}volume=1.95[vo];"
            f"[bgm][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95{tail_clamp}[aout]"
        )
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-i", str(voiceover_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                *t_args,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif has_bgm:
        af = (
            f"[1:a]aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo,volume=0.90,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, final_dur - 1.2):.2f}:d=1.2{tail_clamp}[aout]"
        )
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                *t_args,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif has_vo:
        af = (
            f"[1:a]aresample={TARGET_SAMPLE_RATE},aformat=channel_layouts=stereo,"
            f"{delay_filter}volume=1.55{tail_clamp}[aout]"
        )
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-i", str(voiceover_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                *t_args,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    else:
        dur_arg = f"{final_dur + 0.5:.3f}" if total_samples is not None else f"{final_dur:.3f}"
        af = f"[1:a]volume=1.0{tail_clamp}[aout]"
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-f", "lavfi", "-t", dur_arg, "-i", f"anullsrc=channel_layout=stereo:sample_rate={TARGET_SAMPLE_RATE}",
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                *t_args,
                "-c:v", "copy", "-c:a", "aac", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )


def _stitch_exact_timeline(
    segment_paths: list[Path],
    segment_captions: list[str],
    target_durations: list[float],
    scene_labels: list[str] | None,
    output_mp4: Path,
    thumbnail_jpg: Path,
    bgm_path: Path | None,
    voiceover_path: Path | None,
    anti_duplicate: bool,
    keep_clip_audio: bool,
    render_overlays: bool,
) -> dict[str, Any]:
    """Exact frame/sample-accurate hard-cut stitching (1080x1920, SAR 1:1, CFR 30fps)."""
    import shutil

    plan = validate_timeline_segments(
        segment_paths=segment_paths,
        target_durations=target_durations,
        scene_labels=scene_labels,
        keep_clip_audio=keep_clip_audio,
    )
    segments = plan["segments"]
    warnings: list[str] = list(plan["warnings"])

    temp_dir = output_mp4.parent / "_tmp_stitch"
    if temp_dir.exists():
        shutil.rmtree(temp_dir, ignore_errors=True)
    temp_dir.mkdir(parents=True, exist_ok=True)

    normalized_mkv: list[Path] = []
    target_frames_list: list[int] = []
    for idx, seg_meta in enumerate(segments):
        seg_path: Path = seg_meta["path"]
        info = seg_meta["probe"]
        t_frames = int(seg_meta["target_frames"])
        t_samples = int(seg_meta["target_samples"])
        t_sec = float(seg_meta["target_sec"])
        target_frames_list.append(t_frames)

        cap = segment_captions[idx] if (render_overlays and idx < len(segment_captions)) else ""
        out_seg = temp_dir / f"seg_exact_{idx}.mkv"
        inputs_seg = ["-i", str(seg_path)]
        if keep_clip_audio and not info.get("has_audio"):
            inputs_seg.extend(
                ["-f", "lavfi", "-t", f"{t_sec + 0.5:.3f}", "-i", f"anullsrc=channel_layout=stereo:sample_rate={TARGET_SAMPLE_RATE}"]
            )
            audio_src_idx = 1
        else:
            audio_src_idx = 0

        v_chain = f"[0:v]scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase:flags=lanczos,crop={TARGET_W}:{TARGET_H}"
        if cap.strip():
            ov_png = temp_dir / f"overlay_{idx}.png"
            render_tiktok_text_overlay_png(cap, ov_png, position="safe_lower")
            ov_input_idx = 2 if (keep_clip_audio and not info.get("has_audio")) else 1
            inputs_seg.extend(["-i", str(ov_png)])
            v_chain = f"{v_chain}[base_{idx}];[base_{idx}][{ov_input_idx}:v]overlay=0:0:format=auto"

        pad_sec = max(0.5, t_sec - float(seg_meta["actual_dur"]) + 0.5) if seg_meta["needs_pad"] else 0.25
        vf = (
            f"{v_chain},tpad=stop_mode=clone:stop_duration={pad_sec:.3f},"
            f"fps={TARGET_FPS},trim=start_frame=0:end_frame={t_frames},setpts=PTS-STARTPTS,"
            f"format=yuv420p,setsar=1[v]"
        )

        if keep_clip_audio:
            af = (
                f"[{audio_src_idx}:a]aresample={TARGET_SAMPLE_RATE},"
                f"aformat=sample_fmts=s16:channel_layouts=stereo,"
                f"apad,atrim=start_sample=0:end_sample={t_samples},asetpts=PTS-STARTPTS[a]"
            )
            run_ffmpeg(
                [
                    *inputs_seg,
                    "-filter_complex",
                    f"{vf};{af}",
                    "-map", "[v]", "-map", "[a]",
                    "-fps_mode", "cfr", "-frames:v", str(t_frames),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2",
                    str(out_seg),
                ]
            )
        else:
            run_ffmpeg(
                [
                    *inputs_seg,
                    "-filter_complex",
                    vf,
                    "-map", "[v]", "-an",
                    "-fps_mode", "cfr", "-frames:v", str(t_frames),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                    str(out_seg),
                ]
            )
        normalized_mkv.append(out_seg)

    total_frames = sum(target_frames_list)
    total_sec = total_frames / float(TARGET_FPS)
    total_samples = int(round(total_frames * TARGET_SAMPLE_RATE / TARGET_FPS))

    stitched_base = temp_dir / "stitched_exact.mkv"
    if len(normalized_mkv) == 1 and not anti_duplicate:
        stitched_base = normalized_mkv[0]
    else:
        inputs: list[str] = []
        filter_parts: list[str] = []
        concat_streams: list[str] = []
        for i, seg_p in enumerate(normalized_mkv):
            inputs.extend(["-i", str(seg_p)])
            filter_parts.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}]")
            concat_streams.append(f"[v{i}]")
            if keep_clip_audio:
                filter_parts.append(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}]")
                concat_streams.append(f"[a{i}]")

        a_count = 1 if keep_clip_audio else 0
        out_tags = "[vcat][acat]" if keep_clip_audio else "[vcat]"
        filter_parts.append(f"{''.join(concat_streams)}concat=n={len(normalized_mkv)}:v=1:a={a_count}{out_tags}")

        last_v = "vcat"
        if anti_duplicate:
            # Visual-only anti-duplicate: preserves 100% exact frames, audio timing & SAR 1:1 (no setpts speed shift)
            filter_parts.append(
                f"[{last_v}]scale=1102:1960:flags=lanczos,crop={TARGET_W}:{TARGET_H},"
                f"eq=brightness=0.01:saturation=1.04,setsar=1,format=yuv420p[vfinal]"
            )
            last_v = "vfinal"

        cmd_concat = [*inputs, "-filter_complex", ";".join(filter_parts), "-map", f"[{last_v}]"]
        if keep_clip_audio:
            cmd_concat.extend(["-map", "[acat]", "-c:a", "pcm_s16le", "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2"])
        else:
            cmd_concat.append("-an")
        cmd_concat.extend(
            [
                "-fps_mode", "cfr", "-frames:v", str(total_frames),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                str(stitched_base),
            ]
        )
        run_ffmpeg(cmd_concat)

    _mix_final_audio_and_mux(
        stitched_base=stitched_base,
        output_mp4=output_mp4,
        final_dur=total_sec,
        total_samples=total_samples,
        bgm_path=bgm_path,
        voiceover_path=voiceover_path,
        keep_clip_audio=keep_clip_audio,
    )

    run_ffmpeg(
        [
            "-ss", f"{min(1.5, total_sec * 0.25):.2f}",
            "-i", str(output_mp4),
            "-frames:v", "1", "-q:v", "2",
            str(thumbnail_jpg),
        ]
    )

    out_probe = inspect_media_exact(output_mp4)
    if int(out_probe.get("video_frames") or 0) != total_frames:
        raise RuntimeError(
            f"Lỗi khớp frame đầu ra: đạt {out_probe.get('video_frames')} frames thay vì {total_frames} frames."
        )
    out_probe.update(detect_audio_levels(output_mp4))
    out_probe["timeline_durations"] = [round(f / float(TARGET_FPS), 4) for f in target_frames_list]
    out_probe["expected_frames"] = total_frames
    out_probe["expected_duration_sec"] = round(total_sec, 3)
    out_probe["timeline_warnings"] = warnings
    out_probe["transition_mode"] = "hard_cut"
    out_probe["anti_duplicate"] = anti_duplicate
    out_probe["render_overlays"] = render_overlays
    return out_probe


def stitch_final_video(
    segment_paths: list[Path],
    segment_captions: list[str],
    output_mp4: Path,
    thumbnail_jpg: Path,
    bgm_path: Path | None = None,
    voiceover_path: Path | None = None,
    anti_duplicate: bool = False,
    crossfade_sec: float = 0.35,
    keep_clip_audio: bool = False,
    segment_target_durations: list[float] | None = None,
    scene_labels: list[str] | None = None,
    exact_timeline: bool = False,
    render_overlays: bool = True,
) -> dict[str, Any]:
    """Concatenate normalized 1080x1920 segments cleanly (hard-cut exact timeline or legacy crossfade)."""
    if not segment_paths:
        raise ValueError("Chưa có đoạn video nào để ghép.")

    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    if exact_timeline:
        if segment_target_durations is None:
            segment_target_durations = [float(probe_video_info(p)["duration"] or 8.0) for p in segment_paths]
        return _stitch_exact_timeline(
            segment_paths=segment_paths,
            segment_captions=segment_captions,
            target_durations=segment_target_durations,
            scene_labels=scene_labels,
            output_mp4=output_mp4,
            thumbnail_jpg=thumbnail_jpg,
            bgm_path=bgm_path,
            voiceover_path=voiceover_path,
            anti_duplicate=anti_duplicate,
            keep_clip_audio=keep_clip_audio,
            render_overlays=render_overlays,
        )

    temp_dir = output_mp4.parent / "_tmp_stitch"
    temp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Legacy mode: Apply per-segment caption overlays & optional clip audio normalization
    overlaid_segments: list[Path] = []
    durations: list[float] = []
    for idx, seg in enumerate(segment_paths):
        cap = segment_captions[idx] if (render_overlays and idx < len(segment_captions)) else ""
        info = probe_video_info(seg)
        dur = max(1.0, float(info["duration"] or 4.0))
        durations.append(dur)

        out_seg = temp_dir / f"seg_norm_{idx}.mp4"
        inputs_seg = ["-i", str(seg)]
        if keep_clip_audio and not info.get("has_audio"):
            inputs_seg.extend(["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"])
            audio_src_idx = 1
        else:
            audio_src_idx = 0

        if cap.strip():
            ov_png = temp_dir / f"overlay_{idx}.png"
            render_tiktok_text_overlay_png(cap, ov_png, position="safe_lower")
            ov_input_idx = 2 if (keep_clip_audio and not info.get("has_audio")) else 1
            inputs_seg.extend(["-i", str(ov_png)])
            vf = f"[0:v][{ov_input_idx}:v]overlay=0:0:format=auto,scale={TARGET_W}:{TARGET_H},fps={TARGET_FPS},format=yuv420p,setsar=1[v]"
        else:
            vf = f"[0:v]scale={TARGET_W}:{TARGET_H},fps={TARGET_FPS},format=yuv420p,setsar=1[v]"

        if keep_clip_audio:
            af = f"[{audio_src_idx}:a]aresample=44100,aformat=channel_layouts=stereo,apad[a]"
            run_ffmpeg(
                [
                    *inputs_seg,
                    "-filter_complex",
                    f"{vf};{af}",
                    "-map", "[v]", "-map", "[a]",
                    "-t", f"{dur:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k",
                    str(out_seg),
                ]
            )
        else:
            run_ffmpeg(
                [
                    *inputs_seg,
                    "-filter_complex",
                    vf,
                    "-map", "[v]", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    str(out_seg),
                ]
            )
        overlaid_segments.append(out_seg)

    # 2. Stitch video (legacy crossfade when crossfade_sec > 0)
    stitched_base = temp_dir / "stitched_base.mp4"
    if len(overlaid_segments) == 1:
        vf_single = f"fps={TARGET_FPS},format=yuv420p,setsar=1"
        if anti_duplicate:
            vf_single = (
                f"scale=1102:1960:flags=lanczos,crop={TARGET_W}:{TARGET_H},setsar=1,"
                f"eq=brightness=0.01:saturation=1.04,{vf_single}"
            )
        args_single = ["-i", str(overlaid_segments[0]), "-vf", vf_single, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19"]
        if keep_clip_audio:
            args_single.extend(["-c:a", "aac", "-b:a", "160k"])
        else:
            args_single.append("-an")
        args_single.append(str(stitched_base))
        run_ffmpeg(args_single)
    else:
        inputs = []
        filter_parts = []
        for i, seg_p in enumerate(overlaid_segments):
            inputs.extend(["-i", str(seg_p)])
            filter_parts.append(
                f"[{i}:v]scale={TARGET_W}:{TARGET_H},fps={TARGET_FPS},format=yuv420p,setsar=1,setpts=PTS-STARTPTS[v{i}]"
            )
            if keep_clip_audio:
                filter_parts.append(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}]")

        offset = max(0.2, durations[0] - crossfade_sec)
        last_v = "v0"
        last_a = "a0"
        for i in range(1, len(overlaid_segments)):
            cf = min(crossfade_sec, durations[i - 1] * 0.35, durations[i] * 0.35)
            out_v = f"xfv{i}"
            filter_parts.append(f"[{last_v}][v{i}]xfade=transition=fade:duration={cf:.2f}:offset={offset:.2f}[{out_v}]")
            last_v = out_v
            if keep_clip_audio:
                out_a = f"xfa{i}"
                filter_parts.append(f"[{last_a}][a{i}]acrossfade=d={cf:.2f}:c1=tri:c2=tri[{out_a}]")
                last_a = out_a
            if i < len(overlaid_segments) - 1:
                offset = max(offset + 0.3, offset + durations[i] - cf)

        if anti_duplicate:
            filter_parts.append(
                f"[{last_v}]scale=1102:1960:flags=lanczos,crop={TARGET_W}:{TARGET_H},"
                f"eq=brightness=0.01:saturation=1.04,setsar=1,format=yuv420p[vfinal]"
            )
            last_v = "vfinal"

        maps = ["-map", f"[{last_v}]"]
        cmd_stitch = [*inputs, "-filter_complex", ";".join(filter_parts), *maps]
        if keep_clip_audio:
            cmd_stitch.extend(["-map", f"[{last_a}]", "-c:a", "aac", "-b:a", "160k"])
        else:
            cmd_stitch.append("-an")
        cmd_stitch.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", str(stitched_base)])
        run_ffmpeg(cmd_stitch)

    final_info = probe_video_info(stitched_base)
    final_dur = max(1.0, float(final_info["duration"] or 15.0))

    _mix_final_audio_and_mux(
        stitched_base=stitched_base,
        output_mp4=output_mp4,
        final_dur=final_dur,
        total_samples=None,
        bgm_path=bgm_path,
        voiceover_path=voiceover_path,
        keep_clip_audio=keep_clip_audio,
    )

    run_ffmpeg(
        [
            "-ss", f"{min(1.5, final_dur * 0.25):.2f}",
            "-i", str(output_mp4),
            "-frames:v", "1", "-q:v", "2",
            str(thumbnail_jpg),
        ]
    )

    out_probe = inspect_media_exact(output_mp4)
    out_probe.update(detect_audio_levels(output_mp4))
    out_probe["timeline_durations"] = durations
    out_probe["timeline_warnings"] = []
    out_probe["transition_mode"] = "crossfade" if crossfade_sec > 0 else "hard_cut"
    return out_probe


def write_srt_and_posting_pack(
    output_dir: Path,
    captions: list[str],
    durations: list[float],
    posting_pack: dict[str, Any],
    max_duration_sec: float | None = None,
) -> tuple[Path, Path]:
    """Write SRT subtitle file bounded strictly within the output timeline and TikTok Posting Pack."""
    srt_path = output_dir / "subtitles.srt"
    pack_path = output_dir / "posting_pack.txt"
    timeline_limit = max_duration_sec if max_duration_sec is not None else sum(durations)

    def fmt_ts(sec: float) -> str:
        ms = int(round(max(0.0, sec) * 1000))
        h = ms // 3600000
        m = (ms % 3600000) // 60000
        s = (ms % 60000) // 1000
        rem = ms % 1000
        return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"

    srt_lines: list[str] = []
    cur = 0.0
    idx = 1
    for cap, dur in zip(captions, durations):
        start_sec = min(cur, timeline_limit)
        end_sec = min(cur + float(dur), timeline_limit)
        text = (cap or "").strip()
        if text and end_sec > start_sec:
            srt_lines.append(f"{idx}\n{fmt_ts(start_sec)} --> {fmt_ts(end_sec)}\n{text}\n")
            idx += 1
        cur += float(dur)
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    hashtags_str = " ".join(posting_pack.get("hashtags", []))
    pack_txt = (
        f"=== TỪ KHÓA SEO MỞ ĐẦU ===\n{posting_pack.get('seo_phrase', '')}\n\n"
        f"=== CHỮ ẢNH BÌA (COVER TEXT) ===\n{posting_pack.get('cover_text', '')}\n\n"
        f"=== CAPTION ĐĂNG TIKTOK ===\n{posting_pack.get('caption', '')}\n\n"
        f"=== HASHTAGS ===\n{hashtags_str}\n\n"
        f"=== BÌNH LUẬN GHIM SẴN ===\n{posting_pack.get('pinned_comment', '')}\n"
    )
    pack_path.write_text(pack_txt, encoding="utf-8")
    return srt_path, pack_path
