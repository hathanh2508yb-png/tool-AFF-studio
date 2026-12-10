"""Secured FastAPI BOSS Control Center for AI Bridge (binds strictly to 127.0.0.1:8790)."""

from __future__ import annotations

import secrets
import subprocess
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ai_bridge.engine import AIBridgeEngine, resolve_cli_binary
from ai_bridge.github_sync import verify_subscription_mode
from ai_bridge.orchestrator import AutonomousBridgeOrchestrator

REPO_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"

# Per-process session token protecting local control endpoints from foreign pages / processes
BRIDGE_SESSION_TOKEN = secrets.token_urlsafe(24)

ALLOWED_HOSTS = {"127.0.0.1:8790", "localhost:8790", "127.0.0.1", "localhost", "testserver"}
ALLOWED_ORIGIN_PREFIXES = (
    "http://127.0.0.1:8790",
    "http://localhost:8790",
    "http://testserver",
)

_engine = AIBridgeEngine(REPO_ROOT)
_orchestrator = AutonomousBridgeOrchestrator(REPO_ROOT)


def get_engine() -> AIBridgeEngine:
    return _engine


def get_orchestrator() -> AutonomousBridgeOrchestrator:
    return _orchestrator


@asynccontextmanager
async def lifespan(app_inst: FastAPI):
    _orchestrator.start_polling_daemon()
    try:
        yield
    finally:
        _orchestrator.stop_polling_daemon()


app = FastAPI(title="BOSS Control Center — tool-AFF-studio", version="2.0.0", lifespan=lifespan)


@app.middleware("http")
async def security_and_cache_middleware(request: Request, call_next):
    host = (request.headers.get("host") or "").split(",")[0].strip().lower()
    if host and host not in ALLOWED_HOSTS:
        return JSONResponse({"detail": "Forbidden Host"}, status_code=403)

    origin = (request.headers.get("origin") or "").strip()
    if origin and not any(origin.startswith(p) for p in ALLOWED_ORIGIN_PREFIXES):
        return JSONResponse({"detail": "Forbidden cross-origin request"}, status_code=403)

    referer = (request.headers.get("referer") or "").strip()
    if referer and not any(referer.startswith(p) for p in ALLOWED_ORIGIN_PREFIXES):
        return JSONResponse({"detail": "Forbidden foreign referer"}, status_code=403)

    if request.method == "POST" and request.url.path.startswith("/api/bridge/"):
        tok = (request.headers.get("x-bridge-token") or "").strip()
        if not tok or not secrets.compare_digest(tok, BRIDGE_SESSION_TOKEN):
            return JSONResponse({"detail": "Thiếu hoặc sai X-Bridge-Token bảo mật."}, status_code=403)

    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
    return response


class DirectiveRequest(BaseModel):
    directive: str


class NoteRequest(BaseModel):
    note: str = ""


class AutoContinueRequest(BaseModel):
    enabled: bool


class StartRequest(BaseModel):
    directive: str = ""


class LoginRequest(BaseModel):
    target: str


@app.get("/api/bridge/health")
def api_bridge_health(check_auth: bool = False) -> dict[str, Any]:
    sub = verify_subscription_mode() if check_auth else _orchestrator.storage.get_state().get("quota", {})
    if check_auth and sub:
        _orchestrator.storage.update_state({"quota": sub})
    return {
        "ok": True,
        "app": "BOSS Control Center",
        "port": 8790,
        "zero_extra_cost": True,
        "subscription": sub,
    }


@app.get("/api/bridge/status")
def api_bridge_status() -> dict[str, Any]:
    snap = _orchestrator.get_dashboard_snapshot()
    legacy = _engine.get_status()
    return {
        **snap,
        "logs": legacy.get("logs", []),
        "legacy_state": legacy.get("state", {}),
    }


@app.post("/api/bridge/directive")
def api_bridge_directive(req: DirectiveRequest) -> dict[str, Any]:
    try:
        _engine.set_directive(req.directive)
        return _orchestrator.boss_set_directive(req.directive)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/bridge/approve-now")
def api_bridge_approve_now(req: NoteRequest) -> dict[str, Any]:
    try:
        return _orchestrator.boss_approve_now(req.note)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/bridge/request-changes")
def api_bridge_request_changes(req: NoteRequest) -> dict[str, Any]:
    try:
        return _orchestrator.boss_request_changes(req.note)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/bridge/auto-continue")
def api_bridge_auto_continue(req: AutoContinueRequest) -> dict[str, Any]:
    return _orchestrator.boss_set_auto_continue(req.enabled)


@app.post("/api/bridge/start")
def api_bridge_start(req: StartRequest) -> dict[str, Any]:
    try:
        return _engine.start_background(req.directive)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/bridge/pause")
def api_bridge_pause() -> dict[str, Any]:
    _engine.pause()
    return _orchestrator.boss_pause()


@app.post("/api/bridge/resume")
def api_bridge_resume() -> dict[str, Any]:
    _engine.resume()
    return _orchestrator.boss_resume()


@app.post("/api/bridge/emergency-stop")
def api_bridge_emergency_stop() -> dict[str, Any]:
    _engine.emergency_stop()
    return _orchestrator.boss_emergency_stop()


@app.get("/api/bridge/reports")
def api_bridge_reports() -> dict[str, Any]:
    rep = _engine.get_reports()
    rev_dir = REPO_ROOT / "AI_COLLABORATION" / "reviews"
    test_dir = REPO_ROOT / "AI_COLLABORATION" / "test_results"
    reviews = []
    if rev_dir.is_dir():
        for p in sorted(rev_dir.glob("*_REVIEW.md"), reverse=True)[:5]:
            reviews.append({"name": p.name, "content": p.read_text(encoding="utf-8", errors="ignore")})
    tests = []
    if test_dir.is_dir():
        for p in sorted(test_dir.glob("*_TEST.md"), reverse=True)[:5]:
            tests.append({"name": p.name, "content": p.read_text(encoding="utf-8", errors="ignore")})
    return {**rep, "reviews": reviews, "test_results": tests}


@app.post("/api/bridge/open-login")
def api_bridge_open_login(req: LoginRequest) -> dict[str, Any]:
    if req.target == "codex":
        codex_bin = resolve_cli_binary("codex")
        if not codex_bin:
            raise HTTPException(status_code=404, detail="Chưa cài đặt Codex CLI.")
        subprocess.Popen(["osascript", "-e", f'tell application "Terminal" to do script "{codex_bin} login"'])
        return {"ok": True, "message": "Đã mở đăng nhập ChatGPT (Codex CLI)."}
    if req.target == "agy":
        agy_bin = resolve_cli_binary("agy")
        if not agy_bin:
            raise HTTPException(status_code=404, detail="Chưa cài đặt Antigravity CLI.")
        subprocess.Popen(["osascript", "-e", f'tell application "Terminal" to do script "{agy_bin}"'])
        return {"ok": True, "message": "Đã mở đăng nhập Google (Antigravity CLI)."}
    raise HTTPException(status_code=400, detail="Target phải là 'codex' hoặc 'agy'.")


@app.get("/")
def serve_index():
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    html = html.replace("__BRIDGE_TOKEN__", BRIDGE_SESSION_TOKEN)
    return HTMLResponse(html)


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
