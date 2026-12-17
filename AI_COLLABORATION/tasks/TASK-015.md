# TASK-015 — Giữ thân son trong khung và đầu cọ mịn khi thử màu

Số 2 thực hiện trên collaboration theo quy trình phím 2. Mức đề xuất Gemini 4 Neon Medium. Mốc trước khi giao việc `ac091ebf13ea6fddd38a53fd21ee903e5a1610d9`.

TASK-014 đã thử riêng cảnh 2. Giữ động tác quẹt một nét trên mu tay sạch, nhịp và hai câu thoại hiện tại. Đầu cọ hiện có rãnh như chổi chuốt mi. Thân son bị loại khỏi khung theo yêu cầu cũ.

Chỉ sửa prompt mặc định Ingredients cho nhóm son kem dùng cọ trong app/intelligence.py. Giữ cùng bố cục và đầu cọ từ cảnh 1 qua cảnh 2 và 3, kể cả khi sao chép từng cảnh riêng. Có thể dùng hai câu sau, thay chỉ dẫn cũ mâu thuẫn về khung hình và ảnh tham chiếu.

> One uncapped lip tube stands upright and still on the upper-left tabletop throughout, clear of both hands and the wand path. Its open neck is visible and its label faces the camera. Match the tube and cap to the reference. The only cap is the wand handle in the right hand.
>
> The lip wand has a small, slightly flattened oval doe-foot tip with a smooth, fine velvet surface and a soft rounded edge. Its shape stays constant as it turns, free of ridges, teeth or spiral bristles.

Không đưa cọ về miệng lọ. Chỉ đầu cọ chạm mu tay, màu xuất hiện sau điểm chạm. Giữ vệt son sang cảnh 3. Không cố định thương hiệu hay màu nắp. Giữ nguyên Frames-to-Video, sản phẩm khác, chỉnh sửa tay và dự án đã lưu.

Cập nhật các test liên quan trong test_flow_prompt_general.py và test_simple_flow_prompts.py. Kiểm tra offline bản sao chép 3 cảnh Lite Ingredients 3×8 giây trên dữ liệu tạm, đối chiếu hai điểm nối và loại bỏ “tube stays outside the crop” trong mẫu mới. Báo ngắn kết quả và prompt cảnh 2 đã sao chép. Không render, không gọi Flow hay API, không chạy toàn bộ bộ kiểm thử. Không xác nhận chất lượng video từ kiểm tra văn bản.
