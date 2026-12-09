"""Cost-killer local video engine using bundled Apple Silicon FFmpeg and Pillow (v2.0).

Fixes & Upgrades:
- Pleasant arpeggiated electric-piano/plucked ambient BGM normalized to ~-14 dB (no more quiet -24 dB buzz)
- Multi-layer curling pastel mist clouds in Smoke Brand Outro (clearly visible wisps + crisp logo)
- Optional clip-audio preservation (for Google Flow Omni Flash / Veo 3 & real handheld clips with voice!)
- Safe-zone Pillow overlays + 480p->1080p Lanczos upscale + gentle slow-mo + Ken Burns + Reverse
"""

from __future__ import annotations

import math
import re
import struct
import subprocess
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


def probe_video_info(video_path: Path) -> dict[str, Any]:
    """Read resolution, duration, and audio flag using FFmpeg stderr summary."""
    proc = subprocess.run(
        [get_ffmpeg_exe(), "-i", str(video_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    info = proc.stderr
    dur_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", info)
    duration = 0.0
    if dur_match:
        h, m, s = dur_match.groups()
        duration = int(h) * 3600 + int(m) * 60 + float(s)
    size_match = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", info)
    width = int(size_match.group(1)) if size_match else 0
    height = int(size_match.group(2)) if size_match else 0
    has_audio = "Audio:" in info
    return {
        "duration": round(duration, 3),
        "width": width,
        "height": height,
        "has_audio": has_audio,
    }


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
) -> dict[str, Any]:
    """Concatenate normalized 1080x1920 segments with xfade, safe-zone overlays, loud audio mix."""
    if not segment_paths:
        raise ValueError("Chưa có đoạn video nào để ghép.")

    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = output_mp4.parent / "_tmp_stitch"
    temp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Apply per-segment caption overlays & normalize audio streams if keep_clip_audio=True
    overlaid_segments: list[Path] = []
    durations: list[float] = []
    for idx, seg in enumerate(segment_paths):
        cap = segment_captions[idx] if idx < len(segment_captions) else ""
        info = probe_video_info(seg)
        dur = max(1.0, float(info["duration"] or 4.0))
        durations.append(dur)

        out_seg = temp_dir / f"seg_norm_{idx}.mp4"
        inputs_seg = ["-i", str(seg)]
        if keep_clip_audio and not info.get("has_audio"):
            # Synthesize matching silent stereo track so concat audio filters align cleanly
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
                    "-map",
                    "[v]",
                    "-map",
                    "[a]",
                    "-t",
                    f"{dur:.3f}",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "20",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "160k",
                    str(out_seg),
                ]
            )
        else:
            run_ffmpeg(
                [
                    *inputs_seg,
                    "-filter_complex",
                    vf,
                    "-map",
                    "[v]",
                    "-an",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "20",
                    "-pix_fmt",
                    "yuv420p",
                    str(out_seg),
                ]
            )
        overlaid_segments.append(out_seg)

    # 2. Stitch video (and clip audio when keep_clip_audio=True)
    stitched_base = temp_dir / "stitched_base.mp4"
    if len(overlaid_segments) == 1:
        vf_single = f"fps={TARGET_FPS},format=yuv420p,setsar=1"
        if anti_duplicate:
            vf_single = (
                f"scale=1102:1960:flags=lanczos,crop={TARGET_W}:{TARGET_H},"
                f"eq=brightness=0.01:saturation=1.04,setpts=0.985*PTS,{vf_single}"
            )
        args_single = ["-i", str(overlaid_segments[0]), "-vf", vf_single, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19"]
        if keep_clip_audio:
            args_single.extend(["-c:a", "aac", "-b:a", "160k"])
        else:
            args_single.append("-an")
        args_single.append(str(stitched_base))
        run_ffmpeg(args_single)
    else:
        inputs: list[str] = []
        filter_parts: list[str] = []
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
                f"eq=brightness=0.01:saturation=1.04,setpts=0.985*PTS,format=yuv420p[vfinal]"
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

    # 3. Mix audio cleanly with guaranteed audible levels (~-14 dB mean)
    has_bgm = bgm_path is not None and bgm_path.exists() and bgm_path.stat().st_size > 1000
    has_vo = (not keep_clip_audio) and voiceover_path is not None and voiceover_path.exists() and voiceover_path.stat().st_size > 1000

    if keep_clip_audio and has_bgm:
        af = (
            f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.65[clip_a];"
            f"[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.30,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, final_dur - 1.0):.2f}:d=1.0[bgm];"
            f"[clip_a][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]"
        )
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                "-t", f"{final_dur:.2f}",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif keep_clip_audio:
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-af", "volume=1.25",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif has_bgm and has_vo:
        af = (
            f"[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.38,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, final_dur - 1.2):.2f}:d=1.2[bgm];"
            f"[2:a]aresample=44100,aformat=channel_layouts=stereo,adelay=350|350,volume=1.95[vo];"
            f"[bgm][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]"
        )
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-i", str(voiceover_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                "-t", f"{final_dur:.2f}",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif has_bgm:
        af = f"[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.90,afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, final_dur - 1.2):.2f}:d=1.2[aout]"
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-filter_complex", af,
                "-map", "0:v", "-map", "[aout]",
                "-t", f"{final_dur:.2f}",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    elif has_vo:
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-i", str(voiceover_path),
                "-af", "volume=1.55",
                "-map", "0:v", "-map", "1:a",
                "-t", f"{final_dur:.2f}",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    else:
        run_ffmpeg(
            [
                "-i", str(stitched_base),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                "-map", "0:v", "-map", "1:a",
                "-t", f"{final_dur:.2f}",
                "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart",
                str(output_mp4),
            ]
        )

    # 4. Extract crisp thumbnail
    run_ffmpeg(
        [
            "-ss",
            f"{min(1.5, final_dur * 0.25):.2f}",
            "-i",
            str(output_mp4),
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(thumbnail_jpg),
        ]
    )

    out_probe = probe_video_info(output_mp4)
    out_probe.update(detect_audio_levels(output_mp4))
    return out_probe


def write_srt_and_posting_pack(
    output_dir: Path,
    captions: list[str],
    durations: list[float],
    posting_pack: dict[str, Any],
) -> tuple[Path, Path]:
    """Write SRT subtitle file and TikTok Posting Pack text file."""
    srt_path = output_dir / "subtitles.srt"
    pack_path = output_dir / "posting_pack.txt"

    def fmt_ts(sec: float) -> str:
        ms = int(round(sec * 1000))
        h = ms // 3600000
        m = (ms % 3600000) // 60000
        s = (ms % 60000) // 1000
        rem = ms % 1000
        return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"

    srt_lines: list[str] = []
    cur = 0.0
    idx = 1
    for cap, dur in zip(captions, durations):
        text = (cap or "").strip()
        if text:
            srt_lines.append(f"{idx}\n{fmt_ts(cur)} --> {fmt_ts(cur + dur)}\n{text}\n")
            idx += 1
        cur += dur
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
