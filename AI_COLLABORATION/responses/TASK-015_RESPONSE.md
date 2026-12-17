# TASK-015 — RESPONSE REPORT

- **TASK_ID:** `TASK-015`
- **TASK_TITLE:** `Giữ thân son trong khung và đầu cọ mịn khi thử màu`
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **START_TIME:** `2026-12-17T21:39:04+07:00`
- **END_TIME:** `2026-12-17T21:43:23+07:00`
- **BASE_COMMIT:** `8120c9d235fb355497587d39f78e6f6607e126ca`
- **IMPLEMENTATION_COMMIT:** `fc6f73aeb0e10e96309162c1fadbb89c76a846fe`
- **TASK_STATUS:** `READY_FOR_REVIEW`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING` (chỉ kiểm tra offline trên prompt copy; chưa tạo video mới trên Flow)
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits

## 1. Vấn Đề Đã Xử Lý & Nguyên Nhân

- Trong chế độ `Ingredients` của `makeup_liquid_wand` (`app/intelligence.py`, hàm `resolve_scene_action_specs`), Cảnh 2 và Cảnh 3 trước đây đặt `close = "Close-up of hands and wand. The tube stays outside the crop. "`, `detail_crop = True`, và `use_photo_reference_note = "Match the cap finish to the reference."`. Cách viết này đẩy thân son ra ngoài khung ở Cảnh 2–3 và không mô tả rõ đầu cọ doe-foot oval phẳng mịn, dẫn tới cảnh thử màu trên Flow bị mất thân son trong khung và đầu cọ dễ biến dạng thành đầu rãnh/chải mascara.

## 2. File & Hàm Đã Sửa

- `app/intelligence.py` — `resolve_scene_action_specs()` (chỉ nhánh `Ingredients` của `structure == "makeup_liquid_wand"`):
  - Bỏ cụm `"Close-up of hands and wand. The tube stays outside the crop. "` và bỏ `detail_crop = True` ở `Ingredients`.
  - Gắn đồng bộ 2 câu mô tả bố cục thân son mở nắp đặt cố định góc trên trái + đầu cọ oval doe-foot mịn (không hardcode hãng hay màu nắp) vào `use_photo_reference_note` cho cả 3 cảnh (`scene1`, `scene2`, `scene3`), bảo đảm kể cả khi sao chép lẻ từng cảnh vẫn giữ đủ bố cục và hình dáng đầu cọ.
  - Thống nhất `ing_parked = "Uncapped tube upright at upper left. "` cho `Start`/`End` cả 3 cảnh để 2 điểm nối (`Scene 1 End == Scene 2 Start`, `Scene 2 End == Scene 3 Start`) khớp nguyên văn.
  - Giữ nguyên động tác quẹt 1 nét trên mu bàn tay trái sạch, nhịp thời gian (`0–3s`, `3–4s`, `4–6.5s`, `6.5–8s`) và 2 câu thoại tiếng Việt hiện tại; bổ sung rõ `"Do not return the wand to the tube neck."` ở bước `3–4s` và `forbidden` của Cảnh 2.
  - Giữ nguyên 100% nhánh `Frames-to-Video`, các loại sản phẩm khác, phần chỉnh sửa tay của BOSS và dữ liệu đã lưu.
- `tests/test_flow_prompt_general.py` & `tests/test_simple_flow_prompts.py`: cập nhật kỳ vọng cho `Ingredients` mới (`test_2`, `test_5`, `test_6`, `test_lip_clay_with_food_default_create_edit_and_export`, `test_1`).

## 3. Prompt Cảnh 2 Thực Tế Đã Sao Chép (Lite `Ingredients` `3×8s`)

```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting. Keep packaging, color, scale, and label matched to the photo.
Product: Son kem bùn mịn lì 3CE Hazy Lip Clay 4g. One uncapped lip tube stands upright and still on the upper-left tabletop throughout, clear of both hands and the wand path. Its open neck is visible and its label faces the camera. Match the tube and cap to the reference. The only cap is the wand handle in the right hand. The lip wand has a small, slightly flattened oval doe-foot tip with a smooth, fine velvet surface and a soft rounded edge. Its shape stays constant as it turns, free of ridges, teeth or spiral bristles.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: Uncapped tube upright at upper left. Left hand palm down, nails visible, fingers up-frame. The back of the hand is clean and completely unmarked. Right hand grips the attached cap. Loaded wand tip hovers just above the bare skin near the wrist.
0–3s: Say “Mình quẹt thử một nét nhé.” Touch the tip to bare skin near the wrist. Drag it 2 cm toward the knuckles in one pass. Color appears only behind the moving tip on contact.
3–4s: Lift straight off the skin and move right, away from the hand. Do not return the wand to the tube neck.
4–6.5s: Hold the wand at frame right. With the finished swatch visible, say “Một lớp lên màu thế này.”
6.5–8s: Hold this pose in silence.
End: Uncapped tube upright at upper left. Left hand palm down, fingers up-frame. One narrow 2 cm stripe runs toward the knuckles on the back of the hand near the wrist. Wand held still at frame right, off the skin.
Audio: Quiet room tone only. No cap click or added effects. Voice: Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace. One speaker. Each line once. No echo or background voices. Only room tone in gaps.
```

## 4. Kết Quả Kiểm Thử & Bằng Chứng

- 5/5 test offline có liên quan: **PASSED** (`0.77s`). Chi tiết tại `AI_COLLABORATION/test_results/TASK-015_TEST.md`.
- Kiểm tra offline trên DB tạm (`veo3_lite`, `Ingredients`, `3×8s`):
  - `OUTSIDE_CROP_FOUND = False` trên cả 3 cảnh.
  - `S2_SINGLE_MATCH = True` (copy lẻ Cảnh 2 giống hệt copy toàn bộ).
  - `JOIN_1_2_EXACT = True` (`Scene 1 End == Scene 2 Start`).
  - `JOIN_2_3_EXACT = True` (`Scene 2 End == Scene 3 Start`).
- Local server `uvicorn` (`127.0.0.1:8788`) đã được khởi động lại với mã mới; `data/affili_studio.db` (`40` dự án) giữ nguyên không bị sửa đổi.

## 5. Giới Hạn & Bước Tiếp Theo

- **REMAINING_BUGS / LIMITATIONS:** Chưa kiểm tra trực quan trên video thực tế do Flow sinh ra (`COMMERCIAL_ACCEPTANCE_PENDING`). Cần BOSS chạy thử Cảnh 2 trên Flow khi phù hợp để nghiệm thu hình ảnh thực tế.
- **NEXT_ACTION:** Chờ SỐ 1 kiểm định `TASK-015` trên nhánh `collaboration`. Không tự `APPROVED`.
