# TASK-005 — REVIEW SỐ 1
- **TASK_ID:** TASK-005
- **REVIEW_STATUS:** APPROVED
- **COMMERCIAL_STATUS:** COMMERCIAL_ACCEPTANCE_PENDING
- **REVIEWED_COMMIT:** 0ddf36bdb4c940ab4f98858e4fb62eb1f931921b
- **HANDOVER_COMMIT:** 2988182a2020075878f5538bcd49cbe513406d93
- **REVIEWED_AT:** 2026-12-11T21:28+07:00

SỐ 1 đọc đúng ba báo cáo TASK-005, TASK-004 r2, TASK-003 r2, đối chiếu test evidence và các đoạn mã render lock, staging riêng, backup metadata, UI offline_only, preview draft/final và test mới. SỐ 2 báo Cốc Cốc 156 E2E fixture smoke PASS, console_errors=0, js_exceptions=0; full suite 56 passed, 1 warning, 0 failed/skipped, exit 0; 720 frames/24s/1080x1920/30fps; scan PASS, 0 VNĐ bổ sung. Max RSS pytest 748224512 bytes, không phải toàn bộ RAM MacBook. Chưa chạy lại độc lập trên máy BOSS; chưa kiểm chứng Google Flow thật. Phạm vi phần mềm đạt theo bằng chứng hiện có; không chứng nhận chất lượng hình/giọng thật hoặc hiệu quả bán hàng.

## Điểm dừng có chủ đích
BOSS cần kiểm tra Voices trên tài khoản Flow thật và tạo/nạp hoặc dùng lại 3 clip thật cùng sản phẩm. Mở http://127.0.0.1:8788 trên Cốc Cốc, tạo dự án thử riêng, theo checklist trong TASK-005_RESPONSE.md. Dùng cùng ảnh gốc, cùng voice asset thật nếu có; nếu không, prompt-only với khóa giọng và kiểm nghe. Giữ native audio, tắt BGM lúc nghe thử, ghép nháp, kiểm sản phẩm/màu/bao bì/tay/nền/diễn tiến/giọng và lời thoại, chỉ thay cảnh lỗi. Không tự gọi Flow, tiêu credit hay đăng TikTok. Nếu BOSS chưa muốn dùng credit hiện có, dùng clip thật sẵn có hoặc dừng ở bước xác nhận Voices. Không cần Terminal hay cung cấp dữ liệu riêng tư trên GitHub.

Không phát hành TASK-006 khi chưa có phản hồi thực tế; NEXT_TASK_ID=NONE. Không tạo nhiệm vụ lập trình thừa. Khi BOSS báo kết quả/đính kèm clip hoặc nêu lỗi, SỐ 1 phân tích và giao một nhiệm vụ tiếp theo nếu cần, ưu tiên lỗi thương mại và kịch bản bán hàng; sản xuất hàng loạt sau nghiệm thu. Không merge main, không force push, auto 30 phút vẫn tắt.
