# TASK-004_TEST — FLOW REFERENCE CONTINUITY (ĐỒNG NHẤT TOÀN VIDEO)

- **TASK_ID:** `TASK-004`
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `7888bfadaee125da837ceba1d8026e1eaa403a2a`
- **IMPLEMENTATION_COMMIT:** `f493069e051405cfb711edee444088bef4132778`
- **ADDITIONAL_COST_VND:** `0`

## 1. Đo kiểm BEFORE vs AFTER (dùng dữ liệu giả lập offline)

- **BEFORE (`7888bfad`):**
  - `BEFORE_HAS_CONTINUITY_PROFILE`: `False`
  - `BEFORE_SCENE_IMAGE_NAMES`: `['product_1_3ad81.png', 'product_2_51aa3.png', 'product_3_d4731.png']` (xoay vòng ảnh khác nhau cho từng cảnh thay vì khóa Ảnh gốc `#1`)
  - `BEFORE_EXPORT_HAS_INGREDIENTS_GUIDE`: `False`
  - `BEFORE_EXPORT_HAS_FRAMES_DEFAULT`: `True`
- **AFTER (`f493069e`):**
  - `AFTER_HAS_CONTINUITY_PROFILE`: `True`
  - `AFTER_SCENE_IMAGE_URLS`: `['product_1_8714a.png', 'product_1_8714a.png', 'product_1_8714a.png']` (khóa `primary_anchor` Ảnh `#1` ở mọi cảnh)
  - `AFTER_EXPORT_HAS_INGREDIENTS_GUIDE`: `True`
  - `AFTER_EXPORT_HAS_PROGRESSION_TABLE`: `True`

## 2. Kết quả kiểm thử Targeted Suite & UI JavaScript (`jsc`)

Lệnh thực thi:
```bash
.venv/bin/pytest -v tests/test_flow_continuity.py tests/test_voice_consistency.py tests/test_pipeline.py
```

Kết quả: **`19 passed, 1 warning in 40.36s`** (0 failed, 0 skipped):
- `tests/test_flow_continuity.py` (`5/5 PASSED`):
  1. `test_1_continuity_profile_persisted_primary_anchor_never_rotated_and_no_fabrication` — PASSED
  2. `test_2_workflow_modes_voice_ref_fallback_and_frames_isolation` — PASSED
  3. `test_3_all_categories_state_progression_and_no_voice_ref_in_no_speech` — PASSED
  4. `test_4_stale_change_blocks_copy_export_while_preserving_clips_and_export_guide` — PASSED
  5. `test_5_single_scene_clip_review_and_isolated_replacement` — PASSED
- `tests/test_voice_consistency.py` (`9/9 PASSED`, gồm `test_9_frontend_app_js_copy_and_export_gate_via_jsc` kiểm tra `static/app.js` qua Apple `jsc`) — PASSED
- `tests/test_pipeline.py` (`5/5 PASSED`) — PASSED

## 3. Kết quả Full Suite tuần tự & đo tài nguyên MacBook M2 8GB

Lệnh thực thi:
```bash
/usr/bin/time -l .venv/bin/pytest -v
```

Kết quả: **`49 passed, 1 warning in 196.31s (0:03:16)`** (0 failed, 0 skipped):
- `tests/test_ai_bridge.py`: `6 passed`
- `tests/test_collaboration_protocol.py`: `5 passed`
- `tests/test_flow_continuity.py`: `5 passed`
- `tests/test_one_key_workflow.py`: `10 passed`
- `tests/test_pipeline.py`: `5 passed`
- `tests/test_video_timeline.py`: `9 passed`
- `tests/test_voice_consistency.py`: `9 passed`
- Tài nguyên tiến trình (`time -l`):
  - `real`: `196.65s`
  - `maximum resident set size`: `751271936` bytes (~716.5 MiB)
  - `peak memory footprint`: `600474632` bytes (~572.7 MiB)

## 4. Kiểm tra phạm vi, đường dẫn cá nhân, server live & quét bảo mật

- Khác biệt trên file cấm sửa (`app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`): `0` bytes.
- Đường dẫn cá nhân `/Users/` trong mã nguồn thay đổi và báo cáo: `0` hits.
- Server local `http://127.0.0.1:8788/api/health`: `HTTP 200`, có đủ `flow_workflow_modes`, `reference_asset_roles`, `clip_review_checklist`.
- Security scanner (`python3 AI_COLLABORATION/scripts/deliver_task.py scan`):
  - `status`: `PASS`
  - `scanned_files`: `94`
  - `scanned_index_blobs`: `94`
  - `scanned_history_blobs`: `186`
  - `scanned_zip_members`: `45`
  - `forbidden_files`: `[]`, `secret_hits`: `[]`, `history_findings`: `[]`, `unverified_files`: `[]`

## 5. Giới hạn đã ghi nhận trung thực

- Tất cả kiểm thử Flow/Gemini đều chạy offline (mock Gemini, chưa gọi Google Flow thật hay Internet TTS) để giữ `0 VNĐ` phát sinh.
- Tính khả dụng của `Video > Ingredients > Add > Voices` và chất lượng bám mẫu `@Voice` trên Google Flow phụ thuộc tài khoản BOSS đang sử dụng (chưa xác minh trên tài khoản thật nếu chưa chuyển trạng thái `confirmed`).
