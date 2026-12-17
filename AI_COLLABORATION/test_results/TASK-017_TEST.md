# TASK-017 — Kiểm tra offline

16 hàm kiểm thử đạt trên dữ liệu tạm. Gồm 9 hàm test_flow_prompt_general, 4 hàm không render trong test_simple_flow_prompts và 3 hàm không render trong test_flow_cost_guidance. Đã kiểm tra bỏ trống giá, nhập giá, xóa giá rồi tạo lại, thời lượng ước tính, mẫu không lời và các thay đổi thủ công. Node kiểm tra cú pháp và mô phỏng giao diện. git diff --check sạch.

Môi trường kiểm tra dùng trực tiếp các hàm Python với thư mục tạm và unittest.mock thay fixture pytest. Hai thư viện edge_tts và imageio_ffmpeg được thay ở bước import, không gọi tính năng âm thanh hay video. Giao diện chạy qua Node thay vì JavaScriptCore. Không chạy full suite.

Veo Lite Ingredients 3×8 giây, 9:16, nữ Bắc. Sao chép riêng và cả bộ khớp nhau. End và Start khớp từng cặp. Ước lượng đọc chậm lần lượt 5,36 giây, 2,14 + 1,79 giây, 5,36 giây. Không phải đo giọng thật. Không render hay gọi Flow.
