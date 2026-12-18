# TASK-026 — Giữ đầu cọ đúng mẫu và khung bàn kín khi xuất prompt son dùng cọ

ISSUED BY: SỐ 1 + đề xuất ROUND 1 của SỐ 2
ASSIGNED TO: SỐ 2 (Antigravity)
PROJECT OWNER: BOSS
BASE_COMMIT: 799394959521d132390d46ce6d25584a6c69a049
Mức đề xuất Gemini 4 Neon Low.

Kiểm tra độc lập và sửa tối thiểu đường xuất prompt son dùng cọ trong app/intelligence.py. Khi có Photo details, dùng chung mô tả đầu cọ với nhánh không có mô tả ảnh. Đầu cọ son thuôn hơi dẹt, phủ nhung mịn, đầu vát mềm theo ảnh, không gân xoắn hay răng lược. Một nắp bạc gắn liền cọ trong tay ngay từ đầu nếu ảnh xác nhận màu bạc. Không gán màu cố định cho sản phẩm khác.

Cả ba cảnh dùng cùng góc nhìn cao hướng xuống, mặt bàn phủ kín khung, chỉ tay và sản phẩm. Hơi xiên đủ nhìn nhãn và cổ lọ đang mở. Tránh góc thẳng đứng che nhãn. Giữ nguyên một nét quẹt, mốc nối, lời thoại, giá, chỉnh tay và dự án cũ.

Dùng mẫu tạm có và không có Photo details, kiểm tra Copy lẻ, toàn bộ và TXT, thêm một sản phẩm khác để kiểm tra không ảnh hưởng. Báo trích đoạn thực xuất. Nếu có cách tốt hơn, phản biện ROUND 1 với căn cứ. Không đổi UI, giọng, workflow, không chạy TASK-016, gọi API, Flow hay render. Chi phí 0đ.

END OF TASK-026.
