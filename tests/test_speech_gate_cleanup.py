"""Offline test for automatic speech-gap cleanup in app/video_engine.py."""
from __future__ import annotations

import subprocess
from pathlib import Path

from app.video_engine import detect_speech_keep_ranges, get_ffmpeg_exe, speech_gate_filter


def test_speech_gate_drops_short_blip_and_keeps_speech(tmp_path: Path) -> None:
    ff = get_ffmpeg_exe()
    wav = tmp_path / "sample.wav"
    # 8s audio: 1.4s tone (speech 1), silence, 0.4s short blip (noise), silence, 1.5s tone (speech 2), silence
    subprocess.run(
        [
            ff, "-y", "-f", "lavfi", "-i",
            (
                "aevalsrc="
                "'if(lt(t,1.4),0.3*sin(2*PI*440*t),"
                "if(between(t,3.1,3.5),0.3*sin(2*PI*880*t),"
                "if(between(t,4.9,6.4),0.3*sin(2*PI*440*t),0)))':s=44100:d=8"
            ),
            str(wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ranges = detect_speech_keep_ranges(wav, 8.0)
    assert ranges is not None
    assert len(ranges) == 2
    assert ranges[0][0] == 0.0 and ranges[0][1] >= 1.4
    assert ranges[1][0] <= 4.9 and ranges[1][1] >= 6.4
    # Short 0.4s blip at 3.1-3.5s must not be in any kept range
    for a, b in ranges:
        assert not (a <= 3.3 <= b)

    flt = speech_gate_filter(ranges)
    assert flt.startswith("volume='gt(")
    assert speech_gate_filter(None) == ""
    assert speech_gate_filter([]) == "volume=0,"
