"""Offline regression tests for TASK-009 r2: unified structure-aware 3-scene Flow prompt generation, continuity, and SFX sync."""

from __future__ import annotations

import io
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, main  # noqa: E402
from app.intelligence import (  # noqa: E402
    CATEGORIES,
    SCENE_PROGRESSIONS,
    _extract_dialogue_line,
    detect_product_structure,
    generate_offline_plan,
    resolve_scene_action_specs,
    validate_and_enforce_plan_locks,
    validate_project_flow_prompts,
)


def _setup_client(tmp_path: Path, monkeypatch) -> TestClient:
    temp_data = tmp_path / "data"
    temp_data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db, "DATA_DIR", temp_data)
    monkeypatch.setattr(db, "DB_PATH", temp_data / "affili_studio.db")
    db.init_db()
    return TestClient(main.app)


def _png_bytes(color: str = "crimson") -> bytes:
    img = Image.new("RGB", (64, 64), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_1_all_7_categories_3_scene_continuity_and_sync(tmp_path: Path, monkeypatch) -> None:
    """Every product group generates valid 3x8s prompts synchronized across SCENE_PROGRESSIONS, actions, sfx_cues, join points 1->2 & 2->3, and speech timing."""
    client = _setup_client(tmp_path, monkeypatch)
    for cat_key, cat_cfg in CATEGORIES.items():
        # Verify module-level sync between SCENE_PROGRESSIONS and CATEGORIES[actions/sfx_cues]
        assert len(SCENE_PROGRESSIONS[cat_key]) == 5
        assert len(cat_cfg["actions"]) == 5
        assert len(cat_cfg["sfx_cues"]) == 5
        for idx in range(5):
            assert SCENE_PROGRESSIONS[cat_key][idx]["start"] in cat_cfg["actions"][idx]
            assert SCENE_PROGRESSIONS[cat_key][idx]["end"] in cat_cfg["actions"][idx]

        proj = client.post(
            "/api/projects",
            json={
                "name": cat_cfg["example_name"],
                "brand_name": "TestBrand",
                "category": cat_key,
                "pov_setting": "auto",
                "voice_style": "female_north",
                "scene_count": 3,
                "clip_duration_sec": 8,
                "aspect_ratio": "9:16",
                "flow_model": "omni_flash",
                "product_price_vnd": 199000,
                "props_text": cat_cfg["example_props"],
            },
        ).json()
        pid = proj["id"]
        assert (
            client.post(
                f"/api/projects/{pid}/upload-products",
                files=[("files", ("anchor_1.png", _png_bytes(), "image/png"))],
            ).status_code
            == 200
        )
        planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
        assert planned["script"]["speech_warnings"] == [], (cat_key, planned["script"]["speech_warnings"])

        scenes = planned["scenes"]
        assert len(scenes) == 3
        for sc in scenes:
            pf = sc["prompt_flow"]
            assert pf.count("CONTINUITY LOCK") == 1
            assert pf.count("CONSISTENCY LOCK:") == 1
            assert pf.count("VOICE CONSISTENCY LOCK") == 1
            assert "Start:" in pf and "End:" in pf and "Audio:" in pf
            assert "max 2 hands" in pf.lower()

        # Both join points (Scene 1 -> 2 and Scene 2 -> 3) explicitly continue from previous scene end
        assert "continue" in scenes[1]["prompt_flow"].lower()
        assert "continue" in scenes[2]["prompt_flow"].lower()
        assert "do not point at cart" in scenes[2]["prompt_flow"].lower()

        vp = client.get(f"/api/projects/{pid}/validated-flow-prompts")
        assert vp.status_code == 200, (cat_key, vp.text)
        pack = client.get(f"/api/projects/{pid}/export-flow-pack")
        assert pack.status_code == 200, (cat_key, pack.text)


def test_2_liquid_wand_lipstick_3_scenes_ingredients_ftv_nospeech_and_stick_lip(tmp_path: Path, monkeypatch) -> None:
    """Liquid-wand lipstick fixes 2-cap/palm/premature-color bugs across Ingredients and Frames-to-Video, keeps solid stick lip separate, and preserves dynamic names/settings."""
    client = _setup_client(tmp_path, monkeypatch)
    # A. 3CE 3x8s Ingredients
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
            "flow_model": "omni_flash",
            "product_price_vnd": 246000,
            "props_text": "chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh",
        },
    ).json()
    pid = proj["id"]
    client.post(
        f"/api/projects/{pid}/upload-products",
        files=[("files", ("3ce_closed.png", _png_bytes("brown"), "image/png"))],
    )
    planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    s1, s2, s3 = [sc["prompt_flow"] for sc in planned["scenes"]]

    # Scene 1: closed photo used as visual reference; uncapped tube upright at upper left + smooth oval doe-foot wand + palm down
    assert "One uncapped lip tube stands upright and still on the upper-left tabletop throughout" in s1
    assert "Match the tube and cap to the reference. The only cap is the wand handle in the right hand." in s1
    assert "slightly flattened oval doe-foot tip with a smooth, fine velvet surface" in s1
    assert "free of ridges, teeth or spiral bristles" in s1
    assert "left hand rests palm down" in s1 and "clean and completely unmarked" in s1
    assert "no cap click or opening sound" in s1.lower()
    assert "open the cap" not in s1.lower()
    assert "outside the crop" not in s1.lower()

    # Scene 2: keeps exact upper-left tube & smooth oval doe-foot tip, timed beats in strict order, no blending/palm/open cap/duplicate speech
    assert "One uncapped lip tube stands upright and still on the upper-left tabletop throughout" in s2
    assert "slightly flattened oval doe-foot tip with a smooth, fine velvet surface" in s2
    assert "outside the crop" not in s2.lower()
    assert "never return wand to tube neck" in s2.lower()
    assert "Loaded wand tip hovers just above the bare skin" in s2
    i1 = s2.index("0–3s: Say “Mình quẹt nhẹ một nét thôi.” Left hand still.")
    i2 = s2.index("3–4s: Lift straight up. The stripe stops growing at lift-off.")
    i3 = s2.index("4–6.5s: Hold the wand at frame right. With the finished swatch visible, say “Một lớp trên tay mình đây.”")
    i4 = s2.index("6.5–8s: Hold this pose in silence.")
    assert i1 < i2 < i3 < i4
    assert s2.count("Mình quẹt nhẹ một nét thôi.") == 1
    assert s2.count("Một lớp trên tay mình đây.") == 1
    assert "Dialogue (" not in s2
    assert "tán nhẹ" not in s2.lower()
    assert "no cap click" in s2.lower()
    assert _extract_dialogue_line(s2) == "Mình quẹt nhẹ một nét thôi. Một lớp trên tay mình đây."

    # Scene 3: keeps tube and wand in exact position, gently tilts left hand to show swatch, no cart pointing
    assert "Hold the wand motionless at frame right" in s3
    assert "Tilt the left hand slightly toward the light once" in s3
    assert "do not point at cart" in s3.lower()
    assert "no cap click or second swatch sound" in s3.lower()

    # B. Dynamic liquid-wand lipstick (non-3CE, non-auto, Lite, no_speech)
    lite_plan = generate_offline_plan(
        product_name="Romand Blur Fudge Lip Tint 04",
        brand_name="Romand",
        price_vnd=189000,
        props_text="",
        deal_text="",
        theme_color="sky",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="makeup",
        pov_setting="desk",
        voice_style="no_speech",
        flow_model="veo3_lite",
        product_images=["romand.png"],
    )
    assert lite_plan["voiceover_vi"] == ""
    for sc in lite_plan["scenes"]:
        pf = sc["prompt_flow"]
        assert "3CE" not in pf
        assert "silver" not in pf.lower()
        assert "Say" not in pf
        assert "STRICT NO-SPEECH" in pf

    # C. Frames-to-Video starting from closed photo: Scene 1 opens and lifts wand once, ending in Scene 2 pose
    ftv_plan = generate_offline_plan(
        product_name="Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        brand_name="3CE",
        price_vnd=246000,
        props_text="",
        deal_text="",
        theme_color="sky",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="makeup",
        flow_model="omni_flash",
        continuity_profile={"workflow_mode": "frames_to_video"},
        product_images=["3ce_closed.png"],
    )
    ftv_s1 = ftv_plan["scenes"][0]["prompt_flow"]
    assert "Closed tube stands upright on the tabletop matching the first-frame photo" in ftv_s1
    assert "Unscrew and lift the single cap-wand smoothly from the tube" in ftv_s1
    assert "Soft single cap unscrew and smooth wand pull once" in ftv_s1
    assert "From the first frame, one open tube" not in ftv_s1

    # D. Solid stick lipstick NEVER receives liquid-wand cues
    assert detect_product_structure("makeup", "Son Thỏi Lì Matte 05", "") == "makeup_stick_lip"
    stick_plan = generate_offline_plan(
        product_name="Son Thỏi Lì Matte 05",
        brand_name="Luxe",
        price_vnd=210000,
        props_text="",
        deal_text="",
        theme_color="rose",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="makeup",
        product_images=["stick.png"],
    )
    stick_all = "\n".join(sc["prompt_flow"] for sc in stick_plan["scenes"]).lower()
    assert "wand" not in stick_all
    assert "0–3s:" not in stick_all
    assert "solid lipstick bullet" in stick_all


def test_3_structure_safety_shirt_without_compartments_and_unverified_devices(tmp_path: Path, monkeypatch) -> None:
    """Shirts without compartments never invent zippers/pockets; unverified home/tech items never invent buttons, lids, or lights."""
    client = _setup_client(tmp_path, monkeypatch)
    # Shirt without compartments
    assert detect_product_structure("fashion", "Áo Thun Cotton Form Rộng", "") == "fashion_garment"
    shirt_proj = client.post(
        "/api/projects",
        json={
            "name": "Áo Thun Cotton Form Rộng",
            "brand_name": "LocalWear",
            "category": "fashion",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
        },
    ).json()
    spid = shirt_proj["id"]
    client.post(f"/api/projects/{spid}/upload-products", files=[("files", ("shirt.png", _png_bytes("white"), "image/png"))])
    shirt_plan = client.post(f"/api/projects/{spid}/generate-plan", json={"offline_only": True}).json()
    assert shirt_plan["script"]["speech_warnings"] == []
    shirt_pack = client.get(f"/api/projects/{spid}/export-flow-pack").text.lower()
    shirt_prompts = "\n".join(sc["prompt_flow"] for sc in shirt_plan["scenes"]).lower()
    for bad in ("unzip", "zipper", "clasp", "compartment", "mở khóa", "ngăn"):
        assert bad not in shirt_pack, f"Unexpected bag term {bad!r} in shirt pack"
        assert bad not in shirt_prompts, f"Unexpected bag term {bad!r} in shirt prompts"
    assert "fabric" in shirt_prompts and "tabletop" in shirt_prompts
    assert "mình cầm cận chất vải và đường may nhé." in shirt_plan["script"]["voiceover_vi"].lower()

    # Devices without known buttons/lids/lights
    for cat_k, name in (("home", "Kệ Inox Nhà Bếp Đa Năng"), ("tech", "Giá Đỡ Nhôm Điện Thoại")):
        plan = generate_offline_plan(
            product_name=name,
            brand_name="Basic",
            price_vnd=120000,
            props_text="",
            deal_text="",
            theme_color="sky",
            mode="google_flow_135k",
            cost_tier="google_flow_135k",
            category=cat_k,
            product_images=["item.png"],
        )
        # Positive action text (before 'Do not' guidance) must not claim buttons, lids, or LEDs
        pos_blocks = [sc["prompt_flow"].split("KEEP:")[1].lower() for sc in plan["scenes"]]
        joined_actions = "\n".join(pos_blocks)
        assert "press button" not in joined_actions
        assert "open the existing lid" not in joined_actions
        assert not re.search(r"\bled\b", joined_actions) and "indicator" not in joined_actions
        assert "bấm chạy thử" not in plan["voiceover_vi"].lower()
        assert "mở nắp" not in plan["voiceover_vi"].lower()


def test_4_regeneration_user_dialogue_preservation_and_gemini_lock_sync(tmp_path: Path, monkeypatch) -> None:
    """Regenerating plans, saving user-edited dialogue on Scene 2, and validating Gemini candidates stay synchronized cleanly."""
    client = _setup_client(tmp_path, monkeypatch)
    proj = client.post(
        "/api/projects",
        json={
            "name": "Son Kem Lì Regen Test",
            "brand_name": "3CE",
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "flow_model": "omni_flash",
            "props_text": "son kem lì",
        },
    ).json()
    pid = proj["id"]
    client.post(f"/api/projects/{pid}/upload-products", files=[("files", ("lip.png", _png_bytes(), "image/png"))])

    p1 = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    p2 = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    assert [s["prompt_flow"] for s in p1["scenes"]] == [s["prompt_flow"] for s in p2["scenes"]]

    # User customizes the two timed dialogue quotes on Scene 2 via PUT scene
    s2 = p2["scenes"][1]
    custom_s2 = (
        s2["prompt_flow"]
        .replace("Mình quẹt nhẹ một nét thôi.", "Mình thử nhẹ lên tay nhé.")
        .replace("Một lớp trên tay mình đây.", "Màu lên tay cực êm luôn.")
    )
    upd = client.put(f"/api/projects/{pid}/scenes/{s2['id']}", json={"prompt_flow": custom_s2})
    assert upd.status_code == 200, upd.text
    reloaded = client.get(f"/api/projects/{pid}").json()
    assert "Mình thử nhẹ lên tay nhé. Màu lên tay cực êm luôn." in reloaded["script"]["voiceover_vi"]
    assert client.get(f"/api/projects/{pid}/validated-flow-prompts").status_code == 200

    # A model rewrite must not substitute a different action or a longer line.
    base = generate_offline_plan(
        product_name="Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        brand_name="3CE",
        price_vnd=246000,
        props_text="son kem",
        deal_text="",
        theme_color="sky",
        mode="google_flow_135k",
        cost_tier="google_flow_135k",
        category="makeup",
        product_images=["lip.png"],
    )
    cand = {
        "voiceover_vi": base["voiceover_vi"],
        "scenes": [
            {
                "scene_index": 1,
                "prompt_flow": base["scenes"][0]["prompt_flow"],
                "prompt_image": base["scenes"][0]["prompt_image"],
                "prompt_video": base["scenes"][0]["prompt_video"],
                "caption_vi": base["scenes"][0]["caption_vi"],
            },
            {
                "scene_index": 2,
                "prompt_flow": base["scenes"][1]["prompt_flow"].replace(
                    "Mình quẹt nhẹ một nét thôi.",
                    "Mình quẹt thử một nét rất dài rất dài khiến câu thoại vượt ngưỡng hai mươi tám tiếng để kiểm tra rút ngắn tự động nhé.",
                ).replace("Lower the flat tip to bare skin", "Wipe the tip on the bottle rim."),
                "prompt_image": base["scenes"][1]["prompt_image"],
                "prompt_video": base["scenes"][1]["prompt_video"],
                "caption_vi": base["scenes"][1]["caption_vi"],
            },
            {
                "scene_index": 3,
                "prompt_flow": base["scenes"][2]["prompt_flow"],
                "prompt_image": base["scenes"][2]["prompt_image"],
                "prompt_video": base["scenes"][2]["prompt_video"],
                "caption_vi": base["scenes"][2]["caption_vi"],
            },
        ],
    }
    enforced, notes, fell_back = validate_and_enforce_plan_locks(
        candidate_parsed=cand,
        base_plan=base,
        voice_style="female_north",
        pov_setting="auto",
        product_name="Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        clip_duration_sec=8,
    )
    assert not fell_back
    assert "Wipe the tip" not in enforced["scenes"][1]["prompt_flow"]
    assert _extract_dialogue_line(enforced["scenes"][1]["prompt_flow"]) == "Mình quẹt nhẹ một nét thôi. Một lớp trên tay mình đây."
    assert "Dialogue (" not in enforced["scenes"][1]["prompt_flow"]


def test_5_compact_copy_output_lipstick_and_shirt_offline(tmp_path: Path, monkeypatch) -> None:
    """TASK-009 r3: copied/exported Flow prompts are compact and deduplicated while preserving internal locks, r2 logic, active @Voice tags, and Boss dialogue edits."""
    client = _setup_client(tmp_path, monkeypatch)
    # 1. 3CE 3x8s lipstick (Omni Flash + @GiongChinhReview)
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
            "flow_model": "omni_flash",
            "product_price_vnd": 246000,
            "props_text": "chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh",
        },
    ).json()
    pid = proj["id"]
    client.post(f"/api/projects/{pid}/upload-products", files=[("files", ("3ce_closed.png", _png_bytes("brown"), "image/png"))])
    planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    internal_scenes = planned["scenes"]

    # Internal stored prompts stay intact
    for sc in internal_scenes:
        assert "CONTINUITY LOCK" in sc["prompt_flow"]
        assert "VOICE CONSISTENCY LOCK" in sc["prompt_flow"]

    vp_all = client.get(f"/api/projects/{pid}/validated-flow-prompts")
    assert vp_all.status_code == 200, vp_all.text
    vp_data = vp_all.json()
    copied_scenes = vp_data["scenes"]
    assert len(copied_scenes) == 3
    pack_text = client.get(f"/api/projects/{pid}/export-flow-pack").text

    forbidden_in_copy = (
        "FLOW WORKFLOW",
        "CONTINUITY LOCK",
        "FIXED LAYOUT LOCK",
        "CONSISTENCY LOCK",
        "VOICE CONSISTENCY LOCK",
        "[Omni Flash",
        "NOT a Start Frame",
        "select @",
        "ONLY if your Flow",
        "Dialogue (",
    )
    for idx, cs in enumerate(copied_scenes):
        raw_len = len(internal_scenes[idx]["prompt_flow"])
        cpf = cs["prompt_flow"]
        assert len(cpf) < 2650
        assert len(cpf) < raw_len * 0.55
        assert cpf == client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": cs["id"]}).json()["prompt_flow"]
        assert cpf in vp_data["copy_all_text"]
        assert cpf in pack_text
        for bad in forbidden_in_copy:
            assert bad not in cpf, f"Found {bad!r} in copied scene {idx+1}: {cpf}"
        assert cpf.count("Start:") == 1
        assert cpf.count("End:") == 1
        assert cpf.count("Audio:") == 1
        assert cpf.count("Voice (@GiongChinhReview):") == 1

    c1, c2, c3 = [x["prompt_flow"] for x in copied_scenes]
    assert c2.count("0–3s:") == 1
    assert c2.count("Mình quẹt nhẹ một nét thôi.") == 1
    assert c2.count("Một lớp trên tay mình đây.") == 1
    assert "Do not point at cart." in c3

    # Boss edits dialogue on Scene 1 & Scene 2 -> preserved verbatim in copied output
    s1_edited = internal_scenes[0]["prompt_flow"].replace(
        'Son 3CE này lên tay có giống màu trên đầu cọ không nhỉ?',
        "Son kem 3CE vỏ mịn xinh lắm nha.",
    )
    s2_edited = internal_scenes[1]["prompt_flow"].replace(
        "Mình quẹt nhẹ một nét thôi.",
        "Mình quẹt thử lên tay nha.",
    )
    assert client.put(f"/api/projects/{pid}/scenes/{internal_scenes[0]['id']}", json={"prompt_flow": s1_edited}).status_code == 200
    assert client.put(f"/api/projects/{pid}/scenes/{internal_scenes[1]['id']}", json={"prompt_flow": s2_edited}).status_code == 200
    vp_edited = client.get(f"/api/projects/{pid}/validated-flow-prompts").json()
    assert "Son kem 3CE vỏ mịn xinh lắm nha." in vp_edited["scenes"][0]["prompt_flow"]
    assert "Mình quẹt thử lên tay nha." in vp_edited["scenes"][1]["prompt_flow"]

    # Veo 3.1 Lite -> zero @ in copied output
    client.put(f"/api/projects/{pid}", json={"flow_model": "veo3_lite"})
    client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True})
    vp_lite = client.get(f"/api/projects/{pid}/validated-flow-prompts").json()
    assert "@" not in vp_lite["copy_all_text"]

    # 2. Shirt without compartments (fashion_garment)
    shirt = client.post(
        "/api/projects",
        json={
            "name": "Áo Thun Cotton Form Rộng",
            "brand_name": "LocalWear",
            "category": "fashion",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
        },
    ).json()
    spid = shirt["id"]
    client.post(f"/api/projects/{spid}/upload-products", files=[("files", ("shirt.png", _png_bytes("white"), "image/png"))])
    client.post(f"/api/projects/{spid}/generate-plan", json={"offline_only": True})
    vp_shirt = client.get(f"/api/projects/{spid}/validated-flow-prompts").json()
    shirt_copy_all = vp_shirt["copy_all_text"]
    assert "Mình cầm cận chất vải và đường may nhé." in shirt_copy_all
    assert "Garment rests smoothly on the tabletop." in vp_shirt["scenes"][1]["prompt_flow"]
    assert "Garment rests in close-up on the tabletop showing fabric weave and seams." in vp_shirt["scenes"][2]["prompt_flow"]
    for bad in ("unzip", "zipper", "clasp", "compartment", "mở khóa", "ngăn", "FLOW WORKFLOW", "CONTINUITY LOCK"):
        assert bad.lower() not in shirt_copy_all.lower()


def test_6_ingredients_independent_start_and_ftv_unchanged(tmp_path: Path, monkeypatch) -> None:
    """TASK-011: Ingredients copied Start omits 'Continue from Scene N' prefixes and clarifies liquid-wand Scene 2 cap-wand relation, while Frames-to-Video retains the real frame and tube."""
    client = _setup_client(tmp_path, monkeypatch)
    # 1. Lite 8s Ingredients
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
            "product_price_vnd": 246000,
        },
    ).json()
    pid = proj["id"]
    client.post(f"/api/projects/{pid}/upload-products", files=[("files", ("3ce_closed.png", _png_bytes("brown"), "image/png"))])
    client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True})
    ing_scenes = client.get(f"/api/projects/{pid}/validated-flow-prompts").json()["scenes"]

    s1, s2, s3 = [x["prompt_flow"] for x in ing_scenes]
    for pf in (s1, s2, s3):
        assert "Continue directly from Scene" not in pf
        assert "Continue from Scene" not in pf
        assert "@" not in pf

    # Regression: failed clip started already painted, wiped the brush on the tube mouth,
    # dropped the tube out of frame, or rendered a ridged/mascara-like brush head.
    s1_end = s1.split("End: ")[1].splitlines()[0]
    s2_start = s2.split("Start: ")[1].splitlines()[0]
    s2_end = s2.split("End: ")[1].splitlines()[0]
    s3_start = s3.split("Start: ")[1].splitlines()[0]
    assert "clean and completely unmarked" in s2_start and "stripe" not in s2_start
    assert "Loaded wand tip hovers just above the bare skin on the center of the back of the left hand (mid-hand, well below the knuckles)" in s2_start
    for pf in (s1, s2, s3):
        assert "outside the crop" not in pf.lower()
        assert "One uncapped lip tube stands upright and still on the upper-left tabletop throughout" in pf
        assert "elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface" in pf
        assert "soft beveled edge" in pf
        assert "spiral bristles" not in pf.lower()
    # Individual scene copy also carries the same tube & wand tip cues
    s2_single = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": ing_scenes[1]["id"]}).json()["prompt_flow"]
    assert s2_single == s2
    # Both join points match cleanly: Scene 1 End -> Scene 2 Start and Scene 2 End -> Scene 3 Start
    assert s1_end == s2_start
    assert s2_end == s3_start
    order = [
        "Lower the flat tip to bare skin on the center of the back of the left hand (mid-hand, well below the knuckles) at 1s",
        "Glide once 2 cm across the center of the back of the hand in 2s",
        "only where the tip has touched", "Skin ahead stays bare",
        "Lift straight up", "stops growing at lift-off", "Then move right",
        "Một lớp trên tay mình đây.",
    ]
    positions = [s2.index(part) for part in order]
    assert positions == sorted(positions)
    assert s2.count("“") == 2
    assert "Only room tone in gaps" in s2 and "No echo or background voices" in s2
    assert "do not return the wand to the tube neck" in s2.lower()
    assert "single-cap wand" not in s2

    # 1b. Boss customizes Scene 2 Start with specific position/direction -> preserved verbatim in copy output
    s2_id = ing_scenes[1]["id"]
    raw_s2 = client.get(f"/api/projects/{pid}").json()["scenes"][1]["prompt_flow"]
    custom_start_line = "One open tube stands upright on the right side of the tabletop facing slightly left, wand held in right hand."
    raw_s2_custom = re.sub(r"(?m)^Start:\s*.+$", f"Start: {custom_start_line}", raw_s2, count=1)
    assert client.put(f"/api/projects/{pid}/scenes/{s2_id}", json={"prompt_flow": raw_s2_custom}).status_code == 200
    s2_custom_copy = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s2_id}).json()["prompt_flow"]
    assert f"Start: {custom_start_line}" in s2_custom_copy

    # 2. Frames-to-Video keeps cross-scene join phrasing untouched
    client.put(f"/api/projects/{pid}", json={"continuity_profile": {"workflow_mode": "frames_to_video"}})
    client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True})
    ftv_scenes = client.get(f"/api/projects/{pid}/validated-flow-prompts").json()["scenes"]
    assert "Continue directly from Scene 1 end pose:" in ftv_scenes[1]["prompt_flow"]
    assert "Continue directly from Scene 2 end pose:" in ftv_scenes[2]["prompt_flow"]
    assert "outside the crop" not in ftv_scenes[1]["prompt_flow"]
    assert "beyond the wand path" in ftv_scenes[1]["prompt_flow"]
    assert "only where the tip has touched" in ftv_scenes[1]["prompt_flow"]



def test_lip_clay_with_food_default_create_edit_and_export(tmp_path: Path, monkeypatch) -> None:
    """Reproduce the actual title without preselecting makeup, then reuse a food project."""
    client = _setup_client(tmp_path, monkeypatch)
    name = "Son kem bùn mịn lì 3CE Hazy Lip Clay 4g"
    for reuse in (False, True):
        payload = {"name": CATEGORIES["food"]["example_name"] if reuse else name,
                   "flow_model": "veo3_lite", "voice_style": "female_north"}
        proj = client.post("/api/projects", json=payload).json()
        url = f"/api/projects/{proj['id']}"
        client.post(url + "/upload-products", files=[
            ("files", ("reference.png", _png_bytes(), "image/png"))
        ]).raise_for_status()
        if reuse:
            old = client.post(url + "/generate-plan", json={"offline_only": True}).json()
            assert old["script"]["effective_category"] == "food"
            proj = client.put(url, json={
                "name": name, "category": "food", "props_text": "Vỏ nhám",
                "deal_text": CATEGORIES["food"]["example_deal"],
            }).json()
            assert proj["props_text"] == "Vỏ nhám" and proj["deal_text"] == ""
        assert proj["category"] == "makeup"
        plan = client.post(url + "/generate-plan", json={"offline_only": True}).json()
        assert plan["script"]["effective_category"] == "makeup"
        assert client.get(url).json()["category"] == "makeup"
        copied = client.get(url + "/validated-flow-prompts", params={
            "scene_id": plan["scenes"][1]["id"]
        })
        copied.raise_for_status()
        s2 = copied.json()["prompt_flow"]
        pack = client.get(url + "/export-flow-pack")
        pack.raise_for_status()
        assert name in s2 and s2 in pack.text
        assert "outside the crop" not in s2.lower()
        assert "One uncapped lip tube stands upright and still on the upper-left tabletop throughout" in s2
        assert "elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface" in s2
        assert "only where the tip has touched" in s2
        assert s2.index("Mình quẹt nhẹ một nét thôi.") < s2.index("Một lớp trên tay mình đây.")
        for phrase in ("Sealed food item", "visible food appearance", "phần món bên ngoài", "mochi"):
            assert phrase.casefold() not in pack.text.casefold()


def test_title_inference_avoids_weak_signals_and_respects_lipstick_format() -> None:
    import unicodedata
    from app.intelligence import _detect_effective_category

    for name in ("SON KEM", "Son   kem lì", "Matte Lip-Clay", unicodedata.normalize("NFD", "Son bùn")):
        assert detect_product_structure("food", name) == "makeup_liquid_wand"
    assert detect_product_structure("food", "Son thỏi lì 05") == "makeup_stick_lip"
    for name in ("Bánh hình thỏi son", "Kẹo son kem", "Lipton", "Tyson", "Đầu cọ", "Hộp đựng son kem"):
        assert _detect_effective_category("food", name, "màu như son kem") == "food"


def test_three_shot_spoken_review_without_a_price(tmp_path: Path, monkeypatch) -> None:
    """Omitting or clearing the price must leave no default amount in newly generated copy."""
    client = _setup_client(tmp_path, monkeypatch)
    product = {
        "name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g", "brand_name": "3CE",
        "category": "makeup", "flow_model": "veo3_lite", "voice_style": "female_north",
        "scene_count": 3, "clip_duration_sec": 8,
    }
    project = client.post("/api/projects", json=product).json()
    assert project["product_price_vnd"] == 0
    url = f"/api/projects/{project['id']}"
    client.post(f"{url}/upload-products", files=[("files", ("ref.png", _png_bytes(), "image/png"))]).raise_for_status()

    def generate():
        return client.post(f"{url}/generate-plan", json={"offline_only": True}).raise_for_status().json()

    def check_no_price(plan):
        copied = client.get(f"{url}/validated-flow-prompts").raise_for_status().json()
        prompts = [sc["prompt_flow"] for sc in copied["scenes"]]
        assert all(hint in pf for hint, pf in zip(("curiosity", "pace", "soften"), prompts))
        assert all(pf in copied["copy_all_text"] for pf in prompts)
        assert "129" not in str(plan["posting_pack"]) + str([sc["caption_vi"] for sc in plan["scenes"]])
        assert "nghìn" not in copied["copy_all_text"] and "0 đồng" not in copied["copy_all_text"]
        lines = [_extract_dialogue_line(sc["prompt_flow"]) for sc in plan["scenes"]]
        assert lines[0] == "Son 3CE này lên tay có giống màu trên đầu cọ không nhỉ?"
        assert lines[1] == "Mình quẹt nhẹ một nét thôi. Một lớp trên tay mình đây."
        assert "nghiêng tay" in lines[2] and "giỏ" in lines[2]
        assert " ".join(lines) == plan["script"]["voiceover_vi"]
        assert not plan["script"]["speech_warnings"]

    initial = generate()
    check_no_price(initial)
    for amount, price in [(129000, "129 nghìn đồng"), (89000, "89 nghìn đồng"), (129500, "129 nghìn 500 đồng")]:
        client.put(url, json={"product_price_vnd": amount}).raise_for_status()
        plan = generate()
        assert not plan["script"]["speech_warnings"]
        assert [sc["prompt_flow"] for sc in plan["scenes"][:2]] == [
            sc["prompt_flow"] for sc in initial["scenes"][:2]
        ]
        last = plan["scenes"][2]
        line = _extract_dialogue_line(last["prompt_flow"])
        assert line.count(price) == 1
        assert line.index("nghiêng tay") < line.index(price) < line.index("giỏ")
        if amount == 129000:
            assert line == "Mình nghiêng tay nha. Giá chỉ 129 nghìn đồng. Ưng thì xem giỏ nhé."
        assert plan["script"]["voiceover_vi"].endswith(line)
        copy = client.get(f"{url}/validated-flow-prompts", params={"scene_id": last["id"]}).raise_for_status()
        assert copy.json()["prompt_flow"].count(line) == 1
        assert line in client.get(f"{url}/export-flow-pack").raise_for_status().text
    client.put(url, json={"product_price_vnd": 0}).raise_for_status()
    check_no_price(generate())
    assert client.get(url).json()["product_price_vnd"] == 0


def test_two_lip_photos_keep_roles_in_each_copy(tmp_path: Path, monkeypatch) -> None:
    client = _setup_client(tmp_path, monkeypatch)
    proj = client.post("/api/projects", json={
        "name": "Son kem 3CE Hazy Lip Clay 4g", "brand_name": "3CE", "category": "makeup",
        "flow_model": "veo3_lite", "product_price_vnd": 129000, "scene_count": 3, "clip_duration_sec": 8,
    }).raise_for_status().json()
    url = f"/api/projects/{proj['id']}"

    def upload(name):
        return client.post(f"{url}/upload-products", files=[
            ("files", (name, _png_bytes(), "image/png"))
        ]).raise_for_status().json()

    def generate():
        return client.post(f"{url}/generate-plan", json={"offline_only": True}).raise_for_status().json()

    def copy_all():
        return client.get(f"{url}/validated-flow-prompts").raise_for_status().json()["scenes"]

    upload("closed.png")
    before = generate()
    assert "Image #2" not in copy_all()[0]["prompt_flow"]
    cp = upload("open.png")["continuity_profile"]
    assert cp["reference_assets"][1]["role"] == "texture_inside"
    assert "oval doe-foot" not in copy_all()[0]["prompt_flow"]
    plan = generate()
    assert plan["script"]["voiceover_vi"] == before["script"]["voiceover_vi"]
    pack = client.get(f"{url}/export-flow-pack").raise_for_status().text
    copies = copy_all()
    assert len(copies) == 3
    for source, row in zip(plan["scenes"], copies):
        prompt = row["prompt_flow"]
        assert "image #1" in prompt.lower() and "#2" in prompt
        assert "elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface" in prompt
        assert "only cap" in prompt.lower() and "spiral bristles" not in prompt.lower()
        assert "oval doe-foot" not in prompt and "soft rounded edge" not in prompt
        assert cp["reference_assets"][1]["filename"] in source["prompt_flow"]
        single = client.get(f"{url}/validated-flow-prompts", params={"scene_id": row["id"]})
        assert single.raise_for_status().json()["prompt_flow"] == prompt
        assert prompt in pack
    for left, right in zip(copies, copies[1:]):
        assert left["prompt_flow"].split("End: ")[1].splitlines()[0] == right["prompt_flow"].split("Start: ")[1].splitlines()[0]
    client.delete(f"{url}/product-images/1").raise_for_status()
    assert all("Image #2" not in row["prompt_flow"] for row in copy_all())
    cp = upload("label.png")["continuity_profile"]
    cp["reference_assets"][1]["role"] = "back_label"
    client.put(url, json={"continuity_profile": cp}).raise_for_status()
    assert all("Image #2 only" not in row["prompt_flow"] for row in generate()["scenes"])
    assert all("Image #2 only" not in row["prompt_flow"] for row in copy_all())


def test_photo_copy_reaches_export_and_rejects_bad_replies(tmp_path: Path, monkeypatch):
    import json
    from unittest.mock import Mock, patch
    from app import providers

    client = _setup_client(tmp_path, monkeypatch)
    db.update_settings({"gemini_api_key": "test-only", "gemini_model": "gemini-3.5-flash-lite"})
    project = client.post("/api/projects", json={
        "name": "Son kem 3CE Hazy Lip Clay 4g", "category": "makeup",
        "cost_tier": "google_flow_135k", "scene_count": 3, "clip_duration_sec": 8,
        "product_price_vnd": 129000, "flow_model": "veo3_lite",
    }).raise_for_status().json()
    url = "/api/projects/" + str(project["id"])
    for color in ("crimson", "pink"):
        client.post(url + "/upload-products", files=[
            ("files", (color + ".png", _png_bytes(color), "image/png"))
        ]).raise_for_status()
    sample = dict(visible=True, appearance="Rigid cylindrical red barrel, silver cap, tapered flocked tip",
                  opening="Đầu cọ này hơi vát này.", action="Mình thử một đường nhé.",
                  result="Đây là màu trên tay mình.")
    with patch.object(providers.httpx, "AsyncClient") as remote:
        post = remote.return_value.__aenter__.return_value.post
        offline = client.post(url + "/generate-plan", json={"offline_only": True}).raise_for_status().json()
        assert not post.called
        for i, override in enumerate(({}, {"visible": False}, {"action": "quá dài " * 12},
                                      {"appearance": "Black mascara spoolie"},
                                      {"action": "Mình mở nắp rồi thoa lên môi."},
                                      {"result": "Mình quẹt thêm lần nữa."}, {"result": "Giá chỉ ba triệu."})):
            post.return_value = Mock()
            post.return_value.json.return_value = {"candidates": [{"content": {
                "parts": [{"text": json.dumps({**sample, **override})}]}}]}
            plan = client.post(url + "/generate-plan", json={"offline_only": False}).raise_for_status().json()
            assert post.call_count == i + 1
            parts = post.call_args.kwargs["json"]["contents"][0]["parts"]
            assert len(parts) == 3 and parts[1]["inline_data"] != parts[2]["inline_data"]
            copied = client.get(url + "/validated-flow-prompts").raise_for_status().json()["scenes"]
            pack = client.get(url + "/export-flow-pack").raise_for_status().text
            if "action" in override or "result" in override:
                assert plan["script"]["planner_source"].startswith("gemini_photo_partial:")
                assert sample["appearance"] in pack and sample["opening"] in copied[0]["prompt_flow"]
                assert "Một lớp trên tay mình đây" in copied[1]["prompt_flow"]
                assert next(iter(override.values())) not in pack
                continue
            if override:
                assert plan["script"]["planner_source"].startswith("offline_fallback")
                assert sample["appearance"] not in pack
                continue
            assert plan["script"]["planner_source"].startswith("gemini_photo")
            assert all(sample["appearance"] in s["prompt_flow"] and s["prompt_flow"] in pack for s in copied)
            for left, right in zip(copied, copied[1:]):
                assert left["prompt_flow"].split("End: ")[1].splitlines()[0] == right["prompt_flow"].split("Start: ")[1].splitlines()[0]
            assert "spiral bristles" not in copied[1]["prompt_flow"]
            assert "elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface" in copied[1]["prompt_flow"]
            assert "High-angle downward POV filling the frame with the tabletop" in copied[1]["prompt_flow"]
            assert "no human face" not in copied[1]["prompt_flow"].lower()
            assert sample["opening"] in copied[0]["prompt_flow"]
            assert sample["action"] in copied[1]["prompt_flow"] and sample["result"] in copied[1]["prompt_flow"]
            assert "Một lớp trên tay mình đây" not in copied[1]["prompt_flow"]
            assert _extract_dialogue_line(plan["scenes"][2]["prompt_flow"]) == _extract_dialogue_line(
                offline["scenes"][2]["prompt_flow"])


def test_export_preexisting_wand_contact_keeps_speech_and_edits(tmp_path: Path, monkeypatch):
    client = _setup_client(tmp_path, monkeypatch)
    project = client.post("/api/projects", json={
        "name": "Son kem 3CE Hazy Lip Clay 4g", "category": "makeup",
        "product_price_vnd": 249000, "flow_model": "veo3_lite",
    }).raise_for_status().json()
    path = "/api/projects/" + project["id"]
    for color in ("red", "pink"):
        client.post(path + "/upload-products", files=[
            ("files", (color + ".png", _png_bytes(color), "image/png"))
        ]).raise_for_status()
    plan = client.post(path + "/generate-plan", json={"offline_only": True}).raise_for_status().json()
    sc = plan["scenes"][1]
    script = plan["script"]
    state = script["scene_progressions"][1]
    # Recreate the old stored action and its matching continuity lock.
    new = state["action"].split(" 4–6.5s ")[0]
    old = ("0–3s Touch the tip to bare skin near the wrist. Drag it 2 cm toward the knuckles "
           "in one pass. Color appears only behind the moving tip on contact. "
           "3–4s Lift straight off the skin and move right, away from the hand. "
           "Do not return the wand to the tube neck.")
    state["action"] = state["action"].replace(new, old)
    raw = sc["prompt_flow"].replace(new, old)
    raw = re.sub(r"^0–3s: .*\n3–4s: .*", old.replace("0–3s ", "0–3s: Say “Thử một đường trên mu bàn tay.” ")
                 .replace(" 3–4s ", "\n3–4s: "), raw, flags=re.M)
    raw = raw.replace("Một lớp trên tay mình đây.", "Màu mịn mượt chuẩn ghê!")
    raw += "\nPhoto details: matte cylinder with an angled flat velvet tip"
    script["voiceover_vi"] = script["voiceover_vi"].replace(
        _extract_dialogue_line(sc["prompt_flow"]), _extract_dialogue_line(raw))
    db.update_project(project["id"], {"script": script})
    db.update_scene(sc["id"], {"prompt_flow": raw})
    endpoint = path + "/validated-flow-prompts"
    shots = client.get(endpoint).raise_for_status().json()["scenes"]
    copied = shots[1]["prompt_flow"]
    assert client.get(endpoint, params={"scene_id": sc["id"]}).raise_for_status().json()["prompt_flow"] == copied
    assert copied in client.get(path + "/export-flow-pack").raise_for_status().text
    assert "on the center of the back of the left hand (mid-hand, well below the knuckles) at 1s" in copied and "stops growing at lift-off" in copied
    assert "angled flat velvet tip" in copied
    assert _extract_dialogue_line(copied) == "Thử một đường trên mu bàn tay. Màu mịn mượt chuẩn ghê!"
    assert "249 nghìn" in shots[2]["prompt_flow"]
    assert db.get_project(project["id"])["scenes"][1]["prompt_flow"] == raw
    # If the user edited the motion, don't mix it with the new default.
    edited_raw = re.sub(r"^(0–3s: .+?)Drag it 2 cm", r"\1Glide it slowly 2 cm", raw, flags=re.M)
    db.update_scene(sc["id"], {"prompt_flow": edited_raw})
    edited = client.get(endpoint).raise_for_status().json()["scenes"][1]["prompt_flow"]
    assert "Glide it slowly 2 cm" in edited and "stops growing at lift-off" not in edited


def test_historical_saved_plans_copy_and_reject_corrupted_lock(tmp_path: Path, monkeypatch) -> None:
    """TASK-025 r2: Saved plans from historical commits (a876900, 9715354, 8d7a78b) validate and export cleanly while corrupted CONTINUITY LOCK is still rejected."""
    import subprocess
    import types

    client = _setup_client(tmp_path, monkeypatch)
    for sha in ("a876900", "9715354", "8d7a78b"):
        src = subprocess.check_output(["git", "show", f"{sha}:app/intelligence.py"], text=True)
        mod = types.ModuleType(f"intel_{sha}")
        mod.__file__ = "app/intelligence.py"
        exec(compile(src, f"{sha}:app/intelligence.py", "exec"), mod.__dict__)
        plan = mod.generate_offline_plan(
            product_name="Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
            brand_name="3CE",
            price_vnd=249000,
            props_text="",
            deal_text="",
            theme_color="rose",
            mode="pov_review",
            category="makeup",
            pov_setting="auto",
            voice_style="female_north",
            scene_count=3,
            clip_duration_sec=8,
            aspect_ratio="9:16",
            flow_model="veo3_lite",
            cost_tier="google_flow_135k",
            product_images=["/tmp/fake1.png", "/tmp/fake2.png"],
        )
        scenes = [dict(sc, id=str(sc["scene_index"])) for sc in plan["scenes"]]
        proj = {
            "id": f"p_{sha}",
            "name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
            "brand_name": "3CE",
            "product_price_vnd": 249000,
            "category": "makeup",
            "pov_setting": "auto",
            "voice_style": "female_north",
            "scene_count": 3,
            "clip_duration_sec": 8,
            "aspect_ratio": "9:16",
            "flow_model": "veo3_lite",
            "product_images": ["/tmp/fake1.png", "/tmp/fake2.png"],
            "continuity_profile": plan.get("continuity_profile") or {},
            "script": plan,
            "scenes": scenes,
        }
        res_all = validate_project_flow_prompts(proj)
        res_s2 = validate_project_flow_prompts(proj, scene_id="2")
        assert res_all["ok"] and res_s2["ok"], (sha, res_all["errors"])
        s1, s2, s3 = [s["prompt_flow"] for s in res_all["scenes"]]
        assert s2 == res_s2["prompt_flow"]
        assert s2 in res_all["copy_all_text"]
        assert s1.split("End: ")[1].splitlines()[0] == s2.split("Start: ")[1].splitlines()[0]
        assert s2.split("End: ")[1].splitlines()[0] == s3.split("Start: ")[1].splitlines()[0]

        bad_proj = dict(proj, scenes=[dict(s) for s in scenes])
        bad_proj["scenes"][1]["prompt_flow"] = bad_proj["scenes"][1]["prompt_flow"].replace(
            "CONTINUITY LOCK (Scene 2):", "CONTINUITY LOCK (CORRUPTED):"
        )
        assert not validate_project_flow_prompts(bad_proj, scene_id="2")["ok"]
    assert client is not None


def test_four_combinations_wand_tip_and_image_refs() -> None:
    """TASK-026 r2: All 4 combinations (1/2 images x with/without Photo details) emit the same unified smooth velvet beveled tip, zero 'spiral bristles', and never reference #2 with 1 image."""
    for img_count in (1, 2):
        imgs = [f"/tmp/img_{i}.png" for i in range(1, img_count + 1)]
        for with_obs in (False, True):
            plan = generate_offline_plan(
                product_name="Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
                brand_name="3CE",
                price_vnd=249000,
                props_text="",
                deal_text="",
                theme_color="rose",
                mode="pov_review",
                category="makeup",
                pov_setting="auto",
                voice_style="female_north",
                scene_count=3,
                clip_duration_sec=8,
                aspect_ratio="9:16",
                flow_model="veo3_lite",
                cost_tier="google_flow_135k",
                product_images=imgs,
            )
            scenes = [dict(sc, id=str(sc["scene_index"])) for sc in plan["scenes"]]
            if with_obs:
                for sc in scenes:
                    sc["prompt_flow"] = "Photo details: Orange matte tube, silver cap.\n" + sc["prompt_flow"]
            proj = {
                "id": f"p_{img_count}_{with_obs}",
                "name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
                "brand_name": "3CE",
                "product_price_vnd": 249000,
                "category": "makeup",
                "pov_setting": "auto",
                "voice_style": "female_north",
                "scene_count": 3,
                "clip_duration_sec": 8,
                "aspect_ratio": "9:16",
                "flow_model": "veo3_lite",
                "product_images": imgs,
                "continuity_profile": plan.get("continuity_profile") or {},
                "script": plan,
                "scenes": scenes,
            }
            res = validate_project_flow_prompts(proj)
            assert res["ok"], (img_count, with_obs, res["errors"])
            for sc in res["scenes"]:
                pf = sc["prompt_flow"]
                assert "elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface and a soft beveled edge" in pf
                assert "spiral bristles" not in pf.lower()
                assert "soft point" not in pf.lower()
                assert "soft rounded edge" not in pf.lower()
                assert "no human face" not in pf.lower()
                if img_count == 1:
                    assert "#2" not in pf
                    assert "image #1" in pf.lower()
                else:
                    assert "image #1" in pf.lower() and "#2" in pf
                if with_obs:
                    assert "Photo details: Orange matte tube, silver cap." in pf


def test_ftv_liquid_wand_scene1_closed_no_open_neck_contradiction() -> None:
    """TASK-027: Frames-to-Video Scene 1 starts closed without forcing 'open neck stay visible' or 'from the first frame' detached cap, while Scenes 2-3 continue from previous end pose."""
    plan = generate_offline_plan(
        product_name="Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        brand_name="3CE",
        price_vnd=249000,
        props_text="",
        deal_text="",
        theme_color="rose",
        mode="pov_review",
        category="makeup",
        pov_setting="auto",
        voice_style="female_north",
        scene_count=3,
        clip_duration_sec=8,
        aspect_ratio="9:16",
        flow_model="veo3_lite",
        cost_tier="google_flow_135k",
        product_images=["/tmp/img_1.png"],
        continuity_profile={"workflow_mode": "frames_to_video"},
    )
    scenes = [dict(sc, id=str(sc["scene_index"])) for sc in plan["scenes"]]
    proj = {
        "id": "p_ftv_027",
        "name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        "brand_name": "3CE",
        "product_price_vnd": 249000,
        "category": "makeup",
        "pov_setting": "auto",
        "voice_style": "female_north",
        "scene_count": 3,
        "clip_duration_sec": 8,
        "aspect_ratio": "9:16",
        "flow_model": "veo3_lite",
        "product_images": ["/tmp/img_1.png"],
        "continuity_profile": {"workflow_mode": "frames_to_video"},
        "script": plan,
        "scenes": scenes,
    }
    res = validate_project_flow_prompts(proj)
    assert res["ok"], res["errors"]
    s1, s2, s3 = [s["prompt_flow"] for s in res["scenes"]]
    assert "Closed tube stands upright" in s1
    assert "open neck stay visible" not in s1
    assert "from the first frame" not in s1.lower()
    assert "When visible after opening, the lip wand has an elongated, slightly flattened doe-foot tip" in s1
    assert "Continue directly from Scene 1 end pose:" in s2
    assert "Continue directly from Scene 2 end pose:" in s3
    assert "open neck stay visible" in s2 and "open neck stay visible" in s3


def test_frame_continue_copy_scenes_2_and_3_preserves_db_and_regular_copy(tmp_path: Path, monkeypatch) -> None:
    """TASK-031: frame_continue=true adapts validated Copy for Scenes 2-3 to single-start-frame continuation without #1/#2 refs, while keeping DB, regular Copy, Scene 1, dialogue, and TXT untouched."""
    client = _setup_client(tmp_path, monkeypatch)
    for img_count, with_obs in ((2, True), (1, False)):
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
        files = [("files", (f"p{i}.png", _png_bytes("brown" if i == 1 else "pink"), "image/png")) for i in range(1, img_count + 1)]
        client.post(f"/api/projects/{pid}/upload-products", files=files).raise_for_status()
        planned = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
        if with_obs:
            for sc in planned["scenes"]:
                db.update_scene(sc["id"], {"prompt_flow": "Photo details: Orange matte tube, silver cap.\n" + sc["prompt_flow"]})
        before_db = db.get_project(pid)
        s1_id, s2_id, s3_id = [sc["id"] for sc in planned["scenes"]]

        reg_s2 = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s2_id}).json()["prompt_flow"]
        reg_s3 = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s3_id}).json()["prompt_flow"]
        fc_s1 = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s1_id, "frame_continue": "true"}).json()["prompt_flow"]
        reg_s1 = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s1_id}).json()["prompt_flow"]
        fc_s2 = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s2_id, "frame_continue": "true"}).json()["prompt_flow"]
        fc_s3 = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": s3_id, "frame_continue": "true"}).json()["prompt_flow"]

        # Scene 1 unchanged; DB unchanged
        assert fc_s1 == reg_s1
        assert db.get_project(pid)["scenes"] == before_db["scenes"]
        # Scenes 2 & 3 frame-continue: no #1/#2 refs, has single-start-frame continuation, keeps dialogue & Photo details
        for idx, (reg, fc) in ((2, (reg_s2, fc_s2)), (3, (reg_s3, fc_s3))):
            assert "#1" not in fc and "#2" not in fc
            assert f"single start frame extracted from the end of Scene {idx - 1}" in fc
            assert "without re-opening the cap" in fc
            assert f"Start: Continue directly from Scene {idx - 1} end pose:" in fc
            assert _extract_dialogue_line(fc) == _extract_dialogue_line(reg)
            if with_obs:
                assert "Photo details: Orange matte tube, silver cap." in fc
        assert "clean and completely unmarked" in fc_s2
        assert "One narrow 2 cm stripe sits" in fc_s3 and "249 nghìn" in fc_s3

        # Unsaved draft edit via POST /validated-flow-prompts: validated & copied in-memory, DB untouched
        raw_s2 = before_db["scenes"][1]["prompt_flow"]
        draft_s2 = raw_s2.replace("Mình quẹt nhẹ một nét thôi.", "Mình quẹt thử một đường nhẹ.")
        post_res = client.post(
            f"/api/projects/{pid}/validated-flow-prompts",
            json={"scene_id": s2_id, "draft_prompt_flow": draft_s2, "frame_continue": True},
        )
        assert post_res.status_code == 200, post_res.text
        post_pf = post_res.json()["prompt_flow"]
        assert "Mình quẹt thử một đường nhẹ." in post_pf
        assert "#1" not in post_pf and "#2" not in post_pf
        assert db.get_project(pid)["scenes"][1]["prompt_flow"] == raw_s2

    # Frames-to-Video already has Start prefix -> frame_continue=true never duplicates it
    client.put(f"/api/projects/{pid}", json={"continuity_profile": {"workflow_mode": "frames_to_video"}}).raise_for_status()
    ftv_plan = client.post(f"/api/projects/{pid}/generate-plan", json={"offline_only": True}).json()
    ftv_s2_id = ftv_plan["scenes"][1]["id"]
    ftv_fc = client.get(f"/api/projects/{pid}/validated-flow-prompts", params={"scene_id": ftv_s2_id, "frame_continue": "true"}).json()["prompt_flow"]
    assert ftv_fc.count("Continue directly from Scene 1 end pose:") == 1
