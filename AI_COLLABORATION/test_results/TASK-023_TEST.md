# TASK-023 — Kiểm thử ngoại tuyến

Đã gọi trực tiếp 20 hàm kiểm thử Python trong thư mục tạm, dùng cơ sở dữ liệu riêng và chặn kết nối HTTP ra ngoài. Đạt 20/20. Hai thư viện phục vụ âm thanh và video được thay bằng mô-đun giả khi nhập mã.

- `tests/test_flow_prompt_general.py` gồm 12 ca. Có kiểm tra thứ tự chạm, quẹt, nhấc, nối cảnh, sao chép, xuất tệp và giữ phần sửa tay trên dự án đã lưu.
- `tests/test_gemini_http_error_status.py` gồm 4 ca với phản hồi giả lập.
- `tests/test_simple_flow_prompts.py` gồm các ca 1, 2, 3 và 5. Không chạy ca 4 ghép video.

Kiểm tra bổ sung đã dùng bản `a876900` để lưu thử dự án 3 cảnh, 2 ảnh giả và phản hồi Gemini mô phỏng. Mở cùng dữ liệu trên bản mới, so sánh nội dung sao chép từng cảnh, toàn bộ và gói TXT. Cảnh 2 nhận chỉ dẫn mới và giữ nguyên hai câu thoại. Cảnh 1 và 3 trùng khớp bản trước. Dữ liệu dự án giữ nguyên sau khi xuất.

Không gọi Gemini hoặc Flow thật. Không tạo clip hay đo chất lượng giọng và hình ảnh. Chi phí thử nghiệm 0 VNĐ, 0 credit Flow.
