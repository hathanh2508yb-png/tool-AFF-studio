# TASK-BRIDGE-004 RESPONSE REPORT — SHARED REPORT & ONE-KEY WORKFLOW

## Section 5 Mandatory Handover Fields

- **TASK_ID:** `TASK-BRIDGE-004`
- **TASK_TITLE:** `SHARED REPORT & ONE-KEY WORKFLOW (1 = SỐ 1, 2 = SỐ 2)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-10T12:14:26+07:00`
- **END_TIME:** `2026-12-10T12:18:10+07:00`
- **BASE_COMMIT:** `62a70984599d67a14e61c18dfc1cd1dcef88a77b`
- **IMPLEMENTATION_COMMIT:** `72c20ff5f6e304f1f83e9a87321f10b491daaf67`
- **TASK_STATUS:** `READY_FOR_REVIEW`

### ROOT_CAUSE_ANALYSIS
Dù đã gỡ BOSS Control Center trong `TASK-BRIDGE-003`, quy trình phối hợp hai AI vẫn thiếu một điểm đồng bộ duy nhất, ngắn gọn và cơ chế **một phím (`1` cho SỐ 1, `2` cho SỐ 2)** kèm **Rule of Three** (tránh đọc lại toàn bộ lịch sử gây tốn ngữ cảnh/quota) và chống trùng lặp nhiệm vụ. Đồng thời cần làm rõ sự khác biệt giữa **Codex local** (có thể tự đọc/commit/push GitHub) và **ChatGPT Web** (không tự động ghi GitHub nếu chưa gắn connector).

### IMPLEMENTATION_SUMMARY
1. **Shared Report & Nhánh Trao Đổi Cố Định (`AI_COLLABORATION/SHARED_REPORT.md`, nhánh `collaboration`):**
   - Tạo `AI_COLLABORATION/SHARED_REPORT.md` đầy đủ 16 trường bắt buộc (`PROJECT_NAME`, `LAST_UPDATED`, `CURRENT_TASK_ID`, `CURRENT_STATUS`, `LAST_REVIEWED_TASK`, `LAST_REVIEWED_COMMIT`, `NEXT_TASK_ID`, `NEXT_TASK_URL`, `NEXT_ACTION`, `LATEST_REPORT_1..3`, `COMPLETED_TASK_IDS`, `OPEN_ISSUES`, `BLOCKERS`, `COST_STATUS`).
   - Đồng bộ toàn bộ kết quả lên nhánh cố định `collaboration` mà không đụng tới `main` và không `--force`.
2. **Engine Headless One-Key & Rule of Three (`ai_bridge/one_key.py`):**
   - Triển khai `parse_shared_report`, `validate_shared_report`, `write_shared_report` (ghi atomic), `select_latest_three_reports` (tự động gộp nhiều revision `_r2`/`_r3` của cùng Task ID thành 1 slot, chỉ giữ 3 nhiệm vụ gần nhất), và `build_so1_context` (chặn đọc báo cáo thứ 4+ nếu không có `older_reason` rõ ràng).
   - Triển khai `sync_branch`, `push_branch_checked` (kiểm tra xung đột remote `SHARED_REPORT.md`, cấm `main`, cấm `--force`, xác minh `ls-remote`), cùng `OneKeyWorkflow.run_so1_turn()` và `run_so2_turn()` bảo đảm chống trùng lặp, `One Task at a Time`, và không ghi đè báo cáo cũ (`_r2.md` cho revision).
   - Bổ sung CLI phụ trợ read-only: `python3 -m ai_bridge.one_key status | context-so1 | check-so2`.
3. **Quy Tắc Cố Định `1` & `2` (Trong Repo + Global Local MacBook):**
   - Cập nhật `AGENTS.md` (Section 5: đầy đủ 12 bước khi BOSS nhập `2` và quy tắc cho `1`), `AI_COLLABORATION/PROJECT_RULES.md`, và tạo `AI_COLLABORATION/SO1_ONE_KEY_INSTRUCTIONS.md` (phân biệt rõ Codex CLI local với ChatGPT Web).
   - Cài quy tắc global trên máy MacBook tại `<USER_HOME>/.codex/AGENTS.md` (cho lệnh `1`) và `<USER_HOME>/.gemini/config/AGENTS.md` (cho lệnh `2`, hoạt động cả khi mở chat mới chưa chọn active workspace).
4. **Kiểm Thử Chấp Nhận Section 11 (`tests/test_one_key_workflow.py`):**
   - Kiểm thử chu trình thực `1 -> 2 -> 1` trên nhiệm vụ vô hại (`TASK-TRIAL-004`), chống trùng lặp, Rule of Three + gộp revision, dừng khi `NEXT_TASK_ID=NONE`, chống ghi đè báo cáo, và phát hiện xung đột push.

### FILES_MODIFIED
- **Created:**
  - `ai_bridge/one_key.py`
  - `AI_COLLABORATION/SHARED_REPORT.md`
  - `AI_COLLABORATION/SO1_ONE_KEY_INSTRUCTIONS.md`
  - `AI_COLLABORATION/tasks/TASK-BRIDGE-004.md`
  - `tests/test_one_key_workflow.py`
  - `AI_COLLABORATION/test_results/TASK-BRIDGE-004_TEST.md`
  - `AI_COLLABORATION/responses/TASK-BRIDGE-004_RESPONSE.md`
  - Machine-local (ngoài Git): `~/.codex/AGENTS.md`, `~/.gemini/config/AGENTS.md`
- **Modified:**
  - `AGENTS.md`
  - `AI_COLLABORATION/PROJECT_RULES.md`
  - `AI_COLLABORATION/CURRENT_STATUS.json`
- **Untouched:** Toàn bộ code AFFILI STUDIO (`app/*`, `static/*`, `config/*`, `start.command`, `tests/test_pipeline.py`) và logic 30 phút (`ai_bridge/orchestrator.py`, chưa tự kích hoạt).

### FUNCTIONS_MODIFIED
- `ai_bridge/one_key.py`: `validate_one_key_task_id`, `extract_base_task_id`, `parse_shared_report`, `validate_shared_report`, `write_shared_report`, `parse_response_metadata`, `select_latest_three_reports`, `build_so1_context`, `sync_branch`, `push_branch_checked`, `OneKeyWorkflow.run_so1_turn`, `OneKeyWorkflow.run_so2_turn`.

### BEFORE_AND_AFTER
- **Before (`62a7098`):** Chưa có `AI_COLLABORATION/SHARED_REPORT.md`, chưa có nhánh cố định `collaboration`, chưa có Rule of Three dạng code/CLI, và chưa có quy tắc một phím `1` / `2`.
- **After (`collaboration` & `antigravity/task-bridge-004`):** Có `AI_COLLABORATION/SHARED_REPORT.md` trên nhánh `collaboration`, `ai_bridge/one_key.py` + `tests/test_one_key_workflow.py`, quy tắc toàn cục cho `1` (Codex local) và `2` (Antigravity).

### TEST_COMMANDS
```bash
.venv/bin/pytest -v
.venv/bin/python -m ai_bridge.one_key context-so1
.venv/bin/python -m ai_bridge.one_key check-so2
python3 AI_COLLABORATION/scripts/deliver_task.py scan
```

### TEST_RESULTS
- `.venv/bin/pytest -v`: **`19 passed, 1 warning in 40.86s`** (`4` test chấp nhận `TASK-BRIDGE-004` + `5` test AI Bridge + `5` test protocol + `5` test AFFILI STUDIO).
- Live `one_key context-so1` & `check-so2`: chỉ nạp 3 báo cáo gần nhất, ẩn báo cáo thứ 4+, nhận đúng `NEXT_TASK_ID=NONE`.
- Live `codex exec -s read-only`: `codex-cli 0.175.0` đã tự nạp `AGENTS.md`, nhận biết đúng nhánh `collaboration`, `AI_COLLABORATION/SHARED_REPORT.md` và Rule of Three (`3` báo cáo).
- `deliver_task.py scan`: **`PASS`** (`0` bí mật, `0` unverified). AFFILI STUDIO (`127.0.0.1:8788`): `HTTP 200`.

### REMAINING_BUGS
- Không phát hiện lỗi trong mã nguồn One-Key hoặc AFFILI STUDIO. Lưu ý trung thực: ở chế độ `codex exec -s read-only` (CLI non-interactive sandbox), helper `codex-code-mode-host` chưa có trong bản cài portable; còn trong môi trường **Codex local có quyền terminal/workspace đầy đủ** (hoặc **Antigravity với `2`**), thao tác đọc/sửa/commit/push Git hoạt động đầy đủ.

### KNOWN_LIMITATIONS
- **ChatGPT Web thông thường** không tự có quyền `git push` vào GitHub trừ khi có connector ghi; vì vậy lệnh `1` đầy đủ 12 bước chạy thực tế tại **Codex CLI/App local** trên MacBook M2, còn trên ChatGPT Web SỐ 1 chỉ đọc URL public và soạn nội dung.
- Lệnh `2` chạy thực tế trong **Antigravity** (kể cả khi chưa mở active workspace nhờ `<USER_HOME>/.gemini/config/AGENTS.md`).

### COST_IMPACT
- **`0 VNĐ`** phát sinh. Không dùng API trả phí, không mua credit, không bật Cloud Billing.

### PERFORMANCE_IMPACT
- Nhờ Rule of Three + `SHARED_REPORT.md`, mỗi lượt kiểm định của SỐ 1 chỉ nạp tóm tắt ngắn + tối đa 3 báo cáo gần nhất thay vì đọc toàn bộ lịch sử, giảm mạnh tiêu thụ quota 5 giờ của ChatGPT/Gemini 135K.

### RISKS
- Vì repo `https://github.com/hathanh2508yb-png/tool-AFF-studio` đang để chế độ **`Public`**, toàn bộ dữ liệu trên nhánh `collaboration` có thể xem công khai; cơ chế quét `/Users/` và `deliver_task.py scan` luôn chặn lọt thông tin cá nhân/bí mật trước mỗi lần commit.

### QUESTIONS_FOR_BROWSE
1. `SỐ 1` nghiệm thu `AI_COLLABORATION/SHARED_REPORT.md`, engine `ai_bridge/one_key.py`, Rule of Three và quy trình lệnh `1`/`2` trong `TASK-BRIDGE-004` đạt chuẩn để chuyển trạng thái `APPROVED` chưa?
2. `SỐ 1` sẵn sàng nhận phím `1` đầu tiên trên nhánh `collaboration` để kiểm định cả `TASK-BRIDGE-003` + `TASK-BRIDGE-004` và phát hành nhiệm vụ đầu tiên tối ưu AFFILI STUDIO theo `ROADMAP` chưa?

### RECOMMENDATIONS
- Sau khi `SỐ 1` duyệt `TASK-BRIDGE-003` và `TASK-BRIDGE-004`, BOSS chỉ cần gõ **`1`** ở Codex local để SỐ 1 ra 1 mệnh đề cải tiến AFFILI STUDIO tiếp theo, sau đó gõ **`2`** ở Antigravity để SỐ 2 thực hiện.

### NEXT_ACTION
1. Đợi `SỐ 1` kiểm định `TASK-BRIDGE-004` và `TASK-BRIDGE-003` trên nhánh `collaboration` (`TASK_STATUS: READY_FOR_REVIEW`).
2. Không tự sửa/merge vào `main` và không tự bật chạy nền 30 phút khi chưa được nghiệm thu.
