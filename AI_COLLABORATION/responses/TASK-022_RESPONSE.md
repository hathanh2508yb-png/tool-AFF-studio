# TASK-022 — HTTP 404 khi tạo kịch bản

Bước 2 cho thấy HTTP 404 nên kịch bản dùng mẫu dự phòng. Mã này chưa xác định chắc nguyên nhân. Cấu hình trước đây trỏ tới gemini-2.5-flash, model đã được Google thay thế.

Số 1 cập nhật f919af18e7f5cf6db74c136a5d106b3b6f27e373. Với cấu hình tự động hoặc tên mặc định cũ, dùng models.list với cùng khóa trước khi gửi ảnh. Ưu tiên gemini-3.5-flash-lite, sau đó 3.1 Flash-Lite hoặc 2.5 Flash-Lite nếu có trong danh sách và hỗ trợ generateContent. Danh sách này dựa trên các model có Free Tier, không xác nhận hạn mức hay thanh toán của dự án. Không sửa SQLite hoặc khóa cũ. Nếu không khớp thì dừng trước khi gửi ảnh. Gửi tối đa một yêu cầu tạo kịch bản, không thử lại. Model tùy chỉnh được giữ nguyên.

Đã kiểm tra offline, chưa gọi API thật. Phím 2 chỉ đồng bộ. Chưa tạo video.