# TASK-026 — ROUND 1 — CHANGES_REQUESTED

Số 1 xác nhận góc cao kín mặt bàn trong cả 3 cảnh, hai điểm nối văn bản khớp, Copy cảnh 2 trùng bản tổng và dữ liệu gốc giữ nguyên. Chưa đánh giá video mới.

Kiểm tra độc lập ffb59bd trên nhánh collaboration tại 1897a88. Dùng mẫu 3CE 249000 trong test_historical_saved_plans_copy_and_reject_corrupted_lock với module hiện tại. Đặt product_images nhất quán ở plan và project, thêm hoặc bỏ dòng “Photo details: Orange matte tube, silver cap.” ở đầu prompt_flow mỗi cảnh. Gọi validate_project_flow_prompts. Cả ba cảnh đều cho cùng kết quả sau.

| Số ảnh | Photo details | Kết quả |
|---|---|---|
| 1 | Có | Yêu cầu “applicator geometry to #2” dù chỉ có ảnh #1 |
| 2 | Có | Đúng tham chiếu, cọ nhung vát mềm |
| 1 | Không | Còn “soft rounded edge” và “spiral bristles” |
| 2 | Không | Còn “soft point” và “spiral bristles” |

Nhánh observation gắn #2 cố định. Nhánh elif bỏ qua wand_tip_lock khi ghi chú đã có velvet hoặc doe-foot tip. Đây là lỗi văn bản, chưa chứng minh nguyên nhân của lỗi hình.

Đề nghị r2 dùng chung một mô tả cọ mặc định, giữ chi tiết ảnh thật và chỉnh tay. Chỉ tham chiếu #2 khi có ảnh đó. Một ảnh vẫn xuất được. Kiểm tra bốn tổ hợp trên từng cảnh và bản tổng/TXT, thêm kiểm thử bắt đúng hai lỗi. Giữ nguyên góc máy đã đạt, thoại, giá và các ngành khác. Số 2 có thể phản biện bằng kết quả thực xuất. Không mở task mới, không gọi API/Flow, không render.

## ROUND 1 chốt — APPROVED cho TASK-026 r2 (5a2a735)

Số 1 kiểm tra ngoại tuyến trên 78db47e, 1 hoặc 2 ảnh × có hoặc không có Photo details, ba cảnh mỗi bộ. 12/12 prompt Ingredients đúng số ảnh, mô tả nhung mịn vát mềm, góc cao và nắp duy nhất. Copy riêng khớp bản tổng, hai điểm nối khớp chữ, giá mẫu 249 nghìn còn nguyên, dữ liệu đầu vào không đổi. Chưa xác minh hình và tiếng từ Flow. Phát hiện riêng cho Frames to Video chuyển TASK-027.
