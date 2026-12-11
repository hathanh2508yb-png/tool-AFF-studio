# TASK-004_RESPONSE_r2 — BẢO TOÀN MEDIA & CỔNG DUYỆT FINAL (CHANGES_REQUESTED FIXED)

- **TASK_ID:** `TASK-004` (Revision 2)
- **TASK_TITLE:** `FLOW REFERENCE CONTINUITY — PRESERVE CLIPS ON REGENERATE & COMMERCIAL FINAL REVIEW GATE`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T13:59:37+07:00`
- **END_TIME:** `2026-12-11T14:10:43+07:00`
- **BASE_COMMIT:** `33b9c90aa5ad6eaeab7f6bc9b4e0955a381b321a`
- **IMPLEMENTATION_COMMIT:** `a958f9636f80ed186c63df56241dc0d8af2faee0`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ`

## 1. ROOT_CAUSE_ANALYSIS (2 BLOCKER P0 ĐÃ XỬ LÝ)

1. **Blocker 1 (Mất liên kết clip khi tạo lại plan):** `api_generate_plan` trước đó dựng `scene_rows` trắng từ `plan` và `replace_project_scenes` xóa sạch hàng `scenes` cũ rồi `INSERT` mới với `video_path = ""`, làm mất toàn bộ clip/review đã gán khi tạo lại kịch bản sau cảnh báo `stale`, đồng thời thiếu chốt chặn khi đổi cấu trúc (`scene_count`, `clip_duration_sec`, ngành hàng) và thiếu giao dịch DB atomic.
2. **Blocker 2 (Thiếu cổng duyệt final đạt chuẩn):** `_normalize_clip_review` / `api_update_scene_clip_review` cho phép lưu `decision="approved"` khi thiếu clip hoặc thiếu 5 tick checklist, và `api_render_final` không kiểm tra trạng thái `replace_needed`/`pending`/`stale` trước khi ghép FFmpeg.

## 2. IMPLEMENTATION_SUMMARY & BEFORE/AFTER

1. **Giao dịch DB atomic & nhân bản bảo toàn (`app/db.py`, `app/main.py`):**
   - Thêm `save_generated_plan_atomic` trong `app/db.py` gộp ghi `scenes` và `projects` trong 1 SQLite transaction (rollback sạch nếu có lỗi).
   - Thêm `POST /api/projects/{project_id}/clone` (`_clone_project_with_media`) nhân bản toàn bộ dự án kèm thư mục media, file clip, ảnh và trạng thái duyệt.
   - `POST /api/projects/{project_id}/generate-plan` nhận `GeneratePlanRequest` (`offline_only`, `allow_structural_reset`, `preserve_backup_project`):
     - Nếu dự án đã có clip hợp lệ và thay đổi cấu trúc (`scene_count`, `clip_duration_sec` ở luồng Flow, hoặc `effective_category`) mà chưa xác nhận `allow_structural_reset`: chặn sớm bằng `HTTP 409` **trước khi** chạm DB hay gọi Gemini. Nếu xác nhận kèm `preserve_backup_project=True`, tự động nhân bản dự án cũ trước khi tạo cấu trúc mới.
     - Nếu cấu trúc tương thích: giữ nguyên ID từng cảnh, `video_path`, `video_status`, ảnh cảnh riêng, và bytes video final cũ; chỉ đánh dấu lại `clip_review` thành `pending` + `stale=True` khi hồ sơ/prompt thay đổi để yêu cầu kiểm tra lại. Hỗ trợ `offline_only=True` bỏ qua hoàn toàn HTTP Gemini kể cả khi đã cấu hình API key. Bọc `try/except` trả `HTTP 500` an toàn nếu planner lỗi giữa chừng.
2. **Cổng duyệt clip từng cảnh & phân tách Bản nháp / Final (`app/main.py`):**
   - Bổ sung `_file_sha256`, `_scene_review_context_hash`, và `_evaluate_scene_clip_review`: gắn dấu vân tay file clip và ngữ cảnh cấu hình/prompt vào từng bản duyệt; khi đổi cấu hình/giọng dự án (`PUT /api/projects/{id}`) hoặc sửa `prompt_flow` riêng 1 cảnh (`PUT /scenes/{id}`), tự động hạ các bản duyệt bị ảnh hưởng về `pending` + `stale=True` mà vẫn giữ nguyên clip trên đĩa.
   - `PUT /api/projects/{project_id}/scenes/{scene_id}/clip-review`: từ chối `approved` (`HTTP 400`) nếu chưa có file clip thật trên đĩa, thiếu bất kỳ tiêu chí nào trong 5 checklist bắt buộc (không tự tick), hoặc kịch bản đang `stale`.
   - `POST /api/projects/{project_id}/render-final`: với `is_draft=False` (mặc định xuất thương mại), kiểm tra `stale` và `_evaluate_scene_clip_review` cho toàn bộ cảnh **trước khi** gọi FFmpeg/TTS, chặn `HTTP 400` nêu rõ từng cảnh & lý do và giữ nguyên file final/trạng thái cũ. Với `is_draft=True`, ghép ra `outputs/draft_preview_9_16.mp4` để xem thử mà không ghi đè `final_tiktok_9_16.mp4` và không đánh dấu `completed`.
3. **UI tối giản (`static/index.html`, `static/app.js`):**
   - Khi `/generate-plan` trả `HTTP 409`, hỏi xác nhận `confirm(...)` cho phép hệ thống tự sao lưu dự án cũ giữ clip rồi mới tạo cấu trúc mới.
   - Hiển thị trạng thái `stale` trên từng thẻ cảnh ở Bước 3, thông báo lỗi rõ khi chưa đủ 5 tiêu chí duyệt, và thêm nút `👁 Ghép Bản Nháp Xem Thử (không ghi đè Final)` ở Bước 4.

## 3. FILES_MODIFIED

- `app/db.py` (`_build_project_update_clauses`, `_insert_scene_rows`, `update_project`, `replace_project_scenes`, `save_generated_plan_atomic`)
- `app/main.py` (`GeneratePlanRequest`, `RenderFinalRequest`, `_file_sha256`, `_scene_review_context_hash`, `_evaluate_scene_clip_review`, `_mark_project_scene_reviews_stale`, `_serialize_project`, `api_update_project`, `_clone_project_with_media`, `api_clone_project`, `api_generate_plan`, `api_update_scene`, `api_update_scene_clip_review`, `api_render_final`)
- `static/index.html` (`#btnRenderDraft`)
- `static/app.js` (`api`, `renderScenesStep3`, `btnGeneratePlan.onclick`, `runRenderOrDraft`)
- `tests/test_flow_continuity.py` (`test_6`, `test_7`, `test_8`)
- `tests/test_video_timeline.py` (`_approve_scene_clip` fixture helper + 4 inline clip-approval calls sau khi thay clip trong `test_5` và `test_7`, không giảm coverage)
- `tests/test_voice_consistency.py` (gọi `clip-review` approved sau upload clip trong `test_5` và `test_6` để đi tới phần kiểm thử render)

## 4. TEST_COMMANDS & TEST_RESULTS

- `.venv/bin/pytest -v tests/test_flow_continuity.py`: **`8 passed, 1 warning in 25.91s`**
- `/usr/bin/time -l .venv/bin/pytest -v`: **`52 passed, 1 warning in 218.86s (0:03:38)`**, exit code `0`, `0` failed, `0` skipped (`real 219.11s`, `maximum resident set size = 787054592` bytes, `peak memory footprint = 602178568` bytes — chỉ là mức đỉnh của tiến trình pytest).
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`97` files, `0` bí mật, `0` file cấm).
- Không sửa `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/` (`0` bytes diff).
- Chi tiết tại: `AI_COLLABORATION/test_results/TASK-004_TEST_r2.md`.

## 5. KNOWN_LIMITATIONS & NEXT_ACTION

- **KNOWN_LIMITATIONS:** Toàn bộ kiểm thử chạy offline với clip MP4 tổng hợp/mock; chưa gọi Google Flow thật hay tự đánh giá độ bám giọng `@Voice` thực tế (không tự bịa).
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-004` Revision 2 từ commit `a958f9636f80ed186c63df56241dc0d8af2faee0` và `TASK-004_TEST_r2.md`.
