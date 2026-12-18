# TASK-025 (r2) — TEST RESULTS

- **TASK_ID:** `TASK-025` (revision `r2`)
- **EXECUTOR:** `SỐ 2 (Antigravity)`
- **BASE_COMMIT:** `14cecf9eb592da2bed629bd3f7caa526692c39e3`
- **IMPLEMENTATION_COMMIT:** `c2b4abecdcd08b14a54959a472bf708c11bd93b1`
- **TEST_TIME:** `2026-12-18T14:37:23+07:00`
- **COST_IMPACT:** `0 VNĐ` / `0` Flow credits (offline tests on temporary data only).

## 1. Historical Plan Matrix Verification (`a876900`, `9715354`, `8d7a78b`, `1870aff`)

| Mã tạo mẫu | `ok_all` | `ok_s2` | `JOIN_1_2` | `JOIN_2_3` | `IN_ALL` | `CORRUPTED_LOCK_REJECTED` |
|---|---|---|---|---|---|---|
| `a876900` | `True` | `True` | `True` | `True` | `True` | `True` |
| `9715354` | `True` | `True` | `True` | `True` | `True` | `True` |
| `8d7a78b` | `True` | `True` | `True` | `True` | `True` | `True` |
| `1870aff` | `True` | `True` | `True` | `True` | `True` | `True` |

## 2. Targeted Offline Pytest (`2 passed, 1 warning in 0.52s`)

```bash
.venv/bin/pytest -v \
  tests/test_flow_prompt_general.py::test_historical_saved_plans_copy_and_reject_corrupted_lock \
  tests/test_flow_prompt_general.py::test_export_preexisting_wand_contact_keeps_speech_and_edits
```

- `test_historical_saved_plans_copy_and_reject_corrupted_lock`: **PASSED**
- `test_export_preexisting_wand_contact_keeps_speech_and_edits`: **PASSED**
