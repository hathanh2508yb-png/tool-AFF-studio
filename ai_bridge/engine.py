"""Zero-cost local AI Bridge orchestrating SỐ 1 (Codex CLI) and SỐ 2 (Antigravity CLI)."""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import threading
import uuid
from pathlib import Path
from typing import Any

from ai_bridge.role_context import (
    build_so1_bootstrap_prompt,
    build_so1_review_prompt,
    build_so2_execution_prompt,
)

# Scrub raw developer API key env vars so CLIs always run under BOSS's existing ChatGPT & Google AI subscriptions
SCRUBBED_API_ENV_KEYS: tuple[str, ...] = (
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "ANTHROPIC_API_KEY",
)

BRIDGE_STATES: tuple[str, ...] = (
    "IDLE",
    "RUNNING",
    "PAUSED",
    "STOPPED_EMERGENCY",
    "WAITING_BOSS_APPROVAL",
    "COMPLETED_ROUND",
    "ERROR",
)


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def resolve_cli_binary(name: str) -> str:
    """Locate official CLI binary (preferring bundled ChatGPT.app Codex runtime) without Homebrew."""
    if name == "codex":
        bundled = Path("/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex")
        if bundled.is_file() and os.access(bundled, os.X_OK):
            return str(bundled)
    found = shutil.which(name)
    if found:
        return found
    candidate = Path.home() / ".local" / "bin" / name
    if candidate.is_file() and os.access(candidate, os.X_OK):
        return str(candidate)
    return ""


def build_subscription_env() -> dict[str, str]:
    """Return environment preserving subscription auth while scrubbing paid per-token API keys."""
    env = dict(os.environ)
    for k in SCRUBBED_API_ENV_KEYS:
        env.pop(k, None)
    local_bin = str(Path.home() / ".local" / "bin")
    cur_path = env.get("PATH", "")
    if local_bin not in cur_path.split(":"):
        env["PATH"] = f"{local_bin}:{cur_path}" if cur_path else local_bin
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env


def check_cli_health(check_auth: bool = False) -> dict[str, Any]:
    """Inspect whether codex and agy binaries are installed and optionally probe auth."""
    env = build_subscription_env()
    codex_bin = resolve_cli_binary("codex")
    agy_bin = resolve_cli_binary("agy")

    codex_info: dict[str, Any] = {"installed": bool(codex_bin), "path": codex_bin, "version": "", "auth_status": "unknown"}
    agy_info: dict[str, Any] = {"installed": bool(agy_bin), "path": agy_bin, "version": "", "auth_status": "unknown"}

    if codex_bin:
        v = subprocess.run([codex_bin, "--version"], env=env, capture_output=True, text=True, timeout=10, check=False)
        codex_info["version"] = (v.stdout or v.stderr).strip()
        if check_auth:
            st = subprocess.run([codex_bin, "login", "status"], env=env, capture_output=True, text=True, timeout=10, check=False)
            out = (st.stdout or st.stderr).strip()
            codex_info["auth_status"] = out or ("logged_in" if st.returncode == 0 else "login_required")
            codex_info["authenticated"] = st.returncode == 0

    if agy_bin:
        v = subprocess.run([agy_bin, "--version"], env=env, capture_output=True, text=True, timeout=10, check=False)
        agy_info["version"] = (v.stdout or v.stderr).strip()
        if check_auth:
            st = subprocess.run([agy_bin, "usage"], env=env, capture_output=True, text=True, timeout=20, check=False)
            out = (st.stdout or st.stderr).strip()
            agy_info["authenticated"] = st.returncode == 0 and ("Quota:" in out or "Remaining" in out)
            agy_info["auth_status"] = "Signed in (Google AI quota active)" if agy_info["authenticated"] else (out or "login_required")

    return {"codex": codex_info, "agy": agy_info, "zero_extra_cost": True}


class AIBridgeEngine:
    """Thread-safe controller managing 1-round AI Bridge runs with Pause/Resume/Emergency-Stop."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self.data_dir = self.repo_root / "data"
        self.runs_dir = self.data_dir / "bridge_runs"
        self.state_path = self.data_dir / "bridge_state.json"
        self.log_path = self.data_dir / "bridge_logs.jsonl"

        self._lock = threading.Lock()
        self._pause_event = threading.Event()
        self._pause_event.set()  # set = not paused
        self._stop_event = threading.Event()
        self._active_proc: subprocess.Popen[str] | None = None
        self._worker_thread: threading.Thread | None = None

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self._state = self._load_state()

    def _default_state(self) -> dict[str, Any]:
        return {
            "status": "IDLE",
            "round_count": 0,
            "max_rounds": 1,
            "current_step": "Sẵn sàng chờ chỉ đạo từ BOSS",
            "directive": "Kiểm tra nhanh trạng thái dự án tool-AFF-studio và chạy thử 1 vòng phối hợp an toàn giữa SỐ 1 và SỐ 2.",
            "last_run_id": "",
            "last_report_path": "",
            "last_error": "",
            "updated_at": _now_iso(),
        }

    def _load_state(self) -> dict[str, Any]:
        if self.state_path.is_file():
            try:
                loaded = json.loads(self.state_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    base = self._default_state()
                    base.update(loaded)
                    # Normalize interrupted RUNNING state on fresh boot
                    if base.get("status") in ("RUNNING", "PAUSED"):
                        base["status"] = "IDLE"
                        base["current_step"] = "Sẵn sàng chạy vòng mới"
                    return base
            except (OSError, ValueError):
                pass
        st = self._default_state()
        self._save_state_unlocked(st)
        return st

    def _save_state_unlocked(self, st: dict[str, Any]) -> None:
        st["updated_at"] = _now_iso()
        self.state_path.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")

    def _append_log(self, level: str, message: str, actor: str = "BRIDGE") -> None:
        entry = {"ts": _now_iso(), "actor": actor, "level": level, "message": message}
        try:
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def get_status(self) -> dict[str, Any]:
        with self._lock:
            st = dict(self._state)
        logs: list[dict[str, str]] = []
        if self.log_path.is_file():
            try:
                lines = self.log_path.read_text(encoding="utf-8").splitlines()[-60:]
                logs = [json.loads(line) for line in lines if line.strip()]
            except (OSError, ValueError):
                logs = []
        return {"state": st, "logs": logs}

    def set_directive(self, directive: str) -> dict[str, Any]:
        clean = (directive or "").strip()
        if not clean:
            raise ValueError("Chỉ đạo không được để trống.")
        with self._lock:
            self._state["directive"] = clean
            self._save_state_unlocked(self._state)
        self._append_log("INFO", f"BOSS đã cập nhật chỉ đạo mới: {clean[:140]}", actor="BOSS")
        return self.get_status()

    def pause(self) -> dict[str, Any]:
        with self._lock:
            if self._state["status"] == "RUNNING":
                self._pause_event.clear()
                self._state["status"] = "PAUSED"
                self._state["current_step"] = "Đã tạm dừng theo lệnh BOSS — bấm TIẾP TỤC để chạy tiếp"
                self._save_state_unlocked(self._state)
                self._append_log("WARN", "BOSS bấm TẠM DỪNG.", actor="BOSS")
        return self.get_status()

    def resume(self) -> dict[str, Any]:
        with self._lock:
            if self._state["status"] == "PAUSED":
                self._state["status"] = "RUNNING"
                self._state["current_step"] = "Đang tiếp tục phiên làm việc..."
                self._save_state_unlocked(self._state)
                self._pause_event.set()
                self._append_log("INFO", "BOSS bấm TIẾP TỤC.", actor="BOSS")
        return self.get_status()

    def emergency_stop(self) -> dict[str, Any]:
        self._stop_event.set()
        self._pause_event.set()
        with self._lock:
            proc = self._active_proc
            if proc and proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=3)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
            self._active_proc = None
            self._state["status"] = "STOPPED_EMERGENCY"
            self._state["current_step"] = "ĐÃ DỪNG KHẨN CẤP — mọi tiến trình AI đã bị ngắt an toàn"
            self._save_state_unlocked(self._state)
        self._append_log("ERROR", "BOSS kích hoạt DỪNG KHẨN CẤP!", actor="BOSS")
        return self.get_status()

    def _check_pause_or_stop(self) -> None:
        while not self._pause_event.is_set():
            if self._stop_event.is_set():
                raise InterruptedError("Dừng khẩn cấp theo lệnh BOSS.")
            self._pause_event.wait(timeout=0.3)
        if self._stop_event.is_set():
            raise InterruptedError("Dừng khẩn cấp theo lệnh BOSS.")

    def _run_subprocess(self, cmd: list[str], timeout_sec: int = 180) -> tuple[int, str, str]:
        env = build_subscription_env()
        proc = subprocess.Popen(
            cmd,
            cwd=str(self.repo_root),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        with self._lock:
            self._active_proc = proc
        try:
            stdout, stderr = proc.communicate(timeout=timeout_sec)
            return proc.returncode, stdout or "", stderr or ""
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            raise TimeoutError(f"Quá thời gian chờ ({timeout_sec}s): {' '.join(cmd[:3])}")
        finally:
            with self._lock:
                self._active_proc = None

    def invoke_so1_codex(self, prompt: str, out_file: Path, timeout_sec: int = 180) -> str:
        codex_bin = resolve_cli_binary("codex")
        if not codex_bin:
            raise FileNotFoundError("Chưa tìm thấy Codex CLI (codex).")
        out_file.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            codex_bin,
            "exec",
            "-s",
            "read-only",
            "-C",
            str(self.repo_root),
            "-o",
            str(out_file),
            "--ephemeral",
            prompt,
        ]
        rc, stdout, stderr = self._run_subprocess(cmd, timeout_sec=timeout_sec)
        text = out_file.read_text(encoding="utf-8", errors="ignore").strip() if out_file.is_file() else ""
        if not text:
            text = stdout.strip()
        if rc != 0 and not text:
            raise RuntimeError(f"Codex CLI lỗi (code {rc}): {stderr.strip()[:400]}")
        return text

    def invoke_so2_agy(self, prompt: str, timeout_sec: int = 180) -> str:
        agy_bin = resolve_cli_binary("agy")
        if not agy_bin:
            raise FileNotFoundError("Chưa tìm thấy Antigravity CLI (agy).")
        cmd = [
            agy_bin,
            "-p",
            prompt,
            "--sandbox",
            "--output-format",
            "text",
            "--disable-slash-commands",
        ]
        rc, stdout, stderr = self._run_subprocess(cmd, timeout_sec=timeout_sec)
        text = stdout.strip()
        if rc != 0 and not text:
            raise RuntimeError(f"Antigravity CLI lỗi (code {rc}): {stderr.strip()[:400]}")
        return text

    def run_single_round_sync(self, directive_override: str = "") -> dict[str, Any]:
        """Run exactly 1 bounded round: SỐ 1 assigns -> SỐ 2 executes -> SỐ 1 reviews -> wait BOSS."""
        run_id = dt.datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]
        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

        with self._lock:
            directive = (directive_override or self._state["directive"]).strip()
            self._stop_event.clear()
            self._pause_event.set()
            self._state["status"] = "RUNNING"
            self._state["directive"] = directive
            self._state["last_error"] = ""
            self._state["last_run_id"] = run_id
            self._state["current_step"] = "Bước 1/3: Đang gọi SỐ 1 (Codex CLI) tiếp nhận bối cảnh & ra mệnh đề..."
            self._save_state_unlocked(self._state)

        self._append_log("INFO", f"Bắt đầu vòng giao tiếp #{run_id} (giới hạn an toàn 1 vòng).", actor="BRIDGE")

        try:
            self._check_pause_or_stop()
            p1 = build_so1_bootstrap_prompt(self.repo_root, directive)
            so1_out = self.invoke_so1_codex(p1, run_dir / "step1_so1_assignment.txt")
            self._append_log("INFO", "SỐ 1 (Codex) đã giao mệnh đề xong.", actor="SỐ 1")

            self._check_pause_or_stop()
            with self._lock:
                self._state["current_step"] = "Bước 2/3: Đang gọi SỐ 2 (Antigravity CLI) kiểm tra & trả lời mệnh đề..."
                self._save_state_unlocked(self._state)
            p2 = build_so2_execution_prompt(directive, so1_out)
            so2_out = self.invoke_so2_agy(p2)
            (run_dir / "step2_so2_response.txt").write_text(so2_out, encoding="utf-8")
            self._append_log("INFO", "SỐ 2 (Antigravity CLI) đã hoàn tất phản hồi.", actor="SỐ 2")

            self._check_pause_or_stop()
            with self._lock:
                self._state["current_step"] = "Bước 3/3: Đang gọi SỐ 1 (Codex CLI) kiểm định kết quả của SỐ 2..."
                self._save_state_unlocked(self._state)
            p3 = build_so1_review_prompt(directive, so1_out, so2_out)
            so1_review = self.invoke_so1_codex(p3, run_dir / "step3_so1_review.txt")
            self._append_log("INFO", "SỐ 1 (Codex) đã nghiệm thu vòng giao tiếp.", actor="SỐ 1")

            report_md = (
                f"# BÁO CÁO VÒNG GIAO TIẾP AI BRIDGE (`{run_id}`)\n\n"
                f"- **Thời điểm:** `{_now_iso()}`\n"
                f"- **Chi phí phát sinh:** `0 VNĐ` (dùng gói ChatGPT + Google Gemini 135k sẵn có)\n"
                f"- **Chỉ đạo của BOSS:** {directive}\n\n"
                f"## 1. Mệnh đề từ SỐ 1 (Codex CLI)\n{so1_out}\n\n"
                f"## 2. Kết quả từ SỐ 2 (Antigravity CLI)\n{so2_out}\n\n"
                f"## 3. Kiểm định của SỐ 1 (Codex CLI)\n{so1_review}\n\n"
                "---\n"
                "*Trạng thái an toàn: Đã hoàn tất đúng 1 vòng thử nghiệm và đang chờ BOSS duyệt trước khi chạy vòng tiếp theo.*\n"
            )
            report_path = run_dir / "ROUND_REPORT.md"
            report_path.write_text(report_md, encoding="utf-8")

            with self._lock:
                self._state["status"] = "WAITING_BOSS_APPROVAL"
                self._state["round_count"] = int(self._state.get("round_count", 0)) + 1
                self._state["last_report_path"] = str(report_path.relative_to(self.repo_root))
                self._state["current_step"] = "Đã xong 1 vòng giao tiếp — đang chờ BOSS xem báo cáo & phê duyệt"
                self._save_state_unlocked(self._state)

            self._append_log("INFO", "Hoàn tất 1 vòng giao tiếp SỐ 1 ↔ SỐ 2 (chờ BOSS duyệt).", actor="BRIDGE")
            return {
                "ok": True,
                "run_id": run_id,
                "report_path": str(report_path),
                "so1_assignment": so1_out,
                "so2_response": so2_out,
                "so1_review": so1_review,
            }
        except InterruptedError as exc:
            self._append_log("WARN", str(exc), actor="BRIDGE")
            return {"ok": False, "run_id": run_id, "error": str(exc)}
        except Exception as exc:
            with self._lock:
                self._state["status"] = "ERROR"
                self._state["last_error"] = str(exc)
                self._state["current_step"] = f"Gặp lỗi: {str(exc)[:160]}"
                self._save_state_unlocked(self._state)
            self._append_log("ERROR", f"Lỗi vòng chạy #{run_id}: {exc}", actor="BRIDGE")
            return {"ok": False, "run_id": run_id, "error": str(exc)}

    def start_background(self, directive_override: str = "") -> dict[str, Any]:
        with self._lock:
            if self._state["status"] in ("RUNNING", "PAUSED") and self._worker_thread and self._worker_thread.is_alive():
                raise RuntimeError("Đang có một vòng giao tiếp chạy dở. Bấm TẠM DỪNG hoặc DỪNG KHẨN CẤP trước.")
            self._worker_thread = threading.Thread(
                target=self.run_single_round_sync,
                args=(directive_override,),
                daemon=True,
            )
            self._worker_thread.start()
        return self.get_status()

    def get_reports(self) -> dict[str, Any]:
        """Collect latest AI Bridge round reports and AI_COLLABORATION handover reports."""
        bridge_reports: list[dict[str, str]] = []
        if self.runs_dir.is_dir():
            for rep in sorted(self.runs_dir.glob("*/ROUND_REPORT.md"), reverse=True)[:5]:
                bridge_reports.append(
                    {
                        "name": rep.parent.name,
                        "path": str(rep.relative_to(self.repo_root)),
                        "content": rep.read_text(encoding="utf-8", errors="ignore"),
                    }
                )

        collab_reports: list[dict[str, str]] = []
        resp_dir = self.repo_root / "AI_COLLABORATION" / "responses"
        if resp_dir.is_dir():
            for rep in sorted(resp_dir.glob("*_RESPONSE.md"), reverse=True)[:5]:
                collab_reports.append(
                    {
                        "name": rep.name,
                        "path": str(rep.relative_to(self.repo_root)),
                        "content": rep.read_text(encoding="utf-8", errors="ignore"),
                    }
                )

        current_status: dict[str, Any] = {}
        cs_path = self.repo_root / "AI_COLLABORATION" / "CURRENT_STATUS.json"
        if cs_path.is_file():
            try:
                current_status = json.loads(cs_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                current_status = {}

        return {
            "current_status": current_status,
            "bridge_reports": bridge_reports,
            "collab_reports": collab_reports,
        }
