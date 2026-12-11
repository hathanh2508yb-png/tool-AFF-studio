# TASK-003 RESPONSE REPORT — NORTHERN VIETNAMESE VOICE CONSISTENCY

## Section 5 Mandatory Handover Fields

- **TASK_ID:** `TASK-003`
- **TASK_TITLE:** `NORTHERN VIETNAMESE VOICE CONSISTENCY`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T12:42:59+07:00`
- **END_TIME:** `2026-12-11T12:55:10+07:00`
- **BASE_COMMIT:** `3d4716536f39c754ec8ae43f9fa596429d0edca9`
- **IMPLEMENTATION_COMMIT:** `6aef2524cb25005d50daf8d81cc3d6d9c2b7bcee`
- **TASK_STATUS:** `READY_FOR_REVIEW`

### ROOT_CAUSE_ANALYSIS
1. `app/intelligence.py`: `VOICE_STYLES` trước đây chỉ có `female_young` ("clear Vietnamese", chưa khóa vùng giọng) và `male_south`; `_build_flow_pov_prompt()` không chèn khối khóa người nói (`Speaker ID`, phương ngữ Hà Nội, nhịp/âm sắc) xuyên suốt các cảnh; `format_price_spoken_vi()` làm tròn lên hàng nghìn và bỏ chữ `"đồng"`; lời thoại mẫu còn từ ngữ miền Nam (`nha`, `nè`, `mê liền`, `lụm ngay`) và câu quảng cáo giảm giá chưa có căn cứ (`trợ giá sâu`, `kẻo hết mã`).
2. `app/providers.py`: `generate_plan_with_gemini()` ghi đè trực tiếp `prompt_flow` và lời thoại từ Gemini mà chưa kiểm tra mâu thuẫn phương ngữ/giới tính/`no_speech` hoặc tự áp lại khóa giọng và khóa vị trí nền khi Gemini bỏ sót.
3. `_extract_dialogue_line()` nếu dùng regex `[^)]*` sẽ hỏng khi `voice_prompt` có ngoặc đơn lồng nhau như `(Hanoi) ... (Speaker VN-NORTH-F1)`, đã xử lý bằng khớp trực tiếp tới dấu `: "..."`.
4. Giao diện và file export trước đây chưa ghi rõ giới hạn rằng khóa giọng trong prompt không đảm bảo 100% ở phía Google Flow và cần người dùng nghe kiểm tra từng clip, cũng như chưa ghi chú rõ Edge-TTS voice ID chưa được kiểm nghe xác minh phương ngữ Bắc.

### IMPLEMENTATION_SUMMARY
1. **Hồ sơ giọng miền Bắc & khóa người nói nhất quán (`app/intelligence.py`):**
   - Đặt `DEFAULT_VOICE_STYLE = "female_north"` (`VN-NORTH-F1` — nữ miền Bắc Hà Nội, mặc định cho dự án mới) và bổ sung `male_north` (`VN-NORTH-M1`), cập nhật `asmr_soft` (`VN-NORTH-ASMR1`) và `no_speech` (`AUDIO LOCK (STRICT NO-SPEECH)`).
   - Giữ nguyên tương thích các mã dự án cũ (`female_young`, `male_south`, gắn `is_legacy: True`) qua `get_voice_profile()`, không tự ý đổi dữ liệu dự án đã lưu.
   - Chèn khối `voice_lock_en` xác định bằng code vào `prompt_flow` của mọi cảnh; chỉnh lời thoại cả 7 ngành hàng sang tiếng Việt tự nhiên giọng Bắc (gồm biến thể gọn cho clip `4–5s`), giữ tên sản phẩm/thương hiệu/giá (`format_price_spoken_vi()` luôn đọc rõ `"đồng"`), bỏ các cam kết `"100%"` và cụm khuyến mãi bịa.
   - Bổ sung `estimate_speech_duration_vi()` cảnh báo ước tính theo số từ (`~2.8–3.8 từ/giây`, ghi rõ `is_audio_measurement=False` — không giả làm phép đo audio thật).
   - Thêm `validate_and_enforce_plan_locks()` phát hiện mâu thuẫn phương ngữ/giới tính/`no_speech`/lộ mặt/mất tên sản phẩm và tự áp lại `layout_lock_en` + `CONSISTENCY LOCK` + `voice_lock_en` hoặc fallback an toàn về bản offline.
2. **Bảo vệ luồng Gemini, DB mặc định & Flow Pack (`app/providers.py`, `app/db.py`, `app/main.py`):**
   - `generate_plan_with_gemini()` truyền khóa giọng bắt buộc và chạy `validate_and_enforce_plan_locks()` sau khi parse JSON.
   - `app/db.py` & `ProjectCreateRequest` dùng mặc định `"female_north"` cho dự án mới; các dự án cũ trong DB giữ nguyên.
   - `api_generate_plan` lưu `voice_profile`, `voice_lock_en`, `voice_lock_vi`, `voice_disclaimer_vi`, `speech_warnings`, `scene_speech_estimates`; `api_export_flow_pack` xuất đầy đủ khóa giọng, cảnh báo độ dài (nếu có) và hướng dẫn nghe kiểm từng cảnh (bỏ `"100%"`).
3. **Cập nhật UI tiếng Việt tối giản (`static/index.html`, `static/app.js`):**
   - Hiển thị `#voiceLockPreview` ở Bước 1, `#speechEstimateBox` ở Bước 2, nhắc nghe kiểm từng clip ở Bước 3, và ghi chú trung thực ở Bước 4 (chỉ đổi TTS khi người dùng chủ động chọn; nhãn Edge-TTS ghi rõ chưa kiểm nghe vùng giọng). Bảo toàn project cũ khi mở lại.
4. **Kiểm thử offline (`tests/test_voice_consistency.py`):**
   - Bổ sung 5 bài test toàn diện phủ 2–5 cảnh, 7 ngành hàng, hồ sơ nam/nữ Bắc/ASMR/`no_speech`/legacy, giá dài, ước tính độ dài thoại, mock Gemini thiếu lock/trái lock, reload DB, export Flow pack và hồi quy timeline `720` frames / `24.000s`.

### FILES_MODIFIED
- `app/intelligence.py`
- `app/providers.py`
- `app/db.py`
- `app/main.py`
- `static/index.html`
- `static/app.js`
- `tests/test_voice_consistency.py` (mới)
- `AI_COLLABORATION/test_results/TASK-003_TEST.md` (mới)
- `AI_COLLABORATION/responses/TASK-003_RESPONSE.md` (mới)
- `AI_COLLABORATION/SHARED_REPORT.md`
- `AI_COLLABORATION/CURRENT_STATUS.json`
- *(Không sửa `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/` — `0` bytes diff).*

### FUNCTIONS_MODIFIED
- `app/intelligence.py`: thêm `get_voice_profile`, `build_voice_lock_block`, `estimate_speech_duration_vi`, `_strip_known_locks_for_audit`, `_extract_dialogue_line`, `_build_plan_speech_metrics`, `validate_and_enforce_plan_locks`; cập nhật `CATEGORIES`, `VOICE_STYLES`, `format_price_spoken_vi`, `_build_flow_pov_prompt`, `generate_offline_plan`.
- `app/providers.py`: cập nhật `generate_plan_with_gemini`.
- `app/db.py`: cập nhật `init_db`, `create_project` (mặc định dự án mới `female_north`).
- `app/main.py`: cập nhật `ProjectCreateRequest`, `api_export_flow_pack`, `api_generate_plan`.
- `static/app.js`: thêm `updateVoiceLockPreview`, `renderSpeechWarnings`; cập nhật `populateSelects`, `hydrateProjectToUI`, `init`.

### BEFORE_AND_AFTER
- **Mặc định giọng dự án mới:** BEFORE `female_young` (`['female_young', 'male_south', 'asmr_soft', 'no_speech']`) -> AFTER `female_north` (`VN-NORTH-F1`, bổ sung `male_north` + giữ legacy `female_young`, `male_south`).
- **Khóa giọng & phương ngữ trong `prompt_flow`:** BEFORE `False` (chưa khóa speaker/phương ngữ Bắc, Gemini có thể ghi đè mất lock) -> AFTER `True` (mọi cảnh có lời mang nguyên văn `VOICE CONSISTENCY LOCK`, `no_speech` mang `AUDIO LOCK (STRICT NO-SPEECH)`, tự kiểm tra & fallback sau Gemini).
- **Đọc giá tiền (`format_price_spoken_vi(129500)`):** BEFORE `130 nghìn` -> AFTER `129 nghìn 500 đồng` (chính xác từng đơn vị và luôn kèm `"đồng"`).

### TEST_COMMANDS
```bash
.venv/bin/pytest -v tests/test_voice_consistency.py
.venv/bin/pytest -v tests/test_pipeline.py
.venv/bin/pytest -v
python3 AI_COLLABORATION/scripts/deliver_task.py scan
```

### TEST_RESULTS
- `.venv/bin/pytest -v tests/test_voice_consistency.py` (Exit code `0`): **`5 passed, 1 warning in 14.14s`**.
- `.venv/bin/pytest -v tests/test_pipeline.py` (Exit code `0`): **`5 passed, 1 warning in 13.05s`**.
- `.venv/bin/pytest -v` (Exit code `0`): **`40 passed, 1 warning in 171.52s (0:02:51)`** (`0` failed, `0` skipped).
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `87` files, `161` history blobs, `45` ZIP members, `0` secrets.

### REMAINING_BUGS
- Không còn lỗi trong phạm vi khóa giọng kịch bản/prompt/API của `TASK-003`; các hạng mục tiếp theo (khóa đồng nhất sản phẩm, bối cảnh và kiểm thử video Google Flow thật) thuộc nhiệm vụ kế tiếp.

### KNOWN_LIMITATIONS
- Phần tự động chỉ xác minh được cấu trúc prompt, khóa giọng/bố cục, kiểm tra xung đột đầu ra Gemini và giữ timeline `720` frames; **chưa tự kiểm nghe phương ngữ thực tế** trên video Google Flow thật hoặc giọng Edge-TTS `vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural` khi gọi mạng (vì test 100% offline và không chạy nhận diện giọng trả phí). BOSS cần nghe thử trực tiếp từng clip ở Bước 3 trước khi xuất.
- Cảnh báo độ dài lời thoại tính từ ước lượng số từ (`2.8–3.8 từ/giây`), không thay thế phép đo file audio thật ở Bước 4 (`TASK-002`).

### COST_IMPACT
- **`0 VNĐ`**. 100% chạy cục bộ trên MacBook M2, không gọi Google Flow hay API trả phí.

### PERFORMANCE_IMPACT
- Chi phí xử lý chuỗi/regex kiểm tra lock dưới `1 ms` mỗi kịch bản; không ảnh hưởng tốc độ render FFmpeg.

### RISKS
- Nếu Google Flow tự đổi giọng sang miền Nam dù prompt đã ghi rõ `VOICE CONSISTENCY LOCK (SPEAKER VN-NORTH-F1...)`, người dùng vẫn cần nghe lại ở Bước 3 và tạo lại riêng cảnh đó hoặc chuyển sang một giọng đọc đồng nhất ở Bước 4.

### QUESTIONS_FOR_BROWSE
1. `SỐ 1` nghiệm thu `TASK-003` (`40 passed`, `scan PASS`, khóa giọng Bắc `VN-NORTH-F1`/`VN-NORTH-M1`, bảo toàn dự án cũ và kiểm chứng `720` frames) để duyệt `APPROVED` và chuyển tiếp sang nhiệm vụ **khóa đồng nhất sản phẩm & bối cảnh** chứ?

### RECOMMENDATIONS
- Nhập **`1`** trong **ứng dụng ChatGPT** để SỐ 1 kiểm định `TASK-003` (`6aef2524cb25005d50daf8d81cc3d6d9c2b7bcee`) và phát hành nhiệm vụ tiếp theo.

### NEXT_ACTION
1. Đợi **SỐ 1** kiểm định `TASK-003` trên nhánh `collaboration` (`TASK_STATUS: READY_FOR_REVIEW`).
2. Không tự merge `main`, không tự bật chế độ chạy nền 30 phút.
