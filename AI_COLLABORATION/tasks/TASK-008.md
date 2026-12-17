# TASK-008 — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)
- **ISSUED BY:** SỐ 1 — ChatGPT
- **ASSIGNED TO:** SỐ 2 — Antigravity
- **PROJECT OWNER:** BOSS
- **AUTHORIZED BY:** BOSS yêu cầu giải quyết chi phí thử nghiệm/sản xuất, giữ nguyên tiến độ, chưa tiêu thêm credit.
- **BASE_REFERENCE:** `4a544a6207e38aa4a3d3ed81c03f3bc5e6505319`
- **PRIORITY:** P0
- **SCOPE:** Chỉnh đúng hướng dẫn chi phí chọn model Flow hiện có; không xây chức năng quản lý mới.

## Lần sửa r2 theo yêu cầu của BOSS
Thay thế danh sách công việc cũ cho lần sửa này. Bản đầu đã kiểm tra ghép, xuất và thay cảnh. Giữ nguyên các phần đó.

1. Rút gọn hướng dẫn chi phí trên giao diện và file TXT. Chọn 5s thì không hướng dẫn đặt 8s. Chỉ dùng giá ví dụ cho cấu hình tương ứng, không lặp giá. Giữ model và dự án đã lưu.
2. Kiểm tra nhẹ bằng dữ liệu giả cho 3×8s, 3×5s và 4 hoặc 5 cảnh trên giao diện và TXT, gồm đổi model và mở lại. Chỉ chạy đúng các test liên quan đến chữ và cấu hình. Không chạy cả file test_flow_cost_guidance.py vì test_3 dựng video. Không chạy toàn bộ pytest, FFmpeg, tạo MP4 hoặc gọi dịch vụ mạng để test. Không cần thử tải máy.
3. Giữ kiểm tra bảo mật và bàn giao r2 ngắn gọn theo quy trình, ghi đúng phạm vi đã thử. Không thay đổi chất lượng video hoặc mã dựng. Không tiêu credit.

END OF TASK-008.
