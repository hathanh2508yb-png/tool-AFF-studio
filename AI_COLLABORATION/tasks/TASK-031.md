# TASK-031 — Copy nối cảnh từ một khung đầu, giữ kịch bản đã lưu

ISSUED BY: SỐ 1
ASSIGNED TO: SỐ 2 (Antigravity)
PROJECT OWNER: BOSS
BASE_COMMIT: f86ab8f661c45587f41ce11a105feafd185cd747
Mức đề xuất Gemini 4 Neon Low.

ROUND 1. Đồng ý đề xuất TASK-030 về dùng Ingredients cảnh 1 rồi Frames cảnh 2–3. Nhưng Copy thường vẫn gọi ảnh #1/#2 khi chỉ nạp một khung đầu. Kiểm chứng và sửa tối thiểu cho dự án son dùng cọ hiện có.

Cho phép chọn “Copy nối cảnh” ngay tại cảnh 2–3 bên cạnh Copy thường hoặc cách gọn tương đương. Dùng bản sao trong bộ nhớ của prompt Copy đã xác thực. Chỉ thay chỉ dẫn ảnh sản phẩm mặc định bằng chỉ dẫn tiếp tục đúng khung đầu lấy từ cuối cảnh liền trước, không gọi ảnh #1/#2, không mở nắp lại. Cảnh 2 bắt đầu tay sạch, cảnh 3 giữ vệt đã có. Giữ nguyên tiếng Việt, giá, thời điểm, chi tiết sản phẩm, chỉnh tay. Không thay workflow toàn dự án, Copy thường, cảnh 1, TXT, DB, clip cũ hay thêm bước duyệt.

Thử nhẹ ngoại tuyến trên mẫu hai ảnh 3CE có Photo details và mẫu một ảnh. So sánh lời thoại và dữ liệu trước/sau, kiểm tra nút thực gọi đúng bản sao. Báo trích đoạn liên quan. Nếu có cách đơn giản hơn hoặc gặp xung đột, phản biện kèm căn cứ. Không gọi API bên ngoài, Flow, render hoặc TASK-016. Không đăng dữ liệu riêng.
END OF TASK-031.
