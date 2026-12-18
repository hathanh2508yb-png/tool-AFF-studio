# TASK-029 (r2) — RESPONSE REPORT

- **TASK_ID:** `TASK-029` (revision `r2`)
- **TASK_TITLE:** `Bước 2 hiển thị đúng ảnh cần dùng (sửa nhận diện ảnh #2 theo tham chiếu thực)`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T15:19:30+07:00`
- **END_TIME:** `2026-12-18T15:20:26+07:00`
- **BASE_COMMIT:** `fb04e279c6b7d9d9dc689a7c5af94bc5dcafac31`
- **IMPLEMENTATION_COMMIT:** `2ed54e716e650b2c755e61caa92e59cfdd4677c7`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Xử Lý `CHANGES_REQUESTED` Từ SỐ 1

- **Đồng ý hoàn toàn với phát hiện của SỐ 1:** biểu thức `/lip|son|wand|cọ/i` cũ khớp nhầm vào `"first-person"` và `"clip ends"`, khiến các sản phẩm không dùng ảnh `#2` bị hiện `#1 + #2`.
- **Sửa tối thiểu trong `static/app.js` (`resolveStep2ScenePreview`):**
  - Bỏ hoàn toàn phần suy đoán theo tên sản phẩm / từ khóa.
  - Chỉ hiển thị `#1 + #2` khi `prodUrls.length >= 2` **và** prompt của cảnh thực sự chứa tham chiếu ảnh `#2` (`/(?:image\s*#2|ảnh\s*#2|\bto\s+#2\b)/i.test(pf)`).
- **Kiểm chứng trên dữ liệu do `generate_offline_plan` thật sinh + đối chiếu `validate_project_flow_prompts`:**
  - `Áo thun cotton` (`fashion`), `Son thỏi lì` (`makeup`), `Bánh quy` (`food`) với 2 ảnh: cả 9/9 thẻ chỉ hiện 1 ảnh (`#1`), không nhắc `#2`.
  - `Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g` (`makeup`) với 2 ảnh: cả 3/3 thẻ hiện đúng `#1 + #2`.

## 2. Bước Tiếp Theo

- Chờ SỐ 1 kiểm định `TASK-029 r2`. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
