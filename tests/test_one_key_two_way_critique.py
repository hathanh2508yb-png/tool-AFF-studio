"""TASK-024: Lightweight offline tests for two-way critique awareness in ai_bridge/one_key.py."""
from __future__ import annotations

import json
from pathlib import Path

from ai_bridge.one_key import (
    SHARED_REPORT_REL,
    _main,
    inspect_collaboration_state,
    validate_shared_report,
)


def _write_shared(repo: Path, status: str, next_task_id: str, next_action: str) -> None:
    p = repo / SHARED_REPORT_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        "\n".join(
            [
                "# SHARED REPORT — TEST",
                "",
                "- **PROJECT_NAME:** `AFFILI STUDIO (tool-AFF-studio)`",
                "- **LAST_UPDATED:** `2026-12-18T14:00:00+07:00`",
                "- **CURRENT_TASK_ID:** `TASK-024`",
                f"- **CURRENT_STATUS:** `{status}`",
                "- **LAST_REVIEWED_TASK:** `TASK-023`",
                "- **LAST_REVIEWED_COMMIT:** `1b3c225b18786bcb2f53419aa8c2eac7f8db94fa`",
                f"- **NEXT_TASK_ID:** `{next_task_id}`",
                "- **NEXT_TASK_URL:** `NONE`",
                f"- **NEXT_ACTION:** `{next_action}`",
                "- **LATEST_REPORT_1:** `TASK-023 | 2026-12-18T11:30:58+07:00 | 1b3c225b18786bcb2f53419aa8c2eac7f8db94fa | AI_COLLABORATION/responses/TASK-023_RESPONSE.md`",
                "- **LATEST_REPORT_2:** `NONE`",
                "- **LATEST_REPORT_3:** `NONE`",
                "- **COMPLETED_TASK_IDS:** `TASK-023`",
                "- **OPEN_ISSUES:** `NONE`",
                "- **BLOCKERS:** `NONE`",
                "- **COST_STATUS:** `0 VNĐ`",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def test_four_two_way_statuses_and_idempotent_checks(tmp_path: Path, capsys) -> None:
    # 1. PROPOSAL (ROUND 1): SỐ 2 proposes, waiting for SỐ 1
    _write_shared(
        tmp_path,
        "PROPOSAL",
        "NONE",
        "ROUND 1 — SỐ 2 đề xuất chuyển góc top-down; chờ SỐ 1 phản hồi tại AI_COLLABORATION/proposals/P-001.md.",
    )
    _main(["status", "--repo", str(tmp_path)])
    st = json.loads(capsys.readouterr().out)
    assert st["validation_errors"] == []

    _main(["context-so1", "--repo", str(tmp_path)])
    so1_ctx = json.loads(capsys.readouterr().out)
    assert so1_ctx["collaboration_state"]["action"] == "review_proposal"
    assert so1_ctx["collaboration_state"]["needs_response"] is True
    assert so1_ctx["collaboration_state"]["waiting_for"] == "SO1"
    assert so1_ctx["collaboration_state"]["round"] == "ROUND 1"

    # Pressing 2 again while waiting for SỐ 1: idempotent, does not execute or return no_pending_task
    _main(["check-so2", "--repo", str(tmp_path)])
    so2_chk = json.loads(capsys.readouterr().out)
    assert so2_chk["has_pending_task"] is False
    assert so2_chk["action"] == "waiting_for_other_side"
    assert so2_chk["needs_response"] is False
    assert so2_chk["waiting_for"] == "SO1"
    assert "no_pending_task" not in so2_chk["action"]

    # 2. DISCUSSION (ROUND 2): SỐ 1 responds, waiting for SỐ 2
    _write_shared(
        tmp_path,
        "DISCUSSION",
        "NONE",
        "ROUND 2 — SỐ 1 phản hồi điểm vướng về góc máy; chờ SỐ 2 trả lời tại AI_COLLABORATION/proposals/P-001.md.",
    )
    _main(["check-so2", "--repo", str(tmp_path)])
    so2_disc = json.loads(capsys.readouterr().out)
    assert so2_disc["has_pending_task"] is False
    assert so2_disc["action"] == "respond_discussion"
    assert so2_disc["needs_response"] is True
    assert so2_disc["waiting_for"] == "SO2"
    assert so2_disc["round"] == "ROUND 2"

    # 3. AGREED: states agreed next step, does NOT auto-execute without formal task
    _write_shared(
        tmp_path,
        "AGREED",
        "NONE",
        "Hai bên thống nhất dùng góc top-down. Chờ SỐ 1 giao TASK-025 chính thức.",
    )
    _main(["check-so2", "--repo", str(tmp_path)])
    so2_agreed = json.loads(capsys.readouterr().out)
    assert so2_agreed["has_pending_task"] is False
    assert so2_agreed["action"] == "agreed_next_step"
    assert "AGREED" in so2_agreed["message"]

    # 4. NEED_BOSS_DECISION: stops cleanly and presents both options to BOSS
    _write_shared(
        tmp_path,
        "NEED_BOSS_DECISION",
        "NONE",
        "Sau ROUND 2 vẫn bất đồng: Phương án A (Ingredients top-down) vs Phương án B (Frames-to-Video). Trình BOSS chọn.",
    )
    _main(["check-so2", "--repo", str(tmp_path)])
    so2_boss = json.loads(capsys.readouterr().out)
    assert so2_boss["has_pending_task"] is False
    assert so2_boss["action"] == "need_boss_decision"
    assert so2_boss["waiting_for"] == "BOSS"
    assert "BOSS" in so2_boss["message"]

    # 5. Normal task flow remains unchanged
    _write_shared(tmp_path, "TASK_PUSHED", "TASK-025", "SỐ 2 thực hiện TASK-025.")
    _main(["check-so2", "--repo", str(tmp_path)])
    so2_norm = json.loads(capsys.readouterr().out)
    assert so2_norm["has_pending_task"] is True
    assert so2_norm["next_task_id"] == "TASK-025"
    assert inspect_collaboration_state({"CURRENT_STATUS": "TASK_PUSHED"}, "SO2") is None
