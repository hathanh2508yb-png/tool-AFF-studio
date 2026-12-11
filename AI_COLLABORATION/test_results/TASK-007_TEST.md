# TASK-007_TEST — SIMPLE FLOW PROMPTS (LỜI THOẠI NGẮN, THAO TÁC ĐƠN GIẢN)

- **TASK_ID:** `TASK-007`
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `eed9cdae21c66e43531df4de069f2a09438b68b2`
- **IMPLEMENTATION_COMMIT:** `fc873bea20d166994bc1f72763e46a81a7e5ba14`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING` (chất lượng hình/giọng thật chỉ xác minh khi BOSS chủ động tạo clip mới bằng ngân sách hiện có; không yêu cầu BOSS tạo clip mới để nghiệm thu phần mềm)
- **ADDITIONAL_COST_VND:** `0`

## 1. Đối chiếu Before vs After trên Fixture BOSS (`Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g`, props dài 16 từ, 246.000đ, 3×8s, `female_north`, `auto`)

- **Before (`eed9cdae...`):**
  - Cảnh 1 (`27` từ, `7.11–9.64s`, `over=True`): `"Thỏi Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g này cầm thực tế nhìn vỏ khá chắc tay, cùng mình xoay xem chi tiết nhé."` + `action` yêu cầu vặn nhẹ nắp ở cuối (`slightly twisting the cap`).
  - Cảnh 2 (`36` từ, `9.47–12.86s`, `over=True`): `"Quệt thử một nét lên mu bàn tay đây ạ: chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh, sắc màu lên khá rõ dưới ánh sáng tự nhiên."` + `action` nối mở nắp + rút cọ + quệt + dùng đầu ngón tay tán/feather.
  - Cảnh 3 (`20` từ, `5.26–7.14s`): `"Chất lì mịn dễ tán trên da — giá khoảng 246 nghìn đồng, mình gắn ở giỏ hàng góc trái nhé."` + `SFX` chung chứa tiếng click nắp ở cả 3 cảnh; bối cảnh `auto` tự thêm chậu cây & ly/sổ.
- **After (`fc873bea...`):**
  - Cảnh 1 (`14` từ / `18` tiếng quy đổi, tối đa khuyến nghị `18` tiếng, ước tính `4.74–6.43s`, `over=False`): `"Xem cận vỏ Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g nhé."` + đóng kín hoàn toàn (`do not twist cap, do not open, do not swatch`), tối đa 2 tay, không click nắp.
  - Cảnh 2 (`11` từ / `11` tiếng quy đổi, ước tính `2.89–3.93s`, `over=False`): `"Mình mở nắp quệt một nét lên tay xem chất nhé."` + mở nắp và quệt một nét sạch giữ thân son rõ trong tay/bàn (`never vanish`), không tán thêm bằng đầu ngón tay, SFX khớp mở nắp + quệt.
  - Cảnh 3 (`11` từ / `15` tiếng quy đổi, ước tính `3.95–5.36s`, `over=False`): `"Giá khoảng 246 nghìn đồng, mình gắn giỏ góc trái nhé."` + giữ nguyên vệt son & thân son cạnh nhau nghiêng nhẹ, cấm thêm bàn tay thứ 3 (`never add a third hand`), cấm tán/quệt lại, cấm chỉ giỏ hàng, SFX chỉ room tone (không tiếng click nắp).
  - Bối cảnh `auto`: mặt bàn gỗ trơn tối giản, không chậu cây/gương/chai nước hoa thừa. Ingredients hướng dẫn giữ Ảnh gốc `#1` ở cả 3 cảnh và có thể gắn khung cuối cảnh trước làm nguyên liệu hình ảnh bổ sung (ghi rõ `NOT a Start Frame`).

## 2. Targeted Tests & Full Suite tuần tự (`time -l`)

- **Targeted run:**
  ```bash
  .venv/bin/pytest -v tests/test_simple_flow_prompts.py tests/test_voice_consistency.py tests/test_flow_continuity.py tests/test_pipeline.py
  ```
  - Kết quả: **`27 passed, 1 warning in 76.07s (0:01:16)`**, exit code `0`.

- **Cập nhật semantics test cũ (theo chỉ đạo TASK-007):**
  - `tests/test_voice_consistency.py::test_3_long_prices_and_speech_duration_estimate_warnings`: `generate_offline_plan` trên cảnh `4s` chủ động chọn câu thoại ngắn hoàn chỉnh (`speech_warnings == []`, không cắt ngang từ, chuyển giá `12_450_500` sang CTA xem giỏ hàng mà không làm sai giá), còn `estimate_speech_duration_vi` trực tiếp vẫn đếm bảo thủ cả số/chữ viết tắt và bật cảnh báo ước tính (`is_over_estimate=True`, `is_audio_measurement=False`) cho câu quá dài.

- **Full sequential run:**
  ```bash
  /usr/bin/time -l .venv/bin/pytest -v
  ```
  - **Exit code:** `0`
  - **Tổng hợp:** **`63 passed, 1 warning in 258.62s (0:04:18)`** (`0` failed, `0` skipped).
  - Phân bố theo từng file:
    - `tests/test_ai_bridge.py`: `6 passed`
    - `tests/test_collaboration_protocol.py`: `5 passed`
    - `tests/test_commercial_acceptance.py`: `6 passed`
    - `tests/test_flow_continuity.py`: `8 passed`
    - `tests/test_one_key_workflow.py`: `10 passed`
    - `tests/test_pipeline.py`: `5 passed`
    - `tests/test_simple_flow_prompts.py`: `5 passed` (mới cho TASK-007)
    - `tests/test_video_timeline.py`: `9 passed`
    - `tests/test_voice_consistency.py`: `9 passed`
  - Tài nguyên tiến trình (`time -l`, chỉ tính tiến trình pytest, không phải tổng RAM toàn máy):
    - `real`: `258.92`s (`929.16`s user, `87.35`s sys)
    - `maximum resident set size`: `794640384` bytes
    - `peak memory footprint`: `602407944` bytes

## 3. Server Live, Phạm Vi & Bảo Mật

- Không gọi mạng Gemini / Google Flow / TTS thật; không tiêu bất kỳ credit nào của BOSS.
- Toàn bộ 39 dự án DB thật (gồm `d439ecb3cc88`) nguyên vẹn 100%.
- Server local `http://127.0.0.1:8788/api/health` đã khởi động lại sạch (`ok=True`, `version="2.2.0"`, `ui_build="2.4"`, `one_click_export=True`, `pov_settings.auto` tối giản).
- Khác biệt trên `app/video_engine.py`, `static/`, `ai_bridge/`, `AI_COLLABORATION/scripts/`: `0` bytes.
- Đường dẫn cá nhân trong diff & báo cáo: `0` hits.
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`scanned_files: 110`, `scanned_index_blobs: 110`, `scanned_history_blobs: 238`, `scanned_zip_members: 45`, `forbidden_files: []`, `secret_hits: []`, `history_findings: []`, `unverified_files: []`).
- `.venv/bin/python -m ai_bridge.one_key status`: `validation_errors: []`.
