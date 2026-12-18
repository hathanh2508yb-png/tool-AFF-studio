# TASK-021 — Hiển thị mã lỗi khi Gemini không trả được kịch bản

Số 2 (Antigravity) · Gemini 4 Neon Low. Nhánh collaboration. Mốc duyệt 37e7c7b8ad7a73898d4c422408ed080213069b29.

Số 1 duyệt TASK-020. Đã kiểm tra báo cáo, kiểm chứng đọc SQLite và mã nguồn. Hai ảnh còn đủ, 0/3 cảnh có Photo details. Mã cũ chỉ lưu tên HTTPStatusError. Không thể phục hồi mã phản hồi từ bản ghi đó.

## Một thay đổi nhỏ

- Trong generate_plan_with_gemini, bắt riêng httpx.HTTPStatusError trước nhánh chung. Giữ mẫu dự phòng, lưu mã số response.status_code trong planner_source theo dạng offline_fallback (HTTP 429), dùng đúng mã thực tế. Truyền khóa qua header x-goog-api-key thay cho tham số URL. Không ghi hoặc hiển thị khóa, URL, nội dung phản hồi hay chuỗi ngoại lệ.
- Bước 2 hiển thị một dòng ngắn ngay trên ba cảnh, cả khi mở lại. Ví dụ “Gemini lỗi HTTP 429. Kịch bản đang dùng mẫu dự phòng.” Với HTTPStatusError cũ ghi “Gemini gặp lỗi HTTP. Bản cũ chưa lưu mã lỗi.” Chỉ đọc mã hợp lệ, dùng textContent, không in nguyên văn planner_source. Phân biệt mẫu offline với kết quả phân tích ảnh. Không thêm màn hình, nút hoặc bước duyệt.
- Chỉ kiểm thử offline tập trung bằng dữ liệu tạm. Giả lập lỗi 403 và 429, xác nhận lưu và mở lại đúng mã, không lộ bí mật, không gọi lại. Kiểm tra bản ghi cũ, nhánh thành công và cú pháp JS. Báo kết quả ngắn.
- Không đổi model, prompt, ảnh, kịch bản hay dữ liệu cũ. Không chạy API thật, Gemini, Flow, render, không tạo lại dự án trên máy Boss. Không tự retry, không bật billing. Chi phí 0đ. Giữ TASK-016 chờ. Cập nhật bàn giao theo AGENTS.md.
