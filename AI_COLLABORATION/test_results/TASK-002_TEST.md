# TASK-002 TEST RESULTS — EXACT VIDEO TIMELINE (AFFILI STUDIO)

- **Task ID:** `TASK-002`
- **Branch:** `collaboration`
- **Base Commit:** `e2cb617a9f1a9a9785e82af7598c90467aed9778`
- **Implementation Commit:** `45e702b097004972cb6edca4a390351258095704`
- **Executed At:** `2026-12-11T12:18:05+07:00`
- **Additional Cost:** `0 VNĐ`

## 1. Automated Test Suites
1. **Exact Video Timeline Suite (Offline FFmpeg synthetic clips):**
   - **Command:** `.venv/bin/pytest -v tests/test_video_timeline.py`
   - **Exit Code:** `0`
   - **Result:** **`6 passed, 1 warning in 46.22s`** (`0` failed)
   - **Cases verified:**
     - `test_1_exact_3x8s_hard_cut_720_frames_and_srt`: PASSED (`1080x1920`, `SAR 1:1`, `30.0 fps`, `720` frames, `24.000s`, audio `24.000s` @ `44100 Hz` stereo, `hard_cut`, SRT `00:00:00,000 -> 00:00:08,000 -> 00:00:16,000 -> 00:00:24,000`).
     - `test_2_variable_scene_counts_2_to_5_and_durations`: PASSED (`2×5s = 300 frames / 10.0s`, `4×6s = 720 frames / 24.0s`, `5×4s = 600 frames / 20.0s`).
     - `test_3_anti_duplicate_preserves_exact_720_frames_and_overlay_toggle`: PASSED (`anti_duplicate=True` giữ nguyên `720` frames / `24.0s` và `SAR 1:1`, `render_overlays=False` hoạt động đúng).
     - `test_4_mixed_silent_audio_bgm_toggle_and_short_pad_warning`: PASSED (cảnh 2 không audio + ngắn nhẹ `7.6s` được pad frame cuối + khoảng lặng về đúng `720` frames kèm cảnh báo tiếng Việt; kiểm thử cả tắt/bật BGM).
     - `test_5_reject_missing_duplicate_corrupt_too_short_too_long_and_preserve_prior_output`: PASSED (từ chối HTTP 400 clip thiếu cảnh, clip trùng nội dung, clip lỗi decode, clip quá ngắn/dài; giữ nguyên file output cũ khi render lỗi).
     - `test_6_tts_failure_overlong_tts_and_valid_mock_tts`: PASSED (TTS lỗi trả HTTP 502 không đặt `completed`; TTS dài `12s` > `10s` trả HTTP 400 không cắt cụt lời; TTS hợp lệ `6s` với mock offline đạt `300` frames).

2. **Pipeline Regression Suite (100% Offline):**
   - **Command:** `.venv/bin/pytest -v tests/test_pipeline.py`
   - **Exit Code:** `0`
   - **Result:** **`5 passed, 1 warning in 12.51s`** (`0` failed)
   - **Offline Note:** `test_end_to_end_audio_loudness_smoke_and_clip_audio` thay thế lệnh gọi mạng Edge-TTS trực tiếp bằng fixture WAV `10.0s` sinh cục bộ bằng FFmpeg để chứng minh kiểm thử chạy hoàn toàn offline (`0 VNĐ`, không gọi API/mạng).

3. **Full Repository Suite:**
   - **Command:** `.venv/bin/pytest -v`
   - **Exit Code:** `0`
   - **Result:** **`32 passed, 1 warning in 124.34s (0:02:04)`** (`0` failed, `0` skipped)

## 2. Before vs After Probe Measurements (Synthetic 3 × 8.000s @ 30fps, 1080×1920, 44100Hz Stereo)
- **BEFORE (Default `crossfade_sec=0.35`, `anti_duplicate=False`):**
  - `video_frames`: `699` frames | `video_duration_sec`: `23.300s` | `audio_duration_sec`: `23.300s` | `container_dur`: `23.300s` | `fps`: `30.0` | `sar`: `1:1` | `sample_rate`: `44100 Hz`
- **BEFORE (`anti_duplicate=True` với `setpts=0.985*PTS`):**
  - `video_frames`: `689` frames | `video_duration_sec`: `22.9667s` | `audio_duration_sec`: `23.300s` (`0.333s` lệch A/V!) | `sar`: `2205:2204`
- **AFTER (`google_flow_135k` Hard Cut `exact_timeline=True`, `anti_duplicate=False`):**
  - `video_frames`: **`720` frames** | `video_duration_sec`: **`24.000s`** | `audio_duration_sec`: **`24.000s`** | `container_dur`: **`24.000s`** | `fps`: **`30.0`** | `sar`: **`1:1`** | `sample_rate`: **`44100 Hz`** (`2` ch) | `SRT`: `00:00:00,000 --> 00:00:08,000`, `00:00:08,000 --> 00:00:16,000`, `00:00:16,000 --> 00:00:24,000`
- **AFTER (`exact_timeline=True`, `anti_duplicate=True`):**
  - `video_frames`: **`720` frames** | `video_duration_sec`: **`24.000s`** | `audio_duration_sec`: **`24.000s`** | `container_dur`: **`24.000s`** | `fps`: **`30.0`** | `sar`: **`1:1`** | `sample_rate`: **`44100 Hz`** (`2` ch)

## 3. Bridge Isolation & Security Scan
- `git diff e2cb617a9f1a9a9785e82af7598c90467aed9778 -- ai_bridge/ AI_COLLABORATION/scripts/`: **`0` bytes** (không sửa bridge).
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit Code `0`): **`status: "PASS"`**, `79` files, `131` history blobs, `45` ZIP members, `0` bí mật lộ lọt.
