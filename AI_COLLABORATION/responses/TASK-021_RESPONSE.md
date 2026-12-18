# TASK-021 — RESPONSE REPORT

- **TASK_ID:** `TASK-021`
- **TASK_TITLE:** `Hiển thị mã lỗi khi Gemini không trả được kịch bản`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T10:18:59+07:00`
- **END_TIME:** `2026-12-18T10:23:05+07:00`
- **BASE_COMMIT:** `4f4284e5c33a144ddfdac3d691ee2831c3997e77`
- **IMPLEMENTATION_COMMIT:** `9252aad37fffe06f5a3a8d6421b532e5994a9e28`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Thay Đổi Đã Thực Hiện

- `app/providers.py` — `generate_plan_with_gemini()`:
  - Chuyển khóa API từ query parameter `?key=...` sang header `x-goog-api-key`.
  - Bắt riêng `httpx.HTTPStatusError` trước `except Exception`, giữ nguyên mẫu dự phòng và lưu mã số hợp lệ (`100..599`) vào `planner_source` theo dạng `offline_fallback (HTTP <code>)` (không ghi khóa, URL, nội dung phản hồi hay chuỗi ngoại lệ; không retry).
- `static/index.html` & `static/app.js`:
  - Thêm `<div id="plannerStatusBanner" class="compliance-box hidden mb-12"></div>` ngay trên 3 cảnh ở Bước 2 (`#scenesStep2`).
  - Thêm hàm `formatPlannerSourceNotice()` và cập nhật trong `hydrateProjectToUI()` bằng `textContent` (hiển thị cả khi tạo mới lẫn khi mở lại):
    - `offline_fallback (HTTP <code>)` (mã hợp lệ `100..599`) → `Gemini lỗi HTTP <code>. Kịch bản đang dùng mẫu dự phòng.`
    - `offline_fallback (HTTPStatusError)` (bản cũ) → `Gemini gặp lỗi HTTP. Bản cũ chưa lưu mã lỗi.`
    - Phân biệt rõ mẫu offline với kết quả phân tích ảnh từ Gemini; không in nguyên văn `planner_source` lạ.
- `tests/test_gemini_http_error_status.py`: bổ sung 3 test offline trên dữ liệu tạm.

## 2. Kết Quả Kiểm Thử

- `3/3` pytest offline tại `tests/test_gemini_http_error_status.py`: **PASSED** (`0.36s`).
- Kiểm tra cú pháp `static/app.js` và `7/7` trường hợp của `formatPlannerSourceNotice` bằng `jsc`: **PASSED**.
- Không đổi model, prompt, ảnh, kịch bản hay dữ liệu cũ; không gọi API thật, Gemini, Flow hay render; giữ nguyên `TASK-016`.

## 3. Bước Tiếp Theo

- Chờ SỐ 1 kiểm định `TASK-021`. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
