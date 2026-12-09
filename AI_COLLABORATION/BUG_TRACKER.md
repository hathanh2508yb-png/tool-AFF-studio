# FFILI STUDIO — Bug & Limitation Tracker

> Ghi chú: Trong phạm vi `TASK-000`, tuyệt đối **không** sửa đổi logic nghiệp vụ hay các lỗi dưới đây. Danh sách này chỉ tổng hợp các điểm đã quan sát trong phiên trước để Browse xem xét lên lịch `TASK` sau này.

| ID | Mức độ | Mô tả vấn đề đã ghi nhận | Trạng thái | Ghi chú |
| :-- | :-- | :-- | :-- | :-- |
| `BUG-001` | Medium | Bước 3 chưa cảnh báo tự động khi người dùng vô tình nạp trùng file clip (cùng MD5) từ Google Flow vào nhiều cảnh (đã quan sát ở dự án `d439ecb3cc88` tạo `tiktok_affiliate_9_16 (1).mp4`). | `OPEN` | Để dành cho `TASK` riêng về UX/Validation sau khi hoàn tất `TASK-000`. |
| `LIMIT-001` | Info | Dữ liệu trong `data/` (`affili_studio.db`, clip đầu ra) chỉ lưu local và bị gitignore theo quy tắc bảo mật; việc đồng bộ giữa máy khác chỉ qua mã nguồn. | `DESIGN_CONSTRAINT` | Tuân thủ Security Protocol. |
| `LIMIT-002` | Info | Repository `main` hiện vẫn còn file `affili-studio-v2.2.zip` từ commit upload thủ công ban đầu (`c604298`). | `OPEN` | Chưa xóa trong `TASK-000` để giữ nguyên lịch sử không sửa `main`. |
