# TASK-002 RESPONSE REPORT (REVISION 2) — PRESERVE SPEECH TAILS

## Section 5 Mandatory Handover Fields

- **TASK_ID:** `TASK-002`
- **TASK_TITLE:** `EXACT VIDEO TIMELINE — REVISION 2 (PRESERVE SPEECH TAILS)`
- **EXECUTOR:** `SỐ 2 — Antigravity`
- **START_TIME:** `2026-12-11T12:28:30+07:00`
- **END_TIME:** `2026-12-11T12:34:46+07:00`
- **BASE_COMMIT:** `a020ed7e30b017bf9be4879bb92cb5439479bed7`
- **IMPLEMENTATION_COMMIT:** `d4213bab87ecb579ac84846ea7a7504403a9955f`
- **TASK_STATUS:** `READY_FOR_REVIEW`

### ROOT_CAUSE_ANALYSIS
1. `validate_timeline_segments()` trước đây chỉ kiểm `video_duration_sec` và bỏ qua `audio_duration_sec` / mẫu PCM thực tế; do đó clip `8.2s` có lời thoại ở `[8.0, 8.2]` vẫn lọt qua dưới dạng cảnh báo cắt đuôi, còn clip hình `8.0s` nhưng track âm thanh `8.25s` lọt qua hoàn toàn không cảnh báo và bị `atrim=end_sample` cắt mất `0.25s` cuối.
2. `validate` cho TTS ở `_mix_final_audio_and_mux()` và `api_render_final()` chấp nhận phần vượt `+0.05s` dựa trên `time=` regex ở stderr thay vì giải mã PCM từng sample trên timeline đã lượng tử hóa; đồng thời `vo_delay_ms = 350` khi `vo_dur` nằm sát biên có thể đẩy phần đuôi ra ngoài `total_samples`.

### IMPLEMENTATION_SUMMARY
1. **Kiểm tra mẫu PCM độc lập & lượng tử hóa timeline (`app/video_engine.py`):**
   - Thêm `compute_quantized_timeline()` làm nguồn duy nhất tính `per_scene_frames`, `per_scene_sec`, `per_scene_samples`, `total_frames`, `total_samples`.
   - Thêm `inspect_audio_pcm()` giải mã trực tiếp stream `0:a:0` sang `44100Hz stereo s16le` PCM để đo chính xác `sample_frames`, `duration_sec`, `last_audible_sample`, `tail_peak_db`, `tail_rms_db` và mức tín hiệu từng vùng (`window_peak_db`); khi `probe_audio_duration()` hoặc `probe_video_info(..., count_frames=True)` giải mã audio lỗi sẽ trả lỗi rõ ràng (không rơi về `Duration:` của container).
   - Siết `validate_timeline_segments()`: đo tách biệt video và audio theo từng sample; nếu `audio_samples > target_samples` và phần đuôi có tín hiệu (`tail_peak_db > -45.0 dB` hoặc `tail_rms_db > -55.0 dB` hoặc `last_audible_sample > target_samples`) thì **từ chối rõ bằng tiếng Việt** nêu đúng cảnh và thời lượng để không cắt lời thoại; chỉ cắt gọn khi đã chứng minh đuôi là khoảng lặng/padding codec thực sự (<= `0.35s`); track audio ngắn hơn vẫn được chèn khoảng lặng cuối đoạn và ghi cảnh báo.
   - Thêm `validate_voiceover_for_timeline()`: bỏ hoàn toàn dung sai `+0.05s` đối với tín hiệu thật; dừng an toàn nếu file TTS không giải mã được; tự động giữ `adelay=350ms` hoặc đưa về `0ms` sao cho không đẩy lời thoại vượt `total_samples`.
2. **Đồng bộ kiểm tra TTS tại API (`app/main.py`):**
   - `api_render_final()` dùng `compute_quantized_timeline(target_durations)` + `validate_voiceover_for_timeline()` ngay sau khi tạo `staging_vo`, giữ nguyên toàn bộ file output cũ và trạng thái dự án nếu bị từ chối.
3. **Bổ sung kiểm thử cận biên (`tests/test_video_timeline.py`):**
   - Thêm 3 test mới (`test_7`, `test_8`, `test_9`) kiểm chứng cả từ chối `8.2s`, `8.0s V + 8.25s A`, TTS `+0.02s`/`+0.05s`/lỗi giải mã, bảo toàn file cũ & trạng thái chưa `completed`, và đo trực tiếp biên độ PCM cuối đoạn sau khi render (`3x8s`, TTS sát `9.85s`, audio ngắn `7.4s`, đuôi lặng `8.15s`).

### FILES_MODIFIED
- `app/video_engine.py`
- `app/main.py`
- `tests/test_video_timeline.py`
- `AI_COLLABORATION/test_results/TASK-002_TEST_r2.md` (mới)
- `AI_COLLABORATION/responses/TASK-002_RESPONSE_r2.md` (mới)
- `AI_COLLABORATION/SHARED_REPORT.md`
- `AI_COLLABORATION/CURRENT_STATUS.json`
- *(Không sửa `static/`, `ai_bridge/`, `AI_COLLABORATION/scripts/`, không ghi đè `TASK-002_RESPONSE.md` cũ).*

### FUNCTIONS_MODIFIED
- `app/video_engine.py`: thêm `compute_quantized_timeline`, `_slice_pcm_stats`, `inspect_audio_pcm`, `validate_voiceover_for_timeline`; cập nhật `probe_video_info`, `probe_audio_duration`, `validate_timeline_segments`, `_mix_final_audio_and_mux`.
- `app/main.py`: cập nhật `api_render_final`.

### BEFORE_AND_AFTER
- **Clip `8.2s` có tín hiệu `[8.0, 8.2]` (target `8.0s`):** BEFORE chấp nhận + cắt đuôi -> AFTER **từ chối** (`8.200s`, đuôi `+0.200s` mức `-20.6 dB`).
- **Video `8.0s` + Audio `8.25s` có tín hiệu `[8.0, 8.25]`:** BEFORE chấp nhận âm thầm (`0` cảnh báo) -> AFTER **từ chối** (`8.250s`, đuôi `+0.250s` mức `-20.9 dB`).
- **TTS `10.03s` có tín hiệu `[10.00, 10.03]` (timeline `10.000s`):** BEFORE lọt dung sai `0.05s` -> AFTER **từ chối** (`10.030s`, đuôi `+0.030s` mức `-21.1 dB`).
- **Output `3x8s` chuẩn (`google_flow_135k`):** giữ nguyên **`720` frames**, **`24.000s`** video & audio (`1,058,400` samples), `1080x1920`, `SAR 1:1`, `30.0 fps`, `44100 Hz` stereo, tín hiệu cuối `[23.75..23.98]` đạt **`-13.19 dB`**.

### TEST_COMMANDS
```bash
.venv/bin/pytest -v tests/test_video_timeline.py
.venv/bin/pytest -v tests/test_pipeline.py
.venv/bin/pytest -v
python3 AI_COLLABORATION/scripts/deliver_task.py scan
```

### TEST_RESULTS
- `.venv/bin/pytest -v tests/test_video_timeline.py` (Exit code `0`): **`9 passed, 1 warning in 74.78s (0:01:14)`**.
- `.venv/bin/pytest -v tests/test_pipeline.py` (Exit code `0`, dùng WAV offline): **`5 passed, 1 warning in 12.58s`**.
- `.venv/bin/pytest -v` (Exit code `0`): **`35 passed, 1 warning in 157.86s (0:02:37)`** (`0` failed, `0` skipped).
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan` (Exit code `0`): **`status: "PASS"`**, `83` files, `144` history blobs, `45` ZIP members, `0` secrets.

### REMAINING_BUGS
- Không còn lỗi trong phạm vi `TASK-002` (bảo toàn lời thoại & timeline chính xác). Các hạng mục tiếp theo (giọng Bắc, khóa sản phẩm và nền) thuộc nhiệm vụ kế tiếp trên roadmap.

### KNOWN_LIMITATIONS
- Ngưỡng phân biệt khoảng lặng/padding AAC đặt tại `SILENCE_TAIL_PEAK_DB = -45.0 dB` và `SILENCE_TAIL_RMS_DB = -55.0 dB` (dựa trên phép đo MDCT boundary ringing của FFmpeg AAC encoder ở ~`-50.3 dB`); tín hiệu thở/nói thì thầm dưới `-45 dB` peak (cực hiếm) sẽ được xem là khoảng lặng.

### COST_IMPACT
- **`0 VNĐ`**. 100% FFmpeg cục bộ trên MacBook M2, không gọi Google Flow hay API trả phí.

### PERFORMANCE_IMPACT
- Giải mã PCM xác thực mất thêm ~`0.05s` mỗi clip 8s / file TTS cục bộ; không đáng kể so với thời gian render FFmpeg.

### RISKS
- Nếu một file MP4 từ bên thứ ba dùng định dạng âm thanh có nhiều khoảng lặng padding dài hơn `0.35s` sau lời nói kết thúc, hệ thống vẫn sẽ từ chối an toàn và yêu cầu clip gọn đúng độ dài.

### QUESTIONS_FOR_BROWSE
1. `SỐ 1` nghiệm thu revision 2 của `TASK-002` (đo PCM độc lập, chặn cắt lời thoại ở mọi biên clip & TTS, giữ nguyên `720 frames / 24.000s / SAR 1:1`, `35 passed`) để đánh dấu `APPROVED` và phát hành nhiệm vụ **giọng Bắc / khóa sản phẩm / nền** cho **AFFILI STUDIO** chứ?

### RECOMMENDATIONS
- Nhập **`1`** trong **ứng dụng ChatGPT** để SỐ 1 kiểm định `TASK-002` revision 2 (`d4213bab87ecb579ac84846ea7a7504403a9955f`) và mở nhiệm vụ tiếp theo.

### NEXT_ACTION
1. Đợi **SỐ 1** kiểm định `TASK-002` revision 2 trên nhánh `collaboration` (`TASK_STATUS: READY_FOR_REVIEW`).
2. Không tự merge `main`, không tự bật chế độ chạy nền 30 phút.
