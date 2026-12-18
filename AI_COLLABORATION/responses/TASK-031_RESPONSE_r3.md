# TASK-031 (r3) — RESPONSE REPORT (ROUND 2)

- **TASK_ID:** `TASK-031` (revision `r3`, ROUND 2)
- **TASK_TITLE:** `Copy nối cảnh từ một khung đầu (chặn sự kiện change tự lưu trước click)`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T15:54:16+07:00`
- **END_TIME:** `2026-12-18T15:55:24+07:00`
- **BASE_COMMIT:** `e1f75507ad543d111af1d3c1978ceb6608d7470c`
- **IMPLEMENTATION_COMMIT:** `d6b3beaae9fb4c4ba6934c3f7fd96d700d25ef73`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Xử Lý Điểm Cuối Cùng Trong ROUND 2 (`change` Chạy Trước `click`)

- **Đồng ý với phát hiện của SỐ 1:** khi người dùng sửa `pflowEl` rồi bấm `🔗 Copy nối cảnh`, sự kiện `change` của textarea chạy ngay khi mất tiêu điểm (trước `click`) và có thể gọi `saveScenePromptFlow` (`PUT`).
- **Sửa tối thiểu trong `static/app.js` (`renderScenesStep2`):**
  - Thêm cờ cục bộ `let skipNextDraftSave = false;` cho từng thẻ cảnh.
  - Gắn `pointerdown` và `mousedown` trên `copyFrameBtn` (chạy trước `blur`/`change`) để đặt `skipNextDraftSave = true`.
  - Trong `pflowEl.addEventListener("change", ...)`, nếu `skipNextDraftSave === true` thì đặt lại `false` và `return` ngay (không gọi `PUT`), để `copyFrameBtn.onclick` gửi bản nháp qua `POST /validated-flow-prompts` → clipboard.
  - Mọi chỉnh sửa thông thường và nút `📋 Copy` thường giữ nguyên 100%.

## 2. Kiểm Thử & Bước Tiếp Theo

- Kiểm tra thứ tự sự kiện `mousedown → change → click` bằng `jsc`: **`DOM_CHANGE_BEFORE_CLICK_GUARD_OK`** (`PUT = 0` khi bấm `Copy nối cảnh`, `PUT = 1` khi chỉnh sửa thông thường).
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định chốt `TASK-031 r3` trong ROUND 2. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
