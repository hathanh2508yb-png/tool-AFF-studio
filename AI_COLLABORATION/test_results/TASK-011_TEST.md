# TASK-011_TEST — OFFLINE INGREDIENTS INDEPENDENT START & FTV CHECK

- **TASK_ID:** `TASK-011`
- **BASE_COMMIT:** `42a18e4`
- **IMPLEMENTATION_COMMIT:** `4d8c56944e635a6ec63b20dcaa2007983eae3fad`
- **TEST_MODE:** Offline unit tests (`0 VNĐ`, `0` Flow credits, `0` render, `0` API calls)

## 1. Lệnh kiểm thử đã chạy

```bash
.venv/bin/pytest -v \
  tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline \
  tests/test_flow_prompt_general.py::test_6_ingredients_independent_start_and_ftv_unchanged
```

## 2. Kết quả thực tế

- **Pytest offline:** **`2 passed, 1 warning in 0.49s`** (`0` failed).
- **Lite 8s (`Ingredients`):** không còn tiền tố `Continue directly from Scene ...` / `Continue from Scene ...` trong `Start:`; Cảnh 2 dùng mô tả rõ quan hệ vật lý (`One open tube stands upright on the tabletop throughout. Its only cap is attached to the wand and held in the right hand. The left hand rests palm down beside the tube, nails visible and back of hand facing the camera.`); 2 điểm nối (`S1 End → S2 Start`, `S2 End → S3 Start`) giữ nguyên tư thế khớp nhau; `0` dấu `@`.
- **`Frames-to-Video`:** giữ nguyên 100% câu nối khung thật (`Continue directly from Scene 1 end pose:` / `Continue directly from Scene 2 end pose:`).
- Không sửa UI, không chạy Flow, API trả phí, render hay đụng DB thật (`39` dự án).
