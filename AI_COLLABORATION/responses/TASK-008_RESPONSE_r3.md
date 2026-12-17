# TASK-008_RESPONSE_r3 — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)

- **TASK_ID:** `TASK-008`
- **TASK_TITLE:** `FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE) — REVISION r3`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-17T13:51:04+07:00`
- **END_TIME:** `2026-12-17T13:52:49+07:00`
- **BASE_COMMIT:** `ed0cb0606439fb1c59910da19378b9b56b3d21cd`
- **IMPLEMENTATION_COMMIT:** `b7d7cbf5219ea50f34d18aad2bdc951900666221`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`

## 1. ROOT_CAUSE_ANALYSIS

- Ở `r2` (`019de71`), `build_flow_cost_guidance_vi` (`app/intelligence.py`), `buildFlowCostHintText` và `updateEstimates` (`static/app.js`) vẫn in `"đặt 720p, 5s, x1"` khi chọn cấu hình chưa xác minh (`5s` hoặc tỷ lệ khác `9:16`), ngầm giả định Google Flow hỗ trợ tùy chọn `5s`.

## 2. IMPLEMENTATION_SUMMARY & BEFORE_AND_AFTER

- **Trước (`r2`):** Cấu hình ngoài `8s, 9:16` vẫn hướng dẫn `"đặt 720p, {dur}s, x1"`.
- **Sau (`r3`):**
  - Cập nhật đúng 3 hàm `build_flow_cost_guidance_vi` (`app/intelligence.py`), `buildFlowCostHintText` và `updateEstimates` (`static/app.js`):
    - Với cấu hình chưa xác minh (như `5s`): giữ thời lượng dự án theo lựa chọn và dùng đúng câu `"Dự án {dur} giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo."`, không chỉ dẫn `"đặt 5s"` / `"đặt 720p, 5s"` và không khẳng định Flow có hay không có `5s`.
    - Giữ nguyên toàn bộ phần `8s, 9:16`, nhãn model, prompt, model mặc định, DB thật và luồng render/export đã đạt ở `r2`.

## 3. FILES_MODIFIED & FUNCTIONS_MODIFIED

- `app/intelligence.py`: `build_flow_cost_guidance_vi`
- `static/app.js`: `updateEstimates`, `buildFlowCostHintText`
- `tests/test_flow_cost_guidance.py`: `test_4_config_matched_cost_guidance_ui_and_txt_offline`

## 4. TEST_COMMANDS & TEST_RESULTS

- **TEST_COMMANDS:** `.venv/bin/pytest -v tests/test_flow_cost_guidance.py::test_4_config_matched_cost_guidance_ui_and_txt_offline`
- **TEST_RESULTS:** **`1 passed, 1 warning in 1.39s`** (TXT export + lưu/mở lại dự án qua API và thực thi JS `static/app.js` trên Apple `jsc` cho `3×8s`, `3×5s`, `4×8s`, `5×8s`, `4×5s` qua `omni_flash`, `veo3_lite`, `veo3_fast`). Không chạy cả bộ, không FFmpeg, không tạo MP4, không tiêu credit.
- **Chi tiết:** `AI_COLLABORATION/test_results/TASK-008_TEST_r3.md`

## 5. RISKS, LIMITATIONS, COST & GOVERNANCE

- **REMAINING_BUGS:** Không phát hiện lỗi mới trong phạm vi chữ UI và TXT offline.
- **KNOWN_LIMITATIONS:** Chất lượng giọng/hình thật của `Veo 3.1 Lite` và mức credit / tùy chọn thời lượng thực tế ngoài `8s, 9:16` trên Flow chưa kiểm chứng (`COMMERCIAL_ACCEPTANCE_PENDING`).
- **COST_IMPACT:** `0 VNĐ` (`0` Flow credit).
- **PERFORMANCE_IMPACT:** Không đổi (chỉ sửa câu hiển thị).
- **RISKS:** Rất thấp; chỉ đổi văn bản cấu hình chưa xác minh trong 3 hàm được chỉ định.
- **QUESTIONS_FOR_BROWSE:** Không có.
- **RECOMMENDATIONS:** Chờ `SỐ 1` nghiệm thu `TASK-008 r3`.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-008 r3` (`b7d7cbf5219ea50f34d18aad2bdc951900666221`); không gọi Flow, `0` credit.
