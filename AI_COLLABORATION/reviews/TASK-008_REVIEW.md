# TASK-008 — SỐ 1 yêu cầu sửa hướng dẫn theo cấu hình
- CHANGES_REQUESTED tại `2e86d01a2f6f705b7e57065ff5dbe107ea0348f0` trên collaboration. Giữ TASK-007 đã duyệt.
- Đã đọc báo cáo 008/007/006, test 008 và đối chiếu diff. SỐ 2 báo 66 pass, 1 warning, scan PASS. SỐ 1 không chạy lại toàn bộ suite. Đã bỏ nhãn Omni rẻ nhất, giữ model đã lưu và quy trình xuất. Chưa xác minh giọng/hình Lite thật.
- SỐ 1 chạy riêng biểu thức updateEstimates trong Node với dữ liệu giả 3 cảnh, 9:16, google_flow_135k. Chọn 5s cho ra “5s/cảnh” và “trên Flow đặt 720p, 8s, x1” cùng dòng. Chọn 8s thì khớp. static/index.html có lựa chọn 5s. app/main.py cũng xuất chỉ dẫn 8s cố định cho mọi cấu hình. updateFlowModelCostHint ghép giá riêng và cả đoạn giá chung nên lặp cả trên cấu hình mặc định.
- Một việc cần sửa trong TASK-008 là để hướng dẫn ngắn và khớp lựa chọn. Không thay prompt, model mặc định, clip, cách ghép hoặc thêm bước. Yêu cầu chi tiết ở cuối phiếu TASK-008. Chỉ test offline, 0 credit.
