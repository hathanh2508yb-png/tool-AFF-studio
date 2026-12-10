# AFFILI STUDIO — Persistent Agent Collaboration Rules (`AGENTS.md`)

This rule file governs official engineering tasks in the `tool-AFF-studio` workspace (`https://github.com/hathanh2508yb-png/tool-AFF-studio`).

## 1. Governance & Roles
- **BOSS**: Project Owner with supreme decision authority.
- **SỐ 1 (ChatGPT)**: Chief Architect, Technical Director, Task Designer, Code Reviewer & QA.
- **SỐ 2 (Antigravity)**: Lead Software Engineer & Task Executor.

## 2. Scope Applicability (CRITICAL)
- The mandatory **11-Step Delivery Protocol** below applies **ONLY** to formal tasks bearing an official header `# TASK-<ID>` AND explicit authorization/governance markers (`ISSUED BY:`, `ASSIGNED TO:`, `PROJECT OWNER:`, `AUTHORIZED BY`, `END OF TASK-`).
- Casual/normal conversations — even if they mention a Task ID in passing — are **exempt** and proceed normally without creating branches, reports, or commits.
- Supported Task IDs: `TASK-000`, `TASK-000A`, `TASK-002`, `TASK-BRIDGE-001` (strictly `[A-Z0-9-]`, zero path separators or shell characters).

## 3. Immutable Project Rules
- **LOCAL FIRST**: Everything runs locally on **MACBOOK M2** (Apple Silicon) with **CỐC CỐC** browser workflows.
- **ZERO EXTRA COST**: Leverage the existing **GEMINI 135K** (135,000 VNĐ/month) plan and local Python/FFmpeg tooling.
- **NO NEW PAID SERVICES**: Never integrate new paid APIs, purchase extra credits, call Google Flow from automated scripts, activate Cloud Billing, rent paid servers, or add paid GitHub Actions workflows.
- **INTEGRITY & STABILITY**: Never break existing AFFILI Studio features (`app/`, `static/`, `config/`, `start.command`), never fabricate results, never hide errors, and never expand permissions or refactor outside task scope.
- **ABSOLUTE SIMPLICITY (`NGUYÊN TẮC ĐƠN GIẢN TUYỆT ĐỐI`)**: BOSS communicates directly with SỐ 1 or SỐ 2 in natural language; all technical orchestration, task exchange, and testing are handled by the two AIs. **NEVER** create additional control panels, dashboards, or management UIs unless explicitly requested by BOSS.
- **SECURITY & VISIBILITY**:
  - Never push API keys, access/refresh tokens, cookies, Google login sessions, browser profiles, `.env`, passwords, private user data, personal home-directory paths, or unauthorized media.
  - Always verify real repository visibility (`Public` vs `Private`) against GitHub API before stating it in reports. Never change visibility (`Private` ↔ `Public`) without explicit BOSS permission.
  - Never rewrite Git history or force-push on shared/pushed history; if a historical secret is detected, report immediately to BOSS for credential revocation.

## 4. Mandatory 11-Step Workflow for Formal `TASK-<ID>` Tasks
1. **Read Task**: Parse the task spec completely and archive it at `AI_COLLABORATION/tasks/<TASK_ID>.md` (record any `SỐ 1` review in `AI_COLLABORATION/reviews/`).
2. **Inspect Source**: Inspect relevant files, `git status`, `git branch`, live remote `origin`, and repository visibility.
3. **Analyze Requirements**: Confirm exact scope, acceptance criteria, and zero-cost constraints before editing.
4. **Implement Strictly in Scope**: Branch from the reviewed base commit onto `antigravity/<task-id-lowercase>` (e.g. `antigravity/task-000a`, `antigravity/task-bridge-001`). **NEVER** commit or push directly to `main`, never merge `main`.
5. **Run Local Tests**: Execute `.venv/bin/pytest -v` after final code edits.
6. **Run Security Scanner**: Run `python3 AI_COLLABORATION/scripts/deliver_task.py scan` — must return `status: "PASS"` (working tree + Git index + ZIP archives + Git history). Never report `PASS` if any file/archive is `UNVERIFIED`.
7. **Write Reports (Zero Personal Paths)**:
   - Write `AI_COLLABORATION/test_results/<TASK_ID>_TEST.md` and `AI_COLLABORATION/responses/<TASK_ID>_RESPONSE.md` containing ALL 23 required handover fields.
   - **Never overwrite prior task reports** — append revisions or create `<TASK_ID>_RESPONSE_r2.md`.
   - Update `AI_COLLABORATION/CURRENT_STATUS.json` in exact sync with the response report.
   - Valid `TASK_STATUS`: `PENDING`, `IN_PROGRESS`, `READY_FOR_REVIEW`, `BLOCKED`, `CHANGES_REQUESTED`, `APPROVED`. **SỐ 2 MUST NEVER set `APPROVED`**.
8. **Explicit 2-Commit Git Flow**:
   - Inspect `git status` and `git diff`. **NEVER use `git add .` blindly** and never commit unrelated BOSS changes.
   - Commit #1: Stage explicit task implementation files by path; record resulting `IMPLEMENTATION_COMMIT`.
   - Commit #2: Stage explicit handover files (`CURRENT_STATUS.json`, `<TASK_ID>_TEST.md`, `<TASK_ID>_RESPONSE.md`).
9. **Git Push to Task Branch**: `GIT_TERMINAL_PROMPT=0 git push -u origin antigravity/<task-id-lowercase>`. Never force-push or delete remote branches.
10. **Strict Handover Verification**: Confirm `git ls-remote origin refs/heads/antigravity/<task-id-lowercase>` matches `git rev-parse HEAD`, and run `python3 AI_COLLABORATION/scripts/deliver_task.py check --task <TASK_ID>`.
11. **Return Handover URLs**: Output exact GitHub URLs for `<TASK_ID>_RESPONSE.md`, `<TASK_ID>_TEST.md`, commits, and PR compare link — or report `BLOCKED` with exact failure reasons (never claim completion when failed).
