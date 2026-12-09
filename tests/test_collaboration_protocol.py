"""Comprehensive tests for TASK-000A Collaboration Protocol Hardening (using temp repos & local bare remotes)."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

from AI_COLLABORATION.scripts.deliver_task import (
    MAX_ZIP_FILES,
    REQUIRED_RESPONSE_FIELDS,
    extract_formal_task_id,
    find_repo_root,
    scan_repo,
    task_id_to_branch,
    validate_task_id,
    verify_task_handover,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
GUARD_SCRIPT = REPO_ROOT / ".agents" / "hooks" / "task_completion_guard.py"


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=check,
    )


def _init_repo_with_bare_remote(
    tmp_path: Path,
    task_id: str = "TASK-BRIDGE-001",
) -> tuple[Path, Path, str]:
    bare = tmp_path / "authorized-bare.git"
    bare.mkdir()
    _git(bare, "init", "--bare", "-b", "main")

    repo = tmp_path / "work"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Test S2")
    _git(repo, "config", "user.email", "test@local")
    _git(repo, "remote", "add", "origin", str(bare))

    (repo / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
    (repo / "AI_COLLABORATION" / "scripts").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "responses").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "test_results").mkdir(parents=True)
    deliver_src = (REPO_ROOT / "AI_COLLABORATION" / "scripts" / "deliver_task.py").read_text(encoding="utf-8")
    (repo / "AI_COLLABORATION" / "scripts" / "deliver_task.py").write_text(deliver_src, encoding="utf-8")

    _git(repo, "add", "AGENTS.md", "AI_COLLABORATION/scripts/deliver_task.py")
    _git(repo, "commit", "-m", "base commit")
    _git(repo, "push", "-u", "origin", "main")
    base_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

    branch = task_id_to_branch(task_id)
    _git(repo, "checkout", "-b", branch)
    return repo, bare, base_sha


def _make_response_md(
    task_id: str,
    status: str,
    base_sha: str,
    impl_sha: str,
    omit_field: str | None = None,
    empty_field: str | None = None,
) -> str:
    lines = [f"# {task_id} RESPONSE\n"]
    for field in REQUIRED_RESPONSE_FIELDS:
        if field == omit_field:
            continue
        if field == empty_field:
            lines.append(f"- **{field}:** ")
            continue
        if field == "TASK_ID":
            val = task_id
        elif field == "TASK_STATUS":
            val = status
        elif field == "BASE_COMMIT":
            val = base_sha
        elif field == "IMPLEMENTATION_COMMIT":
            val = impl_sha
        else:
            val = f"Verified detail for {field}"
        lines.append(f"- **{field}:** `{val}`")
    return "\n".join(lines) + "\n"


def _run_guard(payload: dict, repo: Path, allowed_remotes: list[str] | None = None) -> dict:
    env = dict(os.environ)
    env["FFILI_REPO_ROOT"] = str(repo)
    env["FFILI_TEST_MODE"] = "1"
    if allowed_remotes is not None:
        env["FFILI_ALLOWED_REMOTES"] = ",".join(allowed_remotes)
    proc = subprocess.run(
        [sys.executable, str(GUARD_SCRIPT)],
        input=json.dumps(payload),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def test_real_repo_scan_clean_hooks_and_no_personal_paths_in_governance() -> None:
    root = find_repo_root(REPO_ROOT)
    assert root == REPO_ROOT
    agents_bytes = (REPO_ROOT / "AGENTS.md").stat().st_size
    assert agents_bytes < 24000

    res = scan_repo(REPO_ROOT, scan_history=True)
    assert res["ok"] is True, f"Unexpected findings: {res}"
    assert res["status"] == "PASS"
    assert res["scanned_zip_members"] > 0  # affili-studio-v2.2.zip was actually opened & scanned
    assert res["scanned_history_blobs"] > 0
    assert res["forbidden_files"] == []
    assert res["secret_hits"] == []
    assert res["history_findings"] == []
    assert res["unverified_files"] == []

    hooks_cfg = json.loads((REPO_ROOT / ".agents" / "hooks.json").read_text(encoding="utf-8"))
    assert hooks_cfg["task-completion-guard"]["enabled"] is True
    assert hooks_cfg["task-completion-guard"]["Stop"][0]["command"] == "python3 ./hooks/task_completion_guard.py"

    for doc_rel in (
        "AGENTS.md",
        "AI_COLLABORATION/README.md",
        "AI_COLLABORATION/PROJECT_RULES.md",
        "AI_COLLABORATION/ROADMAP.md",
        "AI_COLLABORATION/BUG_TRACKER.md",
        "AI_COLLABORATION/tasks/TASK-000A.md",
        "AI_COLLABORATION/reviews/TASK-000_REVIEW.md",
    ):
        txt = (REPO_ROOT / doc_rel).read_text(encoding="utf-8")
        assert "/Users/" not in txt, f"Personal home path leaked into {doc_rel}"


def test_task_id_parser_valid_invalid_and_casual_mentions() -> None:
    for ok_id in ("TASK-000", "TASK-000A", "TASK-002", "TASK-BRIDGE-001"):
        assert validate_task_id(ok_id) == ok_id
        assert task_id_to_branch(ok_id) == f"antigravity/{ok_id.lower()}"

    for bad_id in (
        "TASK-../etc/passwd",
        "TASK-001/sub",
        "TASK-001\\sub",
        "TASK-001;rm -rf",
        "TASK-001$HOME",
        "TASK-",
        "NOTASK-001",
        "",
    ):
        assert validate_task_id(bad_id) is None

    # Casual chat mentioning Task ID must NOT activate formal task workflow
    assert extract_formal_task_id("Hôm qua tôi xem TASK-002 và TASK-BRIDGE-001 rất hay") is None
    assert extract_formal_task_id("# Kiểm tra giúp tôi TASK-002 nhé") is None
    assert extract_formal_task_id("# TASK-../etc/passwd\nISSUED BY: BOSS") is None

    # Formal approved task prompt MUST extract exact Task ID
    assert (
        extract_formal_task_id("# TASK-BRIDGE-001 — AI BRIDGE\nISSUED BY: SỐ 1\nPROJECT OWNER: BOSS\nEND OF TASK-BRIDGE-001.")
        == "TASK-BRIDGE-001"
    )


def test_secret_scanner_zip_index_history_and_archive_bomb(tmp_path: Path) -> None:
    repo, _, _ = _init_repo_with_bare_remote(tmp_path, "TASK-002")

    # Dynamically construct fake secret token so literal never exists in test file
    fake_tok = "ghp_" + ("Ab12Cd34Ef56" * 3)

    # 1. Secret staged in Git index but deleted from working tree
    staged_file = repo / "staged_only.py"
    staged_file.write_text(f'API = "{fake_tok}"\n', encoding="utf-8")
    _git(repo, "add", "staged_only.py")
    staged_file.unlink()
    res_idx = scan_repo(repo, scan_history=False)
    assert res_idx["ok"] is False
    assert res_idx["status"] == "FAILED"
    assert any(h["surface"] == "git_index" and h["file"] == "staged_only.py" for h in res_idx["secret_hits"])
    assert fake_tok[:8] not in json.dumps(res_idx)  # Zero secret value leakage!
    _git(repo, "reset", "HEAD", "staged_only.py")

    # 2. Secret hidden inside a ZIP archive (and clean ZIP passes)
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w") as zf:
        zf.writestr("inner/secret.txt", f"token={fake_tok}\n")
    zip_path = repo / "bundle.zip"
    zip_path.write_bytes(zip_buf.getvalue())
    _git(repo, "add", "bundle.zip")
    res_zip = scan_repo(repo, scan_history=False)
    assert res_zip["ok"] is False
    assert res_zip["status"] == "FAILED"
    assert any("bundle.zip!/inner/secret.txt" in h["file"] for h in res_zip["secret_hits"])
    assert fake_tok[:8] not in json.dumps(res_zip)
    _git(repo, "reset", "HEAD", "bundle.zip")
    zip_path.unlink()

    # 3. ZIP archive bomb (excessive file count > MAX_ZIP_FILES) -> UNVERIFIED (not PASS)
    bomb_buf = io.BytesIO()
    with zipfile.ZipFile(bomb_buf, "w") as zf:
        for i in range(MAX_ZIP_FILES + 5):
            zf.writestr(f"f_{i}.txt", "x")
    bomb_zip = repo / "bomb.zip"
    bomb_zip.write_bytes(bomb_buf.getvalue())
    _git(repo, "add", "bomb.zip")
    res_bomb = scan_repo(repo, scan_history=False)
    assert res_bomb["ok"] is False
    assert res_bomb["status"] == "UNVERIFIED"
    assert res_bomb["unverified_files"]
    _git(repo, "reset", "HEAD", "bomb.zip")
    bomb_zip.unlink()

    # 4. Corrupted ZIP / unreadable scan -> UNVERIFIED
    corrupt_zip = repo / "corrupt.zip"
    corrupt_zip.write_bytes(b"NOT_A_REAL_ZIP_ARCHIVE")
    _git(repo, "add", "corrupt.zip")
    res_corrupt = scan_repo(repo, scan_history=False)
    assert res_corrupt["ok"] is False
    assert res_corrupt["status"] == "UNVERIFIED"
    assert any("corrupt.zip" in u["file"] for u in res_corrupt["unverified_files"])
    _git(repo, "reset", "HEAD", "corrupt.zip")
    corrupt_zip.unlink()

    # 5. Historical secret committed and later deleted in HEAD -> caught in history_findings
    hist_file = repo / "old_leak.txt"
    hist_file.write_text(f"KEY={fake_tok}\n", encoding="utf-8")
    _git(repo, "add", "old_leak.txt")
    _git(repo, "commit", "-m", "accidental commit")
    _git(repo, "rm", "old_leak.txt")
    _git(repo, "commit", "-m", "remove leak in working tree")
    res_hist = scan_repo(repo, scan_history=True)
    assert res_hist["ok"] is False
    assert res_hist["status"] == "FAILED"
    assert any(h["surface"] == "git_history" and h["file"] == "old_leak.txt" for h in res_hist["history_findings"])
    assert fake_tok[:8] not in json.dumps(res_hist)


def test_strict_handover_validation_failure_modes_and_bare_remote_pass(tmp_path: Path) -> None:
    task_id = "TASK-BRIDGE-001"
    repo, bare, base_sha = _init_repo_with_bare_remote(tmp_path, task_id)
    allowed = [str(bare)]

    # Implementation commit on antigravity/task-bridge-001
    impl_file = repo / "AI_COLLABORATION" / "bridge_note.txt"
    impl_file.write_text("bridge ready\n", encoding="utf-8")
    _git(repo, "add", "AI_COLLABORATION/bridge_note.txt")
    _git(repo, "commit", "-m", "impl bridge")
    impl_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

    # Missing reports
    res_missing = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_missing["ok"] is False
    assert any("Missing response report" in e for e in res_missing["errors"])
    assert any("Missing or empty test results" in e for e in res_missing["errors"])

    # Empty response + missing test file
    resp_path = repo / "AI_COLLABORATION" / "responses" / f"{task_id}_RESPONSE.md"
    test_path = repo / "AI_COLLABORATION" / "test_results" / f"{task_id}_TEST.md"
    status_path = repo / "AI_COLLABORATION" / "CURRENT_STATUS.json"
    resp_path.write_text("", encoding="utf-8")
    test_path.write_text("4 passed\n", encoding="utf-8")
    res_empty = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_empty["ok"] is False
    assert any("empty" in e.lower() for e in res_empty["errors"])

    # Empty required field + wrong status (PENDING / APPROVED / BLOCKED)
    resp_path.write_text(_make_response_md(task_id, "PENDING", base_sha, impl_sha, empty_field="RISKS"), encoding="utf-8")
    res_pending = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_pending["ok"] is False
    assert any("RISKS" in e for e in res_pending["errors"])
    assert any("PENDING" in e for e in res_pending["errors"])

    resp_path.write_text(_make_response_md(task_id, "APPROVED", base_sha, impl_sha), encoding="utf-8")
    res_app = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_app["ok"] is False
    assert any("self-approve" in e for e in res_app["errors"])

    resp_path.write_text(_make_response_md(task_id, "BLOCKED", base_sha, impl_sha), encoding="utf-8")
    res_blk = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_blk["ok"] is False
    assert res_blk["handover_state"] == "BLOCKED"

    # Non-existent commit SHA + CURRENT_STATUS mismatch
    resp_path.write_text(_make_response_md(task_id, "READY_FOR_REVIEW", "deadbeef1234", impl_sha), encoding="utf-8")
    status_path.write_text(json.dumps({"active_task": "TASK-000", "status": "PENDING"}), encoding="utf-8")
    res_bad_sha = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_bad_sha["ok"] is False
    assert any("BASE_COMMIT" in e for e in res_bad_sha["errors"])
    assert any("CURRENT_STATUS.json" in e for e in res_bad_sha["errors"])

    # Write valid report & matching CURRENT_STATUS.json, commit on task branch
    resp_path.write_text(_make_response_md(task_id, "READY_FOR_REVIEW", base_sha, impl_sha), encoding="utf-8")
    status_path.write_text(
        json.dumps(
            {
                "active_task": task_id,
                "status": "READY_FOR_REVIEW",
                "branch": task_id_to_branch(task_id),
                "base_commit": base_sha,
                "implementation_commit": impl_sha,
            }
        ),
        encoding="utf-8",
    )
    _git(repo, "add", str(resp_path), str(test_path), str(status_path))
    _git(repo, "commit", "-m", "handover docs")

    # Wrong remote origin rejected
    res_wrong_remote = verify_task_handover(
        repo,
        task_id,
        allow_unpushed=True,
        allowed_remotes=["https://github.com/other/repo"],
    )
    assert res_wrong_remote["ok"] is False
    assert any("authorized" in e for e in res_wrong_remote["errors"])

    # Unpushed branch fails remote check
    res_unpushed = verify_task_handover(repo, task_id, allow_unpushed=False, allowed_remotes=allowed)
    assert res_unpushed["ok"] is False
    assert any("not been pushed" in e for e in res_unpushed["errors"])

    # Push branch to bare remote -> full PASS!
    _git(repo, "push", "-u", "origin", task_id_to_branch(task_id))
    res_pass = verify_task_handover(repo, task_id, allow_unpushed=False, allowed_remotes=allowed)
    assert res_pass["ok"] is True, res_pass
    assert res_pass["handover_state"] == "READY_FOR_REVIEW"
    assert res_pass["local_head"] == res_pass["remote_head"]

    # Local HEAD ahead of remote HEAD -> fails mismatch; failed push does not falsely pass
    (repo / "AI_COLLABORATION" / "extra.txt").write_text("ahead\n", encoding="utf-8")
    _git(repo, "add", "AI_COLLABORATION/extra.txt")
    _git(repo, "commit", "-m", "local ahead commit")
    failed_push = _git(repo, "push", str(tmp_path / "nonexistent-remote.git"), task_id_to_branch(task_id), check=False)
    assert failed_push.returncode != 0
    res_mismatch = verify_task_handover(repo, task_id, allow_unpushed=False, allowed_remotes=allowed)
    assert res_mismatch["ok"] is False
    assert any("does not match local HEAD" in e for e in res_mismatch["errors"])

    # Wrong branch (checked out on main) -> fails branch guard
    _git(repo, "checkout", "main")
    res_main = verify_task_handover(repo, task_id, allow_unpushed=True, allowed_remotes=allowed)
    assert res_main["ok"] is False
    assert any("Active branch is 'main'" in e for e in res_main["errors"])


def test_stop_hook_casual_exempt_retries_and_blocked_persistence(tmp_path: Path) -> None:
    repo, bare, _ = _init_repo_with_bare_remote(tmp_path, "TASK-002")

    # 1. Casual chat containing a TASK ID must never be blocked
    casual = _run_guard(
        {
            "conversationId": "conv-casual",
            "lastUserInput": "Cho tôi hỏi chút về TASK-002 hôm trước nhé",
            "terminationReason": "NO_TOOL_CALL",
        },
        repo,
        allowed_remotes=[str(bare)],
    )
    assert casual["decision"] == "allow"
    assert not (repo / "data" / ".stop_guard_blocked.json").exists()

    # 2. Non-NO_TOOL_CALL termination must allow immediately
    canceled = _run_guard(
        {
            "conversationId": "conv-cancel",
            "lastUserInput": "# TASK-002\nISSUED BY: SỐ 1\nPROJECT OWNER: BOSS",
            "terminationReason": "USER_CANCELED",
        },
        repo,
        allowed_remotes=[str(bare)],
    )
    assert canceled["decision"] == "allow"

    # 3. Formal TASK-002 missing deliverables -> retry 1 & 2 return continue; retry 3 records BLOCKED
    formal_payload = {
        "conversationId": "conv-task002",
        "lastUserInput": "# TASK-002 — TEST GUARD\nISSUED BY: SỐ 1\nASSIGNED TO: SỐ 2\nPROJECT OWNER: BOSS",
        "terminationReason": "NO_TOOL_CALL",
        "executionNum": 1,
    }
    r1 = _run_guard(formal_payload, repo, allowed_remotes=[str(bare)])
    assert r1["decision"] == "continue"
    assert "attempt 1/2" in r1["reason"]

    r2 = _run_guard(formal_payload, repo, allowed_remotes=[str(bare)])
    assert r2["decision"] == "continue"
    assert "attempt 2/2" in r2["reason"]

    r3 = _run_guard(formal_payload, repo, allowed_remotes=[str(bare)])
    assert r3["decision"] == "allow"
    assert r3.get("status") == "BLOCKED"
    assert "BLOCKED" in r3["reason"]

    blocked_file = repo / "data" / ".stop_guard_blocked.json"
    assert blocked_file.is_file()
    blocked_data = json.loads(blocked_file.read_text(encoding="utf-8"))
    rec = blocked_data["conv-task002:TASK-002"]
    assert rec["status"] == "BLOCKED"
    assert rec["attempts"] == 2
    assert len(rec["errors"]) >= 1
