# TASK-008_RESPONSE_r2 — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)

- **TASK_ID:** `TASK-008`
- **TASK_TITLE:** `FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE) — REVISION r2`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-17T13:34:30+07:00`
- **END_TIME:** `2026-12-17T13:36:48+07:00`
- **BASE_COMMIT:** `2e94d472c3084af646ced955bab2a697af9630d3`
- **IMPLEMENTATION_COMMIT:** `019de711239543d6a03e2c997220b882d2911779`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`

## 1. ROOT_CAUSE_ANALYSIS

- Bản `r1` (`2e86d01`) gán cứng `"720p, 8s, x1"` trong `updateEstimates()` (`static/app.js`), `FLOW_COST_GUIDANCE_VI` (`app/intelligence.py`) và `api_export_flow_pack()` (`app/main.py`), nên khi chọn `5s` vẫn hiện `"8s"`.
- Ngoài ra, `updateFlowModelCostHint()` ghép `cfg.cost_note_vi` với `FLOW_COST_GUIDANCE_VI` và `FLOW_MODELS[*].label` cũng ghi số credit, gây lặp lại giá ngay cả trên cấu hình mặc định `3×8s`.

## 2. IMPLEMENTATION_SUMMARY & BEFORE_AND_AFTER

- **Trước (`r1`):** Nhãn dropdown + `cost_note_vi` + `FLOW_COST_GUIDANCE_VI` đều lặp giá; UI và TXT luôn in `8s` và bảng giá `3 cảnh` cố định kể cả khi chọn `5s`, `4 cảnh` hoặc `5 cảnh`.
- **Sau (`r2`):**
  1. `app/intelligence.py`: Rút gọn `FLOW_MODELS[*]["label"]` chỉ giữ tên & khả năng (không lặp giá credit). Thêm `build_flow_cost_guidance_vi(flow_model, scene_count, clip_duration_sec, aspect_ratio)` sinh 1 đoạn hướng dẫn duy nhất khớp đúng `model`, `số cảnh`, `thời lượng`, `tỷ lệ`: chỉ hiện mốc credit quan sát được khi đúng `8s` & `9:16` (Omni `~24 cr/cảnh`, Lite `10 cr/cảnh`, nhân theo `n` cảnh); với `5s` / cấu hình khác ghi rõ `720p, {dur}s, x1` và chưa có mốc credit cố định (tuyệt đối không lẫn `"8s"` hay giá của `8s`).
  2. `app/main.py`: `api_export_flow_pack()` gọi `build_flow_cost_guidance_vi(...)` theo cấu hình thật của dự án; `api_health()` nâng `ui_build` lên `"2.6"`.
  3. `static/index.html` & `static/app.js` (`?v=2.6`): Đồng bộ `buildFlowCostHintText(...)` trong `updateFlowModelCostHint()`, lắng nghe cả `#inpSceneCount`, `#inpClipDuration`, `#inpAspectRatio`; sửa `updateEstimates()` dùng `${clipDur}s` thay cho `8s` cố định. Không sửa prompt, model mặc định (`omni_flash`), dự án đã lưu, quy trình clip hay mã FFmpeg.

## 3. FILES_MODIFIED & FUNCTIONS_MODIFIED

- `app/intelligence.py`: `FLOW_MODELS`, `build_flow_cost_guidance_vi`, `FLOW_COST_GUIDANCE_VI`
- `app/main.py`: `api_health`, `api_export_flow_pack`
- `static/index.html`: `#flowModelCostHint`, `/static/app.js?v=2.6`
- `static/app.js`: `updateEstimates`, `buildFlowCostHintText`, `updateFlowModelCostHint`, `init`
- `tests/test_flow_cost_guidance.py`: `test_1_flow_model_labels_and_cost_guidance_honesty`, `test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite`, `test_4_config_matched_cost_guidance_ui_and_txt_offline`

## 4. TEST_COMMANDS & TEST_RESULTS

- **TEST_COMMANDS:** `.venv/bin/pytest -v tests/test_flow_cost_guidance.py::test_1_flow_model_labels_and_cost_guidance_honesty tests/test_flow_cost_guidance.py::test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite tests/test_flow_cost_guidance.py::test_4_config_matched_cost_guidance_ui_and_txt_offline`
- **TEST_RESULTS:** **`3 passed, 1 warning in 0.73s`** (bao gồm TXT export + `PUT`/`GET` lưu mở lại dự án và thực thi JS `static/app.js` trên Apple `jsc` cho `3×8s`, `3×5s`, `4×8s`, `5×8s`, `4×5s` qua `omni_flash`, `veo3_lite`, `veo3_fast`). Cố ý không chạy `test_3`, không chạy full suite, không chạy FFmpeg/MP4/mạng theo chỉ đạo `TASK-008 r2`.
- **Chi tiết:** `AI_COLLABORATION/test_results/TASK-008_TEST_r2.md`

## 5. RISKS, LIMITATIONS, COST & GOVERNANCE

- **REMAINING_BUGS:** Chưa phát hiện lỗi trong phần hướng dẫn chữ/UI/TXT offline đã kiểm tra.
- **KNOWN_LIMITATIONS:** Chất lượng giọng/hình thật của `Veo 3.1 Lite` và mức credit thực tế cho `5s` chưa được kiểm chứng trực tiếp trên Google Flow (`COMMERCIAL_ACCEPTANCE_PENDING`).
- **COST_IMPACT:** `0 VNĐ` (`0` Flow credit).
- **PERFORMANCE_IMPACT:** Không đổi (chỉ cập nhật chuỗi cấu hình offline; server `uvicorn` chạy nền ổn định, DB thật `39` dự án nguyên vẹn).
- **RISKS:** Thấp; chỉ động phần text/JS hiển thị cấu hình, không sửa logic prompt hay render video.
- **QUESTIONS_FOR_BROWSE:** Không có.
- **RECOMMENDATIONS:** Chờ `SỐ 1` kiểm định bản `r2`; sau khi đạt, quyết định bước kiểm chứng thương mại hoặc mở lại `TASK-BRIDGE-004A` khi BOSS yêu cầu.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-008 r2` (`019de711239543d6a03e2c997220b882d2911779`); không chạy Flow hay tiêu thêm credit.
