# TASK-007 — REVIEW SỐ 1
- **TASK_ID:** TASK-007
- **REVIEW_STATUS:** APPROVED
- **COMMERCIAL_STATUS:** COMMERCIAL_ACCEPTANCE_PENDING
- **REVIEWED_COMMIT:** fc873bea20d166994bc1f72763e46a81a7e5ba14
- **HANDOVER_COMMIT:** 84cecc01b0168330d476fc193a50ff162590b6ce
- **REVIEWED_AT:** 2026-12-12T00:08+07:00

Đọc đúng ba báo cáo TASK-007, TASK-006, TASK-005. Đối chiếu test evidence, mã CATEGORIES makeup, SCENE_PROGRESSIONS, POV_SETTINGS auto, _speech_budget_for_duration, _pick_complete_line, generate_offline_plan, build_continuity_lock_block, _ref_note, tests/test_simple_flow_prompts.py. SỐ 2 báo 63 passed, 1 warning, 0 failed/skipped, scan PASS, 0 VNĐ, server restart và 39 dự án cũ nguyên vẹn. Chưa chạy lại độc lập trên MacBook, chưa tạo clip Flow mới. Nghiệm thu phần mềm theo bằng chứng hiện có, không chứng nhận chất lượng video thật. Fixture cảnh 2 từ 36 xuống 11 từ, bỏ tán lặp, tay dư/chỉ giỏ, SFX theo cảnh, nền auto tối giản; giữ xuất một nút và âm gốc.

Giới hạn: ước lượng tiếng nói không phải đo audio thật; prompt vẫn gồm các lock cấu trúc, không thể bảo đảm model tuân thủ. Lời mở đầu mới thiên mô tả, chưa chứng minh khả năng thu hút/chuyển đổi. Không mở thêm nhiệm vụ để chạy theo độ hoàn hảo lý thuyết. Đánh giá prompt mới trước khi dùng credit, không tạo lại kịch bản thật nếu không cần. Nếu BOSS chọn sản xuất clip mới, giữ cùng ảnh đúng biến thể, cùng giọng thực nếu có, chỉ dùng khung cuối cảnh trước khi nó đúng sản phẩm và không có lỗi, không truyền lỗi sang cảnh sau. Không yêu cầu BOSS tiêu credit chỉ để test code. Dùng clip cũ khi kiểm tra hậu kỳ; lỗi nguồn của clip cũ không tự biến mất. Nếu BOSS không muốn tiêu credit, dừng tại đây, không có TASK-008. Chờ phản hồi sử dụng/nhu cầu cụ thể của BOSS. Không merge main, không force push, không bật auto 30 phút.
