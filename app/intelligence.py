"""Universal Multi-Niche Hands-Only POV Intelligence distilled from tody-agent, vdat-18, and Vanszs."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
RULES_PATH = BASE_DIR / "config" / "tiktok_vn_rules.json"

CATEGORIES: dict[str, dict[str, Any]] = {
    "food": {
        "label": "Đồ ăn vặt / Bánh kẹo / Thức uống",
        "example_name": "Bánh Trung Thu Khoai Môn Mochi Trứng Muối",
        "example_props": "nhân trứng muối chảy, sợi mochi kéo dài mềm dẻo, vỏ bánh giòn rụm",
        "example_deal": "Cắt đôi kéo sợi mochi dính quá trời luôn!",
        "sfx_cue": "Realistic crisp pastry breaking sound, soft mochi stretching ASMR, subtle snack bag crinkle, natural indoor room tone.",
        "hashtags": ["#reviewdoan", "#anvat", "#tiktokshop", "#homnayangi", "#povreview"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Two hands holding the whole uncut food item or sealed snack bag up toward the smartphone camera, gently tilting and rotating it left and right to inspect crust and packaging clearly (keep it intact, do NOT cut or break open yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Using a small knife or both hands to break/cut the food cleanly in half above the plate/tabletop, pulling it apart once slowly to reveal rich melted/stretchy filling",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the EXACT same already-cut halves visible (do NOT re-cut a whole piece from scratch), holding one juicy half close to the lens and gently squeezing with fingers to show authentic texture",
        ],
        "voice_lines": [
            "Để mà tìm được món {name} ngon đúng điệu thế này thì xem kỹ đoạn này nha!",
            "Nhưng mà cắt đôi ra mới thấy sự đỉnh cao nè, phần {props} bên trong ngập tràn luôn!",
            "Nhìn tận tay là mê liền, vị béo bùi vừa miệng không ngán — bấm giỏ hàng góc trái chốt ngay {price_spoken} nha!",
        ],
    },
    "beauty": {
        "label": "Skincare / Sữa rửa mặt / Dưỡng da",
        "example_name": "Sữa Rửa Mặt AWSOOYOR Hyaluronic Acid 60g",
        "example_props": "bóc seal bạc, bóp kem tạo bọt mịn dày, thoa thử lên mu bàn tay ẩm mượt",
        "example_deal": "Làm sạch dịu nhẹ • Giá học sinh ở góc trái!",
        "sfx_cue": "Soft plastic cap pop, gentle foil seal peel, creamy foam lathering ASMR on hands, subtle room tone.",
        "hashtags": ["#skincare", "#reviewmypham", "#tiktokshop", "#suaruamat", "#lamdep"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the closed skincare tube/bottle up toward the smartphone camera, tilting and rotating left and right so the front label and packaging stay sharp and readable (keep cap closed, do NOT squeeze or lather yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Flipping open the cap, peeling the silver seal or squeezing ONE clean swirl of product onto the clean hand, then lathering or spreading it smoothly to show real texture",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the EXACT same lathered/applied skin area visible on the hand (do NOT repeat opening or squeezing a fresh blob from scratch), holding the tube beside the hydrated hand under daylight",
        ],
        "voice_lines": [
            "Ai hay đổ dầu hay da dễ khô căng thì dừng lại 3 giây xem ngay em {name} này nha!",
            "Mở nắp test trực tiếp trên tay nè: {props} — xoa nhẹ là lên bọt mịn êm ru luôn!",
            "Test xong da tay vẫn mềm ẩm thoáng nhẹ, giá đang trợ giá tầm {price_spoken} ngay giỏ hàng góc trái ạ!",
        ],
    },
    "makeup": {
        "label": "Son môi / Trang điểm / Makeup",
        "example_name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        "example_props": "chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh",
        "example_deal": "Chất son kem bùn mịn lì • Màu đẹp xỉu!",
        "sfx_cue": "Crisp lipstick cap twist click, soft doe-foot applicator pull pop, gentle creamy swatch glide on skin, quiet natural room tone.",
        "hashtags": ["#sonmoi", "#reviewson", "#makeup", "#tiktokshop", "#swatchson"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Two hands holding the closed lipstick/makeup product over the tabletop, gently tilting and rotating it left and right to showcase packaging, shade tone, and sharp printed brand logo; slightly twisting the cap at the very end WITHOUT opening fully or swatching yet",
            "Hands-only POV ACTION DESIGN (no human face visible): Opening the cap cleanly, pulling out the applicator, and swiping ONE rich swatch of the exact product shade onto the clean back of the left hand, then using one fingertip to softly blend and feather the edge so the velvety texture and true shade show clearly",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the EXACT same already-blended swatch visible on the back of the left hand (do NOT draw a second swatch and do NOT re-open the cap), holding the product tube beside the swatch and tilting the hand gently under natural daylight to show the smooth matte finish and true shade",
        ],
        "voice_lines": [
            "Thỏi {name} nhìn vỏ thôi đã thấy sang xịn rồi, xem cận chi tiết ngay nha!",
            "Quệt trực tiếp lên mu bàn tay nè: {props}, tán nhẹ là tiệp mịn cực kỳ đẹp luôn!",
            "Lên màu chuẩn lì mượt, bám màu ổn áp lắm — giá đang trợ giá tầm {price_spoken} ngay giỏ hàng góc trái ạ!",
        ],
    },
    "home": {
        "label": "Đồ gia dụng / Nhà bếp / Tiện ích",
        "example_name": "Máy Xay Tỏi Ớt Cầm Tay Mini Không Dây",
        "example_props": "lưỡi dao inox sắc bén, bấm nút xoay vù vù, nhỏ gọn tiện lợi",
        "example_deal": "Gọn bếp hẳn luôn — Deal hời góc trái!",
        "sfx_cue": "Crisp cardboard unboxing sound, tactile button click, realistic quiet motor hum, clean kitchen room acoustics.",
        "hashtags": ["#giadungthongminh", "#dogiadung", "#tiktokshop", "#reviewgiadung", "#tienich"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Lifting and holding the closed/assembled home gadget in hands, rotating it left and right toward the camera so build quality and buttons are crystal clear (do NOT run or disassemble yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Demonstrating the core real-world use once on the tabletop — opening the lid, pressing the power button, and testing it smoothly in real time",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT showing the finished neat result already completed on the countertop right next to the gadget (do NOT restart from an empty/unused state), tapping once to show sturdy finish",
        ],
        "voice_lines": [
            "Từ ngày sắm em {name} này về là nhàn hẳn việc nhà luôn mọi người ơi!",
            "Xem trực tiếp thao tác trên tay nè: {props}, bấm một chạm là chạy êm ru không tốn sức!",
            "Gọn nhẹ mà tiện cực kỳ, đang có giá {price_spoken} ở giỏ hàng góc trái cho bạn nào cần nha!",
        ],
    },
    "tech": {
        "label": "Công nghệ / Phụ kiện điện thoại / Gaming",
        "example_name": "Tai Nghe Bluetooth Chống Ồn Pin Trâu",
        "example_props": "hộp sạc nhám lì xịn xò, đèn LED báo pin, mở nắp kết nối tức thì",
        "example_deal": "Ngon bổ rẻ — Check ngay giỏ hàng góc trái!",
        "sfx_cue": "Crisp magnetic charging case snap, soft tactile switch click, subtle tech unboxing ASMR.",
        "hashtags": ["#reviewcongnghe", "#phukien", "#tiktokshop", "#setupgoclamviec", "#techreview"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the closed tech gadget or charging case over the desk setup, tilting left and right to inspect matte finish and details (keep case closed, do NOT open or plug in yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Flipping open the magnetic lid, plugging in the cable, or pressing the tactile button once with fingers while the LED indicator lights up smoothly",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the gadget already powered/open beside the smartphone/keyboard on the desk (do NOT repeat opening from closed), showing compact size and practical finish",
        ],
        "voice_lines": [
            "Tìm mãi mới thấy một em {name} tầm giá bình dân mà hoàn thiện ngon thế này!",
            "Cầm trên tay xoay góc nào cũng xịn: {props} — thao tác cực kỳ mượt luôn!",
            "Tầm giá {price_spoken} thế này là quá hời rồi, link mình để ở giỏ hàng góc trái nha!",
        ],
    },
    "fashion": {
        "label": "Thời trang / Túi ví / Giày dép / Phụ kiện",
        "example_name": "Túi Đeo Chéo Da Mềm Phong Cách Hàn Quốc",
        "example_props": "chất da mềm mịn, đường chỉ may tỉ mỉ, khóa kéo trơn tru đựng vừa iPad",
        "example_deal": "Xinh xỉu mà giá mềm — Góc trái nha!",
        "sfx_cue": "Soft leather/fabric rustle, smooth metal zipper zip-up sound, realistic indoor room tone.",
        "hashtags": ["#thoitrang", "#phukienthoitrang", "#tiktokshop", "#ootd", "#unbox"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the zipped fashion item/bag in hands in natural daylight, slowly rotating left and right to inspect shape, true color, and stitching (keep zipped, do NOT open yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Unzipping the smooth metal zipper once, pressing the soft leather/fabric with fingers, and placing a phone/wallet inside to test real capacity",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the bag neatly packed/held open at the exact same angle while fingers glide across the material texture and metal clasp",
        ],
        "voice_lines": [
            "Khui liền em {name} vừa về tay xoay ngang xoay dọc xem chất lượng thực tế nha!",
            "Sờ tận tay mới thấy thích: {props}, khóa kéo mượt mà form đứng dáng cực kỳ!",
            "Phối đồ đi chơi hay đi làm đều hợp, giá đang tốt tầm {price_spoken} tại giỏ hàng góc trái nhé!",
        ],
    },
    "general": {
        "label": "Đa năng / Sản phẩm tự do bất kỳ",
        "example_name": "Sản phẩm Hot Trend TikTok Shop",
        "example_props": "xoay ngang xoay dọc soi bao bì, mở nắp test trực tiếp trên tay",
        "example_deal": "Đang trợ giá sâu — Lụm ngay góc trái!",
        "sfx_cue": "Natural handheld smartphone unboxing rustle, realistic product handling ASMR, warm indoor room ambience.",
        "hashtags": ["#tiktokshop", "#affiliatetiktok", "#reviewchanthat", "#dealhoi", "#pov"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the closed product in hands and tilting/rotating it left and right toward the smartphone lens to inspect packaging and sharp label details (do NOT open or test yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Opening or testing the product once directly on the hand or tabletop step-by-step right in front of the lens",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the already-tested product and exact visible result close to the camera beside its packaging (do NOT repeat opening/testing from scratch)",
        ],
        "voice_lines": [
            "Nay cầm tận tay test thử cho mọi người xem thực tế em {name} đang hot nè!",
            "Điểm ăn tiền nhất là phần {props}, nhìn tận mắt thử tận tay cực kỳ ưng luôn!",
            "Đang có deal {price_spoken} ngay giỏ hàng góc trái, tranh thủ chốt kẻo hết mã nha!",
        ],
    },
}

MAKEUP_KEYWORDS: tuple[str, ...] = (
    "son",
    "lip",
    "tint",
    "phấn",
    "má hồng",
    "mascara",
    "kẻ mắt",
    "cushion",
    "blush",
    "makeup",
    "trang điểm",
    "che khuyết điểm",
    "kẻ mày",
)


def _detect_effective_category(category: str, product_name: str, props_text: str) -> str:
    """Auto-route lipstick/makeup items from 'beauty' to 'makeup' so skincare lines never leak."""
    if category == "beauty":
        haystack = f"{product_name} {props_text}".lower()
        if any(kw in haystack for kw in MAKEUP_KEYWORDS):
            return "makeup"
    return category if category in CATEGORIES else "general"


POV_SETTINGS: dict[str, dict[str, str]] = {
    "auto": {
        "label": "AI tự chọn bối cảnh",
        "prompt_en": "a natural bright everyday Vietnamese indoor tabletop setting matching the product category with soft daylight",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a clean blurred indoor plant pot strictly in the UPPER-LEFT background, a warm blurred glass mug or notebook strictly in the UPPER-RIGHT background, the product/hands centered in the CENTER-BOTTOM foreground tabletop, and soft natural window daylight strictly from the LEFT side.",
        "layout_lock_vi": "Chậu cây nhỏ góc trên trái • Ly/sổ tay góc trên phải • Ánh sáng từ bên trái",
    },
    "living_room": {
        "label": "Bàn phòng khách",
        "prompt_en": "a cozy modern wooden living room coffee table with warm morning window light and soft home background blur",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a blurred ceramic vase with small flowers strictly in the UPPER-LEFT background, a folded fabric sofa edge strictly in the UPPER-RIGHT background, the wooden coffee table surface in CENTER-BOTTOM foreground, and warm morning window light strictly from the LEFT side.",
        "layout_lock_vi": "Lọ hoa nhỏ góc trên trái • Góc ghế sofa góc trên phải • Nắng sáng từ bên trái",
    },
    "desk": {
        "label": "Bàn làm việc",
        "prompt_en": "a clean aesthetic work desk with a blurred monitor, keyboard, and soft warm desk lamp lighting",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a warm glowing desk lamp and ceramic mug strictly in the UPPER-LEFT background, a blurred laptop/monitor edge and mechanical keyboard strictly in the UPPER-RIGHT background, clean light-wood desk surface in CENTER-BOTTOM, and warm lamp glow strictly from the UPPER-LEFT.",
        "layout_lock_vi": "Đèn bàn & cốc góc trên trái • Laptop/bàn phím góc trên phải • Ánh sáng từ trên trái",
    },
    "snack_shop": {
        "label": "Shop đồ ăn vặt",
        "prompt_en": "a bustling colorful Vietnamese snack shop counter with blurred snack shelves and bright overhead store lighting",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep blurred snack display jars strictly in the UPPER-LEFT background, a blurred neon/wooden shop menu board strictly in the UPPER-RIGHT background, clean wooden shop counter in CENTER-BOTTOM, and bright overhead indoor store light slightly from the LEFT.",
        "layout_lock_vi": "Kệ hũ đồ ăn vặt góc trên trái • Bảng menu góc trên phải • Đèn trần nghiêng trái",
    },
    "grocery_store": {
        "label": "Quán tạp hóa",
        "prompt_en": "a traditional neighborhood Vietnamese grocery store counter with colorful hanging snack packs blurred in the background",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep colorful hanging snack strips strictly in the UPPER-LEFT background, stacked biscuit boxes on shelves strictly in the UPPER-RIGHT background, laminated shop counter in CENTER-BOTTOM, and bright daytime shop entrance light strictly from the LEFT.",
        "layout_lock_vi": "Dây snack treo góc trên trái • Kệ hộp bánh góc trên phải • Ánh sáng cửa tiệm bên trái",
    },
    "kitchen_table": {
        "label": "Bàn ăn trong bếp",
        "prompt_en": "a clean sunlit kitchen dining countertop with ceramic plates and warm home daylight",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep stacked white ceramic plates strictly in the UPPER-LEFT background, a glass water pitcher and wooden utensil holder strictly in the UPPER-RIGHT background, clean dining table surface in CENTER-BOTTOM, and warm kitchen window daylight strictly from the LEFT.",
        "layout_lock_vi": "Chồng đĩa sứ góc trên trái • Bình nước & lọ đũa góc trên phải • Nắng bếp bên trái",
    },
    "convenience_store": {
        "label": "Cửa hàng tiện lợi",
        "prompt_en": "inside a bright modern Asian convenience store aisle with colorful blurred snack and beverage shelves behind",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep blurred bright beverage cooler shelves strictly in the UPPER-LEFT background, colorful packaged snack aisle shelves strictly in the UPPER-RIGHT background, clean checkout/tasting shelf in CENTER-BOTTOM, and even cool-white ceiling lighting from above.",
        "layout_lock_vi": "Tủ nước mát góc trên trái • Kệ snack góc trên phải • Đèn trần trắng sáng đều",
    },
    "street_stall": {
        "label": "Quán vỉa hè",
        "prompt_en": "a lively Vietnamese street-side cafe stainless steel / wooden table with soft outdoor daylight and blurred street backdrop",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a small plastic tissue box and stainless cup strictly in the UPPER-LEFT corner of the table, blurred sunlit tropical street trees strictly in the UPPER-RIGHT background, stainless/wood tabletop in CENTER-BOTTOM, and soft outdoor shade daylight strictly from the RIGHT.",
        "layout_lock_vi": "Hộp giấy & cốc inox góc trên trái • Hàng cây phố góc trên phải • Nắng nhẹ bên phải",
    },
    "picnic": {
        "label": "Bàn picnic ngoài trời",
        "prompt_en": "an outdoor wooden picnic table on green grass under soft dappled afternoon sunlight",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a woven picnic basket corner strictly in the UPPER-LEFT background, sunlit green park trees and grass strictly in the UPPER-RIGHT background, slatted wooden picnic table in CENTER-BOTTOM, and warm afternoon dappled sunlight strictly from the UPPER-LEFT.",
        "layout_lock_vi": "Giỏ mây picnic góc trên trái • Thảm cỏ & tán cây góc trên phải • Nắng chiều trên trái",
    },
    "car_interior": {
        "label": "Trên ô tô",
        "prompt_en": "inside a modern car passenger seat during daytime with soft natural sunlight coming through the side window",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep the blurred dark car dashboard/infotainment edge strictly in the UPPER-LEFT background, the bright side car window strictly in the UPPER-RIGHT background, beige/dark leather passenger seat and console in CENTER-BOTTOM, and natural daylight strictly from the RIGHT window.",
        "layout_lock_vi": "Mép taplo xe góc trên trái • Cửa kính sáng góc trên phải • Nắng từ cửa kính phải",
    },
    "vanity_bath": {
        "label": "Bàn trang điểm / Phòng tắm",
        "prompt_en": "a clean minimalist sunlit vanity / bathroom stone counter with soft morning daylight and sparkling water drops",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a blurred minimalist round vanity mirror strictly in the UPPER-LEFT background, a small glass perfume bottle on a white ceramic tray strictly in the UPPER-RIGHT background, clean light marble stone counter in CENTER-BOTTOM, and crisp morning window daylight strictly from the LEFT.",
        "layout_lock_vi": "Gương tròn góc trên trái • Khay sứ & lọ nước hoa góc trên phải • Ánh sáng từ bên trái",
    },
    "rattan_mat": {
        "label": "Thảm cói + iPad/Tai nghe (style quay tay)",
        "prompt_en": "a woven beige rattan mat tabletop with a blurred silver over-ear headphone and tablet playing video in the background, bright indoor daylight",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep the blurred silver over-ear headphone strictly in the UPPER-LEFT corner of the woven beige rattan mat, keep the standing dark-bezel iPad/tablet playing video strictly in the UPPER-RIGHT corner, keep the woven beige rattan mat open in CENTER-BOTTOM for the hands and product, and soft indoor daylight strictly from the LEFT side.",
        "layout_lock_vi": "Tai nghe bạc góc trên trái • iPad đang phát góc trên phải • Ánh sáng từ bên trái",
    },
    "cafe": {
        "label": "Quán cà phê",
        "prompt_en": "a cozy aesthetic wooden cafe table by a bright glass window with an iced coffee and green indoor plant blurred behind",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep a blurred tall glass of iced coffee with condensation strictly in the UPPER-LEFT background, a sunlit cafe glass window with a small green potted plant strictly in the UPPER-RIGHT background, warm oak cafe tabletop in CENTER-BOTTOM, and soft cafe window daylight strictly from the RIGHT side.",
        "layout_lock_vi": "Ly cà phê đá góc trên trái • Cửa sổ & cây xanh góc trên phải • Ánh sáng từ bên phải",
    },
}

FLOW_MODELS: dict[str, dict[str, str]] = {
    "omni_flash": {
        "label": "Omni Flash (Google Flow — tiết kiệm credit nhất)",
        "prompt_note": "Omni Flash",
    },
    "veo3_lite": {
        "label": "Veo 3.1 Lite (Google Flow — ~10 credit/clip)",
        "prompt_note": "Veo 3.1 Lite",
    },
    "veo3_fast": {
        "label": "Veo 3.1 Fast (Google Flow — chất lượng cao có tiếng)",
        "prompt_note": "Veo 3.1 Fast",
    },
}

VOICE_STYLES: dict[str, dict[str, str]] = {
    "female_young": {
        "label": "Nữ trẻ — Tự nhiên, gần gũi (Review TikTok)",
        "flow_prompt": "Natural friendly young Vietnamese female voice speaking enthusiastically in clear Vietnamese",
        "edge_voice": "vi-VN-HoaiMyNeural",
    },
    "male_south": {
        "label": "Nam — Dứt khoát, bắt trend săn deal",
        "flow_prompt": "Energetic friendly young Vietnamese male voice speaking naturally in clear Vietnamese",
        "edge_voice": "vi-VN-NamMinhNeural",
    },
    "asmr_soft": {
        "label": "Thì thầm ASMR nhẹ nhàng",
        "flow_prompt": "Soft calm ASMR whispering voice with crisp natural product sound effects, minimal speech",
        "edge_voice": "en-US-AvaNeural",
    },
    "no_speech": {
        "label": "Chỉ âm thanh ASMR thực tế (Không lời thoại)",
        "flow_prompt": "No spoken dialogue, pure realistic ASMR tactile product handling sound effects only",
        "edge_voice": "none",
    },
}

THEME_VISUALS: dict[str, dict[str, Any]] = {
    "peach": {
        "label": "Đào pastel ấm",
        "props_default": "warm natural morning sunlight on clean table",
        "smoke_rgb": (255, 198, 178),
        "bg_rgb": (245, 224, 210),
        "text_rgb": (255, 255, 255),
        "accent_hex": "#ff9e7d",
    },
    "sky": {
        "label": "Xanh dương dịu mát",
        "props_default": "crystal clear water droplets, bright natural daylight",
        "smoke_rgb": (150, 212, 255),
        "bg_rgb": (205, 230, 250),
        "text_rgb": (255, 255, 255),
        "accent_hex": "#5cb6ff",
    },
    "mint": {
        "label": "Xanh bạc hà / Trà xanh",
        "props_default": "fresh green tea leaves, soft daylight on stone surface",
        "smoke_rgb": (162, 232, 198),
        "bg_rgb": (214, 240, 226),
        "text_rgb": (255, 255, 255),
        "accent_hex": "#58d6a3",
    },
    "gold": {
        "label": "Vàng cam ấm",
        "props_default": "warm golden sunlight beams, cozy tabletop aesthetic",
        "smoke_rgb": (255, 218, 140),
        "bg_rgb": (248, 234, 200),
        "text_rgb": (255, 255, 255),
        "accent_hex": "#ffbe4f",
    },
    "rose": {
        "label": "Hồng phấn dịu dàng",
        "props_default": "soft pastel lighting on clean tabletop",
        "smoke_rgb": (255, 178, 204),
        "bg_rgb": (246, 218, 228),
        "text_rgb": (255, 255, 255),
        "accent_hex": "#ff85ad",
    },
}

COST_TIERS: dict[str, dict[str, Any]] = {
    "google_flow_135k": {
        "label": "Dùng gói Google Flow sẵn có (135k/tháng → 0đ phát sinh) ⭐",
        "description": "Tạo 3 Prompt POV Cầm Tay (8s/cảnh, không lộ mặt) chuẩn Omni Flash / Veo → Copy dán sang Google Flow → Nạp 3 clip vào AffiliStudio ghép & giữ nguyên tiếng nói!",
        "image_cost_usd": 0.0,
        "video_rate_per_sec_usd": 0.0,
        "ai_images_count": 0,
        "ai_video_seconds": 0,
        "target_duration_sec": 24.0,
        "video_tier_key": "flow",
        "resolution": "720p/1080p",
    },
    "zero_cost": {
        "label": "Chế độ 0đ (Từ ảnh / clip quay tay có sẵn)",
        "description": "Ghép 3 cảnh quay tay hoặc ảnh sản phẩm có sẵn + Chữ TikTok + Giọng Edge-TTS + Nhạc nền chạy 100% trên Mac.",
        "image_cost_usd": 0.0,
        "video_rate_per_sec_usd": 0.0,
        "ai_images_count": 0,
        "ai_video_seconds": 0,
        "target_duration_sec": 16.0,
        "video_tier_key": "none",
        "resolution": "1080p",
    },
    "ultra_budget": {
        "label": "Runware Siêu tiết kiệm (~4.500đ – 5.500đ / clip)",
        "description": "3 ảnh POV cầm tay + 9s AI (Cảnh 1: 4s xoay + Cảnh 2: 5s test trên tay @480p) + Cảnh 3 Zoom cận 0đ.",
        "image_cost_usd": 0.005,
        "video_rate_per_sec_usd": 0.0125,
        "ai_images_count": 3,
        "ai_video_seconds": 9,
        "target_duration_sec": 15.0,
        "video_tier_key": "lite",
        "resolution": "480p",
    },
    "anua_tvc": {
        "label": "Runware POV 3 Cảnh Tay Cầm (~5.500đ – 8.000đ / clip)",
        "description": "3 ảnh POV cầm tay + 12s AI (4s cầm xoay + 5s mở/test trên tay + 3s cận kết quả) kéo slow-mo mượt thành ~16s + Upscale 1080p.",
        "image_cost_usd": 0.005,
        "video_rate_per_sec_usd": 0.0125,
        "ai_images_count": 3,
        "ai_video_seconds": 12,
        "target_duration_sec": 16.0,
        "video_tier_key": "lite",
        "resolution": "480p",
    },
    "mixed_pipeline": {
        "label": "Mixed Pipeline Vanszs (~3.500đ – 6.500đ / clip)",
        "description": "1 ảnh + 5s AI tay cầm test sản phẩm kết hợp clip quay tay / stock Pexels 0đ — tự nhiên, chống bóp view.",
        "image_cost_usd": 0.005,
        "video_rate_per_sec_usd": 0.025,
        "ai_images_count": 1,
        "ai_video_seconds": 5,
        "target_duration_sec": 15.0,
        "video_tier_key": "standard",
        "resolution": "720p",
    },
    "premium_720p": {
        "label": "Runware Nét cao 720p gốc (~8.500đ – 14.000đ / clip)",
        "description": "3 ảnh + 10s AI (4s + 6s) ở 720p gốc (~$0.025-$0.042/s) + Cảnh 3 Zoom cận 0đ.",
        "image_cost_usd": 0.005,
        "video_rate_per_sec_usd": 0.032,
        "ai_images_count": 3,
        "ai_video_seconds": 10,
        "target_duration_sec": 16.0,
        "video_tier_key": "720p",
        "resolution": "720p",
    },
}


def load_rules() -> dict[str, Any]:
    with open(RULES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_win_index(
    price_vnd: int,
    commission_pct: float,
    pain_point_score: int = 8,
    visual_score: int = 8,
    shop_rating: float = 4.9,
    competition_score: int = 7,
    est_video_cost_vnd: int = 6000,
) -> dict[str, Any]:
    """Compute 6-criteria Affiliate Win Index (0-100) and break-even metrics (from tody-agent)."""
    if 150_000 <= price_vnd <= 450_000:
        price_pts = 20
    elif 50_000 <= price_vnd < 150_000 or 450_000 < price_vnd <= 700_000:
        price_pts = 16
    else:
        price_pts = 10

    commission_vnd = round(price_vnd * (commission_pct / 100.0))
    if commission_pct >= 12 or commission_vnd >= 40_000:
        comm_pts = 20
    elif commission_pct >= 8 or commission_vnd >= 20_000:
        comm_pts = 16
    elif commission_pct >= 5:
        comm_pts = 11
    else:
        comm_pts = 6

    pain_pts = max(0, min(20, round(pain_point_score * 2)))
    visual_pts = max(0, min(20, round(visual_score * 2)))
    shop_pts = max(0, min(10, round((shop_rating - 3.8) / 1.2 * 10)))
    comp_pts = max(0, min(10, round(competition_score)))

    total_score = min(100, price_pts + comm_pts + pain_pts + visual_pts + shop_pts + comp_pts)

    if total_score >= 80:
        verdict = "Rất tiềm năng (Nên làm ngay)"
        badge = "win"
    elif total_score >= 62:
        verdict = "Khả quan (Nên test 1-2 clip)"
        badge = "good"
    else:
        verdict = "Cân nhắc (Ưu tiên chế độ 0đ)"
        badge = "caution"

    break_even_orders = 0.0
    if commission_vnd > 0 and est_video_cost_vnd > 0:
        break_even_orders = round(est_video_cost_vnd / commission_vnd, 2)

    return {
        "score": total_score,
        "verdict": verdict,
        "badge": badge,
        "commission_per_order_vnd": commission_vnd,
        "estimated_video_cost_vnd": est_video_cost_vnd,
        "break_even_orders": break_even_orders,
        "breakdown": {
            "price_sweet_spot": price_pts,
            "commission": comm_pts,
            "pain_point": pain_pts,
            "visual_appeal": visual_pts,
            "shop_health": shop_pts,
            "koc_opportunity": comp_pts,
        },
    }


def check_tiktok_vn_compliance(text: str) -> dict[str, Any]:
    """Scan Vietnamese script, deal text, and captions against TikTok Shop VN rules."""
    rules = load_rules()
    lower_text = (text or "").lower()
    flags: list[dict[str, str]] = []
    for rule in rules.get("banned_rules", []):
        pat = rule["pattern"].lower()
        if re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", lower_text) or pat in lower_text:
            flags.append(
                {
                    "word": rule["pattern"],
                    "severity": rule["severity"],
                    "reason": rule["reason"],
                    "suggestion": rule["suggestion"],
                }
            )
    high_count = sum(1 for f in flags if f["severity"] == "high")
    return {
        "is_clean": len(flags) == 0,
        "high_risk_count": high_count,
        "flag_count": len(flags),
        "flags": flags,
    }


def build_cost_estimate(
    mode: str,
    cost_tier: str,
    usd_vnd_rate: int = 25500,
    reserve_pct: float = 0.20,
) -> dict[str, Any]:
    """Calculate transparent scene-by-scene and total USD/VND cost estimate."""
    tier = COST_TIERS.get(cost_tier) or COST_TIERS["google_flow_135k"]
    img_cost = tier["ai_images_count"] * tier["image_cost_usd"]
    vid_cost = tier["ai_video_seconds"] * tier["video_rate_per_sec_usd"]
    base_usd = round(img_cost + vid_cost, 4)
    reserve_usd = round(base_usd * (1.0 + reserve_pct), 4)

    base_vnd = round(base_usd * usd_vnd_rate)
    with_reserve_vnd = round(reserve_usd * usd_vnd_rate)

    return {
        "mode": mode,
        "cost_tier": cost_tier,
        "label": tier["label"],
        "description": tier["description"],
        "usd_vnd_rate": usd_vnd_rate,
        "ai_images_count": tier["ai_images_count"],
        "ai_video_seconds": tier["ai_video_seconds"],
        "target_duration_sec": tier["target_duration_sec"],
        "resolution": tier["resolution"],
        "image_cost_usd": round(img_cost, 4),
        "video_cost_usd": round(vid_cost, 4),
        "base_cost_usd": base_usd,
        "base_cost_vnd": base_vnd,
        "with_reserve_usd": reserve_usd,
        "with_reserve_vnd": with_reserve_vnd,
        "under_10k_vnd": with_reserve_vnd <= 10_000,
    }


def format_price_short_vi(price_vnd: int) -> str:
    if price_vnd >= 1_000_000:
        val = price_vnd / 1_000_000
        return f"{val:.1f}tr".replace(".0tr", "tr")
    if price_vnd >= 1_000:
        return f"{round(price_vnd / 1_000)}k"
    return f"{price_vnd}đ"


def format_price_spoken_vi(price_vnd: int) -> str:
    """Format VND price as clear spoken Vietnamese so TTS/Flow never drops the unit."""
    if price_vnd >= 1_000_000:
        tr = price_vnd // 1_000_000
        rem_k = round((price_vnd % 1_000_000) / 1_000)
        if rem_k == 500:
            return f"{tr} triệu rưỡi"
        if rem_k > 0:
            return f"{tr} triệu {rem_k} nghìn"
        return f"{tr} triệu"
    if price_vnd >= 1_000:
        return f"{round(price_vnd / 1_000)} nghìn"
    return f"{price_vnd} đồng"


def _smart_trim_vi(text: str, max_chars: int = 64) -> str:
    """Trim Vietnamese caption cleanly at word boundary (never chop a word in half)."""
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if len(clean) <= max_chars:
        return clean
    words = clean.split(" ")
    out: list[str] = []
    cur = 0
    for w in words:
        added = len(w) + (1 if out else 0)
        if cur + added > max_chars - 1:
            break
        out.append(w)
        cur += added
    return (" ".join(out) + "…") if out else clean[:max_chars]


def _build_flow_pov_prompt(
    product_name: str,
    props: str,
    setting_prompt: str,
    layout_lock_en: str,
    action_en: str,
    sfx_cue: str,
    voice_prompt: str,
    spoken_line_vi: str,
    voice_style: str,
    use_ref_note: str,
    scene_index: int = 1,
    aspect_ratio: str = "9:16",
    clip_duration_sec: int = 8,
    flow_model_label: str = "Omni Flash",
) -> str:
    speech_part = (
        f'Dialogue ({voice_prompt}): "{spoken_line_vi}"'
        if voice_style != "no_speech" and spoken_line_vi
        else "No spoken dialogue."
    )
    orient = "Vertical 9:16" if aspect_ratio == "9:16" else ("Horizontal 16:9" if aspect_ratio == "16:9" else "Square 1:1")
    if scene_index == 1:
        subject_line = f"Subject: {product_name} (keep product intact/closed for packaging inspection — do NOT swatch, squeeze, or cut yet)."
    elif scene_index == 2:
        subject_line = f"Subject: {product_name}. Key texture/action detail to showcase in this scene: {props}."
    else:
        subject_line = f"Subject: {product_name} (DIRECT CONTINUITY after Scene 2: keep the exact same shade/color/result already on the hand or tabletop — do NOT reset to a clean hand and do NOT repeat opening/swatching from scratch)."

    return (
        f"[{flow_model_label} | {aspect_ratio} | {clip_duration_sec}s] "
        f"{orient} strictly hands-only first-person POV smartphone review video (no human face visible, never show face or apply to face) shot handheld in {setting_prompt}. "
        f"{layout_lock_en} "
        f"CONSISTENCY LOCK: Keep identical camera height/angle, identical background prop positions (never flip left/right), identical product shade/color, identical lighting direction, and identical hand skin tone across all scenes. "
        f"{subject_line} {use_ref_note} "
        f"Action: {action_en}. "
        f"Realistic natural smartphone camera movement, true-to-life hand skin texture, keep product shape and printed text sharp and faithful. "
        f"Audio: {sfx_cue} {speech_part}"
    )


def generate_offline_plan(
    product_name: str,
    brand_name: str,
    price_vnd: int,
    props_text: str,
    deal_text: str,
    theme_color: str,
    mode: str,
    cost_tier: str,
    usd_vnd_rate: int = 25500,
    category: str = "general",
    pov_setting: str = "auto",
    voice_style: str = "female_young",
    scene_count: int = 3,
    clip_duration_sec: int = 8,
    aspect_ratio: str = "9:16",
    flow_model: str = "omni_flash",
) -> dict[str, Any]:
    """Generate 2-5 scene Hands-Only POV script, Google Flow prompts, Runware prompts, and Posting Pack."""
    effective_category = _detect_effective_category(category, product_name, props_text)
    cat_cfg = CATEGORIES.get(effective_category, CATEGORIES["general"])
    setting_cfg = POV_SETTINGS.get(pov_setting, POV_SETTINGS["auto"])
    layout_lock_en = setting_cfg.get("layout_lock_en", POV_SETTINGS["auto"]["layout_lock_en"])
    voice_cfg = VOICE_STYLES.get(voice_style, VOICE_STYLES["female_young"])
    flow_cfg = FLOW_MODELS.get(flow_model, FLOW_MODELS["omni_flash"])
    theme = THEME_VISUALS.get(theme_color, THEME_VISUALS["sky"])

    n_scenes = max(2, min(5, int(scene_count or 3)))
    clip_dur = max(4, min(10, int(clip_duration_sec or 8)))
    props = (props_text or "").strip() or cat_cfg["example_props"]
    brand = (brand_name or "").strip() or (product_name.split()[0] if product_name else "Brand")
    price_short = format_price_short_vi(price_vnd)
    price_spoken = format_price_spoken_vi(price_vnd)
    deal = (deal_text or "").strip() or cat_cfg["example_deal"]

    fmt_vars = {
        "name": product_name,
        "props": props,
        "price_short": price_short,
        "price_spoken": price_spoken,
        "brand": brand,
    }
    line1 = cat_cfg["voice_lines"][0].format(**fmt_vars)
    line2 = cat_cfg["voice_lines"][1].format(**fmt_vars)
    line3 = cat_cfg["voice_lines"][2].format(**fmt_vars)
    line4 = f"Soi cận chi tiết một lần nữa cho mọi người yên tâm, hàng chuẩn {brand} luôn nha!"
    line5 = f"Link mua mình ghim sẵn ở giỏ hàng góc trái tầm {price_spoken} thôi, chốt liền kẻo hết mã!"
    all_lines = [line1, line2, line3, line4, line5]

    extra_actions = [
        "Hands-only POV close-up comparison (no face visible): CONTINUITY SHOT holding the tested product side-by-side with its clean packaging/variant without resetting the hand/tabletop, tilting gently under natural light",
        "Hands-only POV final callout (no face visible): CONTINUITY SHOT tapping twice gently on the product held beside the tested result over the tabletop to emphasize real texture and sturdy quality",
    ]
    all_actions = [*cat_cfg["actions"], *extra_actions]

    tier_cfg = COST_TIERS.get(cost_tier, COST_TIERS["google_flow_135k"])
    is_flow = cost_tier == "google_flow_135k"
    is_zero = cost_tier == "zero_cost"
    is_ultra = cost_tier == "ultra_budget"
    is_mixed = cost_tier == "mixed_pipeline" or mode == "mixed_pipeline"

    def _ref_note(scene_idx_1based: int) -> str:
        if scene_idx_1based == 1:
            return "Attach Reference Image #1 (clean product exterior)."
        if scene_idx_1based == 2:
            return "Attach Reference Image #1 + #2 (swatch/inside detail if available) — or use Frames-to-Video from Scene 1's last frame to lock background."
        return "CONTINUITY TIP: Capture the last frame of the previous scene in Google Flow and use it as the start frame (Frames-to-Video) alongside Reference Image #1 so product color and background props stay 100% locked."

    flow_prompts = [
        _build_flow_pov_prompt(
            product_name=product_name,
            props=props,
            setting_prompt=setting_cfg["prompt_en"],
            layout_lock_en=layout_lock_en,
            action_en=all_actions[i],
            sfx_cue=cat_cfg["sfx_cue"],
            voice_prompt=voice_cfg["flow_prompt"],
            spoken_line_vi=all_lines[i],
            voice_style=voice_style,
            use_ref_note=_ref_note(i + 1),
            scene_index=i + 1,
            aspect_ratio=aspect_ratio,
            clip_duration_sec=clip_dur,
            flow_model_label=flow_cfg["prompt_note"],
        )
        for i in range(n_scenes)
    ]

    roles = [
        f"Cảnh 1 ({clip_dur}s POV): Cầm sản phẩm đóng kín xoay ngang dọc khoe vỏ",
        f"Cảnh 2 ({clip_dur}s POV): Mở nắp / Cắt thử / Quệt test 1 lần trực tiếp trên tay",
        f"Cảnh 3 ({clip_dur}s POV): Soi cận kết quả nối tiếp (không lặp thao tác) & Chốt đơn",
        f"Cảnh 4 ({clip_dur}s POV): Soi thêm góc cạnh / Phân loại khác trên tay",
        f"Cảnh 5 ({clip_dur}s POV): Giơ trọn bộ chốt deal giỏ hàng góc trái",
    ]

    scene1_cap = _smart_trim_vi(deal, 64) if (deal_text or "").strip() else _smart_trim_vi(f"{product_name} • Nhìn thôi đã thấy xịn!", 64)
    scene2_cap = _smart_trim_vi(props, 62)
    captions = [
        scene1_cap,
        scene2_cap,
        f"{brand} • Trợ giá tầm {price_short} giỏ hàng góc trái",
        f"Cận chất thực tế • Chuẩn {brand}",
        f"Giỏ hàng góc trái • Chốt ngay {price_short}!",
    ]

    scenes: list[dict[str, Any]] = []
    for idx in range(n_scenes):
        if is_flow:
            rmode = "ken_burns_0d"
            dur = float(clip_dur)
        elif is_mixed:
            rmode = "ai_video" if idx == 1 else "ken_burns_0d"
            dur = 5.0
        elif is_zero:
            rmode = "ken_burns_0d"
            dur = 5.0
        else:
            rmode = "ai_video" if (idx in (0, 1) or (idx == 2 and not is_ultra and cost_tier != "premium_720p")) else "ken_burns_0d"
            dur = (4.0 if idx == 0 else (6.0 if (idx == 1 and cost_tier == "premium_720p") else (5.0 if idx == 1 else 3.0))) if rmode == "ai_video" else 5.0

        scenes.append(
            {
                "scene_index": idx + 1,
                "role": roles[idx],
                "duration_sec": dur,
                "render_mode": rmode,
                "prompt_image": (
                    f"Vertical {aspect_ratio} hands-only POV photo (no face visible) for scene {idx + 1} of {product_name} "
                    f"in {setting_cfg['prompt_en']}, {layout_lock_en} {theme['props_default']}, sharp label"
                ),
                "prompt_video": all_actions[idx],
                "prompt_flow": flow_prompts[idx],
                "caption_vi": captions[idx],
            }
        )

    rate_usd = tier_cfg["video_rate_per_sec_usd"]
    img_usd = tier_cfg["image_cost_usd"]
    for sc in scenes:
        sc_img_usd = img_usd if (not is_zero and not is_flow and sc["prompt_image"]) else 0.0
        sc_vid_usd = round(sc["duration_sec"] * rate_usd, 4) if sc["render_mode"] == "ai_video" else 0.0
        sc["est_cost_usd"] = round(sc_img_usd + sc_vid_usd, 4)
        sc["est_cost_vnd"] = round(sc["est_cost_usd"] * usd_vnd_rate)

    voiceover_vi = " ".join(all_lines[:n_scenes])
    voiceover_en = f"Hands-on review of {product_name}. {brand}. Check the yellow cart below."

    seo_phrase = f"{product_name} chính hãng giá {price_short}"
    clean_tag = re.sub(r"[^a-zA-Z0-9]", "", brand.lower()) or "dealhoi"
    hashtags = list(dict.fromkeys([*cat_cfg["hashtags"], f"#{clean_tag}"]))
    caption = (
        f"{seo_phrase} ✨ {deal}\n"
        f"Bấm giỏ hàng màu vàng góc trái để săn ngay deal hời hôm nay nha mọi người!\n"
        f"{' '.join(hashtags)}"
    )
    pinned_comment = f"Link {product_name} chính hãng mình ghim ngay ở giỏ hàng góc trái nha, đang trợ giá tầm {price_short} ạ!"

    return {
        "hook_text": deal,
        "voiceover_vi": voiceover_vi,
        "voiceover_en": voiceover_en,
        "brand_outro": brand,
        "scenes": scenes,
        "posting_pack": {
            "seo_phrase": seo_phrase,
            "caption": caption,
            "hashtags": hashtags,
            "pinned_comment": pinned_comment,
            "cover_text": f"{brand} {price_short}",
        },
        "cost_estimate": build_cost_estimate(mode, cost_tier, usd_vnd_rate),
    }
