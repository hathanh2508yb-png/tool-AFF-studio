# TASK-009_TEST — OFFLINE STRUCTURE-AWARE FLOW PROMPT VERIFICATION

- **TASK_ID:** `TASK-009` (`r2`)
- **BASE_COMMIT:** `fe381832a3e92efcd375e335ccf18667ed84488f`
- **IMPLEMENTATION_COMMIT:** `3b23c4e76b8c9973adf9a23d6077faec1fa605ca`
- **TEST_MODE:** Offline unit/integration prompt tests only (`0 VNĐ`, `0` Flow credits, `0` API calls, `0` FFmpeg/MP4 renders)

## 1. Lệnh kiểm thử đã chạy

```bash
.venv/bin/pytest -v \
  tests/test_flow_prompt_general.py \
  tests/test_simple_flow_prompts.py::test_1_boss_makeup_fixture_concise_dialogue_and_clean_3_scene_prompts \
  tests/test_flow_cost_guidance.py::test_2_offline_fixture_3x8s_pov_9_16_north_female_omni_vs_lite \
  tests/test_pipeline.py::test_multiniche_pov_plans_and_cost_estimator
```

## 2. Kết quả thực tế

- **Pytest offline:** **`7 passed, 1 warning in 0.57s`** (`0` failed).
  - **Cả 7 nhóm sản phẩm (`makeup`, `beauty`, `food`, `fashion`, `home`, `tech`, `general`):** kiểm tra đồng bộ `SCENE_PROGRESSIONS`, `CATEGORIES[*]["actions"]`, `CATEGORIES[*]["sfx_cues"]` và `_build_flow_pov_prompt`; mọi nhóm đều có `Start` / `Move` / `End` rõ hai điểm nối (`Cảnh 1→2`, `Cảnh 2→3`), âm thanh khớp thao tác, `speech_warnings == []`, `validated-flow-prompts` 200 OK và `export-flow-pack` 200 OK.
  - **Son kem có cọ (`3CE Hazy Lip Clay 4g`, `3×8s`, `9:16`, `female_north`, `omni_flash` & `Romand` `Lite`/`no_speech`):**
    - `Ingredients`: ảnh đóng nắp chỉ dùng làm mẫu nhận diện (`Use the photo for packaging, color, and logo details only. Only the tube carries the logo from the photo.`), Cảnh 1 thân son mở đứng trên bàn + tay phải cầm cọ gắn nắp duy nhất + tay trái úp cạnh lọ (không tiếng bật nắp); Cảnh 2 giữ bố cục, `0–3s` quẹt 1 nét lên mu tay trái cùng câu `"Mình quẹt thử một nét nhé."`, `3–4s` nhấc cọ sang bên, `4–6.5s` `"Mọi người nhìn màu son này."`, `6.5–8s` giữ yên im lặng, không lặp thoại, không `tán nhẹ`; Cảnh 3 giữ cọ và lọ đúng vị trí, nghiêng nhẹ mu tay xem lại vệt son, không chỉ giỏ hàng.
    - `Frames-to-Video`: Cảnh 1 bắt đầu từ lọ đóng khớp ảnh đầu, mở nắp rút cọ 1 lần và dừng đúng tư thế đầu Cảnh 2.
    - **Son thỏi (`Son Thỏi Lì Matte 05`):** dùng `makeup_stick_lip`, không có chữ `wand` hay quy trình cọ.
  - **Áo không ngăn (`Áo Thun Cotton Form Rộng`) & thiết bị thiếu dữ liệu nút/nắp (`Kệ Inox Nhà Bếp Đa Năng`, `Giá Đỡ Nhôm Điện Thoại`):** không có `zipper`/`unzip`/`clasp`/`compartment`/`mở khóa`/`ngăn` trên áo; không tự bịa nút, nắp hay đèn LED trên thiết bị thiếu dữ liệu; dùng thao tác nghiêng nhẹ soi chất liệu/bề mặt trên bàn.
  - **Đường tạo lại & sửa thoại người dùng:** tạo lại `generate-plan` (offline) 2 lần ra kết quả đồng bộ; `PUT /api/projects/{pid}/scenes/{sid}` sửa 2 câu thoại Cảnh 2 giữ nguyên hợp lệ và đồng bộ `voiceover_vi`; `validate_and_enforce_plan_locks` xử lý câu thoại quá dài trên mẫu timed `Say` không nhân đôi khối `Dialogue`.
- **Server & DB thật (sau sửa):** `http://127.0.0.1:8788/api/health` (`ui_build: "2.6"`, `ok: True`), `data/affili_studio.db` giữ nguyên `39` dự án (`d439ecb3cc88` giữ `omni_flash`).

## 3. Phân biệt kiểm tra văn bản với chất lượng video

- Kết quả trên mới kiểm chứng **cấu trúc văn bản prompt, điểm nối logic và đồng bộ âm thanh/lời thoại ở chế độ offline**. Chất lượng video và giọng nói thực tế khi tạo trên Google Flow **chưa được kiểm chứng** (`COMMERCIAL_ACCEPTANCE_PENDING`). Không chạy full suite, FFmpeg, tạo MP4 hay gọi Flow/API trả phí.
