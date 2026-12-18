# TASK-028 — RESPONSE REPORT

- **TASK_ID:** `TASK-028`
- **TASK_TITLE:** `Sửa hướng dẫn nối cảnh bằng Veo 3.1 Lite`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T15:05:08+07:00`
- **END_TIME:** `2026-12-18T15:07:22+07:00`
- **BASE_COMMIT:** `37e34f16582eb5dee9335160444e8bd341bab306`
- **IMPLEMENTATION_COMMIT:** `819534b6645a0e51c86b63fef777160ca4f9565d`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Tiếp Thu Phản Biện & Thay Đổi Tối Thiểu

- **Đồng ý với phản biện ROUND 1 của SỐ 1** dựa trên tài liệu Google Flow Help: `Veo 3.1 Lite` hỗ trợ cả `Frames to Video (4/6/8s)` và `Ingredients (8s)`.
- **File đã sửa (`app/intelligence.py`, `static/app.js`):**
  - Cập nhật nhãn và dòng gợi ý chi phí của `veo3_lite` từ `"chỉ Ingredients ảnh"` sang `"hỗ trợ Frames to Video (4/6/8s) và Ingredients (8s)"` (riêng nhánh thời lượng khác `8s` ghi `"hỗ trợ Frames to Video và Ingredients"` để không rò `"8s"` sang dự án `5s`).
  - Cập nhật hướng dẫn `WORKFLOW_MODES["frames_to_video"]["guide_vi"]`, dòng `FLOW WORKFLOW (Frames to Video)` và nhãn thẻ Bước 2 (`refBadge` trong `static/app.js`):
    - **Với `Frames to Video`:** Cảnh 1 hiện `Khung đầu: Ảnh SP #1`, Cảnh 2 hiện `Khung đầu: Tách khung cuối tốt từ Cảnh 1`, Cảnh 3 hiện `Khung đầu: Tách khung cuối tốt từ Cảnh 2` (không ghi đính kèm ảnh sản phẩm thay cho khung đầu; nhắc kiểm tra model và credit trên Flow trước khi tạo).
    - **Với `Ingredients`:** giữ nguyên hoàn toàn `Đính kèm Ảnh SP #1` / `Đính kèm Ảnh SP #2 (nếu có)`.
  - Không đổi model mặc định, giá, prompt, giọng hay xây luồng mới.

## 2. Câu Hiển Thị Thực Tế (`9:16`, `8s`, `Veo 3.1 Lite`)

- **Nhãn model:** `Veo 3.1 Lite (Google Flow — chi phí thấp hơn theo quan sát; hỗ trợ Frames to Video & Ingredients, chưa kiểm chứng giọng/hình)`
- **Gợi ý chi phí (`3×8s, 9:16`):** `Gợi ý Flow (3×8s, 9:16): đặt 720p, 8s, x1. Veo 3.1 Lite tham khảo 10 cr/cảnh (~30 cr/3 cảnh, thấp hơn Omni theo quan sát 17/12/2026, chưa kiểm chứng giọng/hình); hỗ trợ Frames to Video (4/6/8s) và Ingredients (8s). Hạn mức ngày không cộng dồn, giá có thể thay đổi — đọc số credit trên Flow trước khi tạo.`
- **Hướng dẫn `Frames to Video`:** `Chế độ Frames to Video độc lập (KHÔNG dùng @Voice): Cảnh 1 dùng Ảnh gốc #1 làm khung đầu (Start Frame); Cảnh 2 dùng khung cuối tốt tách từ Cảnh 1 làm khung đầu; Cảnh 3 dùng khung cuối tốt tách từ Cảnh 2 làm khung đầu (không đính kèm ảnh sản phẩm thay cho khung đầu). Kiểm tra model và số credit hiển thị trên Flow trước khi tạo.`

## 3. Giới Hạn Khi Chuyển Chế Độ Giữa Các Cảnh

- `workflow_mode` hiện lưu ở cấp **dự án** (không theo từng cảnh), nên khi đổi chế độ giữa `Ingredients` và `Frames to Video` sẽ đánh dấu `continuity_plan_stale` và yêu cầu bấm tạo lại kịch bản cho toàn dự án. Nếu muốn chạy Cảnh 1 bằng `Ingredients` rồi nối Cảnh 2–3 bằng khung cuối sạch trên Flow, BOSS chỉ cần giữ nguyên kịch bản `Frames to Video` (hoặc tách khung cuối Cảnh 1 bằng nút có sẵn ở Bước 3).

## 4. Kiểm Thử & Bước Tiếp Theo

- `3/3` pytest tại `tests/test_flow_cost_guidance.py` đạt (`0.67s`) + `static/app.js` đạt `JSC_OK`. Local server `http://127.0.0.1:8788` đã khởi động lại theo mã mới.
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định `TASK-028`. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
