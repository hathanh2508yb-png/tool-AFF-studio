# FFILI STUDIO — Immutable Project Rules & Security Protocol

## 1. Core Principles
- **LOCAL FIRST**: Mọi công cụ dựng video, kiểm tra chất lượng, lưu SQLite và kiểm soát bàn giao chạy trực tiếp trên MacBook Apple Silicon M2.
- **ZERO EXTRA COST**: Tận dụng gói Google Gemini 135.000 VNĐ/tháng hiện có và công cụ mã nguồn mở local.
  - Không tích hợp API trả phí mới.
  - Không mua thêm credit.
  - Không kích hoạt Cloud Billing.
  - Không thuê máy chủ trả phí.
  - Không tự ý kích hoạt GitHub Actions trả phí (`.github/workflows/` được giám sát chặt).
- **ENGINEERING HONESTY**:
  - Không làm hỏng chức năng hiện có của FFILI Studio.
  - Không báo cáo kết quả giả hoặc suy đoán thông số chưa kiểm chứng.
  - Không che giấu lỗi hay ngoại lệ.
  - Không tự ý thay đổi kiến trúc hoặc sửa code ngoài phạm vi `TASK-<ID>`.

## 2. Git Delivery Protocol
- Nhánh mặc định: `main` (chỉ cập nhật khi Founder/Browse duyệt hợp nhất).
- Mỗi nhiệm vụ làm việc trên một nhánh riêng: `antigravity/<task-id-lowercase>` (ví dụ `antigravity/task-001`).
- Tuyệt đối **không** `git push` thẳng lên `main`, **không** tự merge vào `main`, **không** `--force`, **không** xóa branch từ xa, **không** `git add .` mù quáng, và **không** commit thay đổi riêng của Founder.
- Xác nhận đồng bộ sau push bằng `git ls-remote origin refs/heads/<branch>` khớp từng ký tự với `git rev-parse HEAD`.

## 3. Security Protocol
Tuyệt đối **không** để lọt lên GitHub:
- API keys (Google/Gemini, Runware, Pexels, OpenAI, v.v.).
- Access tokens / Refresh tokens / GitHub PATs.
- Cookies, Google login sessions, browser profiles (`browser_profile/`, `*cookies*.json`, `*session*.json`).
- File `.env`, `.pem`, `.key`, mật khẩu, database `.db` chứa thông tin cá nhân, hoặc media (`*.mp4`, ảnh riêng tư) không được phép công khai.
- Không tự ý chuyển repository từ `Private` sang `Public` khi chưa có lệnh của Founder.
- Nếu phát hiện bí mật đã lọt vào lịch sử Git: dừng bàn giao ngay và báo Founder thu hồi/xoay vòng thông tin xác thực đó.
