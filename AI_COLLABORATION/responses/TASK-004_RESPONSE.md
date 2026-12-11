# TASK-004_RESPONSE — FLOW REFERENCE CONTINUITY (ĐỒNG NHẤT TOÀN VIDEO)

- **TASK_ID:** `TASK-004`
- **TASK_TITLE:** `FLOW REFERENCE CONTINUITY (ĐỒNG NHẤT TOÀN VIDEO)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T13:33:33+07:00`
- **END_TIME:** `2026-12-11T13:49:48+07:00`
- **BASE_COMMIT:** `7888bfadaee125da837ceba1d8026e1eaa403a2a`
- **IMPLEMENTATION_COMMIT:** `f493069e051405cfb711edee444088bef4132778`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ`

## 1. ROOT_CAUSE_ANALYSIS

- Trước `TASK-004`, dự án chưa có `continuity_profile` lưu DB nên khi tạo nhiều cảnh, `api_generate_plan` xoay vòng `prod_imgs[idx]` khiến từng cảnh gắn ảnh tham chiếu khác nhau thay vì khóa cùng Ảnh gốc `#1`.
- Hướng dẫn Google Flow trong `export-flow-pack` và `_ref_note` còn chung chung theo `Frames-to-Video`, chưa tách bạch giữa `Ingredients + Voice Reference (@Voice)` (chỉ Omni Flash), `Prompt-only Ingredients`, và `Frames-to-Video` độc lập; chưa có cơ chế chặn `@Voice` trong `no_speech` hoặc trên model không hỗ trợ.
- Chưa có bảng chuyển tiếp trạng thái theo 7 ngành hàng (`START -> ACTION ONCE -> END | FORBIDDEN`) và chưa có checklist duyệt từng clip + đánh dấu `cần thay riêng cảnh` trước khi ghép ở Bước 3.

## 2. IMPLEMENTATION_SUMMARY & BEFORE/AFTER

1. **Hồ sơ đồng nhất & khóa Ảnh gốc `#1` (`app/db.py`, `app/intelligence.py`, `app/main.py`):**
   - Bổ sung cột `projects.continuity_profile_json` và `scenes.clip_review_json` qua `_ensure_column` (an toàn với DB cũ).
   - Chuẩn hóa `normalize_continuity_profile` & `build_continuity_lock_block`: chỉ lấy thông tin BOSS cung cấp/ảnh đã tải, ghi nhận trung thực các mục bỏ trống là chưa xác minh (`unverified_fields`), không tự bịa màu sắc/logo/công dụng/kích thước.
   - `_sync_reference_assets` & `get_primary_anchor_path`: cố định ảnh `#1` (`primary_anchor`) cho **mọi cảnh** (`AFTER_SCENE_IMAGE_URLS = ['product_1_8714a.png', 'product_1_8714a.png', 'product_1_8714a.png']`), hỗ trợ gán vai trò riêng cho ảnh `#2+` (`back_label`, `texture_inside`, `test_result`, `hand_reference`, `background_reference`).
2. **Chế độ Workflow & bảo vệ `@Voice` (`app/intelligence.py`, `app/providers.py`, `app/main.py`):**
   - Định nghĩa `FLOW_WORKFLOW_MODES` (`ingredients_voice_ref`, `prompt_only_ingredients`, `frames_to_video`).
   - Tự động fallback sang `prompt_only_ingredients` và tắt `@Voice` khi chọn `veo3_lite`/`veo3_fast`, khi `voice_ref_status == "unavailable"`, khi `voice_style == "no_speech"`, hoặc khi chọn `frames_to_video` (độc lập, không ghép chung Voice Reference).
   - `audit_voice_lock_conflicts` và `validate_flow_prompt_against_voice` chặn mọi thẻ `@Voice` trái phép hoặc mâu thuẫn; `validate_and_enforce_plan_locks` áp lại `CONTINUITY LOCK` chuẩn nếu Gemini trả thiếu.
3. **Diễn tiến trạng thái 7 ngành & stale protection (`app/intelligence.py`, `app/main.py`):**
   - `SCENE_PROGRESSIONS` phủ toàn bộ 7 key của `CATEGORIES` (`food`, `beauty`, `makeup`, `home`, `tech`, `fashion`, `general`) cho 5 cảnh.
   - Đổi `continuity_profile`, Ảnh gốc `#1`, `pov_setting`, `flow_model`, `category` hoặc `voice_style` khi đã có kịch bản sẽ bật cờ `continuity_plan_stale` (`HTTP 400` khi copy/export) và giữ nguyên toàn bộ scene, clip, ảnh, output hiện có.
4. **Checklist duyệt clip từng cảnh & UI tối giản (`app/main.py`, `static/index.html`, `static/app.js`):**
   - Thêm `PUT /api/projects/{project_id}/scenes/{scene_id}/clip-review` lưu 5 tiêu chí kiểm tra + `decision` (`pending|approved|replace_needed`) + `notes`.
   - Khi nạp thay riêng clip 1 cảnh qua `/upload-video`, chỉ reset `clip_review` của cảnh vừa thay, giữ nguyên toàn bộ clip & trạng thái duyệt của các cảnh khác.
   - Giao diện Bước 1/2/3 bổ sung tối giản trong card sẵn có (không tạo dashboard phụ).

## 3. FILES_MODIFIED

- `app/db.py` (`init_db`, `_row_to_project`, `_row_to_scene`, `create_project`, `update_project`, `replace_project_scenes`, `get_scene`, `update_scene`)
- `app/intelligence.py` (`FLOW_MODELS`, `FLOW_WORKFLOW_MODES`, `REFERENCE_ASSET_ROLES`, `CLIP_REVIEW_CHECKLIST`, `SCENE_PROGRESSIONS`, `normalize_continuity_profile`, `build_continuity_lock_block`, `_build_flow_pov_prompt`, `audit_voice_lock_conflicts`, `validate_flow_prompt_against_voice`, `validate_project_flow_prompts`, `validate_and_enforce_plan_locks`, `generate_offline_plan`)
- `app/providers.py` (`generate_plan_with_gemini`)
- `app/main.py` (`ProjectCreateRequest`, `ProjectUpdateRequest`, `ClipReviewRequest`, `_serialize_project`, `api_health`, `api_create_project`, `api_update_project`, `_sync_project_images_and_continuity`, `api_upload_product`, `api_upload_products`, `api_delete_product_image`, `api_export_flow_pack`, `api_generate_plan`, `api_update_scene`, `api_update_scene_clip_review`, `api_upload_scene_video`)
- `static/index.html` (mục `04 — ĐỒNG NHẤT SẢN PHẨM & WORKFLOW GOOGLE FLOW`, `#continuityGuideBanner`)
- `static/app.js` (`populateSelects`, `renderMultiGallery`, `readContinuityProfileFromUI`, `updateContinuityPreview`, `renderSpeechWarnings`, `hydrateProjectToUI`, `renderScenesStep3`, `ensureProjectSaved`, `init`)
- `tests/test_flow_continuity.py` (5 test offline mới)

## 4. TEST_COMMANDS & TEST_RESULTS

- `.venv/bin/pytest -v tests/test_flow_continuity.py tests/test_voice_consistency.py tests/test_pipeline.py`: **`19 passed, 1 warning in 40.36s`** (gồm kiểm tra Apple `jsc` trên `static/app.js`).
- `/usr/bin/time -l .venv/bin/pytest -v`: **`49 passed, 1 warning in 196.31s (0:03:16)`**, wall time `196.65s`, `maximum resident set size = 751271936` bytes, `peak memory footprint = 600474632` bytes.
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`94` files, `0` secrets, `0` forbidden files).
- File ngoài phạm vi (`app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`): `0` bytes diff.
- Chi tiết tại: `AI_COLLABORATION/test_results/TASK-004_TEST.md`.

## 5. REMAINING_BUGS / KNOWN_LIMITATIONS / NEXT_ACTION

- **KNOWN_LIMITATIONS:** Khả dụng thật của Google Flow `Video > Ingredients > Add > Voices` trên tài khoản của BOSS và độ bám màu thực tế cần BOSS xác nhận trực tiếp khi chạy clip trên Flow; bộ test hiện tại mock Gemini và dùng clip tổng hợp offline để giữ chi phí `0 VNĐ`.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-004` từ commit `f493069e051405cfb711edee444088bef4132778` và báo cáo test `TASK-004_TEST.md`.
