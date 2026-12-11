# TASK-005_RESPONSE — COMMERCIAL WORKFLOW ACCEPTANCE

- **TASK_ID:** `TASK-005`
- **TASK_TITLE:** `COMMERCIAL WORKFLOW ACCEPTANCE (NGHIỆM THU LUỒNG BÁN HÀNG THỰC TẾ)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T14:26:20+07:00`
- **END_TIME:** `2026-12-11T21:24:20+07:00`
- **BASE_COMMIT:** `f193e4bcb61a7b912b3325ccf8789d8273209bc5`
- **IMPLEMENTATION_COMMIT:** `0ddf36bdb4c940ab4f98858e4fb62eb1f931921b`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`
- **COST_IMPACT:** `0 VNĐ`

## 1. Lỗi thực tế phát hiện trong Smoke Test Cốc Cốc 156 & đã sửa tận gốc

1. **`ReferenceError: loadProject is not defined` khi mở bản sao backup (`static/app.js`):** Trong smoke test Cốc Cốc `156.0.8078.102`, bấm nút `↗ Mở bản sao giữ clip cũ` (`#btnOpenBackupProj`) văng lỗi JS vì chưa có hàm `loadProject`. Đã sửa gọi `api('/api/projects/' + bkId)` → `hydrateProjectToUI(bkProj)` → đồng bộ `#projectSelector`.
2. **Hàm `updatePreviewPlayer` nằm lồng trong `hydrateProjectToUI` (`static/app.js`):** Khi Cốc Cốc load đầu trang gặp khác biệt scope trên V8/Blink. Đã đưa `updatePreviewPlayer` ra top-level scope, đồng thời bổ sung nhãn/nút tải tách bạch `BẢN NHÁP` vs `FINAL THƯƠNG MẠI ✓`.
3. **Nguy cơ bấm đúp nháp/final hoặc ghi đè staging (`app/main.py`, `static/app.js`):** Thêm khóa render theo `project_id` (`_ACTIVE_RENDER_LOCK` trả `HTTP 409`), khóa cả `#btnRenderFinal` và `#btnRenderDraft` khi đang chạy (`state.isRendering`), và dùng thư mục tạm riêng từng lượt `_staging_<uuid>` tự dọn trong `finally:`.
4. **Công tắc Offline thật trên UI & cô lập `DB_PATH` (`static/index.html`, `static/app.js`, `app/db.py`):** Thêm checkbox `#chkPlanOfflineOnly` (mặc định bật) truyền `offline_only` vào `/generate-plan` (không gọi Gemini mạng kể cả khi có API key), lưu `last_backup_project_id`/`last_backup_project_name` bền vững trong `script`, và sửa late-binding `db_path` trong `app/db.py` để test không bao giờ ghi nhầm vào DB thật của BOSS.

## 2. Checklist thao tác ngắn cho BOSS (Nghiệm thu 1 video thật trên Cốc Cốc)

1. Mở **Cốc Cốc** vào `http://127.0.0.1:8788`, bấm **+ Tạo mới** (không sửa dự án cũ).
2. Tải **Ảnh gốc #1** (bao bì rõ chữ) + **Ảnh #2** (chất bên trong nếu có), chọn ngành hàng, cấu hình `3 cảnh | 8s | 9:16 | Omni Flash`, giọng `Nữ miền Bắc (Tự nhiên)`, giữ tích `Tạo Offline 0đ`, bấm **Tạo Kịch Bản**.
3. Mở **Google Flow** (`labs.google/fx/tools/flow`), kiểm tra mục `Video > Ingredients > Add > Voices`:
   - **Nếu tài khoản có Voices:** tạo/chọn 1 giọng mẫu, lưu tên khớp `@GiongChinhReview`, giữ Ảnh gốc `#1` ở mọi cảnh và dán lần lượt 3 prompt.
   - **Nếu tài khoản chưa có Voices:** đổi mục `Trạng thái Voices` ở Bước 1 sang `Không khả dụng → Dùng Prompt-Only`, bấm tạo lại kịch bản offline (0đ) rồi chạy 3 prompt kèm Ảnh gốc `#1`.
4. Sang **Bước 3**, nạp 3 clip MP4 vừa tải về vào đúng Cảnh 1, 2, 3.
5. Sang **Bước 4**, đặt nhạc nền **Tắt nhạc nền**, giữ giọng gốc clip, bấm **Ghép Bản Nháp Xem Thử** để nghe/xem liền mạch toàn bộ clip (không tốn credit, không ghi đè Final).
6. Quay lại **Bước 3**: cảnh nào sai giọng Bắc/màu bao bì/lặp động tác thì đánh dấu **Cần thay clip**, chỉ tạo và nạp lại riêng cảnh đó. Khi đạt, tick đủ **5 ô kiểm tra** và chọn **Đạt ✓** cho cả 3 cảnh.
7. Sang **Bước 4**, bấm **Xuất Video TikTok 9:16**, kiểm tra nhãn **FINAL THƯƠNG MẠI ✓** và tải file MP4 về kiểm tra lần cuối.

## 3. FILES_MODIFIED & VERIFICATION

- `app/db.py` (`_resolve_db_path`, late-binding `db_path: Path | None = None` cho toàn bộ hàm DB)
- `app/main.py` (`_ACTIVE_RENDER_LOCK`, `_ACTIVE_RENDER_PROJECTS`, `_staging_<uuid>`, `last_backup_project_id`/`last_backup_project_name`)
- `static/index.html` (`#chkPlanOfflineOnly`, `#backupProjectBanner`, `#previewModeBadge`, `#btnPreviewFinal`, `#btnPreviewDraft`, `#btnDownloadDraft`)
- `static/app.js` (`updatePreviewPlayer`, `#btnOpenBackupProj`, `state.isRendering`, gửi `offline_only`)
- `tests/test_commercial_acceptance.py` (`test_1`..`test_4` mới)
- **Kiểm thử:**
  - Real Cốc Cốc `156.0.8078.102` E2E smoke test (fixture offline): **`exit 0`**, `console_errors: 0`, `js_exceptions: 0`, `1080×1920`, `30.0fps`, `720 frames`, `24.0s`, dự án thật `d439ecb3cc88` nguyên vẹn.
  - Full pytest suite (`/usr/bin/time -l .venv/bin/pytest -v`): **`56 passed, 1 warning in 211.46s (0:03:31)`**, exit code `0`, `0` failed, `0` skipped (`maximum resident set size = 748224512` bytes).
  - `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`101` files, `0` secrets).
- Chi tiết tại: `AI_COLLABORATION/test_results/TASK-005_TEST.md`.

## 4. Điều kiện còn thiếu & Bước tiếp theo

- **Điều kiện còn thiếu (`COMMERCIAL_ACCEPTANCE_PENDING`):** BOSS chạy 3 clip Google Flow thật trên tài khoản của mình theo checklist mục 2 và phản hồi kết quả xem/nghe thực tế (có/không có `Voices`, độ khớp giọng Bắc & sản phẩm).
- **NEXT_ACTION:** Chờ `SỐ 1` nghiệm thu phần kỹ thuật `TASK-005` (`0ddf36bdb4c940ab4f98858e4fb62eb1f931921b`) và chuyển giao BOSS nghiệm thu clip thật.
