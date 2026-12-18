# TASK-026 — RESPONSE REPORT

- **TASK_ID:** `TASK-026`
- **TASK_TITLE:** `Giữ đầu cọ đúng mẫu và khung bàn kín khi xuất prompt son dùng cọ`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-18T14:45:42+07:00`
- **END_TIME:** `2026-12-18T14:47:54+07:00`
- **BASE_COMMIT:** `4f44a02d921c3cbff806c4b87454f69fed1587e9`
- **IMPLEMENTATION_COMMIT:** `ffb59bd2708586c0168fa4b170134c81b7172b20`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Thay Đổi Tối Thiểu Trong `app/intelligence.py` (`build_compact_flow_copy_prompt`)

- **Đồng bộ mô tả đầu cọ & nắp duy nhất (áp dụng chung cho cả nhánh có và không có `Photo details:` của `makeup_liquid_wand`):**
  - Bổ sung `wand_tip_lock` bằng cách diễn đạt khẳng định (không dùng từ phủ định `"spiral bristles"`, không gán màu cố định cho sản phẩm khác):
    `The lip wand has an elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface and a soft beveled edge, completely smooth and uniform. The only cap is permanently attached to the wand in the right hand from the first frame, with no spare cap on the tabletop.`
- **Khung bàn kín góc cao hướng xuống (chỉ cho `makeup_liquid_wand`, không ảnh hưởng sản phẩm khác):**
  - `High-angle downward POV filling the frame with the tabletop, tilted slightly so the upright label and open neck stay visible; only hands and product are in frame.`
  - Bỏ cụm phủ định `"no human face"` trên dòng `Hands:` và ghi rõ `entering from the bottom edge`.
- **Giữ nguyên 100%:** 1 nét quẹt giữa mu bàn tay, 2 điểm nối (`JOIN_1_2`, `JOIN_2_3`), lời thoại, giá, phần sửa tay, dự án cũ và sản phẩm khác (`fashion_garment`, `food`...).

## 2. Trích Đoạn Thực Xuất (Nhánh Có `Photo details:`)

```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting. High-angle downward POV filling the frame with the tabletop, tilted slightly so the upright label and open neck stay visible; only hands and product are in frame.
Product: Son kem 3CE Hazy Lip Clay 4g. Photo details: Rigid cylindrical red barrel, silver cap, tapered flocked tip. One rigid liquid lip color bottle stands on its base at upper left, open threaded neck visible, label facing camera. The lip wand has an elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface and a soft beveled edge, completely smooth and uniform. The only cap is permanently attached to the wand in the right hand from the first frame, with no spare cap on the tabletop. Match body and color to image #1 and applicator geometry to #2.
Hands: max 2 hands of same reviewer, natural short unpolished nails, same simple sleeves, entering from the bottom edge.
```

## 3. Kiểm Thử & Bước Tiếp Theo

- `14/14` pytest ngoại tuyến đạt (`1.36s`, bao gồm có/không `Photo details:`, sản phẩm khác `fashion_garment`, và dự án cũ).
- Local server `http://127.0.0.1:8788` đã khởi động lại theo mã mới.
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định `TASK-026`. Không tự `APPROVED`. `TASK-016` tiếp tục chờ.
