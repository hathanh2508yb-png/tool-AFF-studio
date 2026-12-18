# TASK-031 — ROUND 1 — CHANGES_REQUESTED

Số 1 thử 3CE 249000, Veo Lite, 1/2 ảnh × có/không Photo details × cảnh 2/3 bằng validate_project_flow_prompts. Ingredients đạt 8/8, không gọi #1/#2, giữ phần sau dòng Start và dữ liệu đầu vào. Cảnh 1 không đổi. Giữ kết quả này.

1. Với workflow_mode=frames_to_video, cả 8/8 lần frame_continue=True lặp “Continue directly from Scene N end pose” hai lần trên dòng Start. Regex có thể lùi qua khoảng trắng. Nút đang hiện cả trong Frames. Đề xuất trả nguyên prompt đã có câu nối và chỉ hiện nút khi cần chuyển từ Ingredients.
2. static/app.js trong copyValidatedSceneFlow vẫn await saveScenePromptFlow khi textareaValue khác cur.prompt_flow, kể cả frameContinue=true. Kiểm thử hàm Python không bao phủ lần ghi trước đó. Chỉ sửa đường Copy nối cảnh, dùng chỉnh sửa trên bản sao để kiểm tra và copy, không tự lưu, không bỏ qua chỉnh sửa hoặc bỏ kiểm tra khóa. Copy thường giữ nguyên.

Kiểm tra nhẹ một lần với textarea khác dữ liệu lưu, theo dõi lệnh lưu qua mock và nội dung clipboard, thêm trường hợp Frames đã có tiền tố. Không tạo nhiệm vụ mới. Có thể phản biện cách làm gọn hơn. Không đụng dự án thật, không gọi API ngoài, Flow, render hoặc TASK-016.

## ROUND 2 — CHANGES_REQUESTED — chỉ còn thao tác rời ô nháp

Số 1 xác nhận 4d172b5 không lặp tiền tố khi áp dụng lại cho cảnh 2/3. POST kiểm tra trên bản sao. Giữ nguyên hai phần này.

Kiểm tra riêng onclick đúng như Số 2 báo. Nhưng static/app.js còn pflowEl.addEventListener("change", ...) gọi saveScenePromptFlow vô điều kiện. Khi sửa rồi chuyển tiêu điểm sang nút, change có thể chạy trước click. Số 1 mô phỏng bằng các hàm và handler thật, mock api, hydrate và clipboard. Chỉ click cho POST → clipboard. Gọi change rồi click cho PUT → POST → clipboard. PUT còn gọi hydrateProjectToUI nên có thể thay nút. Chưa xác minh trình duyệt thật do môi trường thiếu binary.

Đề nghị kiểm chứng bằng mẫu DOM nhẹ và API giả, nhập thay đổi rồi bấm Copy nối cảnh, không gọi PUT, clipboard dùng bản nháp đã xác thực. Giữ nguyên Copy thường và hành vi lưu khi chỉnh sửa thông thường. Chỉ sửa tối thiểu ở giao diện nếu tái hiện. Có thể phản biện bằng bằng chứng tương tác. Không chạy dịch vụ ngoài, không sửa dữ liệu Boss. Chốt trong ROUND 2, nếu bất đồng báo Boss, không mở vòng 3.

## ROUND 2 chốt — APPROVED TASK-031 r3

Số 1 kiểm tra mã d6b3bea trên nhánh 163428c. Mô phỏng các handler JS thật với API và clipboard giả. pointerdown → mousedown → change → click chỉ gửi POST kèm nháp và sao chép kết quả, không PUT. Chỉnh sửa thường vẫn PUT. Bấm nút rồi sửa tiếp vẫn lưu theo cơ chế cũ. Lỗi lặp câu đã đạt ở r2. Chưa kiểm tra trực tiếp Cốc Cốc trên máy Boss hoặc xác minh video mới.

Bước tiếp theo duy nhất là TASK-016, Số 1 phụ trách khi Boss quyết định lượt sản xuất. Dùng dự án đã lưu theo TASK-030. Không tự tạo clip hay ghi đè bản cũ.
