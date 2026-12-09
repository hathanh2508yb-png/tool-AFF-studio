"""FastAPI Control Panel Server for AI Bridge (binds strictly to 127.0.0.1:8790)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ai_bridge.engine import AIBridgeEngine, check_cli_health, resolve_cli_binary

REPO_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="AI Bridge Control Panel — tool-AFF-studio", version="1.0.0")
_engine = AIBridgeEngine(REPO_ROOT)


def get_engine() -> AIBridgeEngine:
    return _engine


@app.middleware("http")
async def no_store_ui_headers(request: Request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


class DirectiveRequest(BaseModel):
    directive: str


class StartRequest(BaseModel):
    directive: str = ""


class LoginRequest(BaseModel):
    target: str  # codex | agy


@app.get("/api/bridge/health")
def api_bridge_health(check_auth: bool = False) -> dict[str, Any]:
    return {
        "ok": True,
        "app": "AI Bridge Control Panel",
        "port": 8790,
        "zero_extra_cost": True,
        "clis": check_cli_health(check_auth=check_auth),
    }


@app.get("/api/bridge/status")
def api_bridge_status() -> dict[str, Any]:
    return get_engine().get_status()


@app.post("/api/bridge/directive")
def api_bridge_directive(req: DirectiveRequest) -> dict[str, Any]:
    try:
        return get_engine().set_directive(req.directive)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/bridge/start")
def api_bridge_start(req: StartRequest) -> dict[str, Any]:
    try:
        return get_engine().start_background(req.directive)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/bridge/pause")
def api_bridge_pause() -> dict[str, Any]:
    return get_engine().pause()


@app.post("/api/bridge/resume")
def api_bridge_resume() -> dict[str, Any]:
    return get_engine().resume()


@app.post("/api/bridge/emergency-stop")
def api_bridge_emergency_stop() -> dict[str, Any]:
    return get_engine().emergency_stop()


@app.get("/api/bridge/reports")
def api_bridge_reports() -> dict[str, Any]:
    return get_engine().get_reports()


@app.post("/api/bridge/open-login")
def api_bridge_open_login(req: LoginRequest) -> dict[str, Any]:
    """Open interactive Terminal/CocCoc browser login only when BOSS requests re-login."""
    if req.target == "codex":
        codex_bin = resolve_cli_binary("codex")
        if not codex_bin:
            raise HTTPException(status_code=404, detail="Chưa cài đặt Codex CLI.")
        subprocess.Popen(["osascript", "-e", f'tell application "Terminal" to do script "{codex_bin} login"'])
        return {"ok": True, "message": "Đã mở cửa sổ đăng nhập ChatGPT (Codex CLI) trên trình duyệt mặc định."}
    if req.target == "agy":
        agy_bin = resolve_cli_binary("agy")
        if not agy_bin:
            raise HTTPException(status_code=404, detail="Chưa cài đặt Antigravity CLI.")
        subprocess.Popen(["osascript", "-e", f'tell application "Terminal" to do script "{agy_bin}"'])
        return {"ok": True, "message": "Đã mở cửa sổ đăng nhập Google (Antigravity CLI) trên trình duyệt mặc định."}
    raise HTTPException(status_code=400, detail="Target phải là 'codex' hoặc 'agy'.")


@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
