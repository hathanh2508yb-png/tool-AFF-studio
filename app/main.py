"""AffiliStudio v2.0 FastAPI server (binds strictly to 127.0.0.1)."""

from __future__ import annotations

import shutil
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
    COST_TIERS,
    DEFAULT_VOICE_STYLE,
    FLOW_MODELS,
    POV_SETTINGS,
    THEME_VISUALS,
    VOICE_STYLES,
    _build_plan_speech_metrics,
    _extract_dialogue_line,
    build_cost_estimate,
    calculate_win_index,
    check_tiktok_vn_compliance,
    get_voice_profile,
    load_rules,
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
    price_vnd: int = Field(default=129000, ge=1000)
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
    product_price_vnd: int = 129000
    commission_pct: float = 12.0
    theme_color: str = "sky"
    props_text: str = ""
    deal_text: str = ""
    win_index: dict[str, Any] = Field(default_factory=dict)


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
    product_price_vnd: int | None = None
    commission_pct: float | None = None
    theme_color: str | None = None
    props_text: str | None = None
    deal_text: str | None = None
    script: dict[str, Any] | None = None
    posting_pack: dict[str, Any] | None = None
    win_index: dict[str, Any] | None = None


class SceneUpdateRequest(BaseModel):
    prompt_image: str | None = None
    prompt_video: str | None = None
    prompt_flow: str | None = None
    caption_vi: str | None = None
    duration_sec: float | None = None
    render_mode: str | None = None
    image_approved: int | None = None


class RenderFinalRequest(BaseModel):
    voice_option: str = "keep_clip_audio"  # keep_clip_audio | vi-VN-HoaiMyNeural | vi-VN-NamMinhNeural | en-US-AvaNeural | none
    voice_text: str = ""
    bgm_choice: str = "soft_tvc"  # soft_tvc | upbeat_deal | none | custom
    anti_duplicate: bool = False
    keep_clip_audio: bool | None = None
    burn_captions: bool = True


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


def _serialize_project(proj: dict[str, Any]) -> dict[str, Any]:
    pid = proj["id"]
    proj["product_image_url"] = _media_url(pid, proj.get("product_image_path", ""))
    proj["product_image_urls"] = [
        _media_url(pid, p) for p in (proj.get("product_images") or []) if _media_url(pid, p)
    ]
    proj["output_video_url"] = _media_url(pid, proj.get("output_video_path", ""))
    proj["thumbnail_url"] = _media_url(pid, proj.get("thumbnail_path", ""))
    for sc in proj.get("scenes", []):
        sc["image_url"] = _media_url(pid, sc.get("image_path", ""))
        sc["video_url"] = _media_url(pid, sc.get("video_path", ""))
    return proj


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    return {
        "ok": True,
        "app": "AffiliStudio",
        "version": "2.2.0",
        "categories": CATEGORIES,
        "pov_settings": POV_SETTINGS,
        "voice_styles": VOICE_STYLES,
        "flow_models": FLOW_MODELS,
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


@app.post("/api/projects")
def api_create_project(req: ProjectCreateRequest) -> dict[str, Any]:
    settings = db.get_settings()
    est = build_cost_estimate(req.mode, req.cost_tier, int(settings.get("usd_vnd_rate", 25500)))
    data = req.model_dump()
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
    if "voice_style" in updates and updates["voice_style"] != proj.get("voice_style") and (proj.get("scenes") or []):
        script = dict(proj.get("script") or {})
        new_key, new_cfg = get_voice_profile(updates["voice_style"])
        plan_voice = str(script.get("voice_style") or proj.get("voice_style") or "").strip()
        if plan_voice != new_key:
            script["voice_plan_stale"] = True
            script["voice_stale_reason"] = (
                f"Hồ sơ giọng dự án đã đổi sang '{new_cfg['label']}' ({new_cfg['speaker_id']}) "
                f"nhưng kịch bản/prompt các cảnh vẫn đang thuộc '{plan_voice}'. "
                f"Hãy bấm 'Tạo Kịch Bản' (offline 0đ) hoặc cập nhật prompt từng cảnh trước khi copy/export."
            )
            has_existing_clips = any(
                s.get("video_path") and Path(str(s["video_path"])).is_file()
                for s in (proj.get("scenes") or [])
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
    return _serialize_project(updated)


@app.delete("/api/projects/{project_id}")
def api_delete_project(project_id: str) -> dict[str, bool]:
    ok = db.delete_project(project_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    proj_dir = _project_dir(project_id)
    if proj_dir.exists():
        shutil.rmtree(proj_dir, ignore_errors=True)
    return {"deleted": True}


@app.post("/api/projects/{project_id}/upload-product")
async def api_upload_product(project_id: str, file: UploadFile = File(...)) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    ext = Path(file.filename or "product.png").suffix or ".png"
    dest = _project_dir(project_id) / "inputs" / f"product_1{ext.lower()}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(await file.read())
    imgs = [str(dest), *[p for p in (proj.get("product_images") or []) if p != str(dest)]]
    updated = db.update_project(project_id, {"product_image_path": str(dest), "product_images": imgs[:4]})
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
    updated = db.update_project(project_id, {"product_image_path": primary, "product_images": existing})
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
    updated = db.update_project(project_id, {"product_image_path": primary, "product_images": existing})
    return _serialize_project(updated)


@app.get("/api/projects/{project_id}/validated-flow-prompts")
def api_get_validated_flow_prompts(project_id: str, scene_id: str | None = None) -> dict[str, Any]:
    """Validate active voice lock consistency across scenes and return clean prompts ready for clipboard copy."""
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    res = validate_project_flow_prompts(proj, scene_id=scene_id)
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

    cat_label = CATEGORIES.get(proj.get("category", "general"), CATEGORIES["general"])["label"]
    pov_cfg = POV_SETTINGS.get(proj.get("pov_setting", "auto"), POV_SETTINGS["auto"])
    pov_label = pov_cfg["label"]
    pov_lock_vi = pov_cfg.get("layout_lock_vi", "")
    pov_lock_en = pov_cfg.get("layout_lock_en", "")
    flow_label = FLOW_MODELS.get(proj.get("flow_model", "omni_flash"), FLOW_MODELS["omni_flash"])["label"]
    _, voice_cfg = get_voice_profile(proj.get("voice_style"))
    voice_label = voice_cfg["label"]
    voice_lock_en = str(voice_cfg["voice_lock_en"])
    voice_lock_vi = str(voice_cfg["voice_lock_vi"])
    speaker_id = str(voice_cfg.get("speaker_id", ""))
    script_data = proj.get("script") or {}
    speech_warnings = script_data.get("speech_warnings") or []
    clip_mismatch = str(script_data.get("clip_voice_mismatch_warning") or "").strip()
    pp = proj.get("posting_pack") or {}

    lines = [
        "============================================================",
        f"AFFILISTUDIO v2.2 WORKFLOW — GOOGLE FLOW POV ({proj['name']})",
        "============================================================",
        f"- Ngành hàng: {cat_label}",
        f"- Bối cảnh POV: {pov_label}",
        f"- Khóa vị trí cố định mọi cảnh: {pov_lock_vi}",
        f"- Layout Lock (EN): {pov_lock_en}",
        f"- Model Google Flow: {flow_label}",
        f"- Cấu hình: {proj.get('scene_count', 3)} cảnh | Tỷ lệ {proj.get('aspect_ratio', '9:16')} | {proj.get('clip_duration_sec', 8)}s/cảnh",
        f"- Giọng nói: {voice_label} (Mã người nói: {speaker_id})",
        f"- Khóa giọng (VI): {voice_lock_vi}",
        f"- Voice Lock (EN): {voice_lock_en}",
        f"- Số ảnh sản phẩm tham chiếu đã tải: {len(proj.get('product_images') or [])}",
        "- Link Google Flow: https://labs.google/fx/tools/flow",
        "- MẸO KHÓA ĐỒNG NHẤT MÀU & NỀN: Chụp frame cuối Cảnh 1/2 làm ảnh đầu cảnh tiếp theo bằng Frames-to-Video trên Google Flow để giữ màu sản phẩm và vị trí đồ vật nền ổn định nhất.",
        "- LƯU Ý KIỂM NGHE GIỌNG: Khóa giọng trong prompt không đảm bảo Google Flow đọc đúng 100% ở mọi lần tạo; hãy nghe thử từng clip ở Bước 3 trước khi ghép (có thể tạo lại cảnh lệch giọng hoặc đổi sang TTS thống nhất ở Bước 4).",
        "",
    ]
    if clip_mismatch:
        lines.extend([f"- CẢNH BÁO CLIP CŨ: {clip_mismatch}", ""])
    if speech_warnings:
        lines.append("- CẢNH BÁO ĐỘ DÀI LỜI THOẠI (ước tính theo số từ, chưa phải đo audio thật):")
        lines.extend([f"  * {w}" for w in speech_warnings])
        lines.append("")
    for sc in sorted(proj.get("scenes") or [], key=lambda s: int(s.get("scene_index") or 0)):
        lines.extend(
            [
                f"--- {sc['role']} ---",
                f"Chữ hiển thị TikTok: {sc.get('caption_vi', '')}",
                f"Prompt Google Flow:\n{str(sc.get('prompt_flow') or '').strip()}",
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
async def api_generate_plan(project_id: str) -> dict[str, Any]:
    proj = db.get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án.")
    settings = db.get_settings()
    rate = int(settings.get("usd_vnd_rate", 25500))
    prod_img = Path(proj["product_image_path"]) if proj.get("product_image_path") else None
    prod_imgs = [Path(p) for p in (proj.get("product_images") or []) if p]

    plan = await generate_plan_with_gemini(
        api_key=str(settings.get("gemini_api_key", "")),
        gemini_model=str(settings.get("gemini_model", "gemini-2.5-flash")),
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
    )

    scene_rows = []
    for idx, sc in enumerate(plan["scenes"]):
        row = dict(sc)
        if proj["cost_tier"] in ("zero_cost", "google_flow_135k"):
            # Attach available uploaded product images sequentially across scenes
            chosen = prod_imgs[idx] if idx < len(prod_imgs) else prod_img
            if chosen and chosen.exists():
                row["image_path"] = str(chosen)
                row["image_approved"] = 1
        elif sc["render_mode"] in ("reverse_scene1", "smoke_outro_0d"):
            row["image_approved"] = 1
        scene_rows.append(row)

    db.replace_project_scenes(project_id, scene_rows)
    voice_profile = plan.get("voice_profile") or {}
    updated = db.update_project(
        project_id,
        {
            "script": {
                "hook_text": plan["hook_text"],
                "voiceover_vi": plan["voiceover_vi"],
                "voiceover_en": plan["voiceover_en"],
                "brand_outro": plan["brand_outro"],
                "voice_style": plan.get("voice_style") or DEFAULT_VOICE_STYLE,
                "voice_profile": voice_profile,
                "voice_lock_en": voice_profile.get("voice_lock_en", ""),
                "voice_lock_vi": voice_profile.get("voice_lock_vi", ""),
                "voice_disclaimer_vi": plan.get("voice_disclaimer_vi", ""),
                "speech_warnings": plan.get("speech_warnings", []),
                "scene_speech_estimates": plan.get("scene_speech_estimates", []),
                "voice_plan_stale": False,
                "voice_stale_reason": "",
                "planner_source": plan.get("planner_source", "offline"),
            },
            "posting_pack": plan["posting_pack"],
            "estimated_cost_vnd": plan["cost_estimate"]["with_reserve_vnd"],
            "status": "planned",
        },
    )
    return _serialize_project(updated)


@app.put("/api/projects/{project_id}/scenes/{scene_id}")
def api_update_scene(project_id: str, scene_id: str, req: SceneUpdateRequest) -> dict[str, Any]:
    proj = db.get_project(project_id)
    sc = db.get_scene(scene_id)
    if not proj or not sc or sc["project_id"] != project_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy cảnh.")
    updates = req.model_dump(exclude_none=True)
    if "prompt_flow" in updates:
        pov_cfg = POV_SETTINGS.get(proj.get("pov_setting", "auto"), POV_SETTINGS["auto"])
        chk = validate_flow_prompt_against_voice(
            prompt_flow=updates["prompt_flow"],
            voice_style=proj.get("voice_style"),
            scene_label=f"Cảnh {sc['scene_index']}",
            expected_layout_lock=str(pov_cfg.get("layout_lock_en", "")),
            product_name=str(proj.get("name") or ""),
        )
        if not chk["ok"]:
            raise HTTPException(status_code=400, detail=" ".join(chk["errors"]))

    db.update_scene(scene_id, updates)

    if "prompt_flow" in updates:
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

            candidate_proj = {**fresh_proj, "script": {**script, "voice_plan_stale": False}}
            if all(
                validate_flow_prompt_against_voice(
                    str(s.get("prompt_flow") or ""),
                    active_key,
                    scene_label=f"Cảnh {s.get('scene_index')}",
                    expected_layout_lock=str(
                        POV_SETTINGS.get(fresh_proj.get("pov_setting", "auto"), POV_SETTINGS["auto"]).get("layout_lock_en", "")
                    ),
                    product_name=str(fresh_proj.get("name") or ""),
                )["ok"]
                for s in fresh_scenes
            ) and validate_project_flow_prompts(candidate_proj).get("ok"):
                script["voice_plan_stale"] = False
                script["voice_stale_reason"] = ""
                script["voice_style"] = active_key
                script["voice_profile"] = {**voice_cfg, "key": active_key}
                script["voice_lock_en"] = str(voice_cfg["voice_lock_en"])
                script["voice_lock_vi"] = str(voice_cfg["voice_lock_vi"])

            db.update_project(project_id, {"script": script})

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
    db.update_scene(
        scene_id,
        {
            "video_path": str(norm_dest),
            "video_status": "done",
            "image_approved": 1,
            "error_message": "",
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


@app.post("/api/projects/{project_id}/render-final")
async def api_render_final(project_id: str, req: RenderFinalRequest) -> dict[str, Any]:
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
                detail=f"Chưa đủ clip cho toàn bộ cảnh: thiếu {', '.join(missing_labels)}. Cần nạp đủ {expected_count}/{expected_count} cảnh trước khi xuất video.",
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

    out_dir = _project_dir(project_id) / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = out_dir / "final_tiktok_9_16.mp4"
    thumb_jpg = out_dir / "thumbnail.jpg"
    staging_mp4 = out_dir / "_staging_final_tiktok_9_16.mp4"
    staging_thumb = out_dir / "_staging_thumbnail.jpg"
    staging_vo = out_dir / "_staging_voiceover.mp3"
    staging_pack_dir = out_dir / "_staging_pack"

    keep_clip_audio = req.keep_clip_audio if req.keep_clip_audio is not None else (req.voice_option == "keep_clip_audio")
    vo_path: Path | None = None
    tts_res: dict[str, Any] = {"ok": False, "bytes": 0, "reason": "kept_clip_audio" if keep_clip_audio else "voice_disabled"}

    try:
        if not keep_clip_audio and req.voice_option != "none":
            script_data = proj.get("script") or {}
            vo_text = req.voice_text.strip() or (
                script_data.get("voiceover_en", "")
                if req.voice_option.startswith("en-")
                else script_data.get("voiceover_vi", "")
            )
            if not vo_text.strip():
                raise HTTPException(status_code=400, detail="Chưa có lời thoại TTS. Hãy nhập lời thoại hoặc chuyển sang giữ âm thanh gốc / tắt giọng đọc.")
            tts_res = await synthesize_voiceover_edge_tts(vo_text, req.voice_option, staging_vo)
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
        if req.bgm_choice == "none":
            bgm_path = None
        elif req.bgm_choice == "custom":
            custom_matches = list((_project_dir(project_id) / "inputs").glob("custom_bgm.*"))
            if not custom_matches:
                raise HTTPException(
                    status_code=400,
                    detail="Bạn đã chọn nhạc MP3 riêng nhưng chưa tải file nhạc lên. Hãy tải MP3 hoặc chọn nhạc có sẵn / Tắt nhạc nền.",
                )
            bgm_path = custom_matches[0]
        elif req.bgm_choice in bgms:
            bgm_path = bgms[req.bgm_choice]
        else:
            raise HTTPException(status_code=400, detail=f"Tùy chọn nhạc nền không hợp lệ: {req.bgm_choice}")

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
        shutil.move(str(staging_srt), str(out_dir / "subtitles.srt"))
        shutil.move(str(staging_pack_txt), str(out_dir / "posting_pack.txt"))
        if vo_path is not None and staging_vo.is_file():
            shutil.move(str(staging_vo), str(out_dir / "voiceover.mp3"))

        updated = db.update_project(
            project_id,
            {
                "output_video_path": str(final_mp4),
                "thumbnail_path": str(thumb_jpg),
                "status": "completed",
            },
        )
        serialized = _serialize_project(updated)
        serialized["final_probe"] = info
        serialized["timeline_warnings"] = info.get("timeline_warnings", [])
        serialized["audio_report"] = {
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
