"""Comprehensive tests for headless AI Bridge (30-min timeout, GitHub two-way sync, worktrees, safety) & TASK-BRIDGE-003 UI removal."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from ai_bridge.engine import AIBridgeEngine, build_subscription_env
from ai_bridge.github_sync import verify_authorized_commit, verify_subscription_mode
from ai_bridge.orchestrator import AutonomousBridgeOrchestrator
from ai_bridge.role_context import build_so1_bootstrap_prompt, load_project_snapshot
from ai_bridge.storage import DEFAULT_CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent


class FakeClock:
    def __init__(self, start: float = 1_700_000_000.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> float:
        self.now += seconds
        return self.now


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=check,
    )


def _setup_temp_bridge_repo(tmp_path: Path, task_id: str = "TASK-TRIAL-001") -> tuple[Path, Path, str, str]:
    bare = tmp_path / "authorized-bare.git"
    bare.mkdir(parents=True, exist_ok=True)
    _git(bare, "init", "--bare", "-b", "main")

    repo = tmp_path / "work"
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "hathanh2508yb-png")
    _git(repo, "config", "user.email", "hathanh2508yb-png@users.noreply.github.com")
    _git(repo, "remote", "add", "origin", str(bare))

    (repo / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
    (repo / "AI_COLLABORATION" / "scripts").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "responses").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "reviews").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "test_results").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "ROADMAP.md").write_text("# Roadmap\n- TASK-TRIAL-001\n- TASK-TRIAL-002\n", encoding="utf-8")
    (repo / "AI_COLLABORATION" / "BUG_TRACKER.md").write_text("# Bugs\n", encoding="utf-8")
    deliver_src = (REPO_ROOT / "AI_COLLABORATION" / "scripts" / "deliver_task.py").read_text(encoding="utf-8")
    (repo / "AI_COLLABORATION" / "scripts" / "deliver_task.py").write_text(deliver_src, encoding="utf-8")

    _git(repo, "add", "AGENTS.md", "AI_COLLABORATION/")
    _git(repo, "commit", "-m", "init repo")
    _git(repo, "push", "-u", "origin", "main")
    main_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

    # Create task branch & push valid READY_FOR_REVIEW commit
    branch = f"antigravity/{task_id.lower()}"
    _git(repo, "checkout", "-b", branch)
    impl_file = repo / "AI_COLLABORATION" / "trial_note.txt"
    impl_file.write_text("trial v1\n", encoding="utf-8")
    _git(repo, "add", "AI_COLLABORATION/trial_note.txt")
    _git(repo, "commit", "-m", f"feat: {task_id} trial")
    impl_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

    head_sha = _commit_handover_docs(repo, task_id, branch, main_sha, impl_sha)
    _git(repo, "push", "-u", "origin", branch)
    return repo, bare, impl_sha, head_sha


def _commit_handover_docs(repo: Path, task_id: str, branch: str, base_sha: str, impl_sha: str) -> str:
    sys.path.insert(0, str(REPO_ROOT / "AI_COLLABORATION" / "scripts"))
    import deliver_task

    resp = repo / "AI_COLLABORATION" / "responses" / f"{task_id}_RESPONSE.md"
    test = repo / "AI_COLLABORATION" / "test_results" / f"{task_id}_TEST.md"
    cs = repo / "AI_COLLABORATION" / "CURRENT_STATUS.json"

    lines = [f"# {task_id} RESPONSE\n"]
    for f in deliver_task.REQUIRED_RESPONSE_FIELDS:
        if f == "TASK_ID":
            v = task_id
        elif f == "TASK_STATUS":
            v = "READY_FOR_REVIEW"
        elif f == "BASE_COMMIT":
            v = base_sha
        elif f == "IMPLEMENTATION_COMMIT":
            v = impl_sha
        elif f == "COST_IMPACT":
            v = "0 VNĐ"
        else:
            v = f"Verified {f}"
        lines.append(f"- **{f}:** `{v}`")
    resp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    test.write_text("# Test\nPassed\n", encoding="utf-8")
    cs.write_text(
        json.dumps(
            {
                "active_task": task_id,
                "status": "READY_FOR_REVIEW",
                "branch": branch,
                "base_commit": base_sha,
                "implementation_commit": impl_sha,
            }
        ),
        encoding="utf-8",
    )
    _git(repo, "add", str(resp), str(test), str(cs))
    _git(repo, "commit", "-m", f"docs: {task_id} handover")
    return _git(repo, "rev-parse", "HEAD").stdout.strip()


def test_1_2_30min_timeout_does_not_fire_early_and_fires_after_1800s(tmp_path: Path) -> None:
    repo, bare, _, head_sha = _setup_temp_bridge_repo(tmp_path, "TASK-TRIAL-001")
    clock = FakeClock()
    calls: list[str] = []

    def so1(mode, worktree, task_id, commit_sha, objective_result, boss_note=""):
        calls.append(f"so1:{task_id}:{commit_sha}")
        return {"decision": "APPROVED", "summary": "Verified commit ok."}

    orch = AutonomousBridgeOrchestrator(
        repo,
        clock=clock,
        allowed_remotes=[str(bare)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False, "codex_subscription": True, "gemini_five_hour_pct": 80},
        so1_runner=so1,
        objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "pytest ok"},
        next_task_provider=lambda tid: None,
    )
    reg = orch.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head_sha)
    assert reg["ok"] is True

    # Test 1: < 30 min (1799s) -> ZERO AI calls
    clock.advance(1799)
    t1 = orch.tick()
    assert t1["action"] == "waiting_countdown"
    assert calls == []

    # Test 2: >= 30 min (1800s) -> auto-review runs once!
    clock.advance(1)
    t2 = orch.tick()
    assert t2["action"] == "roadmap_completed"
    assert calls == [f"so1:TASK-TRIAL-001:{head_sha}"]
    assert orch.storage.get_state()["status"] == "APPROVED"


def test_3_4_5_boss_early_approve_request_changes_and_emergency_stop(tmp_path: Path) -> None:
    # 3. BOSS early approve -> runs once, never duplicates after 30 min
    repo1, bare1, _, head1 = _setup_temp_bridge_repo(tmp_path / "case3", "TASK-TRIAL-001")
    clock1 = FakeClock()
    calls1: list[str] = []
    orch1 = AutonomousBridgeOrchestrator(
        repo1,
        clock=clock1,
        allowed_remotes=[str(bare1)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
        so1_runner=lambda **kw: calls1.append(kw["commit_sha"]) or {"decision": "APPROVED", "summary": "OK"},
        objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "ok"},
        next_task_provider=lambda tid: None,
    )
    orch1.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head1)
    orch1.boss_approve_now("BOSS duyệt sớm")
    assert len(calls1) == 1
    clock1.advance(2000)
    orch1.tick()
    assert len(calls1) == 1  # Never runs twice!

    # 4. BOSS request changes -> prioritizes BOSS instruction immediately
    repo2, bare2, _, head2 = _setup_temp_bridge_repo(tmp_path / "case4", "TASK-TRIAL-001")
    clock2 = FakeClock()
    captured_instr: list[str] = []

    def so2_fix(mode, worktree, task_id, branch, instruction):
        captured_instr.append(instruction)
        p = worktree / "AI_COLLABORATION" / "boss_fix.txt"
        p.write_text("fixed per boss\n", encoding="utf-8")
        return {"ok": True, "summary": "Fixed", "modified_paths": ["AI_COLLABORATION/boss_fix.txt"]}

    orch2 = AutonomousBridgeOrchestrator(
        repo2,
        clock=clock2,
        allowed_remotes=[str(bare2)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
        so2_runner=so2_fix,
        objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "ok"},
    )
    orch2.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head2)
    snap2 = orch2.boss_request_changes("Sửa ngay tiêu đề theo ý BOSS")
    assert captured_instr == ["Sửa ngay tiêu đề theo ý BOSS"]
    assert snap2["state"]["status"] == "WAITING_BOSS_APPROVAL"
    assert snap2["state"]["verified_commit"] != head2

    # 5. BOSS STOP -> never auto-runs past deadline
    repo3, bare3, _, head3 = _setup_temp_bridge_repo(tmp_path / "case5", "TASK-TRIAL-001")
    clock3 = FakeClock()
    calls3: list[str] = []
    orch3 = AutonomousBridgeOrchestrator(
        repo3,
        clock=clock3,
        allowed_remotes=[str(bare3)],
        allowed_authors=["hathanh2508yb-png"],
        so1_runner=lambda **kw: calls3.append("ran") or {"decision": "APPROVED", "summary": "OK"},
    )
    orch3.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head3)
    orch3.boss_emergency_stop()
    clock3.advance(5000)
    res3 = orch3.tick()
    assert res3["action"] == "noop"
    assert calls3 == []


def test_6_7_8_9_push_fail_newer_commit_restart_and_quota_exhausted(tmp_path: Path) -> None:
    # 6. Push failure / unpushed commit -> never starts 30-min countdown
    repo, bare, impl_sha, head_sha = _setup_temp_bridge_repo(tmp_path / "case6", "TASK-TRIAL-001")
    clock = FakeClock()
    orch = AutonomousBridgeOrchestrator(
        repo,
        clock=clock,
        allowed_remotes=[str(bare)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
        objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "ok"},
        next_task_provider=lambda tid: None,
    )
    # Local unpushed commit
    (repo / "AI_COLLABORATION" / "unpushed.txt").write_text("local only\n", encoding="utf-8")
    _git(repo, "add", "AI_COLLABORATION/unpushed.txt")
    _git(repo, "commit", "-m", "unpushed commit")
    unpushed_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    reg_fail = orch.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", unpushed_sha)
    assert reg_fail["ok"] is False
    assert orch.storage.get_state()["status"] == "BLOCKED"
    assert orch.storage.get_state()["approval_deadline_epoch"] is None

    # 7 & 8. Valid commit -> newer commit arrives during wait -> restart restores deadline -> fires cleanly
    _git(repo, "push", "origin", "antigravity/task-trial-001")
    new_head = _commit_handover_docs(repo, "TASK-TRIAL-001", "antigravity/task-trial-001", head_sha, unpushed_sha)
    # Register initial head_sha while remote already has new_head? First reset bare branch to head_sha, register, then push new_head!
    _git(bare, "branch", "-f", "antigravity/task-trial-001", head_sha)
    orch.storage.update_state({"status": "IDLE"})
    assert orch.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head_sha)["ok"] is True

    clock.advance(600)
    _git(repo, "push", "origin", "antigravity/task-trial-001")
    t_sup = orch.tick()
    assert t_sup["action"] == "superseded_wait"
    assert orch.storage.get_state()["verified_commit"] == new_head
    expected_deadline = orch.storage.get_state()["approval_deadline_epoch"]

    # Simulate machine/process restart with NEW orchestrator instance on same DB
    restarted_calls: list[str] = []
    orch_restarted = AutonomousBridgeOrchestrator(
        repo,
        clock=clock,
        allowed_remotes=[str(bare)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
        so1_runner=lambda **kw: restarted_calls.append(kw["commit_sha"]) or {"decision": "APPROVED", "summary": "OK"},
        objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "ok"},
        next_task_provider=lambda tid: None,
    )
    assert orch_restarted.storage.get_state()["approval_deadline_epoch"] == expected_deadline
    clock.advance(1799)
    assert orch_restarted.tick()["action"] == "waiting_countdown"
    clock.advance(1)
    assert orch_restarted.tick()["action"] == "roadmap_completed"
    assert restarted_calls == [new_head]

    # 9. Quota exhausted -> stops cleanly in QUOTA_EXHAUSTED with zero AI runner calls
    repo_q, bare_q, _, head_q = _setup_temp_bridge_repo(tmp_path / "case9", "TASK-TRIAL-001")
    clock_q = FakeClock()
    q_calls: list[str] = []
    orch_q = AutonomousBridgeOrchestrator(
        repo_q,
        clock=clock_q,
        allowed_remotes=[str(bare_q)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": False, "quota_exhausted": True, "reason": "Gemini 5h limit 0%"},
        so1_runner=lambda **kw: q_calls.append("called") or {"decision": "APPROVED", "summary": ""},
    )
    orch_q.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head_q)
    clock_q.advance(1800)
    res_q = orch_q.tick()
    assert res_q["action"] == "quota_exhausted"
    assert orch_q.storage.get_state()["status"] == "QUOTA_EXHAUSTED"
    assert q_calls == []


def test_10_11_12_13_two_way_worktree_rounds_and_stranger_rejection(tmp_path: Path) -> None:
    repo, bare, _, head1 = _setup_temp_bridge_repo(tmp_path, "TASK-TRIAL-001")
    clock = FakeClock()
    observed_reviews: list[str] = []

    def so1(mode, worktree, task_id, commit_sha, objective_result, boss_note=""):
        # SỐ 1 reads exact commit diff/content from worktree!
        show = _git(worktree, "show", "--stat", commit_sha).stdout
        assert task_id in show or "TRIAL" in show or "handover" in show
        observed_reviews.append(f"{task_id}:{commit_sha[:8]}")
        return {"decision": "APPROVED", "summary": f"SỐ 1 verified {commit_sha[:8]}"}

    def so2(mode, worktree, task_id, branch, instruction):
        # Harmless file edit inside isolated Git worktree!
        assert "worktrees" in str(worktree)
        out_rel = f"AI_COLLABORATION/bridge_trials/{task_id}_ARTIFACT.md"
        (worktree / out_rel).parent.mkdir(parents=True, exist_ok=True)
        (worktree / out_rel).write_text(f"# {task_id}\nDone safely in worktree.\n", encoding="utf-8")
        return {"ok": True, "summary": f"Created {out_rel}", "modified_paths": [out_rel]}

    next_tasks = [
        {"task_id": "TASK-TRIAL-002", "title": "Round 2 Harmless Edit", "instruction": "Tạo file thử nghiệm vô hại cho vòng 2"}
    ]

    orch = AutonomousBridgeOrchestrator(
        repo,
        clock=clock,
        allowed_remotes=[str(bare)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
        so1_runner=so1,
        so2_runner=so2,
        objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "pytest ok"},
        next_task_provider=lambda tid: next_tasks.pop(0) if next_tasks else None,
    )

    # Round 1: timeout triggers review of TASK-TRIAL-001 -> pushes TASK-TRIAL-002 -> SỐ 2 edits in worktree & pushes!
    orch.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head1)
    clock.advance(1800)
    r1 = orch.tick()
    assert r1["action"] == "next_task_ready"
    assert r1["task_id"] == "TASK-TRIAL-002"
    assert orch.storage.get_state()["status"] == "WAITING_BOSS_APPROVAL"

    # Round 2: another 30 min -> SỐ 1 reviews TASK-TRIAL-002 commit & completes roadmap!
    clock.advance(1800)
    r2 = orch.tick()
    assert r2["action"] == "roadmap_completed"
    assert len(observed_reviews) == 2
    assert (bare / "refs" / "heads" / "antigravity" / "task-trial-002").is_file()

    # 13. Stranger commit pushed directly to repo -> rejected (BLOCKED)!
    stranger_clone = tmp_path / "stranger"
    _git(tmp_path, "clone", str(bare), str(stranger_clone))
    _git(stranger_clone, "config", "user.name", "evil-stranger")
    _git(stranger_clone, "config", "user.email", "stranger@evil.example")
    _git(stranger_clone, "checkout", "antigravity/task-trial-002")
    (stranger_clone / "AI_COLLABORATION" / "malicious.txt").write_text("hijack\n", encoding="utf-8")
    _git(stranger_clone, "add", "AI_COLLABORATION/malicious.txt")
    _git(stranger_clone, "commit", "-m", "stranger injection")
    _git(stranger_clone, "push", "origin", "antigravity/task-trial-002")
    stranger_sha = _git(stranger_clone, "rev-parse", "HEAD").stdout.strip()

    auth_chk = verify_authorized_commit(
        stranger_clone,
        stranger_sha,
        allowed_remotes=[str(bare)],
        allowed_authors=["hathanh2508yb-png"],
    )
    assert auth_chk["ok"] is False
    assert "Unauthorized commit author" in auth_chk["reason"]


def test_14_control_center_removed_backed_up_and_subscription_guards_intact() -> None:
    snap = load_project_snapshot(REPO_ROOT)
    assert "tool-AFF-studio" in snap["repository"]
    assert "ZERO EXTRA COST" in build_so1_bootstrap_prompt(REPO_ROOT, "Test")

    with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-dummy", "GEMINI_API_KEY": "AIzaDummy"}):
        clean_env = build_subscription_env()
        assert "OPENAI_API_KEY" not in clean_env
        assert "GEMINI_API_KEY" not in clean_env
        # verify_subscription_mode also checks no paid API key present
        assert verify_subscription_mode({"OPENAI_API_KEY": "sk-test"})["ok"] is False

    # Control Center UI & launcher removed per TASK-BRIDGE-003
    assert not (REPO_ROOT / "ai_bridge" / "server.py").exists()
    assert not (REPO_ROOT / "ai_bridge" / "static" / "index.html").exists()
    assert not (REPO_ROOT / "start_bridge.command").exists()

    # Source backups archived safely before removal
    backup_dir = REPO_ROOT / "AI_COLLABORATION" / "archive" / "control_center_backup_task_bridge_003"
    assert (backup_dir / "server.py").is_file()
    assert (backup_dir / "static" / "index.html").is_file()
    assert (backup_dir / "start_bridge.command").is_file()
    assert (backup_dir / "RESTORE_NOTES.md").is_file()

    # Headless bridge modules & 30-minute auto-continue config remain intact
    for rel in ("__init__.py", "storage.py", "role_context.py", "engine.py", "github_sync.py", "orchestrator.py"):
        assert (REPO_ROOT / "ai_bridge" / rel).is_file()
    assert DEFAULT_CONFIG["approval_timeout_seconds"] == 1800
    assert DEFAULT_CONFIG["auto_merge_main"] is False
    assert DEFAULT_CONFIG["extra_budget_vnd"] == 0


def test_15_orchestrator_blocks_on_empty_or_invalid_so1_review(tmp_path: Path) -> None:
    for idx, bad_res in enumerate(({}, {"decision": "", "summary": ""}, {"decision": "MAYBE", "summary": "unclear"})):
        clock = FakeClock()
        repo, bare, _, head_sha = _setup_temp_bridge_repo(tmp_path / f"invalid_rev_{idx}")
        orch = AutonomousBridgeOrchestrator(
            repo,
            clock=clock,
            allowed_remotes=[str(bare)],
            allowed_authors=["hathanh2508yb-png"],
            subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
            so1_runner=lambda **kw: bad_res,  # type: ignore[return-value]
            objective_verifier=lambda wt, tid: {"ok": True, "test_summary": "pytest ok"},
        )
        assert orch.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head_sha)["ok"] is True
        clock.advance(1800)
        res = orch.tick()
        assert res["action"] == "blocked_invalid_review"
        assert res["status"] == "BLOCKED"
        assert orch.storage.get_state()["status"] == "BLOCKED"
        assert orch.storage.get_state()["so1_status"] == "BLOCKED"

    # Even if SỐ 1 writes APPROVED, missing objective test confirmation MUST still block!
    repo_nt, bare_nt, _, head_nt = _setup_temp_bridge_repo(tmp_path / "invalid_no_test")
    orch_no_test = AutonomousBridgeOrchestrator(
        repo_nt,
        clock=FakeClock(),
        allowed_remotes=[str(bare_nt)],
        allowed_authors=["hathanh2508yb-png"],
        subscription_checker=lambda: {"ok": True, "quota_exhausted": False},
        so1_runner=lambda **kw: {"decision": "APPROVED", "summary": "DECISION: APPROVED"},
        objective_verifier=lambda wt, tid: {"ok": False, "reason": "pytest failed", "test_summary": ""},
    )
    assert orch_no_test.register_verified_handover("TASK-TRIAL-001", "antigravity/task-trial-001", head_nt)["ok"] is True
    snap_nt = orch_no_test.boss_approve_now("Kiểm định không bằng chứng")
    assert snap_nt["state"]["status"] == "BLOCKED"
    assert snap_nt["state"]["so1_status"] == "BLOCKED"
