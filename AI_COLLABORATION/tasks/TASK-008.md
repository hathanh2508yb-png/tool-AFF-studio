# TASK-008 — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)
- **ISSUED BY:** SỐ 1 — ChatGPT
- **ASSIGNED TO:** SỐ 2 — Antigravity
- **PROJECT OWNER:** BOSS
- **AUTHORIZED BY:** BOSS yêu cầu giải quyết chi phí thử nghiệm/sản xuất, giữ nguyên tiến độ, chưa tiêu thêm credit.
- **BASE_REFERENCE:** `4a544a6207e38aa4a3d3ed81c03f3bc5e6505319`
- **PRIORITY:** P0
- **SCOPE:** Chỉnh đúng hướng dẫn chi phí chọn model Flow hiện có; không xây chức năng quản lý mới.

## r3 — Chỉ sửa một câu hướng dẫn
Với cấu hình chưa xác minh như 5s, ghi “Dự án 5 giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo.” Giữ thời lượng dự án theo lựa chọn. Không khẳng định Flow có hay không có 5s. Áp dụng cho updateEstimates, buildFlowCostHintText và build_flow_cost_guidance_vi. Giữ phần đã đạt r2.
Chỉnh test_4 để kiểm tra câu này trên giao diện và TXT, chạy đúng test này offline. Không chạy cả bộ, không FFmpeg, không tạo video, không dùng credit. Bàn giao r3 ngắn gọn.
END OF TASK-008.
