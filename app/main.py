"""AffiliStudio v2.0 FastAPI server (binds strictly to 127.0.0.1)."""

from __future__ import annotations

import hashlib
import json
import shutil
import threading
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import db
from app.intelligence import (
    CATEGORIES,
    CLIP_REVIEW_CHECKLIST,
    COST_TIERS,
    DEFAULT_VOICE_STYLE,
    FLOW_COST_GUIDANCE_VI,
    FLOW_MODELS,
    FLOW_WORKFLOW_MODES,
    POV_SETTINGS,
    REFERENCE_ASSET_ROLES,
    SCENE_PROGRESSIONS,
    THEME_VISUALS,
    VOICE_STYLES,
    _build_plan_speech_metrics,
    _detect_effective_category,
    _extract_dialogue_line,
    build_continuity_lock_block,
    build_cost_estimate,
    build_flow_cost_guidance_vi,
    calculate_win_index,
    check_tiktok_vn_compliance,
    get_primary_anchor_path,
    get_voice_profile,
    load_rules,
    normalize_continuity_profile,
    resolve_scene_action_specs,
    validate_flow_prompt_against_voice,
    validate_project_flow_prompts,
)
from app.providers import (
    RunwareClient,
    generate_plan_with_gemini,
    search_pexels_vertical_videos,
    synthesize_voiceover_edge_tts,
)
from app.video_engine import (
    compute_quantized_timeline,
    create_ken_burns_clip,
    create_reverse_clip,
    create_smoke_brand_outro,
    ensure_default_bgm,
    extract_last_frame,
    inspect_media_exact,
    normalize_and_upscale_clip,
    probe_video_info,
    stitch_final_video,
    validate_voiceover_for_timeline,
    write_srt_and_posting_pack,
)

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    ensure_default_bgm()
    yield


app = FastAPI(title="AffiliStudio", version="2.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8788", "http://localhost:8788"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def disable_static_cache(request: Request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


class SettingsUpdate(BaseModel):
    runware_api_key: str | None = None
    gemini_api_key: str | None = None
    fal_api_key: str | None = None
    pexels_api_key: str | None = None
    usd_vnd_rate: int | None = None
    runware_image_model: str | None = None
    runware_video_model_lite: str | None = None
    runware_video_model_standard: str | None = None
    runware_video_model_720p: str | None = None
    gemini_model: str | None = None


class WinIndexRequest(BaseModel):
    price_vnd: int = Field(ge=1000)
    commission_pct: float = Field(default=12.0, ge=0.0, le=80.0)
    pain_point_score: int = Field(default=8, ge=1, le=10)
    visual_score: int = Field(default=8, ge=1, le=10)
    shop_rating: float = Field(default=4.9, ge=1.0, le=5.0)
    competition_score: int = Field(default=7, ge=1, le=10)
    est_video_cost_vnd: int = Field(default=0, ge=0)


class ComplianceRequest(BaseModel):
    text: str = ""


class CostEstimateRequest(BaseModel):
    mode: str = "google_flow_135k"
    cost_tier: str = "google_flow_135k"
    usd_vnd_rate: int | None = None


class ProjectCreateRequest(BaseModel):
    name: str = "Bánh Trung Thu Khoai Môn Mochi Trứng Muối"
    brand_name: str = "LocalBrand"
    category: str = "food"
    pov_setting: str = "auto"
    voice_style: str = DEFAULT_VOICE_STYLE
    scene_count: int = 3
    clip_duration_sec: int = 8
    aspect_ratio: str = "9:16"
    flow_model: str = "omni_flash"
    mode: str = "google_flow_135k"
    cost_tier: str = "google_flow_135k"
    product_price_vnd: int = Field(default=0, ge=0)
    commission_pct: float = 12.0
    theme_color: str = "sky"
    props_text: str = ""
    deal_text: str = ""
    win_index: dict[str, Any] = Field(default_factory=dict)
    continuity_profile: dict[str, Any] = Field(default_factory=dict)


class ProjectUpdateRequest(BaseModel):
    name: str | None = None
    brand_name: str | None = None
    category: str | None = None
    pov_setting: str | None = None
    voice_style: str | None = None
    scene_count: int | None = None
    clip_duration_sec: int | None = None
    aspect_ratio: str | None = None
    flow_model: str | None = None
    mode: str | None = None
    cost_tier: str | None = None
    product_price_vnd: int | None = Field(default=None, ge=0)
    commission_pct: float | None = None
    theme_color: str | None = None
    props_text: str | None = None
    deal_text: str | None = None
    script: dict[str, Any] | None = None
    posting_pack: dict[str, Any] | None = None
    win_index: dict[str, Any] | None = None
    continuity_profile: dict[str, Any] | None = None


class SceneUpdateRequest(BaseModel):
    prompt_image: str | None = None
    prompt_video: str | None = None
    prompt_flow: str | None = None
    caption_vi: str | None = None
    duration_sec: float | None = None
    render_mode: str | None = None
    image_approved: int | None = None


class ClipReviewRequest(BaseModel):
    product_match: bool = False
    logo_color_match: bool = False
    hands_bg_match: bool = False
    voice_match: bool = False
    motion_continuity_match: bool = False
    decision: str = "pending"  # pending | approved | replace_needed
    notes: str = ""


class GeneratePlanRequest(BaseModel):
    offline_only: bool = False
    allow_structural_reset: bool = False
    preserve_backup_project: bool = False


class RenderFinalRequest(BaseModel):
    voice_option: str | None = None  # keep_clip_audio | vi-VN-HoaiMyNeural | vi-VN-NamMinhNeural | en-US-AvaNeural | none
    voice_text: str = ""
    bgm_choice: str | None = None  # none | soft_tvc | upbeat_deal | custom
    anti_duplicate: bool = False
    keep_clip_audio: bool | None = None
    burn_captions: bool = True
    is_draft: bool = False


def _project_dir(project_id: str) -> Path:
    return db.DATA_DIR / "projects" / project_id


def _media_url(project_id: str, path_str: str) -> str:
    if not path_str:
        return ""
    p = Path(path_str)
    proj_root = _project_dir(project_id)
    try:
        rel = p.resolve().relative_to(proj_root.resolve())
        return f"/api/projects/{project_id}/media/{rel.as_posix()}"
    except ValueError:
        return ""


_CLIP_CHECKLIST_KEYS: tuple[tuple[str, str], ...] = (
    ("product_match", "Đúng sản phẩm Ảnh #1"),
    ("logo_color_match", "Đúng logo/màu"),
    ("hands_bg_match", "Đúng tay & nền"),
    ("voice_match", "Đúng giọng đọc"),
    ("motion_continuity_match", "Không lặp thao tác mở/bôi/cắt"),
)


def _file_sha256(path: Path) -> str:
    if not path or not path.is_file():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _scene_review_context_hash(proj: dict[str, Any], prompt_flow: str) -> str:
    norm_cp = normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    payload = {
        "name": str(proj.get("name") or ""),
        "category": str(proj.get("category") or "general"),
        "pov_setting": str(proj.get("pov_setting") or "auto"),
        "voice_style": str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        "flow_model": str(proj.get("flow_model") or "omni_flash"),
        "prompt_flow": str(prompt_flow or "").strip(),
        "continuity": {
            k: norm_cp.get(k)
            for k in (
                "variant_shade",
                "packaging_details",
                "label_logo_text",
                "dimensions_scale",
                "hand_style",
                "workflow_mode",
                "effective_workflow_mode",
                "voice_ref_name",
                "voice_ref_status",
                "primary_anchor_filename",
            )
        },
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _default_clip_review() -> dict[str, Any]:
    return {
        "product_match": False,
        "logo_color_match": False,
        "hands_bg_match": False,
        "voice_match": False,
        "motion_continuity_match": False,
        "decision": "pending",
        "notes": "",
        "reviewed_clip_sha256": "",
        "reviewed_context_hash": "",
        "stale": False,
        "stale_reason": "",
    }


def _normalize_clip_review(raw: Any) -> dict[str, Any]:
    base = _default_clip_review()
    if not isinstance(raw, dict):
        return base
    for k, _ in _CLIP_CHECKLIST_KEYS:
        base[k] = bool(raw.get(k, False))
    dec = str(raw.get("decision") or "pending").strip()
    base["decision"] = dec if dec in ("pending", "approved", "replace_needed") else "pending"
    base["notes"] = str(raw.get("notes") or "").strip()[:500]
    base["reviewed_clip_sha256"] = str(raw.get("reviewed_clip_sha256") or "")
    base["reviewed_context_hash"] = str(raw.get("reviewed_context_hash") or "")
    base["stale"] = bool(raw.get("stale", False))
    base["stale_reason"] = str(raw.get("stale_reason") or "").strip()[:300]
    return base


def _evaluate_scene_clip_review(proj: dict[str, Any], sc: dict[str, Any]) -> dict[str, Any]:
    """Compute live commercial readiness & staleness for one scene without mutating DB."""
    rev = _normalize_clip_review(sc.get("clip_review"))
    vpath = Path(str(sc.get("video_path") or "")) if sc.get("video_path") else None
    clip_exists = bool(vpath and vpath.is_file())
    cur_clip_sha = _file_sha256(vpath) if clip_exists and vpath else ""
    cur_ctx_hash = _scene_review_context_hash(proj, str(sc.get("prompt_flow") or ""))
    script = proj.get("script") or {}
    plan_stale = bool(script.get("voice_plan_stale") or script.get("continuity_plan_stale"))

    reasons: list[str] = []
    is_stale = bool(rev["stale"])
    stale_reason = rev["stale_reason"]

    if not clip_exists:
        reasons.append("chưa có file clip hợp lệ trên đĩa")
    if rev["decision"] == "replace_needed":
        reasons.append("đã đánh dấu Cần thay clip (replace_needed)")
    elif rev["decision"] != "approved":
        reasons.append(f"chưa được duyệt Đạt (hiện tại: {rev['decision']})")

    missing_checks = [label for key, label in _CLIP_CHECKLIST_KEYS if not rev.get(key)]
    if missing_checks:
        reasons.append(f"thiếu xác nhận checklist: {', '.join(missing_checks)}")

    if plan_stale:
        is_stale = True
        stale_reason = stale_reason or "Kịch bản/cấu hình dự án đang stale sau khi chỉnh sửa."
    elif rev["decision"] == "approved":
        if rev["reviewed_clip_sha256"] and cur_clip_sha and rev["reviewed_clip_sha256"] != cur_clip_sha:
            is_stale = True
            stale_reason = "File clip đã thay đổi so với lần duyệt trước."
        elif not rev["reviewed_clip_sha256"]:
            is_stale = True
            stale_reason = "Bản duyệt chưa gắn dấu vân tay clip hiện tại."
        elif rev["reviewed_context_hash"] and rev["reviewed_context_hash"] != cur_ctx_hash:
            is_stale = True
            stale_reason = "Hồ sơ đồng nhất/giọng/prompt cảnh đã thay đổi so với lần duyệt trước."
        elif not rev["reviewed_context_hash"]:
            is_stale = True
            stale_reason = "Bản duyệt chưa gắn dấu vân tay cấu hình hiện tại."

    if is_stale:
        reasons.append(stale_reason or "đánh giá đã lỗi thời (stale)")

    return {
        "ok_for_commercial": len(reasons) == 0,
        "reasons": reasons,
        "clip_exists": clip_exists,
        "is_stale": is_stale,
        "stale_reason": stale_reason,
        "current_clip_sha256": cur_clip_sha,
        "current_context_hash": cur_ctx_hash,
    }


def _mark_project_scene_reviews_stale(project_id: str, reason: str) -> None:
    """Demote previously approved scene reviews to pending/stale without deleting any clip or replace_needed note."""
    fresh = db.get_project(project_id)
    if not fresh:
        return
    for sc in fresh.get("scenes") or []:
        rev = _normalize_clip_review(sc.get("clip_review"))
        if rev["decision"] == "approved":
            rev["decision"] = "pending"
            rev["stale"] = True
            rev["stale_reason"] = reason
            db.update_scene(sc["id"], {"clip_review": rev})
        elif sc.get("video_path") and Path(str(sc["video_path"])).is_file() and rev["decision"] == "pending" and not rev["stale"]:
            rev["stale"] = True
            rev["stale_reason"] = reason
            db.update_scene(sc["id"], {"clip_review": rev})


def _serialize_project(proj: dict[str, Any]) -> dict[str, Any]:
    pid = proj["id"]
    proj["product_image_url"] = _media_url(pid, proj.get("product_image_path", ""))
    proj["product_image_urls"] = [
        _media_url(pid, p) for p in (proj.get("product_images") or []) if _media_url(pid, p)
    ]
    proj["continuity_profile"] = normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    proj["output_video_url"] = _media_url(pid, proj.get("output_video_path", ""))
    proj["thumbnail_url"] = _media_url(pid, proj.get("thumbnail_path", ""))
    draft_mp4 = _project_dir(pid) / "outputs" / "draft_preview_9_16.mp4"
    proj["draft_video_url"] = _media_url(pid, str(draft_mp4)) if draft_mp4.is_file() else ""
    for sc in proj.get("scenes", []):
        sc["image_url"] = _media_url(pid, sc.get("image_path", ""))
        sc["video_url"] = _media_url(pid, sc.get("video_path", ""))
        rev = _normalize_clip_review(sc.get("clip_review"))
        ev = _evaluate_scene_clip_review(proj, sc)
        if ev["is_stale"]:
            rev["stale"] = True
            rev["stale_reason"] = ev["stale_reason"]
            if rev["decision"] == "approved":
                rev["decision"] = "pending"
        sc["clip_review"] = rev
    return proj


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    return {
        "ok": True,
        "app": "AffiliStudio",
        "version": "2.2.0",
        "ui_build": "2.7",
        "one_click_export": True,
        "categories": CATEGORIES,
        "pov_settings": POV_SETTINGS,
        "voice_styles": VOICE_STYLES,
        "flow_models": FLOW_MODELS,
        "flow_cost_guidance_vi": FLOW_COST_GUIDANCE_VI,
        "flow_workflow_modes": FLOW_WORKFLOW_MODES,
        "reference_asset_roles": REFERENCE_ASSET_ROLES,
        "clip_review_checklist": CLIP_REVIEW_CHECKLIST,
        "cost_tiers": COST_TIERS,
        "themes": THEME_VISUALS,
        "rules": load_rules(),
    }


@app.get("/api/settings")
def api_get_settings() -> dict[str, Any]:
    return db.get_settings(mask_secrets=True)


@app.put("/api/settings")
def api_update_settings(req: SettingsUpdate) -> dict[str, Any]:
    payload = req.model_dump(exclude_none=True)
    return db.update_settings(payload)


@app.post("/api/win-index")
def api_win_index(req: WinIndexRequest) -> dict[str, Any]:
    return calculate_win_index(**req.model_dump())


@app.post("/api/compliance-check")
def api_compliance_check(req: ComplianceRequest) -> dict[str, Any]:
    return check_tiktok_vn_compliance(req.text)


@app.post("/api/cost-estimate")
def api_cost_estimate(req: CostEstimateRequest) -> dict[str, Any]:
    settings = db.get_settings()
    rate = req.usd_vnd_rate or int(settings.get("usd_vnd_rate", 25500))
    return build_cost_estimate(req.mode, req.cost_tier, usd_vnd_rate=rate)


@app.get("/api/costs/summary")
def api_cost_summary() -> dict[str, Any]:
    return db.get_cost_summary()


@app.get("/api/projects")
def api_list_projects() -> list[dict[str, Any]]:
    return [_serialize_project(p) for p in db.list_projects()]


def _correct_default_category(data: dict[str, Any], previous: dict[str, Any]) -> None:
    """Return the detected category to the form without applying another sample preset."""
    category = data.get("category", previous.get("category", "general"))
    if category not in ("food", "general"):
        return
    name = data.get("name", previous.get("name", ""))
    if _detect_effective_category(category, name, "") != "makeup":
        return
    data["category"] = "makeup"
    # Only discard unchanged example copy, never a custom description or deal.
    for field, key in (("props_text", "example_props"), ("deal_text", "example_deal")):
        if data.get(field, previous.get(field)) == CATEGORIES[category][key]:
            data[field] = ""


@app.post("/api/projects")
def api_create_project(req: ProjectCreateRequest) -> dict[str, Any]:
    settings = db.get_settings()
    est = build_cost_estimate(req.mode, req.cost_tier, int(settings.get("usd_vnd_rate", 25500)))
    data = req.model_dump()
    _correct_default_category(data, {})
    data["continuity_profile"] = normalize_continuity_profile(
        data.get("continuity_profile"),
        product_name=data["name"],
        pov_setting=data["pov_setting"],
        voice_style=data["voice_style"],
        flow_model=data["flow_model"],
        product_images=[],
    )
    data["estimated_cost_vnd"] = est["with_reserve_vnd"]
    proj = db.create_project(data)
    return _serialize_project(proj)


@app.get("/api/projects/{project_id}")
def api_get_project(project_id: str) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    return _serialize_project(proj)


@app.put("/api/projects/{project_id}")
def api_update_project(project_id: str, req: ProjectUpdateRequest) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    updates = req.model_dump(exclude_none=True)
    if "name" in updates or "category" in updates:
        _correct_default_category(updates, proj)
    existing_scenes = proj.get("scenes") or []
    has_existing_clips = any(
        s.get("video_path") and Path(str(s["video_path"])).is_file()
        for s in existing_scenes
    )

    old_norm_cont = normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    raw_cont_in = updates["continuity_profile"] if "continuity_profile" in updates else proj.get("continuity_profile")
    new_norm_cont = normalize_continuity_profile(
        raw_cont_in,
        product_name=str(updates.get("name") if "name" in updates else proj.get("name") or ""),
        pov_setting=str(updates.get("pov_setting") if "pov_setting" in updates else proj.get("pov_setting") or "auto"),
        voice_style=str(updates.get("voice_style") if "voice_style" in updates else proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(updates.get("flow_model") if "flow_model" in updates else proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    if any(k in updates for k in ("continuity_profile", "name", "pov_setting", "voice_style", "flow_model")):
        updates["continuity_profile"] = new_norm_cont

    script = dict(updates["script"] if "script" in updates else (proj.get("script") or {}))
    script_changed = False

    if "voice_style" in updates and updates["voice_style"] != proj.get("voice_style") and existing_scenes:
        new_key, new_cfg = get_voice_profile(updates["voice_style"])
        plan_voice = str(script.get("voice_style") or proj.get("voice_style") or "").strip()
        if plan_voice != new_key:
            script["voice_plan_stale"] = True
            script["voice_stale_reason"] = (
                f"Hồ sơ giọng dự án đã đổi sang '{new_cfg['label']}' ({new_cfg['speaker_id']}) "
                f"nhưng kịch bản/prompt các cảnh vẫn đang thuộc '{plan_voice}'. "
                f"Hãy bấm 'Tạo Kịch Bản' (offline 0đ) hoặc cập nhật prompt từng cảnh trước khi copy/export."
            )
            if has_existing_clips:
                script["clip_voice_mismatch_warning"] = (
                    "Dự án đã có clip video tạo theo giọng trước đó — nhớ nghe kiểm tra từng cảnh ở Bước 3 "
                    "để thay clip hoặc chọn 1 giọng đọc thống nhất ở Bước 4 trước khi xuất final."
                )
        else:
            candidate_proj = {**proj, **updates, "script": {**script, "voice_plan_stale": False}}
            if validate_project_flow_prompts(candidate_proj).get("ok"):
                script["voice_plan_stale"] = False
                script["voice_stale_reason"] = ""
        script_changed = True

    cont_compare_keys = (
        "variant_shade",
        "packaging_details",
        "label_logo_text",
        "dimensions_scale",
        "hand_style",
        "workflow_mode",
        "effective_workflow_mode",
        "voice_ref_name",
        "voice_ref_status",
        "voice_ref_effective",
        "primary_anchor_filename",
    )
    cont_profile_changed = any(old_norm_cont.get(k) != new_norm_cont.get(k) for k in cont_compare_keys) or (
        old_norm_cont.get("reference_assets") != new_norm_cont.get("reference_assets")
    )
    structural_changed = any(
        k in updates and updates[k] != proj.get(k)
        for k in ("pov_setting", "flow_model", "category", "name", "scene_count", "clip_duration_sec", "aspect_ratio")
    )
    if existing_scenes and (cont_profile_changed or structural_changed):
        reasons: list[str] = []
        if "pov_setting" in updates and updates["pov_setting"] != proj.get("pov_setting"):
            reasons.append("bối cảnh POV")
        if "flow_model" in updates and updates["flow_model"] != proj.get("flow_model"):
            reasons.append("model Google Flow")
        if "name" in updates and updates["name"] != proj.get("name"):
            reasons.append("tên sản phẩm")
        if cont_profile_changed:
            reasons.append("hồ sơ đồng nhất / workflow / ảnh gốc")
        if any(k in updates and updates[k] != proj.get(k) for k in ("category", "scene_count", "clip_duration_sec", "aspect_ratio")):
            reasons.append("cấu hình cảnh")
        candidate_proj = {
            **proj,
            **updates,
            "continuity_profile": new_norm_cont,
            "script": {**script, "continuity_plan_stale": False},
        }
        if not validate_project_flow_prompts(candidate_proj).get("ok"):
            script["continuity_plan_stale"] = True
            script["continuity_stale_reason"] = (
                f"Đã thay đổi {', '.join(dict.fromkeys(reasons)) or 'cấu hình đồng nhất'} — "
                f"prompt hiện tại có thể lệch CONTINUITY LOCK. Bấm 'Tạo Kịch Bản' lại (offline 0đ); mọi clip/ảnh hiện có vẫn được giữ nguyên."
            )
            if has_existing_clips:
                script["clip_continuity_mismatch_warning"] = (
                    "Các clip đã tải lên ở Bước 3 được tạo trước khi đổi hồ sơ đồng nhất — hãy dùng checklist kiểm tra lại từng cảnh (và chỉ thay clip cảnh nào lệch)."
                )
            script_changed = True
        elif script.get("continuity_plan_stale"):
            script["continuity_plan_stale"] = False
            script["continuity_stale_reason"] = ""
            script_changed = True

    if script_changed:
        updates["script"] = script

    if "mode" in updates or "cost_tier" in updates:
        settings = db.get_settings()
        est = build_cost_estimate(
            updates.get("mode", proj["mode"]),
            updates.get("cost_tier", proj["cost_tier"]),
            int(settings.get("usd_vnd_rate", 25500)),
        )
        updates["estimated_cost_vnd"] = est["with_reserve_vnd"]
    updated = db.update_project(project_id, updates)
    if script_changed and (
        script.get("voice_plan_stale") or script.get("continuity_plan_stale")
    ):
        _mark_project_scene_reviews_stale(
            project_id,
            "Cấu hình giọng hoặc hồ sơ đồng nhất vừa thay đổi — cần tạo lại kịch bản và kiểm tra lại clip.",
        )
        updated = db.get_project(project_id)
    return _serialize_project(updated)


def _rewrite_cloned_path(path_str: str, old_root: Path, new_root: Path) -> str:
    if not path_str:
        return ""
    p = Path(path_str)
    try:
        rel = p.resolve().relative_to(old_root.resolve())
        return str(new_root / rel)
    except ValueError:
        return path_str


def _clone_project_with_media(project_id: str, suffix: str = "Bản sao giữ media") -> dict[str, Any]:
    """Create a complete backup copy of a project including all disk clips, images, outputs, and reviews."""
    src = db.get_project(project_id)
    if not src:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án để nhân bản.")
    created = db.create_project(
        {
            "name": f"{src['name']} ({suffix})",
            "brand_name": src["brand_name"],
            "category": src["category"],
            "pov_setting": src["pov_setting"],
            "voice_style": src["voice_style"],
            "scene_count": int(src.get("scene_count") or 3),
            "clip_duration_sec": int(src.get("clip_duration_sec") or 8),
            "aspect_ratio": src.get("aspect_ratio") or "9:16",
            "flow_model": src.get("flow_model") or "omni_flash",
            "mode": src["mode"],
            "cost_tier": src["cost_tier"],
            "product_price_vnd": int(src["product_price_vnd"]),
            "commission_pct": float(src["commission_pct"]),
            "theme_color": src["theme_color"],
            "props_text": src["props_text"],
            "deal_text": src["deal_text"],
            "win_index": src.get("win_index") or {},
            "estimated_cost_vnd": int(src.get("estimated_cost_vnd") or 0),
        }
    )
    new_pid = created["id"]
    old_root = _project_dir(project_id)
    new_root = _project_dir(new_pid)
    if old_root.exists():
        shutil.copytree(old_root, new_root, dirs_exist_ok=True)

    new_prod_imgs = [_rewrite_cloned_path(p, old_root, new_root) for p in (src.get("product_images") or [])]
    cont = dict(src.get("continuity_profile") or {})
    if isinstance(cont.get("reference_assets"), list):
        cloned_assets = []
        for a in cont["reference_assets"]:
            if isinstance(a, dict):
                ac = dict(a)
                if ac.get("path"):
                    ac["path"] = _rewrite_cloned_path(str(ac["path"]), old_root, new_root)
                cloned_assets.append(ac)
        cont["reference_assets"] = cloned_assets

    cloned_scenes = []
    for sc in sorted(src.get("scenes") or [], key=lambda s: int(s.get("scene_index") or 0)):
        row = {
            "scene_index": sc["scene_index"],
            "role": sc["role"],
            "duration_sec": sc["duration_sec"],
            "render_mode": sc["render_mode"],
            "prompt_image": sc.get("prompt_image", ""),
            "prompt_video": sc.get("prompt_video", ""),
            "prompt_flow": sc.get("prompt_flow", ""),
            "caption_vi": sc.get("caption_vi", ""),
            "image_path": _rewrite_cloned_path(str(sc.get("image_path") or ""), old_root, new_root),
            "image_approved": int(sc.get("image_approved") or 0),
            "video_path": _rewrite_cloned_path(str(sc.get("video_path") or ""), old_root, new_root),
            "video_status": sc.get("video_status", "pending"),
            "cost_usd": float(sc.get("cost_usd") or 0.0),
            "cost_vnd": int(sc.get("cost_vnd") or 0),
            "provider_task_id": sc.get("provider_task_id", ""),
            "error_message": sc.get("error_message", ""),
            "clip_review": sc.get("clip_review") or _default_clip_review(),
        }
        cloned_scenes.append(row)

    updates = {
        "product_image_path": _rewrite_cloned_path(str(src.get("product_image_path") or ""), old_root, new_root),
        "product_images": new_prod_imgs,
        "continuity_profile": cont,
        "script": src.get("script") or {},
        "posting_pack": src.get("posting_pack") or {},
        "status": src.get("status") or "planned",
        "actual_cost_vnd": int(src.get("actual_cost_vnd") or 0),
        "output_video_path": _rewrite_cloned_path(str(src.get("output_video_path") or ""), old_root, new_root),
        "thumbnail_path": _rewrite_cloned_path(str(src.get("thumbnail_path") or ""), old_root, new_root),
    }
    saved = db.save_generated_plan_atomic(new_pid, cloned_scenes, updates)
    return saved or created


@app.post("/api/projects/{project_id}/clone")
def api_clone_project(project_id: str) -> dict[str, Any]:
    """Clone an existing project along with all uploaded clips, images, outputs, and reviews."""
    cloned = _clone_project_with_media(project_id, suffix="Bản sao giữ media")
    return _serialize_project(cloned)


@app.delete("/api/projects/{project_id}")
def api_delete_project(project_id: str) -> dict[str, bool]:
    ok = db.delete_project(project_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    proj_dir = _project_dir(project_id)
    if proj_dir.exists():
        shutil.rmtree(proj_dir, ignore_errors=True)
    return {"deleted": True}


def _sync_project_images_and_continuity(
    proj: dict[str, Any],
    new_images: list[str],
    primary: str,
) -> dict[str, Any]:
    old_primary = get_primary_anchor_path(proj.get("product_images") or [], proj.get("continuity_profile"))
    norm_cont = normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=new_images,
    )
    payload: dict[str, Any] = {
        "product_image_path": primary,
        "product_images": new_images,
        "continuity_profile": norm_cont,
    }
    if (proj.get("scenes") or []) and old_primary != primary:
        script = dict(proj.get("script") or {})
        script["continuity_plan_stale"] = True
        script["continuity_stale_reason"] = (
            "Ảnh gốc #1 (primary_anchor) vừa thay đổi — bấm 'Tạo Kịch Bản' lại (offline 0đ) để đồng bộ tên ảnh gốc vào toàn bộ prompt; các clip/ảnh cảnh hiện có vẫn giữ nguyên."
        )
        payload["script"] = script
    return payload


@app.post("/api/projects/{project_id}/upload-product")
async def api_upload_product(project_id: str, file: UploadFile = File(...)) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    ext = Path(file.filename or "product.png").suffix or ".png"
    dest = _project_dir(project_id) / "inputs" / f"product_1{ext.lower()}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(await file.read())
    imgs = [str(dest), *[p for p in (proj.get("product_images") or []) if p != str(dest)]][:6]
    updated = db.update_project(project_id, _sync_project_images_and_continuity(proj, imgs, str(dest)))
    return _serialize_project(updated)


@app.post("/api/projects/{project_id}/upload-products")
async def api_upload_products(project_id: str, files: list[UploadFile] = File(...)) -> dict[str, Any]:
    """Append up to 6 product reference photos so users can add photos one-by-one or in batch."""
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    inputs_dir = _project_dir(project_id) / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    existing = [p for p in (proj.get("product_images") or []) if p and Path(p).exists()]
    for file in files:
        if len(existing) >= 6:
            break
        ext = Path(file.filename or "product.png").suffix or ".png"
        dest = inputs_dir / f"product_{len(existing) + 1}_{uuid.uuid4().hex[:5]}{ext.lower()}"
        dest.write_bytes(await file.read())
        existing.append(str(dest))
    primary = existing[0] if existing else proj.get("product_image_path", "")
    updated = db.update_project(project_id, _sync_project_images_and_continuity(proj, existing, primary))
    return _serialize_project(updated)


@app.delete("/api/projects/{project_id}/product-images/{index}")
def api_delete_product_image(project_id: str, index: int) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    existing = list(proj.get("product_images") or [])
    if index < 0 or index >= len(existing):
        raise HTTPException(status_code=404, detail="Không tìm thấy ảnh sản phẩm này.")
    removed = existing.pop(index)
    Path(removed).unlink(missing_ok=True)
    primary = existing[0] if existing else ""
    updated = db.update_project(project_id, _sync_project_images_and_continuity(proj, existing, primary))
    return _serialize_project(updated)


class ValidatedFlowCopyRequest(BaseModel):
    scene_id: str
    draft_prompt_flow: str | None = None
    frame_continue: bool = True


@app.get("/api/projects/{project_id}/validated-flow-prompts")
def api_get_validated_flow_prompts(
    project_id: str,
    scene_id: str | None = None,
    frame_continue: bool = False,
) -> dict[str, Any]:
    """Validate active voice lock consistency across scenes and return clean prompts ready for clipboard copy."""
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    res = validate_project_flow_prompts(proj, scene_id=scene_id, frame_continue=frame_continue)
    if not res["ok"]:
        raise HTTPException(status_code=400, detail=" ".join(res["errors"]))
    return res


@app.post("/api/projects/{project_id}/validated-flow-prompts")
def api_post_validated_flow_prompts(project_id: str, req: ValidatedFlowCopyRequest) -> dict[str, Any]:
    """Validate and return an in-memory adapted Copy prompt (e.g., frame_continue) without mutating saved DB data."""
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    proj_copy = dict(proj)
    scenes_copy = [dict(s) for s in (proj.get("scenes") or [])]
    if req.draft_prompt_flow is not None:
        for s in scenes_copy:
            if str(s.get("id")) == str(req.scene_id):
                s["prompt_flow"] = req.draft_prompt_flow
                break
    proj_copy["scenes"] = scenes_copy
    res = validate_project_flow_prompts(proj_copy, scene_id=req.scene_id, frame_continue=req.frame_continue)
    if not res["ok"]:
        raise HTTPException(status_code=400, detail=" ".join(res["errors"]))
    return res


@app.get("/api/projects/{project_id}/export-flow-pack")
def api_export_flow_pack(project_id: str):
    """Export complete Google Flow POV workflow bundle (.txt) after strict voice-lock validation."""
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    validation = validate_project_flow_prompts(proj)
    if not validation["ok"]:
        raise HTTPException(status_code=400, detail=" ".join(validation["errors"]))

    cat_key = _detect_effective_category(
        str(proj.get("category") or "general"),
        str(proj.get("name") or ""),
        str(proj.get("props_text") or ""),
    )
    cat_label = CATEGORIES.get(cat_key, CATEGORIES["general"])["label"]
    pov_cfg = POV_SETTINGS.get(proj.get("pov_setting", "auto"), POV_SETTINGS["auto"])
    pov_label = pov_cfg["label"]
    pov_lock_vi = pov_cfg.get("layout_lock_vi", "")
    pov_lock_en = pov_cfg.get("layout_lock_en", "")
    flow_model_key = str(proj.get("flow_model") or "omni_flash")
    flow_label = FLOW_MODELS.get(flow_model_key, FLOW_MODELS["omni_flash"])["label"]
    _, voice_cfg = get_voice_profile(proj.get("voice_style"))
    voice_label = voice_cfg["label"]
    voice_lock_en = str(voice_cfg["voice_lock_en"])
    voice_lock_vi = str(voice_cfg["voice_lock_vi"])
    speaker_id = str(voice_cfg.get("speaker_id", ""))
    cont_profile = validation.get("continuity_profile") or normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    wf_req = cont_profile.get("workflow_mode", "ingredients_voice_ref")
    wf_eff = cont_profile.get("effective_workflow_mode", "prompt_only_ingredients")
    wf_cfg = FLOW_WORKFLOW_MODES.get(wf_eff, FLOW_WORKFLOW_MODES["prompt_only_ingredients"])
    script_data = proj.get("script") or {}
    speech_warnings = script_data.get("speech_warnings") or []
    clip_mismatch = str(script_data.get("clip_voice_mismatch_warning") or "").strip()
    clip_cont_mismatch = str(script_data.get("clip_continuity_mismatch_warning") or "").strip()
    pp = proj.get("posting_pack") or {}
    sorted_scenes = sorted(proj.get("scenes") or [], key=lambda s: int(s.get("scene_index") or 0))
    progs = resolve_scene_action_specs(
        category=cat_key,
        product_name=str(proj.get("name") or ""),
        props_text=str(proj.get("props_text") or ""),
        workflow_mode=wf_eff,
        packaging_details=str(cont_profile.get("packaging_details") or ""),
        clip_duration_sec=int(proj.get("clip_duration_sec") or 8),
    )[: len(sorted_scenes)]

    flow_cost_note = build_flow_cost_guidance_vi(
        flow_model=flow_model_key,
        scene_count=int(proj.get("scene_count") or len(sorted_scenes) or 3),
        clip_duration_sec=int(proj.get("clip_duration_sec") or 8),
        aspect_ratio=str(proj.get("aspect_ratio") or "9:16"),
    )

    lines = [
        "============================================================",
        f"AFFILISTUDIO v2.2 WORKFLOW — GOOGLE FLOW POV ({proj['name']})",
        "============================================================",
        f"- Ngành hàng: {cat_label}",
        f"- Bối cảnh POV: {pov_label}",
        f"- Khóa vị trí cố định mọi cảnh: {pov_lock_vi}",
        f"- Layout Lock (EN): {pov_lock_en}",
        f"- Model Google Flow: {flow_label}",
        f"- Ghi chú chi phí Flow (tham khảo): {flow_cost_note}",
        f"- Chế độ Workflow chọn: {FLOW_WORKFLOW_MODES.get(wf_req, wf_cfg)['label']}",
        f"- Chế độ Workflow thực tế: {wf_cfg['label']}",
        *(
            [f"- Lý do tự động fallback workflow: {cont_profile['workflow_fallback_reason']}"]
            if cont_profile.get("workflow_fallback_reason")
            else []
        ),
        f"- Hướng dẫn thao tác Google Flow: {wf_cfg['guide_vi']}",
        f"- Cấu hình: {proj.get('scene_count', 3)} cảnh | Tỷ lệ {proj.get('aspect_ratio', '9:16')} | {proj.get('clip_duration_sec', 8)}s/cảnh",
        f"- Giọng nói: {voice_label} (Mã người nói: {speaker_id})",
        f"- Khóa giọng (VI): {voice_lock_vi}",
        f"- Voice Lock (EN): {voice_lock_en}",
        f"- Voice Reference (@Voice): {'BẬT (@' + str(cont_profile.get('voice_ref_name') or '') + ', trạng thái: ' + str(cont_profile.get('voice_ref_status') or 'unverified') + ')' if cont_profile.get('voice_ref_effective') else 'TẮT (không dùng @Voice)'}",
        f"- Ảnh gốc #1 (Primary Anchor bắt buộc mọi cảnh): {cont_profile.get('primary_anchor_filename') or 'Chưa tải ảnh gốc'}",
        f"- Biến thể / màu: {cont_profile.get('variant_shade') or 'chưa xác minh (bám Ảnh gốc #1)'}",
        f"- Bao bì / chất liệu: {cont_profile.get('packaging_details') or 'chưa xác minh (bám Ảnh gốc #1)'}",
        f"- Logo / chữ nhãn: {cont_profile.get('label_logo_text') or 'chưa xác minh (bám Ảnh gốc #1)'}",
        f"- Tỉ lệ kích thước: {cont_profile.get('dimensions_scale') or 'chưa xác minh (bám Ảnh gốc #1)'}",
        f"- Tay / móng / tay áo: {cont_profile.get('hand_style') or 'chưa xác minh (giữ đồng nhất xuyên suốt)'}",
        "- Link Google Flow: https://labs.google/fx/tools/flow",
        "- LƯU Ý KIỂM NGHE & ĐỒNG NHẤT: Khóa giọng và ảnh tham chiếu trong prompt không đảm bảo Google Flow đọc đúng 100%; ở chế độ Ingredients giữ Ảnh gốc #1 cả 3 cảnh (Cảnh 2–3 có thể gắn thêm ảnh tách khung cuối làm nguyên liệu hình ảnh, không gọi là Start Frame).",
        "",
        "=== DANH SÁCH TÀI NGUYÊN THAM CHIẾU (INGREDIENTS) ===",
    ]
    assets = cont_profile.get("reference_assets") or []
    if assets:
        for a in assets:
            lines.append(f"  * Ảnh #{a.get('index')}: {a.get('filename')} — Vai trò: {a.get('role_label')} ({a.get('role')})")
    else:
        lines.append("  * Chưa có ảnh tham chiếu nào được tải lên (khuyến nghị tải ít nhất Ảnh gốc #1 trước khi tạo video Flow).")

    unverified = cont_profile.get("unverified_fields") or []
    if unverified:
        lines.append(f"- MỤC CHƯA XÁC MINH (KHÔNG TỰ BỊA THÔNG SỐ): {', '.join(unverified)}")

    lines.extend(["", "=== BẢNG CHUYỂN TIẾP TRẠNG THÁI (START -> ACTION ONCE -> END) ==="])
    for idx_p, pg in enumerate(progs, start=1):
        lines.append(
            f"  * Cảnh {idx_p}: START={pg['start']} | LÀM 1 LẦN={pg['action']} | END={pg['end']} | TRÁNH={pg['forbidden']}"
        )

    lines.extend(["", "=== CHECKLIST DUYỆT TỪNG CLIP TRƯỚC KHI GHÉP ==="])
    for ck in CLIP_REVIEW_CHECKLIST:
        lines.append(f"  [ ] {ck['label']}")
    lines.append("")

    if clip_mismatch:
        lines.extend([f"- CẢNH BÁO CLIP CŨ (GIỌNG): {clip_mismatch}", ""])
    if clip_cont_mismatch:
        lines.extend([f"- CẢNH BÁO CLIP CŨ (ĐỒNG NHẤT): {clip_cont_mismatch}", ""])
    if speech_warnings:
        lines.append("- CẢNH BÁO ĐỘ DÀI LỜI THOẠI (ước tính theo số từ, chưa phải đo audio thật):")
        lines.extend([f"  * {w}" for w in speech_warnings])
        lines.append("")
    compact_by_id = {
        str(vs.get("id")): str(vs.get("prompt_flow") or "").strip()
        for vs in (validation.get("scenes") or [])
    }
    for sc in sorted_scenes:
        copied_pf = compact_by_id.get(str(sc.get("id"))) or str(sc.get("prompt_flow") or "").strip()
        lines.extend(
            [
                f"--- {sc['role']} ---",
                f"Chữ hiển thị TikTok: {sc.get('caption_vi', '')}",
                f"Prompt Google Flow:\n{copied_pf}",
                "",
            ]
        )
    lines.extend(
        [
            "=== BỘ ĐĂNG BÀI TIKTOK CHUẨN SEO ===",
            f"Caption:\n{pp.get('caption', '')}",
            "",
            f"Bình luận ghim:\n{pp.get('pinned_comment', '')}",
        ]
    )
    return PlainTextResponse(
        "\n".join(lines),
        headers={"Content-Disposition": f'attachment; filename="google_flow_workflow_{project_id}.txt"'},
    )


@app.post("/api/projects/{project_id}/upload-bgm")
async def api_upload_bgm(project_id: str, file: UploadFile = File(...)) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    ext = Path(file.filename or "bgm.mp3").suffix or ".mp3"
    dest = _project_dir(project_id) / "inputs" / f"custom_bgm{ext.lower()}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(await file.read())
    return {"ok": True, "path": str(dest), "filename": dest.name}


@app.post("/api/projects/{project_id}/generate-plan")
async def api_generate_plan(
    project_id: str,
    req: GeneratePlanRequest | None = None,
) -> dict[str, Any]:
    req = req or GeneratePlanRequest()
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")

    existing_scenes = sorted(proj.get("scenes") or [], key=lambda s: int(s.get("scene_index") or 0))
    existing_with_video = [
        s for s in existing_scenes if s.get("video_path") and Path(str(s["video_path"])).is_file()
    ]
    is_flow_exact = (proj.get("mode") == "google_flow_135k" or proj.get("cost_tier") == "google_flow_135k")
    target_n = max(2, min(5, int(proj.get("scene_count") or 3)))
    target_dur = float(max(4, min(10, int(proj.get("clip_duration_sec") or 8))))
    eff_cat = _detect_effective_category(
        str(proj.get("category") or "general"),
        str(proj.get("name") or ""),
        str(proj.get("props_text") or ""),
    )
    prior_script = dict(proj.get("script") or {})
    prior_cat = str(prior_script.get("effective_category") or "").strip()

    structural_conflicts: list[str] = []
    if existing_with_video:
        indices = [int(s.get("scene_index") or 0) for s in existing_scenes]
        if len(existing_scenes) != target_n or indices != list(range(1, target_n + 1)):
            structural_conflicts.append(
                f"số cảnh đổi từ {len(existing_scenes)} sang {target_n}"
            )
        if is_flow_exact and any(
            abs(float(s.get("duration_sec") or target_dur) - target_dur) >= 0.01
            for s in existing_with_video
        ):
            structural_conflicts.append(f"thời lượng cảnh đổi sang {int(target_dur)}s")
        if prior_cat and prior_cat != eff_cat:
            structural_conflicts.append(f"ngành hàng đổi từ '{prior_cat}' sang '{eff_cat}'")

    if structural_conflicts and not req.allow_structural_reset:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Không thể tự ghi đè kịch bản vì dự án đang giữ {len(existing_with_video)} clip đã tạo "
                f"nhưng cấu trúc đã thay đổi ({', '.join(structural_conflicts)}). "
                f"Hãy nhân bản dự án giữ media cũ (POST /clone) hoặc xác nhận tạo lại kèm sao lưu bản cũ."
            ),
        )

    settings = db.get_settings()
    rate = int(settings.get("usd_vnd_rate", 25500))
    prod_img = Path(proj["product_image_path"]) if proj.get("product_image_path") else None
    prod_imgs = [Path(p) for p in (proj.get("product_images") or []) if p]
    effective_api_key = "" if req.offline_only else str(settings.get("gemini_api_key", ""))

    try:
        plan = await generate_plan_with_gemini(
            api_key=effective_api_key,
            gemini_model=str(settings.get("gemini_model", db.DEFAULT_SETTINGS["gemini_model"])),
            product_name=proj["name"],
            brand_name=proj["brand_name"],
            price_vnd=int(proj["product_price_vnd"]),
            props_text=proj["props_text"],
            deal_text=proj["deal_text"],
            theme_color=proj["theme_color"],
            mode=proj["mode"],
            cost_tier=proj["cost_tier"],
            product_image_path=prod_img,
            product_images=prod_imgs,
            usd_vnd_rate=rate,
            category=proj.get("category", "general"),
            pov_setting=proj.get("pov_setting", "auto"),
            voice_style=proj.get("voice_style") or DEFAULT_VOICE_STYLE,
            scene_count=int(proj.get("scene_count", 3)),
            clip_duration_sec=int(proj.get("clip_duration_sec", 8)),
            aspect_ratio=proj.get("aspect_ratio", "9:16"),
            flow_model=proj.get("flow_model", "omni_flash"),
            continuity_profile=proj.get("continuity_profile") or {},
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi tạo kịch bản (toàn bộ cảnh, clip và file cũ vẫn được bảo toàn nguyên vẹn): {exc}",
        ) from exc

    backup_project_id = ""
    backup_project_name = ""
    if structural_conflicts and req.allow_structural_reset and req.preserve_backup_project:
        backup = _clone_project_with_media(project_id, suffix="Bản sao giữ clip cũ")
        backup_project_id = backup["id"]
        backup_project_name = str(backup.get("name") or "")

    norm_cont = plan.get("continuity_profile") or normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    anchor_str = get_primary_anchor_path(proj.get("product_images") or [], norm_cont)
    anchor_path = Path(anchor_str) if anchor_str else prod_img
    proj_for_ctx = {**proj, "continuity_profile": norm_cont}
    existing_by_idx = {int(s["scene_index"]): s for s in existing_scenes}
    custom_images_dir = (_project_dir(project_id) / "images").resolve()
    preserved_clip_count = 0
    any_clip_needs_recheck = False

    scene_rows = []
    for idx, sc in enumerate(plan["scenes"]):
        row = dict(sc)
        sc_idx = int(sc["scene_index"])
        old_sc = existing_by_idx.get(sc_idx) if not structural_conflicts else None

        if old_sc is not None:
            row["id"] = old_sc["id"]
            old_vpath = str(old_sc.get("video_path") or "")
            has_old_clip = bool(old_vpath and Path(old_vpath).is_file())
            if has_old_clip:
                preserved_clip_count += 1
                row["video_path"] = old_vpath
                row["video_status"] = old_sc.get("video_status") or "done"
                row["cost_usd"] = float(old_sc.get("cost_usd") or 0.0)
                row["cost_vnd"] = int(old_sc.get("cost_vnd") or 0)
                row["provider_task_id"] = old_sc.get("provider_task_id", "")
                row["error_message"] = old_sc.get("error_message", "")

            old_ipath = str(old_sc.get("image_path") or "")
            kept_custom_img = False
            if old_ipath and Path(old_ipath).is_file():
                try:
                    Path(old_ipath).resolve().relative_to(custom_images_dir)
                    row["image_path"] = old_ipath
                    row["image_approved"] = int(old_sc.get("image_approved") or 1)
                    kept_custom_img = True
                except ValueError:
                    kept_custom_img = False
            if not kept_custom_img and proj["cost_tier"] in ("zero_cost", "google_flow_135k"):
                if anchor_path and anchor_path.exists():
                    row["image_path"] = str(anchor_path)
                    row["image_approved"] = 1
            elif not kept_custom_img and sc["render_mode"] in ("reverse_scene1", "smoke_outro_0d"):
                row["image_approved"] = 1

            old_rev = _normalize_clip_review(old_sc.get("clip_review"))
            new_ctx_hash = _scene_review_context_hash(proj_for_ctx, str(row.get("prompt_flow") or ""))
            if has_old_clip:
                unchanged_ctx = (
                    not old_rev["stale"]
                    and old_rev["reviewed_context_hash"]
                    and old_rev["reviewed_context_hash"] == new_ctx_hash
                    and str(old_sc.get("prompt_flow") or "").strip() == str(row.get("prompt_flow") or "").strip()
                )
                if unchanged_ctx and old_rev["decision"] == "approved":
                    row["clip_review"] = old_rev
                elif old_rev["decision"] == "replace_needed":
                    old_rev["stale"] = True
                    old_rev["stale_reason"] = "Kịch bản đã tạo lại; cảnh này vẫn đang đánh dấu cần thay clip."
                    row["clip_review"] = old_rev
                    any_clip_needs_recheck = True
                else:
                    reset_rev = _default_clip_review()
                    reset_rev["stale"] = True
                    reset_rev["stale_reason"] = "Kịch bản/cấu hình vừa được tạo lại — vui lòng kiểm tra lại clip đã giữ nguyên."
                    reset_rev["notes"] = old_rev["notes"] or "Clip cũ được giữ nguyên; cần xem/nghe kiểm lại theo kịch bản mới."
                    row["clip_review"] = reset_rev
                    any_clip_needs_recheck = True
            else:
                row["clip_review"] = _default_clip_review()
        else:
            if proj["cost_tier"] in ("zero_cost", "google_flow_135k"):
                if anchor_path and anchor_path.exists():
                    row["image_path"] = str(anchor_path)
                    row["image_approved"] = 1
            elif sc["render_mode"] in ("reverse_scene1", "smoke_outro_0d"):
                row["image_approved"] = 1
            row["clip_review"] = _default_clip_review()

        scene_rows.append(row)

    voice_profile = plan.get("voice_profile") or {}
    new_script = {
        "hook_text": plan["hook_text"],
        "voiceover_vi": plan["voiceover_vi"],
        "voiceover_en": plan["voiceover_en"],
        "brand_outro": plan["brand_outro"],
        "effective_category": eff_cat,
        "voice_style": plan.get("voice_style") or DEFAULT_VOICE_STYLE,
        "voice_profile": voice_profile,
        "voice_lock_en": voice_profile.get("voice_lock_en", ""),
        "voice_lock_vi": voice_profile.get("voice_lock_vi", ""),
        "voice_disclaimer_vi": plan.get("voice_disclaimer_vi", ""),
        "speech_warnings": plan.get("speech_warnings", []),
        "scene_speech_estimates": plan.get("scene_speech_estimates", []),
        "continuity_profile": norm_cont,
        "scene_progressions": plan.get("scene_progressions", []),
        "flow_workflow_guidance_vi": plan.get("flow_workflow_guidance_vi", ""),
        "clip_review_checklist": plan.get("clip_review_checklist", CLIP_REVIEW_CHECKLIST),
        "voice_plan_stale": False,
        "voice_stale_reason": "",
        "continuity_plan_stale": False,
        "continuity_stale_reason": "",
        "planner_source": plan.get("planner_source", "offline"),
    }
    if preserved_clip_count and any_clip_needs_recheck:
        new_script["clip_continuity_mismatch_warning"] = (
            f"Đã bảo toàn nguyên vẹn {preserved_clip_count} clip hiện có; vui lòng kiểm tra và duyệt lại các clip ở Bước 3 theo kịch bản mới."
        )
    elif prior_script.get("clip_voice_mismatch_warning") and preserved_clip_count:
        new_script["clip_voice_mismatch_warning"] = prior_script["clip_voice_mismatch_warning"]

    effective_backup_id = backup_project_id or str(prior_script.get("last_backup_project_id") or "")
    effective_backup_name = backup_project_name or str(prior_script.get("last_backup_project_name") or "")
    if effective_backup_id:
        new_script["last_backup_project_id"] = effective_backup_id
        new_script["last_backup_project_name"] = effective_backup_name
    if isinstance(prior_script.get("render_audio_prefs"), dict) and prior_script.get("render_audio_prefs"):
        new_script["render_audio_prefs"] = dict(prior_script["render_audio_prefs"])

    project_updates = {
        "continuity_profile": norm_cont,
        "script": new_script,
        "posting_pack": plan["posting_pack"],
        "estimated_cost_vnd": plan["cost_estimate"]["with_reserve_vnd"],
        "status": "planned",
    }
    try:
        updated = db.save_generated_plan_atomic(project_id, scene_rows, project_updates)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi lưu kịch bản (giao dịch đã rollback, clip và dữ liệu cũ vẫn nguyên vẹn): {exc}",
        ) from exc
    serialized = _serialize_project(updated)
    if backup_project_id:
        serialized["backup_project_id"] = backup_project_id
        serialized["backup_project_name"] = backup_project_name
    return serialized


@app.put("/api/projects/{project_id}/scenes/{scene_id}")
def api_update_scene(project_id: str, scene_id: str, req: SceneUpdateRequest) -> dict[str, Any]:
    proj = db.get_project(project_id)
    sc = db.get_scene(scene_id)
    if not proj or not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")
    updates = req.model_dump(exclude_none=True)
    cont_profile = normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    eff_cat = _detect_effective_category(
        str(proj.get("category") or "general"),
        str(proj.get("name") or ""),
        str(proj.get("props_text") or ""),
    )
    if "prompt_flow" in updates:
        pov_cfg = POV_SETTINGS.get(proj.get("pov_setting", "auto"), POV_SETTINGS["auto"])
        expected_cont = build_continuity_lock_block(
            profile=cont_profile,
            scene_index=int(sc.get("scene_index") or 1),
            category=eff_cat,
            pov_setting=str(proj.get("pov_setting") or "auto"),
            voice_style=str(proj.get("voice_style") or DEFAULT_VOICE_STYLE),
            flow_model=str(proj.get("flow_model") or "omni_flash"),
            product_name=str(proj.get("name") or ""),
            props_text=str(proj.get("props_text") or ""),
            clip_duration_sec=int(sc.get("duration_sec") or proj.get("clip_duration_sec") or 8),
            saved_progressions=(proj.get("script") or {}).get("scene_progressions"),
        )
        req_cont = expected_cont if ("continuity_profile" in (proj.get("script") or {}) or "CONTINUITY LOCK" in str(updates["prompt_flow"])) else ""
        chk = validate_flow_prompt_against_voice(
            prompt_flow=updates["prompt_flow"],
            voice_style=proj.get("voice_style"),
            scene_label=f"Cảnh {sc['scene_index']}",
            expected_layout_lock=str(pov_cfg.get("layout_lock_en", "")),
            product_name=str(proj.get("name") or ""),
            require_continuity_lock=req_cont,
            use_voice_ref_tag=bool(cont_profile.get("voice_ref_effective")),
            expected_voice_ref_name=str(cont_profile.get("voice_ref_name") or ""),
            clip_duration_sec=float(sc.get("duration_sec") or proj.get("clip_duration_sec") or 8),
        )
        if not chk["ok"]:
            raise HTTPException(status_code=400, detail=" ".join(chk["errors"]))

    db.update_scene(scene_id, updates)

    if "prompt_flow" in updates:
        old_rev = _normalize_clip_review(sc.get("clip_review"))
        if sc.get("video_path") and Path(str(sc["video_path"])).is_file() and str(sc.get("prompt_flow") or "").strip() != str(updates["prompt_flow"] or "").strip():
            if old_rev["decision"] != "replace_needed":
                old_rev["decision"] = "pending"
            old_rev["stale"] = True
            old_rev["stale_reason"] = "Prompt cảnh này vừa được chỉnh sửa — cần kiểm tra lại clip."
            db.update_scene(scene_id, {"clip_review": old_rev})

        fresh_proj = db.get_project(project_id)
        if fresh_proj:
            active_key, voice_cfg = get_voice_profile(fresh_proj.get("voice_style"))
            has_speech = bool(voice_cfg.get("has_speech", active_key != "no_speech"))
            fresh_scenes = sorted(fresh_proj.get("scenes") or [], key=lambda s: int(s.get("scene_index") or 0))
            script = dict(fresh_proj.get("script") or {})
            est_list, warn_list = _build_plan_speech_metrics(
                fresh_scenes,
                has_speech=has_speech,
                clip_duration_sec=int(fresh_proj.get("clip_duration_sec") or 8),
                voice_style=active_key,
            )
            if has_speech:
                script["voiceover_vi"] = " ".join(
                    line for line in (_extract_dialogue_line(s.get("prompt_flow", "")) for s in fresh_scenes) if line
                )
            else:
                script["voiceover_vi"] = ""
                script["voiceover_en"] = ""
            script["scene_speech_estimates"] = est_list
            script["speech_warnings"] = warn_list

            candidate_proj = {
                **fresh_proj,
                "script": {**script, "voice_plan_stale": False, "continuity_plan_stale": False},
            }
            if validate_project_flow_prompts(candidate_proj).get("ok"):
                script["voice_plan_stale"] = False
                script["voice_stale_reason"] = ""
                script["continuity_plan_stale"] = False
                script["continuity_stale_reason"] = ""
                script["voice_style"] = active_key
                script["voice_profile"] = {**voice_cfg, "key": active_key}
                script["voice_lock_en"] = str(voice_cfg["voice_lock_en"])
                script["voice_lock_vi"] = str(voice_cfg["voice_lock_vi"])

            db.update_project(project_id, {"script": script})

    return _serialize_project(db.get_project(project_id))


@app.put("/api/projects/{project_id}/scenes/{scene_id}/clip-review")
def api_update_scene_clip_review(
    project_id: str,
    scene_id: str,
    req: ClipReviewRequest,
) -> dict[str, Any]:
    """Save pre-stitch visual/audio continuity checklist review for a single scene clip."""
    proj = db.get_project(project_id)
    sc = db.get_scene(scene_id)
    if not proj or not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")

    dec = str(req.decision or "pending").strip()
    if dec not in ("pending", "approved", "replace_needed"):
        raise HTTPException(status_code=400, detail=f"Trạng thái kiểm tra clip không hợp lệ: {dec}")

    payload = _normalize_clip_review(req.model_dump())
    vpath = Path(str(sc.get("video_path") or "")) if sc.get("video_path") else None
    clip_exists = bool(vpath and vpath.is_file())
    script = proj.get("script") or {}

    if dec == "approved":
        if not clip_exists or not vpath:
            raise HTTPException(
                status_code=400,
                detail=f"Cảnh {sc['scene_index']} chưa có clip video hợp lệ trên đĩa nên không thể duyệt Đạt.",
            )
        missing_labels = [label for key, label in _CLIP_CHECKLIST_KEYS if not payload.get(key)]
        if missing_labels:
            raise HTTPException(
                status_code=400,
                detail=f"Cảnh {sc['scene_index']}: cần xác nhận đủ 5 tiêu chí trước khi duyệt Đạt (còn thiếu: {', '.join(missing_labels)}).",
            )
        if script.get("voice_plan_stale") or script.get("continuity_plan_stale"):
            raise HTTPException(
                status_code=400,
                detail="Kịch bản hiện đang lệch hồ sơ giọng/đồng nhất — hãy tạo lại kịch bản đồng bộ trước khi duyệt Đạt.",
            )
        payload["reviewed_clip_sha256"] = _file_sha256(vpath)
        payload["reviewed_context_hash"] = _scene_review_context_hash(proj, str(sc.get("prompt_flow") or ""))
        payload["stale"] = False
        payload["stale_reason"] = ""
    else:
        payload["reviewed_clip_sha256"] = _file_sha256(vpath) if (clip_exists and vpath) else ""
        payload["reviewed_context_hash"] = _scene_review_context_hash(proj, str(sc.get("prompt_flow") or ""))
        payload["stale"] = False
        payload["stale_reason"] = ""

    db.update_scene(scene_id, {"clip_review": payload})
    return _serialize_project(db.get_project(project_id))


@app.post("/api/projects/{project_id}/scenes/{scene_id}/upload-image")
async def api_upload_scene_image(
    project_id: str, scene_id: str, file: UploadFile = File(...)
) -> dict[str, Any]:
    sc = db.get_scene(scene_id)
    if not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")
    ext = Path(file.filename or "scene.png").suffix or ".png"
    dest = _project_dir(project_id) / "images" / f"scene_{sc['scene_index']}_{uuid.uuid4().hex[:6]}{ext.lower()}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(await file.read())
    db.update_scene(scene_id, {"image_path": str(dest), "image_approved": 1})
    return _serialize_project(db.get_project(project_id))


@app.post("/api/projects/{project_id}/scenes/{scene_id}/upload-video")
async def api_upload_scene_video(
    project_id: str, scene_id: str, file: UploadFile = File(...)
) -> dict[str, Any]:
    """Upload a clip from Google Flow or phone camera and preserve its original audio track!"""
    sc = db.get_scene(scene_id)
    if not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")
    ext = Path(file.filename or "clip.mp4").suffix or ".mp4"
    raw_dest = _project_dir(project_id) / "clips" / f"raw_{sc['scene_index']}_{uuid.uuid4().hex[:6]}{ext.lower()}"
    raw_dest.parent.mkdir(parents=True, exist_ok=True)
    raw_dest.write_bytes(await file.read())

    raw_info = inspect_media_exact(raw_dest)
    if not raw_info.get("decodable") or not raw_info.get("has_video"):
        raw_dest.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail=f"File video tải lên cho Cảnh {sc['scene_index']} bị lỗi không thể giải mã. Vui lòng chọn clip MP4/MOV hợp lệ.",
        )
    norm_dest = _project_dir(project_id) / "clips" / f"scene_{sc['scene_index']}.mp4"
    normalize_and_upscale_clip(raw_dest, norm_dest, max_duration=None, keep_audio=True)
    prev_review = _normalize_clip_review(sc.get("clip_review"))
    reset_review = _default_clip_review()
    if prev_review["decision"] != "pending" or prev_review["notes"]:
        reset_review["notes"] = "Clip mới vừa thay thế, chờ kiểm tra lại."
    db.update_scene(
        scene_id,
        {
            "video_path": str(norm_dest),
            "video_status": "done",
            "image_approved": 1,
            "error_message": "",
            "clip_review": reset_review,
        },
    )
    return _serialize_project(db.get_project(project_id))


@app.get("/api/projects/{project_id}/scenes/{scene_id}/last-frame")
def api_extract_scene_last_frame(project_id: str, scene_id: str):
    """Extract the exact final frame of a scene clip as a clean PNG for Google Flow Frames-to-Video continuity."""
    sc = db.get_scene(scene_id)
    if not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")
    video_path = Path(sc["video_path"]) if sc.get("video_path") else None
    if not video_path or not video_path.exists():
        raise HTTPException(status_code=400, detail="Cảnh này chưa có clip video để tách ảnh cuối.")
    out_png = _project_dir(project_id) / "clips" / f"scene_{sc['scene_index']}_last_frame.png"
    extract_last_frame(video_path, out_png)
    return FileResponse(
        out_png,
        media_type="image/png",
        filename=f"scene_{sc['scene_index']}_last_frame.png",
        headers={"Cache-Control": "no-store"},
    )


@app.post("/api/projects/{project_id}/scenes/{scene_id}/generate-image")
async def api_generate_scene_image(project_id: str, scene_id: str) -> dict[str, Any]:
    proj = db.get_project(project_id)
    sc = db.get_scene(scene_id)
    if not proj or not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")

    settings = db.get_settings()
    runware_key = str(settings.get("runware_api_key", "")).strip()
    if not runware_key:
        raise HTTPException(
            status_code=400,
            detail="Chưa có Runware API Key. Dán key vào Cài đặt hoặc bấm 'Tải ảnh lên' / chuyển sang luồng Google Flow (0đ).",
        )

    client = RunwareClient(runware_key)
    model_id = str(settings.get("runware_image_model", "bfl:flux@3-image-klein"))
    dest = _project_dir(project_id) / "images" / f"scene_{sc['scene_index']}_{uuid.uuid4().hex[:6]}.png"
    ref_path = Path(proj["product_image_path"]) if proj.get("product_image_path") else None

    res = await client.generate_image(
        prompt=sc["prompt_image"],
        model=model_id,
        dest_path=dest,
        ref_image_path=ref_path,
        width=576,
        height=1024,
    )
    rate = int(settings.get("usd_vnd_rate", 25500))
    db.log_cost(
        project_id=project_id,
        scene_id=scene_id,
        step_type="image_generation",
        provider="runware",
        model_id=model_id,
        cost_usd=res["cost_usd"],
        usd_vnd_rate=rate,
    )
    db.update_scene(
        scene_id,
        {
            "image_path": str(dest),
            "image_approved": 0,
            "provider_task_id": res.get("taskUUID", ""),
            "error_message": "",
        },
    )
    return _serialize_project(db.get_project(project_id))


@app.post("/api/projects/{project_id}/scenes/{scene_id}/generate-video")
async def api_generate_scene_video(project_id: str, scene_id: str) -> dict[str, Any]:
    proj = db.get_project(project_id)
    sc = db.get_scene(scene_id)
    if not proj or not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")

    settings = db.get_settings()
    rate = int(settings.get("usd_vnd_rate", 25500))
    render_mode = sc["render_mode"]
    clips_dir = _project_dir(project_id) / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    out_clip = clips_dir / f"scene_{sc['scene_index']}.mp4"

    if render_mode == "ken_burns_0d":
        img_p = Path(sc["image_path"]) if sc.get("image_path") else (
            Path(proj["product_image_path"]) if proj.get("product_image_path") else None
        )
        if not img_p or not img_p.exists():
            raise HTTPException(status_code=400, detail="Cảnh này chưa có ảnh. Hãy nạp ảnh hoặc clip sẵn.")
        create_ken_burns_clip(img_p, out_clip, duration_sec=float(sc["duration_sec"] or 4.5))
        db.update_scene(scene_id, {"video_path": str(out_clip), "video_status": "done", "error_message": ""})
        return _serialize_project(db.get_project(project_id))

    if render_mode == "reverse_scene1":
        scene1 = next((s for s in proj["scenes"] if s["scene_index"] == 1), None)
        if not scene1 or not scene1.get("video_path") or not Path(scene1["video_path"]).exists():
            raise HTTPException(status_code=400, detail="Cần render xong Cảnh 1 trước để tự động tua ngược tạo Cảnh 4 (0đ).")
        rev_clip = clips_dir / f"scene_{sc['scene_index']}_rev.mp4"
        create_reverse_clip(Path(scene1["video_path"]), rev_clip, trim_sec=3.0)
        last_png = clips_dir / "scene_last_frame.png"
        extract_last_frame(rev_clip, last_png)
        smoke_clip = clips_dir / f"scene_{sc['scene_index']}_smoke.mp4"
        create_smoke_brand_outro(
            base_image_path=last_png,
            dest_path=smoke_clip,
            brand_name=proj.get("script", {}).get("brand_outro") or proj.get("brand_name") or proj["name"],
            deal_text=proj.get("deal_text") or "",
            theme_color=proj.get("theme_color", "peach"),
            duration_sec=3.5,
        )
        stitch_final_video(
            segment_paths=[rev_clip, smoke_clip],
            segment_captions=["", ""],
            output_mp4=out_clip,
            thumbnail_jpg=clips_dir / f"thumb_s{sc['scene_index']}.jpg",
            bgm_path=None,
            voiceover_path=None,
            crossfade_sec=0.35,
        )
        db.update_scene(scene_id, {"video_path": str(out_clip), "video_status": "done", "error_message": ""})
        return _serialize_project(db.get_project(project_id))

    if render_mode == "smoke_outro_0d":
        prev_scenes = [s for s in proj["scenes"] if s["scene_index"] < sc["scene_index"] and s.get("video_path")]
        base_png: Path | None = None
        if prev_scenes and Path(prev_scenes[-1]["video_path"]).exists():
            base_png = clips_dir / "outro_base.png"
            extract_last_frame(Path(prev_scenes[-1]["video_path"]), base_png)
        elif proj.get("product_image_path") and Path(proj["product_image_path"]).exists():
            base_png = Path(proj["product_image_path"])
        create_smoke_brand_outro(
            base_image_path=base_png,
            dest_path=out_clip,
            brand_name=proj.get("script", {}).get("brand_outro") or proj.get("brand_name") or proj["name"],
            deal_text=proj.get("deal_text") or "",
            theme_color=proj.get("theme_color", "peach"),
            duration_sec=float(sc["duration_sec"] or 3.5),
        )
        db.update_scene(scene_id, {"video_path": str(out_clip), "video_status": "done", "error_message": ""})
        return _serialize_project(db.get_project(project_id))

    if not sc.get("image_approved") or not sc.get("image_path") or not Path(sc["image_path"]).exists():
        raise HTTPException(
            status_code=400,
            detail="Cổng an toàn: Vui lòng tạo/tải ảnh và bấm 'Duyệt ảnh ✓' trước khi render video AI.",
        )

    runware_key = str(settings.get("runware_api_key", "")).strip()
    if not runware_key:
        raise HTTPException(
            status_code=400,
            detail="Chưa cấu hình Runware API Key. Vào Cài đặt nhập key, hoặc nạp clip từ Google Flow (135k) / Quay tay (0đ).",
        )

    tier_cfg = COST_TIERS.get(proj["cost_tier"], COST_TIERS["anua_tvc"])
    if tier_cfg["resolution"] == "720p":
        model_id = str(settings.get("runware_video_model_720p", "klingai:5@3"))
        w, h = 720, 1280
    elif tier_cfg["video_tier_key"] == "standard":
        model_id = str(settings.get("runware_video_model_standard", "alibaba:wan@2.2"))
        w, h = 480, 854
    else:
        model_id = str(settings.get("runware_video_model_lite", "minimax:4@1"))
        w, h = 480, 854

    raw_clip = clips_dir / f"raw_ai_{sc['scene_index']}_{uuid.uuid4().hex[:6]}.mp4"
    dur_int = max(3, min(10, int(round(float(sc["duration_sec"] or 5.0)))))
    client = RunwareClient(runware_key)
    try:
        db.update_scene(scene_id, {"video_status": "processing", "error_message": ""})
        res = await client.generate_video(
            prompt=sc["prompt_video"],
            model=model_id,
            first_frame_path=Path(sc["image_path"]),
            dest_path=raw_clip,
            duration=dur_int,
            width=w,
            height=h,
        )
    except Exception as exc:
        db.update_scene(scene_id, {"video_status": "error", "error_message": str(exc)})
        raise HTTPException(status_code=502, detail=f"Lỗi render Runware: {exc}")

    slow = 0.84 if proj["cost_tier"] in ("anua_tvc", "ultra_budget") else 0.92
    normalize_and_upscale_clip(raw_clip, out_clip, slow_factor=slow)

    reported_cost = float(res.get("cost_usd") or 0.0)
    if reported_cost <= 0:
        reported_cost = round(dur_int * float(tier_cfg["video_rate_per_sec_usd"]), 4)

    db.log_cost(
        project_id=project_id,
        scene_id=scene_id,
        step_type="video_generation",
        provider="runware",
        model_id=model_id,
        cost_usd=reported_cost,
        usd_vnd_rate=rate,
    )
    db.update_scene(
        scene_id,
        {
            "video_path": str(out_clip),
            "video_status": "done",
            "provider_task_id": res.get("taskUUID", ""),
            "error_message": "",
        },
    )
    return _serialize_project(db.get_project(project_id))


_ACTIVE_RENDER_LOCK = threading.Lock()
_ACTIVE_RENDER_PROJECTS: set[str] = set()


@app.post("/api/projects/{project_id}/render-final")
async def api_render_final(project_id: str, req: RenderFinalRequest) -> dict[str, Any]:
    with _ACTIVE_RENDER_LOCK:
        if project_id in _ACTIVE_RENDER_PROJECTS:
            raise HTTPException(
                status_code=409,
                detail="Dự án này đang ghép video (Bản nháp hoặc Final). Vui lòng đợi hoàn tất trước khi bấm lại.",
            )
        _ACTIVE_RENDER_PROJECTS.add(project_id)

    try:
        return await _render_final_impl(project_id, req)
    finally:
        with _ACTIVE_RENDER_LOCK:
            _ACTIVE_RENDER_PROJECTS.discard(project_id)


async def _render_final_impl(project_id: str, req: RenderFinalRequest) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")

    is_flow_exact = (proj.get("mode") == "google_flow_135k" or proj.get("cost_tier") == "google_flow_135k")
    all_scenes = sorted(proj.get("scenes") or [], key=lambda s: int(s["scene_index"]))

    if is_flow_exact:
        expected_count = max(1, int(proj.get("scene_count") or len(all_scenes) or 3))
        indices = [int(s["scene_index"]) for s in all_scenes]
        expected_indices = list(range(1, expected_count + 1))
        if len(indices) != expected_count or indices != expected_indices:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Cấu trúc cảnh không khớp hoặc bị trùng chỉ số (cần đúng {expected_indices}, hiện có {indices}). "
                    f"Vui lòng tạo lại kịch bản cho đủ {expected_count} cảnh."
                ),
            )
        missing_labels = [
            f"Cảnh {int(s['scene_index'])}"
            for s in all_scenes
            if not s.get("video_path") or not Path(str(s["video_path"])).is_file()
        ]
        if missing_labels:
            raise HTTPException(
                status_code=400,
                detail=f"Thiếu clip ở {', '.join(missing_labels)}. Hãy vào Bước 3 nạp đủ {expected_count}/{expected_count} clip rồi bấm Xuất video lại.",
            )
        selected_scenes = all_scenes
        target_durations = [
            float(s.get("duration_sec") or proj.get("clip_duration_sec") or 8.0) for s in selected_scenes
        ]
    else:
        selected_scenes = [s for s in all_scenes if s.get("video_path") and Path(str(s["video_path"])).is_file()]
        if not selected_scenes:
            raise HTTPException(status_code=400, detail="Chưa có cảnh video nào được render hoặc nạp vào.")
        target_durations = [float(s.get("duration_sec") or proj.get("clip_duration_sec") or 8.0) for s in selected_scenes]

    script_data = proj.get("script") or {}
    review_warnings: list[str] = []
    if script_data.get("voice_plan_stale") or script_data.get("continuity_plan_stale"):
        review_warnings.append(
            "Kịch bản/cấu hình có thay đổi sau khi tạo prompt (không chặn xuất; hãy xem/nghe kiểm trực tiếp video vừa ghép)."
        )
    for sc in selected_scenes:
        rev = _normalize_clip_review(sc.get("clip_review"))
        if rev["decision"] == "replace_needed":
            note_suffix = f" ({rev['notes']})" if rev["notes"] else ""
            review_warnings.append(
                f"Cảnh {int(sc['scene_index'])} đang ghi chú cần thay clip{note_suffix} — vẫn xuất theo clip hiện có."
            )
        elif rev["stale"]:
            review_warnings.append(
                f"Cảnh {int(sc['scene_index'])} có ghi chú kiểm tra cũ hơn cấu hình hiện tại."
            )

    out_dir = _project_dir(project_id) / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = out_dir / ("draft_preview_9_16.mp4" if req.is_draft else "final_tiktok_9_16.mp4")
    thumb_jpg = out_dir / ("draft_thumbnail.jpg" if req.is_draft else "thumbnail.jpg")
    staging_dir = out_dir / f"_staging_{uuid.uuid4().hex[:8]}"
    staging_dir.mkdir(parents=True, exist_ok=True)
    staging_mp4 = staging_dir / "final_tiktok_9_16.mp4"
    staging_thumb = staging_dir / "thumbnail.jpg"
    staging_vo = staging_dir / "voiceover.mp3"
    staging_pack_dir = staging_dir / "pack"

    saved_prefs = script_data.get("render_audio_prefs") if isinstance(script_data.get("render_audio_prefs"), dict) else {}
    effective_voice_option = (
        req.voice_option
        if req.voice_option is not None
        else str(saved_prefs.get("voice_option") or "keep_clip_audio")
    )
    default_bgm = "none" if is_flow_exact else "soft_tvc"
    effective_bgm_choice = (
        req.bgm_choice
        if req.bgm_choice is not None
        else str(saved_prefs.get("bgm_choice") or default_bgm)
    )
    keep_clip_audio = (
        req.keep_clip_audio
        if req.keep_clip_audio is not None
        else (effective_voice_option == "keep_clip_audio")
    )
    vo_path: Path | None = None
    tts_res: dict[str, Any] = {"ok": False, "bytes": 0, "reason": "kept_clip_audio" if keep_clip_audio else "voice_disabled"}

    try:
        if not keep_clip_audio and effective_voice_option != "none":
            vo_text = req.voice_text.strip() or (
                script_data.get("voiceover_en", "")
                if effective_voice_option.startswith("en-")
                else script_data.get("voiceover_vi", "")
            )
            if not vo_text.strip():
                raise HTTPException(status_code=400, detail="Chưa có lời thoại TTS. Hãy nhập lời thoại hoặc chuyển sang giữ âm thanh gốc / tắt giọng đọc.")
            tts_res = await synthesize_voiceover_edge_tts(vo_text, effective_voice_option, staging_vo)
            if not tts_res.get("ok") or not staging_vo.is_file() or staging_vo.stat().st_size <= 0:
                raise HTTPException(
                    status_code=502,
                    detail=f"Tạo giọng đọc TTS thất bại ({tts_res.get('reason', 'lỗi không xác định')}). Đã dừng xuất video để tránh báo thành công giả.",
                )
            vo_path = staging_vo
            if is_flow_exact:
                q_timeline = compute_quantized_timeline(target_durations)
                try:
                    validate_voiceover_for_timeline(
                        voiceover_path=staging_vo,
                        total_samples=int(q_timeline["total_samples"]),
                    )
                except ValueError as exc:
                    raise HTTPException(status_code=400, detail=str(exc)) from exc

        bgms = ensure_default_bgm()
        bgm_path: Path | None = None
        if effective_bgm_choice == "none":
            bgm_path = None
        elif effective_bgm_choice == "custom":
            custom_matches = list((_project_dir(project_id) / "inputs").glob("custom_bgm.*"))
            if not custom_matches:
                raise HTTPException(
                    status_code=400,
                    detail="Bạn đã chọn nhạc MP3 riêng nhưng chưa tải file nhạc lên. Hãy tải MP3 hoặc chọn nhạc có sẵn / Tắt nhạc nền.",
                )
            bgm_path = custom_matches[0]
        elif effective_bgm_choice in bgms:
            bgm_path = bgms[effective_bgm_choice]
        else:
            raise HTTPException(status_code=400, detail=f"Tùy chọn nhạc nền không hợp lệ: {effective_bgm_choice}")

        seg_paths = [Path(str(s["video_path"])) for s in selected_scenes]
        seg_labels = [f"Cảnh {int(s['scene_index'])}" for s in selected_scenes]
        seg_captions = [s.get("caption_vi", "") for s in selected_scenes]

        info = stitch_final_video(
            segment_paths=seg_paths,
            segment_captions=seg_captions,
            output_mp4=staging_mp4,
            thumbnail_jpg=staging_thumb,
            bgm_path=bgm_path,
            voiceover_path=vo_path,
            anti_duplicate=req.anti_duplicate,
            crossfade_sec=0.0 if is_flow_exact else 0.35,
            keep_clip_audio=keep_clip_audio,
            segment_target_durations=target_durations if is_flow_exact else None,
            scene_labels=seg_labels,
            exact_timeline=is_flow_exact,
            render_overlays=req.burn_captions,
        )

        staging_pack_dir.mkdir(parents=True, exist_ok=True)
        srt_durations = info.get("timeline_durations") or target_durations
        staging_srt, staging_pack_txt = write_srt_and_posting_pack(
            output_dir=staging_pack_dir,
            captions=seg_captions if req.burn_captions else ["" for _ in seg_captions],
            durations=srt_durations,
            posting_pack=proj.get("posting_pack") or {},
            max_duration_sec=info.get("expected_duration_sec"),
        )

        shutil.move(str(staging_mp4), str(final_mp4))
        shutil.move(str(staging_thumb), str(thumb_jpg))
        if not req.is_draft:
            shutil.move(str(staging_srt), str(out_dir / "subtitles.srt"))
            shutil.move(str(staging_pack_txt), str(out_dir / "posting_pack.txt"))
            if vo_path is not None and staging_vo.is_file():
                shutil.move(str(staging_vo), str(out_dir / "voiceover.mp3"))

            new_script = dict(script_data)
            new_script["render_audio_prefs"] = {
                "voice_option": effective_voice_option,
                "bgm_choice": effective_bgm_choice,
            }
            updated = db.update_project(
                project_id,
                {
                    "output_video_path": str(final_mp4),
                    "thumbnail_path": str(thumb_jpg),
                    "status": "completed",
                    "script": new_script,
                },
            )
        else:
            updated = db.get_project(project_id)
        serialized = _serialize_project(updated)
        serialized["is_draft"] = req.is_draft
        if req.is_draft:
            serialized["draft_video_url"] = _media_url(project_id, str(final_mp4))
        serialized["final_probe"] = info
        serialized["timeline_warnings"] = info.get("timeline_warnings", [])
        serialized["review_warnings"] = review_warnings
        serialized["commercial_quality_verified"] = False
        serialized["audio_report"] = {
            "voice_option": effective_voice_option,
            "bgm_choice": effective_bgm_choice,
            "keep_clip_audio": keep_clip_audio,
            "voiceover_ok": bool(tts_res.get("ok")),
            "voiceover_bytes": int(tts_res.get("bytes", 0)),
            "voiceover_reason": tts_res.get("reason", ""),
            "final_mean_db": info.get("mean_volume_db"),
            "final_max_db": info.get("max_volume_db"),
            "burn_captions": req.burn_captions,
        }
        return serialized
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi xuất video final: {exc}") from exc
    finally:
        for leftover in (staging_mp4, staging_thumb, staging_vo):
            leftover.unlink(missing_ok=True)
        shutil.rmtree(staging_pack_dir, ignore_errors=True)
        shutil.rmtree(staging_dir, ignore_errors=True)


@app.get("/api/stock/search")
async def api_stock_search(q: str = "skincare aesthetic") -> dict[str, Any]:
    settings = db.get_settings()
    pexels_key = str(settings.get("pexels_api_key", "")).strip()
    if not pexels_key:
        return {"videos": [], "note": "Thêm Pexels API Key (miễn phí tại pexels.com/api) trong Cài đặt để tìm B-roll dọc 0đ."}
    videos = await search_pexels_vertical_videos(pexels_key, q)
    return {"videos": videos}


@app.post("/api/projects/{project_id}/scenes/{scene_id}/import-stock")
async def api_import_stock_video(project_id: str, scene_id: str, url: str) -> dict[str, Any]:
    sc = db.get_scene(scene_id)
    if not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")
    raw_dest = _project_dir(project_id) / "clips" / f"stock_{sc['scene_index']}_{uuid.uuid4().hex[:6]}.mp4"
    raw_dest.parent.mkdir(parents=True, exist_ok=True)
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.get(url)
        r.raise_for_status()
        raw_dest.write_bytes(r.content)
    norm_dest = _project_dir(project_id) / "clips" / f"scene_{sc['scene_index']}.mp4"
    normalize_and_upscale_clip(raw_dest, norm_dest, max_duration=float(sc["duration_sec"] or 5.0))
    db.update_scene(scene_id, {"video_path": str(norm_dest), "video_status": "done", "image_approved": 1})
    return _serialize_project(db.get_project(project_id))


@app.get("/api/projects/{project_id}/media/{file_path:path}")
def api_serve_media(project_id: str, file_path: str):
    proj_root = _project_dir(project_id).resolve()
    target = (proj_root / file_path).resolve()
    if not str(target).startswith(str(proj_root)) or not target.exists():
        raise HTTPException(status_code=404, detail="File không tồn tại.")
    return FileResponse(target)


@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
