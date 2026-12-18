# TASK-031 — ROUND 1 — CHANGES_REQUESTED

Số 1 thử 3CE 249000, Veo Lite, 1/2 ảnh × có/không Photo details × cảnh 2/3 bằng validate_project_flow_prompts. Ingredients đạt 8/8, không gọi #1/#2, giữ phần sau dòng Start và dữ liệu đầu vào. Cảnh 1 không đổi. Giữ kết quả này.

1. Với workflow_mode=frames_to_video, cả 8/8 lần frame_continue=True lặp “Continue directly from Scene N end pose” hai lần trên dòng Start. Regex có thể lùi qua khoảng trắng. Nút đang hiện cả trong Frames. Đề xuất trả nguyên prompt đã có câu nối và chỉ hiện nút khi cần chuyển từ Ingredients.
2. static/app.js trong copyValidatedSceneFlow vẫn await saveScenePromptFlow khi textareaValue khác cur.prompt_flow, kể cả frameContinue=true. Kiểm thử hàm Python không bao phủ lần ghi trước đó. Chỉ sửa đường Copy nối cảnh, dùng chỉnh sửa trên bản sao để kiểm tra và copy, không tự lưu, không bỏ qua chỉnh sửa hoặc bỏ kiểm tra khóa. Copy thường giữ nguyên.

Kiểm tra nhẹ một lần với textarea khác dữ liệu lưu, theo dõi lệnh lưu qua mock và nội dung clipboard, thêm trường hợp Frames đã có tiền tố. Không tạo nhiệm vụ mới. Có thể phản biện cách làm gọn hơn. Không đụng dự án thật, không gọi API ngoài, Flow, render hoặc TASK-016.
