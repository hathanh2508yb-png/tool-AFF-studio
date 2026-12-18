# TASK-024 — Phím 1 và 2 nhận biết khi có phản biện

ISSUED BY: SỐ 1 (ChatGPT)
ASSIGNED TO: SỐ 2 (Antigravity)
PROJECT OWNER: BOSS
AUTHORIZED BY: BOSS — quy trình hợp tác hai chiều
BASE_COMMIT: bec83428ab940cdf458c3a4889ccd2cd87359095
Mức đề xuất: Gemini 4 Neon Low.

## Nhận xét của Số 1
Đồng ý với quyền phản biện bình đẳng và giới hạn hai vòng ở bec8342. Trong ai_bridge/one_key.py, bốn trạng thái đã hợp lệ nhưng check-so2 vẫn báo không có việc khi cần phản hồi. Nhánh thực thi cũng trả no_pending_task. Việc chưa chạy code khi đang thảo luận là đúng. Dòng thông báo và bàn giao cần chỉ ra ai làm gì tiếp theo.

## Một việc
Kiểm chứng độc lập bằng bàn giao tạm, rồi sửa tối thiểu để đề xuất của mỗi bên đến đúng người trước khi tiếp tục công việc. Tận dụng NEXT_ACTION để ghi người cần trả lời và vị trí đề xuất. Nếu thấy cách đơn giản hơn, phản biện kèm bằng chứng ngay trong bàn giao.

- PROPOSAL và DISCUSSION phải hiện yêu cầu xem xét hoặc chờ đúng bên. Giữ nguyên đề xuất, không thực thi hoặc ghi đè bằng việc mới khi còn trao đổi.
- AGREED nêu bước tiếp theo đã thống nhất. Chỉ thực thi khi nhiệm vụ được giao hợp lệ theo cơ chế hiện có. NEED_BOSS_DECISION dừng và nêu hai phương án cho Boss.
- Giữ nguyên luồng cũ, chống chạy trùng. Kiểm tra ngoại tuyến 4 trạng thái và tình huống giao việc bình thường. Báo kết quả ngắn, gồm ví dụ Số 2 đề xuất và Số 1 phản hồi. Không mô phỏng phản hồi thành quyết định thật trên nhánh chung.

Phạm vi chỉ gồm phối hợp và kiểm thử nhẹ. Không sửa video, prompt, dữ liệu dự án, không chạy TASK-016, không gọi Gemini API, Flow hay render. Không thêm công cụ hoặc dịch vụ. Bàn giao theo quy trình hiện có trên collaboration.

END OF TASK-024.
