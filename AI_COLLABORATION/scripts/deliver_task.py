#!/usr/bin/env python3
"""Hardened local-first, zero-cost Git, Archive, and Security Handover Verifier for tool-AFF-studio."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path
from typing import Any

CANONICAL_REPO_URL = "https://github.com/hathanh2508yb-png/tool-AFF-studio"
DEFAULT_ALLOWED_REMOTE_SLUGS: tuple[str, ...] = (
    "hathanh2508yb-png/tool-aff-studio",
    "hathanh2508yb-png/ffili-studio",
)

TASK_ID_STRICT_RE = re.compile(
    r"^TASK-(?:[0-9]{3,4}[A-Z]?|[A-Z][A-Z0-9]{1,15}-[0-9]{3,4}[A-Z]?)$"
)
FORMAL_HEADER_RE = re.compile(r"(?m)^\s*#\s*(TASK-[^\s—–:\n]+)")
FORMAL_AUTH_MARKERS: tuple[str, ...] = (
    "ISSUED BY:",
    "ASSIGNED TO:",
    "PROJECT OWNER:",
    "AUTHORIZED BY",
    "END OF TASK-",
)

# Archive-bomb safety bounds
MAX_ZIP_DEPTH = 2
MAX_ZIP_FILES = 200
MAX_ZIP_MEMBER_BYTES = 5 * 1024 * 1024
MAX_ZIP_TOTAL_BYTES = 20 * 1024 * 1024
MAX_ZIP_RATIO = 100.0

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


def validate_task_id(raw: str) -> str | None:
    """Validate Task ID strictly; reject paths, traversal, whitespace, and shell metacharacters."""
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    if any(ch in cleaned for ch in ("/", "\\", "..", " ", "\t", "\n", ";", "|", "&", "$", "`", "'", '"', "\x00")):
        return None
    upper = cleaned.upper()
    if not TASK_ID_STRICT_RE.fullmatch(upper):
        return None
    return upper


def task_id_to_branch(task_id: str) -> str:
    valid = validate_task_id(task_id)
    if not valid:
        raise ValueError(f"Invalid or unsafe Task ID: {task_id!r}")
    return f"antigravity/{valid.lower()}"


def extract_formal_task_id(user_input: str) -> str | None:
    """Extract Task ID ONLY from formal authorized task specs, never casual chat mentions."""
    if not user_input or not isinstance(user_input, str):
        return None
    m = FORMAL_HEADER_RE.search(user_input)
    if not m:
        return None
    candidate = validate_task_id(m.group(1))
    if not candidate:
        return None
    upper_text = user_input.upper()
    if not any(marker in upper_text for marker in FORMAL_AUTH_MARKERS):
        return None
    return candidate


def _git(repo: Path, args: list[str], timeout: int = 20) -> subprocess.CompletedProcess[str]:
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


def _git_bytes(repo: Path, args: list[str], timeout: int = 20) -> subprocess.CompletedProcess[bytes]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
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
    low = rel_path.lower().replace("\\", "/")
    for tok in FORBIDDEN_PATH_TOKENS:
        if tok == ".env" and (low == ".env" or low.startswith(".env.") or "/.env" in low):
            return f"forbidden env file ({tok})"
        if tok != ".env" and (low.startswith(tok) or f"/{tok}" in low or low.endswith(tok)):
            return f"forbidden path token ({tok})"
    if low.endswith(".db"):
        return "forbidden database file (.db)"
    if ("cookie" in low or "session" in low) and low.endswith(".json"):
        return "forbidden cookie/session json"
    if low.startswith(".github/workflows/"):
        return "unexpected GitHub Actions workflow (cost control)"
    return None


def _scan_text_for_secrets(
    text: str,
    surface: str,
    file_label: str,
    blob_id: str | None = None,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for pat_name, regex in SECRET_PATTERNS:
            if regex.search(line):
                # Never include any slice or preview of the secret value
                entry: dict[str, Any] = {
                    "surface": surface,
                    "file": file_label,
                    "pattern": pat_name,
                    "line": line_no,
                }
                if blob_id:
                    entry["blob"] = blob_id[:12]
                hits.append(entry)
    return hits


def _inspect_zip_bytes(
    raw_bytes: bytes,
    surface: str,
    archive_label: str,
    blob_id: str | None = None,
    depth: int = 1,
) -> dict[str, Any]:
    """Inspect ZIP archive in memory using stdlib zipfile with strict archive-bomb guards."""
    forbidden: list[dict[str, Any]] = []
    secrets: list[dict[str, Any]] = []
    unverified: list[dict[str, str]] = []
    members_scanned = 0

    if depth > MAX_ZIP_DEPTH:
        unverified.append({"surface": surface, "file": archive_label, "reason": f"zip nesting exceeds MAX_ZIP_DEPTH ({MAX_ZIP_DEPTH})"})
        return {"forbidden": forbidden, "secrets": secrets, "unverified": unverified, "members_scanned": 0}

    try:
        with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
            infos = zf.infolist()
            if len(infos) > MAX_ZIP_FILES:
                unverified.append({"surface": surface, "file": archive_label, "reason": f"zip member count ({len(infos)}) exceeds MAX_ZIP_FILES ({MAX_ZIP_FILES})"})
                return {"forbidden": forbidden, "secrets": secrets, "unverified": unverified, "members_scanned": 0}

            total_uncompressed = 0
            for info in infos:
                member_label = f"{archive_label}!/{info.filename}"
                if info.is_dir():
                    continue
                if info.flag_bits & 0x1:
                    unverified.append({"surface": surface, "file": member_label, "reason": "encrypted zip member cannot be verified"})
                    continue
                if info.file_size > MAX_ZIP_MEMBER_BYTES:
                    unverified.append({"surface": surface, "file": member_label, "reason": f"member size ({info.file_size}) exceeds MAX_ZIP_MEMBER_BYTES"})
                    continue
                if info.file_size >= 65536:
                    comp = max(1, info.compress_size)
                    if info.compress_size == 0 or (info.file_size / comp) > MAX_ZIP_RATIO:
                        unverified.append({"surface": surface, "file": member_label, "reason": "suspicious compression ratio (possible archive bomb)"})
                        continue

                reason = _is_forbidden_path(info.filename)
                if reason:
                    forbidden.append({"surface": surface, "file": member_label, "reason": reason})

                try:
                    with zf.open(info, "r") as mf:
                        chunk = mf.read(MAX_ZIP_MEMBER_BYTES + 1)
                except (zipfile.BadZipFile, RuntimeError, zlib.error, OSError) as exc:
                    unverified.append({"surface": surface, "file": member_label, "reason": f"zip read error: {type(exc).__name__}"})
                    continue

                if len(chunk) > MAX_ZIP_MEMBER_BYTES:
                    unverified.append({"surface": surface, "file": member_label, "reason": "actual uncompressed member exceeded MAX_ZIP_MEMBER_BYTES"})
                    continue

                total_uncompressed += len(chunk)
                if total_uncompressed > MAX_ZIP_TOTAL_BYTES:
                    unverified.append({"surface": surface, "file": archive_label, "reason": f"total uncompressed bytes exceeded MAX_ZIP_TOTAL_BYTES ({MAX_ZIP_TOTAL_BYTES})"})
                    break

                members_scanned += 1
                if info.filename.lower().endswith(".zip"):
                    nested = _inspect_zip_bytes(chunk, surface=surface, archive_label=member_label, blob_id=blob_id, depth=depth + 1)
                    forbidden.extend(nested["forbidden"])
                    secrets.extend(nested["secrets"])
                    unverified.extend(nested["unverified"])
                    members_scanned += nested["members_scanned"]
                else:
                    text = chunk.decode("utf-8", errors="ignore")
                    secrets.extend(_scan_text_for_secrets(text, surface=surface, file_label=member_label, blob_id=blob_id))
    except (zipfile.BadZipFile, RuntimeError, zlib.error, OSError) as exc:
        unverified.append({"surface": surface, "file": archive_label, "reason": f"invalid/unreadable zip ({type(exc).__name__})"})

    return {
        "forbidden": forbidden,
        "secrets": secrets,
        "unverified": unverified,
        "members_scanned": members_scanned,
    }


def scan_repo(repo: Path, scan_history: bool = True) -> dict[str, Any]:
    """Scan working tree tracked files, Git index staged blobs, ZIP archives, and Git history."""
    forbidden_files: list[dict[str, Any]] = []
    secret_hits: list[dict[str, Any]] = []
    history_findings: list[dict[str, Any]] = []
    unverified_files: list[dict[str, str]] = []

    scanned_files = 0
    scanned_index_blobs = 0
    scanned_history_blobs = 0
    scanned_zip_members = 0

    ls_res = _git(repo, ["ls-files"])
    if ls_res.returncode != 0:
        unverified_files.append({"surface": "git", "file": ".", "reason": f"git ls-files failed: {ls_res.stderr.strip()}"})
        return {
            "ok": False,
            "status": "UNVERIFIED",
            "scanned_files": 0,
            "scanned_index_blobs": 0,
            "scanned_history_blobs": 0,
            "scanned_zip_members": 0,
            "forbidden_files": forbidden_files,
            "secret_hits": secret_hits,
            "history_findings": history_findings,
            "unverified_files": unverified_files,
        }

    staged_diff = _git(repo, ["diff", "--cached", "--name-only"])
    if staged_diff.returncode != 0:
        unverified_files.append({"surface": "git_index", "file": ".", "reason": f"git diff --cached failed: {staged_diff.stderr.strip()}"})

    candidate_files = sorted({f.strip() for f in (*ls_res.stdout.splitlines(), *staged_diff.stdout.splitlines()) if f.strip()})

    # 1. Working tree tracked & staged file paths + content (including ZIPs)
    for rel in candidate_files:
        reason = _is_forbidden_path(rel)
        if reason:
            forbidden_files.append({"surface": "working_tree", "file": rel, "reason": reason})
        full = repo / rel
        if not full.exists():
            # File may be staged for addition/modification in index after working-tree deletion; index scan below covers it.
            continue
        if full.is_dir():
            continue
        try:
            raw = full.read_bytes()
        except OSError as exc:
            unverified_files.append({"surface": "working_tree", "file": rel, "reason": f"cannot read file: {exc}"})
            continue
        scanned_files += 1
        if rel.lower().endswith(".zip"):
            zres = _inspect_zip_bytes(raw, surface="working_tree", archive_label=rel)
            forbidden_files.extend(zres["forbidden"])
            secret_hits.extend(zres["secrets"])
            unverified_files.extend(zres["unverified"])
            scanned_zip_members += zres["members_scanned"]
        else:
            text = raw.decode("utf-8", errors="ignore")
            secret_hits.extend(_scan_text_for_secrets(text, surface="working_tree", file_label=rel))

    # 2. Git Index (staged blobs directly from Git object database)
    stage_res = _git(repo, ["ls-files", "--stage"])
    if stage_res.returncode != 0:
        unverified_files.append({"surface": "git_index", "file": ".", "reason": f"git ls-files --stage failed: {stage_res.stderr.strip()}"})
    else:
        for line in stage_res.stdout.splitlines():
            if "\t" not in line:
                continue
            meta, rel = line.split("\t", 1)
            parts = meta.split()
            if len(parts) < 2:
                continue
            mode, oid = parts[0], parts[1]
            if mode == "160000":
                continue  # gitlink
            reason = _is_forbidden_path(rel)
            if reason:
                forbidden_files.append({"surface": "git_index", "file": rel, "reason": reason})
            blob_res = _git_bytes(repo, ["cat-file", "blob", oid])
            if blob_res.returncode != 0:
                unverified_files.append({"surface": "git_index", "file": rel, "reason": f"git cat-file failed for {oid[:12]}"})
                continue
            scanned_index_blobs += 1
            raw = blob_res.stdout
            if rel.lower().endswith(".zip"):
                zres = _inspect_zip_bytes(raw, surface="git_index", archive_label=rel, blob_id=oid)
                forbidden_files.extend(zres["forbidden"])
                secret_hits.extend(zres["secrets"])
                unverified_files.extend(zres["unverified"])
                scanned_zip_members += zres["members_scanned"]
            else:
                text = raw.decode("utf-8", errors="ignore")
                secret_hits.extend(_scan_text_for_secrets(text, surface="git_index", file_label=rel, blob_id=oid))

    # 3. Git History scan (unique objects across all refs/commits)
    if scan_history:
        has_head = _git(repo, ["rev-parse", "--verify", "HEAD"]).returncode == 0
        if has_head:
            rev_res = _git(repo, ["rev-list", "--objects", "--all"])
            if rev_res.returncode != 0:
                unverified_files.append({"surface": "git_history", "file": ".", "reason": f"git rev-list failed: {rev_res.stderr.strip()}"})
            else:
                seen_blobs: dict[str, str] = {}
                for line in rev_res.stdout.splitlines():
                    parts = line.split(" ", 1)
                    if len(parts) != 2:
                        continue
                    oid, rel = parts[0].strip(), parts[1].strip()
                    if not rel:
                        continue
                    reason = _is_forbidden_path(rel)
                    if reason:
                        history_findings.append({"surface": "git_history", "file": rel, "blob": oid[:12], "reason": reason})
                    if oid not in seen_blobs:
                        seen_blobs[oid] = rel

                for oid, rel in seen_blobs.items():
                    t_res = _git(repo, ["cat-file", "-t", oid])
                    if t_res.returncode != 0:
                        unverified_files.append({"surface": "git_history", "file": rel, "reason": f"cannot inspect object type {oid[:12]}"})
                        continue
                    if t_res.stdout.strip() != "blob":
                        continue
                    b_res = _git_bytes(repo, ["cat-file", "blob", oid])
                    if b_res.returncode != 0:
                        unverified_files.append({"surface": "git_history", "file": rel, "reason": f"cannot read historical blob {oid[:12]}"})
                        continue
                    scanned_history_blobs += 1
                    raw = b_res.stdout
                    if rel.lower().endswith(".zip"):
                        zres = _inspect_zip_bytes(raw, surface="git_history", archive_label=rel, blob_id=oid)
                        history_findings.extend(zres["forbidden"])
                        history_findings.extend(zres["secrets"])
                        unverified_files.extend(zres["unverified"])
                        scanned_zip_members += zres["members_scanned"]
                    else:
                        text = raw.decode("utf-8", errors="ignore")
                        history_findings.extend(_scan_text_for_secrets(text, surface="git_history", file_label=rel, blob_id=oid))

    if unverified_files:
        status = "UNVERIFIED"
        ok = False
    elif forbidden_files or secret_hits or history_findings:
        status = "FAILED"
        ok = False
    else:
        status = "PASS"
        ok = True

    return {
        "ok": ok,
        "status": status,
        "scanned_files": scanned_files,
        "scanned_index_blobs": scanned_index_blobs,
        "scanned_history_blobs": scanned_history_blobs,
        "scanned_zip_members": scanned_zip_members,
        "forbidden_files": forbidden_files,
        "secret_hits": secret_hits,
        "history_findings": history_findings,
        "unverified_files": unverified_files,
    }


def _extract_markdown_fields(response_text: str) -> dict[str, str]:
    """Parse both bullet `- **FIELD:** val` (same-line only) and section `### FIELD` values from Markdown."""
    extracted: dict[str, str] = {}
    for field in REQUIRED_RESPONSE_FIELDS:
        # 1. Single-line bullet match (use [ \t]* so newline NEVER bleeds into the next line!)
        m_line = re.search(
            rf"(?m)^(?:[-*][ \t]*)?(?:\*\*)?{re.escape(field)}(?:\*\*)?[ \t]*:(?:\*\*)?[ \t]*(.*)$",
            response_text,
        )
        if m_line:
            val = m_line.group(1).strip().strip("`").strip("*").strip()
            if val:
                extracted[field] = val
            continue
        # 2. Heading section match: `### FIELD` ... up to next `##` or `###` heading
        m_sec = re.search(
            rf"(?ms)^#{{2,4}}[ \t]+{re.escape(field)}\b[^\n]*\n(.*?)(?=^#{{1,4}}[ \t]+|\Z)",
            response_text,
        )
        if m_sec:
            body = m_sec.group(1).strip()
            if body:
                extracted[field] = body
    return extracted


def _is_remote_authorized(origin_url: str, allowed_remotes: list[str] | None = None) -> bool:
    norm = origin_url.strip().rstrip("/").removesuffix(".git").lower()
    if not norm:
        return False

    env_allowed = os.environ.get("FFILI_ALLOWED_REMOTES", "").strip()
    custom_list = allowed_remotes
    if custom_list is None and env_allowed:
        custom_list = [item.strip() for item in env_allowed.split(",") if item.strip()]

    if custom_list:
        for item in custom_list:
            cand = item.strip().rstrip("/").removesuffix(".git").lower()
            if cand and (norm == cand or norm.endswith(cand)):
                return True
        return False

    return any(norm.endswith(slug) for slug in DEFAULT_ALLOWED_REMOTE_SLUGS)


def _commit_exists(repo: Path, sha: str) -> str | None:
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", sha or ""):
        return None
    t_res = _git(repo, ["cat-file", "-t", sha])
    if t_res.returncode != 0 or t_res.stdout.strip() != "commit":
        return None
    full_res = _git(repo, ["rev-parse", sha])
    return full_res.stdout.strip() if full_res.returncode == 0 else None


def _is_ancestor(repo: Path, ancestor: str, descendant: str) -> bool:
    return _git(repo, ["merge-base", "--is-ancestor", ancestor, descendant]).returncode == 0


def verify_task_handover(
    repo: Path,
    task_id: str,
    allow_unpushed: bool = False,
    allowed_remotes: list[str] | None = None,
    scan_history: bool = True,
) -> dict[str, Any]:
    """Verify strict TASK handover completeness, branch/commit ancestry, remote authority, and security."""
    errors: list[str] = []
    valid_tid = validate_task_id(task_id)
    if not valid_tid:
        return {
            "ok": False,
            "task_id": task_id,
            "handover_state": "INVALID_TASK_ID",
            "branch": "",
            "local_head": "",
            "remote_head": "",
            "scan": {},
            "errors": [f"Invalid or unsafe TASK_ID: {task_id!r}"],
        }

    collab_dir = repo / "AI_COLLABORATION"
    resp_path = collab_dir / "responses" / f"{valid_tid}_RESPONSE.md"
    test_path = collab_dir / "test_results" / f"{valid_tid}_TEST.md"
    status_path = collab_dir / "CURRENT_STATUS.json"
    agents_path = repo / "AGENTS.md"
    expected_branch = task_id_to_branch(valid_tid)
    handover_state = "UNKNOWN"

    if not agents_path.is_file():
        errors.append("Missing AGENTS.md at repo root.")

    # 1. Branch validation
    branch = _git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if not branch or branch == "HEAD":
        errors.append("Detached HEAD or invalid Git branch.")
    elif branch == "main":
        errors.append(f"Active branch is 'main' — must be '{expected_branch}'.")
    elif branch != expected_branch:
        errors.append(f"Active branch '{branch}' does not match expected '{expected_branch}'.")

    # 2. Authorized remote origin check
    origin_url = _git(repo, ["remote", "get-url", "origin"]).stdout.strip()
    if not _is_remote_authorized(origin_url, allowed_remotes=allowed_remotes):
        errors.append(f"Remote 'origin' ({origin_url or 'none'}) is not in BOSS-authorized repository allowlist.")

    # 3. Response report field, content, status, and commit ancestry checks
    local_head = _git(repo, ["rev-parse", "HEAD"]).stdout.strip()
    fields: dict[str, str] = {}
    status_val = ""
    base_full = ""
    impl_full = ""

    if not resp_path.is_file():
        errors.append(f"Missing response report: {resp_path.relative_to(repo)}")
    else:
        resp_text = resp_path.read_text(encoding="utf-8", errors="ignore")
        if not resp_text.strip():
            errors.append(f"Response report is empty: {resp_path.relative_to(repo)}")
        else:
            fields = _extract_markdown_fields(resp_text)
            missing_or_empty = [
                f for f in REQUIRED_RESPONSE_FIELDS
                if f not in fields or not fields[f].strip() or fields[f].strip().upper() in ("TODO", "TBD", "N/A_EMPTY")
            ]
            if missing_or_empty:
                errors.append(f"Response report missing or empty required fields: {', '.join(missing_or_empty)}")

            rep_tid = fields.get("TASK_ID", "").strip().upper()
            if rep_tid != valid_tid:
                errors.append(f"Report TASK_ID ({rep_tid or 'missing'}) does not match {valid_tid}.")

            status_val = fields.get("TASK_STATUS", "").strip().upper()
            if not status_val:
                errors.append("Response report missing explicit TASK_STATUS value.")
            elif status_val not in VALID_STATUSES:
                errors.append(f"Invalid TASK_STATUS '{status_val}'.")
            elif status_val == "APPROVED":
                handover_state = "FORBIDDEN_SELF_APPROVAL"
                errors.append("SỐ 2 MUST NOT self-approve (TASK_STATUS=APPROVED is forbidden).")
            elif status_val in ("PENDING", "IN_PROGRESS"):
                handover_state = status_val
                errors.append(f"TASK_STATUS is '{status_val}' — task is not complete.")
            elif status_val in ("BLOCKED", "CHANGES_REQUESTED"):
                handover_state = status_val
                errors.append(f"TASK_STATUS is '{status_val}' (blocked/changes requested, not READY_FOR_REVIEW).")
            else:
                handover_state = "READY_FOR_REVIEW"

            base_raw = fields.get("BASE_COMMIT", "").split()[0] if fields.get("BASE_COMMIT") else ""
            impl_raw = fields.get("IMPLEMENTATION_COMMIT", "").split()[0] if fields.get("IMPLEMENTATION_COMMIT") else ""
            base_full = _commit_exists(repo, base_raw) or ""
            impl_full = _commit_exists(repo, impl_raw) or ""
            if not base_full:
                errors.append(f"BASE_COMMIT ({base_raw or 'missing'}) does not exist in Git repository.")
            if not impl_full:
                errors.append(f"IMPLEMENTATION_COMMIT ({impl_raw or 'missing'}) does not exist in Git repository.")
            if base_full and impl_full:
                if base_full == impl_full:
                    errors.append("IMPLEMENTATION_COMMIT cannot equal BASE_COMMIT.")
                elif not _is_ancestor(repo, base_full, impl_full):
                    errors.append(f"BASE_COMMIT ({base_full[:8]}) is not an ancestor of IMPLEMENTATION_COMMIT ({impl_full[:8]}).")
                elif local_head and not _is_ancestor(repo, impl_full, local_head):
                    errors.append(f"IMPLEMENTATION_COMMIT ({impl_full[:8]}) is not an ancestor of HEAD ({local_head[:8]}).")

    # 4. CURRENT_STATUS.json synchronization check
    if not status_path.is_file():
        errors.append("Missing AI_COLLABORATION/CURRENT_STATUS.json.")
    else:
        try:
            cs = json.loads(status_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            errors.append(f"Invalid CURRENT_STATUS.json: {exc}")
            cs = {}
        if cs:
            if str(cs.get("active_task", "")).upper() != valid_tid:
                errors.append(f"CURRENT_STATUS.json active_task ({cs.get('active_task')}) != {valid_tid}.")
            if status_val and str(cs.get("status", "")).upper() != status_val:
                errors.append(f"CURRENT_STATUS.json status ({cs.get('status')}) != report TASK_STATUS ({status_val}).")
            if str(cs.get("branch", "")) != expected_branch:
                errors.append(f"CURRENT_STATUS.json branch ({cs.get('branch')}) != {expected_branch}.")
            if base_full and not str(cs.get("base_commit", "")).lower().startswith(base_full[:7].lower()):
                errors.append("CURRENT_STATUS.json base_commit does not match report BASE_COMMIT.")
            if impl_full and not str(cs.get("implementation_commit", "")).lower().startswith(impl_full[:7].lower()):
                errors.append("CURRENT_STATUS.json implementation_commit does not match report IMPLEMENTATION_COMMIT.")

    # 5. Test results existence & non-empty check
    if not test_path.is_file() or not test_path.read_text(encoding="utf-8", errors="ignore").strip():
        errors.append(f"Missing or empty test results: {test_path.relative_to(repo)}")

    # 6. Clean working tree check (excluding gitignored runtime folders)
    st = _git(repo, ["status", "--porcelain", "--", ".", ":(exclude)data/", ":(exclude)assets/*.wav", ":(exclude).pytest_cache/"]).stdout
    dirty = [line.strip() for line in st.splitlines() if line.strip()]
    if dirty:
        errors.append(f"Uncommitted workspace changes ({len(dirty)} items): {', '.join(dirty[:5])}")

    # 7. Remote push synchronization check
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

    # 8. Security & ZIP & history scan
    scan_res = scan_repo(repo, scan_history=scan_history)
    if not scan_res["ok"]:
        errors.append(
            f"Security scan {scan_res['status']} (forbidden={len(scan_res['forbidden_files'])}, "
            f"secrets={len(scan_res['secret_hits'])}, history={len(scan_res['history_findings'])}, "
            f"unverified={len(scan_res['unverified_files'])})."
        )

    return {
        "ok": len(errors) == 0,
        "task_id": valid_tid,
        "handover_state": handover_state,
        "branch": branch,
        "origin_url": origin_url,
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
        "repository": origin_url or CANONICAL_REPO_URL,
        "default_branch": default_branch,
        "current_branch": branch,
        "local_head": local_head,
        "remote_head": remote_head,
        "remote_synced": bool(local_head and local_head == remote_head),
        "security_scan": scan_repo(repo, scan_history=True),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tool-AFF-studio zero-cost handover verifier")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Scan working tree, Git index, ZIPs, and Git history")
    p_scan.add_argument("--repo", default="", help="Repository root path")
    p_scan.add_argument("--no-history", action="store_true", help="Skip full Git history scan")

    p_check = sub.add_parser("check", help="Validate full strict handover checklist for a TASK ID")
    p_check.add_argument("--task", required=True, help="Task ID, e.g. TASK-000A")
    p_check.add_argument("--allow-unpushed", action="store_true", help="Skip remote ls-remote check")
    p_check.add_argument("--no-history", action="store_true", help="Skip full Git history scan")
    p_check.add_argument("--repo", default="", help="Repository root path")

    p_stat = sub.add_parser("status", help="Show Git & security status")
    p_stat.add_argument("--repo", default="", help="Repository root path")

    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve() if args.repo else find_repo_root()

    if args.cmd == "scan":
        res = scan_repo(repo, scan_history=not args.no_history)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "check":
        res = verify_task_handover(
            repo,
            args.task.strip(),
            allow_unpushed=args.allow_unpushed,
            scan_history=not args.no_history,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "status":
        res = build_status(repo)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
