# TASK-022 — Kết quả kiểm tra offline

Mã f919af18e7f5cf6db74c136a5d106b3b6f27e373. Chạy trực tiếp 15 hàm kiểm thử Python trong test_gemini_http_error_status.py và test_flow_prompt_general.py với thư mục tạm và phản hồi giả lập. Cả 15 đạt. Kiểm thêm phần tạo kịch bản của test_simple_flow_prompts.py, bỏ qua phần render. Cú pháp JavaScript và 14 kiểm tra thông báo đạt. Không có pytest tại môi trường kiểm tra, thay hai thư viện media không dùng bằng mô-đun trống.

Kiểm tra hai ảnh, tên model cũ, phân trang, chọn model đúng phương thức, danh sách trống hoặc không khớp, 403 khi lấy danh sách, 404 khi tạo, lưu và mở lại. Không gọi Gemini hoặc Flow thật, không dùng credit.