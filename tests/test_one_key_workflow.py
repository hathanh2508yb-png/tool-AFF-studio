"""Comprehensive acceptance tests for TASK-BRIDGE-004: SHARED_REPORT, Rule of Three, and 1/2 One-Key Workflow."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from ai_bridge.one_key import (
    COLLABORATION_BRANCH,
    SHARED_REPORT_FIELDS,
    SHARED_REPORT_REL,
    OneKeyWorkflow,
    build_so1_context,
    parse_shared_report,
    push_branch_checked,
    select_latest_three_reports,
    validate_shared_report,
    write_shared_report,
)
from ai_bridge.storage import DEFAULT_CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent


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


def _setup_collaboration_repo(tmp_path: Path) -> tuple[Path, Path, str]:
    tmp_path.mkdir(parents=True, exist_ok=True)
    bare = tmp_path / "remote.git"
    _git(tmp_path, "init", "--bare", "--initial-branch=main", str(bare))

    seed = tmp_path / "seed"
    _git(tmp_path, "clone", str(bare), str(seed))
    _git(seed, "config", "user.name", "hathanh2508yb-png")
    _git(seed, "config", "user.email", "boss@local.test")

    (seed / ".gitignore").write_text("__pycache__/\n*.pyc\n", encoding="utf-8")
    (seed / "app").mkdir(parents=True, exist_ok=True)
    (seed / "app" / "main.py").write_text("CORE = 'affili_studio'\n", encoding="utf-8")
    (seed / "AI_COLLABORATION" / "responses").mkdir(parents=True, exist_ok=True)
    (seed / "AI_COLLABORATION" / "tasks").mkdir(parents=True, exist_ok=True)
    (seed / "AI_COLLABORATION" / "reviews").mkdir(parents=True, exist_ok=True)
    (seed / "AI_COLLABORATION" / "test_results").mkdir(parents=True, exist_ok=True)
    (seed / "AI_COLLABORATION" / "bridge_trials").mkdir(parents=True, exist_ok=True)
    (seed / "AI_COLLABORATION" / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        REPO_ROOT / "AI_COLLABORATION" / "scripts" / "deliver_task.py",
        seed / "AI_COLLABORATION" / "scripts" / "deliver_task.py",
    )
    (seed / "AI_COLLABORATION" / "PROJECT_RULES.md").write_text("# RULES\n- ZERO EXTRA COST\n", encoding="utf-8")

    _git(seed, "add", ".")
    _git(seed, "commit", "-m", "initial main")
    _git(seed, "push", "-u", "origin", "main")
    main_sha = _git(seed, "rev-parse", "HEAD").stdout.strip()

    _git(seed, "checkout", "-b", COLLABORATION_BRANCH)
    write_shared_report(
        seed / SHARED_REPORT_REL,
        {
            "PROJECT_NAME": "AFFILI STUDIO (tool-AFF-studio)",
            "LAST_UPDATED": "2026-12-10T10:00:00+07:00",
            "CURRENT_TASK_ID": "TASK-001",
            "CURRENT_STATUS": "APPROVED",
            "LAST_REVIEWED_TASK": "TASK-001",
            "LAST_REVIEWED_COMMIT": main_sha,
            "NEXT_TASK_ID": "NONE",
            "NEXT_TASK_URL": "NONE",
            "NEXT_ACTION": "Nhập 1 để SỐ 1 ra mệnh đề mới.",
            "LATEST_REPORT_1": "NONE",
            "LATEST_REPORT_2": "NONE",
            "LATEST_REPORT_3": "NONE",
            "COMPLETED_TASK_IDS": "TASK-001",
            "OPEN_ISSUES": "NONE",
            "BLOCKERS": "NONE",
            "COST_STATUS": "0 VNĐ",
        },
    )
    _git(seed, "add", SHARED_REPORT_REL)
    _git(seed, "commit", "-m", "init collaboration branch")
    _git(seed, "push", "-u", "origin", COLLABORATION_BRANCH)
    return bare, seed, main_sha


def _write_dummy_report(
    repo: Path,
    task_id: str,
    end_time: str,
    commit: str = "abc12345",
    rev: int = 1,
) -> Path:
    suffix = "" if rev == 1 else f"_r{rev}"
    p = repo / "AI_COLLABORATION" / "responses" / f"{task_id}_RESPONSE{suffix}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        f"# {task_id} RESPONSE\n\n"
        f"- **TASK_ID:** `{task_id}`\n"
        f"- **END_TIME:** `{end_time}`\n"
        f"- **IMPLEMENTATION_COMMIT:** `{commit}`\n"
        f"- **TASK_STATUS:** `READY_FOR_REVIEW`\n",
        encoding="utf-8",
    )
    return p


def test_1_full_one_key_cycle_1_then_2_then_1_with_harmless_task(tmp_path: Path) -> None:
    bare, repo, main_sha = _setup_collaboration_repo(tmp_path)
    wf = OneKeyWorkflow(repo, allowed_remotes=[str(bare)], allowed_authors=["hathanh2508yb-png"])

    # BOSS enters `1`: SỐ 1 issues 1 harmless trial task and pushes to collaboration
    r1 = wf.run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "TASK-TRIAL-004",
            "next_task_spec": "# TASK-TRIAL-004\nWrite a harmless verification note.\nEND OF TASK-TRIAL-004.\n",
            "next_action": "Nhập 2 để SỐ 2 thực hiện TASK-TRIAL-004.",
        }
    )
    assert r1["ok"] is True
    assert r1["action"] == "task_issued"
    assert r1["next_task_id"] == "TASK-TRIAL-004"

    shared_after_1 = parse_shared_report(repo / SHARED_REPORT_REL)
    assert shared_after_1["CURRENT_STATUS"] == "TASK_PUSHED"
    assert shared_after_1["NEXT_TASK_ID"] == "TASK-TRIAL-004"

    # Anti-duplication: BOSS presses `1` again while TASK-TRIAL-004 is still pending -> stops cleanly
    r1_dup = wf.run_so1_turn(lambda ctx: {"verdict": "APPROVED", "next_task_id": "TASK-TRIAL-999"})
    assert r1_dup["ok"] is True
    assert r1_dup["action"] == "waiting_for_so2"
    assert not (repo / "AI_COLLABORATION" / "tasks" / "TASK-TRIAL-999.md").exists()

    # BOSS enters `2`: SỐ 2 reads SHARED_REPORT, runs harmless task, pushes concise report & updates SHARED_REPORT
    def harmless_exec(task_id: str, spec: str) -> dict[str, object]:
        trial_file = repo / "AI_COLLABORATION" / "bridge_trials" / "ONE_KEY_TRIAL.txt"
        trial_file.write_text(f"Verified {task_id} without touching app core.\n", encoding="utf-8")
        return {
            "changed_files": ["AI_COLLABORATION/bridge_trials/ONE_KEY_TRIAL.txt"],
            "summary": "harmless one-key verification",
            "issue_fixed": "Kiểm chứng chu trình 1 -> 2 vô hại",
            "root_cause": "Acceptance test Section 11",
            "test_results": "pytest 1/1 PASSED",
        }

    r2 = wf.run_so2_turn(harmless_exec)
    assert r2["ok"] is True
    assert r2["action"] == "handover_pushed"
    assert r2["task_id"] == "TASK-TRIAL-004"
    assert r2["status"] == "READY_FOR_REVIEW"

    shared_after_2 = parse_shared_report(repo / SHARED_REPORT_REL)
    assert validate_shared_report(shared_after_2) == []
    assert shared_after_2["CURRENT_STATUS"] == "READY_FOR_REVIEW"
    assert shared_after_2["NEXT_TASK_ID"] == "NONE"
    assert shared_after_2["LATEST_REPORT_1"].startswith("TASK-TRIAL-004 |")
    assert r2["implementation_commit"] in shared_after_2["LATEST_REPORT_1"]

    # BOSS enters `1` again: SỐ 1 reviews report, approves it, updates SHARED_REPORT
    seen_contexts: list[list[str]] = []

    def so1_approve(ctx: dict[str, object]) -> dict[str, object]:
        seen_contexts.append(list(ctx["included_report_task_ids"]))  # type: ignore[arg-type]
        return {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": r2["implementation_commit"],
            "review_notes": "REVIEW_STATUS: APPROVED (TASK-TRIAL-004)\n",
        }

    r1_final = wf.run_so1_turn(so1_approve)
    assert r1_final["ok"] is True
    assert r1_final["action"] == "review_completed"
    assert seen_contexts == [["TASK-TRIAL-004"]]

    shared_final = parse_shared_report(repo / SHARED_REPORT_REL)
    assert validate_shared_report(shared_final) == []
    assert "TASK-TRIAL-004" in shared_final["COMPLETED_TASK_IDS"]
    assert shared_final["CURRENT_STATUS"] == "APPROVED"
    assert _git(repo, "rev-parse", f"origin/main").stdout.strip() == main_sha


def test_2_rule_of_three_excludes_4th_report_and_deduplicates_revisions(tmp_path: Path) -> None:
    _, repo, _ = _setup_collaboration_repo(tmp_path)
    _write_dummy_report(repo, "TASK-001", "2026-12-10T01:00:00+07:00", "11111111")
    _write_dummy_report(repo, "TASK-002", "2026-12-10T02:00:00+07:00", "22222222")
    _write_dummy_report(repo, "TASK-003", "2026-12-10T03:00:00+07:00", "33333333")
    _write_dummy_report(repo, "TASK-004", "2026-12-10T04:00:00+07:00", "44444444")
    # 3 revisions of TASK-005 MUST collapse into 1 report, NOT 3 separate slots!
    _write_dummy_report(repo, "TASK-005", "2026-12-10T05:00:00+07:00", "55555551", rev=1)
    _write_dummy_report(repo, "TASK-005", "2026-12-10T05:10:00+07:00", "55555552", rev=2)
    _write_dummy_report(repo, "TASK-005", "2026-12-10T05:20:00+07:00", "55555553", rev=3)

    top3 = select_latest_three_reports(repo, limit=3)
    assert [m["task_id"] for m in top3] == ["TASK-005", "TASK-004", "TASK-003"]
    assert top3[0]["revision"] == 3

    ctx = build_so1_context(repo)
    assert ctx["included_report_task_ids"] == ["TASK-005", "TASK-004", "TASK-003"]
    assert ctx["excluded_older_report_task_ids"] == ["TASK-002", "TASK-001"]
    assert len(ctx["reports"]) == 3
    assert (repo / "AI_COLLABORATION" / "responses" / "TASK-001_RESPONSE.md").is_file()

    # Accessing 4th+ older report without explicit reason is rejected
    with pytest.raises(ValueError, match="older_reason"):
        build_so1_context(repo, extra_older_task_ids=["TASK-001"], older_reason="")

    ctx_with_reason = build_so1_context(
        repo,
        extra_older_task_ids=["TASK-001"],
        older_reason="BOSS requested historical baseline check",
    )
    assert [r["task_id"] for r in ctx_with_reason["older_reports"]] == ["TASK-001"]
    assert ctx_with_reason["older_access_reason"] == "BOSS requested historical baseline check"


def test_3_so2_no_pending_task_and_no_duplicate_execution_and_conflict_guard(tmp_path: Path) -> None:
    bare, repo, _ = _setup_collaboration_repo(tmp_path)
    wf = OneKeyWorkflow(repo)

    # 1. Press `2` when NEXT_TASK_ID is NONE -> stops safely without changes
    head_before = _git(repo, "rev-parse", "HEAD").stdout.strip()
    no_task = wf.run_so2_turn(lambda tid, spec: {"summary": "should not run"})
    assert no_task["ok"] is True
    assert no_task["action"] == "no_pending_task"
    assert _git(repo, "rev-parse", "HEAD").stdout.strip() == head_before

    # 2. Press `2` when NEXT_TASK_ID points to an already COMPLETED task with status TASK_PUSHED -> refused
    shared = parse_shared_report(repo / SHARED_REPORT_REL)
    shared["CURRENT_STATUS"] = "TASK_PUSHED"
    shared["NEXT_TASK_ID"] = "TASK-001"
    shared["COMPLETED_TASK_IDS"] = "TASK-001"
    write_shared_report(repo / SHARED_REPORT_REL, shared)
    _git(repo, "add", SHARED_REPORT_REL)
    _git(repo, "commit", "-m", "simulate completed task re-queued")
    _git(repo, "push", "origin", COLLABORATION_BRANCH)

    dup_res = wf.run_so2_turn(lambda tid, spec: {"summary": "should not duplicate"})
    assert dup_res["ok"] is True
    assert dup_res["action"] == "already_completed"

    # 3. CHANGES_REQUESTED creates _r2.md without overwriting original _RESPONSE.md
    orig_report = _write_dummy_report(repo, "TASK-002", "2026-12-10T06:00:00+07:00", "aaaa1111")
    (repo / "AI_COLLABORATION" / "tasks" / "TASK-002.md").write_text("# TASK-002\nFix issue.\n", encoding="utf-8")
    shared["CURRENT_TASK_ID"] = "TASK-002"
    shared["CURRENT_STATUS"] = "CHANGES_REQUESTED"
    shared["NEXT_TASK_ID"] = "TASK-002"
    write_shared_report(repo / SHARED_REPORT_REL, shared)
    _git(repo, "add", "AI_COLLABORATION/responses/TASK-002_RESPONSE.md", "AI_COLLABORATION/tasks/TASK-002.md", SHARED_REPORT_REL)
    _git(repo, "commit", "-m", "queue changes requested for TASK-002")
    _git(repo, "push", "origin", COLLABORATION_BRANCH)

    rev_res = wf.run_so2_turn(lambda tid, spec: {"summary": "fix revision 2", "test_results": "PASSED"})
    assert rev_res["ok"] is True
    assert rev_res["report_path"] == "AI_COLLABORATION/responses/TASK-002_RESPONSE_r2.md"
    assert orig_report.is_file()
    assert "aaaa1111" in orig_report.read_text(encoding="utf-8")

    # 4. External push to collaboration -> conflict detected, push aborted without --force
    external = tmp_path / "external"
    _git(tmp_path, "clone", "-b", COLLABORATION_BRANCH, str(bare), str(external))
    _git(external, "config", "user.name", "external-peer")
    _git(external, "config", "user.email", "peer@local.test")
    (external / "AI_COLLABORATION" / "note.txt").write_text("external update\n", encoding="utf-8")
    _git(external, "add", "AI_COLLABORATION/note.txt")
    _git(external, "commit", "-m", "external advance")
    _git(external, "push", "origin", COLLABORATION_BRANCH)

    stale_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / "AI_COLLABORATION" / "local_only.txt").write_text("local edit\n", encoding="utf-8")
    _git(repo, "add", "AI_COLLABORATION/local_only.txt")
    _git(repo, "commit", "-m", "local diverging edit")
    conflict = push_branch_checked(repo, branch=COLLABORATION_BRANCH, remote="origin", expected_remote_sha=stale_sha)
    assert conflict["ok"] is False
    assert conflict["conflict"] is True


def test_4_real_repo_shared_report_rules_and_zero_core_impact() -> None:
    shared_path = REPO_ROOT / SHARED_REPORT_REL
    assert shared_path.is_file()
    parsed = parse_shared_report(shared_path)
    assert set(parsed.keys()) == set(SHARED_REPORT_FIELDS)
    assert validate_shared_report(parsed) == []
    assert parsed["COST_STATUS"] == "0 VNĐ"

    agents_txt = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    so1_txt = (REPO_ROOT / "AI_COLLABORATION" / "SO1_ONE_KEY_INSTRUCTIONS.md").read_text(encoding="utf-8")
    boss_guide_path = REPO_ROOT / "AI_COLLABORATION" / "BOSS_ONE_KEY_GUIDE.md"
    assert boss_guide_path.is_file()
    boss_txt = boss_guide_path.read_text(encoding="utf-8")
    for txt in (agents_txt, so1_txt, boss_txt, shared_path.read_text(encoding="utf-8")):
        assert "/Users/" not in txt

    assert "One-Key Workflow (`1` = SỐ 1, `2` = SỐ 2)" in agents_txt
    assert ("ChatGPT bản Web" in so1_txt or "ChatGPT Web" in so1_txt) and "Codex CLI local" in so1_txt
    assert "ChatGPT" in boss_txt and "Antigravity" in boss_txt
    assert not (REPO_ROOT / "ai_bridge" / "server.py").exists()
    assert DEFAULT_CONFIG["approval_timeout_seconds"] == 1800
    assert DEFAULT_CONFIG["auto_merge_main"] is False


def _prepare_ready_handover(tmp_path: Path, task_id: str = "TASK-TRIAL-004") -> tuple[Path, Path, str, str]:
    bare, repo, main_sha = _setup_collaboration_repo(tmp_path)
    wf = OneKeyWorkflow(repo, allowed_remotes=[str(bare)], allowed_authors=["hathanh2508yb-png"])
    r1 = wf.run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": task_id,
            "next_task_spec": f"# {task_id}\nHarmless trial.\nEND OF {task_id}.\n",
        }
    )
    assert r1["ok"] is True

    def harmless_exec(tid: str, spec: str) -> dict[str, object]:
        p = repo / "AI_COLLABORATION" / "bridge_trials" / f"{tid}_NOTE.txt"
        p.write_text(f"{tid} executed.\n", encoding="utf-8")
        return {
            "changed_files": [f"AI_COLLABORATION/bridge_trials/{tid}_NOTE.txt"],
            "summary": "harmless check",
            "test_results": "pytest 5/5 PASSED",
        }

    r2 = wf.run_so2_turn(harmless_exec)
    assert r2["ok"] is True
    return bare, repo, main_sha, str(r2["implementation_commit"])


def test_5_strict_review_blocks_missing_empty_and_invalid_verdict(tmp_path: Path) -> None:
    for idx, bad_payload in enumerate((None, {}, {"verdict": ""}, {"verdict": "LGTM", "review_notes": "ok"})):
        case_dir = tmp_path / f"case_{idx}"
        case_dir.mkdir(parents=True, exist_ok=True)
        _, repo, _, _ = _prepare_ready_handover(case_dir, "TASK-TRIAL-004")
        wf = OneKeyWorkflow(repo)

        res = wf.run_so1_turn(lambda ctx, p=bad_payload: p)  # type: ignore[arg-type,return-value]
        assert res["ok"] is False
        assert res["status"] == "BLOCKED"
        assert res["action"] == "blocked"

        shared = parse_shared_report(repo / SHARED_REPORT_REL)
        assert shared["CURRENT_STATUS"] == "BLOCKED"
        assert shared["NEXT_TASK_ID"] == "NONE"
        assert "TASK-TRIAL-004" not in shared["COMPLETED_TASK_IDS"]
        assert not (repo / "AI_COLLABORATION" / "reviews" / "TASK-TRIAL-004_REVIEW.md").exists()

        # Pressing `2` while BLOCKED must stop immediately without edits or commits
        r2_blocked = wf.run_so2_turn(lambda tid, s: {"summary": "must not execute"})
        assert r2_blocked["ok"] is False
        assert r2_blocked["status"] == "BLOCKED"


def test_6_strict_review_requires_valid_commit_and_passing_test_evidence(tmp_path: Path) -> None:
    # (a) missing reviewed_commit -> BLOCKED
    _, repo_a, _, _ = _prepare_ready_handover(tmp_path / "a", "TASK-TRIAL-004")
    res_a = OneKeyWorkflow(repo_a).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "review_notes": "Looks good"}
    )
    assert res_a["ok"] is False and res_a["status"] == "BLOCKED"

    # (b) nonexistent commit -> BLOCKED
    _, repo_b, _, _ = _prepare_ready_handover(tmp_path / "b", "TASK-TRIAL-004")
    res_b = OneKeyWorkflow(repo_b).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": "deadbeef1234",
            "review_notes": "Looks good",
        }
    )
    assert res_b["ok"] is False and res_b["status"] == "BLOCKED"

    # (c) wrong commit (main_sha instead of implementation_commit) -> BLOCKED
    _, repo_c, main_sha_c, _ = _prepare_ready_handover(tmp_path / "c", "TASK-TRIAL-004")
    res_c = OneKeyWorkflow(repo_c).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": main_sha_c,
            "review_notes": "Looks good",
        }
    )
    assert res_c["ok"] is False and res_c["status"] == "BLOCKED"

    # (d) empty review_notes -> BLOCKED
    _, repo_d, _, impl_d = _prepare_ready_handover(tmp_path / "d", "TASK-TRIAL-004")
    res_d = OneKeyWorkflow(repo_d).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl_d, "review_notes": "   "}
    )
    assert res_d["ok"] is False and res_d["status"] == "BLOCKED"

    # (e) missing test result file -> BLOCKED
    _, repo_e, _, impl_e = _prepare_ready_handover(tmp_path / "e", "TASK-TRIAL-004")
    _git(repo_e, "rm", "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST.md")
    _git(repo_e, "commit", "-m", "remove test results file")
    _git(repo_e, "push", "origin", COLLABORATION_BRANCH)
    res_e = OneKeyWorkflow(repo_e).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": impl_e,
            "review_notes": "REVIEW_STATUS: APPROVED",
        }
    )
    assert res_e["ok"] is False and res_e["status"] == "BLOCKED"

    # (f) failing test result file -> BLOCKED; valid passing test + commit + notes -> APPROVED!
    _, repo_f, _, impl_f = _prepare_ready_handover(tmp_path / "f", "TASK-TRIAL-004")
    test_f = repo_f / "AI_COLLABORATION" / "test_results" / "TASK-TRIAL-004_TEST.md"
    test_f.write_text("# TASK-TRIAL-004 TEST\nFAILED tests/test_x.py (1 failed)\n", encoding="utf-8")
    _git(repo_f, "add", "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST.md")
    _git(repo_f, "commit", "-m", "simulate failing test results")
    _git(repo_f, "push", "origin", COLLABORATION_BRANCH)
    res_f_fail = OneKeyWorkflow(repo_f).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": impl_f,
            "review_notes": "REVIEW_STATUS: APPROVED",
        }
    )
    assert res_f_fail["ok"] is False and res_f_fail["status"] == "BLOCKED"

    # Restore valid passing test evidence and reset READY_FOR_REVIEW -> valid APPROVED succeeds
    test_f.write_text("# TASK-TRIAL-004 TEST\n19 passed, 0 failed\n", encoding="utf-8")
    sh = parse_shared_report(repo_f / SHARED_REPORT_REL)
    sh["CURRENT_STATUS"] = "READY_FOR_REVIEW"
    write_shared_report(repo_f / SHARED_REPORT_REL, sh)
    _git(repo_f, "add", AI_COLLABORATION_TEST_REL := "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST.md", SHARED_REPORT_REL)
    _git(repo_f, "commit", "-m", "restore valid test evidence")
    _git(repo_f, "push", "origin", COLLABORATION_BRANCH)

    res_f_ok = OneKeyWorkflow(repo_f).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": impl_f,
            "review_notes": "REVIEW_STATUS: APPROVED (verified commit + test evidence)",
        }
    )
    assert res_f_ok["ok"] is True
    assert res_f_ok["action"] == "review_completed"
    assert "TASK-TRIAL-004" in parse_shared_report(repo_f / SHARED_REPORT_REL)["COMPLETED_TASK_IDS"]


def test_7_anti_duplication_blocks_duplicate_task_issuance_and_reexecution(tmp_path: Path) -> None:
    _, repo, _, impl_sha = _prepare_ready_handover(tmp_path, "TASK-TRIAL-004")
    wf = OneKeyWorkflow(repo)

    # 1. Issuing an already completed Task ID (TASK-001) or self-same Task ID -> BLOCKED
    res_dup = wf.run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "reviewed_commit": impl_sha,
            "review_notes": "REVIEW_STATUS: APPROVED",
            "next_task_id": "TASK-001",
        }
    )
    assert res_dup["ok"] is False
    assert res_dup["status"] == "BLOCKED"
    assert res_dup.get("duplicate_task") is True

    # 2. When CHANGES_REQUESTED is pending, pressing `1` stops cleanly (`waiting_for_so2`) instead of issuing a second task
    sh = parse_shared_report(repo / SHARED_REPORT_REL)
    sh["CURRENT_STATUS"] = "CHANGES_REQUESTED"
    sh["NEXT_TASK_ID"] = "TASK-TRIAL-004"
    write_shared_report(repo / SHARED_REPORT_REL, sh)
    _git(repo, "add", SHARED_REPORT_REL)
    _git(repo, "commit", "-m", "simulate changes requested")
    _git(repo, "push", "origin", COLLABORATION_BRANCH)

    res_wait = wf.run_so1_turn(lambda ctx: {"verdict": "APPROVED", "next_task_id": "TASK-999"})
    assert res_wait["ok"] is True and res_wait["action"] == "waiting_for_so2"

    # 3. Same exact (task_id, base_commit) handover already exists -> SỐ 2 refuses duplicate re-execution
    bare2, repo2, _ = _setup_collaboration_repo(tmp_path / "reexec")
    wf2 = OneKeyWorkflow(repo2)
    r_issue = wf2.run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "TASK-TRIAL-005",
            "next_task_spec": "# TASK-TRIAL-005\nCheck.\nEND OF TASK-TRIAL-005.\n",
        }
    )
    assert r_issue["ok"] is True
    base_same = _git(repo2, "rev-parse", "HEAD").stdout.strip()
    r_exec1 = wf2.run_so2_turn(lambda tid, s: {"changed_files": [], "test_results": "1/1 PASSED"})
    assert r_exec1["ok"] is True
    from ai_bridge.one_key import _has_handover_for_base_commit

    assert _has_handover_for_base_commit(repo2, "TASK-TRIAL-005", base_same) is True
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("ai_bridge.one_key._has_handover_for_base_commit", lambda r, t, b: True)
        sh2 = parse_shared_report(repo2 / SHARED_REPORT_REL)
        sh2["CURRENT_STATUS"] = "TASK_PUSHED"
        sh2["NEXT_TASK_ID"] = "TASK-TRIAL-005"
        write_shared_report(repo2 / SHARED_REPORT_REL, sh2)
        _git(repo2, "add", SHARED_REPORT_REL)
        _git(repo2, "commit", "-m", "requeue duplicate task commit")
        _git(repo2, "push", "origin", COLLABORATION_BRANCH)
        res_reexec = wf2.run_so2_turn(lambda tid, s: {"summary": "must not duplicate"})
        assert res_reexec["ok"] is True
        assert res_reexec["action"] == "already_executed_commit"
