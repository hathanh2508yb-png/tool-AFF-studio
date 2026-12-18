# TASK-031 — RESPONSE REPORT

- **TASK_ID:** `TASK-031`
- **TASK_TITLE:** `Copy nối cảnh từ một khung đầu, giữ kịch bản đã lưu`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T15:33:36+07:00`
- **END_TIME:** `2026-12-18T15:36:06+07:00`
- **BASE_COMMIT:** `b6bae0c721b4c0aae1800459b8dee77c754f978c`
- **IMPLEMENTATION_COMMIT:** `359e36b097c317d88950e850eb7eb897e0aba0e5`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Thay Đổi Tối Thiểu

- **`app/intelligence.py`** (`adapt_copy_prompt_for_frame_continue`, `validate_project_flow_prompts`):
  - Thêm tham số tùy chọn `frame_continue: bool = False`. Khi `True` ở Cảnh 2–3, chuyển đổi **trong bộ nhớ** trên bản Copy đã xác thực: thay câu tham chiếu `#1`/`#2` bằng `Continue directly from the single start frame extracted from the end of Scene {prev}; keep the exact tube, single attached cap-wand, hands, and lighting from that start frame without re-opening the cap.` và thêm `Continue directly from Scene {prev} end pose: ` ở đầu `Start:`.
  - Giữ nguyên 100% lời thoại tiếng Việt, giá, nhịp thời gian, `Photo details:`, chỉnh tay, Cảnh 1, Copy thường, `.txt`, workflow toàn dự án và DB.
- **`app/main.py`:** `GET /api/projects/{project_id}/validated-flow-prompts` nhận thêm query `frame_continue: bool = False`.
- **`static/app.js`:** Thêm nút **`🔗 Copy nối cảnh`** ngay cạnh nút `📋 Copy` ở Cảnh 2 và Cảnh 3 (gọi `copyValidatedSceneFlow(sc.id, pflowEl.value, true)`). Không thêm bước duyệt hay đổi luồng cũ.

## 2. Trích Đoạn Liên Quan (Cảnh 2 `frame_continue=true`)

- `Product: ... Continue directly from the single start frame extracted from the end of Scene 1; keep the exact tube, single attached cap-wand, hands, and lighting from that start frame without re-opening the cap.`
- `Start: Continue directly from Scene 1 end pose: Uncapped tube upright at upper left. Left hand palm down, nails visible, fingers up-frame. The back of the hand is clean and completely unmarked...`

## 3. Kiểm Thử & Bước Tiếp Theo

- `test_frame_continue_copy_scenes_2_and_3_preserves_db_and_regular_copy`: **1 passed in 0.56s** + `static/app.js`: **JSC_OK**. Local server `http://127.0.0.1:8788` đã khởi động lại theo mã mới.
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định `TASK-031`. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
