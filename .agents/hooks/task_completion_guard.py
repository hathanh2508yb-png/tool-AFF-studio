#!/usr/bin/env python3
"""Antigravity Stop Hook — verifies TASK-XXX handover completeness without auto-committing or looping."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

MAX_RETRIES = 2
MAX_EXECUTION_NUM = 4
TASK_ID_RE = re.compile(r"\b(TASK-\d+[A-Z]?)\b", re.IGNORECASE)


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


def evaluate_stop_hook(payload: dict[str, Any], repo_root: Path) -> dict[str, str]:
    """Return {'decision': 'allow'} or {'decision': 'continue', 'reason': ...} cleanly."""
    term_reason = str(payload.get("terminationReason") or "").strip()
    if term_reason and term_reason != "NO_TOOL_CALL":
        return {"decision": "allow"}

    user_input = str(payload.get("lastUserInput") or "")
    match = TASK_ID_RE.search(user_input)
    if not match:
        # Normal casual conversation without a formal TASK ID -> never gate
        return {"decision": "allow"}

    task_id = match.group(1).upper()
    conv_id = str(payload.get("conversationId") or "default").strip() or "default"
    execution_num = int(payload.get("executionNum") or 0)
    if execution_num >= MAX_EXECUTION_NUM:
        return {
            "decision": "allow",
            "reason": f"TASK COMPLETION GUARD ({task_id}): Reached executionNum limit ({MAX_EXECUTION_NUM}); stopping cleanly.",
        }

    state_path = repo_root / "data" / ".stop_guard_state.json"
    state = _load_state(state_path)
    state_key = f"{conv_id}:{task_id}"
    attempts = int(state.get(state_key, 0))

    if attempts >= MAX_RETRIES:
        return {
            "decision": "allow",
            "reason": f"TASK COMPLETION GUARD ({task_id}): Max continuation limit ({MAX_RETRIES}) reached; stopping cleanly.",
        }

    scripts_dir = repo_root / "AI_COLLABORATION" / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import deliver_task  # type: ignore

    report = deliver_task.verify_task_handover(repo_root, task_id, allow_unpushed=False)
    if report.get("ok"):
        if state_key in state:
            del state[state_key]
            _save_state(state_path, state)
        return {"decision": "allow"}

    state[state_key] = attempts + 1
    _save_state(state_path, state)
    issues = "; ".join(report.get("errors") or ["Unknown handover error"])
    return {
        "decision": "continue",
        "reason": (
            f"TASK COMPLETION GUARD ({task_id}, attempt {attempts + 1}/{MAX_RETRIES}): "
            f"Incomplete handover — please fix without fabricated claims and verify: {issues}"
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
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
