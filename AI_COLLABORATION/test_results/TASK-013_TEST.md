# TASK-013_TEST — VERIFY LOCAL VERSION & OFFLINE SCENE 2 LITE COPY

- **TASK_ID:** `TASK-013`
- **BASE_COMMIT:** `a3efb21c1272f0772626df46cd5758fb5e0f82ad` (chứa `e622d9d19db03a98709f2d23480ea2660345c54a`)
- **IMPLEMENTATION_COMMIT:** `a3efb21c1272f0772626df46cd5758fb5e0f82ad` (không sửa code)
- **TEST_MODE:** Offline `TestClient` trên dữ liệu mẫu tạm (`tempfile.TemporaryDirectory`) + kiểm tra `/api/health` trên `127.0.0.1:8788` sau khi khởi động lại riêng AFFILI Studio (`0 VNĐ`, `0` credit, `0` render)

## 1. Kết quả kiểm tra phiên bản & môi trường

- `git merge-base --is-ancestor e622d9d19db03a98709f2d23480ea2660345c54a HEAD` → `ANCESTOR_E622D9D_OK`.
- Đã khởi động lại riêng tiến trình `uvicorn` cục bộ trên `127.0.0.1:8788` → `live_health: True 2.2.0 2.6`.
- Không chạm database thật (`39` dự án), không chạm clip cũ, không chạy toàn bộ test suite.

## 2. Kết quả kiểm tra Cảnh 2 (`veo3_lite`, `Ingredients`, `3×8s`, `female_north`, `9:16`)

- **Lọ ngoài khung:** `The tube stays outside the crop.` → Đạt.
- **Mu tay sạch:** `The back of the hand is clean and completely unmarked.` → Đạt.
- **Màu chỉ xuất hiện khi cọ chạm da:** `Color appears only behind the moving tip on contact.` → Đạt.
- **Thoại nhận xét sau quẹt:** `4–6.5s: Hold the wand at frame right. With the finished swatch visible, say “Một lớp lên màu thế này.”` → Đạt.
- **Một người nói:** `One speaker. Each line once. No echo or background voices.` (`0` `@Voice`) → Đạt.
