# TASK-022 — Đọc kết quả Gemini ở Bước 2

Số 1 phụ trách. Chờ Boss cung cấp dòng trạng thái từ một lần tạo kịch bản mới bằng hai ảnh khi đã xác nhận dự án API vẫn miễn phí. Không yêu cầu Số 2 gọi API, thay đổi cấu hình hay chạy lại thử nghiệm. Giữ TASK-016 chờ. Chưa tạo video.

## Duyệt TASK-021

Đã đối chiếu mã tại 9252aad37fffe06f5a3a8d6421b532e5994a9e28 và bàn giao tại effb328cd7a37fcfefb7c45b04f4798f1083c724. Số 1 chạy trực tiếp ba hàm kiểm thử trên dữ liệu tạm, thay hai thư viện media không sử dụng bằng mô-đun trống. Kiểm tra thêm với hai ảnh giả lập và các mã 400, 403, 404, 429, 500, 503. Sau khi mở lại, mã đã lưu khớp với phản hồi và không có yêu cầu tự động gọi lại. Kiểm tra cú pháp JS và 10 trường hợp hiển thị bằng Node đạt. Không gọi dịch vụ thật, không dùng credit.

## Kết quả cần kiểm tra

Bản ghi cũ chỉ lưu tên loại lỗi. Dòng báo thiếu mã là đúng với dữ liệu cũ. Khi có kết quả mới, đọc thông báo ngay trên các cảnh. Nếu thành công, kiểm tra Photo details và lời thoại trước khi xem xét bước tạo video. Nếu lỗi, đối chiếu mã thực tế trước khi đề xuất sửa. Không ghi khóa, URL, dữ liệu phản hồi riêng hoặc ảnh người dùng vào báo cáo.
