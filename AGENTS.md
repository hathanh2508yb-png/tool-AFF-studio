# FFILI STUDIO — Persistent Agent Collaboration Rules (`AGENTS.md`)

This rule file governs official engineering tasks in `/Users/nganhaly20gmail.com/.gemini/antigravity/scratch/affili-studio` (`https://github.com/hathanh2508yb-png/ffili-studio`).

## 1. Governance & Roles
- **FOUNDER**: Project Owner with supreme decision authority.
- **BROWSE (ChatGPT)**: Chief Architect, Technical Director, Task Designer, Code Reviewer & QA.
- **ANTIGRAVITY**: Lead Software Engineer & Task Executor.

## 2. Scope Applicability (CRITICAL)
- The mandatory **11-Step Delivery Protocol** below applies **ONLY** to formal tasks bearing an explicit `TASK-<ID>` identifier (e.g., `TASK-000`, `TASK-001`, `TASK-001A`) issued by Browse and authorized by Founder.
- Casual/normal conversations without a `TASK-<ID>` are **exempt** and proceed normally without creating branches, reports, or commits.

## 3. Immutable Project Rules
- **LOCAL FIRST & ZERO EXTRA COST**: Optimized for MacBook Apple Silicon M2 using existing local tooling and the Founder's existing 135,000 VNĐ/month Google Gemini plan.
- **NO NEW PAID SERVICES**: Never integrate new paid APIs, purchase credits, activate Cloud Billing, rent paid servers, or trigger paid GitHub Actions.
- **INTEGRITY & STABILITY**: Never break existing FFILI Studio features, never fabricate test/command results, never hide errors, and never refactor architecture outside the assigned task scope.
- **SECURITY**: Never push API keys, access/refresh tokens, cookies, Google login sessions, browser profiles, `.env`, passwords, private user data, or unauthorized media. Never change repository visibility from `Private` to `Public` without explicit Founder authorization.

## 4. Mandatory 11-Step Workflow for Formal `TASK-XXX` Tasks
For every formal `TASK-<ID>`, Antigravity MUST execute ALL 11 steps in order:

1. **Read Task**: Parse the task specification completely and record `AI_COLLABORATION/tasks/<TASK_ID>.md` if not yet recorded.
2. **Inspect Source**: Read only the relevant files and inspect `git status` / `git branch` / `HEAD`.
3. **Analyze Requirements**: Confirm exact scope, acceptance criteria, and zero-cost constraints before editing.
4. **Implement Strictly in Scope**: Create/switch to dedicated branch `antigravity/<task-id-lowercase>` (e.g., `antigravity/task-001`). **NEVER** commit or push directly to `main`.
5. **Run Local Tests**: Execute `.venv/bin/pytest -v` (plus any task-specific verification) after final code edits.
6. **Write Reports**:
   - Create `AI_COLLABORATION/test_results/<TASK_ID>_TEST.md` with exact commands and observed outputs.
   - Create `AI_COLLABORATION/responses/<TASK_ID>_RESPONSE.md` containing ALL required fields (`TASK_ID`, `TASK_TITLE`, `EXECUTOR`, `START_TIME`, `END_TIME`, `BASE_COMMIT`, `IMPLEMENTATION_COMMIT`, `TASK_STATUS`, `ROOT_CAUSE_ANALYSIS`, `IMPLEMENTATION_SUMMARY`, `FILES_MODIFIED`, `FUNCTIONS_MODIFIED`, `BEFORE_AND_AFTER`, `TEST_COMMANDS`, `TEST_RESULTS`, `REMAINING_BUGS`, `KNOWN_LIMITATIONS`, `COST_IMPACT`, `PERFORMANCE_IMPACT`, `RISKS`, `QUESTIONS_FOR_BROWSE`, `RECOMMENDATIONS`, `NEXT_ACTION`).
   - **Never overwrite prior task reports** — append revisions or create `<TASK_ID>_RESPONSE_r2.md` if revising.
   - Update `AI_COLLABORATION/CURRENT_STATUS.json`.
   - Valid `TASK_STATUS` values: `PENDING`, `IN_PROGRESS`, `READY_FOR_REVIEW`, `BLOCKED`, `CHANGES_REQUESTED`, `APPROVED`. **Antigravity MUST NEVER set `APPROVED` for its own work** (use `READY_FOR_REVIEW` when complete).
7. **Security Check**: Run `python3 AI_COLLABORATION/scripts/deliver_task.py scan` and ensure `0` leaked secrets, `0` forbidden files, and `0` `.github/workflows` paid CI triggers.
8. **Explicit Git Commit (2-Commit Pattern)**:
   - Inspect `git status` and `git diff` first.
   - **NEVER run `git add .` blindly** and never commit unrelated Founder changes.
   - Commit #1: Stage explicit task implementation files by path and commit; record resulting 40-char hash as `IMPLEMENTATION_COMMIT` in `<TASK_ID>_RESPONSE.md` and `CURRENT_STATUS.json`.
   - Commit #2: Stage explicit handover files (`CURRENT_STATUS.json`, `<TASK_ID>_TEST.md`, `<TASK_ID>_RESPONSE.md`) and commit.
9. **Git Push to Task Branch**: Run `GIT_TERMINAL_PROMPT=0 git push -u origin antigravity/<task-id-lowercase>`. Never merge into `main`, never force push, never delete branches, and never run destructive resets.
10. **Verify Remote Sync**: Compare `git rev-parse HEAD` against `GIT_TERMINAL_PROMPT=0 git ls-remote origin refs/heads/antigravity/<task-id-lowercase>` and run `python3 AI_COLLABORATION/scripts/deliver_task.py check --task <TASK_ID>`.
11. **Handover Response**: Return exact GitHub URLs for `<TASK_ID>_RESPONSE.md`, `<TASK_ID>_TEST.md`, implementation commit, and branch compare link. Never finish silently without delivering or clearly reporting any failure/blocker (never claim push succeeded if it failed).
