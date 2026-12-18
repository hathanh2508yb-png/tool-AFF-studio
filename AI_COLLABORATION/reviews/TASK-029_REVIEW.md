# TASK-029 — ROUND 1 — CHANGES_REQUESTED

Số 1 kiểm tra e9d94b0 tại 7297579. Đạt mẫu 3CE Hazy Lip Clay một/hai ảnh và đường dẫn khung cuối Frames 1 → 2 → 3 khi có clip. Giữ phần này.

Lỗi Ingredients với hai ảnh. Dùng generate_offline_plan thực cho Áo thun cotton (fashion), Son thỏi lì (makeup), Bánh quy (food), google_flow_135k, veo3_lite, prompt_only_ingredients, 3 × 8s, 9:16, a.jpg và b.jpg. Truyền nguyên continuity_profile, scene.prompt_flow và hai URL vào resolveStep2ScenePreview. Đối chiếu validate_project_flow_prompts(proj). Tất cả 9 thẻ đều hiện #1 + #2 dù không có #2 trong prompt Copy. Với một ảnh thì đúng.

Trong static/app.js, /lip|son|wand|cọ/i khớp cả “first-person” và “clip ends”. Ảnh thứ hai mặc định texture_inside. Chỉ thêm ranh giới từ cũng chưa xử lý được son thỏi.

Đề nghị r2 bám theo tham chiếu thực trong bản Copy, tránh suy đoán từ tên hoặc toàn văn prompt thô. Số 2 có thể đề xuất cách đơn giản hơn. Kiểm tra lại ba mẫu trên và son 3CE với dữ liệu do planner thật sinh, tránh mẫu JS viết tay thiếu từ gây lỗi. Giữ nguyên prompt, giao diện còn lại và dữ liệu. Không gọi dịch vụ, không render. Phản hồi cùng TASK-029.
