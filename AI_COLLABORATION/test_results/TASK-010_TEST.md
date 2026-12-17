# TASK-010_TEST — OFFLINE SCENE 2 LITE COPY CHECK

- **TASK_ID:** `TASK-010`
- **BASE_COMMIT:** `218833b71489de184e01d9280dedc8b17a4fea34`
- **IMPLEMENTATION_COMMIT:** `218833b71489de184e01d9280dedc8b17a4fea34` (không sửa code theo yêu cầu nhiệm vụ)
- **TEST_MODE:** Offline temp-DB check via `TestClient` + `GET /api/projects/{pid}/validated-flow-prompts?scene_id=...` (`0 VNĐ`, `0` Flow credits, `0` render, `0` API calls)

## 1. Cấu hình kiểm tra

- Sản phẩm: `Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g` (`3CE`, `makeup`, `auto`, `veo3_lite`, `Ingredients`, `female_north`, không VoiceRef, `9:16`, `3×8s`).
- Dữ liệu chạy trên thư mục tạm (`tempfile.TemporaryDirectory`), không chạm database thật (`39` dự án).

## 2. Kết quả kiểm tra Cảnh 2 (`1539` ký tự)

- `has_at_sign`: `False` (không có `@Voice`)
- `has_open_tube`: `True` (`the same untouched open tube stands upright on the tabletop`)
- `has_single_cap_wand`: `True` (`single-cap wand`)
- `has_left_back_stroke`: `True` (`Draw one short stroke on the back of the left hand as you speak.`)
- `has_color_after_swatch`: `True` (`4–6.5s: With the finished swatch visible, say “Mọi người nhìn màu son này.”`)
- `has_no_cap_click`: `True` (`no cap click or opening sound`)
- `has_open_the_cap`: `False` (không có thao tác mở nắp)
- **Ghi chú:** Dòng `Start:` vẫn giữ cụm `Continue directly from Scene 1 end pose:` nhưng đã mô tả đầy đủ lọ mở, cọ và tay trái úp ngay sau đó. Mới kiểm tra văn bản offline; chưa kiểm chứng video thật trên Flow.
