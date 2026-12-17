# TASK-012 — Sửa cảnh thử son sau đánh giá video

Bản sửa `e622d9d19db03a98709f2d23480ea2660345c54a` trên collaboration.

Clip thử cũ có màu từ khung đầu, đầu cọ chạm miệng lọ thay vì mu tay và có tiếng phụ. Kiểm tra văn bản đã đạt, chưa tạo lại video.

Cảnh 1 giới thiệu cọ trên tay sạch. Cảnh 2 và 3 dùng khung cận, để lọ ngoài khung trong Ingredients. Frames-to-Video giữ lọ trong khung và ngoài đường di chuyển của cọ. Giữ lời và động tác của chuỗi son có cọ khi Gemini đề xuất viết lại. Có thể sửa thủ công. Kịch bản đã lưu vẫn dùng văn bản cũ.

11 bài kiểm tra offline đạt, 2 cảnh báo thư viện. Đã kiểm tra sao chép hai mẫu kịch bản phiên bản trước. Không gọi Flow. Chưa kiểm tra được hành động hoặc âm thanh thực tế của bản mới.

## Mẫu sao chép thực tế từ API trên dữ liệu thử

Veo Lite, Ingredients, 3 × 8 giây. Tên, giá và ảnh thử đều là dữ liệu kiểm thử. Không dùng giá mẫu để đăng bán.

### Cảnh 1

```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting. Keep packaging, color, scale, and label matched to the photo.
Product: Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g. Use the photo for packaging, color, and logo details only. Only the tube carries the logo from the photo.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: From the first frame, one open tube stands upright and fixed on the tabletop at upper left. Its neck has a hollow opening inside a thin rim. The right hand holds its only cap as the wand handle. The clean left hand rests palm down in the center.
Action: Show the loaded tip, then move it directly over the bare left hand without touching it. Leave the tube fixed at upper left.
End: The open tube stays upright in the upper left, beyond the wand path. Left hand palm down, nails visible, fingers up-frame. The back of the hand is clean and completely unmarked. Right hand grips the attached cap. Loaded wand tip hovers just above the bare skin near the wrist.
Audio: Quiet room tone only. No cap click or opening sound. Voice: Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace. Say: “Đây là đầu cọ của thỏi son này.” (finish at least 1s before clip ends). One speaker. Each line once. No echo or background voices.
```

### Cảnh 2

```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting. Match skin tone and sleeves.
Product: Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g. Match the cap finish to the reference.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: Close-up of hands and wand. The tube stays outside the crop. Left hand palm down, nails visible, fingers up-frame. The back of the hand is clean and completely unmarked. Right hand grips the attached cap. Loaded wand tip hovers just above the bare skin near the wrist.
0–3s: Say “Mình quẹt thử một nét nhé.” Touch the tip to bare skin near the wrist. Drag it 2 cm toward the knuckles in one pass. Color appears only behind the moving tip on contact.
3–4s: Lift straight off the skin and move right, away from the hand.
4–6.5s: Hold the wand at frame right. With the finished swatch visible, say “Một lớp lên màu thế này.”
6.5–8s: Hold this pose in silence.
End: Left hand palm down, fingers up-frame. One narrow 2 cm stripe runs toward the knuckles on the back of the hand near the wrist. Wand held still at frame right, off the skin.
Audio: Quiet room tone only. No cap click or added effects. Voice: Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace. One speaker. Each line once. No echo or background voices. Only room tone in gaps.
```

### Cảnh 3

```text
Vertical 9:16 hands-only first-person POV: a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props. Fixed camera angle and lighting. Match skin tone and sleeves.
Product: Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g. Match the cap finish to the reference.
Hands: max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves.
Start: Close-up of hands and wand. The tube stays outside the crop. Left hand palm down, fingers up-frame. One narrow 2 cm stripe runs toward the knuckles on the back of the hand near the wrist. Wand held still at frame right, off the skin.
Action: Tilt the left hand slightly toward the light once. Keep the stripe unchanged in color, length, position and edges. Hold the wand motionless at frame right. Do not point at cart.
End: Hold the slight tilt. One unchanged stripe visible, wand still at frame right.
Audio: Quiet room tone only. No cap click or second swatch sound. Voice: Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace. Say: “Giá khoảng 246 nghìn đồng. Bạn xem ở giỏ hàng nhé.” (finish at least 1s before clip ends). One speaker. Each line once. No echo or background voices.
```
