# TASK-008_TEST_r2 — OFFLINE UI & TXT CONFIG-MATCHED COST GUIDANCE

- **TASK_ID:** `TASK-008` (revision `r2`)
- **BASE_COMMIT:** `2e94d472c3084af646ced955bab2a697af9630d3`
- **IMPLEMENTATION_COMMIT:** `019de711239543d6a03e2c997220b882d2911779`
- **TEST_MODE:** Offline targeted node-IDs + Apple `jsc` JS UI harness (`0 VNĐ`, `0` Flow credits, `0` video renders, `0` FFmpeg calls, `0` network calls)

## 1. Lệnh kiểm thử đã chạy

```bash
.venv/bin/pytest -v \
  tests/test_flow_cost_guidance.py::test_1_flow_model_labels_and_cost_guidance_honesty \
  tests/test_flow_cost_guidance.py::test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite \
  tests/test_flow_cost_guidance.py::test_4_config_matched_cost_guidance_ui_and_txt_offline
```

## 2. Kết quả thực tế

- **Pytest targeted (3 node IDs):** **`3 passed, 1 warning in 0.73s`** (`0` failed, `0` deselected failures).
  - `test_1_flow_model_labels_and_cost_guidance_honesty`: `PASSED` — kiểm tra nhãn `FLOW_MODELS` không lặp giá credit, không gắn nhãn `"rẻ nhất"`, `FLOW_COST_GUIDANCE_VI == build_flow_cost_guidance_vi("omni_flash", 3, 8, "9:16")`, `ui_build == "2.6"`, `app.js?v=2.6`, mặc định vẫn là `omni_flash`, và lưu/mở lại các model đã chọn không bị đổi.
  - `test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite`: `PASSED` — kiểm tra offline prompt `3×8s | 9:16 | female_north` và TXT export của `omni_flash` & `veo3_lite` khớp đúng cấu hình, giá xuất hiện đúng 1 lần (không lặp, không trộn giá model khác).
  - `test_4_config_matched_cost_guidance_ui_and_txt_offline`: `PASSED` — kiểm tra TXT export + lưu/đổi model/mở lại dự án qua API (`PUT` + `GET` + `export-flow-pack`) và thực thi trực tiếp `static/app.js` bằng Apple JavaScriptCore (`jsc`) trên dữ liệu giả cho `3×8s`, `3×5s`, `4×8s`, `5×8s`, `4×5s` qua `omni_flash`, `veo3_lite`, `veo3_fast`:
    - Khi chọn `5s`: `estDescText`, `#flowModelCostHint` và TXT export hiển thị `5s`, `720p, 5s, x1`, **0 xuất hiện `"8s"`**, **0 in giá credit của 8s**.
    - Khi chọn `3×8s` / `4×8s` / `5×8s`: hệ số credit nhân đúng số cảnh (`72/96/120 cr` cho Omni x1; `30/40/50 cr` cho Lite x1), chỉ in 1 lần duy nhất cho model đang chọn.
- **Kiểm tra server local & DB thật (sau sửa):**
  - `http://127.0.0.1:8788/api/health` → `ui_build: "2.6"`, `version: "2.2.0"`, `flow_cost_guidance_vi` & `flow_models` khớp bản r2.
  - `data/affili_studio.db`: `39` dự án giữ nguyên (`d439ecb3cc88` giữ nguyên `flow_model = omni_flash`).

## 3. Phạm vi cố ý bỏ qua theo chỉ đạo TASK-008 r2

- Không chạy `test_3_single_scene_replace_one_click_export_native_audio_and_quota_resilience` (do dựng video MP4 bằng FFmpeg).
- Không chạy toàn bộ `pytest` suite, không chạy FFmpeg, không tạo MP4, không thử tải máy, không gọi dịch vụ mạng hoặc Google Flow.
