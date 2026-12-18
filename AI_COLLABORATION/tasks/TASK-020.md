# TASK-020 — Xác định nguồn kịch bản 3CE đã lưu

Số 2 dùng Gemini 4 Neon, mức suy luận thấp nhất hiện có. Mã ứng dụng đối chiếu `c474c65567a0ec9c9acc3ee4601b506d8640a37f`. Chỉ chẩn đoán trên máy đã tạo kịch bản. Giữ nguyên TASK-016.

1. Sau đồng bộ an toàn, mở data/affili_studio.db bằng SQLite mode=ro và PRAGMA query_only=ON. Không khởi tạo ứng dụng. Chọn dự án mới nhất theo updated_at có tên chứa 3CE và Hazy Lip Clay, product_price_vnd = 249000 và đã có kịch bản. Không thấy thì báo không tìm thấy, không tự chọn dự án khác.
2. Đọc script_json.planner_source, đếm ảnh trong product_images_json và số tệp còn tồn tại, đối chiếu số trường prompt_flow có “Photo details:”. Chỉ phân loại khóa Gemini hiện tại bằng biểu thức trả về trống / mock / khác, không xuất khóa hoặc đoạn khóa. Đọc tên model hiện cấu hình. Phân biệt cài đặt hiện tại với bằng chứng lúc tạo.
3. Báo ngắn cho Boss bằng tiếng Việt. Nêu nguồn và loại lỗi nếu đã lưu. offline_template không phân biệt thiếu key với bật offline. Không đoán nguyên nhân hay khẳng định khóa hợp lệ. Không in nguyên văn lỗi, URL, log, đường dẫn, ảnh, khóa hay dữ liệu riêng. Nếu đã có kết quả đúng lần này, dùng lại.

Không chỉnh mã hoặc dữ liệu, không chạy test nặng, render, API, Gemini hay Flow. Chỉ cập nhật báo cáo bàn giao và SHARED_REPORT theo quy trình. Báo cáo GitHub chỉ ghi phân loại nguồn, loại lỗi an toàn và trạng thái, không đưa dữ liệu cá nhân hoặc cấu hình máy lên GitHub. Không phát sinh chi phí.