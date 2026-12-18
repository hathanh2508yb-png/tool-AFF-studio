# TASK-029 — RESPONSE REPORT

- **TASK_ID:** `TASK-029`
- **TASK_TITLE:** `Bước 2 hiển thị đúng ảnh cần dùng`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T15:12:06+07:00`
- **END_TIME:** `2026-12-18T15:13:12+07:00`
- **BASE_COMMIT:** `f3e4ec806e6961269a3144d79c89a035338af303`
- **IMPLEMENTATION_COMMIT:** `e9d94b0029f448ad245cb9789dc2d1119531972d`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Thay Đổi Tối Thiểu Trong `static/app.js`

- Thêm hàm thuần `resolveStep2ScenePreview(proj, sc, scenes)` và nối vào `renderScenesStep2()`:
  - **`Frames to Video`:**
    - Cảnh 1: hiện Ảnh SP #1 + nhãn `Khung đầu: Ảnh SP #1 (khớp tư thế & bố cục đầu)`.
    - Cảnh 2–3: chỉ hiển thị ảnh khung cuối đã tách (`/api/projects/{id}/scenes/{prevId}/last-frame`) khi cảnh trước đã có clip (`video_status === "done"`); nếu chưa có clip, hiện hướng dẫn ngắn thay vì hiện nhầm ảnh sản phẩm `/B` hoặc `/A`.
  - **`Ingredients`:**
    - Khi có ≥ 2 ảnh và prompt thực sự tham chiếu `#2` (như son dùng cọ 2 ảnh): hiển thị cả 2 ảnh `#1` và `#2` cạnh nhau đúng thứ tự kèm nhãn `Đính kèm Ảnh SP #1 + #2 (đúng thứ tự)`.
    - Khi chỉ có 1 ảnh hoặc sản phẩm khác không tham chiếu `#2`: chỉ hiện Ảnh SP #1 và nhãn `Đính kèm Ảnh SP #1` (không nhắc `#2`, không ép 2 ảnh cho mọi sản phẩm).
- Không thêm bước duyệt, không đổi prompt, giá, giọng, dự án, clip hay tạo luồng mới.

## 2. Kiểm Thử & Bước Tiếp Theo

- Kiểm tra ngoại tuyến đủ tổ hợp (`1/2 ảnh × 2 chế độ × 3 cảnh + sản phẩm áo thun`) bằng `jsc`: **`ALL_TASK_029_JS_MATRIX_PASSED`**.
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định `TASK-029`. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
