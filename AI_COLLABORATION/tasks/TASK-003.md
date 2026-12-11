# TASK-003 — NORTHERN VIETNAMESE VOICE CONSISTENCY
- **ISSUER:** SỐ 1 — ChatGPT
- **EXECUTOR:** SỐ 2 — Antigravity
- **PRIORITY:** P0
- **BASE_REFERENCE:** `f25febbd82402b131af956fd589659d5d58230c2`
- **SCOPE:** Nhất quán giọng miền Bắc trong kịch bản, prompt Google Flow và xuất video AFFILI STUDIO.

## Vấn đề đã xác minh
- app/intelligence.py VOICE_STYLES hiện chỉ yêu cầu clear Vietnamese, chưa xác định phương ngữ; male_south là khóa cũ. _build_flow_pov_prompt không khóa cùng người nói giữa cảnh.
- app/providers.py generate_plan_with_gemini có thể thay toàn bộ prompt_flow và lời thoại mà không giữ khóa giọng đã chọn; có nguy cơ mất cả khóa nền/sản phẩm hiện có.
- Chế độ giữ âm thanh clip không thể tự chứng minh vùng giọng từ metadata; Edge TTS voice ID không tự chứng minh giọng Bắc. Không quảng cáo khóa giọng 100% chỉ dựa trên prompt.

## Yêu cầu
1. Mặc định dự án mới Google Flow 135K dùng giọng nữ miền Bắc tự nhiên, rõ, thân thiện review bán hàng; có lựa chọn nam miền Bắc, ASMR/không lời theo nhu cầu. Một hồ sơ giọng xuyên suốt 2–5 cảnh (giới tính, phương ngữ Bắc, người nói, nhịp, âm sắc, cách xưng hô). Giữ tương thích ID/lựa chọn dự án cũ; không âm thầm đổi dự án đã lưu, không đổi giọng giữa cảnh. UI tối giản, tiếng Việt.
2. Cùng một khối khóa giọng xác định bằng code được đưa vào prompt mỗi cảnh có lời, kể cả offline, Gemini refinement và export Flow pack; kiểm tra và áp lại sau Gemini, không cho nội dung trả về xóa/đổi lock hoặc đưa lời thoại mâu thuẫn. Nếu đầu ra không hợp lệ, fallback offline an toàn. Giữ nguyên các khóa hình ảnh/sản phẩm/bối cảnh hiện có. No-speech không chứa chỉ dẫn thoại mâu thuẫn. Không hứa Flow thực hiện đúng 100%.
3. Lời thoại miền Bắc tự nhiên, câu ngắn vừa 4–10s tùy cảnh, đọc giá/đơn vị rõ, không thêm công dụng/giảm giá không có căn cứ. Giữ tên sản phẩm/thương hiệu/giá người dùng. Có cảnh báo độ dài lời thoại dựa trên ước tính, không giả định ước tính là đo audio thật. Giữ TASK-002 timeline; không tăng tốc/cắt thoại để ép thời lượng.
4. Giữ giọng gốc clip nếu BOSS chọn. Với giọng Flow chưa đúng, hướng dẫn kiểm tra nghe từng cảnh trước khi xuất, có lựa chọn thay clip hoặc dùng một giọng đọc nhất quán (TTS hiện có hoặc file giọng đọc phù hợp nếu đã hỗ trợ). Không tự chuyển TTS hoặc xóa tiếng gốc; chỉ theo lựa chọn rõ ràng của BOSS. Không gọi dịch vụ trả phí mới. Tên giọng Edge hiện có chỉ gắn nhãn Bắc nếu có bằng chứng đáng tin cậy/kiểm nghe; nếu chưa xác minh ghi rõ. Không gọi nhận diện giọng trả phí, không dùng heuristic giả chứng nhận phương ngữ. Không thay đổi cơ chế ghép đã nghiệm thu.
5. Test offline 2–5 cảnh, nhiều nhóm sản phẩm, giọng nữ/nam Bắc, lựa chọn cũ, no-speech, giá dài, Gemini mock trả prompt thiếu hoặc trái lock, export flow pack, reload dự án, kiểm tra không đổi giọng/khóa nền, regression timeline 720 frames/24s. Mock TTS, không gọi Google Flow, Gemini API trả phí hoặc Edge mạng trong test. Báo rõ phần chỉ xác minh prompt, phần cần người nghe xác minh trên clip thật; không báo đã xác minh accent thực nếu chưa nghe. 
6. Chạy test liên quan + full suite + security scan local, ghi exit code, commit, giới hạn, response/test evidence đúng giao thức; cập nhật SHARED_REPORT.md và CURRENT_STATUS.json; push collaboration và xác minh remote.

## Ràng buộc
Một nhiệm vụ duy nhất. MacBook M2, Cốc Cốc, gói Gemini 135K và ChatGPT sẵn có, chi phí bổ sung 0 VNĐ. Không phát sinh credit/Cloud Billing, không tự chạy Flow, không dashboard, không sửa bridge, không force push, không merge main, không bật tự động 30 phút. Không đưa dữ liệu khách hàng/ảnh riêng tư lên repo public. Sau nhiệm vụ này mới tập trung khóa sản phẩm/bối cảnh.

---

## REVISION 2 — KHÓA GIỌNG NHẤT QUÁN TẠI COPY / EXPORT (CHANGES_REQUESTED)

Chỉ sửa một vấn đề: bảo đảm mọi prompt thực tế gửi ra Google Flow có đúng một hồ sơ giọng hiện hành, kể cả khi sửa dự án/scene sau khi tạo plan. Không làm lại UI hoặc mở rộng sang nhiệm vụ khác.

1. Tạo nguồn kiểm tra chuẩn dùng chung phía backend: phát hiện stale plan khi đổi voice_style (hoặc trạng thái no_speech), lock cũ/trùng/mâu thuẫn, speaker ID sai kể cả cùng giới tính/phương ngữ, thiếu thoại hoặc có thoại trong no_speech. Không chỉ append lock mới vào prompt cũ; nếu không thể sửa chắc chắn thì từ chối và hướng dẫn tạo lại plan offline hoặc sửa đúng prompt. Giữ dữ liệu clip/ảnh/output cũ, không tự xóa scene hay đổi giọng khi lưu dự án; không tự gọi Gemini/Flow. Tránh thay đổi ngầm lựa chọn legacy. Không tuyên bố kiểm tra prompt là xác nhận accent thật.
2. Áp dụng cùng gate cho copy từng cảnh, copy tất cả, export Flow pack và đường lưu prompt chỉnh tay; đồng bộ state sau khi lưu và chờ request hoàn tất trước copy. Không xuất prompt chứa lock cũ + mới hoặc nội dung trái hồ sơ. Các lỗi báo tiếng Việt rõ ràng, không clipboard thành công giả. Có thể dùng endpoint lấy prompt đã xác thực; không thêm dashboard. Nếu người dùng thay giọng khi đã có clip, cảnh báo phải nghe/đổi clip; giữ audio gốc nếu chọn. Giữ no_speech không thoại; đồng bộ lời thoại chuẩn/ước lượng khi sửa prompt, không để lời tổng hợp trái cảnh.
3. Test offline: tạo nữ Bắc -> đổi nam Bắc và no_speech sau khi plan; reload legacy, sửa prompt tay bỏ lock/thêm sai speaker; mock Gemini đưa lock khác cùng giới/phương ngữ; copy lẻ/copy all/export không có hai lock, không xuất stale text; no_speech không chứa chỉ dẫn thoại trái; dữ liệu/media cũ không mất. Kiểm thử hành vi UI thực hoặc test JS với mock clipboard/API, ghi rõ phạm vi. Regression TASK-002 timeline và full suite. Giữ khóa sản phẩm/nền hiện có; không tự tạo clip mới. 
4. Báo cáo r2, test evidence r2, exit code, commit triển khai, security scan, cập nhật SHARED_REPORT.md/CURRENT_STATUS.json, push collaboration và xác minh remote. Không merge main, không force push, không sửa bridge, không bật 30 phút, không gọi API trả phí, 0 VNĐ bổ sung. Sau khi đạt, chuyển sang khóa sản phẩm/bối cảnh.

END OF TASK-003 REVISION 2.
