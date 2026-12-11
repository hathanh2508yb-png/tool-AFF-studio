# TASK-007_RESPONSE — SIMPLE FLOW PROMPTS (LỜI THOẠI NGẮN, THAO TÁC ĐƠN GIẢN)

- **TASK_ID:** `TASK-007`
- **TASK_TITLE:** `SIMPLE FLOW PROMPTS (LỜI THOẠI NGẮN, THAO TÁC ĐƠN GIẢN)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T23:52:22+07:00`
- **END_TIME:** `2026-12-12T00:05:27+07:00`
- **BASE_COMMIT:** `eed9cdae21c66e43531df4de069f2a09438b68b2`
- **IMPLEMENTATION_COMMIT:** `fc873bea20d166994bc1f72763e46a81a7e5ba14`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`
- **COST_IMPACT:** `0 VNĐ`

## 1. Tóm tắt thay đổi thực hiện

1. **Lời thoại ngắn gọn vừa thời lượng & không tự bịa (`app/intelligence.py`, `app/providers.py`, `app/main.py`):**
   - Nâng cấp `estimate_speech_duration_vi` với `_count_vi_number_syllables`, `_estimate_spoken_units_vi`, `_speech_budget_for_duration`: đếm bảo thủ cả số (`246` → `5` tiếng), giá, mã/chữ viết tắt (`3CE` → `3` tiếng), từ ngoại; cảnh `8s` giới hạn khuyến nghị `18` tiếng (`~5–6s`, luôn chừa `>= 1.5s` im lặng cuối clip), tự điều chỉnh cho `4–10s` và `asmr_soft` (`0.78x`), luôn ghi rõ chỉ là ước lượng theo độ dài chữ (`is_audio_measurement=False`).
   - Thêm `_extract_short_verified_prop` và `_pick_complete_line` trong `generate_offline_plan`: chủ động chọn câu hoàn chỉnh vừa khung thời lượng (không cắt ngang từ/câu), không chép nguyên mảng `props` dài vào thoại, không bịa `example_props`/`example_deal`/`chính hãng`/`chuẩn hãng` khi bỏ trống, và tự chuyển sang CTA xem giá ở giỏ hàng góc trái nếu giá đọc quá dài (không làm sai giá).
   - Cập nhật `validate_and_enforce_plan_locks` + `generate_plan_with_gemini` + `api_update_scene` để kiểm độ dài thoại sau Gemini refinement (tự rút về câu ngắn khóa chuẩn nếu quá dài) và chặn sửa tay quá thời lượng cảnh trước khi xuất sang Flow, đồng bộ `voiceover_vi`, `subtitles.srt` và export `.txt` (giữ nguyên không chặn ghép clip đã nạp ở `_render_final_impl`).
2. **Thao tác đơn giản, SFX khớp từng cảnh & tối giản bối cảnh (`app/intelligence.py`):**
   - Với `makeup`: Cảnh 1 giữ đóng kín hoàn toàn (không vặn/mở nắp, không click nắp); Cảnh 2 mở nắp + quệt một nét liên tục, giữ thân son rõ trong tay/bàn (`never vanish`), bỏ tán lại bằng đầu ngón tay; Cảnh 3 giữ nguyên vệt son & thân son cạnh nhau nghiêng nhẹ, cấm thêm bàn tay thứ 3 (`never add a third hand`), cấm tán/quệt lại, cấm chỉ tay vào giỏ hàng, SFX chỉ room tone. Các ngành khác giữ đúng thao tác tối giản theo ngành và SFX riêng từng cảnh (`sfx_cues`).
   - Đặt `max 2 hands total of same reviewer, same simple sleeves` thống nhất trong `CONTINUITY LOCK` / `CONSISTENCY LOCK`; rút gọn lời lặp trong `_build_flow_pov_prompt`; giữ `POV_SETTINGS["auto"]` thành mặt bàn gỗ trơn tối giản (không tự thêm đạo cụ), giữ nguyên các bối cảnh tường minh BOSS chọn.
3. **Hướng dẫn tham chiếu Flow chính xác (`app/intelligence.py`, `app/main.py`):**
   - Chế độ Ingredients giữ Ảnh gốc `#1` cùng biến thể ở cả 3 cảnh, ảnh phụ chỉ gắn theo đúng vai trò tương ứng từng cảnh, nêu rõ khung cuối cảnh trước chỉ dùng làm nguyên liệu hình ảnh bổ sung (`NOT a Start Frame`), Voice Reference chỉ dùng khi tài khoản/model hỗ trợ và người dùng thực sự chọn, bỏ mọi tuyên bố bảo đảm 100%.

## 2. Đối chiếu Before → After (Fixture BOSS: `Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g`, `3×8s`, `246.000đ`, `female_north`)

- **Cảnh 1:** `27 từ (7.11–9.64s, over=True, vặn nắp)` → `14 từ / 18 tiếng (4.74–6.43s, over=False, đóng kín hoàn toàn, không SFX mở nắp)`.
- **Cảnh 2:** `36 từ (9.47–12.86s, over=True, 4 bước gồm tán lại)` → `11 từ / 11 tiếng (2.89–3.93s, over=False, 1 nhịp mở+quệt giữ nguyên thân son, không tán)`.
- **Cảnh 3:** `20 từ (5.26–7.14s, nhắc tán mịn & chung SFX mở nắp)` → `11 từ / 15 tiếng (3.95–5.36s, over=False, giữ nguyên vệt & thân son nghiêng nhẹ, cấm tay thứ 3, đúng giá 246 nghìn đồng, chỉ room tone)`.
- **Kiểm tra đủ 3 prompt cuối (copy/export):** Không mâu thuẫn action/progression, không có tán lặp/tay thứ 3/chỉ giỏ hàng, không tự bịa thuộc tính khi bỏ trống, không dùng ký tự `@Voice` khi Voice Reference OFF (`no_speech` / `frames_to_video` / `unavailable`).

## 3. FILES_MODIFIED & FUNCTIONS_MODIFIED

- `app/intelligence.py` (`CATEGORIES`, `POV_SETTINGS["auto"]`, `FLOW_WORKFLOW_MODES`, `SCENE_PROGRESSIONS`, `build_continuity_lock_block`, `_count_vi_number_syllables`, `_estimate_spoken_units_vi`, `_speech_budget_for_duration`, `estimate_speech_duration_vi`, `_build_flow_pov_prompt`, `validate_flow_prompt_against_voice`, `validate_project_flow_prompts`, `_build_plan_speech_metrics`, `_replace_dialogue_in_prompt_flow`, `validate_and_enforce_plan_locks`, `_extract_short_verified_prop`, `_pick_complete_line`, `generate_offline_plan`)
- `app/providers.py` (`generate_plan_with_gemini`)
- `app/main.py` (`api_export_flow_pack`, `api_update_scene`)
- `tests/test_voice_consistency.py` (`test_3_long_prices_and_speech_duration_estimate_warnings`)
- `tests/test_simple_flow_prompts.py` (`test_1`..`test_5` mới)

## 4. TEST_COMMANDS & TEST_RESULTS

- Targeted pytest: `.venv/bin/pytest -v tests/test_simple_flow_prompts.py tests/test_voice_consistency.py tests/test_flow_continuity.py tests/test_pipeline.py` → **`27 passed, 1 warning in 76.07s (0:01:16)`**.
- Full sequential pytest: `/usr/bin/time -l .venv/bin/pytest -v` → **`63 passed, 1 warning in 258.62s (0:04:18)`**, `0` failed, `0` skipped, exit `0` (`maximum resident set size = 794640384` bytes).
- Live server `http://127.0.0.1:8788/api/health` đã khởi động lại sạch: `ok: True`, `version: "2.2.0"`, `ui_build: "2.4"`, `one_click_export: True`; 39 dự án DB thật nguyên vẹn.
- Chi tiết đầy đủ tại `AI_COLLABORATION/test_results/TASK-007_TEST.md`.

## 5. KNOWN_LIMITATIONS & NEXT_ACTION

- **Giới hạn hiện tại (`COMMERCIAL_ACCEPTANCE_PENDING`):** Chất lượng hình/giọng thật của bộ prompt mới chỉ có thể kiểm chứng khi BOSS chủ động tạo clip mới bằng ngân sách credit hiện có; không yêu cầu BOSS tạo clip mới để nghiệm thu phần mềm, và video cũ đã sinh sẵn lỗi không thể tự sửa nội dung nguồn khi ghép.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định kỹ thuật `TASK-007` (`fc873bea20d166994bc1f72763e46a81a7e5ba14`).
