# AffiliStudio v2.2 — Tool Làm Video POV Affiliate TikTok & Shopee

Ứng dụng chạy trực tiếp trên máy MacBook Apple Silicon (`http://127.0.0.1:8788`), không cần Docker, không cần Homebrew, tối ưu cho quy trình **Hands-Only First-Person POV** (cầm tay review, không lộ mặt) với chi phí sát đáy (**0đ phát sinh** khi kết hợp gói Google Flow sẵn có, hoặc **< 10.000đ/clip** qua Runware API).

## Tính năng chính (v2.2)
1. **7 ngành hàng POV + Tự nhận diện ngành Son/Makeup:**
   - `food` (Đồ ăn/Bánh kẹo), `beauty` (Skincare), `makeup` (Son môi/Trang điểm), `home` (Gia dụng), `tech` (Công nghệ), `fashion` (Thời trang), `general` (Đa năng).
   - Tự định tuyến sản phẩm son/makeup sang kịch bản & lời thoại chuẩn xác, đọc giá tiếng Việt đầy đủ đơn vị (`321 nghìn`).
2. **13 bối cảnh POV với Khóa vị trí cố định (`FIXED LAYOUT LOCK`):**
   - Khóa cứng vị trí đồ vật **góc trên trái (`UPPER-LEFT`)**, **góc trên phải (`UPPER-RIGHT`)** và **hướng ánh sáng** xuyên suốt tất cả các cảnh, kèm chống lặp động tác giữa Cảnh 1 → Cảnh 2 → Cảnh 3.
3. **Workflow Google Flow (0đ phát sinh) + Tách ảnh cuối 1 bấm:**
   - Xuất bộ Prompt chuẩn `Omni Flash` / `Veo 3.1` (`Copy all` hoặc tải `.txt`).
   - Hỗ trợ tải nhiều ảnh sản phẩm (`#1` vỏ ngoài, `#2` chất bên trong) và nút **📸 Tách ảnh cuối** (`GET /api/projects/{id}/scenes/{sid}/last-frame`) để nạp `Frames to Video` giữ màu & nền khớp 100%.
4. **Dựng video 9:16 sạch đẹp ngay trên Mac:**
   - Giữ nguyên giọng nói gốc từ Google Flow/quay tay hoặc tạo giọng `edge-tts` (`0đ`), trộn nhạc nền arpeggio rõ nét, đặt chữ TikTok trong vùng an toàn không cắt cụt từ, kèm bộ kiểm tra **Từ cấm TikTok Shop VN** & chấm điểm **Win Index**.

## Tinh hoa tích hợp từ 3 Repo GitHub
- `vdat-18/ai-content-automation`: Cổng duyệt từ cấm TikTok VN, SQLite WAL Resume theo từng cảnh, Posting Pack chuẩn SEO.
- `tody-agent/affiliate-product`: Chấm điểm Affiliate Win Index (0–100) & tính số đơn hòa vốn.
- `Vanszs/tiktok-viral-factory`: Mixed Pipeline kết hợp clip thật/Pexels 0đ + Cost Tracker.

## Cài đặt & Mở nhanh trên Mac mới
1. Yêu cầu Python >= 3.11 (khuyến nghị `uv` hoặc `python3` có sẵn trên macOS).
2. Bấm đúp vào file `start.command` (hoặc chạy trong Terminal: `./start.command`) — script sẽ tự tạo `.venv`, cài dependency trong `pyproject.toml`, bật server và mở `http://127.0.0.1:8788`.
   *Hoặc cài thủ công:*
   ```bash
   uv venv --python 3.12 .venv
   uv pip install --python .venv/bin/python -e .
   ./start.command
   ```
3. Dùng ngay luồng **Google Flow (0đ phát sinh)** hoặc **Chế độ 0đ** không cần API key; hoặc mở **⚙ Cài đặt API** để dán **Runware / Gemini / Pexels API Key**.
