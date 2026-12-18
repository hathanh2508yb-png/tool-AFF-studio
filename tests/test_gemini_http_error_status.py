"""TASK-021: Focused offline tests for safe Gemini HTTP error code capture and Step 2 notice."""
from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from typing import Any

import httpx
from fastapi.testclient import TestClient
from PIL import Image

from app import db, main, providers


def _png_bytes(color: str = "brown") -> bytes:
    buf = BytesIO()
    Image.new("RGB", (64, 64), color).save(buf, format="PNG")
    return buf.getvalue()


def _setup_client(tmp_path: Path, monkeypatch) -> TestClient:
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()
    return TestClient(main.app)


def _create_lip_project(client: TestClient) -> str:
    proj = client.post(
        "/api/projects",
        json={
            "name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
            "brand_name": "3CE",
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "aspect_ratio": "9:16",
            "flow_model": "veo3_lite",
            "product_price_vnd": 249000,
        },
    ).json()
    pid = proj["id"]
    client.post(
        f"/api/projects/{pid}/upload-products",
        files=[("files", ("ref1.png", _png_bytes("brown"), "image/png"))],
    ).raise_for_status()
    return pid


def test_gemini_http_403_and_429_saved_reopened_no_retry_no_secret_leak(tmp_path: Path, monkeypatch) -> None:
    client = _setup_client(tmp_path, monkeypatch)
    dummy_hdr = "placeholder-header-val-403"
    client.put("/api/settings", json={"gemini_api_key": dummy_hdr, "gemini_model": "gemini-3.5-flash-lite"}).raise_for_status()

    for status_code in (403, 429):
        pid = _create_lip_project(client)
        calls: list[dict[str, Any]] = []

        class _FakeAsyncClient:
            def __init__(self, *args, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                return False

            async def post(self, url: str, headers: dict[str, str] | None = None, json: Any = None):
                calls.append({"url": url, "headers": headers or {}})
                req = httpx.Request("POST", url)
                return httpx.Response(
                    status_code,
                    request=req,
                    text=f"raw-error-body-{dummy_hdr}-do-not-leak",
                )

        monkeypatch.setattr(providers.httpx, "AsyncClient", _FakeAsyncClient)
        res = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": False})
        assert res.status_code == 200, res.text
        planned = res.json()

        # Exactly 1 call (no retry), key sent in header only (never in URL)
        assert len(calls) == 1
        assert "?key=" not in calls[0]["url"]
        assert dummy_hdr not in calls[0]["url"]
        assert calls[0]["headers"].get("x-goog-api-key") == dummy_hdr

        expected_source = f"offline_fallback (HTTP {status_code})"
        assert planned["script"]["planner_source"] == expected_source

        # Reopen from SQLite -> exact same planner_source, zero secret/URL/body leak
        reopened = client.get(f"/api/projects/{pid}").json()
        assert reopened["script"]["planner_source"] == expected_source
        dumped = json.dumps(reopened, ensure_ascii=False)
        assert dummy_hdr not in dumped
        assert "raw-error-body" not in dumped
        assert "generativelanguage.googleapis.com" not in dumped


def test_gemini_legacy_http_status_error_and_success_branch(tmp_path: Path, monkeypatch) -> None:
    client = _setup_client(tmp_path, monkeypatch)
    dummy_hdr = "placeholder-header-val-200"
    client.put("/api/settings", json={"gemini_api_key": dummy_hdr, "gemini_model": "gemini-3.5-flash-lite"}).raise_for_status()

    # 1. Legacy record with "offline_fallback (HTTPStatusError)" reopens cleanly
    pid_legacy = _create_lip_project(client)
    client.post(f"/api/projects/{pid_legacy}/generate-plan", json={"offline_only": True}).raise_for_status()
    proj_legacy = db.get_project(pid_legacy)
    assert proj_legacy is not None
    sc_legacy = dict(proj_legacy["script"])
    sc_legacy["planner_source"] = "offline_fallback (HTTPStatusError)"
    db.update_project(pid_legacy, {"script": sc_legacy})
    reopened_legacy = client.get(f"/api/projects/{pid_legacy}").json()
    assert reopened_legacy["script"]["planner_source"] == "offline_fallback (HTTPStatusError)"

    # 2. Success branch sends x-goog-api-key header and returns gemini_photo:*
    pid_ok = _create_lip_project(client)
    calls: list[dict[str, Any]] = []

    class _FakeOkClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, url: str, headers: dict[str, str] | None = None, json: Any = None):
            calls.append({"url": url, "headers": headers or {}})
            req = httpx.Request("POST", url)
            body = {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": '{"visible":true,"appearance":"matte warm beige tube with smooth oval doe-foot tip","opening":"Đây là đầu cọ của thỏi son này.","action":"Mình quẹt thử một nét nhé.","result":"Một lớp lên màu thế này."}'
                                }
                            ]
                        }
                    }
                ]
            }
            return httpx.Response(200, request=req, json=body)

    monkeypatch.setattr(providers.httpx, "AsyncClient", _FakeOkClient)
    res_ok = client.post(f"/api/projects/{pid_ok}/generate-plan", json={"offline_only": False})
    assert res_ok.status_code == 200, res_ok.text
    assert len(calls) == 1
    assert "?key=" not in calls[0]["url"]
    assert calls[0]["headers"].get("x-goog-api-key") == dummy_hdr
    assert res_ok.json()["script"]["planner_source"].startswith("gemini_photo:")


def test_step2_planner_banner_markup_and_safe_text_content() -> None:
    html = Path("static/index.html").read_text(encoding="utf-8")
    js = Path("static/app.js").read_text(encoding="utf-8")
    assert 'id="plannerStatusBanner"' in html
    assert html.index('id="plannerStatusBanner"') < html.index('id="scenesStep2"')
    assert "function formatPlannerSourceNotice(" in js
    assert "plannerBanner.textContent = notice;" in js
    assert "Gemini lỗi HTTP ${code}. Kịch bản đang dùng mẫu dự phòng." in js
    assert "Gemini gặp lỗi HTTP. Bản cũ chưa lưu mã lỗi." in js


def test_saved_legacy_model_discovers_before_sending_two_photos(tmp_path: Path, monkeypatch):
    client = _setup_client(tmp_path, monkeypatch)
    key = "dummy-for-local-test"
    client.put("/api/settings", json={"gemini_api_key": key, "gemini_model": "gemini-2.5-flash"}).raise_for_status()
    pid = _create_lip_project(client)
    path = "/api/projects/" + pid
    client.post(path + "/upload-products", files=[
        ("files", ("ref2.png", _png_bytes("red"), "image/png"))
    ]).raise_for_status()

    def model(name, method="generateContent"):
        return {"name": "models/" + name, "supportedGenerationMethods": [method]}

    calls = []
    pages = []
    expected_model = "gemini-3.5-flash-lite"
    generation_status = 200

    class FakeGemini:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, headers, params):
            assert url == providers.GEMINI_BASE
            assert headers == {"x-goog-api-key": key}
            assert set(params) <= {"pageSize", "pageToken"}
            calls.append(("GET", params.get("pageToken", "")))
            code, page = pages.pop(0)
            return httpx.Response(code, request=httpx.Request("GET", url), json=page)

        async def post(self, url, headers, json):
            calls.append(("POST", url))
            assert url == f"{providers.GEMINI_BASE}/{expected_model}:generateContent"
            assert headers == {"x-goog-api-key": key}
            assert len(json["contents"][0]["parts"]) == 3
            assert json["generationConfig"] == {"responseMimeType": "application/json"}
            text = ('{"visible":true,"appearance":"rigid red cylinder with soft tapered lip tip",'
                    '"opening":"Đầu cọ hơi vát này.","action":"Mình quẹt một nét nhé.",'
                    '"result":"Một lớp trên tay đây."}')
            return httpx.Response(generation_status, request=httpx.Request("POST", url),
                                  json={"candidates": [{"content": {"parts": [{"text": text}]}}]})

    monkeypatch.setattr(providers.httpx, "AsyncClient", FakeGemini)

    def check(expected, verbs, offline=False):
        calls.clear()
        client.post(path + "/generate-plan", json={"offline_only": offline}).raise_for_status()
        saved = client.get(path).raise_for_status().json()
        assert [x[0] for x in calls] == verbs
        assert saved["script"]["planner_source"] == expected
        assert key not in str(saved)

    check("offline_template", [], offline=True)
    pages.append((200, {"models": [model("gemini-3.1-flash-lite"), model(expected_model)]}))
    check("gemini_photo:" + expected_model, ["GET", "POST"])
    expected_model = "gemini-3.1-flash-lite"
    pages.extend([(200, {"models": [model("gemini-3.5-flash-lite", "embedContent")], "nextPageToken": "page2"}),
                  (200, {"models": [model(expected_model)]})])
    check("gemini_photo:" + expected_model, ["GET", "GET", "POST"])
    assert calls[1] == ("GET", "page2")
    pages.append((200, {"models": [model("unverified"), model("gemini-2.5-flash")]}))
    check("offline_fallback (no compatible model)", ["GET"])
    pages.append((403, {"error": key}))
    check("offline_fallback (models HTTP 403)", ["GET"])
    generation_status = 404
    pages.append((200, {"models": [model(expected_model)]}))
    check("offline_fallback (HTTP 404 " + expected_model + ")", ["GET", "POST"])
    assert not pages
