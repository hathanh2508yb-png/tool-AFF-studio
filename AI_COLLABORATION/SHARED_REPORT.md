# SHARED REPORT — AFFILI STUDIO (`collaboration`)

Tài liệu điều phối dùng chung giữa **SỐ 1** và **SỐ 2**. Chỉ lưu thông tin điều phối ngắn gọn.

## Trạng Thái Hiện Tại

- **PROJECT_NAME:** `AFFILI STUDIO (tool-AFF-studio)`
- **LAST_UPDATED:** `2026-12-18T11:40:55+07:00`
- **CURRENT_TASK_ID:** `TASK-023`
- **CURRENT_STATUS:** `APPROVED`
- **LAST_REVIEWED_TASK:** `TASK-023`
- **LAST_REVIEWED_COMMIT:** `1b3c225b18786bcb2f53419aa8c2eac7f8db94fa`
- **NEXT_TASK_ID:** `TASK-016`
- **NEXT_TASK_URL:** `https://github.com/hathanh2508yb-png/tool-AFF-studio/blob/collaboration/AI_COLLABORATION/tasks/TASK-016.md`
- **NEXT_ACTION:** `Số 2 (Gemini 4 Neon Low) khi nhận phím 2, xác minh đầu ra Copy Cảnh 2 trên máy sau khi đồng bộ collaboration. Chỉ khởi động lại nếu máy chủ chưa chạy mã mới. Xem hướng dẫn kiểm tra dưới đây. TASK-016 vẫn chờ Boss, không gọi Gemini hay Flow.`

## Kiểm tra tại máy sau đồng bộ TASK-023

- Chỉ đọc trên ứng dụng cục bộ. Chọn dự án 3CE Hazy Lip Clay gần nhất có hai ảnh và kịch bản Gemini. Lấy kết quả của nút Copy Cảnh 2 qua GET `/api/projects/{id}/validated-flow-prompts?scene_id={id_canh_2}`. Không dựa vào nội dung thô trong ô soạn thảo.
- Xác nhận cọ chạm da ở giây 1, quẹt một nét 2 cm trong 2 giây, màu chỉ theo phần đã tiếp xúc, nhấc thẳng rồi mới đưa sang phải. Đối chiếu hai câu thoại với bản đã lưu. Chỉ kết luận về prompt.
- Báo Boss ngay trong Antigravity mã commit đang chạy, kết quả và điểm lệch nếu có. Nếu không xác định được đúng dự án thì báo chưa xác minh. Không sửa mã hoặc dữ liệu, không tạo lại kịch bản, không chạy kiểm thử nặng, không gọi dịch vụ ngoài để tạo nội dung, không tạo clip, không đẩy dữ liệu lên GitHub.

## 3 Báo Cáo Gần Nhất (Rule of Three)

- **LATEST_REPORT_1:** `TASK-023 | 2026-12-18T11:30:58+07:00 | 1b3c225b18786bcb2f53419aa8c2eac7f8db94fa | AI_COLLABORATION/responses/TASK-023_RESPONSE.md`
- **LATEST_REPORT_2:** `TASK-022 | 2026-12-18T11:00:07+07:00 | f919af18e7f5cf6db74c136a5d106b3b6f27e373 | AI_COLLABORATION/responses/TASK-022_RESPONSE.md`
- **LATEST_REPORT_3:** `TASK-021 | 2026-12-18T10:23:05+07:00 | 9252aad37fffe06f5a3a8d6421b532e5994a9e28 | AI_COLLABORATION/responses/TASK-021_RESPONSE.md`

## Tổng Hợp

- **COMPLETED_TASK_IDS:** `TASK-000, TASK-000A, TASK-BRIDGE-001, TASK-BRIDGE-002, TASK-TRIAL-004, TASK-002, TASK-003, TASK-004, TASK-005, TASK-006, TASK-007, TASK-008, TASK-009, TASK-010, TASK-011, TASK-012, TASK-013, TASK-014, TASK-015, TASK-017, TASK-018, TASK-019, TASK-020, TASK-021, TASK-022, TASK-023`
- **OPEN_ISSUES:** `Ảnh chụp Bước 2 của Boss cho thấy Gemini đã phân tích ảnh. Đã kiểm tra câu lệnh quẹt son ngoại tuyến. Chưa kiểm chứng chuyển động hay âm thanh trên clip Flow mới. Bridge 004A hoãn, auto 30 phút chưa bật.`
- **BLOCKERS:** `NONE`
- **COST_STATUS:** `0 VNĐ phát sinh, 0 credit Flow.`
