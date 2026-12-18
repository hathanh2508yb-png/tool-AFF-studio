# AFFILI STUDIO (`tool-AFF-studio`) — Immutable Project Rules & Security Protocol

- **Repository Canonical:** `https://github.com/hathanh2508yb-png/tool-AFF-studio`
- **Vai trò** — Boss quyết định cuối cùng. Số 1 và Số 2 ngang quyền đề xuất, phản biện, yêu cầu dừng, thực hiện và kiểm tra chéo. Luân phiên chủ trì vấn đề mới, bắt đầu bằng Số 2 ở POV-001. Không tự duyệt việc mình làm.

## 1. Core Principles
- **LOCAL FIRST**: Mọi xử lý video, FFmpeg, Edge-TTS, SQLite và kiểm tra bàn giao chạy trực tiếp tại local trên **MACBOOK M2**.
- **ZERO EXTRA COST**: Tận dụng **GEMINI 135K** (gói 135.000 VNĐ/tháng hiện có) và workflow **CỐC CỐC** + công cụ mã nguồn mở local.
  - Không tích hợp API trả phí mới, không mua thêm credit, không gọi Google Flow tự động, không bật Cloud Billing, không thuê server trả phí, không kích hoạt GitHub Actions tốn phí (`.github/workflows/` bị chặn mặc định).
- **ENGINEERING INTEGRITY**:
  - Không sửa logic nghiệp vụ AFFILI Studio (`app/`, `static/`, `config/`, `start.command`) ngoài phạm vi `TASK-<ID>`.
  - Không báo cáo giả, không che giấu lỗi, không mở rộng quyền tự động.
- **NGUYÊN TẮC ĐƠN GIẢN TUYỆT ĐỐI (TASK-BRIDGE-003)**:
  - Ưu tiên sự đơn giản tuyệt đối: `BOSS` chỉ giao tiếp trực tiếp với `SỐ 1` hoặc `SỐ 2` bằng ngôn ngữ tự nhiên; mọi công việc kỹ thuật, điều phối, trao đổi mệnh đề và kiểm thử do hai AI đảm nhiệm.
  - Tuyệt đối không tạo thêm bảng điều khiển, dashboard hay công cụ quản lý nếu `BOSS` không yêu cầu.

## 2. Git Delivery & Validation Rules
- Nhánh mặc định: `main` (chỉ được chỉnh khi `BOSS` phê duyệt).
- Nhánh trao đổi cố định giữa hai AI: `collaboration`, sử dụng file điều phối chung `AI_COLLABORATION/SHARED_REPORT.md` (16 trường ngắn gọn). Hỗ trợ thêm các trạng thái thảo luận hai chiều: `PROPOSAL`, `DISCUSSION`, `AGREED`, `NEED_BOSS_DECISION` (tối đa 2 vòng trao đổi, chưa thống nhất thì trình BOSS quyết định).
- Quy tắc One-Key: `BOSS` nhập `1` (SỐ 1 kiểm tra nhiệm vụ, báo cáo, phản biện và đề xuất của SỐ 2) hoặc `2` (SỐ 2 kiểm tra nhiệm vụ, phản hồi và đề xuất của SỐ 1, chủ động đánh giá độc lập để phản biện hoặc triển khai) theo quy trình chống trùng lặp, mỗi lần 1 nhiệm vụ (`One Task at a Time`), và **Rule of Three** (tối đa 3 báo cáo nhiệm vụ gần nhất). Xem chi tiết tại `AGENTS.md` và `AI_COLLABORATION/SO1_ONE_KEY_INSTRUCTIONS.md`.
- Nhánh nhiệm vụ riêng lẻ: `antigravity/<task-id-lowercase>` (hỗ trợ `TASK-000`, `TASK-000A`, `TASK-002`, `TASK-BRIDGE-001`..`004`).
- Cấm push trực tiếp lên `main`, cấm tự merge `main`, cấm `--force`, cấm `git add .` mù quáng, cấm commit thay đổi riêng của `BOSS`.
- Trước khi chốt bàn giao: `deliver_task.py check --task <TASK_ID>` xác minh đúng `TASK_ID`, đúng nhánh, `origin` hợp lệ thuộc quyền BOSS, `BASE_COMMIT` → `IMPLEMENTATION_COMMIT` → `HEAD` hợp lệ, `CURRENT_STATUS.json` khớp báo cáo, đủ 23 trường có nội dung, `TASK_STATUS == READY_FOR_REVIEW`, `HEAD == remote_head`, và `scan_repo() == PASS`.

## 3. Security & Visibility Protocol
- Luôn xác minh trạng thái `Public` / `Private` thực tế của repository trước khi ghi báo cáo; tuyệt đối không tự đổi `Private` ↔ `Public` khi chưa có lệnh của `BOSS`.
- Quét bảo mật bắt buộc bao phủ cả 3 lớp: **Working Tree + Git Index (staged blobs) + Git History**, bao gồm giải nén kiểm tra **ZIP archives** với giới hạn chống archive bomb (`MAX_ZIP_DEPTH=2`, `MAX_ZIP_FILES=200`, `MAX_ZIP_MEMBER_BYTES=5MB`, `MAX_ZIP_TOTAL_BYTES=20MB`, `MAX_ZIP_RATIO=100x`).
- Không in bất kỳ đoạn giá trị nào của bí mật vào log/báo cáo. File không kiểm tra được trả về `UNVERIFIED`, không bao giờ báo `PASS`.
- Nếu phát hiện bí mật từng bị công khai trong lịch sử Git: dừng ngay, báo `BOSS` thu hồi thông tin xác thực và xử lý lịch sử an toàn; không tự force-push viết lại lịch sử.
- Loại bỏ đường dẫn thư mục cá nhân khỏi tài liệu công khai; chỉ giữ cấu hình workspace trong máy local của `BOSS`.

## Bàn giao hai chiều

Ưu tiên lượt phản biện trước kiểm tra nhiệm vụ trống. Cả hai trình bày trực tiếp cho Boss nhận định, điểm yếu cần cân nhắc, bằng chứng và đề xuất. Áp dụng mục 5–6 AGENTS.md, tối đa hai vòng. Không bắt buộc bất đồng. Khi chốt ghi rõ bên chủ trì vấn đề tiếp theo.
