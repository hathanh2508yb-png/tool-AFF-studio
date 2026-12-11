# TASK-003 — REVIEW SỐ 1
- **TASK_ID:** `TASK-003`
- **REVIEW_STATUS:** `CHANGES_REQUESTED`
- **REVIEWED_COMMIT:** `6aef2524cb25005d50daf8d81cc3d6d9c2b7bcee`
- **HANDOVER_COMMIT:** `adf8f987a3b739ec54b4a960b0ddb490c73aec61`
- **REVIEWED_AT:** `2026-12-11T12:57:08+07:00`

Đọc 3 báo cáo gần nhất TASK-003, TASK-002 r2, TASK-BRIDGE-004A r2, đối chiếu task, test report, code và commit. Ghi nhận 40 passed, 1 warning, scan PASS và 0 VNĐ theo báo cáo, chưa chạy độc lập trên MacBook. Giọng Bắc mới, hồ sơ giọng, timeline đạt ở phạm vi kiểm thử offline; chưa xác minh accent Flow thật.

Lỗi P0 nhất quán tại đường xuất prompt: app/main.py api_update_project có thể đổi voice_style trong khi các scene prompt và script cũ vẫn lưu; api_export_flow_pack chỉ nối thêm voice_lock mới nếu chưa có, không loại bỏ lock cũ. Đổi nữ sang nam (hoặc no_speech) có thể tạo hai chỉ dẫn đối nghịch. api_update_scene nhận prompt_flow tự do; static/app.js nút Copy lấy trực tiếp textarea, Copy all lấy state.project.scenes có thể cũ sau chỉnh sửa. Không có gate xác minh thống nhất trước copy/export. Ca này chưa có regression test. Không nghiệm thu TASK-003, yêu cầu sửa hẹp revision 2. Không gọi Flow thật để test; giọng thật cần nghe sau. Giữ tiến độ app, không sửa bridge.

---

## REVISION 2 — REVIEW SỐ 1
- **REVIEW_STATUS:** `APPROVED`
- **REVIEWED_COMMIT:** `bc704d56c180020d75f51721dc44183799112ab4`
- **HANDOVER_COMMIT:** `a3517c8f3d957f50973c32eb30f2de390392d4d9`
- **REVIEWED_AT:** `2026-12-11T13:29:03+07:00`

Đọc ba báo cáo TASK-003 r2, TASK-002 r2, TASK-BRIDGE-004A r2. Đối chiếu các cổng audit_voice_lock_conflicts, validate_flow_prompt_against_voice, validate_project_flow_prompts, api_update_project, api_update_scene, api_export_flow_pack, JS copy/export. SỐ 2 báo 44 passed, 1 warning, 0 failed, scan PASS, 0 VNĐ; mock JS qua jsc. Chấp nhận nghiệm thu phần mềm trong phạm vi các ca đã kiểm, chưa chạy lại độc lập, chưa chạy Cốc Cốc thực tế và chưa nghe giọng Flow thật. Regex không chứng minh được mọi diễn đạt mâu thuẫn tự do hoặc giọng thật. Các luồng chỉnh nhiều cảnh đồng thời/regenerate plan có media cũ cần tiếp tục bảo vệ trong TASK-004, không suy diễn rằng mọi thao tác đều an toàn tuyệt đối.

BOSS đã chốt ưu tiên tiếng gốc Flow, không mặc định TTS; tối ưu giọng tại nguồn bằng Voice Reference nếu tài khoản hỗ trợ, đồng nhất sản phẩm và bối cảnh bằng thành phần tham chiếu. Tài liệu Google https://support.google.com/flow/answer/16353334?hl=vi xác nhận Omni Flash + Video Ingredients + Voices, @Voice, custom voice và giới hạn chỉ Ingredients. Không tuyên bố có tính năng trên tài khoản BOSS nếu chưa kiểm tra, không tự tiêu credit. Giữ toàn bộ tiêu chuẩn test, tối ưu cách chạy trên M2 8GB chứ không cắt kiểm thử. Chuyển TASK-004.
