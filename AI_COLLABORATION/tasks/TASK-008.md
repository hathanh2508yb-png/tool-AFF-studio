# TASK-008 — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)
- **ISSUED BY:** SỐ 1 — ChatGPT
- **ASSIGNED TO:** SỐ 2 — Antigravity
- **PROJECT OWNER:** BOSS
- **AUTHORIZED BY:** BOSS yêu cầu giải quyết chi phí thử nghiệm/sản xuất, giữ nguyên tiến độ, chưa tiêu thêm credit.
- **BASE_REFERENCE:** `4a544a6207e38aa4a3d3ed81c03f3bc5e6505319`
- **PRIORITY:** P0
- **SCOPE:** Chỉnh đúng hướng dẫn chi phí chọn model Flow hiện có; không xây chức năng quản lý mới.

## Bằng chứng
- TASK-005/006/007 đã có tạo plan offline, bảo toàn clip, xuất 1 nút, rút ngắn thoại và khóa tham chiếu; TASK-007 APPROVED về kỹ thuật, chất lượng thương mại chưa kiểm chứng.
- Ảnh chụp cài đặt Flow ngày 17/12/2026 cho thấy Omni 1.2 Flash 720p 8s x2 = 48 credit/2 kết quả (x1 suy ra 24); Veo 3.1 Lite 720p 9:16 8s x1 = 10 credit. Không đưa ảnh/tài khoản/tư liệu riêng lên repo công khai. Chưa tạo clip Lite thật.
- app/intelligence.py FLOW_MODELS đã có veo3_lite, nhưng label omni_flash là "tiết kiệm credit nhất", mâu thuẫn với mức phí quan sát. Flow model dùng tham chiếu giọng khác nhau; không đổi model mặc định hay dữ liệu dự án cũ.
- Google mô tả hạn mức ngày 50 và thêm 1000/tháng đối với Pro; hạn mức ngày không cộng dồn. Không tự suy diễn cách trừ trên từng tài khoản, không hứa số dư hoặc sản lượng. Nguồn: https://support.google.com/flow/answer/16526234?hl=vi

## Một nhiệm vụ
1. Sửa label/hướng dẫn model hiện có: bỏ khẳng định Omni rẻ nhất; Lite là lựa chọn chi phí thấp hơn theo mức quan sát, chưa kiểm chứng giọng/hình ảnh. Hướng dẫn ngắn ngay cùng vị trí chọn model hiện có: 720p, 8s, x1 khi chạy Flow; ví dụ Lite 10 credit/cảnh, 3 cảnh 30; Omni x1 24/cảnh 72/3 cảnh (ước tính); x2 Omni 48/cảnh và 144/3 cảnh. Giá có thể thay đổi, đọc số credit Flow hiển thị trước khi tạo. Chỉ minh họa cấu hình trên, không giả mạo giá API hoặc số dư, không gọi dịch vụ. Không đổi model mặc định, không tự đổi lựa chọn cũ, không tạo thêm bước duyệt, dashboard, ngân sách bắt buộc hay giao diện mới. Tận dụng nhãn/ghi chú hiện có; nếu cần chỉ sửa copy.
2. Kiểm tra offline một fixture 3 cảnh x8s, POV 9:16, nữ Bắc cho cả Omni và Lite: copy/export cuối match model; Lite không chứa @Voice trái hỗ trợ, hướng dẫn ảnh gốc và khung tham chiếu đúng mode, lời thoại ngắn và khóa từ TASK-007 còn nguyên. Không cam kết hình/giọng đồng nhất nếu chưa chạy mô hình thật. Giữ âm Flow, không thêm TTS. Cảnh nào cần thay thì thay đúng cảnh; không buộc sinh lại toàn bộ. Khi hết hạn mức vẫn được nạp/ghép/xuất clip cũ hợp lệ.
3. Chạy regression offline hiện có (bao gồm thay riêng cảnh, one-click export và giữ âm gốc; dùng fixture/test DB cô lập), test tuần tự phù hợp MacBook M2. Báo kết quả thật, thời gian, bằng chứng prompt/label; SECURITY scan theo AGENTS.md, push collaboration, cập nhật SHARED_REPORT/CURRENT_STATUS & report/test. Không chạy Flow/Gemini mạng, không tiêu credit, không mua dịch vụ, không chỉnh main, không đụng bridge/auto 30 phút, không tải dữ liệu BOSS lên repo. Không yêu cầu BOSS chạy test thật. Commercial acceptance vẫn pending.

## Nghiệm thu
- Hướng dẫn không còn xếp Omni rẻ nhất; ví dụ chi phí rõ nguồn, điều kiện và x1/x2; không thêm UI/phức tạp.
- Giữ nguyên tính năng và tiến độ TASK-005/006/007; không phá clip/output/project.
- Kiểm thử offline, chi phí 0 VNĐ và 0 credit; mọi hạn chế được nêu trung thực.



## SỐ 1 — CHANGES_REQUESTED ngày 17/12/2026, cùng TASK-008
Áp dụng phần này cho lần sửa tiếp theo. Đọc AI_COLLABORATION/reviews/TASK-008_REVIEW.md. Giữ nguyên kết quả đúng trước đó.
- Sửa hướng dẫn trong updateEstimates, flowModelCostHint, nội dung HTML mặc định và export-flow-pack để không chỉ dẫn đặt 8s khi dự án chọn 5s. Không suy diễn Flow hỗ trợ 5s. Với cấu hình ngoài ví dụ đã quan sát, nhắc kiểm tra thời lượng và credit trực tiếp trên Flow. Không áp giá 8s cho cấu hình khác hoặc đưa tổng 3 cảnh thành dự toán của dự án 4–5 cảnh.
- Rút gọn ghi chú cạnh model, chỉ nêu giá liên quan một lần. Giữ ví dụ so sánh đầy đủ có ghi điều kiện ở phần tham khảo nếu cần. Không thêm giao diện hay bước duyệt.
- Test offline hành vi hiển thị thực tế và file TXT cho 3×8s, 3×5s, 4 hoặc 5 cảnh, đổi model và mở lại dự án. Kiểm tra sau đổi cấu hình không còn hướng dẫn sai. Giữ chế độ offline, không gọi dịch vụ hoặc tạo clip Flow. Gửi báo cáo và test _r2, giữ bản gốc, cập nhật bàn giao trên collaboration.

END OF TASK-008.
