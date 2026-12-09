"""Unit & API tests for isolated AI Bridge (TASK-BRIDGE-001)."""

from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from ai_bridge.engine import AIBridgeEngine, build_subscription_env
from ai_bridge.role_context import build_so1_bootstrap_prompt, load_project_snapshot
from ai_bridge.server import app

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_role_context_handover_and_subscription_env_scrubbing() -> None:
    snap = load_project_snapshot(REPO_ROOT)
    assert "tool-AFF-studio" in snap["repository"]
    assert snap["roadmap"]
    assert snap["bug_tracker"]

    prompt = build_so1_bootstrap_prompt(REPO_ROOT, "Kiểm tra nhanh trạng thái")
    assert "SỐ 1" in prompt
    assert "SỐ 2" in prompt
    assert "BOSS" in prompt
    assert "ZERO EXTRA COST" in prompt
    assert "LOCAL FIRST" in prompt

    with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-dummy", "GEMINI_API_KEY": "AIzaDummy"}):
        clean_env = build_subscription_env()
        assert "OPENAI_API_KEY" not in clean_env
        assert "GEMINI_API_KEY" not in clean_env
        assert "GOOGLE_API_KEY" not in clean_env


def test_bridge_engine_single_round_and_controls(tmp_path: Path) -> None:
    # Prepare isolated workspace copy of AI_COLLABORATION
    (tmp_path / "AI_COLLABORATION" / "responses").mkdir(parents=True)
    (tmp_path / "AI_COLLABORATION" / "reviews").mkdir(parents=True)
    (tmp_path / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
    (tmp_path / "AI_COLLABORATION" / "ROADMAP.md").write_text("# Roadmap\n", encoding="utf-8")
    (tmp_path / "AI_COLLABORATION" / "BUG_TRACKER.md").write_text("# Bugs\n", encoding="utf-8")

    eng = AIBridgeEngine(tmp_path)
    st0 = eng.set_directive("Test 1 vòng an toàn")
    assert st0["state"]["directive"] == "Test 1 vòng an toàn"

    with (
        patch.object(eng, "invoke_so1_codex", side_effect=["Mệnh đề test từ SỐ 1", "REVIEW_STATUS: APPROVED\nĐạt yêu cầu."]),
        patch.object(eng, "invoke_so2_agy", return_value="Kết quả kiểm tra thực tế từ SỐ 2"),
    ):
        res = eng.run_single_round_sync()

    assert res["ok"] is True
    assert Path(res["report_path"]).is_file()
    final_st = eng.get_status()["state"]
    assert final_st["status"] == "WAITING_BOSS_APPROVAL"
    assert final_st["round_count"] == 1

    # Emergency stop updates status cleanly
    stop_st = eng.emergency_stop()["state"]
    assert stop_st["status"] == "STOPPED_EMERGENCY"


def test_bridge_control_panel_7_buttons_and_endpoints() -> None:
    with TestClient(app) as client:
        r_idx = client.get("/")
        assert r_idx.status_code == 200
        assert "no-store" in r_idx.headers.get("cache-control", "")
        html = r_idx.text
        for btn in (
            "NHẬP CHỈ ĐẠO",
            "BẮT ĐẦU",
            "TẠM DỪNG",
            "TIẾP TỤC",
            "DỪNG KHẨN CẤP",
            "XEM TIẾN ĐỘ",
            "XEM BÁO CÁO",
        ):
            assert btn in html

        r_h = client.get("/api/bridge/health?check_auth=false")
        assert r_h.status_code == 200
        assert r_h.json()["zero_extra_cost"] is True

        r_s = client.get("/api/bridge/status")
        assert r_s.status_code == 200
        assert "state" in r_s.json()

        r_rep = client.get("/api/bridge/reports")
        assert r_rep.status_code == 200
        assert "collab_reports" in r_rep.json()
