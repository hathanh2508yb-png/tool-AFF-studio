# TASK-003 TEST RESULTS (REVISION 2) — UNIFIED VOICE LOCK AT SAVE / COPY / EXPORT

- **TASK_ID:** `TASK-003` (Revision 2)
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `30c8b80a4650fb35923aad53074087f2de93b60b`
- **IMPLEMENTATION_COMMIT:** `bc704d56c180020d75f51721dc44183799112ab4`
- **EXECUTED_AT:** `2026-12-11T13:10:56+07:00`
- **COST:** `0 VNĐ` (100% offline trên MacBook M2; không gọi Google Flow, Gemini mạng hay Edge-TTS mạng)

## 1. Đo đạc BEFORE / AFTER (lỗi P0 stale / mâu thuẫn lock khi Copy & Export)

| Kịch bản kiểm đo | BEFORE (`30c8b80a`) | AFTER (`bc704d56`) |
| --- | --- | --- |
| Đổi `voice_style` `female_north` -> `male_north` sau `generate-plan`, gọi `GET /export-flow-pack` | **`HTTP 200`** và nối đè cả `VN-NORTH-F1` + `VN-NORTH-M1` vào cùng prompt | **`voice_plan_stale: True`**; cả `/export-flow-pack` lẫn `/validated-flow-prompts` trả **`HTTP 400`** từ chối rõ ràng, giữ nguyên scene/ảnh/clip/video cũ |
| `PUT /scenes/{id}` sửa tay bỏ lock / nhân đôi lock / đổi sai `speaker_id` cùng giới (`VN-NORTH-F2`) / thêm `Dialogue` vào `no_speech` | Cho lưu tự do không kiểm tra | **Từ chối `HTTP 400`** tại `api_update_scene`, giữ nguyên prompt đã lưu |
| UI `static/app.js` khi bấm Copy lẻ / Copy All / Export `.txt` | Copy thẳng `textarea` hoặc `state.project.scenes` không qua gate | Chờ `PUT` lưu xong rồi gọi `/validated-flow-prompts` hoặc `/export-flow-pack` trước khi ghi clipboard/tải file; lỗi dừng sạch không ghi clipboard |

## 2. Phạm vi & giới hạn kiểm thử
- Kiểm thử JS giao diện (`test_9`) chạy trực tiếp trên file thật `static/app.js` bằng **macOS JavaScriptCore (`jsc`)** với mock `DOM`, `fetch`, `navigator.clipboard.writeText` và `toast` (không chạy qua trình duyệt Cốc Cốc trực tiếp, không gọi Google Flow).
- Khóa kiểm tra này chỉ xác minh **tính thống nhất của prompt, speaker ID, lời thoại và gate UI/API** — **không thay thế việc người dùng nghe kiểm tra giọng Bắc thực tế** trên clip Google Flow thật.

## 3. Kết quả chạy Pytest sau lần sửa cuối

### A. Voice Consistency Suite (`tests/test_voice_consistency.py`)
Lệnh: `.venv/bin/pytest -v tests/test_voice_consistency.py`  
Exit code: **`0`** — **`9 passed, 1 warning in 25.58s`** (`0` failed, `0` skipped):
- `test_1_default_northern_female_across_2_to_5_scenes_and_categories` — **PASSED**
- `test_2_male_north_asmr_no_speech_and_legacy_preservation` — **PASSED**
- `test_3_long_prices_and_speech_duration_estimate_warnings` — **PASSED**
- `test_4_gemini_mock_enforces_missing_locks_and_fallbacks_on_contradictions` — **PASSED**
- `test_5_api_reload_export_flow_pack_and_timeline_720_regression` — **PASSED**
- `test_6_voice_change_marks_stale_blocks_export_copy_and_preserves_media` (đổi nữ Bắc -> nam Bắc -> `no_speech` -> nam Bắc, chặn 400 khi stale, bảo toàn ảnh/clip/video output cũ) — **PASSED**
- `test_7_manual_scene_edit_gate_legacy_reload_and_voiceover_sync` (reload legacy `male_south`, chặn bỏ lock/trùng lock/sai `VN-NORTH-F2`/thiếu thoại/chèn thoại vào `no_speech`, đồng bộ `voiceover_vi` khi sửa hợp lệ) — **PASSED**
- `test_8_gemini_mock_rejects_same_gender_dialect_foreign_speaker_lock` (mock Gemini đưa `VN-NORTH-F2` cùng giới tính & phương ngữ Bắc -> fallback về đúng 1 lock `VN-NORTH-F1`) — **PASSED**
- `test_9_frontend_app_js_copy_and_export_gate_via_jsc` (chạy thật `static/app.js` qua `jsc`: `PUT` hoàn tất trước `validated-flow-prompts`, lỗi 400 không ghi clipboard giả, `copyAll` dùng prompt đã xác thực, `downloadValidatedFlowPack` báo lỗi tiếng Việt sạch) — **PASSED**

### B. Full Test Suite (`tests/`)
Lệnh: `.venv/bin/pytest -v`  
Exit code: **`0`** — **`44 passed, 1 warning in 186.99s (0:03:06)`** (`0` failed, `0` skipped — phủ toàn bộ `test_ai_bridge.py`, `test_collaboration_protocol.py`, `test_one_key_workflow.py`, `test_pipeline.py`, `test_video_timeline.py`, `test_voice_consistency.py`).

## 4. Kiểm tra bảo mật, phạm vi & dịch vụ local
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `scanned_files: 90`, `scanned_index_blobs: 90`, `scanned_history_blobs: 172`, `scanned_zip_members: 45`, `0` secrets / forbidden files / history findings.
- Diff trên `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/` so với `30c8b80a`: **`0` bytes**.
- Không chứa đường dẫn thư mục cá nhân cục bộ trong `app/`, `static/` hay `tests/test_voice_consistency.py`.
- Server **AFFILI STUDIO** đã khởi động lại sạch trên `127.0.0.1:8788` (`/api/health` -> `HTTP 200`).
