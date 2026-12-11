# TASK-004_TEST_r2 — BẢO TOÀN MEDIA KHI TẠO LẠI PLAN & CỔNG DUYỆT FINAL

- **TASK_ID:** `TASK-004` (Revision 2)
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `33b9c90aa5ad6eaeab7f6bc9b4e0955a381b321a`
- **IMPLEMENTATION_COMMIT:** `a958f9636f80ed186c63df56241dc0d8af2faee0`
- **ADDITIONAL_COST_VND:** `0`

## 1. Phân biệt kiểm thử Offline Code vs Nghiệm thu Google Flow thật

- **Kiểm thử tự động offline (đã chạy thật bằng pytest & FFmpeg local):** Dùng `TestClient` FastAPI, SQLite tạm, ảnh PNG tổng hợp, clip MP4 320×568 tổng hợp qua FFmpeg và mock Gemini/httpx (`0 VNĐ`, không gọi mạng).
- **Nghiệm thu Google Flow thật (CHƯA thực hiện trong bước code):** Độ bám giọng `@Voice`, khả dụng nút `Video > Ingredients > Add > Voices` trên tài khoản Google Flow của BOSS và chất lượng hình ảnh/âm thanh clip do Flow sinh ra chưa được gọi hay kiểm nghe trực tiếp.

## 2. Kết quả Full Test Suite tuần tự & đo tài nguyên tiến trình (`time -l`)

Lệnh thực thi:
```bash
/usr/bin/time -l .venv/bin/pytest -v
```

- **Exit code:** `0`
- **Tổng hợp:** **`52 passed, 1 warning in 218.86s (0:03:38)`** (`0` failed, `0` skipped).
- Phân bố theo từng file kiểm thử:
  - `tests/test_ai_bridge.py`: `6 passed`
  - `tests/test_collaboration_protocol.py`: `5 passed`
  - `tests/test_flow_continuity.py`: `8 passed` (`test_1`..`test_8`, bao gồm đầy đủ 6 kịch bản `3a`–`3f` của Revision 2)
  - `tests/test_one_key_workflow.py`: `10 passed`
  - `tests/test_pipeline.py`: `5 passed`
  - `tests/test_video_timeline.py`: `9 passed` (`720` frames / `24.000s`, `1080×1920`, `30fps`, âm gốc, SRT)
  - `tests/test_voice_consistency.py`: `9 passed` (gồm `test_9_frontend_app_js_copy_and_export_gate_via_jsc` kiểm tra `static/app.js` bằng Apple `jsc`)
- Số liệu tiến trình từ `/usr/bin/time -l` (chỉ tính tiến trình pytest, **không phải** tổng RAM toàn máy):
  - `real`: `219.11`s (`692.45`s user, `73.98`s sys)
  - `maximum resident set size`: `787054592` bytes (~750.6 MiB)
  - `peak memory footprint`: `602178568` bytes (~574.3 MiB)

## 3. Chi tiết các ca mới & cập nhật fixture có giải thích

- **Các ca mới trong `tests/test_flow_continuity.py`:**
  - `test_6_regenerate_compatible_preserves_clips_hashes_final_and_respects_offline_only` (`3a`, `3c`): Tạo plan 3×8s, nạp 3 clip, duyệt đạt cả 3, xuất final (`720` frames, `24.0s`, `1080×1920`, `30fps`, `subtitles.srt`), giả lập lỗi `RuntimeError` giữa chừng (trả `HTTP 500`, dữ liệu nguyên vẹn), đổi `continuity_profile`/`voice_style`, tạo lại plan với `offline_only=True` (xác nhận không gọi HTTP Gemini kể cả khi có API key) → giữ nguyên ID cảnh, đường dẫn clip, mã SHA-256 clip, bytes video final cũ; reset review thành `pending` + `stale=True`.
  - `test_7_structural_change_blocks_with_409_and_clones_backup_safely` (`3b`): Đổi `scene_count` (`3 → 4`) khi đã có clip → trả `HTTP 409`, giữ nguyên toàn bộ DB/clip; xác nhận với `allow_structural_reset=True, preserve_backup_project=True` → nhân bản dự án backup giữ nguyên 3 cảnh & SHA-256 clip cũ trước khi cập nhật cấu trúc mới.
  - `test_8_commercial_final_review_gate_draft_preview_and_single_replace_recovery` (`3d`, `3e`): Chặn `approved` (`400`) khi chưa có clip hoặc thiếu bất kỳ checkbox nào trong 5 tiêu chí; chặn `render-final` thương mại (`400`) trước khi gọi FFmpeg khi có cảnh `replace_needed`/`pending`/`stale`; cho phép xuất nháp `is_draft=True` ra `draft_preview_9_16.mp4` mà không ghi đè `final_tiktok_9_16.mp4` hoặc đánh dấu `completed`; thay riêng clip Cảnh 2 giữ nguyên Cảnh 1/3 `approved`, chỉ duyệt lại Cảnh 2 là xuất được final chuẩn `720` frames / `24.0s`.
- **Cập nhật fixture trong `tests/test_video_timeline.py` và `tests/test_voice_consistency.py`:**
  - Vì cổng duyệt thương mại mới yêu cầu mọi cảnh Flow phải được duyệt đủ 5 tiêu chí trước `render-final`, bổ sung helper `_approve_scene_clip` sau khi tải clip trong `_create_flow_project_with_clips`, `test_5`, `test_7` (`tests/test_video_timeline.py`) và `test_5`, `test_6` (`tests/test_voice_consistency.py`) để các ca kiểm thử FFmpeg/timeline vẫn đi tới đúng bước kiểm tra lỗi thời lượng/âm thanh phía sau. Không bỏ qua hay giảm bất kỳ assertion nào.

## 4. Phạm vi, bảo mật & server live

- Khác biệt trên `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`: `0` bytes.
- Đường dẫn cá nhân trong diff mã nguồn & tài liệu bàn giao: `0` hits.
- Server local `http://127.0.0.1:8788/api/health`: `HTTP 200`.
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`scanned_files: 97`, `scanned_index_blobs: 97`, `scanned_history_blobs: 200`, `forbidden_files: []`, `secret_hits: []`, `history_findings: []`, `unverified_files: []`).
