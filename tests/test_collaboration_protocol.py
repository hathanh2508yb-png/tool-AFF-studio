"""Tests for TASK-000 AI Collaboration Protocol, Secret Scanner, and Antigravity Stop Hook."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from AI_COLLABORATION.scripts.deliver_task import (
    REQUIRED_RESPONSE_FIELDS,
    find_repo_root,
    scan_repo,
    verify_task_handover,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
GUARD_SCRIPT = REPO_ROOT / ".agents" / "hooks" / "task_completion_guard.py"


def _init_temp_git_repo(tmp_path: Path, branch: str = "antigravity/task-999") -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, stdout=subprocess.PIPE)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@local"], cwd=repo, check=True)
    (repo / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
    (repo / "AI_COLLABORATION" / "scripts").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "responses").mkdir(parents=True)
    (repo / "AI_COLLABORATION" / "test_results").mkdir(parents=True)
    deliver_src = (REPO_ROOT / "AI_COLLABORATION" / "scripts" / "deliver_task.py").read_text(encoding="utf-8")
    (repo / "AI_COLLABORATION" / "scripts" / "deliver_task.py").write_text(deliver_src, encoding="utf-8")
    subprocess.run(["git", "add", "AGENTS.md", "AI_COLLABORATION/scripts/deliver_task.py"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, stdout=subprocess.PIPE)
    if branch != "main":
        subprocess.run(["git", "checkout", "-b", branch], cwd=repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return repo


def _run_guard(payload: dict, repo: Path) -> dict:
    env = dict(os.environ)
    env["FFILI_REPO_ROOT"] = str(repo)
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


def test_real_repo_scan_clean_and_hooks_json_valid() -> None:
    root = find_repo_root(REPO_ROOT)
    assert root == REPO_ROOT
    res = scan_repo(REPO_ROOT)
    assert res["ok"] is True, f"Unexpected security findings: {res}"
    assert res["forbidden_files"] == []
    assert res["secret_hits"] == []

    hooks_cfg = json.loads((REPO_ROOT / ".agents" / "hooks.json").read_text(encoding="utf-8"))
    assert hooks_cfg["task-completion-guard"]["enabled"] is True
    assert hooks_cfg["task-completion-guard"]["Stop"][0]["command"] == "python3 ./hooks/task_completion_guard.py"


def test_secret_scanner_flags_synthetic_leaks(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    # Build synthetic secret pattern dynamically so this test file never holds a real literal
    fake_tok = "ghp_" + ("Ab12Cd34Ef56" * 3)
    leak_file = repo / "leak.py"
    leak_file.write_text(f'TOKEN = "{fake_tok}"\n', encoding="utf-8")
    env_file = repo / ".env"
    env_file.write_text("SECRET=123\n", encoding="utf-8")
    subprocess.run(["git", "add", "leak.py", ".env"], cwd=repo, check=True)

    res = scan_repo(repo)
    assert res["ok"] is False
    assert any(h["file"] == "leak.py" for h in res["secret_hits"])
    assert any(f["file"] == ".env" for f in res["forbidden_files"])


def test_stop_hook_exempts_casual_chat_and_bounds_task_retries(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path, branch="antigravity/task-999")

    # 1. Normal chat without TASK-XXX must pass immediately
    casual = _run_guard(
        {
            "conversationId": "conv-casual",
            "lastUserInput": "Hãy giải thích cách dùng tool giúp tôi",
            "terminationReason": "NO_TOOL_CALL",
        },
        repo,
    )
    assert casual["decision"] == "allow"

    # 2. Non-normal termination (USER_CANCELED) must never block
    canceled = _run_guard(
        {
            "conversationId": "conv-cancel",
            "lastUserInput": "# TASK-999",
            "terminationReason": "USER_CANCELED",
        },
        repo,
    )
    assert canceled["decision"] == "allow"

    # 3. Formal TASK-999 missing reports -> blocks up to MAX_RETRIES (2), then allows on 3rd try
    task_payload = {
        "conversationId": "conv-task999",
        "lastUserInput": "# TASK-999 — TEST",
        "terminationReason": "NO_TOOL_CALL",
        "executionNum": 1,
    }
    r1 = _run_guard(task_payload, repo)
    assert r1["decision"] == "continue"
    assert "TASK-999" in r1["reason"]

    r2 = _run_guard(task_payload, repo)
    assert r2["decision"] == "continue"
    assert "attempt 2/2" in r2["reason"]

    r3 = _run_guard(task_payload, repo)
    assert r3["decision"] == "allow"
    assert "Max continuation limit" in r3["reason"]


def test_verify_handover_forbids_self_approved_and_passes_complete(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path, branch="antigravity/task-777")
    (repo / "AI_COLLABORATION" / "test_results" / "TASK-777_TEST.md").write_text("5 passed\n", encoding="utf-8")

    bad_fields = "\n".join(
        f"- {k}: APPROVED" if k == "TASK_STATUS" else f"- {k}: ok"
        for k in REQUIRED_RESPONSE_FIELDS
    )
    resp_file = repo / "AI_COLLABORATION" / "responses" / "TASK-777_RESPONSE.md"
    resp_file.write_text(bad_fields + "\n", encoding="utf-8")
    subprocess.run(["git", "add", "AI_COLLABORATION/"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-m", "bad status"], cwd=repo, check=True, stdout=subprocess.PIPE)

    bad_res = verify_task_handover(repo, "TASK-777", allow_unpushed=True)
    assert bad_res["ok"] is False
    assert any("APPROVED" in err for err in bad_res["errors"])

    good_fields = "\n".join(
        f"- **TASK_STATUS:** `{ 'READY_FOR_REVIEW' }`" if k == "TASK_STATUS" else f"- **{k}:** ok"
        for k in REQUIRED_RESPONSE_FIELDS
    )
    resp_file.write_text(good_fields + "\n", encoding="utf-8")
    subprocess.run(["git", "add", "AI_COLLABORATION/responses/TASK-777_RESPONSE.md"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-m", "ready for review"], cwd=repo, check=True, stdout=subprocess.PIPE)

    good_res = verify_task_handover(repo, "TASK-777", allow_unpushed=True)
    assert good_res["ok"] is True, good_res
