# TASK-009_RESPONSE_r3 — RÚT GỌN PROMPT THỰC SỰ SAO CHÉP SANG FLOW

- **TASK_ID:** `TASK-009`
- **TASK_TITLE:** `RÚT GỌN PROMPT THỰC SỰ SAO CHÉP SANG FLOW (r3)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-17T14:44:37+07:00`
- **END_TIME:** `2026-12-17T19:53:28+07:00`
- **BASE_COMMIT:** `708b7eb8f21a5796b0b51489156606bc28ee532f`
- **IMPLEMENTATION_COMMIT:** `4ad4d9642925f032ebaa7a53663b3f80d1f6f45d`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`

## 1. ROOT_CAUSE_ANALYSIS

- Các đường sao chép/xuất (`validated-flow-prompts` và `export-flow-pack`) trước đây trả nguyên văn chuỗi lưu nội bộ chứa đồng thời `FIXED LAYOUT LOCK`, `CONTINUITY LOCK`, `CONSISTENCY LOCK`, `FLOW WORKFLOW`, `VOICE CONSISTENCY LOCK`, `Action`/`Start-Move-End` và `Dialogue`, làm lặp lại trạng thái, thời gian, giọng đọc và lẫn hướng dẫn thao tác trên Flow.

## 2. IMPLEMENTATION_SUMMARY & BEFORE_AND_AFTER

- **Trước (`3b23c4e`):** Prompt sao chép cho 3CE `3×8s` dài `3816` (Cảnh 1), `3869` (Cảnh 2), `3727` (Cảnh 3) ký tự.
- **Sau (`4ad4d96`):**
  - Thêm `build_compact_flow_copy_prompt(proj, sc, cont_profile)` trong `app/intelligence.py`, chỉ gọi ở bước trả đầu ra sao chép trong `validate_project_flow_prompts(...)` và dùng lại trong `api_export_flow_pack(...)` (`app/main.py`).
  - Giữ nguyên dữ liệu nội bộ (`sc["prompt_flow"]`), giữ nguyên các hàm kiểm tra, giữ nguyên logic `r2` cho mọi nhóm, giữ tag `@Voice` khi bật, bảo toàn lời thoại BOSS chỉnh sửa, và giữ hướng dẫn thao tác/cấu hình ở phần header TXT/UI hiện có.
  - **Độ dài trước → sau (3CE `3×8s`, `omni_flash` + `@GiongChinhReview`):**
    - Cảnh 1: `3816 → 1614` ký tự (`-57.7%`)
    - Cảnh 2: `3869 → 1559` ký tự (`-59.7%`)
    - Cảnh 3: `3727 → 1543` ký tự (`-58.6%`)

## 3. Nguyên văn 3 prompt son sau sao chép (3CE `3×8s`, `Ingredients`, `female_north`)

### Cảnh 1 (`1614` ký tự)
```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting; keep packaging, color, scale, and label matched to the photo; released items rest on a solid surface with real hand contact.
Product: Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g. Use the photo for packaging, color, and logo details only. Only the tube carries the logo from the photo.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: From the first frame, one open tube stands upright and fixed on the tabletop, its only cap matching the photo is the handle of the wand held steadily in the right hand, and the left hand rests palm down beside the tube with nails visible and back of hand facing the camera.
Action: Keep the open tube fixed and untouched on the tabletop while gently angling the right-hand wand slightly to present the product, then hold still for a beat.
End: The same untouched open tube stands upright on the tabletop, the right hand holds the single-cap wand ready beside it, and the left hand rests palm down beside the tube with nails visible and back of hand facing the camera.
Audio: Quiet natural indoor room tone only (tube already open, no cap click or opening sound). Voice (@GiongChinhReview): Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace. Say: “Xem cận vỏ Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g nhé.” (finish at least 1s before clip ends).
```

### Cảnh 2 (`1559` ký tự)
```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting; keep packaging, color, scale, and label matched to the photo; released items rest on a solid surface with real hand contact.
Product: Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g. Use the photo for packaging, color, and logo details only. Only the tube carries the logo from the photo.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: Continue directly from Scene 1 end pose: the same untouched open tube stands upright on the tabletop, the right hand holds the single-cap wand, and the left hand rests palm down beside the tube with nails visible and back of hand facing the camera.
0–3s: Say “Mình quẹt thử một nét nhé.” Draw one short stroke on the back of the left hand as you speak.
3–4s: Lift the wand clear to the side. Pause.
4–6.5s: With the finished swatch visible, say “Mọi người nhìn màu son này.”
6.5–8s: Hold still in silence.
End: The same untouched open tube stands upright on the tabletop, the right hand holds the wand clear to the side, and one finished swatch sits cleanly on the back of the left hand held still.
Audio: Quiet natural indoor room tone and soft single wand glide on skin only (no cap click or opening sound). Voice (@GiongChinhReview): Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace.
```

### Cảnh 3 (`1543` ký tự)
```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting; keep packaging, color, scale, and label matched to the photo; released items rest on a solid surface with real hand contact.
Product: Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g. Use the photo for packaging, color, and logo details only. Only the tube carries the logo from the photo.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: Continue directly from Scene 2 end pose: the same untouched open tube stands on the tabletop, the right hand holds the wand steady at the same side position, and the left hand shows the exact same finished swatch on the back of the hand.
Action: Keep the tube and wand fixed in their exact positions while gently tilting the left hand once under steady light to show the same finished swatch clearly, then hold still for a beat. Do not point at cart.
End: The same untouched open tube on the tabletop, the right-hand wand steady to the side, and the same clear swatch on the back of the left hand resting still.
Audio: Quiet natural indoor room tone only (no cap click or second swatch sound). Voice (@GiongChinhReview): Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace. Say: “Giá khoảng 246 nghìn đồng, mình gắn giỏ góc trái nhé.” (finish at least 1s before clip ends).
```

## 4. FILES_MODIFIED & FUNCTIONS_MODIFIED

- `app/intelligence.py`: `build_compact_flow_copy_prompt`, `validate_project_flow_prompts`
- `app/main.py`: `api_export_flow_pack`
- `tests/test_flow_prompt_general.py`: `test_5_compact_copy_output_lipstick_and_shirt_offline`

## 5. TEST_COMMANDS, TEST_RESULTS & GOVERNANCE

- **TEST_COMMANDS:** `.venv/bin/pytest -v tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline tests/test_flow_cost_guidance.py::test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite tests/test_simple_flow_prompts.py::test_1_boss_makeup_fixture_concise_dialogue_and_clean_3_scene_prompts`
- **TEST_RESULTS:** **`3 passed, 1 warning in 0.50s`** (chi tiết tại `AI_COLLABORATION/test_results/TASK-009_TEST_r3.md`).
- **REMAINING_BUGS:** Không phát hiện lỗi ở đường sao chép và xuất TXT offline.
- **KNOWN_LIMITATIONS:** Mới kiểm tra văn bản sao chép offline; chất lượng video và giọng nói thực tế trên Flow chưa kiểm chứng (`COMMERCIAL_ACCEPTANCE_PENDING`).
- **COST_IMPACT:** `0 VNĐ` (`0` Flow credit).
- **PERFORMANCE_IMPACT:** Không đổi (DB thật `39` dự án nguyên vẹn).
- **RISKS:** Thấp — không sửa dữ liệu lưu hay validator nội bộ.
- **QUESTIONS_FOR_BROWSE:** Không có.
- **RECOMMENDATIONS:** Chờ `SỐ 1` kiểm định bản `r3` trước khi BOSS test thử thực tế trên Flow.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định `TASK-009 r3` (`4ad4d9642925f032ebaa7a53663b3f80d1f6f45d`), `0` credit.
