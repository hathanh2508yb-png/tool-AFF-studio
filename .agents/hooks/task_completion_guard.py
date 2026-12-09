#!/usr/bin/env python3
"""Antigravity Stop Hook — verifies formal TASK-XXX handover completeness without auto-committing or looping."""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any

MAX_RETRIES = 2
MAX_EXECUTION_NUM = 4


def _load_state(state_path: Path) -> dict[str, int]:
    if not state_path.is_file():
        return {}
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        return {str(k): int(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _save_state(state_path: Path, state: dict[str, int]) -> None:
    try:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except OSError:
        pass


def _record_blocked(
    blocked_path: Path,
    task_id: str,
    conv_id: str,
    attempts: int,
    errors: list[str],
) -> None:
    try:
        blocked_path.parent.mkdir(parents=True, exist_ok=True)
        existing: dict[str, Any] = {}
        if blocked_path.is_file():
            try:
                loaded = json.loads(blocked_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    existing = loaded
            except (OSError, ValueError):
                existing = {}
        existing[f"{conv_id}:{task_id}"] = {
            "task_id": task_id,
            "conversation_id": conv_id,
            "status": "BLOCKED",
            "attempts": attempts,
            "errors": errors,
            "recorded_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        }
        blocked_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def _append_invocation_log(repo_root: Path, payload: dict[str, Any], decision: dict[str, str]) -> None:
    if os.environ.get("FFILI_TEST_MODE") == "1":
        return
    try:
        log_path = repo_root / "data" / ".stop_hook_invocations.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
            "conversationId": str(payload.get("conversationId") or ""),
            "terminationReason": str(payload.get("terminationReason") or ""),
            "decision": decision.get("decision"),
            "status": decision.get("status", ""),
        }
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


def evaluate_stop_hook(payload: dict[str, Any], repo_root: Path) -> dict[str, str]:
    """Return {'decision': 'allow'|'continue', ...} using shared formal Task ID parser & strict handover checks."""
    scripts_dir = repo_root / "AI_COLLABORATION" / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import deliver_task  # type: ignore

    term_reason = str(payload.get("terminationReason") or "").strip()
    if term_reason and term_reason != "NO_TOOL_CALL":
        return {"decision": "allow"}

    user_input = str(payload.get("lastUserInput") or "")
    task_id = deliver_task.extract_formal_task_id(user_input)
    if not task_id:
        # Normal casual conversation or unapproved mention without formal header/markers -> never block
        return {"decision": "allow"}

    conv_id = str(payload.get("conversationId") or "default").strip() or "default"
    state_path = repo_root / "data" / ".stop_guard_state.json"
    blocked_path = repo_root / "data" / ".stop_guard_blocked.json"
    state = _load_state(state_path)
    state_key = f"{conv_id}:{task_id}"
    attempts = int(state.get(state_key, 0))
    execution_num = int(payload.get("executionNum") or 0)

    report = deliver_task.verify_task_handover(repo_root, task_id, allow_unpushed=False)
    if report.get("ok"):
        if state_key in state:
            del state[state_key]
            _save_state(state_path, state)
        return {"decision": "allow"}

    errors = list(report.get("errors") or ["Unknown handover verification failure"])
    issues = "; ".join(errors)

    if attempts >= MAX_RETRIES or execution_num >= MAX_EXECUTION_NUM:
        _record_blocked(blocked_path, task_id, conv_id, attempts, errors)
        return {
            "decision": "allow",
            "status": "BLOCKED",
            "reason": (
                f"TASK COMPLETION GUARD [BLOCKED] ({task_id}): Max retries ({attempts}/{MAX_RETRIES}) "
                f"or execution limit reached without valid handover. Specific errors: {issues}. "
                f"Do NOT claim task completion; report BLOCKED status and specific errors to BOSS."
            ),
        }

    state[state_key] = attempts + 1
    _save_state(state_path, state)
    return {
        "decision": "continue",
        "reason": (
            f"TASK COMPLETION GUARD ({task_id}, attempt {attempts + 1}/{MAX_RETRIES}): "
            f"Incomplete handover — please resolve without fabricated claims or permission expansion: {issues}"
        ),
    }


def main() -> int:
    raw = sys.stdin.read().strip()
    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        payload = {}

    env_repo = os.environ.get("FFILI_REPO_ROOT", "").strip()
    repo_root = Path(env_repo).resolve() if env_repo else Path(__file__).resolve().parents[2]
    out = evaluate_stop_hook(payload, repo_root)
    _append_invocation_log(repo_root, payload, out)
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
