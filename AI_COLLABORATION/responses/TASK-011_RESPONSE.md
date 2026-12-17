# TASK-011_RESPONSE — CHỈNH CÂU MỞ ĐẦU PROMPT INGREDIENTS KHI TẠO TỪNG CLIP RIÊNG

- **TASK_ID:** `TASK-011`
- **TASK_TITLE:** `CHỈNH CÂU MỞ ĐẦU PROMPT INGREDIENTS KHI TẠO TỪNG CLIP RIÊNG`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-17T20:14:36+07:00`
- **END_TIME:** `2026-12-17T20:14:47+07:00`
- **BASE_COMMIT:** `42a18e4`
- **IMPLEMENTATION_COMMIT:** `4d8c56944e635a6ec63b20dcaa2007983eae3fad`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`

## 1. ROOT_CAUSE_ANALYSIS & IMPLEMENTATION_SUMMARY

- Ở đầu ra sao chép `Ingredients`, dòng `Start:` vẫn giữ tiền tố `Continue directly from Scene N end pose:` và Cảnh 2 son kem dùng cụm `single-cap wand`.
- Đã sửa `build_compact_flow_copy_prompt` (`app/intelligence.py`):
  - Khi `effective_workflow_mode != "frames_to_video"` (`Ingredients`): bỏ tiền tố `Continue (directly) from Scene N end pose:` ở `Start:` nhưng giữ nguyên mô tả tư thế khớp cảnh trước.
  - Với son kem có cọ ở Cảnh 2 (`Ingredients`): đổi `Start:` sang mô tả rõ quan hệ vật lý (`One open tube stands upright on the tabletop throughout. Its only cap is attached to the wand and held in the right hand. The left hand rests palm down beside the tube, nails visible and back of hand facing the camera.`).
  - Giữ nguyên 100% `Frames-to-Video`, lời thoại, thời điểm, thông tin sản phẩm, nội dung tùy chỉnh và UI.

## 2. Các dòng Start / End bản Lite 8s (3CE, Ingredients) & đối chiếu Frames-to-Video

### `Ingredients` (Lite 8s)
- **S1 Start:** `From the first frame, one open tube stands upright and fixed on the tabletop, its only cap matching the photo is the handle of the wand held steadily in the right hand, and the left hand rests palm down beside the tube with nails visible and back of hand facing the camera.`
- **S1 End:** `The same untouched open tube stands upright on the tabletop, the right hand holds the single-cap wand ready beside it, and the left hand rests palm down beside the tube with nails visible and back of hand facing the camera.`
- **S2 Start:** `One open tube stands upright on the tabletop throughout. Its only cap is attached to the wand and held in the right hand. The left hand rests palm down beside the tube, nails visible and back of hand facing the camera.`
- **S2 End:** `The same untouched open tube stands upright on the tabletop, the right hand holds the wand clear to the side, and one finished swatch sits cleanly on the back of the left hand held still.`
- **S3 Start:** `The same untouched open tube stands on the tabletop, the right hand holds the wand steady at the same side position, and the left hand shows the exact same finished swatch on the back of the hand.`
- **S3 End:** `The same untouched open tube on the tabletop, the right-hand wand steady to the side, and the same clear swatch on the back of the left hand resting still.`

### `Frames-to-Video` (không thay đổi)
- **S2 Start:** `Continue directly from Scene 1 end pose: ...`
- **S3 Start:** `Continue directly from Scene 2 end pose: ...`

## 3. FILES_MODIFIED, TEST_RESULTS & GOVERNANCE

- **FILES_MODIFIED:** `app/intelligence.py` (`build_compact_flow_copy_prompt`), `tests/test_flow_prompt_general.py` (`test_5`, `test_6`).
- **TEST_COMMANDS & TEST_RESULTS:** `.venv/bin/pytest -v tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline tests/test_flow_prompt_general.py::test_6_ingredients_independent_start_and_ftv_unchanged` → **`2 passed, 1 warning in 0.49s`** (`AI_COLLABORATION/test_results/TASK-011_TEST.md`).
- **REMAINING_BUGS:** Không có.
- **KNOWN_LIMITATIONS:** Mới kiểm tra văn bản offline; chưa kiểm chứng video thật trên Flow (`COMMERCIAL_ACCEPTANCE_PENDING`).
- **COST_IMPACT:** `0 VNĐ` (`0` Flow credit).
- **PERFORMANCE_IMPACT:** Không đổi.
- **RISKS:** Thấp.
- **QUESTIONS_FOR_BROWSE:** Không có.
- **RECOMMENDATIONS:** Chờ `SỐ 1` kiểm định `TASK-011`.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-011` (`4d8c56944e635a6ec63b20dcaa2007983eae3fad`), `0` credit.
