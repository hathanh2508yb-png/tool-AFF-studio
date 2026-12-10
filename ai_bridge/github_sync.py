"""Real GitHub two-way sync, worktree isolation, author trust, subscription check, and objective verification."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from ai_bridge.engine import build_subscription_env, resolve_cli_binary

DEFAULT_ALLOWED_AUTHORS: tuple[str, ...] = (
    "hathanh2508yb-png",
    "hathanh2508yb-png@users.noreply.github.com",
)


def _git(cwd: Path, args: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout,
        check=False,
    )


def _load_deliver_task(repo_root: Path):
    scripts_dir = str((repo_root / "AI_COLLABORATION" / "scripts").resolve())
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import deliver_task  # type: ignore

    return deliver_task


def verify_subscription_mode(
    env: dict[str, str] | None = None,
    min_remaining_pct: int = 5,
) -> dict[str, Any]:
    """Verify both CLIs actually run on BOSS's ChatGPT & Google AI 135k subscriptions (not paid API keys)."""
    sub_env = env or build_subscription_env()
    for paid_key in ("OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        if paid_key in sub_env:
            return {
                "ok": False,
                "quota_exhausted": False,
                "codex_subscription": False,
                "agy_subscription": False,
                "reason": f"Phát hiện biến môi trường trả phí {paid_key} vẫn còn tồn tại.",
            }

    # Check ~/.codex/config.toml if present for custom paid model_provider overrides
    codex_cfg = Path.home() / ".codex" / "config.toml"
    if codex_cfg.is_file():
        txt = codex_cfg.read_text(encoding="utf-8", errors="ignore")
        m_prov = re.search(r'(?m)^\s*model_provider\s*=\s*"([^"]+)"', txt)
        if m_prov and m_prov.group(1).lower() not in ("openai", "chatgpt"):
            return {
                "ok": False,
                "quota_exhausted": False,
                "codex_subscription": False,
                "agy_subscription": False,
                "reason": f"Codex config.toml có model_provider={m_prov.group(1)} có nguy cơ dùng API ngoài.",
            }

    codex_bin = resolve_cli_binary("codex")
    agy_bin = resolve_cli_binary("agy")
    if not codex_bin or not agy_bin:
        return {
            "ok": False,
            "quota_exhausted": False,
            "codex_subscription": bool(codex_bin),
            "agy_subscription": bool(agy_bin),
            "reason": "Thiếu codex hoặc agy CLI.",
        }

    st_codex = subprocess.run([codex_bin, "login", "status"], env=sub_env, capture_output=True, text=True, timeout=10, check=False)
    codex_out = (st_codex.stdout or st_codex.stderr).strip()
    codex_ok = st_codex.returncode == 0 and ("logged in using chatgpt" in codex_out.lower())

    st_agy = subprocess.run([agy_bin, "usage"], env=sub_env, capture_output=True, text=True, timeout=20, check=False)
    agy_out = (st_agy.stdout or st_agy.stderr).strip()
    m_5h = re.search(r"Five Hour Limit Remaining\s+(\d+)%", agy_out)
    m_wk = re.search(r"Weekly Limit Remaining\s+(\d+)%", agy_out)
    five_h_pct = int(m_5h.group(1)) if m_5h else None
    weekly_pct = int(m_wk.group(1)) if m_wk else None
    agy_ok = st_agy.returncode == 0 and (five_h_pct is not None or weekly_pct is not None or "Quota:" in agy_out)

    quota_low = (
        (five_h_pct is not None and five_h_pct <= min_remaining_pct)
        or (weekly_pct is not None and weekly_pct <= min_remaining_pct)
        or any(k in agy_out.lower() for k in ("exhausted", "quota exceeded", "limit reached"))
    )

    reason = ""
    if not codex_ok:
        reason = f"Codex chưa đăng nhập chế độ ChatGPT subscription ({codex_out})."
    elif not agy_ok:
        reason = f"Antigravity CLI chưa xác minh được quota Google AI ({agy_out})."
    elif quota_low:
        reason = f"Hạn mức Google AI gần cạn (5h={five_h_pct}%, Weekly={weekly_pct}%)."

    return {
        "ok": codex_ok and agy_ok and not quota_low,
        "quota_exhausted": quota_low,
        "codex_subscription": codex_ok,
        "codex_status_text": codex_out,
        "agy_subscription": agy_ok,
        "gemini_five_hour_pct": five_h_pct,
        "gemini_weekly_pct": weekly_pct,
        "reason": reason,
    }


def verify_authorized_commit(
    repo: Path,
    commit_sha: str,
    allowed_remotes: list[str] | None = None,
    allowed_authors: list[str] | None = None,
) -> dict[str, Any]:
    """Verify remote origin authority AND commit author/committer identity (reject stranger commits)."""
    dt_mod = _load_deliver_task(repo)
    origin_url = _git(repo, ["remote", "get-url", "origin"]).stdout.strip()
    if not dt_mod._is_remote_authorized(origin_url, allowed_remotes=allowed_remotes):
        return {"ok": False, "reason": f"Unauthorized remote origin: {origin_url}"}

    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", commit_sha or ""):
        return {"ok": False, "reason": f"Invalid commit SHA: {commit_sha!r}"}

    meta = _git(repo, ["log", "-1", "--format=%H|%an|%ae|%cn|%ce", commit_sha])
    if meta.returncode != 0 or "|" not in meta.stdout:
        return {"ok": False, "reason": f"Commit {commit_sha} not found in repository."}

    full_sha, an, ae, cn, ce = meta.stdout.strip().split("|", 4)
    allow_set = {a.strip().lower() for a in (allowed_authors or list(DEFAULT_ALLOWED_AUTHORS)) if a.strip()}
    identities = {an.strip().lower(), ae.strip().lower(), cn.strip().lower(), ce.strip().lower()}
    if not identities.intersection(allow_set):
        return {
            "ok": False,
            "full_sha": full_sha,
            "reason": f"Unauthorized commit author/committer ({an} <{ae}>) rejected on Public/shared repo.",
        }

    return {"ok": True, "full_sha": full_sha, "author": an, "email": ae}


def check_remote_handover(
    repo: Path,
    branch: str,
    allowed_remotes: list[str] | None = None,
    allowed_authors: list[str] | None = None,
) -> dict[str, Any]:
    """Fetch remote branch safely (without touching main) and inspect remote HEAD + author trust."""
    dt_mod = _load_deliver_task(repo)
    origin_url = _git(repo, ["remote", "get-url", "origin"]).stdout.strip()
    if not dt_mod._is_remote_authorized(origin_url, allowed_remotes=allowed_remotes):
        return {"ok": False, "github_error": False, "reason": f"Unauthorized remote origin: {origin_url}"}

    ls_res = _git(repo, ["ls-remote", "origin", f"refs/heads/{branch}"])
    if ls_res.returncode != 0:
        return {"ok": False, "github_error": True, "reason": f"git ls-remote failed: {ls_res.stderr.strip()}"}

    line = ls_res.stdout.strip().splitlines()[0] if ls_res.stdout.strip() else ""
    remote_sha = line.split()[0] if line else ""
    if not remote_sha:
        return {"ok": False, "github_error": False, "remote_sha": "", "reason": f"Branch '{branch}' not found on origin."}

    fetch_res = _git(repo, ["fetch", "origin", branch])
    if fetch_res.returncode != 0:
        return {"ok": False, "github_error": True, "remote_sha": remote_sha, "reason": f"git fetch failed: {fetch_res.stderr.strip()}"}

    auth_res = verify_authorized_commit(repo, remote_sha, allowed_remotes=allowed_remotes, allowed_authors=allowed_authors)
    if not auth_res["ok"]:
        return {"ok": False, "github_error": False, "unauthorized": True, "remote_sha": remote_sha, "reason": auth_res["reason"]}

    return {"ok": True, "github_error": False, "remote_sha": remote_sha, "author": auth_res["author"]}


def create_task_worktree(repo: Path, branch: str, task_id: str) -> Path:
    """Create isolated Git worktree under data/worktrees/ without disturbing BOSS's working tree."""
    if branch == "main":
        raise ValueError("Forbidden: worktree cannot target 'main'.")
    wt_root = repo / "data" / "worktrees"
    wt_root.mkdir(parents=True, exist_ok=True)
    wt_dir = wt_root / task_id.lower()
    if wt_dir.exists():
        _git(repo, ["worktree", "remove", "--force", str(wt_dir)])
        if wt_dir.exists():
            shutil.rmtree(wt_dir, ignore_errors=True)
    _git(repo, ["worktree", "prune"])

    cur_branch = _git(repo, ["rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if cur_branch == branch:
        # Detach or switch only if primary repo is completely clean; otherwise raise clear conflict error
        st_clean = _git(repo, ["status", "--porcelain", "--", ".", ":(exclude)data/"]).stdout.strip()
        if st_clean:
            raise RuntimeError(f"Primary workspace đang checkout nhánh {branch} và có thay đổi chưa commit.")
        _git(repo, ["checkout", "main"])

    has_remote = _git(repo, ["show-ref", "--verify", f"refs/remotes/origin/{branch}"]).returncode == 0
    has_local = _git(repo, ["show-ref", "--verify", f"refs/heads/{branch}"]).returncode == 0
    if has_remote:
        res = _git(repo, ["worktree", "add", "-B", branch, str(wt_dir), f"origin/{branch}"])
    elif has_local:
        res = _git(repo, ["worktree", "add", str(wt_dir), branch])
    else:
        res = _git(repo, ["worktree", "add", "-b", branch, str(wt_dir), "HEAD"])
    if res.returncode != 0:
        raise RuntimeError(f"Không thể tạo worktree cho {branch}: {res.stderr.strip()}")
    return wt_dir


def cleanup_task_worktree(repo: Path, wt_dir: Path | None) -> None:
    if not wt_dir:
        return
    _git(repo, ["worktree", "remove", "--force", str(wt_dir)])
    if wt_dir.exists():
        shutil.rmtree(wt_dir, ignore_errors=True)
    _git(repo, ["worktree", "prune"])


def commit_and_push_explicit(
    repo_or_wt: Path,
    explicit_paths: list[str],
    message: str,
    branch: str,
) -> dict[str, Any]:
    """Stage ONLY explicit_paths (never git add .), run secret scan, commit, push, and verify remote SHA."""
    if branch == "main":
        return {"ok": False, "reason": "Forbidden: never push directly to 'main'."}
    if not explicit_paths:
        return {"ok": False, "reason": "No explicit paths provided to commit."}

    dt_mod = _load_deliver_task(repo_or_wt)
    add_res = _git(repo_or_wt, ["add", "--", *explicit_paths])
    if add_res.returncode != 0:
        return {"ok": False, "reason": f"git add failed: {add_res.stderr.strip()}"}

    scan_res = dt_mod.scan_repo(repo_or_wt, scan_history=False)
    if not scan_res["ok"]:
        _git(repo_or_wt, ["reset", "HEAD", "--", *explicit_paths])
        return {"ok": False, "reason": f"Security scan failed before commit: {scan_res['status']}"}

    # Check if there is actually anything staged
    diff_cached = _git(repo_or_wt, ["diff", "--cached", "--quiet"])
    if diff_cached.returncode == 0:
        sha = _git(repo_or_wt, ["rev-parse", "HEAD"]).stdout.strip()
        return {"ok": True, "commit_sha": sha, "pushed": False, "note": "nothing_new_to_commit"}

    c_res = _git(repo_or_wt, ["commit", "-m", message])
    if c_res.returncode != 0:
        return {"ok": False, "reason": f"git commit failed: {c_res.stderr.strip()}"}

    local_sha = _git(repo_or_wt, ["rev-parse", "HEAD"]).stdout.strip()
    p_res = _git(repo_or_wt, ["push", "-u", "origin", branch], timeout=45)
    if p_res.returncode != 0:
        return {"ok": False, "commit_sha": local_sha, "pushed": False, "reason": f"git push failed: {p_res.stderr.strip()}"}

    ls_res = _git(repo_or_wt, ["ls-remote", "origin", f"refs/heads/{branch}"])
    line = ls_res.stdout.strip().splitlines()[0] if ls_res.stdout.strip() else ""
    remote_sha = line.split()[0] if line else ""
    if remote_sha != local_sha:
        return {"ok": False, "commit_sha": local_sha, "remote_sha": remote_sha, "pushed": False, "reason": "Remote HEAD does not match local HEAD after push."}

    return {"ok": True, "commit_sha": local_sha, "remote_sha": remote_sha, "pushed": True}


def run_objective_verification(
    repo_or_wt: Path,
    task_id: str,
    allowed_remotes: list[str] | None = None,
    allowed_authors: list[str] | None = None,
    test_cmd: list[str] | None = None,
    scan_history: bool = True,
) -> dict[str, Any]:
    """Objective verification gate: NEVER trusts AI text/exit-code alone."""
    dt_mod = _load_deliver_task(repo_or_wt)
    hv = dt_mod.verify_task_handover(
        repo_or_wt,
        task_id,
        allow_unpushed=False,
        allowed_remotes=allowed_remotes,
        scan_history=scan_history,
    )
    if not hv["ok"]:
        return {"ok": False, "reason": "; ".join(hv.get("errors") or ["Handover verification failed"]), "handover": hv}

    auth = verify_authorized_commit(
        repo_or_wt,
        hv["remote_head"],
        allowed_remotes=allowed_remotes,
        allowed_authors=allowed_authors,
    )
    if not auth["ok"]:
        return {"ok": False, "reason": auth["reason"], "handover": hv}

    test_summary = "Skipped custom test command"
    if test_cmd:
        proc = subprocess.run(
            test_cmd,
            cwd=str(repo_or_wt),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=120,
            check=False,
        )
        if proc.returncode != 0:
            return {
                "ok": False,
                "reason": f"Objective test command failed (code {proc.returncode}): {(proc.stderr or proc.stdout)[-300:]}",
                "handover": hv,
            }
        last_line = [line.strip() for line in (proc.stdout or "").splitlines() if line.strip()]
        test_summary = last_line[-1] if last_line else "passed (exit 0)"

    return {"ok": True, "handover": hv, "author": auth, "test_summary": test_summary}
