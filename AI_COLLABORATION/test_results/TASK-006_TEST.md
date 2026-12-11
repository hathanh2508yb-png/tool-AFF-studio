# TASK-006_TEST — ONE-CLICK EXPORT (BỎ DUYỆT THỦ CÔNG BẮT BUỘC)

- **TASK_ID:** `TASK-006`
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `85c178aa87ab6b8eefe263004533ff732fd45104`
- **IMPLEMENTATION_COMMIT:** `27a41a36e9f30076086282cc3f793fed03a63375`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING` (chờ BOSS mở http://127.0.0.1:8788 trên Cốc Cốc xuất và tự xem/nghe đánh giá chất lượng clip Flow thật)
- **ADDITIONAL_COST_VND:** `0`

## 1. Kiểm thử E2E trên trình duyệt thật Cốc Cốc `156.0.8078.102` (Fixture Offline)

- Mở live server local `http://127.0.0.1:8788/` (đã khởi động lại và xác minh `/api/health`: `ok=true`, `version="2.2.0"`, `ui_build="2.4"`, `one_click_export=true`; HTML nạp `app.js?v=2.4`).
- Tạo dự án fixture `3×8s` (`google_flow_135k`, `#chkPlanOfflineOnly` mặc định bật), sang Bước 3 kiểm tra 3 khung `.review-optional` (`<details>`) đều ở trạng thái thu gọn mặc định (`count: 3, anyOpen: false`).
- Nạp 3 clip MP4 `8.0s` qua DOM `.inp-up-vid`, giữ nguyên cả 3 cảnh ở trạng thái `pending` và `0` ô checklist được tick.
- Sang Bước 4 kiểm tra mặc định `inpVoiceChoice = "keep_clip_audio"` và `inpBgmChoice = "none"`.
- Bấm `#btnRenderFinal` **đúng 1 lần** (không hộp thoại xác nhận, không ghép nháp trước, không duyệt thủ công):
  - Xuất MP4 thành công, trình phát nạp `final_tiktok_9_16.mp4`, badge hiển thị **`ĐÃ XUẤT VIDEO ✓`** (không gắn nhãn `FINAL THƯƠNG MẠI ✓`).
  - Tải file từ `#btnDownloadFinal` và kiểm tra bằng `inspect_media_exact` / `inspect_audio_pcm`: `width=1080`, `height=1920`, `fps=30.0`, `video_frames=720`, `video_duration_sec=24.0`, `has_audio=True`, âm thanh giải mã được (`decodable=True`, `sample_frames > 0`, `last_audible_sample > 0`).
  - Kiểm tra lại API dự án sau khi xuất: toàn bộ 3 cảnh vẫn giữ nguyên `clip_review.decision = "pending"` (không tự ý đánh dấu `approved`).
  - CDP báo cáo: `console_errors: 0`, `js_exceptions: 0`, `dialogs_opened: 0`, exit code `0`.
  - Dự án thử nghiệm đã dọn sạch; tổng số dự án DB (`39`) và dự án thật `d439ecb3cc88` nguyên vẹn 100%.
- **Phạm vi chưa kiểm chứng (trung thực):** Chưa chạy Google Flow thật, chưa tự đánh giá chất lượng hình/giọng thương mại thay BOSS.

## 2. Targeted Tests & Full Suite tuần tự (`time -l`)

- **Targeted run:**
  ```bash
  .venv/bin/pytest -v tests/test_commercial_acceptance.py tests/test_flow_continuity.py
  ```
  - Kết quả: **`14 passed, 1 warning in 62.96s (0:01:02)`**, exit code `0`.

- **Cập nhật semantics test cũ (theo chỉ đạo BOSS tại TASK-006):**
  - `tests/test_flow_continuity.py::test_8_one_click_export_without_mandatory_review_gate_draft_and_single_replace` (đổi tên từ `test_8_commercial_final_review_gate_draft_preview_and_single_replace_recovery`): vẫn giữ kiểm tra `PUT /clip-review` chặn `approved` giả khi thiếu clip hoặc thiếu 5 tick (`HTTP 400`), nhưng `POST /render-final` không còn chặn bởi `replace_needed` / `pending` / `stale` — xuất `HTTP 200` kèm `review_warnings` không chặn xuất, `commercial_quality_verified=False`, giữ nguyên `replace_needed` / `pending` (không tự `approved`), draft tách riêng file, và thay 1 cảnh giữ nguyên clip các cảnh khác.
  - `tests/test_commercial_acceptance.py::test_4_frontend_offline_toggle_render_lock_and_draft_vs_final_via_jsc`: cập nhật kiểm tra badge xuất là `ĐÃ XUẤT VIDEO ✓` (bỏ `FINAL THƯƠNG MẠI ✓`), đồng thời xác minh `<details class="review-optional">` mặc định thu gọn và mặc định/bảo toàn `render_audio_prefs`.
  - Bổ sung mới `test_5_one_click_export_pending_replace_stale_and_audio_defaults` và `test_6_technical_failures_still_fail_safely_and_preserve_existing_final` trong `tests/test_commercial_acceptance.py`.

- **Full sequential run:**
  ```bash
  /usr/bin/time -l .venv/bin/pytest -v
  ```
  - **Exit code:** `0`
  - **Tổng hợp:** **`58 passed, 1 warning in 251.70s (0:04:11)`** (`0` failed, `0` skipped).
  - Phân bố theo từng file:
    - `tests/test_ai_bridge.py`: `6 passed`
    - `tests/test_collaboration_protocol.py`: `5 passed`
    - `tests/test_commercial_acceptance.py`: `6 passed` (`test_1`..`test_6`, gồm Apple `jsc`)
    - `tests/test_flow_continuity.py`: `8 passed`
    - `tests/test_one_key_workflow.py`: `10 passed`
    - `tests/test_pipeline.py`: `5 passed`
    - `tests/test_video_timeline.py`: `9 passed`
    - `tests/test_voice_consistency.py`: `9 passed` (gồm Apple `jsc`)
  - Tài nguyên tiến trình (`time -l`, chỉ tính tiến trình pytest, không phải tổng RAM toàn máy):
    - `real`: `252.01`s (`876.99`s user, `85.87`s sys)
    - `maximum resident set size`: `779534336` bytes
    - `peak memory footprint`: `602358768` bytes

## 3. Phạm vi diff & quét bảo mật

- Khác biệt trên `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`: `0` bytes.
- Đường dẫn cá nhân trong code/test sửa đổi & báo cáo: `0` hits.
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`scanned_files: 105`, `scanned_index_blobs: 105`, `scanned_history_blobs: 225`, `scanned_zip_members: 45`, `forbidden_files: []`, `secret_hits: []`, `history_findings: []`, `unverified_files: []`).
- `.venv/bin/python -m ai_bridge.one_key status`: `validation_errors: []`.
