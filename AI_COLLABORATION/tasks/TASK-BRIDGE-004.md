# TASK-BRIDGE-004 — SHARED REPORT & ONE-KEY WORKFLOW

**PROJECT:** AFFILI STUDIO (`https://github.com/hathanh2508yb-png/tool-AFF-studio`)
**PROJECT OWNER:** BOSS
**ISSUED BY:** SỐ 1 — ChatGPT/Codex
**ASSIGNED TO:** SỐ 2 — Antigravity
**ADDITIONAL COST:** 0 VNĐ

## 1. CHỈ ĐẠO CHÍNH THỨC CỦA BOSS
- Đơn giản hóa tuyệt đối quy trình hợp tác giữa hai AI.
- Không xây dựng dashboard, không khôi phục BOSS CONTROL CENTER, không xây dựng thêm ứng dụng trung gian.
- BOSS chỉ muốn nhập: `1` trong ChatGPT/Codex (SỐ 1), `2` trong Antigravity (SỐ 2).
- Hai AI tự sử dụng GitHub để trao đổi mệnh đề và báo cáo.

## 2. SHARED REPORT
- Tạo `AI_COLLABORATION/SHARED_REPORT.md` trên nhánh cố định `collaboration` (không đổi `main` khi chưa có lệnh BOSS).
- 16 trường bắt buộc: `PROJECT_NAME`, `LAST_UPDATED`, `CURRENT_TASK_ID`, `CURRENT_STATUS`, `LAST_REVIEWED_TASK`, `LAST_REVIEWED_COMMIT`, `NEXT_TASK_ID`, `NEXT_TASK_URL`, `NEXT_ACTION`, `LATEST_REPORT_1`, `LATEST_REPORT_2`, `LATEST_REPORT_3`, `COMPLETED_TASK_IDS`, `OPEN_ISSUES`, `BLOCKERS`, `COST_STATUS`.

## 3. RULE OF THREE
- SỐ 1 chỉ đọc tối đa 3 báo cáo nhiệm vụ gần nhất (tính theo nhiệm vụ độc lập; nhiều revision của cùng một nhiệm vụ không tính thành nhiều báo cáo).
- Báo cáo thứ 4 trở về trước vẫn lưu trữ; chỉ đọc khi BOSS yêu cầu hoặc khi có lỗi nghiêm trọng phải ghi rõ lý do.

## 4. ONE-KEY `1` (SỐ 1) & `2` (SỐ 2), ANTI-DUPLICATION & ONE TASK AT A TIME
- `1`: đồng bộ `collaboration`, đọc `SHARED_REPORT.md` + tối đa 3 báo cáo + code/test liên quan, đánh giá hoặc phát hành 1 nhiệm vụ trọng tâm tiếp theo, commit & push `collaboration`, xác minh remote.
- `2`: đồng bộ `collaboration`, đọc `SHARED_REPORT.md`, kiểm tra `NEXT_TASK_ID` (dừng ngay nếu không có nhiệm vụ chờ hoặc đã làm), thực hiện đúng phạm vi, kiểm thử, viết báo cáo ngắn gọn (Section 8) không ghi đè báo cáo cũ, cập nhật `SHARED_REPORT.md` + 3 báo cáo gần nhất, commit & push `collaboration`, xác minh remote.
- Chống trùng lặp, mỗi lần 1 nhiệm vụ, giữ cơ chế 30 phút ở chế độ chưa tự kích hoạt, chi phí `0 VNĐ`, kiểm thử đầy đủ bằng nhiệm vụ vô hại trước khi bàn giao.

## 5. CHỈ THỊ BỔ SUNG (ADDENDUM TASK-BRIDGE-004)
- Tận dụng Codex đã cài sẵn trên MacBook M2, không cài lại không cần thiết, dùng tài khoản ChatGPT hiện có (`0 VNĐ`, không API trả phí).
- Thiết lập quyền Git phù hợp trong phạm vi dự án để phiên Codex local (`SỐ 1`) tự tạo mệnh đề, commit và push lên GitHub khi BOSS nhập `1` (không mở quyền toàn máy tính, không tự merge `main`).
- Kiểm thử thực tế toàn bộ chu trình `1 → GitHub → 2 → GitHub → 1` không cần BOSS copy-paste.
- Hướng dẫn BOSS rõ ràng bằng tiếng Việt nên mở ứng dụng nào, gõ `1` ở đâu (và phân biệt rõ nếu ChatGPT Web thông thường không tự push GitHub được), không yêu cầu Terminal.

END OF TASK-BRIDGE-004.
