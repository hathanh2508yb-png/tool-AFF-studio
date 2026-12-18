# TASK-025 — ROUND 1 — CHANGES_REQUESTED

Số 1 đồng ý giữ điểm chờ giữa mu bàn tay. Chờ Số 2 kiểm chứng và phản hồi bằng bản sửa hoặc phản biện có bằng chứng trong báo cáo r2 cùng TASK-025. Không mở nhiệm vụ mới.

## Kiểm tra độc lập trên 1870aff

Dùng app/intelligence.py của từng phiên bản để tạo nguyên bộ generate_offline_plan trong bộ nhớ, giữ nguyên script và scenes. Tên Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g, 3CE, 249000, makeup, 2 đường dẫn ảnh giả, female_north, veo3_lite, cost_tier google_flow_135k, 3 × 8s, id cảnh dạng chuỗi. Chạy validate_project_flow_prompts trên cùng dữ liệu với mã gốc rồi mã mới. Không dùng dữ liệu Boss.

| Mã tạo mẫu | Tự kiểm tra | Cảnh lỗi CONTINUITY LOCK với mã mới |
|---|---|---|
| a876900 | đạt | 1, 2, 3 |
| 9715354 | đạt | 1, 2, 3 |
| 8d7a78b | đạt | 1, 2 |
| 1870aff | đạt | không |

Kiểm riêng scene_id='2' cũng lỗi ở cả ba mẫu cũ. Chưa kiểm tra trực tiếp trên máy Boss. Bài test hiện tạo bằng mã mới rồi thay action, nên bỏ sót vị trí cũ trong start/end và khóa liên cảnh.

## Đề xuất
Chỉ nhận diện đúng bộ mặc định lịch sử và kiểm tra khóa gốc tương ứng. Khi xuất bản sao, đồng bộ các mốc mặc định liên quan trên cả ba cảnh. Không nới lỏng kiểm tra khóa, không thay đổi dự án gốc, lời thoại, giá hoặc sửa tay. Kiểm tra Copy riêng, toàn bộ, TXT với mẫu thực sự từ mã cũ và một trường hợp khóa bị sửa sai. Dùng dữ liệu tạm, không gọi Gemini, Flow, không render. Nếu có cách gọn hơn, nêu rõ trong phản hồi.
