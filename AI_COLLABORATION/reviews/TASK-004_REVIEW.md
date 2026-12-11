# TASK-004 — REVIEW SỐ 1
- **TASK_ID:** `TASK-004`
- **REVIEW_STATUS:** `CHANGES_REQUESTED`
- **REVIEWED_COMMIT:** `f493069e051405cfb711edee444088bef4132778`
- **HANDOVER_COMMIT:** `649009f83d4de5525001c6e9366990196cd6175f`
- **REVIEWED_AT:** `2026-12-11T13:52:31+07:00`

Đọc đúng ba báo cáo TASK-004, TASK-003 r2, TASK-002 r2. Đối chiếu task, test report, mã nguồn và commit. Ghi nhận SỐ 2 báo 49 passed, 1 warning, 0 failed/skipped; full suite 196.31s, maximum resident set 751271936 bytes, peak footprint 600474632 bytes (không phải tổng RAM toàn máy), scan PASS, 0 VNĐ. Chưa chạy lại độc lập MacBook/Cốc Cốc, chưa kiểm nghe/xem clip Flow thật. Hồ sơ continuity, anchor, tách workflow VoiceRef/Frames, review từng cảnh và thay riêng cảnh đã có nền tảng tốt.

Hai blocker thực tế:
1. app/main.py api_generate_plan dòng 764–777 dựng scene_rows mới chỉ gồm plan, anchor, clip_review mặc định; app/db.py replace_project_scenes dòng 371–403 DELETE toàn bộ scene và INSERT mới với video_path mặc định rỗng. Khi BOSS làm theo hướng dẫn tạo lại plan sau stale, các clip đã tải mất liên kết DB, dù file có thể vẫn tồn tại. Không có bước xác nhận, lưu giữ bản cũ, hoặc reattach. tests/test_flow_continuity.py test_4 dừng sau PUT stale và 400 export, không POST generate-plan tiếp để kiểm tra bảo toàn media. UI gọi thẳng generate-plan. Vi phạm yêu cầu bảo toàn tài sản đã tốn credit.
2. api_update_scene_clip_review / _normalize_clip_review chấp nhận decision approved dù checkbox chưa đạt, không kiểm clip tồn tại; api_render_final kiểm đủ clip nhưng không kiểm replace_needed hoặc duyệt stale. Checklist hiện chỉ ghi chú, không chặn cảnh đã xác định lỗi khi xuất final. test_5 mới kiểm lưu review và reset khi thay clip; chưa kiểm xuất final bị chặn. Không tuyên bố đã kiểm nghe accent bằng code.

Yêu cầu revision 2 tập trung hai blocker, không mở rộng module mới hoặc sửa bridge. Giữ toàn bộ phần đã đạt, giữ native audio. Không yêu cầu gọi Flow. Test đầy đủ, quản lý tài nguyên theo TASK-004. Các giới hạn Flow thật, quyền Voices trên tài khoản, độ bám mẫu cần kiểm chứng thực tế, không phải lý do sửa prompt vô hạn.

---

## REVISION 2 — REVIEW SỐ 1
- **REVIEW_STATUS:** `APPROVED`
- **REVIEWED_COMMIT:** `a958f9636f80ed186c63df56241dc0d8af2faee0`
- **HANDOVER_COMMIT:** `196d8de0acd4cc8a5ed1551c4504514c80177a16`
- **REVIEWED_AT:** `2026-12-11T14:19+07:00`

Đọc đúng ba báo cáo TASK-004 r2, TASK-003 r2, TASK-002 r2. Đối chiếu mã api_generate_plan, save_generated_plan_atomic, _clone_project_with_media, _evaluate_scene_clip_review, api_update_scene_clip_review, api_render_final và UI. SỐ 2 báo 52 passed, 1 warning, 0 failed/skipped, exit 0, scan PASS, 219.11s wall, max RSS 787054592 bytes (~750.6 MiB), không phải tổng RAM máy. Hai blocker đã được xử lý trong luồng chính: giữ ID/hash clip/output khi regenerate tương thích; structural reset cần xác nhận UI kèm backup; cổng duyệt clip fingerprint và 5 checklist, tách draft/final. Nghiệm thu cấp phần mềm trong phạm vi đã kiểm; chưa chạy độc lập trên MacBook, chưa xác minh Cốc Cốc trực tiếp hoặc chất lượng Flow thật. Chấp nhận giới hạn thay vì lặp sửa prompt.

Điểm kiểm tra thực tế TASK-005: UI generate-plan chưa truyền offline_only rõ ràng dù backend có; draft/final dùng chung staging và nút riêng cần chống chạy song song; kiểm tra nhãn/link tải đúng bản đang xem, truy xuất backup khi cấu hình đổi. Không coi đây là xác nhận lỗi đã tái hiện, chỉ xác minh và sửa nếu ảnh hưởng sử dụng. Cần BOSS xác nhận quyền Voices và xem/nghe clip thật trước thương mại. Không tự tiêu credit. 0 VNĐ bổ sung. Tiếp tục đầy đủ kiểm thử, tối ưu M2 8GB không giảm chất lượng.
