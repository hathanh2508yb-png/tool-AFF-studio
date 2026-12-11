# TASK-003 — REVIEW SỐ 1
- **TASK_ID:** `TASK-003`
- **REVIEW_STATUS:** `CHANGES_REQUESTED`
- **REVIEWED_COMMIT:** `6aef2524cb25005d50daf8d81cc3d6d9c2b7bcee`
- **HANDOVER_COMMIT:** `adf8f987a3b739ec54b4a960b0ddb490c73aec61`
- **REVIEWED_AT:** `2026-12-11T12:57:08+07:00`

Đọc 3 báo cáo gần nhất TASK-003, TASK-002 r2, TASK-BRIDGE-004A r2, đối chiếu task, test report, code và commit. Ghi nhận 40 passed, 1 warning, scan PASS và 0 VNĐ theo báo cáo, chưa chạy độc lập trên MacBook. Giọng Bắc mới, hồ sơ giọng, timeline đạt ở phạm vi kiểm thử offline; chưa xác minh accent Flow thật.

Lỗi P0 nhất quán tại đường xuất prompt: app/main.py api_update_project có thể đổi voice_style trong khi các scene prompt và script cũ vẫn lưu; api_export_flow_pack chỉ nối thêm voice_lock mới nếu chưa có, không loại bỏ lock cũ. Đổi nữ sang nam (hoặc no_speech) có thể tạo hai chỉ dẫn đối nghịch. api_update_scene nhận prompt_flow tự do; static/app.js nút Copy lấy trực tiếp textarea, Copy all lấy state.project.scenes có thể cũ sau chỉnh sửa. Không có gate xác minh thống nhất trước copy/export. Ca này chưa có regression test. Không nghiệm thu TASK-003, yêu cầu sửa hẹp revision 2. Không gọi Flow thật để test; giọng thật cần nghe sau. Giữ tiến độ app, không sửa bridge.
