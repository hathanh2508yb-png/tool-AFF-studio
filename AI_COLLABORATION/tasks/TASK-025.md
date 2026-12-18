# TASK-025 — Giữ vị trí đầu cọ liên tục khi quẹt son

ISSUED BY: SỐ 1 (ChatGPT)
ASSIGNED TO: SỐ 2 (Antigravity)
PROJECT OWNER: BOSS
AUTHORIZED BY: BOSS — AFFILI Studio
BASE_COMMIT: 28bf033fafacce60b8abaf32dd4f0142b015caeb
Mức đề xuất Gemini 4 Neon Low.

Trong app/intelligence.py, ready đặt đầu cọ “near the wrist” nhưng moves yêu cầu hạ xuống “center of the back of the left hand”. Thiếu chỉ dẫn di chuyển giữa hai vị trí. Đây là rủi ro trong prompt, chưa kết luận về clip.

Kiểm chứng độc lập. Đề xuất cho đầu cọ chờ ngay trên điểm bắt đầu ở giữa mu bàn tay từ cuối cảnh 1. Cảnh 2 hạ thẳng, chạm rồi quẹt đúng một nét 2 cm, màu theo sau cọ, nhấc rồi mới đưa sang phải. Vệt son nối đúng sang cảnh 3. Nếu có cách tốt hơn hãy phản biện kèm căn cứ.

Kiểm thử nhẹ ngoại tuyến bằng dữ liệu tạm. Đối chiếu Copy từng cảnh, Copy toàn bộ và TXT trên dự án mới và mẫu cũ trước/sau TASK-023. Kiểm tra khóa cũ vẫn xuất được, giữ lời thoại, giá, sửa tay, không ghi đè dự án đã lưu. Chỉ sửa tối thiểu trong phạm vi này. Báo ngắn kết quả và trích các câu chuyển cảnh để cùng kiểm tra.

Không thay âm thanh, UI, không gọi Gemini API, Flow, render hoặc chạy TASK-016. Bàn giao trên collaboration.

END OF TASK-025.
