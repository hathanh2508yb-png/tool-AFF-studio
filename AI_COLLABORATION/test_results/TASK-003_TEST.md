# TASK-003 TEST RESULTS — NORTHERN VIETNAMESE VOICE CONSISTENCY

- **TASK_ID:** `TASK-003`
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `3d4716536f39c754ec8ae43f9fa596429d0edca9`
- **IMPLEMENTATION_COMMIT:** `6aef2524cb25005d50daf8d81cc3d6d9c2b7bcee`
- **EXECUTED_AT:** `2026-12-11T12:55:10+07:00`
- **COST:** `0 VNĐ` (100% offline trên MacBook M2; không gọi Google Flow, không gọi Gemini mạng, không gọi Edge-TTS mạng)

## 1. Phạm vi xác minh (Phân biệt rõ kiểm thử code vs kiểm nghe thực tế)
- **Đã xác minh tự động ở mức cấu trúc / prompt / API / ghép FFmpeg:**
  - Mặc định `female_north` (`VN-NORTH-F1`), bổ sung `male_north` (`VN-NORTH-M1`), giữ nguyên hồ sơ dự án cũ (`female_young`, `male_south`) không đổi ngầm.
  - Khối `VOICE CONSISTENCY LOCK` (hoặc `AUDIO LOCK (STRICT NO-SPEECH)`) được chèn đồng nhất trên cả 2–5 cảnh, giữ nguyên `FIXED LAYOUT LOCK`, tự áp lại hoặc fallback offline khi mock Gemini bỏ sót lock hoặc sinh nội dung mâu thuẫn.
  - Lời thoại tiếng Việt giọng Bắc tự nhiên, giữ nguyên tên sản phẩm/thương hiệu/giá kèm `"đồng"`, có cảnh báo ước tính thời lượng theo số từ (`is_audio_measurement: False`).
  - Xuất video giữ nguyên âm thanh gốc theo mặc định `keep_clip_audio`, chỉ dùng TTS khi BOSS chọn rõ ràng; không hỏng timeline `720` frames / `24.000s` / `SAR 1:1`.
- **Chưa thể tự xác minh bằng code (cần BOSS / người dùng nghe kiểm tra trên clip thật):**
  - Chất lượng phát âm miền Bắc thực tế do Google Flow sinh ra trên từng cảnh video thật (Google Flow chỉ nhận chỉ dẫn prompt, không có bảo đảm 100%).
  - Phương ngữ thực tế của `vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural` trên Edge-TTS khi gọi mạng trực tiếp (chưa phát sinh kiểm nghe người thật trong bài test offline).

## 2. Kết quả chạy Pytest sau lần sửa cuối

### A. Voice Consistency Suite (`tests/test_voice_consistency.py`)
Lệnh: `.venv/bin/pytest -v tests/test_voice_consistency.py`  
Exit code: **`0`** — **`5 passed, 1 warning in 14.14s`** (`0` failed, `0` skipped):
- `test_1_default_northern_female_across_2_to_5_scenes_and_categories` (2–5 cảnh, đủ 7 ngành hàng, giữ tên/giá, không từ lóng Nam/khuyến mãi bịa) — **PASSED**
- `test_2_male_north_asmr_no_speech_and_legacy_preservation` (`male_north`, `asmr_soft`, `no_speech` không chứa `Dialogue (`, reload SQLite dự án cũ `male_south` giữ nguyên) — **PASSED**
- `test_3_long_prices_and_speech_duration_estimate_warnings` (`format_price_spoken_vi` 950đ -> 12tr450k500đ, cảnh báo dài câu trên clip `4s`, `is_audio_measurement=False`) — **PASSED**
- `test_4_gemini_mock_enforces_missing_locks_and_fallbacks_on_contradictions` (5 kịch bản mock Gemini: thiếu lock tự bù, lệch giọng Nam fallback, lệch giọng nam fallback, chèn thoại vào `no_speech` bị xóa sạch, JSON lỗi fallback) — **PASSED**
- `test_5_api_reload_export_flow_pack_and_timeline_720_regression` (`TestClient`: mặc định `female_north`, reload giữ lock, `/export-flow-pack` đầy đủ & không hứa 100%, giữ audio gốc `720` frames/`24.0s`, mock TTS chọn tay giữ `720` frames/`24.0s`) — **PASSED**

### B. Pipeline Suite (`tests/test_pipeline.py`)
Lệnh: `.venv/bin/pytest -v tests/test_pipeline.py`  
Exit code: **`0`** — **`5 passed, 1 warning in 13.05s`** (`0` failed, `0` skipped).

### C. Full Test Suite (`tests/`)
Lệnh: `.venv/bin/pytest -v`  
Exit code: **`0`** — **`40 passed, 1 warning in 171.52s (0:02:51)`** (`0` failed, `0` skipped; gồm `test_ai_bridge.py`, `test_collaboration_protocol.py`, `test_one_key_workflow.py`, `test_pipeline.py`, `test_video_timeline.py`, `test_voice_consistency.py`).

## 3. Kiểm tra bảo mật, phạm vi & dịch vụ local
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `scanned_files: 87`, `scanned_index_blobs: 87`, `scanned_history_blobs: 161`, `scanned_zip_members: 45`, `0` secrets / forbidden files / history findings.
- Diff trên `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/` so với `3d471653`: **`0` bytes**.
- Server **AFFILI STUDIO** khởi động lại sạch trên `127.0.0.1:8788` (`/api/health` -> `HTTP 200`).
