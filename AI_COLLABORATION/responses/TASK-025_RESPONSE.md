# TASK-025 — RESPONSE REPORT

- **TASK_ID:** `TASK-025`
- **TASK_TITLE:** `Giữ vị trí đầu cọ liên tục khi quẹt son`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T14:05:09+07:00`
- **END_TIME:** `2026-12-18T14:06:38+07:00`
- **BASE_COMMIT:** `8d7a78bc19e7ab5ec097170fa14bf301b8c859f1`
- **IMPLEMENTATION_COMMIT:** `1870aff8bf70dad4072c577725c8bc19b8eaa65e`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Kiểm Chứng Độc Lập & Thay Đổi Tối Thiểu

- **Xác nhận phát hiện của SỐ 1 là chính xác:** trong `app/intelligence.py`, biến `ready` trước đó đặt đầu cọ `"just above the bare skin near the wrist"`, trong khi `moves` hạ xuống `"on the center of the back of the left hand (mid-hand, well below the knuckles)"`.
- **Sửa tối thiểu:**
  - `app/intelligence.py` (`resolve_scene_action_specs`, dòng `ready`): đổi vị trí chờ của đầu cọ sang `"just above the bare skin on the center of the back of the left hand (mid-hand, well below the knuckles)."` để khớp tuyệt đối với điểm hạ cọ ở Cảnh 2 và vệt son sang Cảnh 3.
  - `tests/test_flow_prompt_general.py`: cập nhật kỳ vọng kiểm thử ở `test_6_ingredients_independent_start_and_ftv_unchanged` và `test_export_preexisting_wand_contact_keeps_speech_and_edits`.

## 2. Trích Các Câu Chuyển Cảnh Đã Kiểm Tra (Temp DB)

- **Scene 1 End & Scene 2 Start (khớp 100%):**
  `Uncapped tube upright at upper left. Left hand palm down, nails visible, fingers up-frame. The back of the hand is clean and completely unmarked. Right hand grips the attached cap. Loaded wand tip hovers just above the bare skin on the center of the back of the left hand (mid-hand, well below the knuckles).`
- **Scene 2 End & Scene 3 Start (khớp 100%):**
  `Uncapped tube upright at upper left. Left hand palm down, fingers up-frame. One narrow 2 cm stripe sits on the center of the back of the left hand (mid-hand, well below the knuckles). Wand held still at frame right, off the skin.`

## 3. Kết Quả Kiểm Thử & Bước Tiếp Theo

- `13/13` pytest ngoại tuyến đạt (`1.15s`), bao gồm mẫu cũ trước/sau `TASK-023`, Copy từng cảnh / Copy toàn bộ / `.txt`, giữ lời thoại, giá và sửa tay.
- Không thay âm thanh, UI, không gọi Gemini API, Flow, render hay chạy `TASK-016`.
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định `TASK-025`. Không tự `APPROVED`.
