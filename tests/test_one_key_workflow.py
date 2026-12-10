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
    test_f.write_text(
        f"# TASK-TRIAL-004 TEST\n- **Task ID:** `TASK-TRIAL-004`\n- **Implementation Commit:** `{impl_f}`\n\n19 passed, 0 failed\n",
        encoding="utf-8",
    )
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


def test_8_regression_real_task_bridge_004a_test_report_with_failed_in_prose_passes(tmp_path: Path) -> None:
    """Real TASK-BRIDGE-004A_TEST.md describes `FAILED` inside a PASSED test note without falsely triggering BLOCKED."""
    _, repo, main_sha = _setup_collaboration_repo(tmp_path)
    (repo / "AI_COLLABORATION" / "note.txt").write_text("impl\n", encoding="utf-8")
    _git(repo, "add", "AI_COLLABORATION/note.txt")
    _git(repo, "commit", "-m", "impl 004A")
    impl_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

    real_test_txt = (REPO_ROOT / "AI_COLLABORATION" / "test_results" / "TASK-BRIDGE-004A_TEST.md").read_text(encoding="utf-8")
    # Rebind commit SHA cleanly to the temp repo's real implementation commit while preserving exact prose containing `FAILED`
    bound_test_txt = real_test_txt.replace("8add1729a6f39c99445f472553e6b81d669c0d77", impl_sha)
    assert "`FAILED`" in bound_test_txt
    assert "23 passed, 1 warning" in bound_test_txt

    test_path = repo / "AI_COLLABORATION" / "test_results" / "TASK-BRIDGE-004A_TEST.md"
    test_path.write_text(bound_test_txt, encoding="utf-8")
    resp_path = repo / "AI_COLLABORATION" / "responses" / "TASK-BRIDGE-004A_RESPONSE.md"
    resp_path.write_text(
        f"# TASK-BRIDGE-004A RESPONSE\n\n"
        f"- **TASK_ID:** `TASK-BRIDGE-004A`\n"
        f"- **END_TIME:** `2026-12-10T12:47:30+07:00`\n"
        f"- **BASE_COMMIT:** `{main_sha}`\n"
        f"- **IMPLEMENTATION_COMMIT:** `{impl_sha}`\n"
        f"- **TASK_STATUS:** `READY_FOR_REVIEW`\n",
        encoding="utf-8",
    )
    sh = parse_shared_report(repo / SHARED_REPORT_REL)
    sh["CURRENT_TASK_ID"] = "TASK-BRIDGE-004A"
    sh["CURRENT_STATUS"] = "READY_FOR_REVIEW"
    sh["NEXT_TASK_ID"] = "NONE"
    write_shared_report(repo / SHARED_REPORT_REL, sh)
    _git(repo, "add", "AI_COLLABORATION/test_results/TASK-BRIDGE-004A_TEST.md", "AI_COLLABORATION/responses/TASK-BRIDGE-004A_RESPONSE.md", SHARED_REPORT_REL)
    _git(repo, "commit", "-m", "handover 004A regression fixture")
    _git(repo, "push", "origin", COLLABORATION_BRANCH)

    res = OneKeyWorkflow(repo).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": impl_sha,
            "review_notes": "REVIEW_STATUS: APPROVED — regression prose containing `FAILED` does not false-block.",
        }
    )
    assert res["ok"] is True
    assert res["action"] == "review_completed"
    assert "TASK-BRIDGE-004A" in parse_shared_report(repo / SHARED_REPORT_REL)["COMPLETED_TASK_IDS"]


def test_9_test_evidence_rejects_bare_pass_zero_tests_real_failures_contradictions_and_extra_evidence(tmp_path: Path) -> None:
    bad_cases = [
        ("bare_pass", "Result: PASS\nPASSED\n", ""),
        ("bare_zero_failed", "Result: 0 failed\n", ""),
        ("zero_passed", "0 passed, 0 failed\n", ""),
        ("collected_zero", "collected 0 items\nno tests ran\n", ""),
        ("real_fail_count", "22 passed, 1 failed\n", ""),
        ("real_error_count", "22 passed, 2 errors\n", ""),
        ("real_failed_line", "22 passed\nFAILED tests/test_x.py::test_a\n", ""),
        ("nonzero_exit_code", "22 passed\nExit Code: 1\n", ""),
        ("incomplete_fraction", "Result: 4/5 PASSED\n", ""),
        ("contradictory_summary", "23 passed, 0 failed\n1 failed\n", ""),
        ("contradictory_extra", "23 passed, 0 failed\n", "FAILED tests/test_x.py (1 failed)"),
        ("extra_cannot_substitute_weak_report", "Result: PASS\n", "23 passed, 0 failed"),
    ]
    for label, report_body, extra_ev in bad_cases:
        _, repo, _, impl_sha = _prepare_ready_handover(tmp_path / label, "TASK-TRIAL-004")
        test_p = repo / "AI_COLLABORATION" / "test_results" / "TASK-TRIAL-004_TEST.md"
        test_p.write_text(
            f"# TASK-TRIAL-004 TEST\n- **Task ID:** `TASK-TRIAL-004`\n- **Implementation Commit:** `{impl_sha}`\n\n{report_body}",
            encoding="utf-8",
        )
        _git(repo, "add", "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST.md")
        _git(repo, "commit", "-m", f"case {label}")
        _git(repo, "push", "origin", COLLABORATION_BRANCH)

        res = OneKeyWorkflow(repo).run_so1_turn(
            lambda ctx, ev=extra_ev: {
                "verdict": "APPROVED",
                "next_task_id": "NONE",
                "reviewed_commit": impl_sha,
                "review_notes": "REVIEW_STATUS: APPROVED",
                "test_evidence": ev,
            }
        )
        assert res["ok"] is False and res["status"] == "BLOCKED", f"Case {label} was not blocked: {res}"
        assert "TASK-TRIAL-004" not in parse_shared_report(repo / SHARED_REPORT_REL)["COMPLETED_TASK_IDS"]

    # Also extra_evidence CANNOT substitute when test report file is completely missing!
    _, repo_missing, _, impl_m = _prepare_ready_handover(tmp_path / "missing_with_extra", "TASK-TRIAL-004")
    _git(repo_missing, "rm", "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST.md")
    _git(repo_missing, "commit", "-m", "drop test file")
    _git(repo_missing, "push", "origin", COLLABORATION_BRANCH)
    res_m = OneKeyWorkflow(repo_missing).run_so1_turn(
        lambda ctx: {
            "verdict": "APPROVED",
            "next_task_id": "NONE",
            "reviewed_commit": impl_m,
            "review_notes": "REVIEW_STATUS: APPROVED",
            "test_evidence": "23 passed, 0 failed",
        }
    )
    assert res_m["ok"] is False and res_m["status"] == "BLOCKED"


def test_10_mandatory_response_task_id_commit_and_revision_matching_and_anti_duplication(tmp_path: Path) -> None:
    # 1. Missing response file -> BLOCKED
    _, repo1, _, impl1 = _prepare_ready_handover(tmp_path / "no_resp", "TASK-TRIAL-004")
    _git(repo1, "rm", "AI_COLLABORATION/responses/TASK-TRIAL-004_RESPONSE.md")
    _git(repo1, "commit", "-m", "drop response")
    _git(repo1, "push", "origin", COLLABORATION_BRANCH)
    r1 = OneKeyWorkflow(repo1).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl1, "review_notes": "APPROVED"}
    )
    assert r1["ok"] is False and r1["status"] == "BLOCKED"

    # 2. Mismatched TASK_ID in response -> BLOCKED
    _, repo2, _, impl2 = _prepare_ready_handover(tmp_path / "bad_resp_tid", "TASK-TRIAL-004")
    resp2 = repo2 / "AI_COLLABORATION" / "responses" / "TASK-TRIAL-004_RESPONSE.md"
    resp2.write_text(resp2.read_text(encoding="utf-8").replace("TASK-TRIAL-004", "TASK-999"), encoding="utf-8")
    _git(repo2, "add", "AI_COLLABORATION/responses/TASK-TRIAL-004_RESPONSE.md")
    _git(repo2, "commit", "-m", "mismatch response task id")
    _git(repo2, "push", "origin", COLLABORATION_BRANCH)
    r2 = OneKeyWorkflow(repo2).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl2, "review_notes": "APPROVED"}
    )
    assert r2["ok"] is False and r2["status"] == "BLOCKED"

    # 3. Missing IMPLEMENTATION_COMMIT in response -> BLOCKED
    _, repo3, _, impl3 = _prepare_ready_handover(tmp_path / "no_impl_commit", "TASK-TRIAL-004")
    resp3 = repo3 / "AI_COLLABORATION" / "responses" / "TASK-TRIAL-004_RESPONSE.md"
    resp3.write_text(
        f"# TASK-TRIAL-004 RESPONSE\n- **TASK_ID:** `TASK-TRIAL-004`\n- **TASK_STATUS:** `READY_FOR_REVIEW`\n",
        encoding="utf-8",
    )
    _git(repo3, "add", "AI_COLLABORATION/responses/TASK-TRIAL-004_RESPONSE.md")
    _git(repo3, "commit", "-m", "drop impl commit in response")
    _git(repo3, "push", "origin", COLLABORATION_BRANCH)
    r3 = OneKeyWorkflow(repo3).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl3, "review_notes": "APPROVED"}
    )
    assert r3["ok"] is False and r3["status"] == "BLOCKED"

    # 4. Mismatched Task ID or Commit in test report -> BLOCKED
    _, repo4, main4, impl4 = _prepare_ready_handover(tmp_path / "bad_test_meta", "TASK-TRIAL-004")
    test4 = repo4 / "AI_COLLABORATION" / "test_results" / "TASK-TRIAL-004_TEST.md"
    test4.write_text(
        f"# TASK-TRIAL-004 TEST\n- **Task ID:** `TASK-TRIAL-004`\n- **Implementation Commit:** `{main4}`\n\n23 passed, 0 failed\n",
        encoding="utf-8",
    )
    _git(repo4, "add", "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST.md")
    _git(repo4, "commit", "-m", "wrong commit in test report")
    _git(repo4, "push", "origin", COLLABORATION_BRANCH)
    r4 = OneKeyWorkflow(repo4).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl4, "review_notes": "APPROVED"}
    )
    assert r4["ok"] is False and r4["status"] == "BLOCKED"

    # 5. Revision 2 response WITHOUT matching _TEST_r2.md -> BLOCKED (cannot reuse stale _TEST.md!), then passes with _TEST_r2.md + anti-duplication check!
    _, repo5, main5, _ = _prepare_ready_handover(tmp_path / "rev_mismatch", "TASK-TRIAL-004")
    (repo5 / "AI_COLLABORATION" / "bridge_trials" / "r2_fix.txt").write_text("fix r2\n", encoding="utf-8")
    _git(repo5, "add", "AI_COLLABORATION/bridge_trials/r2_fix.txt")
    _git(repo5, "commit", "-m", "r2 impl commit")
    impl_r2 = _git(repo5, "rev-parse", "HEAD").stdout.strip()
    resp_r2 = repo5 / "AI_COLLABORATION" / "responses" / "TASK-TRIAL-004_RESPONSE_r2.md"
    resp_r2.write_text(
        f"# TASK-TRIAL-004 r2\n- **TASK_ID:** `TASK-TRIAL-004`\n- **END_TIME:** `2026-12-10T15:00:00+07:00`\n"
        f"- **BASE_COMMIT:** `{main5}`\n- **IMPLEMENTATION_COMMIT:** `{impl_r2}`\n- **TASK_STATUS:** `READY_FOR_REVIEW`\n",
        encoding="utf-8",
    )
    _git(repo5, "add", "AI_COLLABORATION/responses/TASK-TRIAL-004_RESPONSE_r2.md")
    _git(repo5, "commit", "-m", "add r2 response without _TEST_r2")
    _git(repo5, "push", "origin", COLLABORATION_BRANCH)

    r5_missing_r2_test = OneKeyWorkflow(repo5).run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl_r2, "review_notes": "APPROVED"}
    )
    assert r5_missing_r2_test["ok"] is False and r5_missing_r2_test["status"] == "BLOCKED"

    # Provide matching _TEST_r2.md and restore READY_FOR_REVIEW -> succeeds, then re-issuing TASK-TRIAL-004 is BLOCKED!
    test_r2 = repo5 / "AI_COLLABORATION" / "test_results" / "TASK-TRIAL-004_TEST_r2.md"
    test_r2.write_text(
        f"# TASK-TRIAL-004 TEST r2\n- **Task ID:** `TASK-TRIAL-004`\n- **Implementation Commit:** `{impl_r2}`\n\n26 passed, 0 failed\n",
        encoding="utf-8",
    )
    sh5 = parse_shared_report(repo5 / SHARED_REPORT_REL)
    sh5["CURRENT_STATUS"] = "READY_FOR_REVIEW"
    write_shared_report(repo5 / SHARED_REPORT_REL, sh5)
    _git(repo5, "add", "AI_COLLABORATION/test_results/TASK-TRIAL-004_TEST_r2.md", SHARED_REPORT_REL)
    _git(repo5, "commit", "-m", "add matching _TEST_r2")
    _git(repo5, "push", "origin", COLLABORATION_BRANCH)

    wf5 = OneKeyWorkflow(repo5)
    r5_ok = wf5.run_so1_turn(
        lambda ctx: {"verdict": "APPROVED", "next_task_id": "NONE", "reviewed_commit": impl_r2, "review_notes": "APPROVED"}
    )
    assert r5_ok["ok"] is True and r5_ok["action"] == "review_completed"

    # Duplicate re-issue check -> BLOCKED; Command `2` when NONE -> no_pending_task
    r5_dup = wf5.run_so1_turn(lambda ctx: {"verdict": "APPROVED", "next_task_id": "TASK-TRIAL-004"})
    assert r5_dup["ok"] is False and r5_dup["status"] == "BLOCKED" and r5_dup.get("duplicate_task") is True
    sh5_reset = parse_shared_report(repo5 / SHARED_REPORT_REL)
    sh5_reset["CURRENT_STATUS"] = "APPROVED"
    sh5_reset["NEXT_TASK_ID"] = "NONE"
    write_shared_report(repo5 / SHARED_REPORT_REL, sh5_reset)
    _git(repo5, "add", SHARED_REPORT_REL)
    _git(repo5, "commit", "-m", "clear blocked after dup rejection")
    _git(repo5, "push", "origin", COLLABORATION_BRANCH)
    assert wf5.run_so2_turn(lambda tid, s: {"summary": "noop"})["action"] == "no_pending_task"
