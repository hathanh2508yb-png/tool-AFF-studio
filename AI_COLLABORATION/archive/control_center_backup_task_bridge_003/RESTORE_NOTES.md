# Control Center Backup Notes (`TASK-BRIDGE-003`)

This directory archives the **BOSS CONTROL CENTER** UI files that were removed under **`TASK-BRIDGE-003`** at BOSS's direct request to simplify operations to natural-language interaction with SỐ 1 and SỐ 2.

## Archived Files
- `server.py` ← previously `ai_bridge/server.py`
- `static/index.html` ← previously `ai_bridge/static/index.html`
- `start_bridge.command` ← previously `start_bridge.command`

*(Note: The Desktop `.command` launcher was backed up locally in gitignored `data/backups/Dieu_Khien_AI_Bridge.command.bak` and deleted from the Desktop.)*

## How to Restore (Only If BOSS Explicitly Requests)
1. Copy `server.py` back to `ai_bridge/server.py`.
2. Copy `static/index.html` back to `ai_bridge/static/index.html`.
3. Copy `start_bridge.command` back to the repository root (`chmod +x start_bridge.command`).
4. Restore UI endpoint tests in `tests/test_ai_bridge.py` from commit `26c8cf45db3de8fa0cf05e550083838ecd353846`.

## What Was Kept Active / Intact
- Main **AFFILI STUDIO** application (`app/`, `static/`, `config/`, `start.command`, `tests/test_pipeline.py`) — untouched.
- Headless autonomous bridge engine (`ai_bridge/__init__.py`, `ai_bridge/storage.py`, `ai_bridge/role_context.py`, `ai_bridge/engine.py`, `ai_bridge/github_sync.py`, `ai_bridge/orchestrator.py`), including the 30-minute timeout logic — preserved in code and **not** auto-activated.
- OpenAI Codex CLI, Google Antigravity CLI, and GitHub connection — preserved.
