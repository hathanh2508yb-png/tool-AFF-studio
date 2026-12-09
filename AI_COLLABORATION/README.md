# AI Collaboration Workspace (`AI_COLLABORATION/`)

Khu vực điều phối và lưu trữ hồ sơ bàn giao chính thức giữa **Browse (ChatGPT — Chief Architect / QA)** và **Antigravity (Lead Engineer / Task Executor)** dưới quyền quyết định của **Founder**.

## Cấu trúc thư mục
- `README.md`: Quy ước thư mục, quy trình bàn giao và hướng dẫn chạy kiểm tra local.
- `PROJECT_RULES.md`: Các quy tắc bất biến của dự án (Local First, Zero Extra Cost, Security, Git Delivery).
- `CURRENT_STATUS.json`: Trạng thái hiện tại của nhiệm vụ mới nhất (`active_task`, `status`, `branch`, `commits`).
- `ROADMAP.md`: Lộ trình phát triển sản phẩm theo từng TASK ID.
- `BUG_TRACKER.md`: Danh sách lỗi / hạn chế đã ghi nhận (không tự ý sửa ngoài phạm vi TASK đang giao).
- `tasks/`: Đề bài chính thức theo mã (`tasks/TASK-000.md`, `tasks/TASK-001.md`, ...).
- `responses/`: Báo cáo bàn giao của Antigravity (`responses/TASK-000_RESPONSE.md`, `responses/TASK-001_RESPONSE.md`, ...).
- `reviews/`: Phản biện & nghiệm thu của Browse (`reviews/TASK-001_REVIEW.md`, ...).
- `test_results/`: Kết quả chạy kiểm thử local (`test_results/TASK-000_TEST.md`, `test_results/TASK-001_TEST.md`, ...).
- `archive/`: Lưu bản lưu trữ lịch sử khi đóng vòng đời tài liệu.
- `scripts/deliver_task.py`: Công cụ kiểm tra bảo mật & xác thực bàn giao chạy hoàn toàn bằng Python Standard Library (0đ).

## Quy ước đặt tên & bất biến lịch sử
- Mỗi nhiệm vụ dùng một mã riêng (`TASK-000`, `TASK-001`, ...).
- **Không ghi đè** báo cáo của nhiệm vụ cũ. Nếu cần chỉnh sửa hoặc nộp lại sau `CHANGES_REQUESTED`, tạo file revision mới (ví dụ `TASK-001_RESPONSE_r2.md`) hoặc ghi thêm mục lịch sử sửa đổi ở cuối báo cáo.
- Antigravity chỉ được đặt trạng thái tối đa là `READY_FOR_REVIEW`; chỉ **Browse / Founder** mới chuyển sang `APPROVED`.

## Kiểm tra nhanh trên MacBook (0đ)
```bash
python3 AI_COLLABORATION/scripts/deliver_task.py scan
python3 AI_COLLABORATION/scripts/deliver_task.py check --task TASK-000
python3 AI_COLLABORATION/scripts/deliver_task.py status
```
