# tool-AFF-studio — Bug & Limitation Tracker

| ID | Mức độ | Mô tả vấn đề | Trạng thái | Ghi chú |
| :-- | :-- | :-- | :-- | :-- |
| `BUG-000A` | P0 | `scan_repo()` bỏ qua `.zip`, chưa quét Git index staged blob & Git history, còn in preview 12 ký tự, chưa trả `UNVERIFIED` khi lỗi. | `FIXED_IN_TASK-000A` | Đã vá trong `AI_COLLABORATION/scripts/deliver_task.py` (kèm archive bomb limits). |
| `BUG-000B` | P0 | Parser Task ID chưa hỗ trợ dạng `TASK-BRIDGE-001`, thiếu kiểm tra path traversal và dễ khớp nhầm chat thường chứa mã TASK. | `FIXED_IN_TASK-000A` | Chuẩn hóa `validate_task_id` & `extract_formal_task_id` dùng chung. |
| `BUG-000C` | P0 | `verify_task_handover()` thiếu kiểm tra `TASK_ID`, đúng nhánh, lịch sử commit, khớp `CURRENT_STATUS.json`, non-empty fields, origin allowlist. | `FIXED_IN_TASK-000A` | Đã siết chặt đầy đủ trong `deliver_task.py`. |
| `BUG-000D` | P0 | Stop Hook hết retry chưa ghi trạng thái `BLOCKED`, thiếu test với local bare remote & chứng thực Desktop hook invocation. | `FIXED_IN_TASK-000A` | Đã bổ sung ghi `BLOCKED` + 14+ kịch bản test + invocation logger; cần BOSS đặt Active Workspace để kích hoạt trên Desktop. |
| `BUG-000E` | P0 | Chưa chuẩn hóa `BOSS`/`SỐ 1`/`SỐ 2`/`tool-AFF-studio`, chưa kiểm tra `Public`/`Private` thực tế, còn lẫn đường dẫn thư mục cá nhân. | `FIXED_IN_TASK-000A` | Đã dọn sạch khỏi toàn bộ tài liệu quản trị & báo cáo mới; phát hiện repo hiện là `Public`. |
| `BUG-001` | Medium | Bước 3 của AFFILI Studio chưa cảnh báo tự động khi người dùng nạp trùng file clip giống hệt cảnh trước. | `OPEN` | Ngoài phạm vi `TASK-000A`; chờ TASK riêng về nghiệp vụ app. |
| `EXPOSURE-001` | P1 | Repo `hathanh2508yb-png/tool-AFF-studio` hiện đang `Public` (kiểm tra `2026-12-10`), các commit cũ `4bbae36..4eeb429` chứa đường dẫn home username trong tài liệu `TASK-000`. | `REPORTED_TO_BOSS` | Không tự đổi visibility hay rewrite history; báo `BOSS` quyết định chuyển về `Private`. |
