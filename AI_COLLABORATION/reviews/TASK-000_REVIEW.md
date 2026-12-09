# TASK-000 REVIEW — PHẢN HỒI NGHIỆM THU TỪ SỐ 1 (CHATGPT)

- **TASK_ID:** `TASK-000`
- **REVIEWED_COMMIT:** `4eeb4291980e18b30cda59a1f1be0a077bf81385`
- **REVIEWER:** `SỐ 1 — ChatGPT (Chief Architect & QA)`
- **PROJECT_OWNER:** `BOSS`
- **REVIEW_STATUS:** `CHANGES_REQUESTED`
- **PRIORITY:** `P0`
- **REPOSITORY:** `https://github.com/hathanh2508yb-png/tool-AFF-studio`

## Xác nhận kiểm định
- Đã trực tiếp kiểm tra `TASK-000_RESPONSE.md`, `TASK-000_TEST.md`, `AGENTS.md`, `hooks.json`, `task_completion_guard.py`, `deliver_task.py` và `tests/test_collaboration_protocol.py` trên GitHub.
- Commit bàn giao tồn tại trên GitHub; ghi nhận `9 passed, 1 warning` theo báo cáo của SỐ 2.
- Chưa `APPROVED` do 5 nhóm lỗi/thiếu sót kỹ thuật cần khắc phục trong `TASK-000A`:

## Danh sách phát hiện
1. **BUG-000A — Security Scanner (`AI_COLLABORATION/scripts/deliver_task.py` / `scan_repo`):**
   - Đã bỏ qua file `.zip` khi quét nội dung; cần giải nén kiểm tra trong bộ nhớ bằng Python stdlib (`zipfile`) với giới hạn kích thước/số file/độ sâu để chống archive bomb.
   - Cần quét cả Git index (staged blobs) và toàn bộ lịch sử Git; không in preview chứa phần giá trị bí mật; nếu không kiểm tra được file/archive thì trả `UNVERIFIED`/lỗi (không báo `PASS`).
2. **BUG-000B — Task ID Parser (`.agents/hooks/task_completion_guard.py`):**
   - Dùng bộ nhận diện dùng chung hỗ trợ `TASK-000`, `TASK-000A`, `TASK-002`, `TASK-BRIDGE-001`; chặn path traversal và ký tự nguy hiểm; không kích hoạt nhiệm vụ chỉ vì một mã `TASK` xuất hiện trong hội thoại thông thường.
3. **BUG-000C — Strict Handover Validation (`AI_COLLABORATION/scripts/deliver_task.py` / `verify_task_handover`):**
   - Xác minh đúng `TASK_ID`, đúng nhánh Git theo Task ID, `BASE_COMMIT` & `IMPLEMENTATION_COMMIT` tồn tại và hợp lệ về lịch sử (`BASE` tổ tiên `IMPLEMENTATION` tổ tiên `HEAD`), khớp `CURRENT_STATUS.json`, nội dung các trường bắt buộc không rỗng, phân biệt `READY_FOR_REVIEW` với `BLOCKED`/`CHANGES_REQUESTED`/`PENDING`/`IN_PROGRESS`, kiểm tra `origin` thuộc repo được BOSS cho phép, `HEAD == remote_head`, cấm SỐ 2 tự `APPROVED`.
4. **BUG-000D — Stop Hook & Test Coverage:**
   - Khi hết `MAX_RETRIES` mà chưa bàn giao xong: ghi trạng thái `BLOCKED`, báo lỗi cụ thể, không tuyên bố hoàn thành, không tự mở rộng quyền.
   - Bổ sung đầy đủ test với temporary Git repos & local bare remote; kiểm tra thực tế việc Stop Hook được Antigravity Desktop gọi hay chưa.
5. **BUG-000E — Project Governance Update:**
   - Chuẩn hóa vai trò: `FOUNDER → BOSS`, `BROWSE → SỐ 1`, `ANTIGRAVITY → SỐ 2`, repository canonical `tool-AFF-studio`.
   - Kiểm tra trạng thái `Public`/`Private` thực tế trước khi báo cáo; loại bỏ đường dẫn thư mục cá nhân không cần thiết khỏi tài liệu công khai.
