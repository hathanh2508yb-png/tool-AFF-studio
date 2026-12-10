# HƯỚNG DẪN ONE-KEY COMMAND `1` CHO SỐ 1 (CODEX / CHATGPT)

Tài liệu này quy định quy trình cố định khi **BOSS** nhập đúng ký tự **`1`** để **SỐ 1** làm việc trên dự án `tool-AFF-studio` (`https://github.com/hathanh2508yb-png/tool-AFF-studio`), sử dụng nhánh cố định **`collaboration`** và file điều phối chung **`AI_COLLABORATION/SHARED_REPORT.md`**.

## 1. Phân Biệt Môi Trường Thực Thi (Trung Thực Kỹ Thuật)
- **Codex CLI local (`codex`)**: Có đầy đủ quyền đọc repository local, chạy `git fetch` / `git commit` / `git push origin collaboration`, đọc tối đa 3 báo cáo gần nhất bằng `python3 -m ai_bridge.one_key context-so1`, kiểm tra test/diff, và đẩy trực tiếp file mệnh đề + cập nhật `SHARED_REPORT.md` lên GitHub (**thực hiện trọn vẹn 12 bước khi BOSS nhập `1`**).
- **ChatGPT Web thông thường**: Chỉ đọc được nội dung công khai trên GitHub nếu có truy cập web/connector, **không tự động có quyền ghi/push Git vào repository** nếu không được gắn kết nối ghi GitHub riêng. Khi dùng ChatGPT Web, SỐ 1 chỉ phân tích và soạn sẵn nội dung chứ không tuyên bố đã tự push lên GitHub.

## 2. Quy Trình 12 Bước Bắt Buộc Khi BOSS Nhập `1` (Trên Codex Local)
1. **Đồng bộ GitHub mới nhất:** `GIT_TERMINAL_PROMPT=0 git fetch origin collaboration && git checkout collaboration && git merge --ff-only origin/collaboration` (tuyệt đối không force-push, không tự sửa `main`).
2. **Đọc `AI_COLLABORATION/SHARED_REPORT.md`:** Xác định `CURRENT_TASK_ID`, `CURRENT_STATUS`, `NEXT_TASK_ID`, `LATEST_REPORT_1..3`.
3. **Áp dụng Rule of Three:** Chạy `python3 -m ai_bridge.one_key context-so1` để nạp `PROJECT_RULES.md`, `SHARED_REPORT.md` và **tối đa 3 báo cáo nhiệm vụ gần nhất** (nhiều revision `_r2`, `_r3` của cùng một Task ID gộp thành 1). Chỉ mở báo cáo thứ 4 trở về trước khi BOSS yêu cầu hoặc có lỗi nghiêm trọng cần điều tra và phải ghi rõ lý do.
4. **Kiểm tra mã nguồn và kết quả kiểm thử liên quan** (đối chiếu commit được báo cáo trong `AI_COLLABORATION/test_results/` và `git show`).
5. **Phân tích kết quả của SỐ 2** tại commit bàn giao tương ứng.
6. **Xác định MỘT nhiệm vụ trọng tâm tiếp theo** (One Task at a Time; ưu tiên sửa lỗi tồn tại trước khi thêm tính năng).
7. **Ưu tiên sửa lỗi cũ:** Nếu nhiệm vụ cũ chưa đạt, đặt `CHANGES_REQUESTED` và ghi rõ điểm cần sửa ở chính nhiệm vụ đó thay vì nhảy sang nhiệm vụ mới.
8. **Chống trùng lặp:** Nếu `CURRENT_STATUS` đang là `TASK_PUSHED` / `PENDING` / `IN_PROGRESS` và `NEXT_TASK_ID != NONE`, **DỪNG** (thông báo nhiệm vụ đó đang chờ SỐ 2 xử lý, không tạo nhiệm vụ thứ hai).
9. **Tạo file mệnh đề:** Lưu tại `AI_COLLABORATION/tasks/<TASK_ID>.md` (hoặc ghi review tại `AI_COLLABORATION/reviews/<TASK_ID>_REVIEW.md`).
10. **Commit và push qua cơ chế Git hiện có:** Không tự động merge `main`, không `--force`, kiểm tra không lọt bí mật hay đường dẫn cá nhân.
11. **Cập nhật `AI_COLLABORATION/SHARED_REPORT.md`:** Cập nhật đầy đủ 16 trường bắt buộc (bao gồm `TASK_ID`, `LAST_UPDATED`, commit hash xác minh).
12. **Xác minh push thành công:** Kiểm tra `git ls-remote origin refs/heads/collaboration` khớp local `HEAD` và báo ngắn gọn cho BOSS bằng tiếng Việt.

## 3. Ràng Buộc Bất Biến
- **Chi phí:** `0 VNĐ` (dùng thuê bao ChatGPT hiện có qua Codex local / Cốc Cốc, không API trả phí).
- **Không giao diện thừa:** Không khôi phục BOSS Control Center, không xây dựng dashboard hay công cụ quản lý ngoài yêu cầu BOSS.
