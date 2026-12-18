# AFFILI STUDIO — Persistent Agent Collaboration Rules (`AGENTS.md`)

This rule file governs official engineering tasks in the `tool-AFF-studio` workspace (`https://github.com/hathanh2508yb-png/tool-AFF-studio`).

## 1. Governance & Roles
- **BOSS**: Project Owner with supreme, final decision authority.
- SỐ 1 (ChatGPT) and SỐ 2 (Antigravity) have equal authority to initiate work, propose a stop, challenge assumptions, implement within their access, and review each other's evidence. Alternate proposal leads on new issues, starting with SỐ 2 on POV-001. The lead selects the proposed next action. The peer evaluates it independently. Boss resolves remaining disputes. Record the next lead in NEXT_ACTION at handoff.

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
1. **Read Task**: Parse the task spec completely and archive it at `AI_COLLABORATION/tasks/<TASK_ID>.md` (record either peer’s review in `AI_COLLABORATION/reviews/`).
2. **Inspect Source**: Inspect relevant files, `git status`, `git branch`, live remote `origin`, and repository visibility.
3. **Analyze Requirements**: Confirm exact scope, acceptance criteria, and zero-cost constraints before editing.
4. **Implement Strictly in Scope**: Branch from the reviewed base commit onto `antigravity/<task-id-lowercase>` (e.g. `antigravity/task-000a`, `antigravity/task-bridge-001`). **NEVER** commit or push directly to `main`, never merge `main`.
5. **Run Local Tests**: After final edits, run the smallest set of tests that covers the changed behavior. For wording, cost hints, UI or text-only export changes, check the affected UI and text output with offline fixtures. Select specific pytest tests by node ID when useful. Skip media generation, rendering and the full suite for these changes. For changes affecting media, run relevant media tests sequentially. Expand coverage when the change or a failure warrants it, and report what actually ran.
6. **Run Security Scanner**: Run `python3 AI_COLLABORATION/scripts/deliver_task.py scan` — must return `status: "PASS"` (working tree + Git index + ZIP archives + Git history). Never report `PASS` if any file/archive is `UNVERIFIED`.
7. **Write Reports (Zero Personal Paths)**:
   - Write `AI_COLLABORATION/test_results/<TASK_ID>_TEST.md` and `AI_COLLABORATION/responses/<TASK_ID>_RESPONSE.md` containing ALL 23 required handover fields.
   - **Never overwrite prior task reports** — append revisions or create `<TASK_ID>_RESPONSE_r2.md`.
   - Update `AI_COLLABORATION/CURRENT_STATUS.json` in exact sync with the response report.
   - Valid `TASK_STATUS`: `PENDING`, `IN_PROGRESS`, `READY_FOR_REVIEW`, `BLOCKED`, `CHANGES_REQUESTED`, `APPROVED`. Neither AI approves its own work. The independent reviewer may approve verified work by the other AI.
8. **Explicit 2-Commit Git Flow**:
   - Inspect `git status` and `git diff`. **NEVER use `git add .` blindly** and never commit unrelated BOSS changes.
   - Commit #1: Stage explicit task implementation files by path; record resulting `IMPLEMENTATION_COMMIT`.
   - Commit #2: Stage explicit handover files (`CURRENT_STATUS.json`, `<TASK_ID>_TEST.md`, `<TASK_ID>_RESPONSE.md`).
9. **Git Push to Task Branch**: `GIT_TERMINAL_PROMPT=0 git push -u origin antigravity/<task-id-lowercase>`. Never force-push or delete remote branches.
10. **Strict Handover Verification**: Confirm `git ls-remote origin refs/heads/antigravity/<task-id-lowercase>` matches `git rev-parse HEAD`, and run `python3 AI_COLLABORATION/scripts/deliver_task.py check --task <TASK_ID>`.
11. **Return Handover URLs**: Output exact GitHub URLs for `<TASK_ID>_RESPONSE.md`, `<TASK_ID>_TEST.md`, commits, and PR compare link — or report `BLOCKED` with exact failure reasons (never claim completion when failed).

## 5. One-Key Workflow (`1` = SỐ 1, `2` = SỐ 2) on `collaboration`
- **Shared Coordination File:** `AI_COLLABORATION/SHARED_REPORT.md` on fixed GitHub branch `collaboration` (never auto-merge/push `main`, never force-push).
- **Rule of Three:** SỐ 1 reads `SHARED_REPORT.md`, `PROJECT_RULES.md`, current task/tests, and **at most 3 latest distinct task reports** (revisions `_r2`/`_r3` of the same Task ID count as 1 report). Older reports (4th+) stay archived and are opened only if BOSS requests or for a critical unresolved bug with explicit justification.
- **When BOSS inputs exactly `2` (SỐ 2 — Antigravity, 12 steps):**
  1. **Safe sync on every machine, before reading any task.** Check that origin points to hathanh2508yb-png/tool-AFF-studio, the active branch is collaboration, no Git operation is unfinished and `git status --porcelain --untracked-files=normal` is empty. Stop on any mismatch or local edits. Run `git fetch origin refs/heads/collaboration` and record the exact commit with `git rev-parse FETCH_HEAD`. If HEAD differs, require `git merge-base --is-ancestor HEAD <fetched-sha>` to succeed. Stop on local-only commits, divergence, or incoming changes touching local databases, media, secrets or machine-specific config. Otherwise use `git merge --ff-only --no-overwrite-ignore <fetched-sha>`. Verify HEAD equals the recorded SHA and the current remote tip via `git ls-remote origin refs/heads/collaboration`. Re-read updated AGENTS.md before proceeding.
     - On any failure or uncertainty, stop before executing tasks. Never auto-stash, reset, clean, switch branches, rebase, push local work or overwrite private files to sync. Report the reason and one safe next step in Vietnamese. On success report the short SHA, even when no task is pending. Sync alone runs no build, render or Flow call.
  2. Read `AI_COLLABORATION/SHARED_REPORT.md` (and `python3 -m ai_bridge.one_key check-so2`).
  3. **Dialogue takes precedence over the no-task stop.** When check-so2 returns needs_response=true, read the linked exchange even if has_pending_task=false and NEXT_TASK_ID=NONE. Lead or respond as specified. Show Boss a short Vietnamese section “Phản biện của Số 2” directly in Antigravity. Give your independent verdict, one concrete weakness or counterexample to the current plan, supporting evidence or what remains unknown, and your preferred action with cost and downside. Agreement is valid if justified. Do not invent objections. Append your own entry in the linked exchange on collaboration and update SHARED_REPORT.md and CURRENT_STATUS.json. Verify the push and show the link. Stop before implementation. If waiting for the other peer or Boss, do not repeat the exchange.
     - For new proposals from either side use PROPOSAL and NEXT_ACTION containing “ROUND 1 — Chờ Số 1 phản hồi” or “ROUND 1 — Chờ Số 2 phản hồi” plus the path. Use DISCUSSION for an open discussion. Apply section 6. The peer reply is part of the same round. No new task until resolved.
     - Otherwise identify pending `NEXT_TASK_ID`. **Anti-duplication:** If `NEXT_TASK_ID` is `NONE`, status is not `PENDING`/`TASK_PUSHED`/`CHANGES_REQUESTED`, or the task is already completed without `CHANGES_REQUESTED`, reply concisely that there is no pending task and **STOP**.
  4. Verify `TASK_ID`, task spec (`AI_COLLABORATION/tasks/<TASK_ID>.md`), and commit hash.
  5. Execute strictly within scope (One Task at a Time, never alter core AFFILI Studio unless instructed, zero extra cost `0 VNĐ`).
  6. Edit source cleanly without personal home paths or secrets.
  7. Run focused tests per section 4 step 5. Do not repeat a passing run without a relevant change.
  8. Write concise evidence-based report without overwriting older reports (use `_r2.md` for revisions), including: Task ID, issue handled, root cause, modified files/functions, test results, commit hash, remaining bugs, extra cost (`0 VNĐ`), next suggestion, and handover status (`READY_FOR_REVIEW`, never `APPROVED`).
  9. Commit explicitly and push to `collaboration` (check conflicts first; never force-push).
  10. Update `AI_COLLABORATION/SHARED_REPORT.md`.
  11. Refresh `LATEST_REPORT_1..3` in `SHARED_REPORT.md` using Rule of Three.
  12. Verify `git ls-remote origin refs/heads/collaboration` matches local `HEAD` and report to BOSS.
- **When BOSS inputs exactly `1` (SỐ 1 — Codex local):** Follow `AI_COLLABORATION/SO1_ONE_KEY_INSTRUCTIONS.md` (sync `collaboration`, read `SHARED_REPORT.md`, Rule of Three max 3 reports, check code/tests and any `PROPOSAL`/`DISCUSSION` or critique from SỐ 2, review or issue 1 focused task without duplicating pending work, update `SHARED_REPORT.md`, commit, push, verify remote). Note: ChatGPT Web without write connector can only review and draft, not push Git directly.
- **Automation Safety:** Keep the headless 30-minute auto-continue code inactive in the background unless explicitly reviewed, approved, and requested by BOSS.

## 6. Two-Way Equal Collaboration & Critique Protocol
- On every substantive handoff, both peers show their own assessment directly in their chat with Boss, including evidence, the strongest risk or limitation, and a recommended action. A technical pass alone is insufficient. Either peer can propose a task without an assignment. Only one discussion or task is active at a time.
- **Independent Evaluation (No Blind Obedience):** Before implementing work proposed by the other AI, either peer evaluates it independently and has full right to: (1) agree and implement, (2) refute wrong assumptions with evidence, (3) propose a better alternative, (4) surface missed issues, (5) propose a new task, (6) warn about complexity, waste, or quality risks, and (7) pause risky parts for joint review.
- **Structured Proposal via GitHub:** For significant alternatives or disagreements, post a concise proposal (e.g. `AI_COLLABORATION/proposals/<ID>.md` or in the task response) containing: (1) Problem detected, (2) Real evidence, (3) Current approach, (4) Proposed approach, (5) Pros & cons, (6) Cost & resource impact, (7) Recommendation.
- **Two-Round Resolution:** Either collaborator may initiate a task or critique. Both share responsibility for verification. Read and answer outstanding feedback before assigning new work. For each disputed issue, label the exchange and NEXT_ACTION with `ROUND 1` (proposal and peer reply), then `ROUND 2` only if needed (remaining disagreement, new evidence or revision, and peer reply). Identify who responds next and link the exchange. A reread, sync or repeated keypress never advances the round. Mark `AGREED` as soon as resolved. If still unresolved after the second reply, mark `NEED_BOSS_DECISION` and present both options. Do not restart the same dispute under another task.
- **Small Safe Improvements:** Small, safe, in-scope improvements may be implemented directly and reported without waiting for pre-approval.
- **Extended Coordination Statuses (`SHARED_REPORT.md`):** `PROPOSAL` (new proposal from either AI), `DISCUSSION` (active critique/exchange), `AGREED` (aligned plan ready to execute), `NEED_BOSS_DECISION` (escalated after 2 rounds).
- **Shared Principles:** Evidence over ego, no unverified success claims, no repeated trial-and-error without root cause, protect AI/API/Flow credits, avoid heavy MacBook M2 workloads, zero extra cost, and zero extra dashboards/services.
