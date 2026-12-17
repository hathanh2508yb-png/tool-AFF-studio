# TASK-008_TEST_r3 — OFFLINE TEST FOR UNVERIFIED DURATION COPY (5s)

- **TASK_ID:** `TASK-008` (revision `r3`)
- **BASE_COMMIT:** `ed0cb0606439fb1c59910da19378b9b56b3d21cd`
- **IMPLEMENTATION_COMMIT:** `b7d7cbf5219ea50f34d18aad2bdc951900666221`
- **TEST_MODE:** Offline single node-ID + Apple `jsc` JS UI harness (`0 VNĐ`, `0` Flow credits, `0` FFmpeg, `0` video renders, `0` network calls)

## 1. Lệnh kiểm thử đã chạy

```bash
.venv/bin/pytest -v tests/test_flow_cost_guidance.py::test_4_config_matched_cost_guidance_ui_and_txt_offline
```

## 2. Kết quả thực tế

- **Pytest (`test_4`):** **`1 passed, 1 warning in 1.39s`** (`0` failed).
  - **TXT export & saved-project reload (`3×8s`, `3×5s`, `4×8s`, `5×8s`, `4×5s` qua `omni_flash`, `veo3_lite`, `veo3_fast`):**
    - Cấu hình `5s` in đúng câu `"Dự án 5 giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo."`, giữ nguyên thời lượng dự án `5s/cảnh`, không còn `"đặt 720p, 5s"`, `"đặt 5s"`, `"8s"` hay giá `8s`, và không khẳng định Flow có hay không có `5s`.
    - Cấu hình `8s, 9:16` giữ nguyên kết quả đã đạt từ `r2`.
  - **UI JS (`static/app.js` trên Apple `jsc`):**
    - `buildFlowCostHintText`, `updateFlowModelCostHint` và `updateEstimates` cho `flowModelCostHint` khớp từng ký tự với `build_flow_cost_guidance_vi` và `estDescText` trên `5s` chứa `"Dự án 5 giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo"`.
- **Server & DB thật (sau sửa):** `http://127.0.0.1:8788/api/health` (`ui_build: "2.6"`, `ok: True`), `data/affili_studio.db` nguyên vẹn (`39` dự án, `d439ecb3cc88` giữ `omni_flash`).

## 3. Phạm vi cố ý bỏ qua theo chỉ đạo TASK-008 r3

- Chỉ chạy đúng `test_4_config_matched_cost_guidance_ui_and_txt_offline`. Không chạy cả bộ `pytest`, không chạy `test_3`, không FFmpeg, không tạo MP4, không tiêu credit, không gọi mạng.
