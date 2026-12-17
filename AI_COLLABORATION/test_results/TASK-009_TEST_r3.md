# TASK-009_TEST_r3 — OFFLINE COMPACT COPY OUTPUT VERIFICATION

- **TASK_ID:** `TASK-009` (`r3`)
- **BASE_COMMIT:** `708b7eb8f21a5796b0b51489156606bc28ee532f`
- **IMPLEMENTATION_COMMIT:** `4ad4d9642925f032ebaa7a53663b3f80d1f6f45d`
- **TEST_MODE:** Offline copy/export path tests only (`0 VNĐ`, `0` Flow credits, `0` API calls, `0` FFmpeg/MP4 renders)

## 1. Lệnh kiểm thử đã chạy

```bash
.venv/bin/pytest -v \
  tests/test_flow_prompt_general.py::test_5_compact_copy_output_lipstick_and_shirt_offline \
  tests/test_flow_cost_guidance.py::test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite \
  tests/test_simple_flow_prompts.py::test_1_boss_makeup_fixture_concise_dialogue_and_clean_3_scene_prompts
```

## 2. Kết quả thực tế

- **Pytest offline:** **`3 passed, 1 warning in 0.50s`** (`0` failed).
  - **`test_5_compact_copy_output_lipstick_and_shirt_offline` (`PASSED`):**
    - Kiểm tra cả 3 đường sao chép/xuất (`GET /validated-flow-prompts?scene_id=...`, `GET /validated-flow-prompts` `copy_all_text`, và `GET /export-flow-pack`) trên **son 3×8s (`omni_flash` + `@GiongChinhReview`, `veo3_lite` tắt `@Voice`, và thoại do BOSS tự sửa qua `PUT /scenes/{sid}`)** và **áo không ngăn (`Áo Thun Cotton Form Rộng`)**.
    - Dữ liệu lưu nội bộ (`sc["prompt_flow"]`) giữ nguyên các khóa kiểm tra nội bộ (`CONTINUITY LOCK`, `VOICE CONSISTENCY LOCK`, `FIXED LAYOUT LOCK`).
    - Đầu ra sao chép gọn hơn >57% (Cảnh 1: `3816 → 1614`, Cảnh 2: `3869 → 1559`, Cảnh 3: `3727 → 1543` ký tự), bỏ hoàn toàn hướng dẫn bấm chọn trên Flow (`FLOW WORKFLOW`, `NOT a Start Frame`, `select @`, `[Omni Flash`), mỗi ý xuất hiện 1 lần, giữ nguyên tag `@GiongChinhReview` trên Omni và `0` dấu `@` trên Lite, bảo toàn thoại BOSS nhập.
    - Áo không ngăn giữ nguyên 2 điểm nối (`Continue from Scene 1/2 end pose`), không lẫn `zipper`/`clasp`/`compartment`/`mở khóa`/`ngăn`.
- **Server & DB thật (sau sửa):** `http://127.0.0.1:8788/api/health` (`ok: True`, `ui_build: "2.6"`), `data/affili_studio.db` nguyên vẹn `39` dự án (`d439ecb3cc88` giữ `omni_flash`).

## 3. Phân biệt phạm vi kiểm tra

- Kiểm tra mới xác minh văn bản sao chép/xuất offline (`0` credit); chất lượng video và giọng nói thực tế khi tạo trên Google Flow chưa kiểm chứng (`COMMERCIAL_ACCEPTANCE_PENDING`). Không chạy full suite, FFmpeg, tạo MP4 hay gọi API/Flow.
