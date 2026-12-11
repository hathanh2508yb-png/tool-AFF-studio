# TASK-002 TEST RESULTS (REVISION 2) — PRESERVE SPEECH TAILS

- **TASK_ID:** `TASK-002` (Revision 2)
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `a020ed7e30b017bf9be4879bb92cb5439479bed7`
- **IMPLEMENTATION_COMMIT:** `d4213bab87ecb579ac84846ea7a7504403a9955f`
- **EXECUTED_AT:** `2026-12-11T12:34:46+07:00`
- **COST:** `0 VNĐ` (100% offline FFmpeg/PCM verification on MacBook M2, zero Google Flow / paid APIs)

## 1. Đo đạc BEFORE / AFTER (lỗi P0 cắt lời thoại cuối clip & TTS)

| Ca biên kiểm đo | BEFORE (`a020ed7e`) | AFTER (`d4213bab`) |
| --- | --- | --- |
| Clip `8.2s` có tín hiệu âm thanh ở `[8.0, 8.2]` (mục tiêu `8.0s`) | Được chấp nhận (`accepted: True`) kèm cảnh báo cắt đuôi | **Từ chối (HTTP 400 / ValueError):** báo `Cảnh 1` dài `8.200s` (hình `8.200s`) vượt `8.000s`, đuôi `+0.200s` còn tín hiệu `-20.6 dB` |
| Video `8.0s` + Audio `8.25s` có tín hiệu ở `[8.0, 8.25]` (mục tiêu `8.0s`) | Được chấp nhận âm thầm (`accepted: True`, `0` cảnh báo) — cắt `0.25s` lời cuối | **Từ chối (HTTP 400 / ValueError):** báo `Cảnh 1` âm thanh `8.250s` (hình `8.000s`) vượt `8.000s`, đuôi `+0.250s` còn tín hiệu `-20.9 dB` |
| TTS `10.03s` có tín hiệu ở `[10.00, 10.03]` (timeline `10.000s`) | Lọt qua dung sai `10.05s` và bị cắt cụt `0.03s` đuôi | **Từ chối (HTTP 400 / ValueError):** báo `10.030s` vượt `10.000s`, đuôi `+0.030s` còn tín hiệu `-21.1 dB` |
| Xuất chuẩn `3x8s` (`google_flow_135k`, giữ âm gốc `[23.75..23.98]`) | `720` frames / `24.000s` | **`720` frames**, **`24.000s`** video, **`24.000s`** audio (`1,058,400` samples), `1080x1920`, `SAR 1:1`, `30.0 fps`, `44100 Hz` stereo; tín hiệu cuối đoạn **`-13.19 dB`** được giữ nguyên |

## 2. Kết quả chạy Pytest sau lần sửa cuối

### A. Timeline & Speech-Tail Suite (`tests/test_video_timeline.py`)
Lệnh: `.venv/bin/pytest -v tests/test_video_timeline.py`  
Exit code: **`0`** — **`9 passed, 1 warning in 74.78s (0:01:14)`** (`0` failed, `0` skipped):
- `test_1_exact_3x8s_hard_cut_720_frames_and_srt` (`720` frames, `24.0s`, `SAR 1:1`, SRT `0-8-16-24`) — **PASSED**
- `test_2_variable_scene_counts_2_to_5_and_durations` — **PASSED**
- `test_3_anti_duplicate_preserves_exact_720_frames_and_overlay_toggle` — **PASSED**
- `test_4_mixed_silent_audio_bgm_toggle_and_short_pad_warning` — **PASSED**
- `test_5_reject_missing_duplicate_corrupt_too_short_too_long_and_preserve_prior_output` — **PASSED**
- `test_6_tts_failure_overlong_tts_and_valid_mock_tts` — **PASSED**
- `test_7_reject_overlong_speech_tail_clips_and_preserve_prior_output` (tín hiệu đuôi `[23.77..23.98] > -25 dB` còn nguyên, từ chối `8.2s` và `8.0s V + 8.25s A`, giữ nguyên output hợp lệ cũ & không `completed`) — **PASSED**
- `test_8_reject_marginal_overlong_tts_and_preserve_near_fit_tts_tail` (từ chối TTS `+0.02s`, `+0.05s`, file TTS lỗi; TTS sát `9.85s` tự hạ `adelay` về `0ms` để bảo toàn đuôi `[9.60..9.83] > -25 dB`) — **PASSED**
- `test_9_shorter_audio_pad_and_proven_silent_tail_padding` (`7.4s` audio trên `8.0s` video chèn khoảng lặng `<= -45 dB`; đuôi `8.15s` đã xác minh lặng được nhận và giữ đuôi `[23.75..23.95] > -25 dB`) — **PASSED**

### B. Pipeline Suite (`tests/test_pipeline.py`)
Lệnh: `.venv/bin/pytest -v tests/test_pipeline.py`  
Exit code: **`0`** — **`5 passed, 1 warning in 12.58s`** (`0` failed, `0` skipped; `test_end_to_end_audio_loudness_smoke_and_clip_audio` dùng WAV `10.0s` offline).

### C. Full Test Suite (`tests/`)
Lệnh: `.venv/bin/pytest -v`  
Exit code: **`0`** — **`35 passed, 1 warning in 157.86s (0:02:37)`** (`0` failed, `0` skipped; bao gồm `test_ai_bridge.py`, `test_collaboration_protocol.py`, `test_one_key_workflow.py`, `test_pipeline.py`, `test_video_timeline.py`).

## 3. Kiểm tra bảo mật, phạm vi & dịch vụ local
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `scanned_files: 83`, `scanned_index_blobs: 83`, `scanned_history_blobs: 144`, `scanned_zip_members: 45`, `0` secrets / forbidden files / history findings.
- Diff trên `ai_bridge/` và `AI_COLLABORATION/scripts/` so với `a020ed7e`: **`0` bytes**.
- Không chứa đường dẫn thư mục cá nhân cục bộ trong `app/` hay `tests/test_video_timeline.py`.
- Server **AFFILI STUDIO** khởi động lại sạch trên `127.0.0.1:8788` (`/api/health` -> `HTTP 200`).
