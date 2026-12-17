# TASK-011_TEST_r2 — OFFLINE DEFAULT & CUSTOM START PRESERVATION

- **TASK_ID:** `TASK-011` (`r2`)
- **BASE_COMMIT:** `85b8229`
- **IMPLEMENTATION_COMMIT:** `c76784e9e4c4497f9cc4e675e4a3d3db2c7ef4d3`
- **TEST_MODE:** Offline unit tests (`0 VNĐ`, `0` Flow credits, `0` render, `0` API calls)

## 1. Lệnh kiểm thử & Kết quả

```bash
.venv/bin/pytest -v \
  tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline \
  tests/test_flow_prompt_general.py::test_6_ingredients_independent_start_and_ftv_unchanged
```

- **Kết quả:** **`2 passed, 1 warning in 0.49s`**.
  - **Mẫu mặc định (Lite 8s, Ingredients):** Cảnh 2 `Start:` dùng câu mới `One open tube stands upright on the tabletop throughout. Its only cap is attached to the wand and held in the right hand. The left hand rests palm down beside the tube, nails visible and back of hand facing the camera.`
  - **Start tùy chỉnh có vị trí cụ thể:** sửa `Start:` thành `One open tube stands upright on the right side of the tabletop facing slightly left, wand held in right hand.` qua `PUT /scenes/{sid}` → đầu ra sao chép giữ nguyên 100% không bị ghi đè.
  - **`Frames-to-Video`:** giữ nguyên không đổi.
