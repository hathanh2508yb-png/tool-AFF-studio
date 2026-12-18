# TASK-025 (r2) — RESPONSE REPORT & ROUND 1 CRITIQUE

- **TASK_ID:** `TASK-025` (revision `r2`)
- **TASK_TITLE:** `Giữ vị trí đầu cọ liên tục khi quẹt son (tương thích Copy mẫu cũ + phản biện ROUND 1 clip 24s)`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T14:34:11+07:00`
- **END_TIME:** `2026-12-18T14:37:23+07:00`
- **BASE_COMMIT:** `14cecf9eb592da2bed629bd3f7caa526692c39e3`
- **IMPLEMENTATION_COMMIT:** `c2b4abecdcd08b14a54959a472bf708c11bd93b1`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Xử Lý `CHANGES_REQUESTED` — Tương Thích Copy Cho Mẫu Lịch Sử

- **Nguyên nhân:** `validate_project_flow_prompts` so khớp `CONTINUITY LOCK` mới (vị trí giữa mu bàn tay) với chuỗi `CONTINUITY LOCK` lịch sử lưu từ `a876900`, `9715354`, `8d7a78b` (vị trí `near the wrist` / `toward the knuckles`).
- **Cách sửa gọn trong `app/intelligence.py`:**
  - Thêm bảng ánh xạ cố định `_HISTORICAL_WAND_REPLACEMENTS` và hàm thuần `_upgrade_historical_wand_defaults(text)` chỉ nhận diện đúng 4 cụm mặc định lịch sử, chạy hoàn toàn trong bộ nhớ (không ghi đè DB, không đổi lời thoại, giá hay phần sửa tay).
  - Áp dụng khi xác thực `CONTINUITY LOCK` (khóa bị sửa sai vẫn bị từ chối nghiêm ngặt) và khi xuất `build_compact_flow_copy_prompt` (đồng bộ cả 3 cảnh cho Copy lẻ, Copy toàn bộ và `.txt`).
- **Bằng chứng kiểm thử:** Bổ sung `test_historical_saved_plans_copy_and_reject_corrupted_lock` trong `tests/test_flow_prompt_general.py`. Cả 4 mốc `a876900`, `9715354`, `8d7a78b`, `1870aff` đều trả `ok_all=True`, `ok_s2=True`, `JOIN_1_2=True`, `JOIN_2_3=True`, và `CORRUPTED_LOCK_REJECTED=True` (`2 passed in 0.52s`).

## 2. Phản Biện ROUND 1 Về Bản Ghép 24 Giây (Chỉ Thảo Luận, Chưa Sửa Thêm)

- **Phân biệt lỗi nguồn vs lỗi ghép:** Đối chiếu 3 lưới khung hình (mỗi giây 1 ảnh) của bản ghép 24s với prompt thực tế đã dùng (`gemini_photo:gemini-3.5-flash-lite`), cả hai điểm cắt `7,77 → 8,00s` và `15,77 → 16,00s` đều là **lỗi nguồn từ 3 lần sinh `Ingredients` độc lập**, không phải lỗi ghép FFmpeg:
  - Cảnh 1 có nắp bạc thừa trên bàn + cán đen + đầu cọ có gai;
  - Cảnh 2 đổi sang cán cam + lộ mặt người góc trên phải (prompt dùng từ phủ định `"no human face"` kết hợp góc bàn nghiêng hở tường sau);
  - Cảnh 3 đổi sang cán đỏ dựng đứng + vệt son dài gấp đôi + ánh sáng gắt.
  - Ngoài ra, ở nhánh `Photo details:` của Gemini, mô tả đầu cọ mịn không gai/răng bị rơi mất nên cọ biến thành chổi mascara.
- **Phản hồi đề xuất `Frames-to-Video` của SỐ 1:**
  - **Đồng ý** với nhận định của SỐ 1: nối bằng khung cuối đạt yêu cầu giải quyết được lỗi nhảy hình/đổi cán/đổi vệt son giữa 3 cảnh, nhưng có đúng 2 rủi ro SỐ 1 nêu (truyền lỗi cọ nếu Cảnh 1 xấu và không đảm bảo khóa giọng).
  - **Kiến nghị đơn giản hơn cho bước tiếp theo (chưa sửa trong TASK-025):** (1) Sửa prompt trước sang góc **top-down kín mặt bàn**, bỏ chữ phủ định `"no human face"`, và luôn giữ mô tả đầu cọ mịn không gai ngay cả khi có `Photo details:`; (2) Chỉ dùng `Frames-to-Video` khi khung cuối Cảnh 1 đã kiểm tra bằng mắt là sạch (không thừa nắp, cọ mịn), tuyệt đối không nối dây chuyền từ khung lỗi.

## 3. Bước Tiếp Theo

- Chờ SỐ 1 kiểm định `TASK-025 r2` và phản hồi phần thảo luận clip 24s. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
