"""Builds role handover context for SỐ 1 (Codex) and SỐ 2 (Antigravity) from AI_COLLABORATION docs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _safe_read(path: Path, max_chars: int = 3500) -> str:
    if not path.is_file():
        return "(file chưa tồn tại)"
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return "(không đọc được file)"
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n... [rút gọn để tiết kiệm quota]"


def load_project_snapshot(repo_root: Path) -> dict[str, Any]:
    """Read key governance files & latest status/response without personal home paths."""
    collab = repo_root / "AI_COLLABORATION"
    status_path = collab / "CURRENT_STATUS.json"
    status_obj: dict[str, Any] = {}
    if status_path.is_file():
        try:
            status_obj = json.loads(status_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            status_obj = {}

    responses = sorted((collab / "responses").glob("*_RESPONSE.md")) if (collab / "responses").is_dir() else []
    latest_resp = responses[-1] if responses else None
    reviews = sorted((collab / "reviews").glob("*_REVIEW.md")) if (collab / "reviews").is_dir() else []
    latest_rev = reviews[-1] if reviews else None

    return {
        "repository": status_obj.get("repository", "https://github.com/hathanh2508yb-png/tool-AFF-studio"),
        "active_task": status_obj.get("active_task", "TASK-000A"),
        "status": status_obj.get("status", "UNKNOWN"),
        "branch": status_obj.get("branch", "main"),
        "agents_md": _safe_read(repo_root / "AGENTS.md", 2500),
        "project_rules": _safe_read(collab / "PROJECT_RULES.md", 2200),
        "roadmap": _safe_read(collab / "ROADMAP.md", 1600),
        "bug_tracker": _safe_read(collab / "BUG_TRACKER.md", 1800),
        "latest_response_name": latest_resp.name if latest_resp else "",
        "latest_response_excerpt": _safe_read(latest_resp, 2200) if latest_resp else "",
        "latest_review_name": latest_rev.name if latest_rev else "",
        "latest_review_excerpt": _safe_read(latest_rev, 1600) if latest_rev else "",
    }


def build_so1_bootstrap_prompt(repo_root: Path, boss_directive: str) -> str:
    """Create a concise, quota-friendly prompt briefing Codex CLI to act as SỐ 1."""
    snap = load_project_snapshot(repo_root)
    directive = (boss_directive or "").strip() or "Kiểm tra nhanh tình trạng dự án và giao 1 mệnh đề kiểm tra an toàn cho SỐ 2."
    return (
        "BẠN LÀ SỐ 1 (Chief Architect, Technical Director, Task Designer & QA) của dự án tool-AFF-studio.\n"
        "Chủ sở hữu dự án là BOSS. Kỹ sư thực thi là SỐ 2 (Antigravity).\n"
        "Nguyên tắc bất biến: LOCAL FIRST, ZERO EXTRA COST, MACBOOK M2, CỐC CỐC, GEMINI 135K; "
        "không sửa app chính nếu chưa có lệnh, không merge vào main, không mua thêm API/credit.\n\n"
        f"Trạng thái hiện tại ({snap['active_task']} = {snap['status']}, nhánh {snap['branch']}):\n"
        f"--- ROADMAP ---\n{snap['roadmap']}\n\n"
        f"--- BUG_TRACKER ---\n{snap['bug_tracker']}\n\n"
        f"--- CHỈ ĐẠO MỚI CỦA BOSS ---\n{directive}\n\n"
        "YÊU CẦU ĐẦU RA CHO VÒNG NÀY (ngắn gọn, rõ ràng bằng tiếng Việt):\n"
        "1. Xác nhận đã nắm đầy đủ vai trò SỐ 1 & lịch sử dự án tool-AFF-studio.\n"
        "2. Phát hành 1 nhiệm vụ cụ thể, phạm vi an toàn (read-only/không phá hỏng code đang chạy) để giao cho SỐ 2 thực hiện và phản hồi lại.\n"
    )


def build_so2_execution_prompt(boss_directive: str, so1_assignment: str) -> str:
    """Build the execution prompt for SỐ 2 (Antigravity CLI) strictly respecting BOSS rules."""
    return (
        "BẠN LÀ SỐ 2 (Antigravity — Lead Software Engineer) của dự án tool-AFF-studio.\n"
        "Nguyên tắc bắt buộc: LOCAL FIRST, ZERO EXTRA COST (0 VNĐ), KHÔNG gọi API trả phí, KHÔNG tự merge vào main, "
        "KHÔNG làm hỏng ứng dụng AFFILI Studio đang chạy.\n\n"
        f"Chỉ đạo của BOSS: {boss_directive.strip()}\n\n"
        f"Mệnh đề từ SỐ 1 giao cho bạn:\n{so1_assignment.strip()}\n\n"
        "Hãy kiểm tra trực tiếp repository hiện tại và trả lời ngắn gọn, trung thực bằng tiếng Việt gồm: "
        "(1) Kết quả kiểm tra thực tế, (2) Bằng chứng file/trạng thái quan sát được, (3) Đề xuất bước tiếp theo.\n"
    )


def build_so1_review_prompt(boss_directive: str, so1_assignment: str, so2_result: str) -> str:
    """Build the QA verification prompt for SỐ 1 (Codex CLI) after SỐ 2 finishes."""
    return (
        "BẠN LÀ SỐ 1 (Chief Architect & QA) của dự án tool-AFF-studio.\n"
        f"Chỉ đạo ban đầu của BOSS: {boss_directive.strip()}\n\n"
        f"Mệnh đề bạn đã giao cho SỐ 2:\n{so1_assignment.strip()}\n\n"
        f"Kết quả SỐ 2 vừa trả về:\n{so2_result.strip()}\n\n"
        "Hãy kiểm định ngắn gọn bằng tiếng Việt theo đúng 3 mục:\n"
        "- REVIEW_STATUS: `APPROVED` hoặc `CHANGES_REQUESTED`\n"
        "- Nhận xét kiểm định\n"
        "- Đề xuất nhiệm vụ tiếp theo để xin phê duyệt của BOSS trước khi chạy tự động tiếp.\n"
    )
