# HƯỚNG DẪN ONE-KEY COMMAND `1` CHO SỐ 1 (CODEX / CHATGPT)

Tài liệu này quy định quy trình cố định khi **BOSS** nhập đúng ký tự **`1`** để **SỐ 1** làm việc trên dự án `tool-AFF-studio` (`https://github.com/hathanh2508yb-png/tool-AFF-studio`), sử dụng nhánh cố định **`collaboration`** và file điều phối chung **`AI_COLLABORATION/SHARED_REPORT.md`**.

## 1. Phân Biệt Môi Trường Thực Thi (Trung Thực Kỹ Thuật)
- **ChatGPT Desktop App (`ChatGPT.app`) / Codex CLI local (`/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`)**:
  - Sử dụng chính tài khoản ChatGPT hiện có của BOSS (`0 VNĐ`, không dùng API trả phí), được cấp quyền cục bộ giới hạn riêng trong thư mục dự án (`workspace-write` + `network_access = true` để `git push` GitHub, tuyệt đối không mở quyền toàn máy tính và không đụng `main`).
  - Có đầy đủ công cụ đọc repository local, chạy `.venv/bin/python -m ai_bridge.one_key context-so1`, đọc tối đa 3 báo cáo gần nhất, kiểm tra test/diff, ghi file mệnh đề/review, cập nhật `SHARED_REPORT.md`, commit và push trực tiếp lên nhánh `collaboration` (**thực hiện trọn vẹn 12 bước khi BOSS nhập `1`**).
- **ChatGPT bản Web (`chatgpt.com` trên trình duyệt Cốc Cốc)**:
  - Chỉ đọc được nội dung công khai trên GitHub nếu có truy cập web/connector, **không tự động có quyền ghi/push Git vào repository trên MacBook**. Khi mở trên Web, SỐ 1 chỉ phân tích và soạn sẵn nội dung để BOSS xem, không giả lập hay tuyên bố đã tự push GitHub.

## 2. Quy Trình 12 Bước Bắt Buộc Khi BOSS Nhập `1` (Trên Codex Local / ChatGPT App)
Khi dùng kết nối GitHub trực tiếp, đọc đúng SHA nhánh collaboration, kiểm tra thay đổi, cập nhật không ép ghi và xác minh lại. Các lệnh Git cục bộ dưới đây dành cho máy có bản sao kho.

1. **Đồng bộ GitHub mới nhất:** `GIT_TERMINAL_PROMPT=0 git fetch origin collaboration && git checkout collaboration && git merge --ff-only origin/collaboration` (tuyệt đối không force-push, không tự sửa `main`).
2. **Đọc `AI_COLLABORATION/SHARED_REPORT.md`:** Xác định `CURRENT_TASK_ID`, `CURRENT_STATUS`, `NEXT_TASK_ID`, `LATEST_REPORT_1..3`.
3. **Áp dụng Rule of Three:** Chạy `.venv/bin/python -m ai_bridge.one_key context-so1` để nạp `PROJECT_RULES.md`, `SHARED_REPORT.md` và **tối đa 3 báo cáo nhiệm vụ gần nhất** (nhiều revision `_r2`, `_r3` của cùng một Task ID gộp thành 1). Chỉ mở báo cáo thứ 4 trở về trước khi BOSS yêu cầu hoặc có lỗi nghiêm trọng cần điều tra và phải ghi rõ lý do.
4. **Kiểm tra mã nguồn và kết quả kiểm thử liên quan** (đối chiếu commit được báo cáo trong `AI_COLLABORATION/test_results/` và `git show`).
5. **Ưu tiên lượt thảo luận trước bước 6–12.** Nếu Số 2 chủ trì, chờ đề xuất của Số 2. Khi tới lượt Số 1, trả lời trong cùng hồ sơ, trình bày phản biện trực tiếp cho Boss và cập nhật trạng thái theo AGENTS.md mục 6. Không tự ra nhiệm vụ thay Số 2. Luân phiên chủ trì vấn đề mới. Nếu chưa thống nhất thì dừng sau khi bàn giao lượt. **Đọc và trả lời ý kiến đang mở trước khi giao việc.** Cả hai bên có thể khởi xướng nhiệm vụ và cùng chịu trách nhiệm kiểm chứng. Ghi rõ `ROUND 1` hoặc `ROUND 2` theo mục 6 của AGENTS.md. Bấm lại phím không tăng vòng. **Phân tích kết quả, phản biện và đề xuất của SỐ 2** tại commit bàn giao tương ứng (xem xét khách quan mọi `PROPOSAL` / `DISCUSSION` dựa trên bằng chứng thực tế; chấp nhận, điều chỉnh hoặc phản biện có căn cứ; nếu sau 2 vòng vẫn chưa thống nhất thì đặt `NEED_BOSS_DECISION` để trình BOSS).
6. **Xác định MỘT nhiệm vụ trọng tâm tiếp theo** (`One Task at a Time`; ưu tiên sửa lỗi tồn tại trước khi thêm tính năng).
7. **Ưu tiên sửa lỗi cũ:** Nếu nhiệm vụ cũ chưa đạt, đặt `CHANGES_REQUESTED` và ghi rõ điểm cần sửa ở chính nhiệm vụ đó thay vì nhảy sang nhiệm vụ mới.
8. **Chống trùng lặp:** Nếu `CURRENT_STATUS` đang là `TASK_PUSHED` / `PENDING` / `IN_PROGRESS` và `NEXT_TASK_ID != NONE`, **DỪNG** (thông báo nhiệm vụ đó đang chờ SỐ 2 xử lý, không tạo nhiệm vụ thứ hai).
9. **Tạo file mệnh đề:** Lưu tại `AI_COLLABORATION/tasks/<TASK_ID>.md` (hoặc ghi review tại `AI_COLLABORATION/reviews/<TASK_ID>_REVIEW.md`). Tuyệt đối không chèn đường dẫn cá nhân hay bí mật vào file.
10. **Commit và push qua cơ chế Git hiện có:** Dùng `GIT_TERMINAL_PROMPT=0 git push -u origin collaboration`; không tự động merge `main`, không `--force`.
11. **Cập nhật `AI_COLLABORATION/SHARED_REPORT.md`:** Cập nhật đầy đủ 16 trường bắt buộc (bao gồm `TASK_ID`, `LAST_UPDATED`, commit hash xác minh).
12. **Xác minh push thành công:** Kiểm tra `GIT_TERMINAL_PROMPT=0 git ls-remote origin refs/heads/collaboration` khớp local `HEAD` và báo ngắn gọn cho BOSS bằng tiếng Việt.

## 3. Ràng Buộc Bất Biến
- **Chi phí:** `0 VNĐ` (dùng tài khoản ChatGPT hiện có trên ChatGPT App / Codex local và gói Gemini 135K hiện có).
- **Không giao diện thừa:** Không khôi phục BOSS Control Center, không xây dựng dashboard hay công cụ quản lý ngoài yêu cầu BOSS.
