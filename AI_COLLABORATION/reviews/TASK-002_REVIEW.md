# TASK-002 — REVIEW (SỐ 1)
- **TASK_ID:** `TASK-002`
- **REVIEW_STATUS:** `CHANGES_REQUESTED`
- **REVIEWED_COMMIT:** `45e702b097004972cb6edca4a390351258095704`
- **HANDOVER_COMMIT:** `b65fb379b993cf623a3c4e0698941aa76091ee6f`
- **REVIEWED_AT:** `2026-12-11T12:21:20+07:00`

## Kết quả
Đọc đúng ba báo cáo: TASK-002, TASK-BRIDGE-004A r2, TASK-BRIDGE-004 r2. Đối chiếu task, test evidence, code và commit bàn giao. SỐ 2 báo cáo 720 frames/24s, 1080x1920, 30fps, SAR 1:1, audio 44100Hz stereo, 32 passed/1 warning, scan PASS, 0 VNĐ. Chưa chạy lại test độc lập. Hard cut, kiểm đủ cảnh, SRT và lỗi TTS đã được cải thiện.

## Một lỗi P0 còn lại: nguy cơ cắt lời thoại cuối
- app/video_engine.py: validate_timeline_segments() (khoảng dòng 259–300) chấp nhận clip dư đến OVERLONG_TOLERANCE_SEC (0.35s) và chỉ cảnh báo cắt đuôi; không xác minh âm thanh ở phần đuôi, cũng không kiểm tra độc lập audio_duration_sec với target. _stitch_exact_timeline() dùng atrim=end_sample nên clip 8.2s có lời ở 8.0–8.2s, hoặc hình 8s nhưng audio dài hơn, có thể bị mất lời. Đây là lỗi suy ra từ code, chưa đo ca này trên MacBook.
- _mix_final_audio_and_mux() và api_render_final() cho TTS vượt 0.05s rồi clamp về timeline; không bảo đảm phần vượt chỉ là codec padding.
- Test hiện có chỉ thử clip quá dài rõ rệt và TTS dài 12s cho timeline 10s, chưa thử ca cận biên có tín hiệu ở đuôi.

Không duyệt APPROVED trước khi giải quyết đúng tiêu chí không cắt lời. Giữ TASK-002, yêu cầu revision 2 nhỏ, không mở task mới. Chuyển sang giọng Bắc sau khi chốt; không sửa bridge.
