# TASK-000A — COLLABORATION PROTOCOL HARDENING

- **ISSUED_BY:** `SỐ 1 — ChatGPT (Chief Architect & QA)`
- **ASSIGNED_TO:** `SỐ 2 — Antigravity`
- **PROJECT_OWNER:** `BOSS`
- **REVIEW_STATUS:** `CHANGES_REQUESTED`
- **PRIORITY:** `P0`
- **BASE_COMMIT:** `4eeb4291980e18b30cda59a1f1be0a077bf81385`
- **BRANCH:** `antigravity/task-000a`
- **REPOSITORY:** `https://github.com/hathanh2508yb-png/tool-AFF-studio`

## Scope
1. Fix `BUG-000A`: Harden `scan_repo()` in `AI_COLLABORATION/scripts/deliver_task.py` (stdlib ZIP inspection with archive-bomb limits, Git index staged blobs, Git history, zero secret value leakage, `UNVERIFIED` on unreadable/unverified files, report historical exposures to BOSS without rewriting history or force pushing).
2. Fix `BUG-000B`: Shared strict Task ID parser (`TASK-000`, `TASK-000A`, `TASK-002`, `TASK-BRIDGE-001`), reject dangerous path/shell characters, and ignore casual chat mentions of Task IDs.
3. Fix `BUG-000C`: Strict `verify_task_handover()` checks (`TASK_ID`, branch mapping, commit existence & ancestry, `CURRENT_STATUS.json` sync, non-empty required fields, strict status semantics, allowed `origin`, `HEAD == remote_head`, forbid self-`APPROVED`).
4. Fix `BUG-000D`: Stop Hook `BLOCKED` recording when `MAX_RETRIES` exhausted + comprehensive isolated bare-remote unit test suite + honest verification of Antigravity Desktop Stop Hook invocation.
5. Fix `BUG-000E`: Governance updates (`BOSS`, `SỐ 1`, `SỐ 2`, `tool-AFF-studio`, actual `Public`/`Private` verification, remove personal home paths from public governance/handover docs) while keeping `LOCAL FIRST`, `ZERO EXTRA COST`, `MACBOOK M2`, `CỐC CỐC`, `GEMINI 135K`.
6. Section 7: Audit Automated AI Bridge compatibility (`codex`, `agy`, non-interactive modes, subscription auth/quotas) empirically without installing tools or enabling billing.
7. Scope restrictions: zero edits to AFFILI Studio business logic (`app/`, `static/`, `config/`, `pyproject.toml`, `start.command`, `README.md`, `tests/test_pipeline.py`), zero Google Flow / paid API calls, zero `main` merges, zero force pushes.
8. Deliver `TASK-000A_RESPONSE.md`, `TASK-000A_TEST.md`, `CURRENT_STATUS.json` on `antigravity/task-000a` with `TASK_STATUS: READY_FOR_REVIEW` and `ADDITIONAL COST: 0 VNĐ`.
