# TASK-029 — Bước 2 hiển thị đúng ảnh cần dùng

ISSUED BY: SỐ 1
ASSIGNED TO: SỐ 2 (Antigravity)
PROJECT OWNER: BOSS
BASE_COMMIT: e0d75f3c1f3b0ff474022405bf70f14645f351fe
Mức đề xuất Gemini 4 Neon Low.

ROUND 1. Số 1 thử static/app.js với product_image_urls=[A,B], sc.image_url=A. Frames cảnh 2 hiện B dù nhãn yêu cầu cuối cảnh 1, cảnh 3 hiện A dù cần cuối cảnh 2. Ingredients son dùng cọ hai ảnh thì prompt Copy tham chiếu cả #1 và #2 ở cả ba cảnh nhưng nhãn chỉ từng ảnh riêng. Một ảnh vẫn nhắc #2 ở cảnh 2.

Đồng bộ phần xem trước và nhãn Bước 2 theo đầu vào thật. Frames cảnh 2–3 chỉ hiển thị khung đã tách đúng nguồn nếu có, nếu chưa có dùng hướng dẫn ngắn thay ảnh dễ nhầm. Cảnh 1 nhắc ảnh đầu cần khớp tư thế và bố cục. Với Ingredients phản ánh đúng số ảnh mà prompt Copy yêu cầu, giữ đúng thứ tự. Không gán hai ảnh cho mọi sản phẩm. Giữ chức năng xem ảnh sản phẩm khi cần, phân biệt rõ ảnh minh họa với khung đầu.

Kiểm tra nhẹ 1/2 ảnh × 2 chế độ × 3 cảnh và một sản phẩm khác. Báo kết quả và phản biện nếu có cách đơn giản hơn. Không thêm bước duyệt, không thay prompt, giá, giọng, dự án, clip, không tạo luồng mới. Không gọi API, Flow, render hay chạy TASK-016.

END OF TASK-029.
