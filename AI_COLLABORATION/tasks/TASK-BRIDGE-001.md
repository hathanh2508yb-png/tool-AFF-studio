# TASK-BRIDGE-001 — AUTOMATED AI BRIDGE & 7-BUTTON CONTROL PANEL

- **ISSUED_BY:** `BOSS (Project Owner) & SỐ 1 (Chief Architect)`
- **ASSIGNED_TO:** `SỐ 2 — Antigravity`
- **BASE_COMMIT:** `e9ebeb98498f6f6344b9771db889f8ded220198f`
- **BRANCH:** `antigravity/task-bridge-001`
- **REPOSITORY:** `https://github.com/hathanh2508yb-png/tool-AFF-studio`

## Scope & Requirements
1. Kiểm tra môi trường MACBOOK M2; cài đặt chính thức miễn phí `Codex CLI` (`codex`) và `Antigravity CLI` (`agy`) sau khi được BOSS phê duyệt (`0 VNĐ`).
2. Tận dụng thuê bao ChatGPT và Google Gemini 135K sẵn có (tuyệt đối không dùng API key trả phí, không mua credit, không bật Cloud Billing).
3. Chuyển giao ngữ cảnh dự án (`AGENTS.md`, `PROJECT_RULES.md`, `ROADMAP.md`, `BUG_TRACKER.md`, `CURRENT_STATUS.json`) cho phiên Codex local đóng vai `SỐ 1`.
4. Xây dựng AI Bridge cô lập (`ai_bridge/`), tách biệt hoàn toàn khỏi logic AFFILI Studio (`app/`, `static/`, `config/`, `start.command`).
5. Xây dựng Bảng điều khiển tiếng Việt (`127.0.0.1:8790`, mở trên **Cốc Cốc**) với đủ 7 nút: `NHẬP CHỈ ĐẠO`, `BẮT ĐẦU`, `TẠM DỪNG`, `TIẾP TỤC`, `DỪNG KHẨN CẤP`, `XEM TIẾN ĐỘ`, `XEM BÁO CÁO`.
6. Tạo file khởi động ngoài Desktop để BOSS nhấp đúp chuột chạy ngay.
7. Chạy thử đúng **1 vòng giao tiếp thật** (`SỐ 1 ↔ SỐ 2`) và chờ BOSS phê duyệt trước khi mở tự động nhiều vòng.
8. Push báo cáo & kết quả kiểm thử lên nhánh `antigravity/task-bridge-001` (`READY_FOR_REVIEW`, không merge vào `main`).
