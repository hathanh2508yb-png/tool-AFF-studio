# TASK-011_RESPONSE_r2 — GIỮ MÔ TẢ MỞ ĐẦU DO BOSS CHỈNH KHI SAO CHÉP

- **TASK_ID:** `TASK-011`
- **TASK_TITLE:** `GIỮ MÔ TẢ MỞ ĐẦU DO BOSS CHỈNH KHI SAO CHÉP (r2)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-17T20:19:22+07:00`
- **END_TIME:** `2026-12-17T20:19:23+07:00`
- **BASE_COMMIT:** `85b8229`
- **IMPLEMENTATION_COMMIT:** `c76784e9e4c4497f9cc4e675e4a3d3db2c7ef4d3`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`

## 1. ROOT_CAUSE_ANALYSIS & IMPLEMENTATION_SUMMARY

- Trong `4d8c569`, `_clean_ingredients_start` ghi đè mọi `Start:` của Cảnh 2 son kem có cọ bằng câu cố định.
- Đã sửa `_clean_ingredients_start` (`app/intelligence.py`): chỉ thay bằng câu mới khi `cleaned` khớp đúng mẫu `Start` mặc định của `spec["start"]`; mọi `Start` tùy chỉnh của BOSS (vị trí, hướng, chi tiết thêm) được giữ nguyên vẹn. Không sửa dữ liệu đã lưu, thoại, UI hay `Frames-to-Video`.

## 2. Hai dòng kết quả kiểm tra

- **Mẫu mặc định (Lite 8s, Ingredients):** `Start: One open tube stands upright on the tabletop throughout. Its only cap is attached to the wand and held in the right hand. The left hand rests palm down beside the tube, nails visible and back of hand facing the camera.`
- **Start tùy chỉnh (có vị trí & hướng cụ thể):** `Start: One open tube stands upright on the right side of the tabletop facing slightly left, wand held in right hand.` (giữ nguyên qua `validated-flow-prompts`).

## 3. FILES_MODIFIED, TEST_RESULTS & GOVERNANCE

- **FILES_MODIFIED:** `app/intelligence.py` (`_clean_ingredients_start`), `tests/test_flow_prompt_general.py` (`test_6_ingredients_independent_start_and_ftv_unchanged`).
- **TEST_COMMANDS & TEST_RESULTS:** `.venv/bin/pytest -v tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline tests/test_flow_prompt_general.py::test_6_ingredients_independent_start_and_ftv_unchanged` → **`2 passed, 1 warning in 0.49s`**.
- **REMAINING_BUGS:** Không có.
- **KNOWN_LIMITATIONS:** Mới kiểm tra văn bản offline; chưa kiểm chứng video thật trên Flow (`COMMERCIAL_ACCEPTANCE_PENDING`).
- **COST_IMPACT:** `0 VNĐ` (`0` Flow credit).
- **PERFORMANCE_IMPACT:** Không đổi.
- **RISKS:** Thấp.
- **QUESTIONS_FOR_BROWSE:** Không có.
- **RECOMMENDATIONS:** Chờ `SỐ 1` nghiệm thu `TASK-011 r2`.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-011 r2` (`c76784e9e4c4497f9cc4e675e4a3d3db2c7ef4d3`), `0` credit.
