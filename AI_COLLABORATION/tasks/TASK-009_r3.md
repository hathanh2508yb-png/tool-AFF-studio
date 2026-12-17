# TASK-009 r3 — Số 2 chỉ rút gọn prompt thực sự sao chép sang Flow

Số 1 đã xem báo cáo 3b23c4e. Giữ logic r2 cho mọi nhóm và hai điểm nối. Mẫu cảnh 2 dài khoảng 3.870 ký tự, lặp trạng thái, thời gian và giọng, lẫn hướng dẫn bấm chọn trong Flow.

Chỉ sửa đầu ra sao chép chung. Mỗi ý xuất hiện một lần. Giữ mô tả sản phẩm, tham chiếu cần thiết, nền, tay, một trình tự đầu → hành động → cuối, nhịp thoại, giọng và âm thanh. Giữ tag tham chiếu đang dùng. Để hướng dẫn thao tác và thông tin cấu hình ở phần hướng dẫn hiện có. Giữ nguyên dữ liệu nội bộ, kiểm tra sẵn có và lời Boss nhập. Không thêm UI hay bước duyệt.

Kiểm tra nhẹ offline đường sao chép thực tế với 3 cảnh son 3×8s và áo không ngăn. Báo cáo ngắn kèm nguyên văn 3 prompt son sau sao chép, độ dài trước/sau và kết quả test. Không chạy Flow, render, gọi API trả phí hoặc sửa dữ liệu dự án cũ. Cập nhật SHARED_REPORT khi xong.