# TASK-008_RESPONSE — FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)

- **TASK_ID:** `TASK-008`
- **TASK_TITLE:** `FLOW COST GUIDANCE (CHỌN MODEL TIẾT KIỆM, TEST OFFLINE)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-17T13:10:03+07:00`
- **END_TIME:** `2026-12-17T13:18:27+07:00`
- **BASE_COMMIT:** `a5c933566cfdb0007574c66924ef537ca819564f`
- **IMPLEMENTATION_COMMIT:** `2e86d01a2f6f705b7e57065ff5dbe107ea0348f0`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING`
- **COST_IMPACT:** `0 VNĐ` (`0` Flow credits)

## 1. Tóm tắt thay đổi thực hiện

1. **Chỉnh nhãn `FLOW_MODELS` & thêm hướng dẫn chi phí trung thực (`app/intelligence.py`, `app/main.py`):**
   - Gỡ khẳng định sai `"tiết kiệm credit nhất"` khỏi `FLOW_MODELS["omni_flash"]["label"]`, thay bằng mô tả trung thực: hỗ trợ `Voices`, ước tính `~24 cr/cảnh x1`, `~48 cr/2 kq x2`.
   - Cập nhật `FLOW_MODELS["veo3_lite"]` nêu rõ là lựa chọn chi phí thấp hơn theo quan sát (`~10 cr/cảnh x1`), chỉ Ingredients ảnh, **chưa kiểm chứng chất lượng giọng/hình thật**; `veo3_fast` nhắc xem số credit hiển thị trực tiếp trên Flow.
   - Thêm hằng `FLOW_COST_GUIDANCE_VI` minh họa rõ cấu hình chạy Flow (`720p`, `8s`, `x1`: Lite `10 cr/cảnh`, `30/3 cảnh`; Omni `x1` ước tính `24/cảnh`, `72/3 cảnh`; `x2` `48/2 kết quả`, `144/3 cảnh`), ghi chú rõ hạn mức ngày không cộng dồn, giá credit có thể thay đổi và luôn đọc số credit hiển thị trên Flow trước khi tạo. Trả về qua `/api/health` và in thêm 1 dòng tham khảo trong `/export-flow-pack`.
2. **Hiển thị ghi chú gọn tại đúng vị trí chọn model hiện có (`static/index.html`, `static/app.js` `v2.5`):**
   - Thêm 1 dòng ghi chú chữ nhỏ `#flowModelCostHint` ngay dưới lưới `02 — CẤU HÌNH VIDEO` (dưới `#inpFlowModel`), tự cập nhật theo model đang chọn qua `updateFlowModelCostHint()`, và cập nhật 1 câu mô tả `#estDescText` cho tier `google_flow_135k`.
   - Không đổi `flow_model` mặc định (`omni_flash`), không tự đổi lựa chọn đã lưu của các dự án cũ, không thêm nút, ô nhập ngân sách hay dashboard mới, không giả mạo số dư API.

## 2. Kiểm tra Prompt Omni vs Lite & Bảo toàn dữ liệu

- Fixture `3×8s | 9:16 | female_north` chạy hoàn toàn offline (`0 VNĐ`, `0` credit): cả `omni_flash` (`[Omni Flash | 9:16 | 8s]`) và `veo3_lite` (`[Veo 3.1 Lite | 9:16 | 8s]`) đều giữ nguyên lời thoại ngắn TASK-007 (`<= 18` tiếng), Anchor `#1`, hướng dẫn khung cuối (`NOT a Start Frame`), và Lite tự tắt `@Voice` (`0` ký tự `@` trong prompt/copy-all).
- Chế độ nạp clip lẻ / thay 1 cảnh / xuất 1 nút / giữ âm gốc clip hoạt động bình thường trên fixture giả lập hết hạn mức (`1080×1920`, `30.0fps`, `720 frames`, `24.0s`). Toàn bộ 39 dự án thật (gồm `d439ecb3cc88`) giữ nguyên 100%.

## 3. FILES_MODIFIED & FUNCTIONS_MODIFIED

- `app/intelligence.py` (`FLOW_MODELS`, `FLOW_COST_GUIDANCE_VI`)
- `app/main.py` (`api_health`, `api_export_flow_pack`)
- `static/index.html` (`?v=2.5`, `#flowModelCostHint`)
- `static/app.js` (`state.flowCostGuidance`, `populateSelects`, `updateEstimates`, `updateFlowModelCostHint`, `hydrateProjectToUI`, `init`, `syncProjectContinuityIfExists`)
- `tests/test_flow_cost_guidance.py` (`test_1`..`test_3` mới)

## 4. TEST_COMMANDS & TEST_RESULTS

- Targeted pytest: `.venv/bin/pytest -v tests/test_flow_cost_guidance.py tests/test_pipeline.py` → **`8 passed, 1 warning in 27.50s`**.
- Full sequential pytest: `/usr/bin/time -l .venv/bin/pytest -v` → **`66 passed, 1 warning in 271.67s (0:04:31)`**, `0` failed, `0` skipped, exit `0` (`maximum resident set size = 809893888` bytes).
- Live server `http://127.0.0.1:8788/api/health` đã khởi động lại (`ok=True`, `version="2.2.0"`, `ui_build="2.5"`, nạp `flow_models` & `flow_cost_guidance_vi` mới).
- Chi tiết tại `AI_COLLABORATION/test_results/TASK-008_TEST.md`.

## 5. KNOWN_LIMITATIONS & NEXT_ACTION

- **Giới hạn hiện tại (`COMMERCIAL_ACCEPTANCE_PENDING`):** Số liệu credit trên Flow chỉ là minh họa tham khảo từ ảnh quan sát `17/12/2026` (`720p, 8s`); chất lượng giọng/hình của `Veo 3.1 Lite` chưa được kiểm chứng thực tế, và hạn mức ngày không cộng dồn vẫn do tài khoản Flow hiển thị trực tiếp.
- **NEXT_ACTION:** Chờ `SỐ 1` kiểm định kỹ thuật `TASK-008` (`2e86d01a2f6f705b7e57065ff5dbe107ea0348f0`); không yêu cầu BOSS chạy Flow hay tiêu thêm credit.
