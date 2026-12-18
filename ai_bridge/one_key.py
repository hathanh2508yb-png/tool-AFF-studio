"""Headless Shared Report, Rule-of-Three, and 1/2 One-Key Coordination Engine.

Zero UI, zero external paid dependencies, and strictly Git-based (using fixed
`collaboration` branch without touching `main` or using force-push).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

from ai_bridge.github_sync import verify_authorized_commit

CANONICAL_REPO_URL = "https://github.com/hathanh2508yb-png/tool-AFF-studio"
COLLABORATION_BRANCH = "collaboration"
SHARED_REPORT_REL = "AI_COLLABORATION/SHARED_REPORT.md"

SHARED_REPORT_FIELDS: tuple[str, ...] = (
    "PROJECT_NAME",
    "LAST_UPDATED",
    "CURRENT_TASK_ID",
    "CURRENT_STATUS",
    "LAST_REVIEWED_TASK",
    "LAST_REVIEWED_COMMIT",
    "NEXT_TASK_ID",
    "NEXT_TASK_URL",
    "NEXT_ACTION",
    "LATEST_REPORT_1",
    "LATEST_REPORT_2",
    "LATEST_REPORT_3",
    "COMPLETED_TASK_IDS",
    "OPEN_ISSUES",
    "BLOCKERS",
    "COST_STATUS",
)

VALID_SHARED_STATUSES: tuple[str, ...] = (
    "PENDING",
    "TASK_PUSHED",
    "IN_PROGRESS",
    "EXECUTING",
    "READY_FOR_REVIEW",
    "CHANGES_REQUESTED",
    "APPROVED",
    "BLOCKED",
    "IDLE",
    "PROPOSAL",
    "DISCUSSION",
    "AGREED",
    "NEED_BOSS_DECISION",
)

COLLAB_DIALOGUE_STATUSES: tuple[str, ...] = (
    "PROPOSAL",
    "DISCUSSION",
    "AGREED",
    "NEED_BOSS_DECISION",
)

_ROUND_RE = re.compile(r"\bROUND\s*([12])\b", re.IGNORECASE)
_WAIT_PRIORITY_RE = re.compile(
    r"(?:chờ|đợi|cần|mời|gửi|trình)\s+(số\s*[12]|so\s*[12]|boss)",
    re.IGNORECASE,
)
_WAIT_ACTION_RE = re.compile(
    r"(số\s*[12]|so\s*[12]|boss)\s+(?:xem xét|phản hồi|trả lời|quyết định|kiểm tra|đọc)",
    re.IGNORECASE,
)


def _normalize_actor(token: str) -> str:
    low = re.sub(r"\s+", "", (token or "").lower())
    if low in {"số1", "so1"}:
        return "SO1"
    if low in {"số2", "so2"}:
        return "SO2"
    if low == "boss":
        return "BOSS"
    return ""


def _actor_label(actor: str) -> str:
    return {"SO1": "SỐ 1", "SO2": "SỐ 2", "BOSS": "BOSS"}.get(actor, "bên liên quan")


def inspect_collaboration_state(shared: dict[str, str], actor: str) -> dict[str, Any] | None:
    """Inspect two-way collaboration statuses (PROPOSAL/DISCUSSION/AGREED/NEED_BOSS_DECISION) without mutating state."""
    cur_status = (shared.get("CURRENT_STATUS") or "").upper()
    if cur_status not in COLLAB_DIALOGUE_STATUSES:
        return None
    next_action = (shared.get("NEXT_ACTION") or "").strip()
    m_round = _ROUND_RE.search(next_action)
    round_label = f"ROUND {m_round.group(1)}" if m_round else ""
    round_part = f" ({round_label})" if round_label else ""

    if cur_status == "NEED_BOSS_DECISION":
        return {
            "action": "need_boss_decision",
            "current_status": cur_status,
            "waiting_for": "BOSS",
            "needs_response": False,
            "round": round_label,
            "next_action": next_action,
            "message": f"Dừng lại — cần BOSS quyết định (NEED_BOSS_DECISION): {next_action}",
        }

    if cur_status == "AGREED":
        return {
            "action": "agreed_next_step",
            "current_status": cur_status,
            "waiting_for": "",
            "needs_response": False,
            "round": round_label,
            "next_action": next_action,
            "message": f"Hai bên đã thống nhất (AGREED). Bước tiếp theo: {next_action}",
        }

    waiting_for = ""
    m_wait = _WAIT_PRIORITY_RE.search(next_action) or _WAIT_ACTION_RE.search(next_action)
    if m_wait:
        waiting_for = _normalize_actor(m_wait.group(1) or "")
    else:
        has_so1 = bool(re.search(r"\b(?:số\s*1|so\s*1|so1)\b", next_action, re.IGNORECASE))
        has_so2 = bool(re.search(r"\b(?:số\s*2|so\s*2|so2)\b", next_action, re.IGNORECASE))
        if has_so1 and not has_so2:
            waiting_for = "SO1"
        elif has_so2 and not has_so1:
            waiting_for = "SO2"

    needs_response = bool(waiting_for) and waiting_for == actor
    if needs_response:
        action = "review_proposal" if cur_status == "PROPOSAL" else "respond_discussion"
        msg = f"Đang có {cur_status}{round_part} cần {_actor_label(actor)} xem xét và phản hồi: {next_action}"
    else:
        action = "waiting_for_other_side"
        msg = f"Đang ở trạng thái {cur_status}{round_part}, chờ {_actor_label(waiting_for)} phản hồi (giữ nguyên, không ghi đè): {next_action}"

    return {
        "action": action,
        "current_status": cur_status,
        "waiting_for": waiting_for,
        "needs_response": needs_response,
        "round": round_label,
        "next_action": next_action,
        "message": msg,
    }


VALID_REVIEW_VERDICTS: tuple[str, ...] = ("APPROVED", "CHANGES_REQUESTED")

CONCISE_REPORT_SECTIONS: tuple[str, ...] = (
    "Mã nhiệm vụ",
    "Vấn đề đã xử lý",
    "Nguyên nhân",
    "File và hàm đã sửa",
    "Kết quả kiểm thử",
    "Commit",
    "Lỗi còn tồn tại",
    "Chi phí phát sinh",
    "Đề xuất nhiệm vụ tiếp theo",
    "Trạng thái bàn giao",
)

_TASK_ID_STRICT_RE = re.compile(
    r"^TASK-(?:[0-9]{3,4}[A-Z]?|[A-Z][A-Z0-9]{1,15}-[0-9]{3,4}[A-Z]?)$"
)
_REV_SUFFIX_RE = re.compile(r"^(TASK-[A-Z0-9-]+?)(?:[_-][rR](\d+))?$")
_REPORT_FILE_RE = re.compile(r"^(.+?)_RESPONSE(?:_[rR](\d+))?\.md$")
_FIELD_LINE_RE = re.compile(r"^\s*[-*]?\s*\*\*([A-Z0-9_]+):\*\*[ \t]*(.*)$")
_MD_META_RE = re.compile(r"^\s*[-*]?\s*\*\*([A-Z0-9_]+):\*\*[ \t]*(.*)$")


def _now_iso() -> str:
    tz = dt.timezone(dt.timedelta(hours=7))
    return dt.datetime.now(tz).replace(microsecond=0).isoformat()


def _clean_val(raw: str) -> str:
    txt = (raw or "").strip()
    if len(txt) >= 2 and txt.startswith("`") and txt.endswith("`"):
        txt = txt[1:-1].strip()
    return txt


def validate_one_key_task_id(raw: str) -> str | None:
    """Validate Task ID strictly; reject paths, traversal, whitespace, and shell metacharacters."""
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    if any(ch in cleaned for ch in ("/", "\\", "..", " ", "\t", "\n", ";", "|", "&", "$", "`", "'", '"', "\x00")):
        return None
    upper = cleaned.upper()
    if not _TASK_ID_STRICT_RE.fullmatch(upper):
        return None
    return upper


def extract_base_task_id(filename_or_id: str) -> str | None:
    """Normalize a report filename or Task ID so revisions (_r2, _r3) collapse to one base Task ID."""
    cleaned = (filename_or_id or "").strip()
    if not cleaned:
        return None
    name = Path(cleaned).name
    m_file = _REPORT_FILE_RE.match(name)
    if m_file:
        candidate = m_file.group(1)
    else:
        candidate = name
    m_rev = _REV_SUFFIX_RE.match(candidate)
    base = m_rev.group(1) if m_rev else candidate
    return validate_one_key_task_id(base)


def parse_shared_report(path: Path) -> dict[str, str]:
    """Parse AI_COLLABORATION/SHARED_REPORT.md into a normalized 16-key dictionary."""
    if not path.is_file():
        return {}
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    parsed: dict[str, str] = {}
    for line in lines:
        m = _FIELD_LINE_RE.match(line)
        if not m:
            continue
        key, val = m.group(1).strip(), _clean_val(m.group(2))
        if key in SHARED_REPORT_FIELDS:
            parsed[key] = val
    return parsed


def validate_shared_report(data: dict[str, str]) -> list[str]:
    """Validate that SHARED_REPORT.md has all 16 required concise fields and valid entries."""
    errors: list[str] = []
    for key in SHARED_REPORT_FIELDS:
        val = (data.get(key) or "").strip()
        if not val:
            errors.append(f"Missing or empty SHARED_REPORT field: {key}")

    status = (data.get("CURRENT_STATUS") or "").strip().upper()
    if status and status not in VALID_SHARED_STATUSES:
        errors.append(f"Invalid CURRENT_STATUS in SHARED_REPORT: {status}")

    for idx in (1, 2, 3):
        key = f"LATEST_REPORT_{idx}"
        val = (data.get(key) or "").strip()
        if not val or val.upper() == "NONE":
            continue
        parts = [p.strip() for p in val.split("|")]
        if len(parts) < 3 or not validate_one_key_task_id(parts[0]):
            errors.append(f"{key} must follow '<TASK_ID> | <TIMESTAMP> | <COMMIT> | <PATH>'")
    return errors


def write_shared_report(path: Path, data: dict[str, str]) -> None:
    """Atomically write concise AI_COLLABORATION/SHARED_REPORT.md."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = {k: str(data.get(k) or "NONE").strip() or "NONE" for k in SHARED_REPORT_FIELDS}
    lines = [
        "# SHARED REPORT — AFFILI STUDIO (`collaboration`)",
        "",
        "Tài liệu điều phối dùng chung giữa **SỐ 1** và **SỐ 2**. Chỉ lưu thông tin điều phối ngắn gọn.",
        "",
        "## Trạng Thái Hiện Tại",
        "",
    ]
    for key in SHARED_REPORT_FIELDS[:9]:
        lines.append(f"- **{key}:** `{ordered[key]}`")
    lines.extend(["", "## 3 Báo Cáo Gần Nhất (Rule of Three)", ""])
    for key in ("LATEST_REPORT_1", "LATEST_REPORT_2", "LATEST_REPORT_3"):
        lines.append(f"- **{key}:** `{ordered[key]}`")
    lines.extend(["", "## Tổng Hợp", ""])
    for key in ("COMPLETED_TASK_IDS", "OPEN_ISSUES", "BLOCKERS", "COST_STATUS"):
        lines.append(f"- **{key}:** `{ordered[key]}`")
    lines.append("")

    content = "\n".join(lines)
    fd, tmp_name = tempfile.mkstemp(prefix=".shared_report_", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            try:
                os.unlink(tmp_name)
            except OSError:
                pass


def parse_response_metadata(path: Path, repo_root: Path | None = None) -> dict[str, Any]:
    """Extract Task ID, revision number, verified completion timestamp, commit, and status."""
    rel = str(path.relative_to(repo_root)) if repo_root else path.name
    m_file = _REPORT_FILE_RE.match(path.name)
    rev_num = int(m_file.group(2)) if (m_file and m_file.group(2)) else 1
    meta: dict[str, Any] = {
        "task_id": extract_base_task_id(path.name) or "",
        "raw_task_id": "",
        "revision": rev_num,
        "end_time": "",
        "implementation_commit": "",
        "status": "",
        "path": rel,
        "abs_path": str(path),
    }
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return meta

    for line in lines[:40]:
        m = _MD_META_RE.match(line)
        if not m:
            continue
        k, v = m.group(1).strip(), _clean_val(m.group(2))
        if k == "TASK_ID":
            meta["raw_task_id"] = v
            base = extract_base_task_id(v)
            if base:
                meta["task_id"] = base
        elif k == "END_TIME":
            meta["end_time"] = v
        elif k == "IMPLEMENTATION_COMMIT":
            meta["implementation_commit"] = v
        elif k == "TASK_STATUS":
            meta["status"] = v
    return meta


def format_latest_report_entry(meta: dict[str, Any]) -> str:
    """Format a report metadata dictionary into a compact SHARED_REPORT line."""
    tid = meta.get("task_id") or "UNKNOWN"
    ts = meta.get("end_time") or "UNKNOWN_TIME"
    commit = meta.get("implementation_commit") or "PENDING_COMMIT"
    rel = meta.get("path") or ""
    return f"{tid} | {ts} | {commit} | {rel}"


def _parse_iso_ts(raw: str) -> float:
    txt = (raw or "").strip()
    if not txt:
        return 0.0
    try:
        if txt.endswith("Z"):
            txt = txt[:-1] + "+00:00"
        return dt.datetime.fromisoformat(txt).timestamp()
    except ValueError:
        return 0.0


def select_latest_three_reports(repo_root: Path, limit: int = 3) -> list[dict[str, Any]]:
    """Apply Rule of Three: return up to 3 distinct latest task reports, collapsing revisions."""
    resp_dir = repo_root / "AI_COLLABORATION" / "responses"
    if not resp_dir.is_dir():
        return []

    by_task: dict[str, dict[str, Any]] = {}
    for p in sorted(resp_dir.glob("*_RESPONSE*.md")):
        if not p.is_file():
            continue
        meta = parse_response_metadata(p, repo_root=repo_root)
        tid = meta.get("task_id") or ""
        if not tid:
            continue
        ts_val = _parse_iso_ts(str(meta.get("end_time") or ""))
        if ts_val == 0.0:
            try:
                ts_val = p.stat().st_mtime
            except OSError:
                ts_val = 0.0
        meta["_sort_ts"] = ts_val

        existing = by_task.get(tid)
        if existing is None or (meta["_sort_ts"], meta["revision"], p.name) > (
            existing["_sort_ts"],
            existing["revision"],
            Path(existing["abs_path"]).name,
        ):
            by_task[tid] = meta

    distinct_sorted = sorted(
        by_task.values(),
        key=lambda m: (m["_sort_ts"], m["revision"], m["task_id"]),
        reverse=True,
    )
    return distinct_sorted[:limit]


def build_so1_context(
    repo_root: Path,
    extra_older_task_ids: list[str] | None = None,
    older_reason: str = "",
) -> dict[str, Any]:
    """Build SỐ 1 review context containing SHARED_REPORT, PROJECT_RULES, and at most 3 distinct reports."""
    shared_path = repo_root / SHARED_REPORT_REL
    shared = parse_shared_report(shared_path)
    rules_path = repo_root / "AI_COLLABORATION" / "PROJECT_RULES.md"
    rules_text = rules_path.read_text(encoding="utf-8", errors="ignore") if rules_path.is_file() else ""

    latest_three = select_latest_three_reports(repo_root, limit=3)
    included_ids = [m["task_id"] for m in latest_three]

    resp_dir = repo_root / "AI_COLLABORATION" / "responses"
    all_distinct_ids: list[str] = []
    all_by_task: dict[str, dict[str, Any]] = {}
    if resp_dir.is_dir():
        for p in sorted(resp_dir.glob("*_RESPONSE*.md")):
            m = parse_response_metadata(p, repo_root=repo_root)
            tid = m.get("task_id") or ""
            if not tid:
                continue
            ts_val = _parse_iso_ts(str(m.get("end_time") or ""))
            m["_sort_ts"] = ts_val
            prev = all_by_task.get(tid)
            if prev is None or (m["_sort_ts"], m["revision"]) > (prev["_sort_ts"], prev["revision"]):
                all_by_task[tid] = m
        all_distinct_ids = [
            x["task_id"]
            for x in sorted(all_by_task.values(), key=lambda m: (m["_sort_ts"], m["revision"], m["task_id"]), reverse=True)
        ]

    excluded_ids = [tid for tid in all_distinct_ids if tid not in included_ids]

    reports_payload: list[dict[str, Any]] = []
    for meta in latest_three:
        p = Path(meta["abs_path"])
        reports_payload.append(
            {
                "task_id": meta["task_id"],
                "revision": meta["revision"],
                "end_time": meta["end_time"],
                "commit": meta["implementation_commit"],
                "path": meta["path"],
                "content": p.read_text(encoding="utf-8", errors="ignore"),
            }
        )

    older_loaded: list[dict[str, Any]] = []
    if extra_older_task_ids:
        if not (older_reason or "").strip():
            raise ValueError("Reading a 4th+ older report requires an explicit non-empty `older_reason`.")
        for req_id in extra_older_task_ids:
            norm = validate_one_key_task_id(req_id)
            if norm and norm in all_by_task and norm not in included_ids:
                meta = all_by_task[norm]
                older_loaded.append(
                    {
                        "task_id": meta["task_id"],
                        "path": meta["path"],
                        "content": Path(meta["abs_path"]).read_text(encoding="utf-8", errors="ignore"),
                    }
                )

    current_task_id = validate_one_key_task_id(shared.get("NEXT_TASK_ID", "")) or validate_one_key_task_id(
        shared.get("CURRENT_TASK_ID", "")
    )
    current_task_spec = ""
    current_test_results = ""
    if current_task_id:
        t_file = repo_root / "AI_COLLABORATION" / "tasks" / f"{current_task_id}.md"
        if t_file.is_file():
            current_task_spec = t_file.read_text(encoding="utf-8", errors="ignore")
        tr_file = repo_root / "AI_COLLABORATION" / "test_results" / f"{current_task_id}_TEST.md"
        if tr_file.is_file():
            current_test_results = tr_file.read_text(encoding="utf-8", errors="ignore")

    return {
        "shared_report": shared,
        "project_rules": rules_text,
        "included_report_task_ids": included_ids,
        "excluded_older_report_task_ids": excluded_ids,
        "reports": reports_payload,
        "older_reports": older_loaded,
        "older_access_reason": (older_reason or "").strip(),
        "current_task_spec": current_task_spec,
        "current_test_results": current_test_results,
    }


def _git(repo_root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=check,
    )


def _remote_branch_sha(repo_root: Path, remote: str, branch: str) -> str:
    ls_res = _git(repo_root, "ls-remote", remote, f"refs/heads/{branch}", check=False)
    if ls_res.returncode != 0 or not ls_res.stdout.strip():
        return ""
    return ls_res.stdout.strip().splitlines()[0].split()[0].strip()


def sync_branch(repo_root: Path, branch: str = COLLABORATION_BRANCH, remote: str = "origin") -> dict[str, Any]:
    """Fetch remote branch and fast-forward local branch safely; report conflict without force."""
    if branch == "main":
        return {"ok": False, "conflict": False, "reason": "Direct coordination sync on `main` is forbidden."}

    fetch = _git(repo_root, "fetch", remote, branch, check=False)
    if fetch.returncode != 0:
        return {"ok": False, "conflict": False, "reason": f"git fetch failed: {(fetch.stderr or fetch.stdout).strip()}"}

    status = _git(repo_root, "status", "--porcelain", check=False)
    if status.stdout.strip():
        return {"ok": False, "conflict": True, "reason": "Working tree has uncommitted changes before sync."}

    remote_ref = f"{remote}/{branch}"
    has_remote = _git(repo_root, "rev-parse", "--verify", remote_ref, check=False).returncode == 0
    if not has_remote:
        return {"ok": True, "remote_head": "", "local_head": _git(repo_root, "rev-parse", "HEAD").stdout.strip()}

    has_local = _git(repo_root, "rev-parse", "--verify", branch, check=False).returncode == 0
    if not has_local:
        co = _git(repo_root, "checkout", "-b", branch, remote_ref, check=False)
        if co.returncode != 0:
            return {"ok": False, "conflict": True, "reason": co.stderr.strip()}
    else:
        _git(repo_root, "checkout", branch, check=True)
        local_head = _git(repo_root, "rev-parse", "HEAD").stdout.strip()
        remote_head = _git(repo_root, "rev-parse", remote_ref).stdout.strip()
        if local_head != remote_head:
            ff = _git(repo_root, "merge", "--ff-only", remote_ref, check=False)
            if ff.returncode != 0:
                return {
                    "ok": False,
                    "conflict": True,
                    "reason": f"SHARED_REPORT conflict/divergence between local ({local_head[:8]}) and {remote_ref} ({remote_head[:8]}).",
                }

    head_sha = _git(repo_root, "rev-parse", "HEAD").stdout.strip()
    return {"ok": True, "conflict": False, "local_head": head_sha, "remote_head": head_sha}


def push_branch_checked(
    repo_root: Path,
    branch: str = COLLABORATION_BRANCH,
    remote: str = "origin",
    expected_remote_sha: str | None = None,
) -> dict[str, Any]:
    """Push branch without `--force`, verify remote has not diverged, and confirm ls-remote match."""
    if branch == "main":
        return {"ok": False, "conflict": False, "reason": "Never auto-push or auto-merge to main."}

    current_remote = _remote_branch_sha(repo_root, remote, branch)
    if expected_remote_sha is not None and current_remote and current_remote != expected_remote_sha:
        return {
            "ok": False,
            "conflict": True,
            "reason": (
                f"SHARED_REPORT conflict detected: remote {remote}/{branch} moved from "
                f"{expected_remote_sha[:8]} to {current_remote[:8]}."
            ),
        }

    push = _git(repo_root, "push", "-u", remote, branch, check=False)
    if push.returncode != 0:
        err = (push.stderr or push.stdout).strip()
        return {
            "ok": False,
            "conflict": "non-fast-forward" in err or "rejected" in err,
            "reason": f"git push failed: {err}",
        }

    local_head = _git(repo_root, "rev-parse", "HEAD").stdout.strip()
    verified_remote = _remote_branch_sha(repo_root, remote, branch)
    if local_head != verified_remote:
        return {
            "ok": False,
            "conflict": False,
            "reason": f"Remote HEAD mismatch after push: local={local_head} vs remote={verified_remote}",
        }
    return {"ok": True, "conflict": False, "local_head": local_head, "remote_head": verified_remote}


def _next_revision_response_path(repo_root: Path, task_id: str) -> Path:
    resp_dir = repo_root / "AI_COLLABORATION" / "responses"
    base = resp_dir / f"{task_id}_RESPONSE.md"
    if not base.exists():
        return base
    rev = 2
    while True:
        candidate = resp_dir / f"{task_id}_RESPONSE_r{rev}.md"
        if not candidate.exists():
            return candidate
        rev += 1


def _parse_completed_ids(raw: str) -> list[str]:
    txt = (raw or "").strip()
    if not txt or txt.upper() == "NONE":
        return []
    return [p.strip() for p in txt.split(",") if p.strip() and p.strip().upper() != "NONE"]


def _apply_latest_three_to_shared(repo_root: Path, data: dict[str, str]) -> dict[str, str]:
    top3 = select_latest_three_reports(repo_root, limit=3)
    for idx in range(3):
        key = f"LATEST_REPORT_{idx + 1}"
        data[key] = format_latest_report_entry(top3[idx]) if idx < len(top3) else "NONE"
    return data


def _commit_exists_in_repo(repo_root: Path, sha: str) -> str | None:
    cleaned = (sha or "").strip()
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", cleaned):
        return None
    chk = _git(repo_root, "cat-file", "-t", cleaned, check=False)
    if chk.returncode != 0 or chk.stdout.strip() != "commit":
        return None
    full = _git(repo_root, "rev-parse", cleaned, check=False)
    return full.stdout.strip() if full.returncode == 0 else None


def _is_ancestor_commit(repo_root: Path, ancestor: str, descendant: str) -> bool:
    return _git(repo_root, "merge-base", "--is-ancestor", ancestor, descendant, check=False).returncode == 0


def _find_matching_test_result_file(repo_root: Path, task_id: str, expected_revision: int = 1) -> Path | None:
    tr_dir = repo_root / "AI_COLLABORATION" / "test_results"
    if not tr_dir.is_dir():
        return None
    if expected_revision <= 1:
        p = tr_dir / f"{task_id}_TEST.md"
        return p if p.is_file() else None
    p = tr_dir / f"{task_id}_TEST_r{expected_revision}.md"
    return p if p.is_file() else None


def _find_latest_response_file(repo_root: Path, task_id: str) -> dict[str, Any] | None:
    resp_dir = repo_root / "AI_COLLABORATION" / "responses"
    if not resp_dir.is_dir():
        return None
    candidates = sorted(resp_dir.glob(f"{task_id}_RESPONSE*.md"))
    if not candidates:
        return None
    metas = [parse_response_metadata(p, repo_root=repo_root) for p in candidates if p.is_file()]
    if not metas:
        return None
    return max(metas, key=lambda m: (int(m.get("revision") or 1), str(m.get("end_time") or ""), str(m.get("path") or "")))


def _detect_test_failure_or_zero(txt: str) -> str | None:
    """Return a non-empty failure reason if text contains real test failures, errors, or 0-test runs."""
    if re.search(r"\b[1-9]\d*\s+(?:failed|failures?|errors?|errored)\b", txt, re.IGNORECASE):
        return "contains non-zero failed/error count"
    if re.search(r"(?i)\b(?:exit\s*code\s*[:=]|command exited with code)\s*`?[1-9]\d*", txt):
        return "contains non-zero command exit code"
    if re.search(r"\b0\s+passed\b|\bno tests ran\b|\bcollected\s+0\s+items\b", txt, re.IGNORECASE):
        return "reports zero tests passed/collected"
    for num_s, den_s in re.findall(r"\b(\d+)\s*/\s*(\d+)\s+PASSED\b", txt, re.IGNORECASE):
        if int(den_s) == 0 or int(num_s) < int(den_s):
            return f"contains incomplete pass fraction {num_s}/{den_s}"

    for line in txt.splitlines():
        if re.match(r"^\s*={3,}\s*(?:FAILURES|ERRORS)\s*={3,}\s*$", line):
            return "contains pytest FAILURES/ERRORS banner"
        if re.match(r"^\s*(?:FAILED|ERROR)\s+\S+", line):
            return "contains pytest FAILED/ERROR summary line"
        if re.match(r"^\s*tests/\S+::\S+\s+(?:FAILED|ERROR)\b", line):
            return "contains pytest node failure line"
        if re.match(
            r"^\s*[-*]?\s*\*\*(?:Result|Status|Test Result|Kết quả kiểm thử):\*\*[ \t]*`?(?:FAIL|FAILED|TEST_FAILED|ERROR)\b",
            line,
            re.IGNORECASE,
        ):
            return "explicit test status line reports failure"
        if re.match(r"^\s*(?:Result|Status|Test Result)\s*[:=][ \t]*`?(?:FAIL|FAILED|TEST_FAILED|ERROR)\b", line, re.IGNORECASE):
            return "explicit test result line reports failure"
        if re.match(
            r"^\s*[-*]?\s*`?(?:tests/[^\s`]+|test_[A-Za-z0-9_]+)`?\s*[:\-][ \t]*`?(?:FAILED|TEST_FAILED|FAIL|ERROR)\b",
            line,
            re.IGNORECASE,
        ):
            return "test-case outcome line reports failure"
    return None


def _extract_positive_passed_counts(txt: str) -> list[int]:
    """Extract strictly positive passed test counts from real test report text."""
    counts = [int(n) for n in re.findall(r"\b(\d+)\s+passed\b", txt, re.IGNORECASE) if int(n) > 0]
    for num_s, den_s in re.findall(r"\b(\d+)\s*/\s*(\d+)\s+PASSED\b", txt, re.IGNORECASE):
        num, den = int(num_s), int(den_s)
        if den > 0 and num == den:
            counts.append(num)
    return counts


def _validate_test_evidence(
    repo_root: Path,
    task_id: str,
    expected_commit: str,
    expected_revision: int = 1,
    extra_evidence: str = "",
    reviewed_commit: str = "",
) -> tuple[bool, str]:
    test_file = _find_matching_test_result_file(repo_root, task_id, expected_revision=expected_revision)
    if test_file is None:
        return False, f"Missing matching test results file for {task_id} (revision {expected_revision})."
    try:
        txt = test_file.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return False, f"Unreadable test results file for {task_id}."
    if not txt:
        return False, f"Empty test results file for {task_id}."

    # Verify Task ID metadata inside the test report matches reviewed task_id
    stated_tids = [
        _clean_val(m.group(1)).split()[0]
        for line in txt.splitlines()[:30]
        for m in [re.match(r"^\s*[-*]?\s*\*\*Task[_ ]ID:\*\*[ \t]*(.+)$", line, re.IGNORECASE)]
        if m and _clean_val(m.group(1))
    ]
    if not stated_tids:
        return False, f"Test report {test_file.name} is missing explicit Task ID metadata."
    for raw_tid in stated_tids:
        if validate_one_key_task_id(raw_tid) != task_id:
            return False, f"Test report {test_file.name} Task ID mismatch ({raw_tid} != {task_id})."

    # Verify commit metadata inside the test report matches expected/reviewed commit in Git
    commit_lines = [
        line
        for line in txt.splitlines()[:30]
        if re.match(r"^\s*[-*]?\s*\*\*(?:Addendum )?(?:Implementation )?Commit(?:s)?:\*\*", line, re.IGNORECASE)
    ]
    stated_commits = [
        sha
        for line in commit_lines
        for sha in re.findall(r"\b[0-9a-fA-F]{7,40}\b", line)
    ]
    if not stated_commits:
        return False, f"Test report {test_file.name} is missing explicit Implementation Commit metadata."
    allowed_targets = {c for c in (expected_commit, reviewed_commit) if c}
    resolved_stated = [_commit_exists_in_repo(repo_root, sha) for sha in stated_commits]
    if not any(full and full in allowed_targets for full in resolved_stated):
        return False, f"Test report {test_file.name} commit does not match reviewed/implementation commit."

    # Check failures/errors/zero-test runs inside real test report (do NOT let extra_evidence replace it)
    fail_reason = _detect_test_failure_or_zero(txt)
    if fail_reason:
        return False, f"Test report {test_file.name} {fail_reason}."

    if extra_evidence:
        extra_fail = _detect_test_failure_or_zero(extra_evidence)
        if extra_fail:
            return False, f"Contradictory extra_evidence {extra_fail}."

    pos_counts = _extract_positive_passed_counts(txt)
    if not pos_counts:
        return False, (
            f"Test report {test_file.name} lacks positive passed test count (passed > 0); "
            f"bare PASS/0 failed alone is insufficient."
        )

    return True, f"{test_file.name}: verified {max(pos_counts)} passed, 0 failed"


def _has_handover_for_base_commit(repo_root: Path, task_id: str, base_commit: str) -> bool:
    resp_dir = repo_root / "AI_COLLABORATION" / "responses"
    if not resp_dir.is_dir() or not base_commit:
        return False
    base_low = base_commit.strip().lower()
    for p in sorted(resp_dir.glob(f"{task_id}_RESPONSE*.md")):
        if not p.is_file():
            continue
        base_val = ""
        status_val = ""
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines()[:40]:
            m = _MD_META_RE.match(line)
            if not m:
                continue
            k, v = m.group(1).strip(), _clean_val(m.group(2))
            if k == "BASE_COMMIT":
                base_val = v.lower()
            elif k == "TASK_STATUS":
                status_val = v.upper()
        if base_val and (base_val == base_low or (len(base_val) >= 7 and base_low.startswith(base_val))):
            if status_val in {"READY_FOR_REVIEW", "APPROVED"}:
                return True
    return False


def validate_review_decision(
    repo_root: Path,
    shared: dict[str, str],
    decision: Any,
    reviewed_task: str | None,
    completed: list[str],
) -> tuple[bool, str, str, str]:
    """Strictly validate review decision; reject missing/empty/invalid data without defaulting to APPROVED."""
    if not isinstance(decision, dict):
        return False, "", "", "Review decision payload is missing or not a dictionary."

    raw_verdict = str(decision.get("verdict") or "").strip().upper()
    if raw_verdict not in VALID_REVIEW_VERDICTS:
        return False, raw_verdict, "", f"Invalid or empty review verdict: {raw_verdict or 'EMPTY'}."

    review_notes = str(decision.get("review_notes") or "").strip()
    cur_status = (shared.get("CURRENT_STATUS") or "").strip().upper()
    requires_review_proof = bool(reviewed_task) and (cur_status == "READY_FOR_REVIEW" or reviewed_task not in completed)

    if raw_verdict == "CHANGES_REQUESTED":
        target_fix = validate_one_key_task_id(str(decision.get("next_task_id") or "")) or reviewed_task
        if not target_fix:
            return False, raw_verdict, "", "CHANGES_REQUESTED requires a valid target Task ID."
        if not review_notes:
            return False, raw_verdict, "", "CHANGES_REQUESTED requires explicit non-empty review_notes."
        commit_raw = str(decision.get("reviewed_commit") or "").strip()
        commit_full = _commit_exists_in_repo(repo_root, commit_raw) if commit_raw else ""
        return True, raw_verdict, commit_full or "", ""

    # raw_verdict == "APPROVED"
    if not requires_review_proof:
        commit_raw = str(decision.get("reviewed_commit") or "").strip()
        commit_full = _commit_exists_in_repo(repo_root, commit_raw) if commit_raw else ""
        return True, raw_verdict, commit_full or "", ""

    if not review_notes:
        return False, raw_verdict, "", f"Cannot APPROVED {reviewed_task}: missing explicit review conclusion (review_notes)."

    commit_raw = str(decision.get("reviewed_commit") or "").strip()
    reviewed_full = _commit_exists_in_repo(repo_root, commit_raw)
    if not reviewed_full:
        return False, raw_verdict, "", f"Cannot APPROVED {reviewed_task}: missing or invalid reviewed_commit ({commit_raw or 'EMPTY'})."

    resp_meta = _find_latest_response_file(repo_root, reviewed_task or "")
    if resp_meta is None:
        return False, raw_verdict, "", f"Cannot APPROVED {reviewed_task}: missing response report."

    raw_resp_tid = str(resp_meta.get("raw_task_id") or "").strip()
    if not raw_resp_tid or validate_one_key_task_id(raw_resp_tid) != reviewed_task:
        return False, raw_verdict, "", (
            f"Cannot APPROVED {reviewed_task}: invalid or missing TASK_ID in response report ({raw_resp_tid or 'EMPTY'})."
        )

    resp_status = str(resp_meta.get("status") or "").strip().upper()
    if resp_status != "READY_FOR_REVIEW":
        return False, raw_verdict, "", (
            f"Cannot APPROVED {reviewed_task}: response TASK_STATUS is '{resp_status or 'EMPTY'}' (must be READY_FOR_REVIEW)."
        )

    impl_raw = str(resp_meta.get("implementation_commit") or "").strip()
    impl_full = _commit_exists_in_repo(repo_root, impl_raw) if impl_raw else None
    if not impl_full:
        return False, raw_verdict, "", (
            f"Cannot APPROVED {reviewed_task}: missing or invalid response IMPLEMENTATION_COMMIT ({impl_raw or 'EMPTY'})."
        )

    if reviewed_full != impl_full and not _is_ancestor_commit(repo_root, impl_full, reviewed_full):
        return False, raw_verdict, "", (
            f"Cannot APPROVED {reviewed_task}: reviewed_commit ({reviewed_full[:8]}) does not contain "
            f"IMPLEMENTATION_COMMIT ({impl_full[:8]})."
        )

    expected_rev = int(resp_meta.get("revision") or 1)
    test_ok, test_msg = _validate_test_evidence(
        repo_root,
        reviewed_task or "",
        expected_commit=impl_full,
        expected_revision=expected_rev,
        extra_evidence=str(decision.get("test_evidence") or ""),
        reviewed_commit=reviewed_full,
    )
    if not test_ok:
        return False, raw_verdict, "", f"Cannot APPROVED {reviewed_task}: {test_msg}"

    return True, raw_verdict, reviewed_full, ""


def _block_shared_report(repo_root: Path, shared: dict[str, str], reason: str) -> dict[str, Any]:
    """Persist BLOCKED state atomically without approving or issuing new work."""
    shared_path = repo_root / SHARED_REPORT_REL
    shared["LAST_UPDATED"] = _now_iso()
    shared["CURRENT_STATUS"] = "BLOCKED"
    shared["NEXT_TASK_ID"] = "NONE"
    shared["NEXT_TASK_URL"] = "NONE"
    shared["BLOCKERS"] = reason
    shared["NEXT_ACTION"] = f"DỪNG BLOCKED: {reason}"
    shared["COST_STATUS"] = "0 VNĐ"
    _apply_latest_three_to_shared(repo_root, shared)
    write_shared_report(shared_path, shared)
    return {"ok": False, "action": "blocked", "status": "BLOCKED", "reason": reason}


class OneKeyWorkflow:
    """Executes one-key `1` (SỐ 1) and `2` (SỐ 2) cycles over GitHub `collaboration` branch."""

    def __init__(
        self,
        repo_root: Path,
        branch: str = COLLABORATION_BRANCH,
        remote: str = "origin",
        allowed_remotes: list[str] | None = None,
        allowed_authors: list[str] | None = None,
    ) -> None:
        self.repo_root = repo_root.resolve()
        self.branch = branch
        self.remote = remote
        self.allowed_remotes = allowed_remotes
        self.allowed_authors = allowed_authors

    def run_so1_turn(
        self,
        reviewer_fn: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any]:
        """Execute Command `1` (SỐ 1): sync -> Rule of Three -> review -> 1 next task or fix -> push."""
        sync_res = sync_branch(self.repo_root, branch=self.branch, remote=self.remote)
        if not sync_res.get("ok"):
            return {"ok": False, "action": "sync_failed", **sync_res}
        expected_remote_sha = sync_res.get("remote_head", "")

        shared_path = self.repo_root / SHARED_REPORT_REL
        shared = parse_shared_report(shared_path)
        if not shared:
            return {"ok": False, "action": "missing_shared_report", "reason": f"Missing {SHARED_REPORT_REL}"}

        cur_status = (shared.get("CURRENT_STATUS") or "").upper()
        collab = inspect_collaboration_state(shared, "SO1")
        if collab is not None:
            return {"ok": True, **collab}
        cur_next = (shared.get("NEXT_TASK_ID") or "NONE").strip()
        if cur_status in {"PENDING", "TASK_PUSHED", "IN_PROGRESS", "EXECUTING", "CHANGES_REQUESTED"} and cur_next.upper() != "NONE":
            return {
                "ok": True,
                "action": "waiting_for_so2",
                "task_id": cur_next,
                "reason": f"Task {cur_next} is already awaiting SỐ 2; anti-duplication prevents issuing a second task.",
            }

        ctx = build_so1_context(self.repo_root)
        decision = reviewer_fn(ctx)
        completed = _parse_completed_ids(shared.get("COMPLETED_TASK_IDS", ""))
        reviewed_task = validate_one_key_task_id(shared.get("CURRENT_TASK_ID", ""))

        valid_ok, verdict, reviewed_commit, err_reason = validate_review_decision(
            self.repo_root,
            shared,
            decision,
            reviewed_task,
            completed,
        )
        if not valid_ok:
            return _block_shared_report(self.repo_root, shared, err_reason)

        files_to_stage: list[str] = [SHARED_REPORT_REL]

        if reviewed_task and verdict == "APPROVED" and reviewed_task not in completed:
            completed.append(reviewed_task)

        next_task_id = str(decision.get("next_task_id") or "NONE").strip()
        next_task_spec = str(decision.get("next_task_spec") or "").strip()

        if verdict == "CHANGES_REQUESTED":
            target_fix = validate_one_key_task_id(next_task_id) or reviewed_task
            if not target_fix:
                return _block_shared_report(self.repo_root, shared, "No valid Task ID for CHANGES_REQUESTED.")
            rev_path = self.repo_root / "AI_COLLABORATION" / "reviews" / f"{target_fix}_REVIEW.md"
            rev_path.parent.mkdir(parents=True, exist_ok=True)
            rev_path.write_text(str(decision.get("review_notes") or f"CHANGES_REQUESTED for {target_fix}\n"), encoding="utf-8")
            files_to_stage.append(f"AI_COLLABORATION/reviews/{target_fix}_REVIEW.md")
            if next_task_spec:
                t_path = self.repo_root / "AI_COLLABORATION" / "tasks" / f"{target_fix}.md"
                t_path.parent.mkdir(parents=True, exist_ok=True)
                t_path.write_text(next_task_spec, encoding="utf-8")
                files_to_stage.append(f"AI_COLLABORATION/tasks/{target_fix}.md")

            shared["CURRENT_TASK_ID"] = target_fix
            shared["CURRENT_STATUS"] = "CHANGES_REQUESTED"
            shared["LAST_REVIEWED_TASK"] = target_fix
            shared["LAST_REVIEWED_COMMIT"] = reviewed_commit or "NONE"
            shared["NEXT_TASK_ID"] = target_fix
            shared["NEXT_TASK_URL"] = f"{CANONICAL_REPO_URL}/blob/{self.branch}/AI_COLLABORATION/tasks/{target_fix}.md"
            shared["NEXT_ACTION"] = str(decision.get("next_action") or f"Nhập 2 để SỐ 2 sửa {target_fix} theo review.")
        else:
            valid_next: str | None = None
            if next_task_id.upper() != "NONE":
                valid_next = validate_one_key_task_id(next_task_id)
                if not valid_next:
                    return _block_shared_report(self.repo_root, shared, f"Invalid next_task_id: {next_task_id}")
                if valid_next in completed or valid_next == reviewed_task:
                    blocked = _block_shared_report(
                        self.repo_root,
                        shared,
                        f"Duplicate next_task_id rejected: {valid_next} already completed or matches reviewed task.",
                    )
                    blocked["duplicate_task"] = True
                    return blocked

            if reviewed_task and (cur_status == "READY_FOR_REVIEW" or reviewed_task not in _parse_completed_ids(shared.get("COMPLETED_TASK_IDS", ""))):
                rev_path = self.repo_root / "AI_COLLABORATION" / "reviews" / f"{reviewed_task}_REVIEW.md"
                rev_path.parent.mkdir(parents=True, exist_ok=True)
                rev_path.write_text(str(decision.get("review_notes")).strip() + "\n", encoding="utf-8")
                files_to_stage.append(f"AI_COLLABORATION/reviews/{reviewed_task}_REVIEW.md")
                shared["LAST_REVIEWED_TASK"] = reviewed_task
                shared["LAST_REVIEWED_COMMIT"] = reviewed_commit or "NONE"

            if valid_next is not None:
                task_rel = f"AI_COLLABORATION/tasks/{valid_next}.md"
                task_abs = self.repo_root / task_rel
                task_abs.parent.mkdir(parents=True, exist_ok=True)
                task_abs.write_text(next_task_spec or f"# {valid_next}\n\nEND OF {valid_next}.\n", encoding="utf-8")
                files_to_stage.append(task_rel)
                shared["CURRENT_TASK_ID"] = valid_next
                shared["CURRENT_STATUS"] = "TASK_PUSHED"
                shared["NEXT_TASK_ID"] = valid_next
                shared["NEXT_TASK_URL"] = f"{CANONICAL_REPO_URL}/blob/{self.branch}/{task_rel}"
                shared["NEXT_ACTION"] = str(decision.get("next_action") or f"Nhập 2 để SỐ 2 thực hiện {valid_next}.")
            else:
                shared["CURRENT_STATUS"] = "APPROVED"
                shared["NEXT_TASK_ID"] = "NONE"
                shared["NEXT_TASK_URL"] = "NONE"
                shared["NEXT_ACTION"] = str(decision.get("next_action") or "Chờ mệnh đề mới từ BOSS hoặc SỐ 1.")

        shared["LAST_UPDATED"] = _now_iso()
        shared["COMPLETED_TASK_IDS"] = ", ".join(completed) if completed else "NONE"
        shared["OPEN_ISSUES"] = str(decision.get("open_issues") or shared.get("OPEN_ISSUES") or "NONE")
        shared["BLOCKERS"] = str(decision.get("blockers") or "NONE")
        shared["COST_STATUS"] = "0 VNĐ"
        _apply_latest_three_to_shared(self.repo_root, shared)
        write_shared_report(shared_path, shared)

        _git(self.repo_root, "add", *files_to_stage, check=True)
        _git(self.repo_root, "commit", "-m", f"SO1 ({shared['CURRENT_STATUS']}): {shared['CURRENT_TASK_ID']}", check=True)
        push_res = push_branch_checked(
            self.repo_root, branch=self.branch, remote=self.remote, expected_remote_sha=expected_remote_sha
        )
        if not push_res.get("ok"):
            return {"ok": False, "action": "push_failed", **push_res}

        return {
            "ok": True,
            "action": "task_issued" if shared["NEXT_TASK_ID"] != "NONE" else "review_completed",
            "verdict": verdict,
            "next_task_id": shared["NEXT_TASK_ID"],
            "commit": push_res["remote_head"],
            "included_reports": ctx["included_report_task_ids"],
            "excluded_older_reports": ctx["excluded_older_report_task_ids"],
        }

    def run_so2_turn(
        self,
        executor_fn: Callable[[str, str], dict[str, Any]],
    ) -> dict[str, Any]:
        """Execute Command `2` (SỐ 2): sync -> check pending task -> execute -> concise report -> push."""
        local_shared = parse_shared_report(self.repo_root / SHARED_REPORT_REL)
        if (local_shared.get("CURRENT_STATUS") or "").upper() == "BLOCKED":
            return {
                "ok": False,
                "action": "blocked",
                "status": "BLOCKED",
                "message": "Quy trình đang ở trạng thái BLOCKED. Cần kiểm tra và xử lý nguyên nhân trước khi chạy tiếp.",
            }

        sync_res = sync_branch(self.repo_root, branch=self.branch, remote=self.remote)
        if not sync_res.get("ok"):
            return {"ok": False, "action": "sync_failed", **sync_res}
        expected_remote_sha = sync_res.get("remote_head", "")

        shared_path = self.repo_root / SHARED_REPORT_REL
        shared = parse_shared_report(shared_path)
        if not shared:
            return {"ok": False, "action": "missing_shared_report", "reason": f"Missing {SHARED_REPORT_REL}"}

        cur_status = (shared.get("CURRENT_STATUS") or "").upper()
        if cur_status == "BLOCKED":
            return {
                "ok": False,
                "action": "blocked",
                "status": "BLOCKED",
                "message": "Quy trình đang ở trạng thái BLOCKED. Cần kiểm tra và xử lý nguyên nhân trước khi chạy tiếp.",
            }
        collab = inspect_collaboration_state(shared, "SO2")
        if collab is not None:
            return {"ok": True, **collab}
        raw_next = (shared.get("NEXT_TASK_ID") or "NONE").strip()
        if raw_next.upper() == "NONE" or cur_status not in {"PENDING", "TASK_PUSHED", "CHANGES_REQUESTED"}:
            return {
                "ok": True,
                "action": "no_pending_task",
                "message": "Không có nhiệm vụ mới đang chờ thực hiện. Dừng an toàn.",
            }

        task_id = validate_one_key_task_id(raw_next)
        if not task_id:
            return {"ok": False, "action": "invalid_task_id", "reason": f"Invalid NEXT_TASK_ID: {raw_next}"}

        completed = _parse_completed_ids(shared.get("COMPLETED_TASK_IDS", ""))
        if task_id in completed and cur_status != "CHANGES_REQUESTED":
            return {
                "ok": True,
                "action": "already_completed",
                "message": f"{task_id} đã hoàn thành trước đó. Không thực hiện trùng.",
            }

        if self.allowed_remotes is not None or self.allowed_authors is not None:
            head_sha = _git(self.repo_root, "rev-parse", "HEAD").stdout.strip()
            auth = verify_authorized_commit(
                self.repo_root,
                head_sha,
                allowed_remotes=self.allowed_remotes,
                allowed_authors=self.allowed_authors,
            )
            if not auth.get("ok"):
                return {"ok": False, "action": "unauthorized_commit", "reason": auth.get("reason", "Unauthorized")}

        task_rel = f"AI_COLLABORATION/tasks/{task_id}.md"
        task_path = self.repo_root / task_rel
        if not task_path.is_file():
            return {"ok": False, "action": "missing_task_spec", "reason": f"Missing task spec: {task_rel}"}

        task_spec = task_path.read_text(encoding="utf-8", errors="ignore")
        base_commit = _git(self.repo_root, "rev-parse", "HEAD").stdout.strip()
        if _has_handover_for_base_commit(self.repo_root, task_id, base_commit):
            return {
                "ok": True,
                "action": "already_executed_commit",
                "message": f"{task_id} tại commit {base_commit[:8]} đã được bàn giao trước đó. Không thực hiện trùng.",
            }
        start_time = _now_iso()

        exec_res = executor_fn(task_id, task_spec) or {}
        changed_files = [str(p) for p in (exec_res.get("changed_files") or []) if str(p).strip()]
        if changed_files:
            _git(self.repo_root, "add", *changed_files, check=True)
            _git(self.repo_root, "commit", "-m", f"{task_id}: {exec_res.get('summary') or 'execute task'}", check=True)
        impl_commit = _git(self.repo_root, "rev-parse", "HEAD").stdout.strip()
        end_time = _now_iso()

        resp_path = _next_revision_response_path(self.repo_root, task_id)
        resp_rel = str(resp_path.relative_to(self.repo_root))
        m_rev = _REPORT_FILE_RE.match(resp_path.name)
        resp_rev = int(m_rev.group(2)) if (m_rev and m_rev.group(2)) else 1
        test_rel = (
            f"AI_COLLABORATION/test_results/{task_id}_TEST.md"
            if resp_rev <= 1
            else f"AI_COLLABORATION/test_results/{task_id}_TEST_r{resp_rev}.md"
        )
        test_path = self.repo_root / test_rel
        test_path.parent.mkdir(parents=True, exist_ok=True)
        test_summary = str(exec_res.get("test_results") or "PASSED (0 failed)")
        test_path.write_text(
            f"# {task_id} TEST RESULTS\n\n"
            f"- **Task ID:** `{task_id}`\n"
            f"- **Implementation Commit:** `{impl_commit}`\n"
            f"- **Result:** `{test_summary}`\n"
            f"- **Additional Cost:** `0 VNĐ`\n",
            encoding="utf-8",
        )

        report_lines = [
            f"# {task_id} RESPONSE REPORT",
            "",
            f"- **TASK_ID:** `{task_id}`",
            f"- **EXECUTOR:** `SỐ 2 — Antigravity`",
            f"- **START_TIME:** `{start_time}`",
            f"- **END_TIME:** `{end_time}`",
            f"- **BASE_COMMIT:** `{base_commit}`",
            f"- **IMPLEMENTATION_COMMIT:** `{impl_commit}`",
            f"- **TASK_STATUS:** `READY_FOR_REVIEW`",
            "",
            f"- **Mã nhiệm vụ:** `{task_id}`",
            f"- **Vấn đề đã xử lý:** {exec_res.get('issue_fixed') or exec_res.get('summary') or 'Đã xử lý theo mệnh đề.'}",
            f"- **Nguyên nhân:** {exec_res.get('root_cause') or 'Theo mệnh đề được giao.'}",
            f"- **File và hàm đã sửa:** {', '.join(changed_files) if changed_files else 'Không sửa code ứng dụng chính.'}",
            f"- **Kết quả kiểm thử:** {test_summary}",
            f"- **Commit:** `{impl_commit}`",
            f"- **Lỗi còn tồn tại:** {exec_res.get('remaining_bugs') or 'Không.'}",
            "- **Chi phí phát sinh:** `0 VNĐ`",
            f"- **Đề xuất nhiệm vụ tiếp theo:** {exec_res.get('next_suggestion') or 'Chờ SỐ 1 kiểm định.'}",
            "- **Trạng thái bàn giao:** `READY_FOR_REVIEW`",
            "",
        ]
        resp_path.parent.mkdir(parents=True, exist_ok=True)
        resp_path.write_text("\n".join(report_lines), encoding="utf-8")

        shared["LAST_UPDATED"] = end_time
        shared["CURRENT_TASK_ID"] = task_id
        shared["CURRENT_STATUS"] = "READY_FOR_REVIEW"
        shared["NEXT_TASK_ID"] = "NONE"
        shared["NEXT_TASK_URL"] = "NONE"
        shared["NEXT_ACTION"] = f"Nhập 1 để SỐ 1 kiểm định {task_id} tại {resp_rel}."
        shared["COST_STATUS"] = "0 VNĐ"
        _apply_latest_three_to_shared(self.repo_root, shared)
        write_shared_report(shared_path, shared)

        _git(self.repo_root, "add", resp_rel, test_rel, SHARED_REPORT_REL, check=True)
        _git(self.repo_root, "commit", "-m", f"{task_id}: concise handover and SHARED_REPORT update", check=True)

        push_res = push_branch_checked(
            self.repo_root, branch=self.branch, remote=self.remote, expected_remote_sha=expected_remote_sha
        )
        if not push_res.get("ok"):
            return {"ok": False, "action": "push_failed", **push_res}

        return {
            "ok": True,
            "action": "handover_pushed",
            "task_id": task_id,
            "status": "READY_FOR_REVIEW",
            "implementation_commit": impl_commit,
            "handover_commit": push_res["remote_head"],
            "report_path": resp_rel,
        }


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="One-Key Shared Report & Rule-of-Three Helper")
    parser.add_argument("cmd", choices=["status", "context-so1", "check-so2"])
    parser.add_argument("--repo", default=".")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo).resolve()
    shared = parse_shared_report(repo_root / SHARED_REPORT_REL)
    if args.cmd == "status":
        out = {"shared_report": shared, "validation_errors": validate_shared_report(shared)}
    elif args.cmd == "context-so1":
        ctx = build_so1_context(repo_root)
        out = {
            "shared_report": ctx["shared_report"],
            "collaboration_state": inspect_collaboration_state(ctx["shared_report"], "SO1"),
            "included_report_task_ids": ctx["included_report_task_ids"],
            "excluded_older_report_task_ids": ctx["excluded_older_report_task_ids"],
            "older_reports_count": len(ctx["older_reports"]),
        }
    else:
        cur_status = (shared.get("CURRENT_STATUS") or "").upper()
        raw_next = (shared.get("NEXT_TASK_ID") or "NONE").strip()
        collab = inspect_collaboration_state(shared, "SO2")
        if collab is not None:
            out = {
                "has_pending_task": False,
                "blocked": False,
                "next_task_id": raw_next,
                **collab,
            }
        else:
            completed = _parse_completed_ids(shared.get("COMPLETED_TASK_IDS", ""))
            pending_ok = (
                cur_status != "BLOCKED"
                and raw_next.upper() != "NONE"
                and validate_one_key_task_id(raw_next) is not None
                and cur_status in {"PENDING", "TASK_PUSHED", "CHANGES_REQUESTED"}
                and not (raw_next in completed and cur_status != "CHANGES_REQUESTED")
            )
            msg = (
                "Quy trình đang ở trạng thái BLOCKED. Cần kiểm tra và xử lý nguyên nhân trước khi chạy tiếp."
                if cur_status == "BLOCKED"
                else (f"Ready to execute {raw_next}" if pending_ok else "Không có nhiệm vụ mới đang chờ thực hiện.")
            )
            out = {
                "has_pending_task": pending_ok,
                "blocked": cur_status == "BLOCKED",
                "next_task_id": raw_next,
                "current_status": cur_status,
                "message": msg,
            }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
