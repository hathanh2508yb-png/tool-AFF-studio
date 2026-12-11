# TASK-003 RESPONSE REPORT (REVISION 2) — VOICE LOCK GATE AT SAVE / COPY / EXPORT

## Section 5 Mandatory Handover Fields

- **TASK_ID:** `TASK-003`
- **TASK_TITLE:** `NORTHERN VIETNAMESE VOICE CONSISTENCY — REVISION 2 (SAVE / COPY / EXPORT GATE)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T13:02:11+07:00`
- **END_TIME:** `2026-12-11T13:10:56+07:00`
- **BASE_COMMIT:** `30c8b80a4650fb35923aad53074087f2de93b60b`
- **IMPLEMENTATION_COMMIT:** `bc704d56c180020d75f51721dc44183799112ab4`
- **TASK_STATUS:** `READY_FOR_REVIEW`

### ROOT_CAUSE_ANALYSIS
1. `app/main.py`: `api_update_project()` cho phép đổi `voice_style` nhưng không đánh dấu stale đối với các scene/script cũ đang giữ khóa giọng trước đó; đồng thời `api_export_flow_pack()` nối thêm `voice_lock_en` mới vào cuối `prompt_flow` cũ thay vì chặn xung đột, dẫn đến xuất ra cả `VN-NORTH-F1` lẫn `VN-NORTH-M1` (hoặc thoại lẫn `no_speech`).
2. `api_update_scene()` nhận `prompt_flow` chỉnh tay tự do không kiểm tra lock, và chưa đồng bộ lại `script.voiceover_vi` cùng cảnh báo ước tính độ dài lời thoại.
3. `static/app.js`: nút Copy từng cảnh đọc thẳng `pflowEl.value`, nút Copy All đọc thẳng `state.project.scenes` (dễ cũ sau chỉnh sửa), chưa chờ `PUT` lưu hoàn tất và chưa qua endpoint xác thực trước khi ghi clipboard/xuất `.txt`.
4. Bộ kiểm tra trước chưa bắt lỗi `speaker_id` lạ cùng giới tính & phương ngữ Bắc (ví dụ `VN-NORTH-F2` khi hồ sơ là `VN-NORTH-F1`), và trong quá trình viết regex đã phát hiện lỗi biên dịch nhầm chữ `OR` trong `"CHANGE SPEAKER OR ACCENT"` — đã khắc phục chuẩn xác trong `_SPEAKER_ID_RE`.

### IMPLEMENTATION_SUMMARY
1. **Nguồn kiểm tra khóa giọng dùng chung phía backend (`app/intelligence.py`):**
   - Thêm `audit_voice_lock_conflicts()`, `validate_flow_prompt_against_voice()` và `validate_project_flow_prompts()`: phát hiện khóa giọng/âm thanh trùng hoặc mâu thuẫn, khóa bị sửa khác chuẩn, mã `speaker_id` sai kể cả cùng giới tính & phương ngữ Bắc, thiếu `Dialogue` khi có lời hoặc chèn `Dialogue` vào `no_speech`, thiếu `FIXED LAYOUT LOCK` / tên sản phẩm, và trạng thái `voice_plan_stale` khi đổi `voice_style`.
   - Nâng cấp `validate_and_enforce_plan_locks()` dùng chung `audit_voice_lock_conflicts()` để chặn cả speaker lạ cùng giới/phương ngữ khi lọc đầu ra Gemini.
2. **Gate đồng nhất tại Save / Copy / Export (`app/main.py`):**
   - `api_update_project()`: khi đổi `voice_style` trên dự án đã có scene thì đánh dấu `voice_plan_stale = True`, không xóa scene/ảnh/clip/video cũ và không tự gọi Gemini; nếu đã có clip thì gắn `clip_voice_mismatch_warning` nhắc kiểm nghe.
   - `api_update_scene()`: kiểm tra `validate_flow_prompt_against_voice()` trước khi lưu (HTTP 400 nếu vi phạm), sau khi lưu tự đồng bộ lại `script.voiceover_vi`, `scene_speech_estimates`, `speech_warnings`, và gỡ `voice_plan_stale` nếu toàn bộ các cảnh đã khớp hồ sơ hiện hành.
   - Thêm endpoint `GET /api/projects/{project_id}/validated-flow-prompts` (cho Copy lẻ & Copy All) và gắn `validate_project_flow_prompts()` làm cổng bắt buộc cho `GET /export-flow-pack` (bỏ logic append lock mới lên prompt cũ).
3. **Đồng bộ & chặn copy/export giả phía giao diện (`static/app.js`):**
   - Thêm `saveScenePromptFlow()`, `flushEditedScenePrompts()`, `copyValidatedSceneFlow()`, `copyAllValidatedFlow()`, `downloadValidatedFlowPack()`: luôn `await PUT` lưu chỉnh sửa xong rồi mới gọi `/validated-flow-prompts` hoặc `/export-flow-pack`; lỗi 400 báo tiếng Việt rõ ràng và tuyệt đối không ghi clipboard giả; đồng bộ đổi `#inpVoiceStyle` qua `PUT` và hiển thị cảnh báo stale/clip cũ trong `#speechEstimateBox`.
4. **Kiểm thử hồi quy Revision 2 (`tests/test_voice_consistency.py`):**
   - Bổ sung 4 test (`test_6` .. `test_9`) phủ đổi giọng nữ Bắc -> nam Bắc -> `no_speech`, reload legacy `male_south`, sửa tay bỏ/trùng/sai `VN-NORTH-F2`, đồng bộ `voiceover_vi`, mock Gemini cùng giới/phương ngữ khác `speaker_id`, và chạy thật `static/app.js` trên macOS `jsc` với mock fetch/clipboard.

### FILES_MODIFIED
- `app/intelligence.py`
- `app/main.py`
- `static/app.js`
- `tests/test_voice_consistency.py`
- `AI_COLLABORATION/test_results/TASK-003_TEST_r2.md` (mới)
- `AI_COLLABORATION/responses/TASK-003_RESPONSE_r2.md` (mới)
- `AI_COLLABORATION/SHARED_REPORT.md`
- `AI_COLLABORATION/CURRENT_STATUS.json`
- *(Không sửa `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`, không ghi đè `TASK-003_RESPONSE.md` cũ).*

### FUNCTIONS_MODIFIED
- `app/intelligence.py`: thêm `audit_voice_lock_conflicts`, `validate_flow_prompt_against_voice`, `validate_project_flow_prompts`, `_VOICE_LOCK_HEADER_RE`, `_NO_SPEECH_LOCK_HEADER_RE`, `_SPEAKER_ID_RE`; cập nhật `_strip_known_locks_for_audit`, `validate_and_enforce_plan_locks`.
- `app/main.py`: thêm `api_get_validated_flow_prompts`; cập nhật `api_update_project`, `api_update_scene`, `api_generate_plan`, `api_export_flow_pack`.
- `static/app.js`: thêm `saveScenePromptFlow`, `flushEditedScenePrompts`, `copyValidatedSceneFlow`, `copyAllValidatedFlow`, `downloadValidatedFlowPack`; cập nhật `renderSpeechWarnings`, `hydrateProjectToUI`, `renderScenesStep2`, `init`.

### BEFORE_AND_AFTER
- **Đổi `female_north` -> `male_north` sau `generate-plan` rồi gọi `/export-flow-pack`:** BEFORE trả `HTTP 200` với **cả hai** mã `VN-NORTH-F1` và `VN-NORTH-M1` trong cùng prompt -> AFTER trả **`HTTP 400`** (`voice_plan_stale: True`), giữ nguyên toàn bộ scene/ảnh/clip/output cũ; chỉ xuất `HTTP 200` khi đã tạo lại kịch bản (`ONLY VN-NORTH-M1`).
- **Copy lẻ / Copy All / sửa tay `prompt_flow`:** BEFORE cho phép sửa bỏ lock hoặc copy từ textarea/`state.project.scenes` chưa xác thực -> AFTER `PUT` + `/validated-flow-prompts` chặn HTTP 400 (kể cả sai `VN-NORTH-F2` cùng giới/phương ngữ), đồng bộ `voiceover_vi` khi sửa hợp lệ, và kiểm chứng thật trên `static/app.js` qua `jsc`.

### TEST_COMMANDS
```bash
.venv/bin/pytest -v tests/test_voice_consistency.py
.venv/bin/pytest -v
python3 AI_COLLABORATION/scripts/deliver_task.py scan
```

### TEST_RESULTS
- `.venv/bin/pytest -v tests/test_voice_consistency.py` (Exit code `0`): **`9 passed, 1 warning in 25.58s`**.
- `.venv/bin/pytest -v` (Exit code `0`): **`44 passed, 1 warning in 186.99s (0:03:06)`** (`0` failed, `0` skipped).
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `90` files, `172` history blobs, `45` ZIP members, `0` secrets.

### REMAINING_BUGS
- Không còn lỗi trong phạm vi khóa giọng và cổng copy/export/save của `TASK-003`; nhiệm vụ kế tiếp trên roadmap là khóa đồng nhất sản phẩm & bối cảnh và kiểm nghe clip Google Flow thật.

### KNOWN_LIMITATIONS
- `test_9` chạy trực tiếp `static/app.js` qua macOS `jsc` với mock DOM/fetch/clipboard chứ chưa mở trình duyệt Cốc Cốc; người dùng thực tế vẫn cần nghe kiểm tra giọng Bắc thật ở Bước 3 trên clip Google Flow (gate prompt không thể tự chứng nhận accent từ audio thật).

### COST_IMPACT
- **`0 VNĐ`**. 100% cục bộ trên MacBook M2, không gọi Google Flow hay API trả phí.

### PERFORMANCE_IMPACT
- Gate kiểm tra regex chạy dưới `1 ms` mỗi thao tác save/copy/export; không ảnh hưởng tốc độ render FFmpeg.

### RISKS
- Khi người dùng sửa tay `prompt_flow`, nếu vô tình làm sai một chữ trong khối `VOICE CONSISTENCY LOCK` hoặc `FIXED LAYOUT LOCK` hoặc bỏ tên sản phẩm thì hệ thống sẽ từ chối lưu và nhắc giữ nguyên khối lock hoặc bấm tạo lại kịch bản offline (0đ).

### QUESTIONS_FOR_BROWSE
1. `SỐ 1` nghiệm thu `TASK-003` revision 2 (`44 passed`, `scan PASS`, cổng save/copy/export thống nhất một hồ sơ giọng, kiểm chứng cả backend & `static/app.js`) để duyệt `APPROVED` và mở nhiệm vụ tiếp theo (**khóa sản phẩm & bối cảnh**) chứ?

### RECOMMENDATIONS
- Nhập **`1`** trong **ứng dụng ChatGPT** để SỐ 1 kiểm định `TASK-003` revision 2 (`bc704d56c180020d75f51721dc44183799112ab4`) và giao nhiệm vụ tiếp theo.

### NEXT_ACTION
1. Đợi **SỐ 1** kiểm định `TASK-003` revision 2 trên nhánh `collaboration` (`TASK_STATUS: READY_FOR_REVIEW`).
2. Không tự merge `main`, không tự bật chế độ chạy nền 30 phút.
