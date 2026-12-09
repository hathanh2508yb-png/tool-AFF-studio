# AI Collaboration Workspace (`AI_COLLABORATION/`)

Khu vực điều phối và lưu trữ hồ sơ bàn giao chính thức giữa **SỐ 1 (ChatGPT — Chief Architect / QA)** và **SỐ 2 (Antigravity — Lead Engineer / Task Executor)** dưới quyền quyết định cao nhất của **BOSS** tại repository chuẩn `https://github.com/hathanh2508yb-png/tool-AFF-studio`.

## Cấu trúc thư mục
- `README.md`: Quy ước thư mục, chuẩn đặt tên và lệnh kiểm tra local.
- `PROJECT_RULES.md`: Nguyên tắc bất biến (`LOCAL FIRST`, `ZERO EXTRA COST`, `MACBOOK M2`, `CỐC CỐC`, `GEMINI 135K`), giao thức bảo mật và giao thức Git.
- `CURRENT_STATUS.json`: Trạng thái hiện hành đồng bộ với báo cáo mới nhất (`active_task`, `status`, `branch`, `visibility`, `base_commit`, `implementation_commit`).
- `ROADMAP.md`: Lộ trình phát triển theo `TASK-<ID>`.
- `BUG_TRACKER.md`: Theo dõi lỗi và hạn chế đã ghi nhận.
- `tasks/`: Đề bài chính thức (`tasks/TASK-000.md`, `tasks/TASK-000A.md`, `tasks/TASK-BRIDGE-001.md`, ...).
- `responses/`: Báo cáo bàn giao của SỐ 2 (`responses/TASK-000A_RESPONSE.md`, ...).
- `reviews/`: Phản biện & nghiệm thu của SỐ 1 (`reviews/TASK-000_REVIEW.md`, ...).
- `test_results/`: Kết quả kiểm thử local (`test_results/TASK-000A_TEST.md`, ...).
- `archive/`: Tài liệu lưu trữ lịch sử.
- `scripts/deliver_task.py`: Bộ kiểm tra bảo mật (Working Tree + Git Index + ZIP stdlib + Git History) và xác thực bàn giao chạy hoàn toàn bằng Python Standard Library (0đ).

## Quy ước bất biến & bảo mật tài liệu
- Không ghi đè báo cáo nhiệm vụ cũ; khi cần cập nhật, thêm mục Revision ở cuối hoặc tạo bản mới (`_r2.md`).
- Không ghi đường dẫn thư mục cá nhân (`<USER_HOME>/...`) vào tài liệu công khai; dùng đường dẫn tương đối trong repository hoặc ký hiệu `<WORKSPACE_ROOT>`.
- SỐ 2 chỉ được đặt tối đa `READY_FOR_REVIEW` (hoặc `BLOCKED` nếu nghẽn); chỉ **SỐ 1 / BOSS** mới chuyển sang `APPROVED`.

## Kiểm tra nhanh trên MACBOOK M2 (0đ)
```bash
python3 AI_COLLABORATION/scripts/deliver_task.py scan
python3 AI_COLLABORATION/scripts/deliver_task.py check --task TASK-000A
python3 AI_COLLABORATION/scripts/deliver_task.py status
```
