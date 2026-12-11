# TASK-006_RESPONSE — ONE-CLICK EXPORT (BỎ DUYỆT THỦ CÔNG BẮT BUỘC)

- **TASK_ID:** `TASK-006`
- **TASK_TITLE:** `ONE-CLICK EXPORT (BỎ DUYỆT THỦ CÔNG BẮT BUỘC)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T23:08:36+07:00`
- **END_TIME:** `2026-12-11T23:22:46+07:00`
- **BASE_COMMIT:** `85c178aa87ab6b8eefe263004533ff732fd45104`
- **IMPLEMENTATION_COMMIT:** `27a41a36e9f30076086282cc3f793fed03a63375`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`
- **COST_IMPACT:** `0 VNĐ`

## 1. Tóm tắt thay đổi thực hiện

1. **Bỏ cổng duyệt thủ công bắt buộc khi xuất video (`app/main.py` `_render_final_impl`):**
   - Khi đủ clip hợp lệ trên đĩa và đúng cấu trúc cảnh, `POST /api/projects/{project_id}/render-final` ghép ngay trong 1 lượt mà không chặn vì `pending`, `replace_needed`, `stale`, `voice_plan_stale`, `continuity_plan_stale`, hay chưa tick 5 ô kiểm tra.
   - Trả cảnh báo đọc-duy-nhất không chặn xuất trong `review_warnings` nếu kịch bản `stale` hoặc cảnh từng đánh dấu `replace_needed`; tuyệt đối không tự tick, không tự đổi sang `approved`, không tự thay clip hay đổi giọng.
   - Gắn cờ trung thực `commercial_quality_verified: False` để phân biệt việc ghép kỹ thuật thành công với chất lượng thương mại do BOSS tự xem/nghe quyết định.
   - Vẫn giữ nguyên mọi kiểm tra kỹ thuật: đủ cảnh đúng thứ tự, lỗi thiếu clip/file hỏng giải mã/TTS quá thời lượng gây cắt tiếng/`_ACTIVE_RENDER_LOCK` (`HTTP 409`), `_staging_<uuid>` cô lập và bảo toàn `final_tiktok_9_16.mp4` cũ khi lỗi.
   - Hỗ trợ `RenderFinalRequest.voice_option` & `bgm_choice` tùy chọn (`None`): dự án Flow mặc định giữ âm gốc (`keep_clip_audio`) và tắt nhạc nền (`none`) khi chưa có lựa chọn rõ; đồng thời lưu/bảo toàn `script.render_audio_prefs` để không ghi đè lựa chọn đã lưu của BOSS khi mở lại hoặc tạo lại plan tương thích.
2. **Đơn giản hóa giao diện Bước 3 & Bước 4 (`static/index.html`, `static/app.js` `?v=2.4`):**
   - Bước 3 ưu tiên nạp/thay clip, xem/nghe trực tiếp và tách ảnh cuối; toàn bộ 5 ô checklist/dropdown đánh giá thủ công được thu gọn vào `<details class="review-optional">` đóng mặc định (vẫn tương thích đầy đủ dữ liệu review cũ).
   - Bước 4 đặt mặc định `<option value="none" selected>Tắt nhạc nền (giữ âm gốc Flow + SFX — khuyến nghị)</option>`, làm nổi bật 1 nút chính `#btnRenderFinal` (**🚀 Xuất Video (1080×1920 — 0đ)**), thu nhỏ nút `#btnRenderDraft` thành tùy chọn riêng, thêm `persistAudioPrefsIfProject()`.
   - Bỏ nhãn tự chứng nhận `FINAL THƯƠNG MẠI ✓`, thay bằng **`ĐÃ XUẤT VIDEO ✓`** và ghi chú nhắc BOSS tự xem/nghe kiểm tra chất lượng trước khi đăng.

## 2. FILES_MODIFIED & FUNCTIONS_MODIFIED

- `app/main.py` (`RenderFinalRequest`, `api_health`, `api_generate_plan`, `_render_final_impl`)
- `static/index.html` (cache version `?v=2.4`, Bước 3 subtitle, Bước 4 `#inpBgmChoice`, `#btnRenderFinal`, `#btnRenderDraft`, `#emptyFinalPreview`, `#btnDownloadFinal`)
- `static/app.js` (`hydrateProjectToUI`, `updatePreviewPlayer`, `renderScenesStep3`, `persistAudioPrefsIfProject`, `runRenderOrDraft`, reset project mới)
- `tests/test_flow_continuity.py` (`test_8_one_click_export_without_mandatory_review_gate_draft_and_single_replace`)
- `tests/test_commercial_acceptance.py` (`test_4_frontend_offline_toggle_render_lock_and_draft_vs_final_via_jsc`, `test_5_one_click_export_pending_replace_stale_and_audio_defaults`, `test_6_technical_failures_still_fail_safely_and_preserve_existing_final`)

## 3. TEST_COMMANDS & TEST_RESULTS

- Real Cốc Cốc `156.0.8078.102` E2E CDP smoke (3×8s fixture, tất cả `pending`, 0 tick, 1 bấm `#btnRenderFinal`): **`exit 0`**, `console_errors: 0`, `js_exceptions: 0`, `dialogs_opened: 0`, `1080×1920`, `30.0fps`, `720 frames`, `24.0s`, badge `ĐÃ XUẤT VIDEO ✓`, 3 cảnh vẫn giữ `pending`, DB thật (`39` dự án & `d439ecb3cc88`) nguyên vẹn.
- Targeted pytest: `.venv/bin/pytest -v tests/test_commercial_acceptance.py tests/test_flow_continuity.py` → **`14 passed, 1 warning in 62.96s (0:01:02)`**.
- Full sequential pytest: `/usr/bin/time -l .venv/bin/pytest -v` → **`58 passed, 1 warning in 251.70s (0:04:11)`**, `0` failed, `0` skipped, exit `0` (`maximum resident set size = 779534336` bytes).
- Live server `http://127.0.0.1:8788/api/health` đã khởi động lại sạch: `ok: True`, `version: "2.2.0"`, `ui_build: "2.4"`, `one_click_export: True`.
- Chi tiết tại `AI_COLLABORATION/test_results/TASK-006_TEST.md`.

## 4. KNOWN_LIMITATIONS & NEXT_ACTION

- **Giới hạn hiện tại (`COMMERCIAL_ACCEPTANCE_PENDING`):** Tool không tự chứng nhận hay kiểm tra nội dung hình ảnh/giọng nói bằng AI; BOSS bấm **Xuất Video** tại `http://127.0.0.1:8788` trên Cốc Cốc để tự xem/nghe và quyết định cảnh nào cần thay clip.
- **NEXT_ACTION:** Chờ `SỐ 1` nghiệm thu `TASK-006` (`27a41a36e9f30076086282cc3f793fed03a63375`); BOSS mở lại dự án có sẵn 3 clip ở `http://127.0.0.1:8788` và bấm thẳng **Xuất Video** ngay.
