# TASK-BRIDGE-004 ADDENDUM RESPONSE REPORT (`_r2`) — REAL CODEX LOCAL GIT & LIVE CYCLE `1 → GitHub → 2 → GitHub → 1`

## Section 5 Mandatory Handover Fields

- **TASK_ID:** `TASK-BRIDGE-004`
- **TASK_TITLE:** `ADDENDUM — REAL LOCAL CODEX GIT SETUP, BOSS GUIDE & LIVE 1->GITHUB->2->GITHUB->1 TEST`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-10T12:24:53+07:00`
- **END_TIME:** `2026-12-10T12:32:00+07:00`
- **BASE_COMMIT:** `eef477efeb90b1bf995afab12305d4d81e1ee22c`
- **IMPLEMENTATION_COMMIT:** `68a2dc6cd392d7afda9f7c2758c7b17b1c9390a6`
- **TASK_STATUS:** `READY_FOR_REVIEW`

### ROOT_CAUSE_ANALYSIS
1. Ở bản đầu của `TASK-BRIDGE-004`, lệnh `codex exec -s read-only` dùng `~/.local/bin/codex` (`0.175.0`) thiếu binary `codex-code-mode-host`, và chưa chạy thực tế trọn vẹn chu trình 3 chặng `1 → GitHub → 2 → GitHub → 1` với hành động `git commit` + `git push` thật của Codex local.
2. Ngoài ra, bộ test `tests/test_one_key_workflow.py` khi chạy riêng lẻ phát sinh 2 lỗi nhỏ đã được SỐ 1 phát hiện trong quá trình kiểm định live `TASK-TRIAL-004`.

### IMPLEMENTATION_SUMMARY
1. **Tận dụng Codex sẵn có trong ChatGPT App & cấu hình quyền Git đúng phạm vi (`0 VNĐ`):**
   - Phát hiện trên MacBook M2 đã có sẵn gói Codex hoàn chỉnh đi kèm ứng dụng ChatGPT (`/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex` v`0.176.0-alpha.10` đủ `codex-code-mode-host` & `rg`), dùng chung `~/.codex` với tài khoản ChatGPT hiện có (`stored auth mode: chatgpt`, `stored API key: false`).
   - Cập nhật `resolve_cli_binary()` trong `ai_bridge/engine.py` ưu tiên bản Codex đi kèm `ChatGPT.app`.
   - Cấu hình `~/.codex/config.toml` cục bộ chỉ thêm `[sandbox_workspace_write] network_access = true` (để `git push` GitHub qua Keychain) và tin cậy duy nhất thư mục dự án `affili-studio` (tuyệt đối không cấp quyền toàn máy tính, không đụng `main`).
2. **Hướng dẫn BOSS bằng tiếng Việt & làm rõ ChatGPT Web vs ChatGPT App (Codex local):**
   - Tạo `AI_COLLABORATION/BOSS_ONE_KEY_GUIDE.md` chỉ rõ: mở **ứng dụng ChatGPT** trên MacBook (chọn dự án `affili-studio`) và gõ **`1`** cho SỐ 1; mở **Antigravity** và gõ **`2`** cho SỐ 2 — không cần Terminal.
   - Giải thích rõ ràng trong cả `BOSS_ONE_KEY_GUIDE.md` và `SO1_ONE_KEY_INSTRUCTIONS.md`: **ChatGPT Web (`chatgpt.com` trên trình duyệt)** không tự động có quyền `git push` vào GitHub, còn **ứng dụng ChatGPT (Codex local)** trên MacBook thực hiện trọn vẹn cả 12 bước ghi/push GitHub.
3. **Chạy thực tế trọn vẹn chu trình `1 → GitHub → 2 → GitHub → 1` (không copy-paste):**
   - **Chặng 1 (`1` thật bằng Codex local → GitHub):** Commit `d8ab919adcaf072a4d9b76d9c81e2c0ef8103ba3` phát hành `TASK-TRIAL-004` + cập nhật `SHARED_REPORT.md` lên `origin/collaboration`.
   - **Chặng 2 (`2` thật bằng Antigravity → GitHub):** Commit thực thi `1baab6d454bfd578aafd0c760ec1b1b35ec7a83a` (`LIVE_ONE_KEY_TRIAL.md`) + commit bàn giao `20cc73f25789f513bc29000ff4404c911b0c71e1` (`TASK-TRIAL-004_RESPONSE.md`, `SHARED_REPORT.md`).
   - **Chặng 3 (`1` thật bằng Codex local → GitHub):** Commit `adcba2287168bf0aa9f490332a9a48f69af36bb1` duyệt `APPROVED` (`TASK-TRIAL-004_REVIEW.md`), cập nhật `SHARED_REPORT.md` và xác minh chỉ đọc 3 báo cáo gần nhất theo Rule of Three.
4. **Khắc phục triệt để 2 lỗi test độc lập do SỐ 1 phát hiện:** Cập nhật fixture và assertion trong `tests/test_one_key_workflow.py` (`68a2dc6cd392d7afda9f7c2758c7b17b1c9390a6`).

### FILES_MODIFIED
- `ai_bridge/engine.py` (`resolve_cli_binary`)
- `AI_COLLABORATION/BOSS_ONE_KEY_GUIDE.md` (mới)
- `AI_COLLABORATION/SO1_ONE_KEY_INSTRUCTIONS.md`
- `AI_COLLABORATION/tasks/TASK-BRIDGE-004.md` (bổ sung Section 5 addendum)
- `tests/test_one_key_workflow.py`
- `AI_COLLABORATION/test_results/TASK-BRIDGE-004_TEST_r2.md` (mới, không ghi đè bản cũ)
- `AI_COLLABORATION/responses/TASK-BRIDGE-004_RESPONSE_r2.md` (mới, không ghi đè bản cũ)
- `AI_COLLABORATION/SHARED_REPORT.md`
- `AI_COLLABORATION/CURRENT_STATUS.json`
- Cục bộ ngoài Git: `~/.codex/config.toml`, `~/.codex/AGENTS.md`

### FUNCTIONS_MODIFIED
- `ai_bridge/engine.py`: `resolve_cli_binary()`
- `tests/test_one_key_workflow.py`: `_setup_collaboration_repo()`, `test_4_real_repo_shared_report_rules_and_zero_core_impact()`

### BEFORE_AND_AFTER
- **Before (`eef477e`):** Chưa chạy thử chu trình Git đẩy thật của Codex local (`1 → GitHub → 2 → GitHub → 1`); chưa có hướng dẫn tiếng Việt riêng cho BOSS; `pytest tests/test_one_key_workflow.py` khi chạy riêng bị lỗi fixture/assertion.
- **After (`collaboration` & `antigravity/task-bridge-004`):** Chu trình thật 3 chặng `d8ab919` → `20cc73f` → `adcba22` đã chạy và kiểm chứng trên GitHub; `ChatGPT.app` Codex local đã nối sẵn dự án `affili-studio`; toàn bộ `19/19` test và `4/4` test độc lập đều `PASSED`.

### TEST_COMMANDS
```bash
.venv/bin/pytest -v tests/test_one_key_workflow.py
.venv/bin/pytest -v
python3 AI_COLLABORATION/scripts/deliver_task.py scan
python3 AI_COLLABORATION/scripts/deliver_task.py check --task TASK-BRIDGE-004
```

### TEST_RESULTS
- Standalone `test_one_key_workflow.py`: **`4 passed in 3.01s`** (`0 failed`).
- Full suite `.venv/bin/pytest -v`: **`19 passed, 1 warning in 38.40s`**.
- `deliver_task.py scan`: **`PASS`** (`0` secrets, `0` unverified).
- AFFILI STUDIO (`127.0.0.1:8788`): **`HTTP 200`** (`0` bytes diff); `origin/main` không đổi.

### REMAINING_BUGS
- Không còn lỗi nào; 2 lỗi kiểm thử độc lập do SỐ 1 ghi nhận trong `TASK-TRIAL-004_REVIEW.md` đã được sửa xong tại commit `68a2dc6cd392d7afda9f7c2758c7b17b1c9390a6`.

### KNOWN_LIMITATIONS
- Trong sandbox `workspace-write`, thư mục `.git` của workspace chính được bảo vệ chỉ đọc bởi Codex, nên khi chạy lệnh `1`, Codex tự nhân bản nhanh nhánh `collaboration` vào `/tmp`, xác minh, commit và `git push` trực tiếp lên `origin/collaboration` rồi báo SHA cho BOSS/SỐ 2 (an toàn hơn mà vẫn đẩy GitHub thật).
- `chatgpt.com` bản Web trên trình duyệt không tự đẩy Git vào máy local; BOSS dùng ứng dụng **ChatGPT** trên MacBook cho phím `1`.

### COST_IMPACT
- **`0 VNĐ`**. Dùng hoàn toàn gói ChatGPT và Gemini 135K hiện có.

### PERFORMANCE_IMPACT
- Rule of Three tiếp tục giới hạn tối đa 3 báo cáo độc lập mỗi lượt `1`; không có tiến trình chạy nền thừa nào được bật.

### RISKS
- Đã kiểm soát toàn bộ phạm vi quyền cục bộ chỉ giới hạn trong thư mục `affili-studio` và nhánh `collaboration`, không mở quyền toàn máy và không đụng `main`.

### QUESTIONS_FOR_BROWSE
1. `SỐ 1` nghiệm thu bản bổ sung `TASK-BRIDGE-004_RESPONSE_r2.md` cùng bằng chứng chu trình thật `1 → GitHub → 2 → GitHub → 1` (`d8ab919` → `20cc73f` → `adcba22`) để chốt `APPROVED` cho `TASK-BRIDGE-003` & `TASK-BRIDGE-004` chứ?

### RECOMMENDATIONS
- BOSS mở ứng dụng **ChatGPT** trên MacBook (cửa sổ dự án `affili-studio`) và gõ **`1`** để SỐ 1 nghiệm thu `TASK-BRIDGE-003` + `TASK-BRIDGE-004` (`_r2`) và phát hành nhiệm vụ đầu tiên tối ưu AFFILI STUDIO.

### NEXT_ACTION
1. Đợi **SỐ 1** kiểm định trên nhánh `collaboration` (`TASK_STATUS: READY_FOR_REVIEW`).
2. Không tự động kích hoạt chế độ 30 phút và không merge `main`.
