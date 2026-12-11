# TASK-002 RESPONSE REPORT — EXACT VIDEO TIMELINE (AFFILI STUDIO)

## Section 5 Mandatory Handover Fields

- **TASK_ID:** `TASK-002`
- **TASK_TITLE:** `EXACT VIDEO TIMELINE (AFFILI STUDIO)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T12:09:44+07:00`
- **END_TIME:** `2026-12-11T12:19:00+07:00`
- **BASE_COMMIT:** `e2cb617a9f1a9a9785e82af7598c90467aed9778`
- **IMPLEMENTATION_COMMIT:** `45e702b097004972cb6edca4a390351258095704`
- **TASK_STATUS:** `READY_FOR_REVIEW`

### ROOT_CAUSE_ANALYSIS
Kiểm đo thực tế trước khi sửa (trên 3 clip tổng hợp `8.000s` @ `30fps`, `1080x1920`, `44100Hz stereo`) xác nhận đúng 4 nguyên nhân gây lệch timeline:
1. `stitch_final_video()` mặc định `crossfade_sec=0.35`, chồng lấn `xfade`/`acrossfade` giữa các cảnh nên 3×8s chỉ còn **`699` frames (`23.300s`)** thay vì `720` frames (`24.000s`).
2. `anti_duplicate=True` dùng `setpts=0.985*PTS` và `scale=1102:1960` không có `setsar=1`, làm rơi video xuống **`689` frames (`22.9667s`)**, lệch audio (`23.300s`, lệch `0.333s`) và sai tỷ lệ pixel (`SAR 2205:2204`).
3. `api_render_final()` chỉ kiểm tra có ít nhất 1 clip sẵn có, không kiểm tra đủ/đúng thứ tự `1..N` cảnh, không kiểm tra clip trùng hoặc lỗi decode, không báo lỗi khi TTS thất bại/dài hơn timeline, ghi đè file output cũ nếu lỗi, và xuất SRT theo input thô thay vì timeline thực.
4. `api_upload_scene_video()` chưa kiểm giải mã thực tế trước khi chuẩn hóa clip.

### IMPLEMENTATION_SUMMARY
1. **Chế độ ghép Hard-Cut chuẩn Timeline (`app/video_engine.py`):**
   - Bổ sung `inspect_media_exact()`, `probe_audio_duration()`, `validate_timeline_segments()`, `_mix_final_audio_and_mux()` và `_stitch_exact_timeline()` (giữ nguyên hành vi cũ khi `exact_timeline=False` cho `reverse_scene1`/`smoke_outro_0d`).
   - Ở chế độ `exact_timeline=True` (dùng cho `google_flow_135k`): `crossfade_sec=0`, dùng PCM trung gian trong `.mkv` để không bị AAC priming padding tại điểm nối, xuất `1080x1920`, `SAR 1:1`, `CFR 30fps` đúng chính xác tổng `target_frames` (ví dụ 3×8s = `720` frames / `24.000s`), audio chuẩn hóa `44100Hz stereo` bằng `atrim=end_sample` + AAC 1-pass duy nhất (`audio_duration_sec = 24.000s`).
   - Kiểm tra clip trước khi ghép: từ chối rõ bằng tiếng Việt nếu thiếu, trùng đường dẫn/SHA-256, lỗi giải mã, quá ngắn (`< target - 0.75s`) hoặc quá dài (`> target + 0.35s`) — tuyệt đối không đổi tốc độ hình/tiếng; nếu hụt nhẹ (`0.08s..0.75s`) thì giữ nguyên tốc độ và nối frame cuối + khoảng lặng kèm cảnh báo.
   - Bỏ hoàn toàn `setpts=0.985*PTS` khỏi `anti_duplicate` (chỉ chỉnh zoom crop + màu nhẹ + `setsar=1`, giữ nguyên `720` frames & đồng bộ A/V).
   - Cập nhật `write_srt_and_posting_pack()` bám sát `timeline_durations` thực tế và chặn không vượt quá `max_duration_sec`.
2. **Siết endpoint API & giữ output an toàn (`app/main.py`, `static/index.html`, `static/app.js`):**
   - `api_upload_scene_video()`: kiểm tra giải mã thực tế clip upload (lỗi trả HTTP 400).
   - `api_render_final()`: bắt buộc đủ và đúng thứ tự `1..scene_count` cảnh; báo lỗi HTTP 502 nếu TTS lỗi hoặc HTTP 400 nếu TTS dài hơn timeline (không cắt cụt); xử lý rõ BGM `none`/`custom`; render qua file `_staging_*` để **giữ nguyên output hợp lệ cũ** và không đặt `completed` khi thất bại; thêm tùy chọn `burn_captions` tối giản cạnh `#chkAntiDup` và cập nhật đúng nhãn `#chkAntiDup`.
3. **Kiểm thử offline (`tests/test_video_timeline.py`, `tests/test_pipeline.py`):**
   - Thêm 6 bài test toàn diện `tests/test_video_timeline.py` và chuyển fixture TTS trong `tests/test_pipeline.py` sang WAV sinh cục bộ để toàn bộ bộ test chạy 100% offline.

### FILES_MODIFIED
- `app/video_engine.py`
- `app/main.py`
- `static/index.html`
- `static/app.js`
- `tests/test_video_timeline.py` (mới)
- `tests/test_pipeline.py`
- `AI_COLLABORATION/test_results/TASK-002_TEST.md` (mới)
- `AI_COLLABORATION/responses/TASK-002_RESPONSE.md` (mới)
- `AI_COLLABORATION/SHARED_REPORT.md`
- `AI_COLLABORATION/CURRENT_STATUS.json`
- *(Không đụng tới `ai_bridge/` hay `AI_COLLABORATION/scripts/` — `0` bytes diff).*

### FUNCTIONS_MODIFIED
- `app/video_engine.py`: `probe_video_info`, `inspect_media_exact`, `probe_audio_duration`, `validate_timeline_segments`, `_mix_final_audio_and_mux`, `_stitch_exact_timeline`, `stitch_final_video`, `write_srt_and_posting_pack`.
- `app/main.py`: `RenderFinalRequest`, `api_upload_scene_video`, `api_render_final`.

### BEFORE_AND_AFTER
- **Before (Default 3×8s, `crossfade_sec=0.35`):** `699` frames, video `23.300s`, audio `23.300s`, container `23.300s`, `30fps`, `SAR 1:1`, `44100Hz` stereo.
- **Before (`anti_duplicate=True`):** `689` frames, video `22.9667s` vs audio `23.300s` (`0.333s` lệch A/V), `SAR 2205:2204`.
- **After (`exact_timeline=True`, cả `anti_duplicate=False` & `True`):** **`720` frames**, video **`24.000s`**, audio **`24.000s`**, container **`24.000s`**, **`30.0 fps`**, **`SAR 1:1`**, **`44100Hz` stereo**; **SRT:** `00:00:00,000 -> 00:00:08,000`, `00:00:08,000 -> 00:00:16,000`, `00:00:16,000 -> 00:00:24,000`.

### TEST_COMMANDS
```bash
.venv/bin/pytest -v tests/test_video_timeline.py
.venv/bin/pytest -v tests/test_pipeline.py
.venv/bin/pytest -v
python3 AI_COLLABORATION/scripts/deliver_task.py scan
```

### TEST_RESULTS
- `.venv/bin/pytest -v tests/test_video_timeline.py` (Exit code `0`): **`6 passed, 1 warning in 46.22s`**.
- `.venv/bin/pytest -v tests/test_pipeline.py` (Exit code `0`, dùng WAV offline thay Edge-TTS mạng): **`5 passed, 1 warning in 12.51s`**.
- `.venv/bin/pytest -v` (Exit code `0`): **`32 passed, 1 warning in 124.34s (0:02:04)`** (`0` failed).
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `79` files, `131` history blobs, `45` ZIP members, `0` secrets.

### REMAINING_BUGS
- Không còn lỗi trong phạm vi timeline ghép video; các hạng mục tiếp theo (giọng Bắc, khóa sản phẩm và nền nhất quán) thuộc nhiệm vụ sau của roadmap.

### KNOWN_LIMITATIONS
- Trong `tests/test_pipeline.py`, `test_end_to_end_audio_loudness_smoke_and_clip_audio` sử dụng WAV `10.0s` tổng hợp cục bộ thay cho Edge-TTS mạng để chạy 100% offline không phụ thuộc internet; Edge-TTS thực tế vẫn giữ nguyên trong `app/providers.py` khi chạy live.
- Các clip chênh lệch thời lượng quá ngưỡng an toàn (`< target - 0.75s` hoặc `> target + 0.35s`) sẽ bị từ chối yêu cầu nạp clip đúng thời lượng thay vì cắt/ép tốc độ làm hỏng lời nói.

### COST_IMPACT
- **`0 VNĐ`**. 100% FFmpeg cục bộ trên MacBook M2, không gọi Google Flow hay Runware/API trả phí.

### PERFORMANCE_IMPACT
- Ghép `3×8s` mất khoảng ~3–5 giây cục bộ trên Apple Silicon; encode AAC một lần duy nhất giúp âm thanh rõ và tránh méo pha tại điểm cắt.

### RISKS
- Nếu người dùng nạp clip Google Flow 8s nhưng thực tế Google Flow trả về 7.1s (`< 7.25s`), bộ lọc sẽ từ chối an toàn thay vì tự kéo giãn tốc độ gây giật; có thể tinh chỉnh `SHORT_PAD_MAX_DEFICIT_SEC` nếu thực tế Google Flow lệch lớn hơn `0.75s`.

### QUESTIONS_FOR_BROWSE
1. `SỐ 1` nghiệm thu số đo `720 frames / 24.000s / SAR 1:1 / 30fps / 44100Hz` và toàn bộ kiểm thử của `TASK-002` để duyệt `APPROVED` và chuyển tiếp sang nhiệm vụ ưu tiên tiếp theo của **AFFILI STUDIO** (giọng Bắc / khóa sản phẩm / nền) chứ?

### RECOMMENDATIONS
- Nhập **`1`** trong **ứng dụng ChatGPT** để SỐ 1 kiểm định `TASK-002` (`45e702b097004972cb6edca4a390351258095704`) và phát hành nhiệm vụ tiếp theo hoàn thiện AFFILI STUDIO.

### NEXT_ACTION
1. Đợi **SỐ 1** kiểm định `TASK-002` trên nhánh `collaboration` (`TASK_STATUS: READY_FOR_REVIEW`).
2. Không tự merge `main`, không tự bật chế độ chạy nền 30 phút.
