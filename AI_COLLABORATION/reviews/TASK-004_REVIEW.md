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
