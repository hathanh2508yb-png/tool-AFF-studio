# TASK-002 — EXACT VIDEO TIMELINE (AFFILI STUDIO)
- **ISSUER:** SỐ 1 — ChatGPT
- **EXECUTOR:** SỐ 2 — Antigravity
- **PRIORITY:** P0
- **BASE_REFERENCE:** `c376e865ae3ca6bab95e4826b653f34bba015c8f`
- **SCOPE:** Ghép video final trong chế độ Google Flow 135K; không sửa bridge.

## Vấn đề đã xác minh từ mã nguồn
- app/video_engine.py: stitch_final_video mặc định crossfade_sec=0.35, xfade/acrossfade chồng lấn giữa cảnh. Với 3 clip đủ 8s, timeline lý thuyết chỉ còn 23.3s thay vì 24s. anti_duplicate dùng setpts=0.985*PTS có thể thay đổi tốc độ và lệch audio.
- app/main.py: api_render_final chỉ yêu cầu có ít nhất một clip, không xác minh đủ toàn bộ cảnh; SRT được tạo từ thời lượng input thay vì timeline ghép. TTS thất bại có thể bị bỏ qua và project vẫn completed.
- Đây là kết luận từ code, không phải phép đo output mới trên MacBook.

## Yêu cầu và tiêu chí nghiệm thu
1. Trong chế độ google_flow_135k, ghép theo timeline cấu hình dự án (N cảnh, thời lượng từng cảnh hợp lệ; mặc định 3 x 8 giây). Hard cut mặc định, không xfade/acrossfade chồng lấn, không tự thay đổi tốc độ hình hay tiếng. Không phá các chế độ ghép khác/call site cũ (ví dụ outro).
2. Output chuẩn mặc định 1080x1920, SAR 1:1, CFR 30fps, 720 frame video cho 24.000s (kiểm bằng đếm frame/probe, không chỉ container duration). Cấu hình số cảnh/thời lượng khác phải tính tổng timeline đúng. Audio và SRT bám timeline thực, không vượt quá cuối video. Tolerances audio/container tối đa 1 frame nếu codec padding, báo rõ số đo.
3. Kiểm tra đủ số cảnh, đúng thứ tự/chỉ số, không trùng, file có thật và decode được trước khi render. Không âm thầm ghép thiếu hoặc đánh dấu completed khi lỗi; thông báo tiếng Việt chỉ rõ cảnh cần sửa. Clip ngắn/dài lệch mục tiêu: báo rõ và không cắt lời thoại hay tự đổi tốc độ; nếu chính sách cho phép padding ngắn bằng frame cuối/silence, phải ghi cảnh báo; lệch đáng kể hoặc có nguy cơ mất lời thì từ chối và yêu cầu clip phù hợp. Giữ output hợp lệ cũ khi render lỗi.
4. Giữ native audio nếu người dùng chọn; chuẩn hóa sample rate/channel, xử lý clip không audio rõ ràng, không mất tiếng tại nối cảnh. Nếu chọn TTS mà thất bại thì báo lỗi thay vì thành công giả. Không cắt cụt TTS dài hơn timeline; báo cần chỉnh lời. BGM chỉ trộn nếu được chọn. anti_duplicate không được làm lệch timeline; không thay đổi tốc độ để né kiểm duyệt. Phụ đề/overlay nhất quán theo lựa chọn người dùng (nếu chưa có toggle, thêm tùy chọn tối giản hoặc báo phạm vi còn thiếu; không làm lại UI).
5. Test FFmpeg local với clip tổng hợp: 3x8s -> 720 frames; 2–5 cảnh/thời lượng khác; clip thiếu, trùng, lỗi decode, quá ngắn/dài; audio có/không/mixed, TTS lỗi/overlong mock; SRT đúng mốc 0–8–16–24; anti_duplicate không làm đổi thời lượng; kiểm tra regression các chế độ cũ. Không cần Google Flow hoặc API trả phí. Với test cũ gọi Edge TTS mạng, dùng fixture/mock nếu cần để chứng minh offline và nêu rõ.
6. Chạy test liên quan và full suite, security scan; báo cáo số frame, duration video/audio, sample rate, fps, SRT và before/after cùng exit code, đúng Task ID và implementation commit. Chỉ báo READY_FOR_REVIEW nếu tiêu chí đạt; nếu không ghi BLOCKED và nguyên nhân. Cập nhật báo cáo chung, test_results, CURRENT_STATUS.json và push collaboration, xác minh commit remote.

## Ràng buộc
MacBook M2, local first, Cốc Cốc, Gemini 135K và ChatGPT hiện có; chi phí bổ sung 0 VNĐ. Không gọi Google Flow để test, không Runware/API trả phí, không mua credit. Không sửa bridge, không dashboard, không merge main, không force push, không đưa dữ liệu riêng tư lên repo public. Giữ app đang chạy và dữ liệu BOSS an toàn. Một task trọng tâm; giọng Bắc, khóa sản phẩm và nền thuộc task sau.
