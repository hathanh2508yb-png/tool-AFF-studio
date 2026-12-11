# TASK-005_TEST — COMMERCIAL WORKFLOW ACCEPTANCE

- **TASK_ID:** `TASK-005`
- **BRANCH:** `collaboration`
- **BASE_COMMIT:** `f193e4bcb61a7b912b3325ccf8789d8273209bc5`
- **IMPLEMENTATION_COMMIT:** `0ddf36bdb4c940ab4f98858e4fb62eb1f931921b`
- **COMMERCIAL_STATUS:** `COMMERCIAL_ACCEPTANCE_PENDING` (chờ BOSS chạy 3 clip Google Flow thật & xác nhận `Voices`)
- **ADDITIONAL_COST_VND:** `0`

## 1. Phân biệt rõ: Smoke Test Cốc Cốc thật (Fixture Offline) vs Nghiệm thu Flow thật

- **Đã chạy thật trên trình duyệt Cốc Cốc `156.0.8078.102` (với fixture tổng hợp local, `0 VNĐ`):**
  - Mở `http://127.0.0.1:8788/` qua CDP (`Chrome/156.0.8078.102`), kiểm tra tự nạp 7 ngành hàng, `#chkPlanOfflineOnly` mặc định bật (`offline_only=True`).
  - Nạp 2 ảnh PNG giả lập, tạo kịch bản `3×8s 9:16` (`makeup` / `female_north` / `omni_flash` / `ingredients_voice_ref`), gán vai trò `#2` (`texture_inside`), tải bộ Export `.txt` kiểm tra có đủ `@GiongChinhReview`, `VN-NORTH-F1`, `CONTINUITY LOCK`, biến thể.
  - Nạp 3 clip MP4 8.0s giả lập qua DOM Bước 3, đánh dấu Cảnh 2 `replace_needed` → `#btnRenderFinal` bị chặn `HTTP 400`, `#btnRenderDraft` ghép thành công `BẢN NHÁP` (không ghi đè Final, `status != completed`).
  - Thay riêng Cảnh 2 giữ nguyên Cảnh 1/3 `approved`, tick đủ 5 tiêu chí duyệt Cảnh 2 → bấm `#btnRenderFinal` (BGM=`none`, giữ âm gốc) → xuất `FINAL THƯƠNG MẠI ✓`, `<video>` giải mã `1080×1920`.
  - Kiểm `inspect_media_exact` trên file xuất cuối: `1080×1920`, `30.0fps`, `720 frames`, `24.0s`, âm thanh giải mã được, `subtitles.srt` đúng mốc `00:00:16,000 --> 00:00:24,000`.
  - Kiểm `unavailable` `Voices` fallback sang `prompt_only_ingredients`, `no_speech` không còn `@Voice`, tạo lại plan tương thích giữ nguyên 3 clip & file final cũ, đổi `3 -> 4` cảnh tạo bản sao backup và mở lại thành công qua `#btnOpenBackupProj`.
  - Kết quả CDP: `console_errors: 0`, `js_exceptions: 0`, exit code `0`. Dữ liệu dự án thật `d439ecb3cc88` (`Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g`) giữ nguyên 100%, dự án thử nghiệm đã dọn sạch.
- **Chưa chạy / chờ BOSS nghiệm thu thương mại thật:**
  - Chưa gọi Google Flow thật, chưa kiểm tra nút `Video > Ingredients > Add > Voices` trên tài khoản Google Flow của BOSS, chưa nghe/xem 3 clip Flow thật của cùng 1 sản phẩm. Không giả lập hay suy diễn độ bám giọng Bắc/màu bao bì thật.

## 2. Kết quả Full Suite tuần tự & đo tài nguyên tiến trình (`time -l`)

Lệnh thực thi:
```bash
/usr/bin/time -l .venv/bin/pytest -v
```

- **Exit code:** `0`
- **Tổng hợp:** **`56 passed, 1 warning in 211.46s (0:03:31)`** (`0` failed, `0` skipped).
- Phân bố theo từng file:
  - `tests/test_ai_bridge.py`: `6 passed`
  - `tests/test_collaboration_protocol.py`: `5 passed`
  - `tests/test_commercial_acceptance.py`: `4 passed` (`test_1`..`test_4` mới, gồm Apple `jsc`)
  - `tests/test_flow_continuity.py`: `8 passed`
  - `tests/test_one_key_workflow.py`: `10 passed`
  - `tests/test_pipeline.py`: `5 passed`
  - `tests/test_video_timeline.py`: `9 passed`
  - `tests/test_voice_consistency.py`: `9 passed` (gồm Apple `jsc`)
- Tài nguyên tiến trình (`time -l`, chỉ tính tiến trình pytest, **không phải** tổng RAM toàn máy):
  - `real`: `211.68`s (`695.44`s user, `73.79`s sys)
  - `maximum resident set size`: `748224512` bytes (~713.6 MiB)
  - `peak memory footprint`: `606307336` bytes (~578.2 MiB)

## 3. Bảo mật, phạm vi & server live

- Khác biệt trên `app/video_engine.py`, `ai_bridge/`, `AI_COLLABORATION/scripts/`: `0` bytes.
- Đường dẫn cá nhân trong diff & báo cáo: `0` hits.
- Server local `http://127.0.0.1:8788/api/health`: `HTTP 200`.
- `python3 AI_COLLABORATION/scripts/deliver_task.py scan`: **`PASS`** (`scanned_files: 101`, `scanned_index_blobs: 101`, `scanned_history_blobs: 212`, `forbidden_files: []`, `secret_hits: []`, `history_findings: []`, `unverified_files: []`).
