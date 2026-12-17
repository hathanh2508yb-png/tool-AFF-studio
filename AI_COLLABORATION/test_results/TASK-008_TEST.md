# TASK-008_TEST — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)

- **TASK_ID:** `TASK-008`
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `a5c933566cfdb0007574c66924ef537ca819564f`
- **IMPLEMENTATION_COMMIT:** `2e86d01a2f6f705b7e57065ff5dbe107ea0348f0`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING` (chưa tạo clip thật trên Lite hay chạy thêm Flow; không yêu cầu BOSS tiêu thêm credit để nghiệm thu phần mềm)
- **ADDITIONAL_COST_VND:** `0` (`0` Flow credits)

## 1. Bằng chứng nhãn & fixture 3×8s POV 9:16 Nữ Bắc (Omni Flash vs Veo 3.1 Lite)

- **Nhãn `FLOW_MODELS` sau chỉnh sửa:**
  - `omni_flash`: `Omni Flash (Google Flow — hỗ trợ Voices; ước tính ~24 cr/cảnh x1, ~48 cr/2 kq x2)` (đã bỏ `"tiết kiệm credit nhất"`).
  - `veo3_lite`: `Veo 3.1 Lite (Google Flow — chi phí thấp hơn theo quan sát: ~10 cr/cảnh x1; chỉ Ingredients ảnh, chưa kiểm chứng giọng/hình)`.
  - `veo3_fast`: `Veo 3.1 Fast (Google Flow — có tiếng, chỉ Ingredients ảnh; xem credit hiển thị trên Flow)`.
- **Đối chiếu Omni vs Lite trên fixture `3×8s | 9:16 | female_north` (`Anchor=anchor_1.png`):**
  - `omni_flash` (`eff_wf=ingredients_voice_ref`, `voice_ref_effective=True`):
    - Cảnh 1..3 bắt đầu `[Omni Flash | 9:16 | 8s]`, giữ `Anchor` ở cả 3 cảnh, Cảnh 2–3 ghi chú gắn khung cuối là nguyên liệu bổ sung (`NOT a Start Frame`), cho phép `@GiongChinhReview`, thoại ngắn TASK-007 đạt `<= 18` tiếng (`speech_warnings=[]`).
  - `veo3_lite` (`eff_wf=prompt_only_ingredients`, `voice_ref_effective=False`):
    - Cảnh 1..3 bắt đầu `[Veo 3.1 Lite | 9:16 | 8s]`, **`0` thẻ `@Voice` trong toàn bộ prompt & copy-all**, giữ `Anchor` ở cả 3 cảnh, Cảnh 2–3 ghi chú khung cuối (`NOT a Start Frame`), thoại ngắn TASK-007 đạt `<= 18` tiếng (`speech_warnings=[]`), export `.txt` ghi rõ `TẮT (không dùng @Voice)` và kèm `FLOW_COST_GUIDANCE_VI`.
- **Thay riêng cảnh & xuất 1 nút khi hết hạn mức (offline MP4):**
  - Nạp 3×8s MP4 vào dự án Lite, xuất 1 nút ra `1080×1920`, `30.0fps`, `720 frames`, `24.0s`, giữ âm gốc clip (`keep_clip_audio=True`, `bgm_choice="none"`, 0 cuộc gọi TTS); thay riêng Cảnh 2 giữ nguyên byte Cảnh 1 & 3 và xuất lại `720 frames / 24.0s` bình thường.

## 2. Targeted Tests & Full Suite tuần tự (`time -l`)

- **Targeted run:**
  ```bash
  .venv/bin/pytest -v tests/test_flow_cost_guidance.py tests/test_pipeline.py
  ```
  - Kết quả: **`8 passed, 1 warning in 27.50s`**, exit code `0`.

- **Full sequential run:**
  ```bash
  /usr/bin/time -l .venv/bin/pytest -v
  ```
  - **Exit code:** `0`
  - **Tổng hợp:** **`66 passed, 1 warning in 271.67s (0:04:31)`** (`0` failed, `0` skipped).
  - Phân bố theo từng file:
    - `tests/test_ai_bridge.py`: `6 passed`
    - `tests/test_collaboration_protocol.py`: `5 passed`
    - `tests/test_commercial_acceptance.py`: `6 passed`
    - `tests/test_flow_continuity.py`: `8 passed`
    - `tests/test_flow_cost_guidance.py`: `3 passed` (mới cho TASK-008)
    - `tests/test_one_key_workflow.py`: `10 passed`
    - `tests/test_pipeline.py`: `5 passed`
    - `tests/test_simple_flow_prompts.py`: `5 passed`
    - `tests/test_video_timeline.py`: `9 passed`
    - `tests/test_voice_consistency.py`: `9 passed`
  - Tài nguyên tiến trình (`time -l`, chỉ tính tiến trình pytest, không phải tổng RAM toàn máy):
    - `real`: `271.88`s (`987.37`s user, `89.75`s sys)
    - `maximum resident set size`: `809893888` bytes
    - `peak memory footprint`: `608896080` bytes

## 3. Server Live, Phạm Vi & Bảo Mật

- Không gọi mạng Gemini / Google Flow / TTS; không tiêu bất kỳ credit nào; toàn bộ 39 dự án thật (gồm `d439ecb3cc88`) nguyên vẹn 100%.
- Server local `http://127.0.0.1:8788/api/health` đã khởi động lại sạch (`ok=True`, `version="2.2.0"`, `ui_build="2.5"`, nạp `flow_models` & `flow_cost_guidance_vi` mới; HTML nạp `app.js?v=2.5` & `#flowModelCostHint`).
- Khác biệt trên `app/db.py`, `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`: `0` bytes; đường dẫn cá nhân trong diff & báo cáo: `0` hits.
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`scanned_files: 115`, `scanned_index_blobs: 115`, `scanned_history_blobs: 251`, `scanned_zip_members: 45`, `forbidden_files: []`, `secret_hits: []`, `history_findings: []`, `unverified_files: []`).
- `.venv/bin/python -m ai_bridge.one_key status`: `validation_errors: []`.
