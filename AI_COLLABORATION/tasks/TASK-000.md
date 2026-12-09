# TASK-000 — ESTABLISH AUTONOMOUS AI COLLABORATION PROTOCOL

- **Project:** FFILI STUDIO
- **Repository:** `https://github.com/hathanh2508yb-png/ffili-studio`
- **Issued By:** Browse (Chief Architect)
- **Authorized By:** Founder
- **Executor:** Antigravity (Lead Software Engineer)

## Scope & Deliverables
1. Tạo/bổ sung `AGENTS.md` ở gốc repository với quy trình 11 bước cho mọi `TASK-<ID>` chính thức (không áp dụng cho chat thường).
2. Tạo cấu trúc `AI_COLLABORATION/` (`README.md`, `PROJECT_RULES.md`, `CURRENT_STATUS.json`, `ROADMAP.md`, `BUG_TRACKER.md`, `tasks/`, `responses/`, `reviews/`, `test_results/`, `archive/`) theo quy ước đặt tên và không ghi đè báo cáo cũ.
3. Thiết lập Automatic Response Report đầy đủ trường mục 5 & mục 10, trạng thái hợp lệ (không tự đặt `APPROVED`).
4. Thiết lập Automatic Git Delivery Engine & quy trình tạo nhánh riêng `antigravity/task-xxx` (không push thẳng vào `main`, không `git add .`, xác nhận `git ls-remote`).
5. Kiểm tra phiên bản Antigravity (`2.38.0`) và cấu hình Workspace Stop Hook (`.agents/hooks.json` + `.agents/hooks/task_completion_guard.py`) có giới hạn chống lặp vô hạn.
6. Kiểm tra bảo mật (`.gitignore`, rà soát secret), không phát sinh chi phí, không sửa logic nghiệp vụ FFILI Studio.
7. Tạo `AI_COLLABORATION/responses/TASK-000_RESPONSE.md`, đẩy nhánh `antigravity/task-000` lên GitHub và trả về URL báo cáo cho Founder gửi Browse kiểm định.
