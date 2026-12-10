"""Persistent SQLite WAL storage and exclusive fcntl process lock for AI Bridge Orchestrator."""

from __future__ import annotations

import datetime as dt
import fcntl
import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

VALID_ORCHESTRATOR_STATES: tuple[str, ...] = (
    "IDLE",
    "WAITING_BOSS_APPROVAL",
    "AUTO_REVIEW_PENDING",
    "REVIEWING",
    "APPROVED",
    "CHANGES_REQUESTED",
    "TASK_PUSHED",
    "EXECUTING",
    "READY_FOR_REVIEW",
    "QUOTA_EXHAUSTED",
    "BLOCKED",
    "PAUSED",
    "STOPPED",
)

DEFAULT_CONFIG: dict[str, Any] = {
    "auto_continue_enabled": True,
    "approval_timeout_seconds": 1800,
    "github_poll_interval_seconds": 60,
    "max_concurrent_tasks": 1,
    "max_retry_per_task": 3,
    "max_tasks_per_session": 3,
    "max_ai_calls_per_session": 12,
    "extra_budget_vnd": 0,
    "auto_merge_main": False,
}


def _iso_from_epoch(epoch: float) -> str:
    return dt.datetime.fromtimestamp(epoch, tz=dt.timezone.utc).astimezone().isoformat(timespec="seconds")


class ProcessLockError(RuntimeError):
    """Raised when another orchestrator process already holds the single-task lock."""


class BridgeStorage:
    """Thread- and restart-safe SQLite WAL store + OS-level exclusive flock."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir.resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "bridge_orchestrator.db"
        self.lock_path = self.data_dir / ".bridge_orchestrator.lock"
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def acquire_process_lock(self) -> Iterator[None]:
        """Acquire non-blocking exclusive OS lock guaranteeing max_concurrent_tasks=1."""
        fh = self.lock_path.open("a+", encoding="utf-8")
        try:
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ProcessLockError("Một tiến trình AI Bridge khác đang giữ khóa thực thi (max_concurrent_tasks=1).") from exc
            yield
        finally:
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            fh.close()

    def _init_schema(self) -> None:
        now = time.time()
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS bridge_config (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    auto_continue_enabled INTEGER NOT NULL DEFAULT 1,
                    approval_timeout_seconds INTEGER NOT NULL DEFAULT 1800,
                    github_poll_interval_seconds INTEGER NOT NULL DEFAULT 60,
                    max_concurrent_tasks INTEGER NOT NULL DEFAULT 1,
                    max_retry_per_task INTEGER NOT NULL DEFAULT 3,
                    max_tasks_per_session INTEGER NOT NULL DEFAULT 3,
                    max_ai_calls_per_session INTEGER NOT NULL DEFAULT 12,
                    extra_budget_vnd INTEGER NOT NULL DEFAULT 0,
                    auto_merge_main INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bridge_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    status TEXT NOT NULL DEFAULT 'IDLE',
                    so1_status TEXT NOT NULL DEFAULT 'IDLE',
                    so2_status TEXT NOT NULL DEFAULT 'IDLE',
                    active_task_id TEXT NOT NULL DEFAULT '',
                    active_branch TEXT NOT NULL DEFAULT '',
                    verified_commit TEXT NOT NULL DEFAULT '',
                    verified_at_epoch REAL,
                    approval_deadline_epoch REAL,
                    pre_pause_status TEXT NOT NULL DEFAULT '',
                    boss_directive TEXT NOT NULL DEFAULT '',
                    boss_action TEXT NOT NULL DEFAULT '',
                    boss_action_note TEXT NOT NULL DEFAULT '',
                    current_step TEXT NOT NULL DEFAULT 'Sẵn sàng chờ chỉ đạo từ BOSS',
                    session_tasks_completed INTEGER NOT NULL DEFAULT 0,
                    session_ai_calls INTEGER NOT NULL DEFAULT 0,
                    consecutive_github_errors INTEGER NOT NULL DEFAULT 0,
                    last_test_summary TEXT NOT NULL DEFAULT '',
                    last_review_summary TEXT NOT NULL DEFAULT '',
                    last_error TEXT NOT NULL DEFAULT '',
                    quota_json TEXT NOT NULL DEFAULT '{}',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS processed_handovers (
                    commit_sha TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    branch TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    retry_count INTEGER NOT NULL DEFAULT 0,
                    processed_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS task_retries (
                    task_id TEXT PRIMARY KEY,
                    retry_count INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bridge_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    level TEXT NOT NULL,
                    task_id TEXT NOT NULL DEFAULT '',
                    commit_sha TEXT NOT NULL DEFAULT '',
                    message TEXT NOT NULL
                );
                """
            )
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(
                """
                INSERT OR IGNORE INTO bridge_config (
                    id, auto_continue_enabled, approval_timeout_seconds, github_poll_interval_seconds,
                    max_concurrent_tasks, max_retry_per_task, max_tasks_per_session,
                    max_ai_calls_per_session, extra_budget_vnd, auto_merge_main, updated_at
                ) VALUES (1, 1, 1800, 60, 1, 3, 3, 12, 0, 0, ?)
                """,
                (_iso_from_epoch(now),),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO bridge_state (id, boss_directive, updated_at)
                VALUES (1, ?, ?)
                """,
                (
                    "Kiểm tra tình trạng dự án tool-AFF-studio và vận hành chu trình SỐ 1 ↔ SỐ 2 an toàn (0 VNĐ).",
                    _iso_from_epoch(now),
                ),
            )
            conn.execute("COMMIT")

    def get_config(self) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM bridge_config WHERE id = 1").fetchone()
            assert row is not None
            return {
                "auto_continue_enabled": bool(row["auto_continue_enabled"]),
                "approval_timeout_seconds": int(row["approval_timeout_seconds"]),
                "github_poll_interval_seconds": int(row["github_poll_interval_seconds"]),
                "max_concurrent_tasks": int(row["max_concurrent_tasks"]),
                "max_retry_per_task": int(row["max_retry_per_task"]),
                "max_tasks_per_session": int(row["max_tasks_per_session"]),
                "max_ai_calls_per_session": int(row["max_ai_calls_per_session"]),
                "extra_budget_vnd": int(row["extra_budget_vnd"]),
                "auto_merge_main": bool(row["auto_merge_main"]),
                "updated_at": row["updated_at"],
            }

    def update_config(self, updates: dict[str, Any], now_epoch: float | None = None) -> dict[str, Any]:
        ts = _iso_from_epoch(now_epoch if now_epoch is not None else time.time())
        allowed_cols = {
            "auto_continue_enabled",
            "approval_timeout_seconds",
            "github_poll_interval_seconds",
            "max_retry_per_task",
            "max_tasks_per_session",
            "max_ai_calls_per_session",
        }
        # Enforce immutable safety caps
        if int(updates.get("extra_budget_vnd", 0)) != 0:
            raise ValueError("extra_budget_vnd is immutable and must remain 0.")
        if bool(updates.get("auto_merge_main", False)):
            raise ValueError("auto_merge_main cannot be enabled without BOSS manual merge.")
        if int(updates.get("max_concurrent_tasks", 1)) != 1:
            raise ValueError("max_concurrent_tasks must remain 1.")

        filtered: dict[str, Any] = {}
        for k, v in updates.items():
            if k not in allowed_cols:
                continue
            if k == "auto_continue_enabled":
                filtered[k] = 1 if v else 0
            else:
                filtered[k] = max(1, int(v))

        if filtered:
            filtered["updated_at"] = ts
            cols = ", ".join(f"{k} = ?" for k in filtered)
            vals = [*filtered.values()]
            with self._connect() as conn:
                conn.execute("BEGIN IMMEDIATE")
                conn.execute(f"UPDATE bridge_config SET {cols} WHERE id = 1", vals)
                conn.execute("COMMIT")
        return self.get_config()

    def get_state(self) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM bridge_state WHERE id = 1").fetchone()
            assert row is not None
            d = dict(row)
            try:
                d["quota"] = json.loads(d.pop("quota_json", "{}") or "{}")
            except ValueError:
                d["quota"] = {}
            return d

    def update_state(self, updates: dict[str, Any], now_epoch: float | None = None) -> dict[str, Any]:
        ts = _iso_from_epoch(now_epoch if now_epoch is not None else time.time())
        payload = dict(updates)
        if "status" in payload and payload["status"] not in VALID_ORCHESTRATOR_STATES:
            raise ValueError(f"Invalid orchestrator state: {payload['status']}")
        if "quota" in payload:
            payload["quota_json"] = json.dumps(payload.pop("quota"), ensure_ascii=False)
        payload["updated_at"] = ts
        cols = ", ".join(f"{k} = ?" for k in payload)
        vals = [*payload.values()]
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(f"UPDATE bridge_state SET {cols} WHERE id = 1", vals)
            conn.execute("COMMIT")
        return self.get_state()

    def append_event(
        self,
        actor: str,
        level: str,
        message: str,
        task_id: str = "",
        commit_sha: str = "",
        now_epoch: float | None = None,
    ) -> None:
        ts = _iso_from_epoch(now_epoch if now_epoch is not None else time.time())
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(
                """
                INSERT INTO bridge_events (ts, actor, level, task_id, commit_sha, message)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (ts, actor, level, task_id, commit_sha, message),
            )
            conn.execute("COMMIT")

    def list_events(self, limit: int = 80) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, ts, actor, level, task_id, commit_sha, message FROM bridge_events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def is_commit_processed(self, commit_sha: str) -> bool:
        if not commit_sha:
            return False
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM processed_handovers WHERE commit_sha = ?", (commit_sha,)).fetchone()
            return row is not None

    def mark_commit_processed(
        self,
        commit_sha: str,
        task_id: str,
        branch: str,
        outcome: str,
        retry_count: int = 0,
        now_epoch: float | None = None,
    ) -> None:
        ts = _iso_from_epoch(now_epoch if now_epoch is not None else time.time())
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(
                """
                INSERT OR REPLACE INTO processed_handovers (commit_sha, task_id, branch, outcome, retry_count, processed_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (commit_sha, task_id, branch, outcome, retry_count, ts),
            )
            conn.execute("COMMIT")

    def get_retry_count(self, task_id: str) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT retry_count FROM task_retries WHERE task_id = ?", (task_id,)).fetchone()
            return int(row["retry_count"]) if row else 0

    def increment_retry_count(self, task_id: str, now_epoch: float | None = None) -> int:
        ts = _iso_from_epoch(now_epoch if now_epoch is not None else time.time())
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            cur_row = conn.execute("SELECT retry_count FROM task_retries WHERE task_id = ?", (task_id,)).fetchone()
            next_val = (int(cur_row["retry_count"]) if cur_row else 0) + 1
            conn.execute(
                "INSERT OR REPLACE INTO task_retries (task_id, retry_count, updated_at) VALUES (?, ?, ?)",
                (task_id, next_val, ts),
            )
            conn.execute("COMMIT")
            return next_val

    def recover_after_restart(self, now_epoch: float | None = None) -> dict[str, Any]:
        """Safely restore persisted timer/state after process/machine restart without losing deadlines."""
        now = now_epoch if now_epoch is not None else time.time()
        st = self.get_state()
        status = st["status"]

        # Preserve WAITING_BOSS_APPROVAL / PAUSED / STOPPED / BLOCKED / QUOTA_EXHAUSTED / APPROVED / READY_FOR_REVIEW verbatim
        if status in ("REVIEWING", "AUTO_REVIEW_PENDING", "EXECUTING", "TASK_PUSHED"):
            commit = st.get("verified_commit", "")
            if commit and self.is_commit_processed(commit):
                return self.update_state(
                    {
                        "status": "IDLE",
                        "so1_status": "IDLE",
                        "so2_status": "IDLE",
                        "current_step": f"Khôi phục sau khởi động lại: commit {commit[:8]} đã xử lý xong.",
                    },
                    now_epoch=now,
                )
            # Interrupted mid-flight before finishing commit processing -> safely pause for resume/review
            return self.update_state(
                {
                    "status": "PAUSED",
                    "pre_pause_status": status,
                    "so1_status": "IDLE",
                    "so2_status": "IDLE",
                    "current_step": f"Phát hiện tiến trình bị gián đoạn khi máy khởi động lại ở trạng thái {status} — bấm TIẾP TỤC hoặc XEM BÁO CÁO.",
                },
                now_epoch=now,
            )
        return st
