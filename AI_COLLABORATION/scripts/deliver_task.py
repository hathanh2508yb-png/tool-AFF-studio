#!/usr/bin/env python3
"""Local-first, zero-cost Git & Security Handover Verifier for FFILI STUDIO."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REQUIRED_RESPONSE_FIELDS: tuple[str, ...] = (
    "TASK_ID",
    "TASK_TITLE",
    "EXECUTOR",
    "START_TIME",
    "END_TIME",
    "BASE_COMMIT",
    "IMPLEMENTATION_COMMIT",
    "TASK_STATUS",
    "ROOT_CAUSE_ANALYSIS",
    "IMPLEMENTATION_SUMMARY",
    "FILES_MODIFIED",
    "FUNCTIONS_MODIFIED",
    "BEFORE_AND_AFTER",
    "TEST_COMMANDS",
    "TEST_RESULTS",
    "REMAINING_BUGS",
    "KNOWN_LIMITATIONS",
    "COST_IMPACT",
    "PERFORMANCE_IMPACT",
    "RISKS",
    "QUESTIONS_FOR_BROWSE",
    "RECOMMENDATIONS",
    "NEXT_ACTION",
)

VALID_STATUSES: tuple[str, ...] = (
    "PENDING",
    "IN_PROGRESS",
    "READY_FOR_REVIEW",
    "BLOCKED",
    "CHANGES_REQUESTED",
    "APPROVED",
)

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Google API key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("GitHub token", re.compile(r"gh[pousr]_[0-9A-Za-z]{20,}")),
    ("OpenAI/sk key", re.compile(r"sk-[0-9A-Za-z]{20,}")),
    ("Bearer token literal", re.compile(r"Bearer\s+[A-Za-z0-9\-_\.]{20,}")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("Cookie session", re.compile(r"(?i)(sessionid|__Secure-|SIDCC|HSID|SAPISID)=")),
    (
        "Hardcoded secret literal",
        re.compile(r"""(?i)(api_key|access_token|refresh_token|secret)\s*[:=]\s*["'][A-Za-z0-9_\-]{16,}["']"""),
    ),
)

FORBIDDEN_PATH_TOKENS: tuple[str, ...] = (
    ".env",
    ".venv/",
    "node_modules/",
    "browser_profile/",
    ".db-wal",
    ".db-shm",
    ".pem",
    ".key",
    ".mp4",
    "data/",
)


def _git(repo: Path, args: list[str], timeout: int = 15) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout,
        check=False,
    )


def find_repo_root(start: Path | None = None) -> Path:
    cur = (start or Path.cwd()).resolve()
    for p in (cur, *cur.parents):
        if (p / ".git").exists():
            return p
    return Path(__file__).resolve().parents[2]


def _is_forbidden_path(rel_path: str) -> str | None:
    low = rel_path.lower()
    for tok in FORBIDDEN_PATH_TOKENS:
        if tok == ".env" and (low == ".env" or low.startswith(".env.") or "/.env" in low):
            return f"forbidden env file ({tok})"
        if tok != ".env" and tok in low:
            return f"forbidden path token ({tok})"
    if low.endswith(".db"):
        return "forbidden database file (.db)"
    if ("cookie" in low or "session" in low) and low.endswith(".json"):
        return "forbidden cookie/session json"
    if low.startswith(".github/workflows/"):
        return "unexpected GitHub Actions workflow (cost control)"
    return None


def scan_repo(repo: Path) -> dict[str, Any]:
    """Scan tracked and staged files in repo for secrets, forbidden files, or paid CI triggers."""
    tracked_out = _git(repo, ["ls-files"]).stdout.splitlines()
    staged_out = _git(repo, ["diff", "--cached", "--name-only"]).stdout.splitlines()
    candidate_files = sorted({f.strip() for f in (*tracked_out, *staged_out) if f.strip()})

    forbidden_files: list[dict[str, str]] = []
    secret_hits: list[dict[str, str]] = []
    scanned_count = 0

    for rel in candidate_files:
        reason = _is_forbidden_path(rel)
        if reason:
            forbidden_files.append({"file": rel, "reason": reason})
        full = repo / rel
        if not full.is_file() or rel.endswith(".zip"):
            continue
        scanned_count += 1
        try:
            text = full.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pat_name, regex in SECRET_PATTERNS:
            for match in regex.finditer(text):
                secret_hits.append(
                    {
                        "file": rel,
                        "pattern": pat_name,
                        "preview": match.group(0)[:12] + "...",
                    }
                )

    ok = len(forbidden_files) == 0 and len(secret_hits) == 0
    return {
        "ok": ok,
        "scanned_files": scanned_count,
        "forbidden_files": forbidden_files,
        "secret_hits": secret_hits,
    }


def _extract_task_status(response_text: str) -> str:
    m = re.search(r"TASK_STATUS[^:\n]*:[\s*_`]*([A-Z_]+)", response_text)
    if m:
        return m.group(1).strip()
    return ""


def verify_task_handover(repo: Path, task_id: str, allow_unpushed: bool = False) -> dict[str, Any]:
    """Verify all handover deliverables, git state, remote sync, and security checks."""
    errors: list[str] = []
    collab_dir = repo / "AI_COLLABORATION"

    resp_path = collab_dir / "responses" / f"{task_id}_RESPONSE.md"
    test_path = collab_dir / "test_results" / f"{task_id}_TEST.md"
    agents_path = repo / "AGENTS.md"

    if not agents_path.is_file():
        errors.append("Missing AGENTS.md at repo root.")

    if not resp_path.is_file():
        errors.append(f"Missing response report: {resp_path.relative_to(repo)}")
    else:
        resp_text = resp_path.read_text(encoding="utf-8", errors="ignore")
        missing_fields = [f for f in REQUIRED_RESPONSE_FIELDS if f not in resp_text]
        if missing_fields:
            errors.append(f"Response report missing fields: {', '.join(missing_fields)}")
        status_val = _extract_task_status(resp_text)
        if not status_val:
            errors.append("Response report missing explicit TASK_STATUS value.")
        elif status_val not in VALID_STATUSES:
            errors.append(f"Invalid TASK_STATUS '{status_val}'.")
        elif status_val == "APPROVED":
            errors.append("Antigravity MUST NOT set TASK_STATUS to APPROVED.")

    if not test_path.is_file() or test_path.stat().st_size == 0:
        errors.append(f"Missing or empty test results: {test_path.relative_to(repo)}")

    branch = _git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if not branch or branch == "HEAD":
        errors.append("Detached HEAD or invalid Git branch.")
    elif branch == "main":
        errors.append("Active branch is 'main' — formal tasks must live on a dedicated branch (e.g. antigravity/task-xxx).")

    # Check uncommitted changes in tracked files, AGENTS.md, AI_COLLABORATION, or .agents
    st = _git(repo, ["status", "--porcelain", "--", ".", ":(exclude)data/", ":(exclude)assets/*.wav", ":(exclude).pytest_cache/"]).stdout
    dirty = [line.strip() for line in st.splitlines() if line.strip()]
    if dirty:
        errors.append(f"Uncommitted workspace changes in task scope ({len(dirty)} items): {', '.join(dirty[:5])}")

    local_head = _git(repo, ["rev-parse", "HEAD"]).stdout.strip()
    remote_head = ""
    if not allow_unpushed and branch and branch != "HEAD":
        ls_res = _git(repo, ["ls-remote", "origin", f"refs/heads/{branch}"])
        if ls_res.returncode != 0:
            errors.append(f"Failed to query origin/refs/heads/{branch}: {ls_res.stderr.strip()}")
        else:
            line = ls_res.stdout.strip().splitlines()[0] if ls_res.stdout.strip() else ""
            remote_head = line.split()[0] if line else ""
            if not remote_head:
                errors.append(f"Branch '{branch}' has not been pushed to origin yet.")
            elif remote_head != local_head:
                errors.append(f"Remote commit ({remote_head[:8]}) does not match local HEAD ({local_head[:8]}).")

    scan_res = scan_repo(repo)
    if not scan_res["ok"]:
        errors.append(
            f"Security scan failed (forbidden={len(scan_res['forbidden_files'])}, secrets={len(scan_res['secret_hits'])})."
        )

    return {
        "ok": len(errors) == 0,
        "task_id": task_id,
        "branch": branch,
        "local_head": local_head,
        "remote_head": remote_head,
        "scan": scan_res,
        "errors": errors,
    }


def build_status(repo: Path) -> dict[str, Any]:
    origin_url = _git(repo, ["remote", "get-url", "origin"]).stdout.strip()
    branch = _git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    local_head = _git(repo, ["rev-parse", "HEAD"]).stdout.strip()
    symref = _git(repo, ["ls-remote", "--symref", "origin", "HEAD"]).stdout
    default_branch = "main"
    m = re.search(r"ref:\s*refs/heads/(\S+)\s+HEAD", symref)
    if m:
        default_branch = m.group(1)
    remote_head = ""
    if branch and branch != "HEAD":
        ls_out = _git(repo, ["ls-remote", "origin", f"refs/heads/{branch}"]).stdout.strip()
        if ls_out:
            remote_head = ls_out.split()[0]
    return {
        "repository": origin_url,
        "default_branch": default_branch,
        "current_branch": branch,
        "local_head": local_head,
        "remote_head": remote_head,
        "remote_synced": bool(local_head and local_head == remote_head),
        "security_scan": scan_repo(repo),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FFILI STUDIO zero-cost handover verifier")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Scan tracked/staged files for secrets or forbidden paths")
    p_scan.add_argument("--repo", default="", help="Repository root path")

    p_check = sub.add_parser("check", help="Validate full handover checklist for a TASK ID")
    p_check.add_argument("--task", required=True, help="Task ID, e.g. TASK-000")
    p_check.add_argument("--allow-unpushed", action="store_true", help="Skip remote ls-remote check")
    p_check.add_argument("--repo", default="", help="Repository root path")

    p_stat = sub.add_parser("status", help="Show Git & security status")
    p_stat.add_argument("--repo", default="", help="Repository root path")

    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve() if args.repo else find_repo_root()

    if args.cmd == "scan":
        res = scan_repo(repo)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "check":
        res = verify_task_handover(repo, args.task.strip().upper(), allow_unpushed=args.allow_unpushed)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "status":
        res = build_status(repo)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
