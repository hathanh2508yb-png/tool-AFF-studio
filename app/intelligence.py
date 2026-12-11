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
        "example_deal": "Cắt đôi kéo sợi mochi dẻo mịn luôn",
        "sfx_cue": "Realistic crisp pastry breaking sound, soft mochi stretching ASMR, subtle snack bag crinkle, natural indoor room tone.",
        "hashtags": ["#reviewdoan", "#anvat", "#tiktokshop", "#homnayangi", "#povreview"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Two hands holding the whole uncut food item or sealed snack bag up toward the smartphone camera, gently tilting and rotating it left and right to inspect crust and packaging clearly (keep it intact, do NOT cut or break open yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Using a small knife or both hands to break/cut the food cleanly in half above the plate/tabletop, pulling it apart once slowly to reveal rich melted/stretchy filling",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the EXACT same already-cut halves visible (do NOT re-cut a whole piece from scratch), holding one juicy half close to the lens and gently squeezing with fingers to show authentic texture",
        ],
        "voice_lines": [
            "Mọi người xem kỹ món {name} ngoài thực tế khi cầm trên tay đây nhé!",
            "Cắt đôi ra là thấy ngay phần {props} bên trong rất đầy đặn đấy ạ.",
            "Nhìn rõ kết cấu rồi nhé — giá khoảng {price_spoken}, mình để sẵn ở giỏ hàng góc trái ạ.",
        ],
        "voice_lines_short": [
            "Xem cận thực tế món {name} đây nhé.",
            "Cắt ra thấy rõ phần {props} bên trong.",
            "Giá khoảng {price_spoken} ở giỏ hàng góc trái ạ.",
        ],
    },
    "beauty": {
        "label": "Skincare / Sữa rửa mặt / Dưỡng da",
        "example_name": "Sữa Rửa Mặt AWSOOYOR Hyaluronic Acid 60g",
        "example_props": "bóc seal bạc, bóp kem tạo bọt mịn dày, thoa thử lên mu bàn tay ẩm mượt",
        "example_deal": "Làm sạch dịu nhẹ • Không khô căng",
        "sfx_cue": "Soft plastic cap pop, gentle foil seal peel, creamy foam lathering ASMR on hands, subtle room tone.",
        "hashtags": ["#skincare", "#reviewmypham", "#tiktokshop", "#suaruamat", "#lamdep"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the closed skincare tube/bottle up toward the smartphone camera, tilting and rotating left and right so the front label and packaging stay sharp and readable (keep cap closed, do NOT squeeze or lather yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Flipping open the cap, peeling the silver seal or squeezing ONE clean swirl of product onto the clean hand, then lathering or spreading it smoothly to show real texture",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the EXACT same lathered/applied skin area visible on the hand (do NOT repeat opening or squeezing a fresh blob from scratch), holding the tube beside the hydrated hand under daylight",
        ],
        "voice_lines": [
            "Ai đang tìm dòng chăm sóc da dịu nhẹ thì xem kỹ em {name} này trên tay mình nhé!",
            "Mở nắp thử trực tiếp lên mu bàn tay đây: {props}, xoa nhẹ thấy chất rất mịn và êm.",
            "Thử xong da tay giữ được độ ẩm thoáng nhẹ — giá khoảng {price_spoken} ở giỏ hàng góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem cận bao bì em {name} trên tay nhé.",
            "Thử trực tiếp trên tay: {props}.",
            "Giá khoảng {price_spoken} ngay giỏ hàng góc trái ạ.",
        ],
    },
    "makeup": {
        "label": "Son môi / Trang điểm / Makeup",
        "example_name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        "example_props": "chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh",
        "example_deal": "Chất son kem bùn mịn lì • Màu lên rõ",
        "sfx_cue": "Crisp lipstick cap twist click, soft doe-foot applicator pull pop, gentle creamy swatch glide on skin, quiet natural room tone.",
        "hashtags": ["#sonmoi", "#reviewson", "#makeup", "#tiktokshop", "#swatchson"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Two hands holding the closed lipstick/makeup product over the tabletop, gently tilting and rotating it left and right to showcase packaging, shade tone, and sharp printed brand logo; slightly twisting the cap at the very end WITHOUT opening fully or swatching yet",
            "Hands-only POV ACTION DESIGN (no human face visible): Opening the cap cleanly, pulling out the applicator, and swiping ONE rich swatch of the exact product shade onto the clean back of the left hand, then using one fingertip to softly blend and feather the edge so the velvety texture and true shade show clearly",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the EXACT same already-blended swatch visible on the back of the left hand (do NOT draw a second swatch and do NOT re-open the cap), holding the product tube beside the swatch and tilting the hand gently under natural daylight to show the smooth matte finish and true shade",
        ],
        "voice_lines": [
            "Thỏi {name} này cầm thực tế nhìn vỏ khá chắc tay, cùng mình xoay xem chi tiết nhé.",
            "Quệt thử một nét lên mu bàn tay đây ạ: {props}, sắc màu lên khá rõ dưới ánh sáng tự nhiên.",
            "Chất lì mịn dễ tán trên da — giá khoảng {price_spoken}, mình gắn ở giỏ hàng góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xoay cận vỏ thỏi {name} đây nhé.",
            "Quệt thử lên tay: {props}.",
            "Giá khoảng {price_spoken} ở giỏ hàng góc trái ạ.",
        ],
    },
    "home": {
        "label": "Đồ gia dụng / Nhà bếp / Tiện ích",
        "example_name": "Máy Xay Tỏi Ớt Cầm Tay Mini Không Dây",
        "example_props": "lưỡi dao inox sắc bén, bấm nút xoay vù vù, nhỏ gọn tiện lợi",
        "example_deal": "Gọn bếp hẳn luôn • Dễ dùng mỗi ngày",
        "sfx_cue": "Crisp cardboard unboxing sound, tactile button click, realistic quiet motor hum, clean kitchen room acoustics.",
        "hashtags": ["#giadungthongminh", "#dogiadung", "#tiktokshop", "#reviewgiadung", "#tienich"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Lifting and holding the closed/assembled home gadget in hands, rotating it left and right toward the camera so build quality and buttons are crystal clear (do NOT run or disassemble yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Demonstrating the core real-world use once on the tabletop — opening the lid, pressing the power button, and testing it smoothly in real time",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT showing the finished neat result already completed on the countertop right next to the gadget (do NOT restart from an empty/unused state), tapping once to show sturdy finish",
        ],
        "voice_lines": [
            "Mọi người cùng xem thực tế thiết kế của chiếc {name} khi cầm trên tay đây nhé!",
            "Mình bật thử trực tiếp trên mặt bàn đây: {props}, thao tác bấm chạy khá gọn gàng ạ.",
            "Gọn nhẹ dễ cất trong bếp — mức giá khoảng {price_spoken} ở giỏ hàng góc trái cho ai đang tìm nhé.",
        ],
        "voice_lines_short": [
            "Xem cận hoàn thiện của {name} nhé.",
            "Thử thao tác thực tế: {props}.",
            "Giá khoảng {price_spoken} ở giỏ hàng góc trái ạ.",
        ],
    },
    "tech": {
        "label": "Công nghệ / Phụ kiện điện thoại / Gaming",
        "example_name": "Tai Nghe Bluetooth Chống Ồn Pin Trâu",
        "example_props": "hộp sạc nhám lì xịn xò, đèn LED báo pin, mở nắp kết nối tức thì",
        "example_deal": "Nhỏ gọn tiện mang • Chi tiết sắc nét",
        "sfx_cue": "Crisp magnetic charging case snap, soft tactile switch click, subtle tech unboxing ASMR.",
        "hashtags": ["#reviewcongnghe", "#phukien", "#tiktokshop", "#setupgoclamviec", "#techreview"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the closed tech gadget or charging case over the desk setup, tilting left and right to inspect matte finish and details (keep case closed, do NOT open or plug in yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Flipping open the magnetic lid, plugging in the cable, or pressing the tactile button once with fingers while the LED indicator lights up smoothly",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the gadget already powered/open beside the smartphone/keyboard on the desk (do NOT repeat opening from closed), showing compact size and practical finish",
        ],
        "voice_lines": [
            "Cùng mình soi kỹ ngoại hình hoàn thiện của mẫu {name} ngay trên mặt bàn nhé.",
            "Mở thử thao tác thực tế từng chi tiết đây: {props}, cảm giác bấm và đóng mở rất gọn.",
            "Mức giá khoảng {price_spoken}, mọi người xem thêm thông số ở giỏ hàng góc trái nhé!",
        ],
        "voice_lines_short": [
            "Soi cận ngoại hình mẫu {name} đây nhé.",
            "Thử mở thao tác thực tế: {props}.",
            "Giá khoảng {price_spoken} ở giỏ hàng góc trái ạ.",
        ],
    },
    "fashion": {
        "label": "Thời trang / Túi ví / Giày dép / Phụ kiện",
        "example_name": "Túi Đeo Chéo Da Mềm Phong Cách Hàn Quốc",
        "example_props": "chất da mềm mịn, đường chỉ may tỉ mỉ, khóa kéo trơn tru đựng vừa iPad",
        "example_deal": "Chất liệu mềm mịn • Dễ phối đồ",
        "sfx_cue": "Soft leather/fabric rustle, smooth metal zipper zip-up sound, realistic indoor room tone.",
        "hashtags": ["#thoitrang", "#phukienthoitrang", "#tiktokshop", "#ootd", "#unbox"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the zipped fashion item/bag in hands in natural daylight, slowly rotating left and right to inspect shape, true color, and stitching (keep zipped, do NOT open yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Unzipping the smooth metal zipper once, pressing the soft leather/fabric with fingers, and placing a phone/wallet inside to test real capacity",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the bag neatly packed/held open at the exact same angle while fingers glide across the material texture and metal clasp",
        ],
        "voice_lines": [
            "Cầm tận tay xoay ngang dọc cho mọi người xem phom dáng thực tế của em {name} nhé.",
            "Mở khóa kiểm tra chất liệu bên trong đây ạ: {props}, đường may khá chỉn chu.",
            "Dễ phối nhiều kiểu đồ — giá khoảng {price_spoken} ngay ở giỏ hàng góc trái nhé!",
        ],
        "voice_lines_short": [
            "Xem phom dáng thực tế của {name} nhé.",
            "Kiểm tra chất liệu bên trong: {props}.",
            "Giá khoảng {price_spoken} ở giỏ hàng góc trái ạ.",
        ],
    },
    "general": {
        "label": "Đa năng / Sản phẩm tự do bất kỳ",
        "example_name": "Sản phẩm Hot Trend TikTok Shop",
        "example_props": "xoay ngang xoay dọc soi bao bì, mở nắp test trực tiếp trên tay",
        "example_deal": "Cầm tận tay soi chi tiết thực tế",
        "sfx_cue": "Natural handheld smartphone unboxing rustle, realistic product handling ASMR, warm indoor room ambience.",
        "hashtags": ["#tiktokshop", "#affiliatetiktok", "#reviewchanthat", "#dealhoi", "#pov"],
        "actions": [
            "Hands-only first-person POV (no human face visible): Holding the closed product in hands and tilting/rotating it left and right toward the smartphone lens to inspect packaging and sharp label details (do NOT open or test yet)",
            "Hands-only POV ACTION DESIGN (no human face visible): Opening or testing the product once directly on the hand or tabletop step-by-step right in front of the lens",
            "Hands-only close-up POV (no human face visible): CONTINUITY SHOT keeping the already-tested product and exact visible result close to the camera beside its packaging (do NOT repeat opening/testing from scratch)",
        ],
        "voice_lines": [
            "Hôm nay mình cầm tận tay quay cận cho mọi người xem thực tế em {name} này nhé.",
            "Điểm đáng chú ý nhất là phần {props}, thao tác trực tiếp nhìn rất rõ luôn đấy ạ.",
            "Giá khoảng {price_spoken}, mình để link sản phẩm ngay ở giỏ hàng góc trái nhé!",
        ],
        "voice_lines_short": [
            "Quay cận thực tế sản phẩm {name} đây nhé.",
            "Thao tác trực tiếp: {props}.",
            "Giá khoảng {price_spoken} ở giỏ hàng góc trái ạ.",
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
        "label": "Omni Flash (Google Flow — tiết kiệm credit nhất, hỗ trợ Voices)",
        "prompt_note": "Omni Flash",
    },
    "veo3_lite": {
        "label": "Veo 3.1 Lite (Google Flow — ~10 credit/clip, chỉ Ingredients ảnh)",
        "prompt_note": "Veo 3.1 Lite",
    },
    "veo3_fast": {
        "label": "Veo 3.1 Fast (Google Flow — chất lượng cao có tiếng, chỉ Ingredients ảnh)",
        "prompt_note": "Veo 3.1 Fast",
    },
}

DEFAULT_FLOW_WORKFLOW_MODE = "ingredients_voice_ref"

REFERENCE_ASSET_ROLES: dict[str, str] = {
    "primary_anchor": "Ảnh gốc #1 (Khóa ngoại hình & bao bì suốt video)",
    "back_label": "Ảnh mặt sau / tem nhãn",
    "texture_inside": "Ảnh chất bên trong / swatch",
    "test_result": "Ảnh kết quả sau khi test",
    "hand_reference": "Ảnh mẫu tay / phụ kiện",
    "background_reference": "Ảnh bối cảnh / đạo cụ",
}

FLOW_WORKFLOW_MODES: dict[str, dict[str, Any]] = {
    "ingredients_voice_ref": {
        "label": "Ingredients + Voice Reference (@Voice) — Khuyến nghị (Omni Flash)",
        "supports_models": ["omni_flash"],
        "uses_voice_ref": True,
        "guide_vi": (
            "Trong Google Flow (Omni Flash), chọn Video > Ingredients > Add > Voices để gắn mẫu giọng @Voice "
            "(kiểm tra mục Voices trên tài khoản Google Flow của bạn trước), và luôn giữ Ảnh gốc #1 làm nguyên liệu tham chiếu chính cho mọi cảnh."
        ),
    },
    "prompt_only_ingredients": {
        "label": "Ingredients (Ảnh gốc #1) + Prompt Lock — Dự phòng",
        "supports_models": ["omni_flash", "veo3_lite", "veo3_fast"],
        "uses_voice_ref": False,
        "guide_vi": (
            "Gắn Ảnh gốc #1 vào Ingredients ở TẤT CẢ các cảnh (KHÔNG dùng @Voice); dùng được cho cả Omni Flash và Veo 3.1."
        ),
    },
    "frames_to_video": {
        "label": "Frames to Video (Chụp frame cuối cảnh trước nối tiếp)",
        "supports_models": ["omni_flash", "veo3_lite", "veo3_fast"],
        "uses_voice_ref": False,
        "guide_vi": (
            "Chế độ độc lập KHÔNG dùng chung với Voice Reference: Cảnh 1 dùng Ảnh gốc #1; các cảnh 2..N tách frame cuối cảnh trước làm Start Frame để khóa góc máy & nền."
        ),
    },
}

CLIP_REVIEW_CHECKLIST: list[dict[str, str]] = [
    {"key": "product_match", "label": "Đúng sản phẩm & bao bì như Ảnh gốc #1"},
    {"key": "logo_color_match", "label": "Đúng chữ/logo/tông màu, không biến dạng nhãn"},
    {"key": "hands_bg_match", "label": "Đúng bàn tay, móng tay, tay áo & bối cảnh cố định"},
    {"key": "voice_match", "label": "Khớp giọng đọc (hoặc im lặng theo cấu hình)"},
    {"key": "motion_continuity_match", "label": "Đúng trạng thái nối tiếp (không mở/bôi/cắt lặp lại)"},
]

SCENE_PROGRESSIONS: dict[str, list[dict[str, str]]] = {
    "makeup": [
        {
            "start": "Product cap/case completely closed and intact in hand",
            "action": "Rotate and tilt closed packaging cleanly under POV lighting",
            "end": "Product still closed and unswatched on palm/tabletop",
            "forbidden": "Do not open, do not swatch, do not wipe or show dirty hand",
        },
        {
            "start": "Open once from sealed/closed state",
            "action": "Apply one single swatch stroke onto clean back of left hand (or dab once on sponge)",
            "end": "One crisp fresh swatch visible on left hand alongside open product",
            "forbidden": "Do not apply on human face; do not repeat swatching multiple times",
        },
        {
            "start": "Resume with the single existing swatch already on left hand",
            "action": "Blend gently ONCE if already swatched in scene 2 and tilt under light to show true tone",
            "end": "Even blended finish visible beside the SAME open shade",
            "forbidden": "Do not reset to a clean hand; do not pick up a closed cap and re-swatch from zero",
        },
        {
            "start": "Keep the tested hand and open shade in frame",
            "action": "Close cap lightly or hold open beside label close-up for side-angle detail",
            "end": "Product and tested shade finish crisp side by side",
            "forbidden": "Do not swap to a different shade or background",
        },
        {
            "start": "Hold the same product beside the finished swatch on hand",
            "action": "Gentle double-tap cue over POV tabletop pointing toward left cart area",
            "end": "Product hero label sharp with finished test state visible",
            "forbidden": "Do not change packaging color or hand sleeves",
        },
    ],
    "beauty": [
        {
            "start": "Bottle/tube/jar clean and sealed or capped",
            "action": "Turn bottle/tube slowly to inspect front label and finish",
            "end": "Container still closed cleanly in hand",
            "forbidden": "Do not squeeze out product or wet hand yet",
        },
        {
            "start": "Uncap or press pump ONCE",
            "action": "Dispense one neat drop/dab onto back of left hand",
            "end": "Single clear drop or cream dab resting cleanly on skin",
            "forbidden": "Keep strictly hands-only POV; do not squeeze repeatedly",
        },
        {
            "start": "Resume with the dispensed dab already on back of hand",
            "action": "Spread smoothly ONCE until absorbed/glowing",
            "end": "Moist non-sticky finish on skin beside the same bottle",
            "forbidden": "Do not reset to dry unopened bottle; do not re-dispense",
        },
        {
            "start": "Keep moisturized skin glow visible beside same container",
            "action": "Tilt bottle back/side slightly to highlight real capacity/text",
            "end": "Bottle and hydrated skin finish clear under soft light",
            "forbidden": "Do not change cap color, bottle shape, or background",
        },
        {
            "start": "Hold same skincare/supplement item cleanly at POV angle",
            "action": "Frame clearly with steady hand for cart callout",
            "end": "Crisp bottle label next to subtle healthy glow on hand",
            "forbidden": "Do not alter texture or invent claims not on label",
        },
    ],
    "food": [
        {
            "start": "Package/bag/box completely sealed and intact",
            "action": "Rotate sealed pack cleanly to show weight/branding clearly",
            "end": "Pack still sealed on hand over POV tabletop",
            "forbidden": "Do not tear, cut, or spill before Scene 2",
        },
        {
            "start": "Tear or open sealed pack ONCE",
            "action": "Reveal/break/pour one clean bite-sized portion into hand or bowl/cup",
            "end": "Pack opened ONCE with real texture/filling visible inside",
            "forbidden": "Keep strictly hands-only POV; do not re-tear unopened pack",
        },
        {
            "start": "Resume with the ALREADY opened pack and separated bite/portion",
            "action": "Lift close to POV camera showing crispy/juicy/creamy texture",
            "end": "Open pack + close-up texture side by side",
            "forbidden": "Do not reset to sealed bag and re-open from scratch",
        },
        {
            "start": "Keep opened pack and real interior portion in frame",
            "action": "Slowly tilt portion once to highlight ingredients without spilling",
            "end": "Clear real texture next to original pouch/box",
            "forbidden": "Do not swap flavor color or dishware props",
        },
        {
            "start": "Same opened pack cleanly upright beside sample bite",
            "action": "Steady POV hero hold near tabletop for final CTA",
            "end": "Clean appetizing framing matching Scene 1 packaging",
            "forbidden": "Do not reset props or swap bowls/glasses",
        },
    ],
    "fashion": [
        {
            "start": "Item zipped/folded cleanly on hand or tabletop",
            "action": "Rotate front & side silhouette slowly to inspect material",
            "end": "Item intact with stitching & hardware sharp",
            "forbidden": "Do not unzip/open clasp in Scene 1",
        },
        {
            "start": "Unzip/unclasp/turn seam ONCE",
            "action": "Check stitching, zipper, strap, and inner compartment once",
            "end": "Compartment/fabric close-up clearly visible in hands",
            "forbidden": "Do not repeat zipping/unzipping continuously",
        },
        {
            "start": "Keep same item with inspected strap/fabric in hand",
            "action": "Demonstrate fit/stretch/drape smoothly in POV angle",
            "end": "Natural drape and hardware matching Scene 1 color",
            "forbidden": "Keep strictly hands-only POV; do not change bag/garment color",
        },
        {
            "start": "Hold item from quarter-turn angle showing lining or strap",
            "action": "Tug strap or smooth fabric gently once",
            "end": "Crisp shape retention visible",
            "forbidden": "Do not change sleeves or background tabletop",
        },
        {
            "start": "Zip/close or fold neatly again for final hero POV frame",
            "action": "Rest cleanly on palm for left-cart callout",
            "end": "Original silhouette intact and faithful to Anchor Image #1",
            "forbidden": "Do not invent extra pockets or logos",
        },
    ],
    "home": [
        {
            "start": "Device clean, assembled, powered off",
            "action": "Turn device in hand to show exact size, ports, and buttons",
            "end": "Device ready for activation on POV surface",
            "forbidden": "Do not power on or demo full action yet",
        },
        {
            "start": "Press button / switch ON ONCE",
            "action": "Demonstrate its single core function once cleanly",
            "end": "Device actively showing clear working result on hand/tabletop",
            "forbidden": "Do not repeatedly toggle power off/on",
        },
        {
            "start": "Resume immediately after Scene 2 action result",
            "action": "Hold close to show finished result & solid material build",
            "end": "Result + device chassis visible in same lighting",
            "forbidden": "Do not reset to boxed/unpressed start state",
        },
        {
            "start": "Keep device and accessories on same fixed tabletop",
            "action": "Show charging port / detachment / joint cleanly in hand",
            "end": "Build detail clear without background shift",
            "forbidden": "Do not change color finish or add unverified accessories",
        },
        {
            "start": "Device resting upright in palm/tabletop hero pose",
            "action": "Gentle double-tap or steady tilt for left-cart CTA",
            "end": "Exact match to Anchor Image #1 shape & proportions",
            "forbidden": "Do not swap desk props or sleeve style",
        },
    ],
    "tech": [
        {
            "start": "Tech accessory/device clean, compact, cable/case folded",
            "action": "Rotate slowly to inspect matte finish, ports, and compact size",
            "end": "Device intact cleanly in palm over desk",
            "forbidden": "Do not plug in or switch on in Scene 1",
        },
        {
            "start": "Plug connector / snap magnetic mount / press button ONCE",
            "action": "Demonstrate instant connection or working indicator cleanly once",
            "end": "Working indicator light or snap-fit result clearly visible",
            "forbidden": "Do not repeatedly plug/unplug multiple times",
        },
        {
            "start": "Resume with connected/powered tech accessory active on desk",
            "action": "Inspect cable bend, port fit, and real build quality close-up",
            "end": "Connected setup stable under identical desk lighting",
            "forbidden": "Do not reset to disconnected state or swap desk props",
        },
        {
            "start": "Same tech device held from quarter-turn detail angle",
            "action": "Turn slightly to keep logos, prongs, or LED sharp",
            "end": "Consistent color and scale matching Anchor Image #1",
            "forbidden": "Do not invent unverified wattage or screen metrics",
        },
        {
            "start": "Hold product cleanly near POV center over tabletop",
            "action": "Steady hero frame guiding attention toward left cart",
            "end": "True-to-life finish matching Anchor Image #1",
            "forbidden": "Do not alter sleeve style or desk background",
        },
    ],
    "general": [
        {
            "start": "Product packaging completely intact and closed",
            "action": "Rotate and tilt product slowly on hand in POV view",
            "end": "Closed exterior still clean and unblemished",
            "forbidden": "Do not open, unbox, or alter state in Scene 1",
        },
        {
            "start": "Open or demonstrate core feature ONCE",
            "action": "Reveal real interior texture/detail once cleanly in frame",
            "end": "Opened/tested state clearly visible beside packaging",
            "forbidden": "Keep strictly hands-only POV; do not repeat unboxing twice",
        },
        {
            "start": "Resume directly from Scene 2 opened/tested state",
            "action": "Inspect close-up quality under natural light without resetting",
            "end": "Consistent tested product state in same POV framing",
            "forbidden": "Do not reset to closed box or swap props left/right",
        },
        {
            "start": "Keep same tested product in hand",
            "action": "Show secondary angle or material detail beside Anchor #1 exterior",
            "end": "Sharp label and finish with matching lighting",
            "forbidden": "Do not switch background surface or sleeve style",
        },
        {
            "start": "Hero angle holding same product clearly",
            "action": "Gentle double-tap cue over POV tabletop for left-cart CTA",
            "end": "Faithful shape, color, and label matching Anchor Image #1",
            "forbidden": "Keep strictly hands-only POV without extra unverified props",
        },
    ],
}


def _sanitize_single_line(text: Any, max_len: int = 240) -> str:
    cleaned = re.sub(r"[\r\n\t]+", " ", str(text or "")).strip()
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned[:max_len]


def _sync_reference_assets(
    existing_assets: Any,
    product_images: list[str] | None,
) -> list[dict[str, str]]:
    """Keep reference_assets aligned with actual project product_images; #1 is always primary_anchor."""
    imgs = [str(p).strip() for p in (product_images or []) if str(p).strip()]
    role_by_path: dict[str, tuple[str, str]] = {}
    if isinstance(existing_assets, list):
        for item in existing_assets:
            if not isinstance(item, dict):
                continue
            p = str(item.get("path") or "").strip()
            r = str(item.get("role") or "").strip()
            n = _sanitize_single_line(item.get("note") or "", 120)
            if p and r in REFERENCE_ASSET_ROLES:
                role_by_path[p] = (r, n)
    out: list[dict[str, str]] = []
    for idx, p in enumerate(imgs):
        fname = Path(p).name
        if idx == 0:
            prev_note = role_by_path.get(p, ("primary_anchor", ""))[1]
            out.append(
                {
                    "index": "1",
                    "path": p,
                    "filename": fname,
                    "role": "primary_anchor",
                    "role_label": REFERENCE_ASSET_ROLES["primary_anchor"],
                    "note": prev_note or "Ảnh tham chiếu gốc bắt buộc ở mọi cảnh",
                }
            )
        else:
            prev_role, prev_note = role_by_path.get(p, ("texture_inside", ""))
            if prev_role == "primary_anchor":
                prev_role = "texture_inside"
            out.append(
                {
                    "index": str(idx + 1),
                    "path": p,
                    "filename": fname,
                    "role": prev_role,
                    "role_label": REFERENCE_ASSET_ROLES.get(prev_role, prev_role),
                    "note": prev_note,
                }
            )
    return out


def get_primary_anchor_path(product_images: list[str] | None, continuity_profile: dict[str, Any] | None = None) -> str | None:
    imgs = [str(p).strip() for p in (product_images or []) if str(p).strip()]
    if not imgs:
        return None
    if isinstance(continuity_profile, dict):
        assets = continuity_profile.get("reference_assets")
        if isinstance(assets, list):
            for a in assets:
                if isinstance(a, dict) and a.get("role") == "primary_anchor":
                    cand = str(a.get("path") or "").strip()
                    if cand in imgs:
                        return cand
    return imgs[0]


def normalize_continuity_profile(
    raw_profile: dict[str, Any] | None = None,
    product_name: str = "",
    pov_setting: str = "auto",
    voice_style: str | None = None,
    flow_model: str = "omni_flash",
    product_images: list[str] | None = None,
) -> dict[str, Any]:
    """Normalize continuity lock config strictly from verified BOSS inputs without fabricating specs."""
    raw = raw_profile if isinstance(raw_profile, dict) else {}
    voice_key, voice_cfg = get_voice_profile(voice_style)
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    setting_cfg = POV_SETTINGS.get(pov_setting, POV_SETTINGS["auto"])
    model_key = flow_model if flow_model in FLOW_MODELS else "omni_flash"

    req_mode = str(raw.get("workflow_mode") or DEFAULT_FLOW_WORKFLOW_MODE).strip()
    if req_mode not in FLOW_WORKFLOW_MODES:
        req_mode = DEFAULT_FLOW_WORKFLOW_MODE

    raw_vref_name = re.sub(r"[^a-zA-Z0-9_-]", "", str(raw.get("voice_ref_name") or "GiongChinhReview").lstrip("@"))[:40]
    if not raw_vref_name:
        raw_vref_name = "GiongChinhReview"

    vref_status = str(raw.get("voice_ref_status") or "unverified").strip().lower()
    if vref_status not in ("unverified", "confirmed", "unavailable"):
        vref_status = "unverified"

    effective_mode = req_mode
    fallback_reason = ""
    if req_mode == "ingredients_voice_ref":
        if not has_speech:
            effective_mode = "prompt_only_ingredients"
            fallback_reason = "Đang chọn chế độ Không lời thoại (no_speech) nên tự tắt @Voice."
        elif model_key != "omni_flash":
            effective_mode = "prompt_only_ingredients"
            fallback_reason = f"Model {FLOW_MODELS[model_key]['prompt_note']} không hỗ trợ @Voice như Omni Flash — fallback sang Ingredients + Prompt Lock."
        elif vref_status == "unavailable":
            effective_mode = "prompt_only_ingredients"
            fallback_reason = "Tài khoản Flow chưa khả dụng Voice Reference (unavailable) — fallback sang Ingredients + Prompt Lock."

    use_voice_ref_tag = bool(
        effective_mode == "ingredients_voice_ref" and has_speech and model_key == "omni_flash" and vref_status != "unavailable"
    )

    assets = _sync_reference_assets(raw.get("reference_assets"), product_images)
    primary_img = assets[0]["filename"] if assets else ""

    variant_shade = _sanitize_single_line(raw.get("variant_shade") or "", 140)
    packaging_details = _sanitize_single_line(raw.get("packaging_details") or "", 180)
    label_logo_text = _sanitize_single_line(raw.get("label_logo_text") or "", 180)
    dimensions_scale = _sanitize_single_line(raw.get("dimensions_scale") or "", 140)
    hand_style = _sanitize_single_line(raw.get("hand_style") or "", 160)
    camera_lighting_note = _sanitize_single_line(raw.get("camera_lighting_note") or "", 160)

    unverified_fields: list[str] = []
    if not variant_shade:
        unverified_fields.append("Phiên bản / màu / dung tích")
    if not packaging_details:
        unverified_fields.append("Chất liệu & hình dáng bao bì")
    if not label_logo_text:
        unverified_fields.append("Logo / chữ trên nhãn")
    if not dimensions_scale:
        unverified_fields.append("Tỉ lệ kích thước so với bàn tay")
    if not hand_style:
        unverified_fields.append("Đặc điểm bàn tay / móng / tay áo")
    if not primary_img:
        unverified_fields.append("Ảnh gốc #1 (primary_anchor)")
    if effective_mode == "ingredients_voice_ref" and vref_status == "unverified":
        unverified_fields.append("Khả dụng Voice Reference (@Voice) trên tài khoản Google Flow")

    return {
        "schema_version": 1,
        "product_display_name": _sanitize_single_line(product_name or raw.get("product_display_name") or "", 140),
        "variant_shade": variant_shade,
        "packaging_details": packaging_details,
        "label_logo_text": label_logo_text,
        "dimensions_scale": dimensions_scale,
        "hand_style": hand_style,
        "camera_lighting_note": camera_lighting_note or _sanitize_single_line(setting_cfg.get("label", ""), 120),
        "pov_setting": pov_setting,
        "workflow_mode": req_mode,
        "effective_workflow_mode": effective_mode,
        "workflow_fallback_reason": fallback_reason,
        "voice_ref_name": raw_vref_name,
        "voice_ref_status": vref_status,
        "voice_ref_effective": use_voice_ref_tag,
        "reference_assets": assets,
        "primary_anchor_filename": primary_img,
        "unverified_fields": unverified_fields,
    }


def build_continuity_lock_block(
    profile: dict[str, Any],
    scene_index: int,
    category: str,
    pov_setting: str,
    voice_style: str,
    flow_model: str,
    product_name: str,
) -> str:
    """Build deterministic single-line English CONTINUITY LOCK block for a scene without fabricating unverified facts."""
    p = normalize_continuity_profile(
        profile,
        product_name=product_name,
        pov_setting=pov_setting,
        voice_style=voice_style,
        flow_model=flow_model,
        product_images=[a["path"] for a in (profile.get("reference_assets") or []) if isinstance(a, dict) and a.get("path")],
    )
    prog_list = SCENE_PROGRESSIONS.get(category, SCENE_PROGRESSIONS["general"])
    prog = prog_list[min(max(scene_index, 1), len(prog_list)) - 1]
    primary_file = p["primary_anchor_filename"] or "UPLOADED_PRODUCT_IMAGE_1"

    spec_parts = [f"Anchor={primary_file}"]
    spec_parts.append(f"Variant={p['variant_shade']}" if p["variant_shade"] else "Variant=match Anchor #1 exactly (do NOT invent shade)")
    spec_parts.append(f"Pack={p['packaging_details']}" if p["packaging_details"] else "Pack=match Anchor #1 shape/cap only (no extra claims)")
    spec_parts.append(f"Label={p['label_logo_text']}" if p["label_logo_text"] else "Label=reproduce Anchor #1 printed text cleanly")
    spec_parts.append(f"Scale={p['dimensions_scale']}" if p["dimensions_scale"] else "Scale=natural palm scale matching Anchor #1")
    hand_str = p["hand_style"] or "same reviewer hands, natural short unpolished nails, consistent sleeve/cuff (do NOT fabricate unverified traits)"

    mode_eff = p["effective_workflow_mode"]
    if mode_eff == "ingredients_voice_ref" and p["voice_ref_effective"]:
        wf_str = f"FlowMode=Ingredients + @{p['voice_ref_name']} VoiceRef (keep {primary_file} attached)"
    elif mode_eff == "frames_to_video":
        wf_str = f"FlowMode=Frames-to-Video standalone (Scene 1 from {primary_file}; Scene 2+ start from previous scene last frame, NO VoiceRef)"
    else:
        wf_str = f"FlowMode=Ingredients Prompt-Only (attach {primary_file} to every scene, NO VoiceRef tag)"

    return (
        f"CONTINUITY LOCK (Scene {scene_index}): "
        f"[{'; '.join(spec_parts)}] "
        f"[Hands: {hand_str}] "
        f"[{wf_str}] "
        f"[State: START={prog['start']} -> ONCE={prog['action']} -> END={prog['end']} | FORBIDDEN: {prog['forbidden']}]"
    )

DEFAULT_VOICE_STYLE = "female_north"

VOICE_STYLES: dict[str, dict[str, Any]] = {
    "female_north": {
        "label": "Nữ miền Bắc (Hà Nội) — Tự nhiên, rõ lời, review bán hàng (Mặc định)",
        "speaker_id": "VN-NORTH-F1",
        "gender": "female",
        "dialect": "northern_vietnamese",
        "dialect_vi": "Miền Bắc (Hà Nội)",
        "has_speech": True,
        "is_legacy": False,
        "pronouns_vi": "mình — mọi người",
        "pace_vi": "nhịp vừa phải, rõ phụ âm cuối, không nói gấp",
        "timbre_vi": "trong ấm, gần gũi, tự nhiên review bán hàng",
        "flow_prompt": "Natural friendly young Northern Vietnamese (Hanoi) female reviewer voice (Speaker VN-NORTH-F1), clear warm timbre, steady moderate pace",
        "voice_lock_en": "VOICE CONSISTENCY LOCK (SPEAKER VN-NORTH-F1 — DO NOT CHANGE SPEAKER OR ACCENT ACROSS SCENES): Single consistent young Northern Vietnamese (Hanoi) female reviewer voice, natural warm clear timbre, friendly conversational sales-review tone, steady moderate pace with crisp pronunciation, zero Southern or Central accent drift, keep the exact same speaker across all scenes.",
        "voice_lock_vi": "Khóa 1 giọng nữ miền Bắc (Hà Nội) xuyên suốt mọi cảnh — âm sắc trong ấm, nhịp vừa rõ chữ, xưng 'mình' tự nhiên (lưu ý: cần nghe kiểm tra lại trên clip Google Flow thật).",
        "edge_voice": "vi-VN-HoaiMyNeural",
        "edge_voice_note": "Edge TTS vi-VN-HoaiMyNeural (chưa kiểm nghe xác minh phương ngữ Bắc; cần nghe thử trước khi xuất)",
    },
    "male_north": {
        "label": "Nam miền Bắc (Hà Nội) — Dứt khoát, rõ chữ, review thực tế",
        "speaker_id": "VN-NORTH-M1",
        "gender": "male",
        "dialect": "northern_vietnamese",
        "dialect_vi": "Miền Bắc (Hà Nội)",
        "has_speech": True,
        "is_legacy": False,
        "pronouns_vi": "mình — mọi người",
        "pace_vi": "nhịp gọn, dứt khoát, rõ chữ",
        "timbre_vi": "trầm vừa, rõ tiếng, tin cậy, tự nhiên",
        "flow_prompt": "Natural confident young Northern Vietnamese (Hanoi) male reviewer voice (Speaker VN-NORTH-M1), warm mid-low timbre, crisp steady pace",
        "voice_lock_en": "VOICE CONSISTENCY LOCK (SPEAKER VN-NORTH-M1 — DO NOT CHANGE SPEAKER OR ACCENT ACROSS SCENES): Single consistent young Northern Vietnamese (Hanoi) male reviewer voice, natural warm mid-low timbre, confident friendly sales-review delivery, steady crisp pace, zero Southern or Central accent drift, keep the exact same speaker across all scenes.",
        "voice_lock_vi": "Khóa 1 giọng nam miền Bắc (Hà Nội) xuyên suốt mọi cảnh — âm sắc trầm rõ, nhịp dứt khoát, xưng 'mình' tự nhiên (lưu ý: cần nghe kiểm tra lại trên clip Google Flow thật).",
        "edge_voice": "vi-VN-NamMinhNeural",
        "edge_voice_note": "Edge TTS vi-VN-NamMinhNeural (chưa kiểm nghe xác minh phương ngữ Bắc; cần nghe thử trước khi xuất)",
    },
    "asmr_soft": {
        "label": "Thì thầm ASMR nhẹ (Nữ miền Bắc, ít lời)",
        "speaker_id": "VN-NORTH-ASMR1",
        "gender": "female",
        "dialect": "northern_vietnamese",
        "dialect_vi": "Miền Bắc (Hà Nội — thì thầm ASMR)",
        "has_speech": True,
        "is_legacy": False,
        "pronouns_vi": "mình — mọi người",
        "pace_vi": "chậm rãi, nhẹ nhàng, ưu tiên tiếng thao tác thật",
        "timbre_vi": "thì thầm gần mic, êm dịu",
        "flow_prompt": "Soft calm Northern Vietnamese (Hanoi) female ASMR whispering voice (Speaker VN-NORTH-ASMR1), minimal gentle speech with crisp product SFX",
        "voice_lock_en": "VOICE CONSISTENCY LOCK (SPEAKER VN-NORTH-ASMR1 — DO NOT CHANGE SPEAKER OR ACCENT ACROSS SCENES): Single consistent soft calm Northern Vietnamese (Hanoi) female ASMR whispering voice, gentle close-mic airy timbre, slow relaxed pace, minimal speech paired with crisp realistic product SFX, zero accent drift across all scenes.",
        "voice_lock_vi": "Khóa 1 giọng ASMR nữ miền Bắc thì thầm nhẹ xuyên suốt mọi cảnh, ưu tiên âm thanh thao tác sản phẩm.",
        "edge_voice": "vi-VN-HoaiMyNeural",
        "edge_voice_note": "Edge TTS vi-VN-HoaiMyNeural (không phải giọng thì thầm ASMR thật và chưa kiểm nghe phương ngữ Bắc)",
    },
    "no_speech": {
        "label": "Chỉ âm thanh ASMR thực tế (Không lời thoại)",
        "speaker_id": "NO-SPEECH",
        "gender": "none",
        "dialect": "none",
        "dialect_vi": "Không lời thoại (chỉ ASMR)",
        "has_speech": False,
        "is_legacy": False,
        "pronouns_vi": "",
        "pace_vi": "không lời thoại",
        "timbre_vi": "chỉ âm thanh thao tác thực tế",
        "flow_prompt": "No spoken dialogue, pure realistic ASMR tactile product handling sound effects only",
        "voice_lock_en": "AUDIO LOCK (STRICT NO-SPEECH): Strictly NO spoken dialogue, NO voiceover, NO narrator, and NO whispering speech in any scene. Pure realistic ASMR tactile product handling sound effects and natural room tone only.",
        "voice_lock_vi": "Khóa chỉ âm thanh ASMR thực tế — tuyệt đối không lời thoại ở mọi cảnh.",
        "edge_voice": "none",
        "edge_voice_note": "Không dùng TTS",
    },
    "female_young": {
        "label": "Nữ trẻ (Dự án cũ — tương thích giọng nữ miền Bắc)",
        "speaker_id": "VN-LEGACY-F1",
        "gender": "female",
        "dialect": "northern_vietnamese",
        "dialect_vi": "Miền Bắc (tương thích dự án cũ)",
        "has_speech": True,
        "is_legacy": True,
        "pronouns_vi": "mình — mọi người",
        "pace_vi": "nhịp vừa phải, rõ chữ",
        "timbre_vi": "trong ấm, tự nhiên",
        "flow_prompt": "Natural friendly young Northern Vietnamese female voice (Speaker VN-LEGACY-F1), clear warm timbre, steady moderate pace",
        "voice_lock_en": "VOICE CONSISTENCY LOCK (SPEAKER VN-LEGACY-F1 — DO NOT CHANGE SPEAKER OR ACCENT ACROSS SCENES): Single consistent young Northern Vietnamese female voice, clear warm timbre, steady moderate pace, zero Southern or Central accent drift across all scenes.",
        "voice_lock_vi": "Hồ sơ dự án cũ được giữ nguyên mã — khóa 1 giọng nữ miền Bắc xuyên suốt.",
        "edge_voice": "vi-VN-HoaiMyNeural",
        "edge_voice_note": "Edge TTS vi-VN-HoaiMyNeural (chưa kiểm nghe xác minh phương ngữ Bắc)",
    },
    "male_south": {
        "label": "Nam miền Nam (Dự án cũ — giữ nguyên hồ sơ cũ)",
        "speaker_id": "VN-LEGACY-MS1",
        "gender": "male",
        "dialect": "southern_vietnamese",
        "dialect_vi": "Miền Nam (hồ sơ cũ giữ nguyên)",
        "has_speech": True,
        "is_legacy": True,
        "pronouns_vi": "mình — mọi người",
        "pace_vi": "dứt khoát, rõ chữ",
        "timbre_vi": "trẻ trung, năng lượng",
        "flow_prompt": "Energetic friendly young Southern Vietnamese male voice (Speaker VN-LEGACY-MS1), natural clear delivery",
        "voice_lock_en": "VOICE CONSISTENCY LOCK (SPEAKER VN-LEGACY-MS1 — DO NOT CHANGE SPEAKER OR ACCENT ACROSS SCENES): Single consistent young Southern Vietnamese male voice, energetic clear delivery, keep the exact same speaker across all scenes.",
        "voice_lock_vi": "Hồ sơ dự án cũ (giọng nam miền Nam) được giữ nguyên không tự ý đổi.",
        "edge_voice": "vi-VN-NamMinhNeural",
        "edge_voice_note": "Edge TTS vi-VN-NamMinhNeural",
    },
}


def get_voice_profile(voice_style: str | None) -> tuple[str, dict[str, Any]]:
    """Resolve stored voice_style preserving legacy profiles cleanly, defaulting new projects to female_north."""
    key = (voice_style or "").strip()
    if key in VOICE_STYLES:
        return key, VOICE_STYLES[key]
    return DEFAULT_VOICE_STYLE, VOICE_STYLES[DEFAULT_VOICE_STYLE]


def build_voice_lock_block(voice_style: str | None) -> str:
    """Return deterministic English speaker/dialect lock string to inject into every scene prompt."""
    _, cfg = get_voice_profile(voice_style)
    return str(cfg["voice_lock_en"])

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
    """Format VND price as clear spoken Vietnamese with explicit currency unit so TTS/Flow never drops digits."""
    price = max(0, int(price_vnd or 0))
    if price >= 1_000_000:
        tr = price // 1_000_000
        rem_k = (price % 1_000_000) // 1_000
        rem_d = price % 1_000
        parts = [f"{tr} triệu"]
        if rem_k > 0:
            parts.append(f"{rem_k} nghìn")
        if rem_d > 0:
            parts.append(f"{rem_d}")
        parts.append("đồng")
        return " ".join(parts)
    if price >= 1_000:
        k = price // 1_000
        rem_d = price % 1_000
        if rem_d > 0:
            return f"{k} nghìn {rem_d} đồng"
        return f"{k} nghìn đồng"
    return f"{price} đồng"


EST_VI_WPS_FAST = 3.8
EST_VI_WPS_MID = 3.3
EST_VI_WPS_SLOW = 2.8


def estimate_speech_duration_vi(text: str, target_duration_sec: float, scene_label: str = "") -> dict[str, Any]:
    """Estimate Vietnamese speaking time from word count ONLY (never claims real audio measurement)."""
    clean = re.sub(r"\s+", " ", (text or "").strip())
    tokens = [t for t in re.split(r"[\s,.;:!?()\"“”•—–/|]+", clean) if t]
    word_count = len(tokens)
    target = max(1.0, float(target_duration_sec or 8.0))
    est_low = round(word_count / EST_VI_WPS_FAST, 2)
    est_mid = round(word_count / EST_VI_WPS_MID, 2)
    est_high = round(word_count / EST_VI_WPS_SLOW, 2)
    over = bool(word_count > 0 and (est_high > target * 0.92 or est_mid > target * 0.85))
    prefix = f"{scene_label}: " if scene_label else ""
    warning = (
        f"{prefix}Lời thoại dài {word_count} từ, ước tính đọc khoảng {est_low:.1f}–{est_high:.1f}s "
        f"(khá sát/vượt mức {target:.0f}s của cảnh — ước tính theo số từ, chưa phải đo audio thật; "
        f"nên rút gọn câu để tránh cắt lời khi ghép)."
        if over
        else ""
    )
    return {
        "word_count": word_count,
        "target_duration_sec": target,
        "estimated_sec_low": est_low,
        "estimated_sec_mid": est_mid,
        "estimated_sec_high": est_high,
        "is_over_estimate": over,
        "is_audio_measurement": False,
        "method_note": "Ước tính từ độ dài chữ (~2.8–3.8 từ/giây), chỉ mang tính tham khảo trước khi tạo/nghe clip thật.",
        "warning": warning,
    }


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
    voice_lock_en: str = "",
    continuity_lock_en: str = "",
) -> str:
    voice_key, voice_cfg = get_voice_profile(voice_style)
    effective_voice_lock = voice_lock_en or str(voice_cfg["voice_lock_en"])
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    if has_speech and spoken_line_vi:
        speech_part = f'{effective_voice_lock} Dialogue ({voice_prompt}): "{spoken_line_vi}"'
    else:
        speech_part = f"{effective_voice_lock} No spoken dialogue."
    orient = "Vertical 9:16" if aspect_ratio == "9:16" else ("Horizontal 16:9" if aspect_ratio == "16:9" else "Square 1:1")
    if scene_index == 1:
        subject_line = f"Subject: {product_name} (keep product intact/closed for packaging inspection — do NOT swatch, squeeze, or cut yet)."
    elif scene_index == 2:
        subject_line = f"Subject: {product_name}. Key texture/action detail to showcase in this scene: {props}."
    else:
        subject_line = f"Subject: {product_name} (DIRECT CONTINUITY after Scene 2: keep the exact same shade/color/result already on the hand or tabletop — do NOT reset to a clean hand and do NOT repeat opening/swatching from scratch)."

    continuity_part = f"{continuity_lock_en} " if continuity_lock_en else ""
    return (
        f"[{flow_model_label} | {aspect_ratio} | {clip_duration_sec}s] "
        f"{orient} strictly hands-only first-person POV smartphone review video (no human face visible, never show face or apply to face) shot handheld in {setting_prompt}. "
        f"{layout_lock_en} {continuity_part}"
        f"CONSISTENCY LOCK: Keep identical camera height/angle, identical background prop positions (never flip left/right), identical product shade/color, identical lighting direction, and identical hand skin tone across all scenes. "
        f"{subject_line} {use_ref_note} "
        f"Action: {action_en}. "
        f"Realistic natural smartphone camera movement, true-to-life hand skin texture, keep product shape and printed text sharp and faithful. "
        f"Audio: {sfx_cue} {speech_part}"
    )


_BOILERPLATE_STRIP_PHRASES: tuple[str, ...] = (
    "no human face visible",
    "never show face or apply to face",
    "zero southern or central accent drift",
    "no spoken dialogue.",
    "no spoken dialogue",
)

_SOUTHERN_CENTRAL_CUES = re.compile(
    r"\b(southern\s+vietnamese|saigon\s+accent|saigon\s+dialect|central\s+vietnamese|hue\s+accent|miền\s+nam|giọng\s+nam\s+bộ|miền\s+trung)\b",
    re.IGNORECASE,
)
_NORTHERN_CUES = re.compile(
    r"\b(northern\s+vietnamese|hanoi\s+accent|hanoi\s+dialect|miền\s+bắc|giọng\s+bắc)\b",
    re.IGNORECASE,
)
_MALE_VOICE_CUES = re.compile(
    r"\b(male\s+(?:reviewer\s+)?voice|masculine\s+voice|man(?:'s)?\s+voice|giọng\s+nam|nam\s+reviewer)\b",
    re.IGNORECASE,
)
_FEMALE_VOICE_CUES = re.compile(
    r"\b(female\s+(?:reviewer\s+)?voice|feminine\s+voice|woman(?:'s)?\s+voice|giọng\s+nữ|nữ\s+reviewer)\b",
    re.IGNORECASE,
)
_NO_SPEECH_CUES = re.compile(
    r"\b(no\s+spoken\s+dialogue|no\s+dialogue|no\s+voiceover|no\s+speech|silent\s+only|không\s+lời\s+thoại)\b",
    re.IGNORECASE,
)
_DISALLOWED_VISUAL_CUES = re.compile(
    r"\b(show\s+human\s+face|showing\s+(?:a\s+)?face|apply\s+to\s+(?:the\s+)?face|apply\s+on\s+cheek|smoke\s+outro)\b",
    re.IGNORECASE,
)
_VOICE_LOCK_HEADER_RE = re.compile(r"VOICE\s+CONSISTENCY\s+LOCK\s*\([^)]*\)", re.IGNORECASE)
_NO_SPEECH_LOCK_HEADER_RE = re.compile(r"AUDIO\s+LOCK\s*\(\s*STRICT\s+NO-SPEECH\s*\)", re.IGNORECASE)
_CONTINUITY_LOCK_HEADER_RE = re.compile(r"CONTINUITY\s+LOCK\s*\(\s*Scene\s*\d+\s*\)", re.IGNORECASE)
_AT_VOICE_MENTION_RE = re.compile(r"(?<![\w.])@([A-Za-z0-9_-]{2,40})\b")
_SPEAKER_ID_RE = re.compile(
    r"\bSPEAKER\s+([A-Z0-9]+(?:-[A-Z0-9]+)+|[A-Z_]*\d[A-Z0-9_-]*)\b",
    re.IGNORECASE,
)


def _strip_known_locks_for_audit(text: str, locks_to_strip: list[str]) -> str:
    cleaned = text or ""
    for blk in locks_to_strip:
        if blk:
            cleaned = cleaned.replace(blk, " ", 1)
    for phrase in _BOILERPLATE_STRIP_PHRASES:
        cleaned = re.sub(re.escape(phrase), " ", cleaned, flags=re.IGNORECASE)
    return cleaned


def audit_voice_lock_conflicts(
    raw_text: str,
    voice_style: str,
    check_audio_cues: bool = True,
    expected_layout_lock: str = "",
    use_voice_ref_tag: bool | None = None,
    expected_voice_ref_name: str = "",
) -> str | None:
    """Detect foreign/duplicate/edited locks, @Voice misuse, wrong speaker IDs, or dialect/gender/speech conflicts."""
    voice_key, voice_cfg = get_voice_profile(voice_style)
    expected_lock = str(voice_cfg["voice_lock_en"])
    expected_speaker = str(voice_cfg["speaker_id"]).upper()
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    dialect = str(voice_cfg.get("dialect", "northern_vietnamese"))
    gender = str(voice_cfg.get("gender", "female"))

    if len(_CONTINUITY_LOCK_HEADER_RE.findall(raw_text or "")) > 1:
        return "chứa nhiều hơn một khối CONTINUITY LOCK (chồng chéo dữ liệu cũ và mới)"

    if check_audio_cues:
        voice_headers = _VOICE_LOCK_HEADER_RE.findall(raw_text or "")
        nospeech_headers = _NO_SPEECH_LOCK_HEADER_RE.findall(raw_text or "")
        if len(voice_headers) + len(nospeech_headers) > 1:
            return "chứa nhiều hơn một khối khóa giọng/âm thanh (trùng hoặc chồng chéo lock cũ và mới)"
        if has_speech and nospeech_headers:
            return "chứa khối AUDIO LOCK (STRICT NO-SPEECH) mâu thuẫn với hồ sơ giọng có lời"
        if not has_speech and voice_headers:
            return "chứa khối VOICE CONSISTENCY LOCK mâu thuẫn với chế độ không lời (no_speech)"
        for other_key, other_cfg in VOICE_STYLES.items():
            if other_key != voice_key and str(other_cfg["voice_lock_en"]) in (raw_text or ""):
                return f"chứa khối khóa giọng của hồ sơ khác ('{other_key}')"
        for spk in _SPEAKER_ID_RE.findall(raw_text or ""):
            if spk.upper() != expected_speaker:
                return f"chứa mã người nói '{spk}' không khớp hồ sơ hiện hành '{expected_speaker}'"
        if voice_headers and expected_lock not in (raw_text or ""):
            return "khối VOICE CONSISTENCY LOCK đã bị chỉnh sửa khác chuẩn hệ thống"
        if nospeech_headers and expected_lock not in (raw_text or ""):
            return "khối AUDIO LOCK (STRICT NO-SPEECH) đã bị chỉnh sửa khác chuẩn hệ thống"
        mentions = _AT_VOICE_MENTION_RE.findall(raw_text or "")
        if mentions:
            if not has_speech:
                return "chèn thẻ @Voice vào chế độ không lời thoại (no_speech)"
            if use_voice_ref_tag is False:
                return "chèn thẻ @Voice khi workflow hoặc model hiện hành không dùng Voice Reference"
            if expected_voice_ref_name:
                for m_name in mentions:
                    if m_name != expected_voice_ref_name:
                        return f"dùng thẻ giọng '@{m_name}' không khớp '@{expected_voice_ref_name}'"

    audited = _strip_known_locks_for_audit(
        raw_text,
        [expected_lock, expected_layout_lock, str(voice_cfg.get("flow_prompt", ""))],
    )
    if _DISALLOWED_VISUAL_CUES.search(audited):
        return "lộ mặt hoặc hiệu ứng không cho phép"
    if not check_audio_cues:
        return None
    if dialect == "northern_vietnamese" and _SOUTHERN_CENTRAL_CUES.search(audited):
        return "mâu thuẫn phương ngữ (đưa giọng miền Nam/Trung vào cấu hình miền Bắc)"
    if dialect == "southern_vietnamese" and _NORTHERN_CUES.search(audited):
        return "mâu thuẫn phương ngữ (đưa giọng miền Bắc vào hồ sơ Nam cũ)"
    if gender == "female" and _MALE_VOICE_CUES.search(audited):
        return "mâu thuẫn giới tính (đưa giọng nam vào cấu hình nữ)"
    if gender == "male" and _FEMALE_VOICE_CUES.search(audited):
        return "mâu thuẫn giới tính (đưa giọng nữ vào cấu hình nam)"
    if has_speech and _NO_SPEECH_CUES.search(audited):
        return "mâu thuẫn tắt lời thoại trong cấu hình có lời"
    if not has_speech:
        if _extract_dialogue_line(raw_text) or re.search(
            r"\b(dialogue|voiceover|narrator|lời\s+thoại)\b", audited, re.IGNORECASE
        ):
            return "chèn lời thoại vào cấu hình không lời (no_speech)"
    return None


def validate_flow_prompt_against_voice(
    prompt_flow: str,
    voice_style: str | None,
    scene_label: str = "",
    expected_layout_lock: str = "",
    product_name: str = "",
    require_continuity_lock: str = "",
    use_voice_ref_tag: bool | None = None,
    expected_voice_ref_name: str = "",
) -> dict[str, Any]:
    """Single source of truth validating one scene's prompt_flow against active voice, continuity, layout, and product."""
    prefix = f"{scene_label}: " if scene_label else ""
    voice_key, voice_cfg = get_voice_profile(voice_style)
    expected_lock = str(voice_cfg["voice_lock_en"])
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    text = (prompt_flow or "").strip()
    errors: list[str] = []

    if not text:
        errors.append(f"{prefix}Prompt Google Flow đang rỗng.")
    else:
        conflict = audit_voice_lock_conflicts(
            text,
            voice_key,
            check_audio_cues=True,
            expected_layout_lock=expected_layout_lock,
            use_voice_ref_tag=use_voice_ref_tag,
            expected_voice_ref_name=expected_voice_ref_name,
        )
        if conflict:
            errors.append(f"{prefix}Prompt mâu thuẫn hồ sơ giọng '{voice_cfg['label']}': {conflict}.")
        if expected_lock not in text:
            errors.append(
                f"{prefix}Thiếu khối khóa giọng chuẩn ({voice_cfg['speaker_id']}) cho hồ sơ '{voice_cfg['label']}'. "
                f"Hãy bấm 'Tạo Kịch Bản' lại (offline 0đ) hoặc giữ nguyên khối khóa giọng chuẩn."
            )
        if require_continuity_lock and require_continuity_lock not in text:
            errors.append(
                f"{prefix}Thiếu hoặc lệch khối CONTINUITY LOCK đồng nhất sản phẩm/trạng thái cảnh hiện hành. "
                f"Hãy bấm 'Tạo Kịch Bản' lại (offline 0đ)."
            )
        line = _extract_dialogue_line(text)
        if has_speech and not line:
            errors.append(f"{prefix}Hồ sơ giọng có lời nhưng prompt đang thiếu câu thoại Dialogue hợp lệ.")
        if not has_speech and line:
            errors.append(f"{prefix}Đang chọn chế độ không lời (no_speech) nhưng prompt vẫn còn câu thoại.")
        if expected_layout_lock and expected_layout_lock not in text:
            errors.append(f"{prefix}Thiếu khối khóa vị trí bối cảnh (FIXED LAYOUT LOCK) hiện hành.")
        if (product_name or "").strip() and product_name.strip().lower() not in text.lower():
            errors.append(f"{prefix}Thiếu tên sản phẩm '{product_name.strip()}' trong prompt.")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "dialogue_line": _extract_dialogue_line(text),
        "voice_style": voice_key,
        "speaker_id": voice_cfg["speaker_id"],
    }


def validate_project_flow_prompts(
    proj: dict[str, Any],
    scene_id: str | None = None,
) -> dict[str, Any]:
    """Validate project voice + continuity consistency before copying a scene prompt, copying all prompts, or exporting Flow pack."""
    active_key, voice_cfg = get_voice_profile(proj.get("voice_style"))
    has_speech = bool(voice_cfg.get("has_speech", active_key != "no_speech"))
    pov_cfg = POV_SETTINGS.get(proj.get("pov_setting", "auto"), POV_SETTINGS["auto"])
    layout_lock_en = str(pov_cfg.get("layout_lock_en", ""))
    effective_category = _detect_effective_category(
        str(proj.get("category") or "general"),
        str(proj.get("name") or ""),
        str(proj.get("props_text") or ""),
    )
    cont_profile = normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=str(proj.get("pov_setting") or "auto"),
        voice_style=active_key,
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    use_vref_tag = bool(cont_profile.get("voice_ref_effective"))
    expected_vref_name = str(cont_profile.get("voice_ref_name") or "")

    script = proj.get("script") or {}
    scenes = sorted(proj.get("scenes") or [], key=lambda s: int(s.get("scene_index") or 0))
    errors: list[str] = []
    warnings: list[str] = []

    if not scenes:
        return {
            "ok": False,
            "voice_style": active_key,
            "speaker_id": voice_cfg["speaker_id"],
            "errors": ["Dự án chưa có kịch bản hoặc cảnh nào. Hãy bấm 'Tạo Kịch Bản' trước khi copy/export."],
            "warnings": [],
            "prompt_flow": "",
            "copy_all_text": "",
            "scenes": [],
            "continuity_profile": cont_profile,
        }

    plan_voice = str(script.get("voice_style") or "").strip()
    if script.get("voice_plan_stale") or (plan_voice and plan_voice != active_key):
        errors.append(
            f"Kịch bản & prompt hiện đang lệch hồ sơ giọng đã chọn ('{voice_cfg['label']}' / {voice_cfg['speaker_id']}). "
            f"Hãy bấm 'Tạo Kịch Bản' (offline 0đ) hoặc cập nhật đầy đủ prompt các cảnh trước khi copy/export."
        )
    if script.get("continuity_plan_stale"):
        stale_note = str(script.get("continuity_stale_reason") or "Thông số đồng nhất sản phẩm/workflow vừa thay đổi.")
        errors.append(
            f"{stale_note} Hãy bấm 'Tạo Kịch Bản' (offline 0đ) để đồng bộ lại CONTINUITY LOCK trước khi copy/export."
        )

    target_scenes = scenes
    target_prompt = ""
    if scene_id is not None:
        matched = [s for s in scenes if str(s.get("id")) == str(scene_id)]
        if not matched:
            errors.append("Không tìm thấy cảnh cần kiểm tra.")
            target_scenes = []
        else:
            target_scenes = matched

    validated_scenes: list[dict[str, Any]] = []
    scene_dialogues: list[str] = []
    for sc in target_scenes:
        sc_idx = int(sc.get("scene_index") or 1)
        expected_cont_lock = build_continuity_lock_block(
            profile=cont_profile,
            scene_index=sc_idx,
            category=effective_category,
            pov_setting=str(proj.get("pov_setting") or "auto"),
            voice_style=active_key,
            flow_model=str(proj.get("flow_model") or "omni_flash"),
            product_name=str(proj.get("name") or ""),
        )
        # Require continuity lock when project/script has continuity profile or lock already present
        req_cont = expected_cont_lock if ("continuity_profile" in script or "CONTINUITY LOCK" in str(sc.get("prompt_flow") or "")) else ""
        chk = validate_flow_prompt_against_voice(
            prompt_flow=str(sc.get("prompt_flow") or ""),
            voice_style=active_key,
            scene_label=f"Cảnh {sc_idx}",
            expected_layout_lock=layout_lock_en,
            product_name=str(proj.get("name") or ""),
            require_continuity_lock=req_cont,
            use_voice_ref_tag=use_vref_tag,
            expected_voice_ref_name=expected_vref_name,
        )
        if not chk["ok"]:
            errors.extend(chk["errors"])
        if chk["dialogue_line"]:
            scene_dialogues.append(chk["dialogue_line"])
        validated_scenes.append(
            {
                "id": sc.get("id", ""),
                "scene_index": sc.get("scene_index"),
                "role": sc.get("role", ""),
                "prompt_flow": str(sc.get("prompt_flow") or ""),
                "speaker_id": chk["speaker_id"],
            }
        )
    if scene_id is not None and validated_scenes:
        target_prompt = validated_scenes[0]["prompt_flow"]

    if not errors:
        vo_vi = str(script.get("voiceover_vi") or "").strip()
        if not has_speech and vo_vi:
            errors.append("Chế độ không lời (no_speech) nhưng lời thoại tổng hợp vẫn còn nội dung cũ; hãy tạo lại kịch bản offline (0đ).")
        elif has_speech and scene_id is None and vo_vi:
            vo_conflict = audit_voice_lock_conflicts(
                vo_vi,
                active_key,
                check_audio_cues=True,
                expected_layout_lock=layout_lock_en,
                use_voice_ref_tag=use_vref_tag,
                expected_voice_ref_name=expected_vref_name,
            )
            if vo_conflict:
                errors.append(f"Lời thoại tổng hợp mâu thuẫn hồ sơ giọng hiện hành: {vo_conflict}.")

    if script.get("clip_voice_mismatch_warning"):
        warnings.append(str(script["clip_voice_mismatch_warning"]))
    if script.get("clip_continuity_mismatch_warning"):
        warnings.append(str(script["clip_continuity_mismatch_warning"]))
    for w in script.get("speech_warnings") or []:
        if w:
            warnings.append(str(w))

    copy_all_text = (
        "\n\n".join(f"=== {sc['role']} ===\n{sc['prompt_flow']}" for sc in scenes)
        if not errors and scene_id is None
        else ""
    )

    return {
        "ok": len(errors) == 0,
        "voice_style": active_key,
        "speaker_id": voice_cfg["speaker_id"],
        "errors": errors,
        "warnings": warnings,
        "prompt_flow": target_prompt if (scene_id is not None and not errors) else "",
        "copy_all_text": copy_all_text,
        "scenes": validated_scenes if not errors else [],
        "continuity_profile": cont_profile,
    }


def _extract_dialogue_line(prompt_flow: str) -> str:
    m = re.search(r'Dialogue\b[^"\n]*:\s*"([^"]+)"', prompt_flow or "", flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()
    m2 = re.search(r'Dialogue\b[^“\n]*:\s*“([^”]+)”', prompt_flow or "", flags=re.IGNORECASE)
    return m2.group(1).strip() if m2 else ""


def _build_plan_speech_metrics(
    scenes: list[dict[str, Any]],
    has_speech: bool,
    clip_duration_sec: int,
) -> tuple[list[dict[str, Any]], list[str]]:
    estimates: list[dict[str, Any]] = []
    warnings: list[str] = []
    for sc in scenes:
        dur = float(sc.get("duration_sec") or clip_duration_sec or 8)
        if not has_speech:
            estimates.append(estimate_speech_duration_vi("", dur, f"Cảnh {sc['scene_index']}"))
            continue
        line = _extract_dialogue_line(sc.get("prompt_flow", ""))
        est = estimate_speech_duration_vi(line, dur, f"Cảnh {sc['scene_index']}")
        estimates.append(est)
        if est["warning"]:
            warnings.append(est["warning"])
    return estimates, warnings


def validate_and_enforce_plan_locks(
    candidate_parsed: dict[str, Any] | None,
    base_plan: dict[str, Any],
    voice_style: str,
    pov_setting: str,
    product_name: str,
    clip_duration_sec: int,
) -> tuple[dict[str, Any], list[str], bool]:
    """Audit LLM-refined plan against deterministic voice, continuity, dialect, layout, and product locks; fallback safely on conflicts."""
    import copy

    final_plan = copy.deepcopy(base_plan)
    notes: list[str] = []
    if not isinstance(candidate_parsed, dict):
        return final_plan, ["Đầu ra Gemini không phải JSON hợp lệ — đã dùng kịch bản khóa chuẩn offline."], True

    voice_key, voice_cfg = get_voice_profile(voice_style)
    voice_lock_en = str(voice_cfg["voice_lock_en"])
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    cont_profile = final_plan.get("continuity_profile") or {}
    use_vref_tag = bool(cont_profile.get("voice_ref_effective"))
    expected_vref_name = str(cont_profile.get("voice_ref_name") or "")

    setting_cfg = POV_SETTINGS.get(pov_setting, POV_SETTINGS["auto"])
    layout_lock_en = str(setting_cfg.get("layout_lock_en", POV_SETTINGS["auto"]["layout_lock_en"]))

    def _has_contradiction(raw_text: str, check_audio_cues: bool = True) -> str | None:
        return audit_voice_lock_conflicts(
            raw_text,
            voice_key,
            check_audio_cues=check_audio_cues,
            expected_layout_lock=layout_lock_en,
            use_voice_ref_tag=use_vref_tag,
            expected_voice_ref_name=expected_vref_name,
        )

    # Validate top-level voiceover fields
    if not has_speech:
        top_vo_vi = str(candidate_parsed.get("voiceover_vi") or "").strip()
        top_vo_en = str(candidate_parsed.get("voiceover_en") or "").strip()
        if top_vo_vi or top_vo_en:
            notes.append("Gemini trả lời thoại khi đang chọn không lời — đã xóa lời thoại thừa và khóa im lặng.")
        final_plan["voiceover_vi"] = ""
        final_plan["voiceover_en"] = ""
    else:
        cand_vo_vi = str(candidate_parsed.get("voiceover_vi") or "").strip()
        if cand_vo_vi:
            vo_err = _has_contradiction(cand_vo_vi, check_audio_cues=True)
            if vo_err:
                return (
                    copy.deepcopy(base_plan),
                    [f"Fallback offline toàn bộ vì voiceover_vi {vo_err}."],
                    True,
                )
            final_plan["voiceover_vi"] = cand_vo_vi
        cand_vo_en = str(candidate_parsed.get("voiceover_en") or "").strip()
        if cand_vo_en:
            final_plan["voiceover_en"] = cand_vo_en

    if candidate_parsed.get("caption"):
        final_plan["posting_pack"]["caption"] = str(candidate_parsed["caption"])
    if candidate_parsed.get("pinned_comment"):
        final_plan["posting_pack"]["pinned_comment"] = str(candidate_parsed["pinned_comment"])

    raw_scenes = candidate_parsed.get("scenes")
    if not isinstance(raw_scenes, list) or not raw_scenes:
        return (
            copy.deepcopy(base_plan),
            ["Fallback offline vì Gemini không trả về danh sách scenes hợp lệ."],
            True,
        )

    by_idx = {}
    for s in raw_scenes:
        if isinstance(s, dict) and "scene_index" in s:
            try:
                by_idx[int(s["scene_index"])] = s
            except (TypeError, ValueError):
                continue

    prod_clean = (product_name or "").strip().lower()
    fallback_count = 0
    for sc in final_plan["scenes"]:
        if sc["render_mode"] in ("reverse_scene1", "smoke_outro_0d"):
            continue
        upd = by_idx.get(sc["scene_index"])
        if not upd:
            fallback_count += 1
            notes.append(f"Cảnh {sc['scene_index']}: thiếu dữ liệu Gemini, giữ nguyên bản offline khóa chuẩn.")
            continue

        cand_flow = str(upd.get("prompt_flow") or "").strip()
        cand_img = str(upd.get("prompt_image") or "").strip()
        cand_vid = str(upd.get("prompt_video") or "").strip()

        scene_reason: str | None = None
        if not cand_flow:
            scene_reason = "thiếu prompt_flow"
        else:
            scene_reason = _has_contradiction(cand_flow, check_audio_cues=True)
            if not scene_reason and prod_clean and prod_clean not in cand_flow.lower():
                scene_reason = f"làm mất tên sản phẩm '{product_name}'"
            if not scene_reason and has_speech and not _extract_dialogue_line(cand_flow):
                # Re-attach offline speech line only if prompt didn't actively say no-speech, else treat as incomplete speech
                offline_line = _extract_dialogue_line(sc["prompt_flow"])
                if offline_line:
                    cand_flow = f'{cand_flow.rstrip()} Dialogue ({voice_cfg["flow_prompt"]}): "{offline_line}"'
                    notes.append(f"Cảnh {sc['scene_index']}: Gemini thiếu lời thoại thoại cảnh, đã khôi phục thoại khóa chuẩn.")
            if not scene_reason and cand_img:
                img_err = _has_contradiction(cand_img, check_audio_cues=False)
                if img_err:
                    scene_reason = f"prompt_image {img_err}"
                elif prod_clean and prod_clean not in cand_img.lower():
                    cand_img = f"{cand_img.rstrip()} Subject: {product_name}."

        if scene_reason:
            fallback_count += 1
            notes.append(f"Cảnh {sc['scene_index']}: {scene_reason} — fallback về bản offline an toàn.")
            continue

        # Deterministically enforce Layout Lock, Continuity Lock, Consistency Lock, and Voice Lock if Gemini omitted verbatim text
        reinjected: list[str] = []
        if layout_lock_en not in cand_flow:
            cand_flow = f"{layout_lock_en} {cand_flow}".strip()
            reinjected.append("layout_lock_en")
        scene_cont_lock = str(sc.get("continuity_lock_en") or "").strip()
        if scene_cont_lock and scene_cont_lock not in cand_flow:
            cand_flow = f"{cand_flow.rstrip()} {scene_cont_lock}"
            reinjected.append("continuity_lock")
        if "CONSISTENCY LOCK:" not in cand_flow:
            cand_flow = (
                f"{cand_flow.rstrip()} CONSISTENCY LOCK: Keep identical camera height/angle, "
                f"identical background prop positions, and identical product shade across scenes."
            )
            reinjected.append("consistency_lock")
        if voice_lock_en not in cand_flow:
            cand_flow = f"{cand_flow.rstrip()} {voice_lock_en}"
            reinjected.append("voice_lock_en")
        if reinjected:
            notes.append(f"Cảnh {sc['scene_index']}: tự động áp lại {', '.join(reinjected)} sau Gemini.")

        sc["prompt_flow"] = cand_flow
        if cand_img:
            if layout_lock_en not in cand_img:
                cand_img = f"{cand_img.rstrip()} {layout_lock_en}"
            sc["prompt_image"] = cand_img
        if cand_vid:
            sc["prompt_video"] = cand_vid
        if upd.get("caption_vi") is not None:
            sc["caption_vi"] = str(upd["caption_vi"])

    all_fell_back = fallback_count == len([s for s in final_plan["scenes"] if s["render_mode"] not in ("reverse_scene1", "smoke_outro_0d")])
    est_list, warn_list = _build_plan_speech_metrics(final_plan["scenes"], has_speech=has_speech, clip_duration_sec=clip_duration_sec)
    final_plan["scene_speech_estimates"] = est_list
    final_plan["speech_warnings"] = warn_list
    return final_plan, notes, all_fell_back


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
    voice_style: str | None = None,
    scene_count: int = 3,
    clip_duration_sec: int = 8,
    aspect_ratio: str = "9:16",
    flow_model: str = "omni_flash",
    continuity_profile: dict[str, Any] | None = None,
    product_images: list[str] | None = None,
) -> dict[str, Any]:
    """Generate 2-5 scene Hands-Only POV script, Google Flow prompts with continuity & voice locks, and Posting Pack."""
    effective_category = _detect_effective_category(category, product_name, props_text)
    cat_cfg = CATEGORIES.get(effective_category, CATEGORIES["general"])
    setting_cfg = POV_SETTINGS.get(pov_setting, POV_SETTINGS["auto"])
    layout_lock_en = setting_cfg.get("layout_lock_en", POV_SETTINGS["auto"]["layout_lock_en"])
    voice_key, voice_cfg = get_voice_profile(voice_style)
    voice_lock_en = str(voice_cfg["voice_lock_en"])
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    flow_model_key = flow_model if flow_model in FLOW_MODELS else "omni_flash"
    flow_cfg = FLOW_MODELS[flow_model_key]
    theme = THEME_VISUALS.get(theme_color, THEME_VISUALS["sky"])

    norm_cont = normalize_continuity_profile(
        continuity_profile,
        product_name=product_name,
        pov_setting=pov_setting,
        voice_style=voice_key,
        flow_model=flow_model_key,
        product_images=product_images,
    )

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
    base_templates = cat_cfg["voice_lines_short"] if clip_dur <= 5 and cat_cfg.get("voice_lines_short") else cat_cfg["voice_lines"]
    line1 = base_templates[0].format(**fmt_vars)
    line2 = base_templates[1].format(**fmt_vars)
    line3 = base_templates[2].format(**fmt_vars)
    if clip_dur <= 5:
        line4 = f"Soi cận thêm chi tiết chuẩn hãng {brand} nhé."
        line5 = f"Mức giá khoảng {price_spoken} ở giỏ hàng góc trái ạ."
    else:
        line4 = f"Mình xoay cận thêm một góc nữa để mọi người nhìn rõ hoàn thiện chuẩn {brand} nhé."
        line5 = f"Link sản phẩm mình gắn sẵn ở giỏ hàng góc trái với mức giá khoảng {price_spoken} ạ."
    all_lines = [line1, line2, line3, line4, line5] if has_speech else ["", "", "", "", ""]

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

    primary_anchor_name = norm_cont.get("primary_anchor_filename") or "Reference Image #1"
    detail_assets = [a for a in (norm_cont.get("reference_assets") or [])[1:] if isinstance(a, dict)]
    detail_hint = ", ".join(f"#{a['index']} {a['filename']} ({a['role']})" for a in detail_assets[:2])
    eff_wf = norm_cont["effective_workflow_mode"]

    def _ref_note(scene_idx_1based: int) -> str:
        if eff_wf == "frames_to_video":
            if scene_idx_1based == 1:
                return f"FLOW WORKFLOW (Frames to Video): Start Scene 1 from Anchor Image #1 ({primary_anchor_name}). Do NOT combine with Voice Reference."
            return f"FLOW WORKFLOW (Frames to Video): Capture last frame of Scene {scene_idx_1based - 1} as Start Frame alongside visual memory of {primary_anchor_name} (keep layout/lighting identical, NO @Voice)."
        voice_clause = (
            f" + select Voice Reference @{norm_cont['voice_ref_name']} (Voices)"
            if norm_cont["voice_ref_effective"]
            else " (Prompt-Only voice lock — Voice Reference OFF)"
        )
        if scene_idx_1based == 1:
            return f"FLOW WORKFLOW (Ingredients): ALWAYS attach Primary Anchor Image #1 ({primary_anchor_name}){voice_clause} for Scene 1 packaging inspection."
        extra_d = f" + optional detail [{detail_hint}]" if (scene_idx_1based == 2 and detail_hint) else ""
        return f"FLOW WORKFLOW (Ingredients): ALWAYS keep Primary Anchor Image #1 ({primary_anchor_name}) attached{extra_d}{voice_clause} so product shape/label matches Scene 1."

    cont_locks = [
        build_continuity_lock_block(
            profile=norm_cont,
            scene_index=i + 1,
            category=effective_category,
            pov_setting=pov_setting,
            voice_style=voice_key,
            flow_model=flow_model_key,
            product_name=product_name,
        )
        for i in range(n_scenes)
    ]

    flow_prompts = [
        _build_flow_pov_prompt(
            product_name=product_name,
            props=props,
            setting_prompt=setting_cfg["prompt_en"],
            layout_lock_en=layout_lock_en,
            action_en=all_actions[i],
            sfx_cue=cat_cfg["sfx_cue"],
            voice_prompt=str(voice_cfg["flow_prompt"]),
            spoken_line_vi=all_lines[i],
            voice_style=voice_key,
            use_ref_note=_ref_note(i + 1),
            scene_index=i + 1,
            aspect_ratio=aspect_ratio,
            clip_duration_sec=clip_dur,
            flow_model_label=flow_cfg["prompt_note"],
            voice_lock_en=voice_lock_en,
            continuity_lock_en=cont_locks[i],
        )
        for i in range(n_scenes)
    ]

    roles = [
        f"Cảnh 1 ({clip_dur}s POV): Cầm sản phẩm đóng kín xoay ngang dọc khoe vỏ",
        f"Cảnh 2 ({clip_dur}s POV): Mở nắp / Cắt thử / Quệt test 1 lần trực tiếp trên tay",
        f"Cảnh 3 ({clip_dur}s POV): Soi cận kết quả nối tiếp (không lặp thao tác) & Xem giỏ hàng",
        f"Cảnh 4 ({clip_dur}s POV): Soi thêm góc cạnh / Phân loại khác trên tay",
        f"Cảnh 5 ({clip_dur}s POV): Giơ trọn bộ dẫn link giỏ hàng góc trái",
    ]

    scene1_cap = _smart_trim_vi(deal, 64) if (deal_text or "").strip() else _smart_trim_vi(f"{product_name} • Soi cận thực tế trên tay", 64)
    scene2_cap = _smart_trim_vi(props, 62)
    captions = [
        scene1_cap,
        scene2_cap,
        f"{brand} • Giá khoảng {price_short} giỏ hàng góc trái",
        f"Cận chất thực tế • Chuẩn {brand}",
        f"Giỏ hàng góc trái • Khoảng {price_short}",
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
                "continuity_lock_en": cont_locks[idx],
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

    if has_speech:
        voiceover_vi = " ".join(all_lines[:n_scenes])
        voiceover_en = f"Hands-on review of {product_name}. {brand}. Check the yellow cart below."
    else:
        voiceover_vi = ""
        voiceover_en = ""

    seo_phrase = f"{product_name} chính hãng giá khoảng {price_short}"
    clean_tag = re.sub(r"[^a-zA-Z0-9]", "", brand.lower()) or "dealhoi"
    hashtags = list(dict.fromkeys([*cat_cfg["hashtags"], f"#{clean_tag}"]))
    caption = (
        f"{seo_phrase} ✨ {deal}\n"
        f"Bấm giỏ hàng màu vàng góc trái để xem chi tiết sản phẩm hôm nay mọi người nhé!\n"
        f"{' '.join(hashtags)}"
    )
    pinned_comment = f"Link {product_name} chính hãng mình ghim ngay ở giỏ hàng góc trái, giá khoảng {price_short} ạ."

    speech_estimates, speech_warnings = _build_plan_speech_metrics(scenes, has_speech=has_speech, clip_duration_sec=clip_dur)
    voice_profile = {
        "key": voice_key,
        "label": voice_cfg["label"],
        "speaker_id": voice_cfg["speaker_id"],
        "gender": voice_cfg["gender"],
        "dialect": voice_cfg["dialect"],
        "dialect_vi": voice_cfg["dialect_vi"],
        "has_speech": has_speech,
        "pronouns_vi": voice_cfg["pronouns_vi"],
        "pace_vi": voice_cfg["pace_vi"],
        "timbre_vi": voice_cfg["timbre_vi"],
        "voice_lock_en": voice_lock_en,
        "voice_lock_vi": voice_cfg["voice_lock_vi"],
        "edge_voice": voice_cfg["edge_voice"],
        "edge_voice_note": voice_cfg["edge_voice_note"],
        "is_legacy": bool(voice_cfg.get("is_legacy", False)),
    }

    prog_list = SCENE_PROGRESSIONS.get(effective_category, SCENE_PROGRESSIONS["general"])[:n_scenes]
    wf_info = FLOW_WORKFLOW_MODES.get(norm_cont["effective_workflow_mode"], FLOW_WORKFLOW_MODES["prompt_only_ingredients"])

    return {
        "hook_text": deal,
        "voiceover_vi": voiceover_vi,
        "voiceover_en": voiceover_en,
        "brand_outro": brand,
        "voice_style": voice_key,
        "voice_profile": voice_profile,
        "continuity_profile": norm_cont,
        "scene_progressions": prog_list,
        "flow_workflow_guidance_vi": wf_info["guide_vi"],
        "clip_review_checklist": CLIP_REVIEW_CHECKLIST,
        "voice_disclaimer_vi": (
            "Lưu ý: Khóa giọng và khóa đồng nhất trong prompt giúp tăng tỷ lệ khớp trên Google Flow nhưng không đảm bảo 100%; "
            "hãy kiểm tra checklist từng clip ở Bước 3 trước khi ghép."
        ),
        "speech_warnings": speech_warnings,
        "scene_speech_estimates": speech_estimates,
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
