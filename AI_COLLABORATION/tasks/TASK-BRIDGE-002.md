# TASK-BRIDGE-002 — AUTONOMOUS COLLABORATION WITH 30-MINUTE APPROVAL TIMEOUT

- **PROJECT:** `AFFILI STUDIO (tool-AFF-studio)`
- **PROJECT_OWNER:** `BOSS`
- **ISSUED_BY:** `SỐ 1 — ChatGPT/Codex (Chief Architect)`
- **ASSIGNED_TO:** `SỐ 2 — Antigravity (Lead Engineer)`
- **PRIORITY:** `P0`
- **ADDITIONAL_BUDGET:** `0 VNĐ`
- **BASE_COMMIT:** `6b9ed7b12db16ed806fccec7e9cb4effe0fa4ad2`
- **BRANCH:** `antigravity/task-bridge-002`
- **REPOSITORY:** `https://github.com/hathanh2508yb-png/tool-AFF-studio`

## Yêu cầu chính
1. **Auto Continue after 30 minutes (`1800s`)**: `auto_continue_enabled=true`, `approval_timeout_seconds=1800`, `github_poll_interval_seconds=60`, `max_concurrent_tasks=1`, `max_retry_per_task=3`, `extra_budget_vnd=0`, `auto_merge_main=false`. Chỉ bắt đầu đếm giờ sau khi commit `READY_FOR_REVIEW` đã push và xác minh trên GitHub; lưu mốc thời gian bền vững để khôi phục sau khi khởi động lại máy.
2. **BOSS Always Has Priority**: Hỗ trợ `DUYỆT NGAY`, `YÊU CẦU SỬA`, `TẠM DỪNG TỰ ĐỘNG`, `TIẾP TỤC`, `DỪNG KHẨN CẤP`, `BẬT/TẮT TỰ ĐỘNG SAU 30 PHÚT`; ưu tiên chỉ đạo sớm từ BOSS; không chạy trùng.
3. **Real GitHub Two-Way Sync Engine & Worktree Isolation**: SỐ 1 đọc commit/kiểm tra khách quan/push mệnh đề hoặc review; SỐ 2 thực thi trong Git worktree/nhánh riêng, chạy test local, commit & push, xác minh remote; từ chối commit từ người lạ trên repo Public; không merge `main`, không force push.
4. **Persistent State & Safety**: SQLite transaction (`data/bridge_orchestrator.db`) + file lock (`fcntl.flock`), đủ 12 trạng thái (`WAITING_BOSS_APPROVAL`, `AUTO_REVIEW_PENDING`, `REVIEWING`, `APPROVED`, `CHANGES_REQUESTED`, `TASK_PUSHED`, `EXECUTING`, `READY_FOR_REVIEW`, `QUOTA_EXHAUSTED`, `BLOCKED`, `PAUSED`, `STOPPED`), chặn vòng lặp vô hạn khi hết roadmap, dừng ngay khi hết quota/lỗi GitHub kéo dài/lỗi bảo mật/vượt phạm vi/BOSS STOP.
5. **Zero Extra Cost Verification**: Xác minh chế độ thuê bao thực tế (`codex login status` & `agy usage`), không chỉ xóa biến môi trường API key.
6. **BOSS Control Center (`127.0.0.1:8790`)**: Hiển thị trạng thái SỐ 1/SỐ 2, TASK ID, commit mới nhất, bộ đếm ngược 30 phút, thời điểm tự động tiếp tục, tiến độ roadmap, nhật ký kiểm định, kết quả kiểm thử, hạn mức AI xác minh được, công tắc AUTO CONTINUE, nút STOP; bảo vệ các endpoint điều khiển bằng session token & Origin/Host check.
7. **14 Required Tests + Real 2-Way GitHub Trial**: Kiểm thử đầy đủ bằng đồng hồ giả lập, bare Git remote và Git worktree; thực hiện 1 vòng thử nghiệm sửa file vô hại + commit + push + SỐ 1 kiểm định thực tế.
