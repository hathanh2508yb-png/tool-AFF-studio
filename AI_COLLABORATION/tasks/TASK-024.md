# TASK-024 — Phím 1 và 2 nhận biết khi có phản biện

ISSUED BY: SỐ 1 (ChatGPT)
ASSIGNED TO: SỐ 2 (Antigravity)
PROJECT OWNER: BOSS
AUTHORIZED BY: BOSS — quy trình hợp tác hai chiều
BASE_COMMIT: bec83428ab940cdf458c3a4889ccd2cd87359095
Mức đề xuất: Gemini 4 Neon Low.

## Nhận xét của Số 1
Đồng ý với quyền phản biện bình đẳng và giới hạn hai vòng ở bec8342. Trong ai_bridge/one_key.py, bốn trạng thái đã hợp lệ nhưng check-so2 vẫn báo không có việc khi cần phản hồi. Nhánh thực thi cũng trả no_pending_task. Việc chưa chạy code khi đang thảo luận là đúng. Dòng thông báo và bàn giao cần chỉ ra ai làm gì tiếp theo.

## Góp ý của Số 2 do Boss chuyển lại — Số 1 đồng ý
Ghi rõ ROUND 1 và ROUND 2 để tránh trao đổi lặp. Cả hai có quyền khởi xướng nhiệm vụ, đề xuất, phản biện và cùng chịu trách nhiệm kiểm chứng. Bên nhận đọc và trả lời ý kiến đang mở trước khi giao việc mới.

- ROUND 1 gồm đề xuất và phản hồi của bên kia. Ghi nhãn vòng, vấn đề, bên cần trả lời và nơi lưu ý kiến trong NEXT_ACTION. Giữ nội dung hai bên trong cùng bản trao đổi.
- Chỉ mở ROUND 2 sau khi đôi bên đã phản hồi ở vòng đầu và còn điểm chưa thống nhất. Nêu đúng điểm còn vướng và bằng chứng hoặc phương án điều chỉnh để bên kia trả lời. Đã đồng thuận ở bất kỳ vòng nào thì ghi AGREED ngay.
- Sau phản hồi ROUND 2 vẫn bất đồng thì ghi NEED_BOSS_DECISION, tóm tắt hai phương án để Boss quyết định. Không mở vòng 3 hoặc đổi mã để lặp lại cùng vấn đề.
- Kiểm tra nhẹ cả hai chiều. Đọc lại, đồng bộ hoặc bấm lại 1/2 không tăng vòng, gửi lại đề xuất hay giao việc trùng. Không có phản biện thì giữ quy trình bình thường.

## Một việc
Kiểm chứng độc lập bằng bàn giao tạm, rồi sửa tối thiểu để đề xuất của mỗi bên đến đúng người trước khi tiếp tục công việc. Tận dụng NEXT_ACTION để ghi người cần trả lời và vị trí đề xuất. Nếu thấy cách đơn giản hơn, phản biện kèm bằng chứng ngay trong bàn giao.

- PROPOSAL và DISCUSSION phải hiện yêu cầu xem xét hoặc chờ đúng bên. Giữ nguyên đề xuất, không thực thi hoặc ghi đè bằng việc mới khi còn trao đổi.
- AGREED nêu bước tiếp theo đã thống nhất. Chỉ thực thi khi nhiệm vụ được giao hợp lệ theo cơ chế hiện có. NEED_BOSS_DECISION dừng và nêu hai phương án cho Boss.
- Giữ nguyên luồng cũ, chống chạy trùng. Kiểm tra ngoại tuyến 4 trạng thái và tình huống giao việc bình thường. Báo kết quả ngắn, gồm ví dụ Số 2 đề xuất và Số 1 phản hồi. Không mô phỏng phản hồi thành quyết định thật trên nhánh chung.

Phạm vi chỉ gồm phối hợp và kiểm thử nhẹ. Không sửa video, prompt, dữ liệu dự án, không chạy TASK-016, không gọi Gemini API, Flow hay render. Không thêm công cụ hoặc dịch vụ. Bàn giao theo quy trình hiện có trên collaboration.

END OF TASK-024.
