"""SQLite WAL persistence layer for AffiliStudio v2.0.

Supports multi-niche POV projects, multi-image product gallery, full scene resume, and API cost tracking.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "affili_studio.db"

DEFAULT_SETTINGS: dict[str, Any] = {
    "runware_api_key": "",
    "gemini_api_key": "",
    "fal_api_key": "",
    "pexels_api_key": "",
    "usd_vnd_rate": 25500,
    "runware_image_model": "bfl:flux@3-image-klein",
    "runware_video_model_lite": "minimax:4@1",
    "runware_video_model_standard": "alibaba:wan@2.2",
    "runware_video_model_720p": "klingai:5@3",
    "gemini_model": "gemini-2.5-flash",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ensure_column(conn: sqlite3.Connection, table: str, col: str, definition: str) -> None:
    existing = {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if col not in existing:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {definition}")


def _resolve_db_path(db_path: Path | None) -> Path:
    return db_path if db_path is not None else DB_PATH


def init_db(db_path: Path | None = None) -> None:
    """Initialize SQLite WAL tables, migrate v2 columns safely, and seed default settings."""
    target_path = _resolve_db_path(db_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(target_path) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                brand_name TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT 'general',
                pov_setting TEXT NOT NULL DEFAULT 'auto',
                voice_style TEXT NOT NULL DEFAULT 'female_north',
                scene_count INTEGER NOT NULL DEFAULT 3,
                clip_duration_sec INTEGER NOT NULL DEFAULT 8,
                aspect_ratio TEXT NOT NULL DEFAULT '9:16',
                flow_model TEXT NOT NULL DEFAULT 'omni_flash',
                mode TEXT NOT NULL DEFAULT 'google_flow_135k',
                cost_tier TEXT NOT NULL DEFAULT 'google_flow_135k',
                product_price_vnd INTEGER NOT NULL DEFAULT 129000,
                commission_pct REAL NOT NULL DEFAULT 12.0,
                win_index_json TEXT NOT NULL DEFAULT '{}',
                product_image_path TEXT NOT NULL DEFAULT '',
                product_images_json TEXT NOT NULL DEFAULT '[]',
                continuity_profile_json TEXT NOT NULL DEFAULT '{}',
                theme_color TEXT NOT NULL DEFAULT 'peach',
                props_text TEXT NOT NULL DEFAULT '',
                deal_text TEXT NOT NULL DEFAULT '',
                script_json TEXT NOT NULL DEFAULT '{}',
                status TEXT NOT NULL DEFAULT 'draft',
                estimated_cost_vnd INTEGER NOT NULL DEFAULT 0,
                actual_cost_vnd INTEGER NOT NULL DEFAULT 0,
                output_video_path TEXT NOT NULL DEFAULT '',
                thumbnail_path TEXT NOT NULL DEFAULT '',
                posting_pack_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS scenes (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                scene_index INTEGER NOT NULL,
                role TEXT NOT NULL,
                duration_sec REAL NOT NULL DEFAULT 8.0,
                render_mode TEXT NOT NULL DEFAULT 'ai_video',
                prompt_image TEXT NOT NULL DEFAULT '',
                prompt_video TEXT NOT NULL DEFAULT '',
                prompt_flow TEXT NOT NULL DEFAULT '',
                caption_vi TEXT NOT NULL DEFAULT '',
                image_path TEXT NOT NULL DEFAULT '',
                image_approved INTEGER NOT NULL DEFAULT 0,
                video_path TEXT NOT NULL DEFAULT '',
                video_status TEXT NOT NULL DEFAULT 'pending',
                cost_usd REAL NOT NULL DEFAULT 0.0,
                cost_vnd INTEGER NOT NULL DEFAULT 0,
                provider_task_id TEXT NOT NULL DEFAULT '',
                error_message TEXT NOT NULL DEFAULT '',
                clip_review_json TEXT NOT NULL DEFAULT '{}',
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS cost_logs (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                scene_id TEXT NOT NULL DEFAULT '',
                step_type TEXT NOT NULL,
                provider TEXT NOT NULL,
                model_id TEXT NOT NULL,
                cost_usd REAL NOT NULL DEFAULT 0.0,
                cost_vnd INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );
            """
        )
        # Safe migrations for existing v1 databases
        _ensure_column(conn, "projects", "category", "TEXT NOT NULL DEFAULT 'general'")
        _ensure_column(conn, "projects", "pov_setting", "TEXT NOT NULL DEFAULT 'auto'")
        _ensure_column(conn, "projects", "voice_style", "TEXT NOT NULL DEFAULT 'female_north'")
        _ensure_column(conn, "projects", "scene_count", "INTEGER NOT NULL DEFAULT 3")
        _ensure_column(conn, "projects", "clip_duration_sec", "INTEGER NOT NULL DEFAULT 8")
        _ensure_column(conn, "projects", "aspect_ratio", "TEXT NOT NULL DEFAULT '9:16'")
        _ensure_column(conn, "projects", "flow_model", "TEXT NOT NULL DEFAULT 'omni_flash'")
        _ensure_column(conn, "projects", "product_images_json", "TEXT NOT NULL DEFAULT '[]'")
        _ensure_column(conn, "projects", "continuity_profile_json", "TEXT NOT NULL DEFAULT '{}'")
        _ensure_column(conn, "scenes", "prompt_flow", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "scenes", "clip_review_json", "TEXT NOT NULL DEFAULT '{}'")

        for k, v in DEFAULT_SETTINGS.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (k, json.dumps(v)),
            )
        conn.commit()


@contextmanager
def get_conn(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection configured with row_factory and foreign keys."""
    target_path = _resolve_db_path(db_path)
    if not target_path.exists():
        init_db(target_path)
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def get_settings(db_path: Path | None = None, mask_secrets: bool = False) -> dict[str, Any]:
    target_path = _resolve_db_path(db_path)
    with get_conn(target_path) as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    result = dict(DEFAULT_SETTINGS)
    for row in rows:
        try:
            result[row["key"]] = json.loads(row["value"])
        except json.JSONDecodeError:
            result[row["key"]] = row["value"]

    if mask_secrets:
        for secret_key in ("runware_api_key", "gemini_api_key", "fal_api_key", "pexels_api_key"):
            raw = str(result.get(secret_key, "") or "")
            if len(raw) > 8:
                result[f"{secret_key}_masked"] = f"{raw[:4]}••••{raw[-4:]}"
            elif raw:
                result[f"{secret_key}_masked"] = "••••"
            else:
                result[f"{secret_key}_masked"] = ""
            result[f"has_{secret_key}"] = bool(raw)
            result[secret_key] = ""
    return result


def update_settings(updates: dict[str, Any], db_path: Path | None = None) -> dict[str, Any]:
    target_path = _resolve_db_path(db_path)
    with get_conn(target_path) as conn:
        for key, value in updates.items():
            if key not in DEFAULT_SETTINGS:
                continue
            if key.endswith("_api_key") and value is None:
                continue
            conn.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, json.dumps(value)),
            )
    return get_settings(target_path, mask_secrets=True)


def create_project(data: dict[str, Any], db_path: Path | None = None) -> dict[str, Any]:
    target_path = _resolve_db_path(db_path)
    project_id = data.get("id") or uuid.uuid4().hex[:12]
    now = utc_now_iso()
    project_dir = DATA_DIR / "projects" / project_id
    (project_dir / "inputs").mkdir(parents=True, exist_ok=True)
    (project_dir / "images").mkdir(parents=True, exist_ok=True)
    (project_dir / "clips").mkdir(parents=True, exist_ok=True)
    (project_dir / "outputs").mkdir(parents=True, exist_ok=True)

    with get_conn(target_path) as conn:
        conn.execute(
            """
            INSERT INTO projects (
                id, name, brand_name, category, pov_setting, voice_style,
                scene_count, clip_duration_sec, aspect_ratio, flow_model, mode, cost_tier,
                product_price_vnd, commission_pct, win_index_json, product_image_path,
                product_images_json, continuity_profile_json, theme_color, props_text, deal_text, script_json, status,
                estimated_cost_vnd, actual_cost_vnd, output_video_path, thumbnail_path,
                posting_pack_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                data.get("name", "Sản phẩm POV mới"),
                data.get("brand_name", ""),
                data.get("category", "general"),
                data.get("pov_setting", "auto"),
                data.get("voice_style", "female_north"),
                int(data.get("scene_count", 3)),
                int(data.get("clip_duration_sec", 8)),
                data.get("aspect_ratio", "9:16"),
                data.get("flow_model", "omni_flash"),
                data.get("mode", "google_flow_135k"),
                data.get("cost_tier", "google_flow_135k"),
                int(data.get("product_price_vnd", 129000)),
                float(data.get("commission_pct", 12.0)),
                json.dumps(data.get("win_index", {}), ensure_ascii=False),
                data.get("product_image_path", ""),
                json.dumps(data.get("product_images", []), ensure_ascii=False),
                json.dumps(data.get("continuity_profile", {}), ensure_ascii=False),
                data.get("theme_color", "peach"),
                data.get("props_text", ""),
                data.get("deal_text", ""),
                json.dumps(data.get("script", {}), ensure_ascii=False),
                data.get("status", "draft"),
                int(data.get("estimated_cost_vnd", 0)),
                int(data.get("actual_cost_vnd", 0)),
                "",
                "",
                json.dumps({}, ensure_ascii=False),
                now,
                now,
            ),
        )
    return get_project(project_id, db_path)


def _row_to_scene(row: sqlite3.Row | dict[str, Any]) -> dict[str, Any]:
    s = dict(row)
    raw_review = s.pop("clip_review_json", "{}")
    try:
        s["clip_review"] = json.loads(raw_review or "{}")
    except json.JSONDecodeError:
        s["clip_review"] = {}
    return s


def _row_to_project(row: sqlite3.Row, scenes: list[dict[str, Any]]) -> dict[str, Any]:
    d = dict(row)
    for src, dst, default_val in (
        ("win_index_json", "win_index", {}),
        ("script_json", "script", {}),
        ("posting_pack_json", "posting_pack", {}),
        ("product_images_json", "product_images", []),
        ("continuity_profile_json", "continuity_profile", {}),
    ):
        try:
            d[dst] = json.loads(d.pop(src) or json.dumps(default_val))
        except json.JSONDecodeError:
            d[dst] = default_val
    d["scenes"] = [_row_to_scene(s) for s in scenes]
    return d


def list_projects(db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_conn(_resolve_db_path(db_path)) as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY updated_at DESC").fetchall()
        out = []
        for r in rows:
            sc_rows = conn.execute(
                "SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_index ASC",
                (r["id"],),
            ).fetchall()
            out.append(_row_to_project(r, [dict(s) for s in sc_rows]))
        return out


def get_project(project_id: str, db_path: Path | None = None) -> dict[str, Any] | None:
    with get_conn(_resolve_db_path(db_path)) as conn:
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not row:
            return None
        sc_rows = conn.execute(
            "SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_index ASC",
            (project_id,),
        ).fetchall()
        return _row_to_project(row, [dict(s) for s in sc_rows])


_PROJECT_ALLOWED_SCALAR = {
    "name",
    "brand_name",
    "category",
    "pov_setting",
    "voice_style",
    "scene_count",
    "clip_duration_sec",
    "aspect_ratio",
    "flow_model",
    "mode",
    "cost_tier",
    "product_price_vnd",
    "commission_pct",
    "product_image_path",
    "theme_color",
    "props_text",
    "deal_text",
    "status",
    "estimated_cost_vnd",
    "actual_cost_vnd",
    "output_video_path",
    "thumbnail_path",
}
_PROJECT_JSON_MAP = {
    "win_index": "win_index_json",
    "script": "script_json",
    "posting_pack": "posting_pack_json",
    "product_images": "product_images_json",
    "continuity_profile": "continuity_profile_json",
}


def _build_project_update_clauses(updates: dict[str, Any]) -> tuple[list[str], list[Any]]:
    cols: list[str] = []
    vals: list[Any] = []
    for k, v in updates.items():
        if k in _PROJECT_ALLOWED_SCALAR:
            cols.append(f"{k} = ?")
            vals.append(v)
        elif k in _PROJECT_JSON_MAP:
            cols.append(f"{_PROJECT_JSON_MAP[k]} = ?")
            vals.append(json.dumps(v, ensure_ascii=False))
    return cols, vals


def _insert_scene_rows(conn: sqlite3.Connection, project_id: str, scenes: list[dict[str, Any]]) -> None:
    for idx, sc in enumerate(scenes):
        sc_id = sc.get("id") or f"{project_id}_s{idx + 1}_{uuid.uuid4().hex[:6]}"
        conn.execute(
            """
            INSERT INTO scenes (
                id, project_id, scene_index, role, duration_sec, render_mode,
                prompt_image, prompt_video, prompt_flow, caption_vi, image_path, image_approved,
                video_path, video_status, cost_usd, cost_vnd, provider_task_id, error_message, clip_review_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sc_id,
                project_id,
                int(sc.get("scene_index", idx + 1)),
                sc.get("role", f"Cảnh {idx + 1}"),
                float(sc.get("duration_sec", 8.0)),
                sc.get("render_mode", "ai_video"),
                sc.get("prompt_image", ""),
                sc.get("prompt_video", ""),
                sc.get("prompt_flow", ""),
                sc.get("caption_vi", ""),
                sc.get("image_path", ""),
                int(sc.get("image_approved", 0)),
                sc.get("video_path", ""),
                sc.get("video_status", "pending"),
                float(sc.get("cost_usd", 0.0)),
                int(sc.get("cost_vnd", 0)),
                sc.get("provider_task_id", ""),
                sc.get("error_message", ""),
                json.dumps(sc.get("clip_review", {}), ensure_ascii=False),
            ),
        )


def update_project(
    project_id: str, updates: dict[str, Any], db_path: Path | None = None
) -> dict[str, Any] | None:
    target_path = _resolve_db_path(db_path)
    cols, vals = _build_project_update_clauses(updates)
    if not cols:
        return get_project(project_id, target_path)
    cols.append("updated_at = ?")
    vals.append(utc_now_iso())
    vals.append(project_id)

    with get_conn(target_path) as conn:
        conn.execute(f"UPDATE projects SET {', '.join(cols)} WHERE id = ?", vals)
    return get_project(project_id, target_path)


def delete_project(project_id: str, db_path: Path | None = None) -> bool:
    with get_conn(_resolve_db_path(db_path)) as conn:
        cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        return cur.rowcount > 0


def replace_project_scenes(
    project_id: str, scenes: list[dict[str, Any]], db_path: Path | None = None
) -> list[dict[str, Any]]:
    with get_conn(_resolve_db_path(db_path)) as conn:
        conn.execute("DELETE FROM scenes WHERE project_id = ?", (project_id,))
        _insert_scene_rows(conn, project_id, scenes)
        conn.execute("UPDATE projects SET updated_at = ? WHERE id = ?", (utc_now_iso(), project_id))
        rows = conn.execute(
            "SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_index ASC",
            (project_id,),
        ).fetchall()
        return [_row_to_scene(r) for r in rows]


def save_generated_plan_atomic(
    project_id: str,
    scenes: list[dict[str, Any]],
    project_updates: dict[str, Any],
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    """Atomically replace/upsert project scenes AND update project metadata in a single SQLite transaction."""
    target_path = _resolve_db_path(db_path)
    cols, vals = _build_project_update_clauses(project_updates)
    now = utc_now_iso()
    with get_conn(target_path) as conn:
        conn.execute("DELETE FROM scenes WHERE project_id = ?", (project_id,))
        _insert_scene_rows(conn, project_id, scenes)
        if cols:
            cols.append("updated_at = ?")
            vals.append(now)
            vals.append(project_id)
            conn.execute(f"UPDATE projects SET {', '.join(cols)} WHERE id = ?", vals)
        else:
            conn.execute("UPDATE projects SET updated_at = ? WHERE id = ?", (now, project_id))
    return get_project(project_id, target_path)


def get_scene(scene_id: str, db_path: Path | None = None) -> dict[str, Any] | None:
    with get_conn(_resolve_db_path(db_path)) as conn:
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        return _row_to_scene(row) if row else None


def update_scene(scene_id: str, updates: dict[str, Any], db_path: Path | None = None) -> dict[str, Any] | None:
    target_path = _resolve_db_path(db_path)
    allowed = {
        "role",
        "duration_sec",
        "render_mode",
        "prompt_image",
        "prompt_video",
        "prompt_flow",
        "caption_vi",
        "image_path",
        "image_approved",
        "video_path",
        "video_status",
        "cost_usd",
        "cost_vnd",
        "provider_task_id",
        "error_message",
    }
    cols = []
    vals = []
    for k, v in updates.items():
        if k in allowed:
            cols.append(f"{k} = ?")
            vals.append(v)
        elif k == "clip_review":
            cols.append("clip_review_json = ?")
            vals.append(json.dumps(v or {}, ensure_ascii=False))
    if not cols:
        return get_scene(scene_id, target_path)
    vals.append(scene_id)
    with get_conn(target_path) as conn:
        conn.execute(f"UPDATE scenes SET {', '.join(cols)} WHERE id = ?", vals)
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if row:
            conn.execute(
                "UPDATE projects SET updated_at = ? WHERE id = ?",
                (utc_now_iso(), row["project_id"]),
            )
        return _row_to_scene(row) if row else None


def log_cost(
    project_id: str,
    step_type: str,
    provider: str,
    model_id: str,
    cost_usd: float,
    usd_vnd_rate: int = 25500,
    scene_id: str = "",
    db_path: Path | None = None,
) -> dict[str, Any]:
    cost_vnd = round(cost_usd * usd_vnd_rate)
    log_id = uuid.uuid4().hex[:12]
    now = utc_now_iso()
    with get_conn(_resolve_db_path(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO cost_logs (id, project_id, scene_id, step_type, provider, model_id, cost_usd, cost_vnd, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (log_id, project_id, scene_id, step_type, provider, model_id, float(cost_usd), int(cost_vnd), now),
        )
        conn.execute(
            """
            UPDATE projects
            SET actual_cost_vnd = (SELECT COALESCE(SUM(cost_vnd), 0) FROM cost_logs WHERE project_id = ?),
                updated_at = ?
            WHERE id = ?
            """,
            (project_id, now, project_id),
        )
        if scene_id:
            conn.execute(
                """
                UPDATE scenes
                SET cost_usd = (SELECT COALESCE(SUM(cost_usd), 0) FROM cost_logs WHERE scene_id = ?),
                    cost_vnd = (SELECT COALESCE(SUM(cost_vnd), 0) FROM cost_logs WHERE scene_id = ?)
                WHERE id = ?
                """,
                (scene_id, scene_id, scene_id),
            )
    return {"id": log_id, "cost_usd": cost_usd, "cost_vnd": cost_vnd}


def get_cost_summary(db_path: Path | None = None) -> dict[str, Any]:
    with get_conn(_resolve_db_path(db_path)) as conn:
        totals = conn.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) AS total_usd, COALESCE(SUM(cost_vnd), 0) AS total_vnd, COUNT(*) AS calls FROM cost_logs"
        ).fetchone()
        proj_count = conn.execute("SELECT COUNT(*) AS cnt FROM projects").fetchone()["cnt"]
        recent = conn.execute(
            "SELECT * FROM cost_logs ORDER BY created_at DESC LIMIT 20"
        ).fetchall()
    return {
        "total_usd": round(float(totals["total_usd"]), 4),
        "total_vnd": int(totals["total_vnd"]),
        "total_calls": int(totals["calls"]),
        "project_count": int(proj_count),
        "recent": [dict(r) for r in recent],
    }
