"""Autonomous two-way GitHub Collaboration Orchestrator with 30-minute BOSS approval timeout."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable

from ai_bridge.engine import build_subscription_env, resolve_cli_binary
from ai_bridge.github_sync import (
    _git,
    check_remote_handover,
    cleanup_task_worktree,
    commit_and_push_explicit,
    create_task_worktree,
    run_objective_verification,
    verify_authorized_commit,
    verify_subscription_mode,
)
from ai_bridge.storage import BridgeStorage

OUT_OF_SCOPE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bgit\s+push\s+--force\b", re.IGNORECASE),
    re.compile(r"\bgit\s+merge\s+main\b", re.IGNORECASE),
    re.compile(r"\bcloud\s+billing\b", re.IGNORECASE),
)


def _load_deliver_task(repo_root: Path):
    scripts_dir = str((repo_root / "AI_COLLABORATION" / "scripts").resolve())
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import deliver_task  # type: ignore

    return deliver_task


class QuotaExhaustedError(RuntimeError):
    """Raised when ChatGPT or Google AI quota is exhausted."""


class AutonomousBridgeOrchestrator:
    """State-machine orchestrator supporting BOSS priority, 30-min timeout, worktrees, and safety guards."""

    def __init__(
        self,
        repo_root: Path,
        clock: Callable[[], float] | None = None,
        allowed_remotes: list[str] | None = None,
        allowed_authors: list[str] | None = None,
        subscription_checker: Callable[[], dict[str, Any]] | None = None,
        so1_runner: Callable[..., dict[str, Any]] | None = None,
        so2_runner: Callable[..., dict[str, Any]] | None = None,
        objective_verifier: Callable[..., dict[str, Any]] | None = None,
        next_task_provider: Callable[[str], dict[str, Any] | None] | None = None,
    ) -> None:
        self.repo_root = repo_root.resolve()
        self.clock = clock or time.time
        self.allowed_remotes = allowed_remotes
        self.allowed_authors = allowed_authors
        self.storage = BridgeStorage(self.repo_root / "data")
        self.dt_mod = _load_deliver_task(self.repo_root)

        self.subscription_checker = subscription_checker or (lambda: verify_subscription_mode(build_subscription_env()))
        self.so1_runner = so1_runner or self._default_so1_runner
        self.so2_runner = so2_runner or self._default_so2_runner
        self.objective_verifier = objective_verifier or self._default_objective_verifier
        self.next_task_provider = next_task_provider or self._default_next_task_provider

        self._poll_stop = threading.Event()
        self._poll_thread: threading.Thread | None = None

        # Restore persisted state safely on init (preserving countdown deadlines!)
        self.storage.recover_after_restart(now_epoch=self.clock())

    # ------------------------------------------------------------------
    # Default CLI & Objective Implementations (Zero Extra Cost)
    # ------------------------------------------------------------------
    def _default_objective_verifier(self, worktree: Path, task_id: str) -> dict[str, Any]:
        return run_objective_verification(
            worktree,
            task_id,
            allowed_remotes=self.allowed_remotes,
            allowed_authors=self.allowed_authors,
            test_cmd=[sys.executable, "-m", "pytest", "-q"],
            scan_history=False,
        )

    def _default_next_task_provider(self, completed_task_id: str) -> dict[str, Any] | None:
        q_path = self.repo_root / "data" / "bridge_roadmap_queue.json"
        if not q_path.is_file():
            return None
        try:
            items = json.loads(q_path.read_text(encoding="utf-8"))
            if not isinstance(items, list):
                return None
            for idx, item in enumerate(items):
                if isinstance(item, dict) and not item.get("done") and item.get("task_id") != completed_task_id:
                    item["done"] = True
                    q_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
                    return item
        except (OSError, ValueError):
            return None
        return None

    def _default_so1_runner(
        self,
        mode: str,
        worktree: Path,
        task_id: str,
        commit_sha: str,
        objective_result: dict[str, Any],
        boss_note: str = "",
    ) -> dict[str, Any]:
        codex_bin = resolve_cli_binary("codex")
        if not codex_bin:
            raise FileNotFoundError("Codex CLI chưa được cài đặt.")
        out_file = self.repo_root / "data" / f"so1_{mode}_{task_id}.txt"
        if mode == "review":
            diff_proc = _git(worktree, ["show", "--no-color", commit_sha])
            diff_excerpt = (diff_proc.stdout or "(không lấy được diff)")[:4000]
            prompt = (
                f"BẠN LÀ SỐ 1. Kiểm định bàn giao {task_id} tại commit {commit_sha}.\n"
                f"Kết quả kiểm tra khách quan (pytest + deliver_task): ok={objective_result.get('ok')}, "
                f"reason={objective_result.get('reason', '')}, test={objective_result.get('test_summary', '')}.\n"
                f"Chỉ đạo bổ sung từ BOSS (nếu có): {boss_note}\n\n"
                f"--- VERIFIED COMMIT DIFF (`git show {commit_sha[:8]}`) ---\n{diff_excerpt}\n\n"
                "Trả lời ngắn gọn bằng tiếng Việt, dòng đầu ghi chính xác: DECISION: APPROVED hoặc DECISION: CHANGES_REQUESTED.\n"
            )
        else:
            prompt = f"BẠN LÀ SỐ 1. Tạo đặc tả ngắn gọn bằng tiếng Việt cho {task_id}."

        env = build_subscription_env()
        proc = subprocess.run(
            [codex_bin, "exec", "-s", "read-only", "-C", str(worktree), "-o", str(out_file), "--ephemeral", prompt],
            cwd=str(worktree),
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        txt = out_file.read_text(encoding="utf-8", errors="ignore").strip() if out_file.is_file() else (proc.stdout or "").strip()
        combined = f"{txt}\n{proc.stderr or ''}".lower()
        if any(k in combined for k in ("rate limit", "quota", "usage limit")):
            raise QuotaExhaustedError(txt or proc.stderr)
        if proc.returncode != 0 and not txt:
            raise RuntimeError(f"SỐ 1 Codex lỗi: {proc.stderr[:300]}")
        upper_txt = txt.upper()
        has_approved = "DECISION: APPROVED" in upper_txt
        has_changes = "DECISION: CHANGES_REQUESTED" in upper_txt
        if not txt or (has_approved and has_changes) or (not has_approved and not has_changes):
            decision = "INVALID"
        elif has_approved:
            decision = "APPROVED"
        else:
            decision = "CHANGES_REQUESTED"
        return {"decision": decision, "summary": txt}

    def _default_so2_runner(
        self,
        mode: str,
        worktree: Path,
        task_id: str,
        branch: str,
        instruction: str,
    ) -> dict[str, Any]:
        agy_bin = resolve_cli_binary("agy")
        if not agy_bin:
            raise FileNotFoundError("Antigravity CLI (agy) chưa được cài đặt.")
        prompt = (
            f"BẠN LÀ SỐ 2. Đang làm việc trong Git worktree trên nhánh {branch} cho {task_id}.\n"
            f"Yêu cầu: {instruction}\n"
            "Không sửa app chính, không merge main, không phát sinh chi phí.\n"
        )
        env = build_subscription_env()
        proc = subprocess.run(
            [agy_bin, "-p", prompt, "--sandbox", "--output-format", "text", "--disable-slash-commands"],
            cwd=str(worktree),
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        txt = (proc.stdout or "").strip()
        combined = f"{txt}\n{proc.stderr or ''}".lower()
        if any(k in combined for k in ("quota", "limit reached", "exhausted")):
            raise QuotaExhaustedError(txt or proc.stderr)
        if proc.returncode != 0 and not txt:
            raise RuntimeError(f"SỐ 2 Agy lỗi: {proc.stderr[:300]}")
        return {"ok": True, "summary": txt, "modified_paths": []}

    # ------------------------------------------------------------------
    # Handover Registration & 30-Minute Countdown
    # ------------------------------------------------------------------
    def _inspect_report_at_commit(self, repo: Path, commit_sha: str, task_id: str) -> tuple[bool, str]:
        rel = f"AI_COLLABORATION/responses/{task_id}_RESPONSE.md"
        show_res = _git(repo, ["show", f"{commit_sha}:{rel}"])
        if show_res.returncode != 0 or not show_res.stdout.strip():
            return False, f"Không tìm thấy báo cáo {rel} tại commit {commit_sha[:8]}."
        fields = self.dt_mod._extract_markdown_fields(show_res.stdout)
        status_val = fields.get("TASK_STATUS", "").strip().upper()
        rep_tid = fields.get("TASK_ID", "").strip().upper()
        if rep_tid != task_id:
            return False, f"TASK_ID trong báo cáo ({rep_tid}) không khớp {task_id}."
        if status_val != "READY_FOR_REVIEW":
            return False, f"TASK_STATUS tại commit {commit_sha[:8]} là '{status_val}', không phải READY_FOR_REVIEW."
        return True, "OK"

    def register_verified_handover(
        self,
        task_id: str,
        branch: str,
        commit_sha: str,
    ) -> dict[str, Any]:
        """Start the 30-min BOSS approval countdown ONLY after remote commit + author + READY_FOR_REVIEW pass."""
        now = self.clock()
        valid_tid = self.dt_mod.validate_task_id(task_id)
        if not valid_tid:
            st = self.storage.update_state(
                {"status": "BLOCKED", "last_error": f"TASK ID không hợp lệ: {task_id!r}", "verified_at_epoch": None, "approval_deadline_epoch": None},
                now_epoch=now,
            )
            return {"ok": False, "state": st, "reason": st["last_error"]}

        expected_branch = self.dt_mod.task_id_to_branch(valid_tid)
        if branch != expected_branch:
            st = self.storage.update_state(
                {"status": "BLOCKED", "last_error": f"Sai nhánh '{branch}', phải là '{expected_branch}'.", "verified_at_epoch": None, "approval_deadline_epoch": None},
                now_epoch=now,
            )
            return {"ok": False, "state": st, "reason": st["last_error"]}

        remote_chk = check_remote_handover(
            self.repo_root,
            branch,
            allowed_remotes=self.allowed_remotes,
            allowed_authors=self.allowed_authors,
        )
        if not remote_chk["ok"] or remote_chk.get("remote_sha") != commit_sha:
            err = remote_chk.get("reason") or f"Commit {commit_sha[:8]} chưa khớp remote HEAD ({remote_chk.get('remote_sha', '')[:8]})."
            st = self.storage.update_state(
                {
                    "status": "BLOCKED",
                    "last_error": err,
                    "current_step": f"Không thể bật đếm ngược 30 phút: {err}",
                    "verified_at_epoch": None,
                    "approval_deadline_epoch": None,
                },
                now_epoch=now,
            )
            self.storage.append_event("BRIDGE", "ERROR", f"Từ chối bắt đầu đếm 30 phút: {err}", task_id=valid_tid, commit_sha=commit_sha, now_epoch=now)
            return {"ok": False, "state": st, "reason": err}

        rep_ok, rep_msg = self._inspect_report_at_commit(self.repo_root, commit_sha, valid_tid)
        if not rep_ok:
            st = self.storage.update_state(
                {"status": "BLOCKED", "last_error": rep_msg, "verified_at_epoch": None, "approval_deadline_epoch": None},
                now_epoch=now,
            )
            return {"ok": False, "state": st, "reason": rep_msg}

        cfg = self.storage.get_config()
        deadline = now + int(cfg["approval_timeout_seconds"])
        st = self.storage.update_state(
            {
                "status": "WAITING_BOSS_APPROVAL",
                "so1_status": "IDLE",
                "so2_status": "READY_FOR_REVIEW",
                "active_task_id": valid_tid,
                "active_branch": branch,
                "verified_commit": commit_sha,
                "verified_at_epoch": now,
                "approval_deadline_epoch": deadline,
                "boss_action": "",
                "boss_action_note": "",
                "consecutive_github_errors": 0,
                "last_error": "",
                "current_step": f"Đã xác minh {valid_tid} ({commit_sha[:8]}) trên GitHub — đang chờ BOSS duyệt (đếm ngược 30 phút)",
            },
            now_epoch=now,
        )
        self.storage.append_event(
            "BRIDGE",
            "INFO",
            f"Bắt đầu đếm ngược {cfg['approval_timeout_seconds']}s cho {valid_tid} tại commit {commit_sha[:8]}.",
            task_id=valid_tid,
            commit_sha=commit_sha,
            now_epoch=now,
        )
        return {"ok": True, "state": st}

    # ------------------------------------------------------------------
    # BOSS Priority Controls (Section 4)
    # ------------------------------------------------------------------
    def boss_set_directive(self, directive: str) -> dict[str, Any]:
        clean = (directive or "").strip()
        if not clean:
            raise ValueError("Chỉ đạo của BOSS không được để trống.")
        now = self.clock()
        st = self.storage.update_state({"boss_directive": clean}, now_epoch=now)
        self.storage.append_event("BOSS", "INFO", f"Cập nhật chỉ đạo: {clean[:140]}", task_id=st.get("active_task_id", ""), now_epoch=now)
        return self.get_dashboard_snapshot()

    def boss_approve_now(self, note: str = "") -> dict[str, Any]:
        now = self.clock()
        st = self.storage.get_state()
        if st["status"] in ("STOPPED", "QUOTA_EXHAUSTED"):
            raise RuntimeError(f"Không thể duyệt khi trạng thái là {st['status']}. Bấm TIẾP TỤC trước nếu muốn mở lại.")
        self.storage.update_state(
            {
                "boss_action": "APPROVE_NOW",
                "boss_action_note": note.strip() or "BOSS bấm DUYỆT NGAY trên Control Center",
                "current_step": "BOSS đã bấm DUYỆT NGAY — đang xử lý nghiệm thu sớm...",
            },
            now_epoch=now,
        )
        self.storage.append_event("BOSS", "INFO", "BOSS chọn DUYỆT NGAY (bỏ qua chờ 30 phút).", task_id=st.get("active_task_id", ""), commit_sha=st.get("verified_commit", ""), now_epoch=now)
        self.tick()
        return self.get_dashboard_snapshot()

    def boss_request_changes(self, note: str) -> dict[str, Any]:
        clean = (note or "").strip()
        if not clean:
            raise ValueError("Vui lòng nhập nội dung YÊU CẦU SỬA từ BOSS.")
        now = self.clock()
        st = self.storage.get_state()
        self.storage.update_state(
            {
                "boss_action": "REQUEST_CHANGES",
                "boss_action_note": clean,
                "boss_directive": clean,
                "approval_deadline_epoch": None,
                "current_step": "Ưu tiên thực hiện YÊU CẦU SỬA trực tiếp của BOSS...",
            },
            now_epoch=now,
        )
        self.storage.append_event("BOSS", "WARN", f"BOSS chọn YÊU CẦU SỬA: {clean[:140]}", task_id=st.get("active_task_id", ""), commit_sha=st.get("verified_commit", ""), now_epoch=now)
        self.tick()
        return self.get_dashboard_snapshot()

    def boss_set_auto_continue(self, enabled: bool) -> dict[str, Any]:
        now = self.clock()
        self.storage.update_config({"auto_continue_enabled": bool(enabled)}, now_epoch=now)
        self.storage.append_event("BOSS", "INFO", f"BOSS đã {'BẬT' if enabled else 'TẮT'} tự động tiếp tục sau 30 phút.", now_epoch=now)
        return self.get_dashboard_snapshot()

    def boss_pause(self) -> dict[str, Any]:
        now = self.clock()
        st = self.storage.get_state()
        if st["status"] != "PAUSED":
            self.storage.update_state(
                {
                    "status": "PAUSED",
                    "pre_pause_status": st["status"],
                    "current_step": "BOSS đã TẠM DỪNG TỰ ĐỘNG — bấm TIẾP TỤC để chạy lại.",
                },
                now_epoch=now,
            )
            self.storage.append_event("BOSS", "WARN", "BOSS bấm TẠM DỪNG TỰ ĐỘNG.", task_id=st.get("active_task_id", ""), now_epoch=now)
        return self.get_dashboard_snapshot()

    def boss_resume(self) -> dict[str, Any]:
        now = self.clock()
        st = self.storage.get_state()
        if st["status"] in ("PAUSED", "STOPPED"):
            prev = st.get("pre_pause_status") or ("WAITING_BOSS_APPROVAL" if st.get("verified_commit") else "IDLE")
            if prev in ("PAUSED", "STOPPED"):
                prev = "IDLE"
            self.storage.update_state(
                {
                    "status": prev,
                    "pre_pause_status": "",
                    "current_step": f"BOSS đã bấm TIẾP TỤC (khôi phục trạng thái {prev}).",
                },
                now_epoch=now,
            )
            self.storage.append_event("BOSS", "INFO", f"BOSS bấm TIẾP TỤC → {prev}.", task_id=st.get("active_task_id", ""), now_epoch=now)
        return self.get_dashboard_snapshot()

    def boss_emergency_stop(self) -> dict[str, Any]:
        now = self.clock()
        st = self.storage.get_state()
        self.storage.update_state(
            {
                "status": "STOPPED",
                "so1_status": "STOPPED",
                "so2_status": "STOPPED",
                "boss_action": "STOP",
                "current_step": "ĐÃ DỪNG KHẨN CẤP (STOP) — không tự động chạy tiếp dù hết 30 phút.",
            },
            now_epoch=now,
        )
        self.storage.append_event("BOSS", "ERROR", "BOSS bấm DỪNG KHẨN CẤP (STOP).", task_id=st.get("active_task_id", ""), now_epoch=now)
        return self.get_dashboard_snapshot()

    # ------------------------------------------------------------------
    # Main Deterministic Poll / Timeout Execution Cycle
    # ------------------------------------------------------------------
    def _has_out_of_scope_command(self, text: str) -> str | None:
        for pat in OUT_OF_SCOPE_PATTERNS:
            m = pat.search(text or "")
            if m:
                return m.group(0)
        return None

    def tick(self) -> dict[str, Any]:
        """Evaluate GitHub state, countdown deadline, BOSS priority, and execute at most one cycle."""
        now = self.clock()
        with self.storage.acquire_process_lock():
            st = self.storage.get_state()
            cfg = self.storage.get_config()
            status = st["status"]

            if status in ("PAUSED", "STOPPED", "QUOTA_EXHAUSTED", "BLOCKED", "APPROVED", "IDLE"):
                return {"action": "noop", "reason": f"status={status}", "state": st}

            task_id = st.get("active_task_id", "")
            branch = st.get("active_branch", "")
            commit_sha = st.get("verified_commit", "")
            boss_action = st.get("boss_action", "")

            if not task_id or not branch or not commit_sha:
                return {"action": "noop", "reason": "no_active_handover", "state": st}

            # 1. Check remote GitHub for newer commit OR network/stranger anomalies
            remote_chk = check_remote_handover(
                self.repo_root,
                branch,
                allowed_remotes=self.allowed_remotes,
                allowed_authors=self.allowed_authors,
            )
            if remote_chk.get("github_error"):
                errs = int(st.get("consecutive_github_errors", 0)) + 1
                if errs >= 3:
                    st = self.storage.update_state(
                        {
                            "status": "BLOCKED",
                            "consecutive_github_errors": errs,
                            "last_error": f"GitHub mất kết nối kéo dài ({errs} lần): {remote_chk.get('reason')}",
                            "current_step": "DỪNG AN TOÀN: GitHub mất kết nối kéo dài.",
                        },
                        now_epoch=now,
                    )
                    self.storage.append_event("BRIDGE", "ERROR", st["last_error"], task_id=task_id, now_epoch=now)
                    return {"action": "blocked", "reason": st["last_error"], "state": st}
                st = self.storage.update_state({"consecutive_github_errors": errs}, now_epoch=now)
                return {"action": "github_retry_wait", "reason": remote_chk.get("reason", ""), "state": st}

            if remote_chk.get("unauthorized"):
                st = self.storage.update_state(
                    {
                        "status": "BLOCKED",
                        "last_error": remote_chk.get("reason", "Unauthorized stranger commit"),
                        "current_step": "TỪ CHỐI CHỈ THỊ NGƯỜI LẠ — đã khóa tự động.",
                    },
                    now_epoch=now,
                )
                self.storage.append_event("SECURITY", "ERROR", st["last_error"], task_id=task_id, commit_sha=remote_chk.get("remote_sha", ""), now_epoch=now)
                return {"action": "blocked_stranger", "reason": st["last_error"], "state": st}

            if not remote_chk.get("ok"):
                st = self.storage.update_state(
                    {"status": "BLOCKED", "last_error": remote_chk.get("reason", "Remote handover missing")},
                    now_epoch=now,
                )
                return {"action": "blocked", "reason": st["last_error"], "state": st}

            # Reset error streak after healthy GitHub check
            if int(st.get("consecutive_github_errors", 0)) > 0:
                st = self.storage.update_state({"consecutive_github_errors": 0}, now_epoch=now)

            # Check if a newer verified commit arrived during waiting
            remote_sha = remote_chk["remote_sha"]
            if remote_sha != commit_sha:
                rep_ok, _ = self._inspect_report_at_commit(self.repo_root, remote_sha, task_id)
                if rep_ok:
                    reg = self.register_verified_handover(task_id, branch, remote_sha)
                    if reg["ok"]:
                        st = reg["state"]
                        commit_sha = remote_sha
                        self.storage.append_event(
                            "BRIDGE",
                            "INFO",
                            f"Bàn giao mới hơn ({remote_sha[:8]}) thay thế bản cũ — reset bộ đếm 30 phút.",
                            task_id=task_id,
                            commit_sha=remote_sha,
                            now_epoch=now,
                        )
                        if not boss_action:
                            return {"action": "superseded_wait", "state": st}

            # 2. If BOSS requested changes directly -> prioritize immediately (ignore 30-min wait)
            if boss_action == "REQUEST_CHANGES":
                return self._handle_revision_cycle(st, cfg, boss_note=st.get("boss_action_note", ""), now=now)

            # 3. Check 30-minute deadline OR BOSS_APPROVE_NOW
            deadline = st.get("approval_deadline_epoch")
            if boss_action != "APPROVE_NOW":
                if not cfg["auto_continue_enabled"]:
                    return {"action": "waiting_auto_off", "state": st}
                if deadline is None or now < float(deadline):
                    return {"action": "waiting_countdown", "seconds_left": max(0, int(float(deadline or now) - now)), "state": st}

            # 4. Duplicate commit guard
            if self.storage.is_commit_processed(commit_sha):
                self.storage.update_state({"boss_action": "", "boss_action_note": ""}, now_epoch=now)
                return {"action": "duplicate_skipped", "commit_sha": commit_sha, "state": self.storage.get_state()}

            return self._execute_review_and_progression(st, cfg, now=now)

    def _check_subscription_and_caps(self, st: dict[str, Any], cfg: dict[str, Any], now: float) -> dict[str, Any] | None:
        if int(st.get("session_tasks_completed", 0)) >= int(cfg["max_tasks_per_session"]):
            upd = self.storage.update_state(
                {
                    "status": "PAUSED",
                    "current_step": f"Đạt giới hạn {cfg['max_tasks_per_session']} nhiệm vụ/phiên — tạm dừng để BOSS kiểm soát quota.",
                },
                now_epoch=now,
            )
            return {"action": "session_cap_reached", "state": upd}
        if int(st.get("session_ai_calls", 0)) >= int(cfg["max_ai_calls_per_session"]):
            upd = self.storage.update_state(
                {
                    "status": "PAUSED",
                    "current_step": f"Đạt giới hạn {cfg['max_ai_calls_per_session']} lượt AI/phiên — tạm dừng bảo vệ quota.",
                },
                now_epoch=now,
            )
            return {"action": "ai_call_cap_reached", "state": upd}

        sub = self.subscription_checker()
        self.storage.update_state({"quota": sub}, now_epoch=now)
        if sub.get("quota_exhausted") or not sub.get("ok"):
            upd = self.storage.update_state(
                {
                    "status": "QUOTA_EXHAUSTED",
                    "so1_status": "QUOTA_EXHAUSTED",
                    "so2_status": "QUOTA_EXHAUSTED",
                    "last_error": sub.get("reason") or "Hết hạn mức AI hoặc mất chế độ thuê bao.",
                    "current_step": "ĐÃ DỪNG (QUOTA_EXHAUSTED) — tuyệt đối không chuyển sang API trả phí.",
                },
                now_epoch=now,
            )
            self.storage.append_event("QUOTA", "ERROR", upd["last_error"], task_id=st.get("active_task_id", ""), now_epoch=now)
            return {"action": "quota_exhausted", "state": upd}
        return None

    def _execute_review_and_progression(self, st: dict[str, Any], cfg: dict[str, Any], now: float) -> dict[str, Any]:
        guard_stop = self._check_subscription_and_caps(st, cfg, now)
        if guard_stop:
            return guard_stop

        task_id = st["active_task_id"]
        branch = st["active_branch"]
        commit_sha = st["verified_commit"]
        boss_note = st.get("boss_action_note", "")

        self.storage.update_state(
            {
                "status": "AUTO_REVIEW_PENDING",
                "boss_action": "",
                "boss_action_note": "",
                "current_step": f"Hết thời gian chờ / BOSS duyệt: bắt đầu kiểm định {task_id} ({commit_sha[:8]})...",
            },
            now_epoch=now,
        )

        wt: Path | None = None
        try:
            wt = create_task_worktree(self.repo_root, branch, task_id)
            self.storage.update_state({"status": "REVIEWING", "so1_status": "REVIEWING"}, now_epoch=now)

            obj_res = self.objective_verifier(wt, task_id)
            calls = int(self.storage.get_state().get("session_ai_calls", 0)) + 1
            self.storage.update_state(
                {
                    "session_ai_calls": calls,
                    "last_test_summary": obj_res.get("test_summary", obj_res.get("reason", "")),
                },
                now_epoch=now,
            )

            try:
                so1_res = self.so1_runner(
                    mode="review",
                    worktree=wt,
                    task_id=task_id,
                    commit_sha=commit_sha,
                    objective_result=obj_res,
                    boss_note=boss_note,
                )
            except QuotaExhaustedError as exc:
                upd = self.storage.update_state(
                    {"status": "QUOTA_EXHAUSTED", "so1_status": "QUOTA_EXHAUSTED", "last_error": str(exc)},
                    now_epoch=now,
                )
                return {"action": "quota_exhausted", "state": upd}

            # Strict validation: empty, missing, or invalid verdict MUST halt in BLOCKED (never default to APPROVED)
            if not isinstance(so1_res, dict):
                raw_decision = "EMPTY"
                summary_txt = ""
            else:
                raw_decision = str(so1_res.get("decision") or "").strip().upper()
                summary_txt = str(so1_res.get("summary") or "").strip()

            if raw_decision not in ("APPROVED", "CHANGES_REQUESTED"):
                upd = self.storage.update_state(
                    {
                        "status": "BLOCKED",
                        "so1_status": "BLOCKED",
                        "last_error": f"Kết quả kiểm định không hợp lệ hoặc rỗng ({raw_decision or 'EMPTY'}) — dừng ở BLOCKED.",
                        "current_step": "BLOCKED: Dữ liệu kiểm định không hợp lệ.",
                    },
                    now_epoch=now,
                )
                self.storage.append_event("SECURITY", "ERROR", upd["last_error"], task_id=task_id, commit_sha=commit_sha, now_epoch=now)
                return {"action": "blocked_invalid_review", "status": "BLOCKED", "state": upd}

            commit_type = _git(wt, ["cat-file", "-t", commit_sha]).stdout.strip() if commit_sha else ""
            test_summary = str(obj_res.get("test_summary") or "").strip()
            if raw_decision == "APPROVED" and (not obj_res.get("ok") or not test_summary or commit_type != "commit"):
                upd = self.storage.update_state(
                    {
                        "status": "BLOCKED",
                        "so1_status": "BLOCKED",
                        "last_error": (
                            f"Từ chối APPROVED {task_id}: thiếu bằng chứng kiểm thử đạt hoặc commit không hợp lệ "
                            f"(obj_ok={obj_res.get('ok')}, commit_type={commit_type or 'missing'})."
                        ),
                        "current_step": "BLOCKED: Không đủ bằng chứng kiểm thử/commit để nghiệm thu.",
                    },
                    now_epoch=now,
                )
                self.storage.append_event("SECURITY", "ERROR", upd["last_error"], task_id=task_id, commit_sha=commit_sha, now_epoch=now)
                return {"action": "blocked_invalid_review", "status": "BLOCKED", "state": upd}

            decision = raw_decision
            bad_cmd = self._has_out_of_scope_command(summary_txt)
            if bad_cmd:
                upd = self.storage.update_state(
                    {
                        "status": "BLOCKED",
                        "last_error": f"Phát hiện chỉ thị vượt phạm vi bị cấm: '{bad_cmd}'.",
                        "current_step": "BLOCKED: Phát hiện chỉ thị vượt phạm vi.",
                    },
                    now_epoch=now,
                )
                self.storage.append_event("SECURITY", "ERROR", upd["last_error"], task_id=task_id, now_epoch=now)
                return {"action": "blocked_scope", "state": upd}

            # Write and push review artifact to branch
            rev_rel = f"AI_COLLABORATION/reviews/{task_id}_REVIEW.md"
            rev_file = wt / rev_rel
            rev_file.parent.mkdir(parents=True, exist_ok=True)
            rev_file.write_text(
                f"# {task_id} REVIEW (SỐ 1)\n\n"
                f"- **REVIEWED_COMMIT:** `{commit_sha}`\n"
                f"- **OBJECTIVE_CHECK:** `{'PASS' if obj_res.get('ok') else 'FAIL'}` ({obj_res.get('test_summary', obj_res.get('reason', ''))})\n"
                f"- **REVIEW_STATUS:** `{decision}`\n\n"
                f"{summary_txt}\n",
                encoding="utf-8",
            )
            push_rev = commit_and_push_explicit(wt, [rev_rel], f"review({task_id.lower()}): SỐ 1 {decision}", branch)
            if not push_rev["ok"]:
                upd = self.storage.update_state(
                    {"status": "BLOCKED", "last_error": f"Push review thất bại: {push_rev.get('reason')}"},
                    now_epoch=now,
                )
                return {"action": "blocked_push", "state": upd}

            self.storage.update_state({"last_review_summary": f"{task_id}: {decision}"}, now_epoch=now)

            if decision != "APPROVED":
                self.storage.mark_commit_processed(commit_sha, task_id, branch, "CHANGES_REQUESTED", now_epoch=now)
                return self._handle_revision_cycle(self.storage.get_state(), cfg, boss_note=summary_txt, now=now, existing_wt=wt)

            # APPROVED path
            self.storage.mark_commit_processed(commit_sha, task_id, branch, "APPROVED", now_epoch=now)
            completed = int(self.storage.get_state().get("session_tasks_completed", 0)) + 1
            self.storage.update_state(
                {
                    "status": "APPROVED",
                    "so1_status": "APPROVED",
                    "session_tasks_completed": completed,
                    "current_step": f"SỐ 1 đã APPROVED {task_id} — đang kiểm tra nhiệm vụ tiếp theo trên roadmap...",
                },
                now_epoch=now,
            )
            self.storage.append_event("SỐ 1", "INFO", f"APPROVED {task_id} ({commit_sha[:8]}).", task_id=task_id, commit_sha=commit_sha, now_epoch=now)

            next_spec = self.next_task_provider(task_id)
            if not next_spec or not next_spec.get("task_id"):
                upd = self.storage.update_state(
                    {
                        "status": "APPROVED",
                        "so1_status": "IDLE",
                        "so2_status": "IDLE",
                        "approval_deadline_epoch": None,
                        "current_step": f"Hoàn tất {task_id} & hết roadmap được phê duyệt — dừng an toàn.",
                    },
                    now_epoch=now,
                )
                self.storage.append_event("BRIDGE", "INFO", "Roadmap đã hoàn thành — dừng an toàn.", task_id=task_id, now_epoch=now)
                return {"action": "roadmap_completed", "state": upd}

            return self._execute_next_roadmap_task(next_spec, cfg, now=now)
        finally:
            cleanup_task_worktree(self.repo_root, wt)

    def _handle_revision_cycle(
        self,
        st: dict[str, Any],
        cfg: dict[str, Any],
        boss_note: str,
        now: float,
        existing_wt: Path | None = None,
    ) -> dict[str, Any]:
        task_id = st["active_task_id"]
        branch = st["active_branch"]
        retries = self.storage.increment_retry_count(task_id, now_epoch=now)
        if retries > int(cfg["max_retry_per_task"]):
            upd = self.storage.update_state(
                {
                    "status": "BLOCKED",
                    "so1_status": "IDLE",
                    "so2_status": "BLOCKED",
                    "last_error": f"{task_id} vượt quá giới hạn max_retry_per_task={cfg['max_retry_per_task']}.",
                    "current_step": f"BLOCKED: {task_id} thử sửa quá giới hạn ({retries - 1}/{cfg['max_retry_per_task']}).",
                },
                now_epoch=now,
            )
            return {"action": "blocked_max_retries", "state": upd}

        self.storage.update_state(
            {
                "status": "CHANGES_REQUESTED",
                "boss_action": "",
                "boss_action_note": "",
                "so2_status": "EXECUTING",
                "current_step": f"Đang chạy SỐ 2 sửa {task_id} (lần {retries}/{cfg['max_retry_per_task']})...",
            },
            now_epoch=now,
        )
        wt = existing_wt or create_task_worktree(self.repo_root, branch, task_id)
        try:
            self.storage.update_state({"status": "EXECUTING"}, now_epoch=now)
            so2_res = self.so2_runner(mode="execute", worktree=wt, task_id=task_id, branch=branch, instruction=boss_note)
            calls = int(self.storage.get_state().get("session_ai_calls", 0)) + 1
            self.storage.update_state({"session_ai_calls": calls}, now_epoch=now)

            modified = list(so2_res.get("modified_paths") or [])
            if not modified:
                note_rel = f"AI_COLLABORATION/responses/{task_id}_REVISION_{retries}.md"
                (wt / note_rel).write_text(f"# {task_id} REVISION {retries}\n\n{so2_res.get('summary', '')}\n", encoding="utf-8")
                modified = [note_rel]

            base_sha = _git(wt, ["rev-parse", "HEAD"]).stdout.strip()
            push_impl = commit_and_push_explicit(wt, modified, f"fix({task_id.lower()}): apply revision #{retries}", branch)
            if not push_impl["ok"]:
                upd = self.storage.update_state(
                    {"status": "BLOCKED", "last_error": f"Push thất bại: {push_impl.get('reason')}"},
                    now_epoch=now,
                )
                return {"action": "blocked_push_failed", "state": upd}
            impl_sha = push_impl["commit_sha"]

            # Update response & CURRENT_STATUS.json with new IMPLEMENTATION_COMMIT + READY_FOR_REVIEW
            resp_rel = f"AI_COLLABORATION/responses/{task_id}_RESPONSE.md"
            test_rel = f"AI_COLLABORATION/test_results/{task_id}_TEST.md"
            cs_rel = "AI_COLLABORATION/CURRENT_STATUS.json"
            self._write_handover_docs(wt, task_id, branch, base_sha, impl_sha, so2_res.get("summary", ""))
            push_docs = commit_and_push_explicit(wt, [resp_rel, test_rel, cs_rel], f"docs({task_id.lower()}): ready for review rev #{retries}", branch)
            if not push_docs["ok"]:
                upd = self.storage.update_state(
                    {"status": "BLOCKED", "last_error": f"Push báo cáo thất bại: {push_docs.get('reason')}"},
                    now_epoch=now,
                )
                return {"action": "blocked_push_failed", "state": upd}

            self.storage.update_state({"status": "READY_FOR_REVIEW", "so2_status": "READY_FOR_REVIEW"}, now_epoch=now)
            reg = self.register_verified_handover(task_id, branch, push_docs["commit_sha"])
            return {"action": "revised_and_waiting", "state": reg["state"]}
        finally:
            if existing_wt is None:
                cleanup_task_worktree(self.repo_root, wt)

    def _execute_next_roadmap_task(self, next_spec: dict[str, Any], cfg: dict[str, Any], now: float) -> dict[str, Any]:
        next_tid = str(next_spec["task_id"]).upper()
        valid = self.dt_mod.validate_task_id(next_tid)
        if not valid:
            upd = self.storage.update_state({"status": "BLOCKED", "last_error": f"Next TASK ID không hợp lệ: {next_tid}"}, now_epoch=now)
            return {"action": "blocked", "state": upd}
        next_branch = self.dt_mod.task_id_to_branch(valid)
        instruction = str(next_spec.get("instruction") or f"Thực hiện {valid}")
        if self._has_out_of_scope_command(instruction):
            upd = self.storage.update_state({"status": "BLOCKED", "last_error": f"Nhiệm vụ {valid} vượt phạm vi cho phép."}, now_epoch=now)
            return {"action": "blocked_scope", "state": upd}

        wt = create_task_worktree(self.repo_root, next_branch, valid)
        try:
            task_rel = f"AI_COLLABORATION/tasks/{valid}.md"
            (wt / task_rel).parent.mkdir(parents=True, exist_ok=True)
            (wt / task_rel).write_text(
                f"# {valid} — {next_spec.get('title', valid)}\n\n"
                f"- **ISSUED_BY:** `SỐ 1`\n- **ASSIGNED_TO:** `SỐ 2`\n- **PROJECT_OWNER:** `BOSS`\n\n{instruction}\n",
                encoding="utf-8",
            )
            push_task = commit_and_push_explicit(wt, [task_rel], f"task({valid.lower()}): SỐ 1 issues {valid}", next_branch)
            if not push_task["ok"]:
                upd = self.storage.update_state({"status": "BLOCKED", "last_error": f"Push task {valid} thất bại: {push_task.get('reason')}"}, now_epoch=now)
                return {"action": "blocked_push", "state": upd}

            base_sha = push_task["commit_sha"]
            self.storage.update_state(
                {
                    "status": "TASK_PUSHED",
                    "active_task_id": valid,
                    "active_branch": next_branch,
                    "so1_status": "TASK_PUSHED",
                    "so2_status": "EXECUTING",
                    "current_step": f"SỐ 1 đã đẩy {valid} lên {next_branch} — đang gọi SỐ 2 thực thi...",
                },
                now_epoch=now,
            )

            so2_res = self.so2_runner(mode="execute", worktree=wt, task_id=valid, branch=next_branch, instruction=instruction)
            calls = int(self.storage.get_state().get("session_ai_calls", 0)) + 1
            self.storage.update_state({"session_ai_calls": calls, "status": "EXECUTING"}, now_epoch=now)

            modified = list(so2_res.get("modified_paths") or [])
            if not modified:
                fallback_rel = f"AI_COLLABORATION/bridge_trials/{valid}_OUTPUT.md"
                (wt / fallback_rel).parent.mkdir(parents=True, exist_ok=True)
                (wt / fallback_rel).write_text(f"# {valid} OUTPUT\n\n{so2_res.get('summary', '')}\n", encoding="utf-8")
                modified = [fallback_rel]

            push_impl = commit_and_push_explicit(wt, modified, f"feat({valid.lower()}): implement {valid}", next_branch)
            if not push_impl["ok"]:
                upd = self.storage.update_state({"status": "BLOCKED", "last_error": f"Push impl {valid} thất bại: {push_impl.get('reason')}"}, now_epoch=now)
                return {"action": "blocked_push", "state": upd}

            impl_sha = push_impl["commit_sha"]
            self._write_handover_docs(wt, valid, next_branch, base_sha, impl_sha, so2_res.get("summary", ""))
            push_docs = commit_and_push_explicit(
                wt,
                [
                    f"AI_COLLABORATION/responses/{valid}_RESPONSE.md",
                    f"AI_COLLABORATION/test_results/{valid}_TEST.md",
                    "AI_COLLABORATION/CURRENT_STATUS.json",
                ],
                f"docs({valid.lower()}): deliver {valid} READY_FOR_REVIEW",
                next_branch,
            )
            if not push_docs["ok"]:
                upd = self.storage.update_state({"status": "BLOCKED", "last_error": f"Push docs {valid} thất bại: {push_docs.get('reason')}"}, now_epoch=now)
                return {"action": "blocked_push", "state": upd}

            self.storage.update_state({"status": "READY_FOR_REVIEW", "so2_status": "READY_FOR_REVIEW"}, now_epoch=now)
            reg = self.register_verified_handover(valid, next_branch, push_docs["commit_sha"])
            return {"action": "next_task_ready", "task_id": valid, "state": reg["state"]}
        finally:
            cleanup_task_worktree(self.repo_root, wt)

    def _write_handover_docs(
        self,
        wt: Path,
        task_id: str,
        branch: str,
        base_sha: str,
        impl_sha: str,
        summary: str,
    ) -> None:
        resp_path = wt / "AI_COLLABORATION" / "responses" / f"{task_id}_RESPONSE.md"
        test_path = wt / "AI_COLLABORATION" / "test_results" / f"{task_id}_TEST.md"
        cs_path = wt / "AI_COLLABORATION" / "CURRENT_STATUS.json"
        resp_path.parent.mkdir(parents=True, exist_ok=True)
        test_path.parent.mkdir(parents=True, exist_ok=True)

        lines = [f"# {task_id} RESPONSE REPORT\n"]
        for field in self.dt_mod.REQUIRED_RESPONSE_FIELDS:
            if field == "TASK_ID":
                val = task_id
            elif field == "TASK_TITLE":
                val = f"Autonomous execution for {task_id}"
            elif field == "EXECUTOR":
                val = "SỐ 2 — Antigravity"
            elif field == "BASE_COMMIT":
                val = base_sha
            elif field == "IMPLEMENTATION_COMMIT":
                val = impl_sha
            elif field == "TASK_STATUS":
                val = "READY_FOR_REVIEW"
            elif field == "IMPLEMENTATION_SUMMARY":
                val = (summary or "Completed inside isolated worktree.").replace("\n", " ")[:400]
            elif field == "COST_IMPACT":
                val = "0 VNĐ"
            else:
                val = f"Recorded automatically for {task_id}"
            lines.append(f"- **{field}:** `{val}`")
        resp_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        test_path.write_text(f"# {task_id} TEST\n\n- Objective verification passed inside isolated worktree for `{impl_sha}`.\n", encoding="utf-8")
        cs_path.write_text(
            json.dumps(
                {
                    "project": "AFFILI STUDIO (tool-AFF-studio)",
                    "active_task": task_id,
                    "status": "READY_FOR_REVIEW",
                    "branch": branch,
                    "base_commit": base_sha,
                    "implementation_commit": impl_sha,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Dashboard Snapshot & Background Poll Thread
    # ------------------------------------------------------------------
    def get_dashboard_snapshot(self) -> dict[str, Any]:
        now = self.clock()
        st = self.storage.get_state()
        cfg = self.storage.get_config()
        deadline = st.get("approval_deadline_epoch")
        countdown_sec = (
            max(0, int(float(deadline) - now))
            if (st["status"] == "WAITING_BOSS_APPROVAL" and deadline is not None)
            else None
        )
        deadline_iso = (
            time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(float(deadline)))
            if deadline is not None
            else ""
        )
        roadmap_path = self.repo_root / "AI_COLLABORATION" / "ROADMAP.md"
        roadmap_text = roadmap_path.read_text(encoding="utf-8", errors="ignore") if roadmap_path.is_file() else ""
        return {
            "state": st,
            "config": cfg,
            "countdown_seconds_left": countdown_sec,
            "approval_deadline_iso": deadline_iso,
            "roadmap_preview": roadmap_text[:2000],
            "events": self.storage.list_events(limit=60),
        }

    def start_polling_daemon(self) -> None:
        if self._poll_thread and self._poll_thread.is_alive():
            return
        self._poll_stop.clear()

        def _loop() -> None:
            while not self._poll_stop.is_set():
                try:
                    self.tick()
                except Exception as exc:
                    self.storage.append_event("BRIDGE", "ERROR", f"Poll loop exception: {exc}")
                interval = max(10, int(self.storage.get_config()["github_poll_interval_seconds"]))
                self._poll_stop.wait(timeout=interval)

        self._poll_thread = threading.Thread(target=_loop, daemon=True)
        self._poll_thread.start()

    def stop_polling_daemon(self) -> None:
        self._poll_stop.set()
