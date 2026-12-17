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
        "sfx_cue": "Quiet natural indoor room tone and light realistic food handling sound.",
        "sfx_cues": [
            "Quiet natural indoor room tone and gentle intact snack package rustle only (no tearing or cutting sound).",
            "Soft crisp pack opening or clean food cut sound once above tabletop, quiet room tone.",
            "Quiet natural indoor room tone only (no tearing, no re-opening sound).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#reviewdoan", "#anvat", "#tiktokshop", "#homnayangi", "#povreview"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the completely sealed food item over the plain tabletop and tilting slowly left and right to show packaging clearly (keep sealed, do NOT tear or cut)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): In ONE clean motion, open or cut the food once to reveal the inside clearly while keeping the original pack visible beside it (do NOT repeat opening/cutting)",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Keep the EXACT SAME already-opened portion and original pack side by side, tilting gently once to show real texture clearly (do NOT re-open or re-cut, do NOT point at cart)",
        ],
        "voice_lines": [
            "Xem cận thực tế món {name} đây nhé.",
            "Mở ra cho mọi người xem rõ bên trong món ăn nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem cận món {name} nhé.",
            "Mở xem bên trong món này nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
        ],
    },
    "beauty": {
        "label": "Skincare / Sữa rửa mặt / Dưỡng da",
        "example_name": "Sữa Rửa Mặt AWSOOYOR Hyaluronic Acid 60g",
        "example_props": "bóc seal bạc, bóp kem tạo bọt mịn dày, thoa thử lên mu bàn tay ẩm mượt",
        "example_deal": "Làm sạch dịu nhẹ • Không khô căng",
        "sfx_cue": "Quiet natural indoor room tone and gentle realistic skincare handling sound.",
        "sfx_cues": [
            "Quiet natural indoor room tone and very subtle palm handling sound only (cap closed, no pop sound).",
            "Soft cap open click once and gentle cream dab sound on skin, quiet room tone.",
            "Quiet natural indoor room tone only (no cap click, no squeezing sound).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#skincare", "#reviewmypham", "#tiktokshop", "#suaruamat", "#lamdep"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the completely closed skincare bottle/tube over the plain tabletop and tilting slowly left and right so front packaging and label stay sharp (keep cap closed, do NOT open or dispense)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): Open cap once and dispense ONE neat small drop onto clean back of left hand while keeping the bottle/tube clearly visible in hand or on the tabletop (do NOT repeat squeezing, do NOT scrub)",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Keep the EXACT SAME product drop on back of left hand beside the same bottle, tilting gently once under daylight to show texture clearly (do NOT re-open or re-dispense, do NOT point at cart)",
        ],
        "voice_lines": [
            "Xem cận bao bì em {name} đây nhé.",
            "Mở nắp lấy một chút lên tay cho mọi người xem chất nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem cận bao bì {name} nhé.",
            "Thử một chút lên tay xem chất nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
        ],
    },
    "makeup": {
        "label": "Son môi / Trang điểm / Makeup",
        "example_name": "Son Kem Bùn Mịn Lì 3CE Hazy Lip Clay 4g",
        "example_props": "chất son kem bùn mịn lì như nhung, tán nhẹ lên màu chuẩn, không lộ rãnh",
        "example_deal": "Chất son kem bùn mịn lì • Màu lên rõ",
        "sfx_cue": "Quiet natural indoor room tone only.",
        "sfx_cues": [
            "Quiet natural indoor room tone and very subtle hand movement only (keep cap completely closed, NO cap click or opening sound).",
            "Soft lipstick cap open once and gentle single swatch glide on skin, quiet natural room tone.",
            "Quiet natural indoor room tone only (NO cap click, NO opening sound, NO blending or second swatch sound).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#sonmoi", "#reviewson", "#makeup", "#tiktokshop", "#swatchson"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the completely closed lipstick/makeup packaging over the plain tabletop, rotating it slowly left and right to showcase packaging, shape, and printed label clearly (keep cap completely sealed and closed, do NOT twist cap, do NOT open, do NOT swatch)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): In ONE continuous motion, open the cap once and swipe ONE clean swatch stroke onto the clean back of the left hand; keep the main product tube clearly visible in hand or placed visibly on the tabletop throughout (never vanish); do NOT blend with fingertips and do NOT repeat swatching",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Keep the EXACT SAME single unblended swatch already visible on the back of the left hand beside the SAME open product held steadily; tilt the hand gently once under daylight to show true shade and finish; do NOT swatch again, do NOT blend/rub, and do NOT point at cart",
        ],
        "voice_lines": [
            "Xem cận vỏ thỏi {name} này nhé.",
            "Mình mở nắp quệt một nét lên tay xem chất nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem cận vỏ {name} nhé.",
            "Quệt một nét lên tay xem chất nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
        ],
    },
    "home": {
        "label": "Đồ gia dụng / Nhà bếp / Tiện ích",
        "example_name": "Máy Xay Tỏi Ớt Cầm Tay Mini Không Dây",
        "example_props": "lưỡi dao inox sắc bén, bấm nút xoay vù vù, nhỏ gọn tiện lợi",
        "example_deal": "Gọn bếp hẳn luôn • Dễ dùng mỗi ngày",
        "sfx_cue": "Quiet natural indoor room tone and subtle realistic gadget handling.",
        "sfx_cues": [
            "Quiet natural indoor room tone and light tabletop handling only (device powered off).",
            "Single crisp button click once and smooth brief device hum, quiet room tone.",
            "Quiet natural indoor room tone only (device idle beside result, no repeat switching).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#giadungthongminh", "#dogiadung", "#tiktokshop", "#reviewgiadung", "#tienich"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the closed/assembled home gadget cleanly over the plain tabletop and tilting slowly to show build, size, and button clearly (do NOT power on or disassemble yet)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): Demonstrate ONE clean core button press/usage on the tabletop while keeping the full gadget body clearly in frame (do NOT repeat toggling on/off)",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Hold the same gadget steadily beside its visible finished result under even light, tilting slightly once to show finish clearly (do NOT restart from unused state, do NOT point at cart)",
        ],
        "voice_lines": [
            "Xem cận mẫu {name} cầm trên tay nhé.",
            "Mình bấm chạy thử một nhịp ngay trên bàn nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem cận mẫu {name} nhé.",
            "Thử thao tác nhanh trên bàn nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
        ],
    },
    "tech": {
        "label": "Công nghệ / Phụ kiện điện thoại / Gaming",
        "example_name": "Tai Nghe Bluetooth Chống Ồn Pin Trâu",
        "example_props": "hộp sạc nhám lì xịn xò, đèn LED báo pin, mở nắp kết nối tức thì",
        "example_deal": "Nhỏ gọn tiện mang • Chi tiết sắc nét",
        "sfx_cue": "Quiet natural indoor room tone and subtle realistic tech handling.",
        "sfx_cues": [
            "Quiet natural indoor room tone only (keep case closed, no snap sound).",
            "Single clean magnetic lid open or switch click once, quiet desk room tone.",
            "Quiet natural indoor room tone only (keep already-open device steady, no repeated lid snaps).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#reviewcongnghe", "#phukien", "#tiktokshop", "#setupgoclamviec", "#techreview"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the closed tech accessory/case over the plain desk and tilting slowly left and right to show matte finish, ports, and shape clearly (keep closed, do NOT open or plug in yet)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): Open the case or press the tactile button ONCE while keeping the entire body clearly visible in frame (do NOT repeat opening/closing)",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Hold the same open/active device steadily at close-up angle under identical lighting (do NOT re-open from closed, do NOT point at cart)",
        ],
        "voice_lines": [
            "Xem cận ngoại hình mẫu {name} đây nhé.",
            "Mình mở thử một thao tác cho mọi người xem nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Soi cận mẫu {name} nhé.",
            "Mở thử thao tác thực tế nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
        ],
    },
    "fashion": {
        "label": "Thời trang / Túi ví / Giày dép / Phụ kiện",
        "example_name": "Túi Đeo Chéo Da Mềm Phong Cách Hàn Quốc",
        "example_props": "chất da mềm mịn, đường chỉ may tỉ mỉ, khóa kéo trơn tru đựng vừa iPad",
        "example_deal": "Chất liệu mềm mịn • Dễ phối đồ",
        "sfx_cue": "Quiet natural indoor room tone and subtle realistic fabric or leather rustle.",
        "sfx_cues": [
            "Quiet natural indoor room tone and soft fabric handling only (zipper stays closed).",
            "Single smooth zipper pull or clasp open sound once, quiet indoor room tone.",
            "Quiet natural indoor room tone only (no repeated zipping/unzipping).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#thoitrang", "#phukienthoitrang", "#tiktokshop", "#ootd", "#unbox"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the closed/zipped fashion item over the plain tabletop and tilting slowly left and right to show true color, shape, and stitching (keep zipped/closed)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): Unzip or unfasten ONCE cleanly to show the interior/material texture while keeping the full silhouette clearly visible (do NOT zip/unzip repeatedly)",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Hold the same inspected item steadily at close-up angle showing stitching and hardware under daylight (do NOT re-unzip from closed, do NOT point at cart)",
        ],
        "voice_lines": [
            "Xem cận phom dáng mẫu {name} này nhé.",
            "Mình mở khóa xem chất liệu bên trong nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem phom dáng mẫu {name} nhé.",
            "Xem chất liệu bên trong nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
        ],
    },
    "general": {
        "label": "Đa năng / Sản phẩm tự do bất kỳ",
        "example_name": "Sản phẩm Hot Trend TikTok Shop",
        "example_props": "xoay ngang xoay dọc soi bao bì, mở nắp test trực tiếp trên tay",
        "example_deal": "Cầm tận tay soi chi tiết thực tế",
        "sfx_cue": "Quiet natural indoor room tone and light realistic product handling sound.",
        "sfx_cues": [
            "Quiet natural indoor room tone and subtle palm handling only (keep closed).",
            "Subtle single opening or tabletop handling sound once, quiet room tone.",
            "Quiet natural indoor room tone only (no repeated opening sound).",
            "Quiet natural indoor room tone only.",
            "Quiet natural indoor room tone only.",
        ],
        "hashtags": ["#tiktokshop", "#affiliatetiktok", "#reviewchanthat", "#dealhoi", "#pov"],
        "actions": [
            "Hands-only first-person POV (no human face visible, max 2 hands total of same person in simple sleeves): Holding the closed/intact product over the plain tabletop and rotating slowly left and right to show packaging and label clearly (keep closed, do NOT open or test yet)",
            "Hands-only single-action POV (no human face visible, max 2 hands total of same person in same simple sleeves): Perform ONE simple core open or hold-test action while keeping the entire product clearly visible on hand or tabletop (do NOT repeat)",
            "Hands-only continuity POV (no human face visible, strictly max 2 hands total of same person in same simple sleeves — NEVER add a third hand): Keep the same inspected product steadily in view under even daylight to show close-up detail (do NOT re-open from closed, do NOT point at cart)",
        ],
        "voice_lines": [
            "Xem cận thực tế {name} đây nhé.",
            "Mình mở ra xem chi tiết bên trong nhé.",
            "Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
        ],
        "voice_lines_short": [
            "Xem cận {name} nhé.",
            "Xem chi tiết bên trong nhé.",
            "Giá khoảng {price_spoken} ở giỏ góc trái.",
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
        "prompt_en": "a clean minimalist light-wood indoor tabletop with soft even daylight, plain uncluttered background, no extra props",
        "layout_lock_en": "FIXED LAYOUT LOCK (DO NOT MIRROR OR SWAP SIDES): Keep an empty clean softly blurred neutral wall strictly in the UPPER-LEFT background, an empty clean softly blurred neutral corner strictly in the UPPER-RIGHT background (no mirrors, bottles, mugs, or extra props), clean light-wood tabletop in CENTER-BOTTOM foreground, fixed camera angle, and soft window daylight strictly from the LEFT side.",
        "layout_lock_vi": "Bối cảnh tối giản (mặt bàn trơn • nền trống không thêm đạo cụ • ánh sáng từ bên trái)",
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
        "label": "Omni Flash (Google Flow — hỗ trợ Voices; mặc định)",
        "prompt_note": "Omni Flash",
        "cost_note_vi": "Omni Flash (720p, 9:16, 8s, x1): ước tính ~24 cr/cảnh (~72 cr/3 cảnh), x2 ~48 cr/2 kq (~144 cr/3 cảnh); hỗ trợ Voices nếu tài khoản có.",
    },
    "veo3_lite": {
        "label": "Veo 3.1 Lite (Google Flow — chi phí thấp hơn theo quan sát; chỉ Ingredients ảnh, chưa kiểm chứng giọng/hình)",
        "prompt_note": "Veo 3.1 Lite",
        "cost_note_vi": "Veo 3.1 Lite (720p, 9:16, 8s, x1): tham khảo 10 cr/cảnh (~30 cr/3 cảnh, thấp hơn Omni theo quan sát 17/12/2026, chưa kiểm chứng giọng/hình); chỉ Ingredients ảnh.",
    },
    "veo3_fast": {
        "label": "Veo 3.1 Fast (Google Flow — có tiếng, chỉ Ingredients ảnh)",
        "prompt_note": "Veo 3.1 Fast",
        "cost_note_vi": "Veo 3.1 Fast: có tiếng, chỉ Ingredients ảnh (chưa có mốc credit cố định).",
    },
}


def build_flow_cost_guidance_vi(
    flow_model: str = "omni_flash",
    scene_count: int = 3,
    clip_duration_sec: int = 8,
    aspect_ratio: str = "9:16",
) -> str:
    """Return concise Flow cost & settings guidance matching the exact selected configuration."""
    key = flow_model if flow_model in FLOW_MODELS else "omni_flash"
    n = max(1, int(scene_count or 3))
    dur = max(1, int(clip_duration_sec or 8))
    ar = str(aspect_ratio or "9:16").strip() or "9:16"
    tail = "Hạn mức ngày không cộng dồn, giá có thể thay đổi — đọc số credit trên Flow trước khi tạo."
    unverified_prefix = f"Dự án {dur} giây/cảnh. Kiểm tra thời lượng có sẵn và credit trên Flow trước khi tạo."
    unverified_tail = "Hạn mức ngày không cộng dồn, giá có thể thay đổi."
    is_observed_8s = dur == 8 and ar == "9:16"

    if key == "omni_flash":
        if is_observed_8s:
            return (
                f"Gợi ý Flow ({n}×8s, 9:16): đặt 720p, 8s, x1. "
                f"Omni Flash ước tính ~24 cr/cảnh (~{24 * n} cr/{n} cảnh), "
                f"x2 ~48 cr/2 kq (~{48 * n} cr/{n} cảnh); "
                f"hỗ trợ Voices nếu tài khoản có. {tail}"
            )
        return (
            f"{unverified_prefix} Omni Flash ({n} cảnh, {ar}, gợi ý 720p, x1): "
            f"hỗ trợ Voices nếu tài khoản có. {unverified_tail}"
        )
    if key == "veo3_lite":
        if is_observed_8s:
            return (
                f"Gợi ý Flow ({n}×8s, 9:16): đặt 720p, 8s, x1. "
                f"Veo 3.1 Lite tham khảo 10 cr/cảnh (~{10 * n} cr/{n} cảnh, "
                f"thấp hơn Omni theo quan sát 17/12/2026, chưa kiểm chứng giọng/hình); "
                f"chỉ Ingredients ảnh. {tail}"
            )
        return (
            f"{unverified_prefix} Veo 3.1 Lite ({n} cảnh, {ar}, gợi ý 720p, x1): "
            f"chỉ Ingredients ảnh, chưa kiểm chứng giọng/hình. {unverified_tail}"
        )
    if is_observed_8s:
        return (
            f"Gợi ý Flow ({n}×8s, 9:16): đặt 720p, 8s, x1. "
            f"Veo 3.1 Fast có tiếng, chỉ Ingredients ảnh (chưa có mốc credit cố định). {tail}"
        )
    return (
        f"{unverified_prefix} Veo 3.1 Fast ({n} cảnh, {ar}, gợi ý 720p, x1): "
        f"có tiếng, chỉ Ingredients ảnh. {unverified_tail}"
    )


FLOW_COST_GUIDANCE_VI = build_flow_cost_guidance_vi("omni_flash", 3, 8, "9:16")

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
            "Gắn Ảnh gốc #1 (cùng biến thể) ở cả 3 cảnh trên Google Flow; ảnh phụ chỉ gắn đúng cảnh có cùng sản phẩm/vai trò. "
            "Ở Cảnh 2–3 có thể gắn thêm ảnh khung cuối cảnh trước (nút Tách ảnh cuối) làm nguyên liệu hình ảnh tham khảo trong Ingredients (không gọi đây là Start Frame). "
            "Chỉ chọn Voice Reference (@Voice) khi tài khoản/mode hỗ trợ Voices và bạn tự chọn mẫu giọng; không đảm bảo đồng nhất 100%."
        ),
    },
    "prompt_only_ingredients": {
        "label": "Ingredients (Ảnh gốc #1) + Prompt Lock — Dự phòng",
        "supports_models": ["omni_flash", "veo3_lite", "veo3_fast"],
        "uses_voice_ref": False,
        "guide_vi": (
            "Gắn Ảnh gốc #1 vào Ingredients ở TẤT CẢ các cảnh (KHÔNG dùng @Voice); ở Cảnh 2–3 có thể gắn thêm khung cuối cảnh trước "
            "làm nguyên liệu hình ảnh bổ sung (không phải Start Frame). Không đảm bảo đồng nhất 100%."
        ),
    },
    "frames_to_video": {
        "label": "Frames to Video (Chụp frame cuối cảnh trước nối tiếp)",
        "supports_models": ["omni_flash", "veo3_lite", "veo3_fast"],
        "uses_voice_ref": False,
        "guide_vi": (
            "Chế độ Frames to Video độc lập (KHÔNG dùng @Voice): Cảnh 1 dùng Ảnh gốc #1 làm Start Frame; các cảnh 2..N dùng ảnh tách khung cuối cảnh trước làm Start Frame. Không đảm bảo đồng nhất 100%."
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
            "start": "Product cap/case completely closed and intact in 1-2 hands",
            "action": "Tilt and rotate closed packaging slowly under steady daylight",
            "end": "Product still completely sealed and closed in hand/tabletop",
            "forbidden": "Do not twist cap, do not open, do not swatch, max 2 hands",
        },
        {
            "start": "Open closed packaging ONCE",
            "action": "Open cap once and apply ONE clean swatch stroke onto clean back of left hand while keeping product tube clearly visible",
            "end": "One crisp single swatch on left hand beside the same open product clearly visible on hand or tabletop",
            "forbidden": "Do not vanish product body, do not blend with fingertip, do not apply on face, do not re-swatch, max 2 hands",
        },
        {
            "start": "Resume with the EXACT SAME single untouched swatch on back of left hand beside the same open product",
            "action": "Gently tilt the hand and product once under daylight to show true shade and finish",
            "end": "Same intact swatch and product clearly visible side by side",
            "forbidden": "Never add a third hand, do not blend/rub swatch, do not re-swatch, do not point at cart",
        },
        {
            "start": "Keep the tested hand and same open product steadily in frame",
            "action": "Hold steadily beside close-up label angle under even lighting",
            "end": "Product and tested shade clear side by side",
            "forbidden": "Do not swap shade or background, max 2 hands, do not point",
        },
        {
            "start": "Hold the same product steadily beside the tested swatch on hand",
            "action": "Gentle steady hero hold over plain tabletop",
            "end": "Product packaging and tested swatch crisp side by side",
            "forbidden": "Do not add a third hand, do not point at cart, do not change sleeves",
        },
    ],
    "beauty": [
        {
            "start": "Bottle/tube/jar clean and closed",
            "action": "Turn closed container slowly to inspect front label",
            "end": "Container still closed cleanly in hand",
            "forbidden": "Do not open or squeeze out product yet, max 2 hands",
        },
        {
            "start": "Open cap or press pump ONCE",
            "action": "Dispense ONE small neat dab onto back of left hand while keeping bottle clearly visible",
            "end": "Single dab resting cleanly on skin beside the same bottle",
            "forbidden": "Do not vanish bottle, do not squeeze repeatedly, max 2 hands",
        },
        {
            "start": "Resume with the EXACT SAME dab on back of left hand beside the same bottle",
            "action": "Tilt hand gently once under daylight to show texture clearly",
            "end": "Same bottle and product texture on skin visible side by side",
            "forbidden": "Never add a third hand, do not re-dispense, do not scrub/repeat, do not point",
        },
        {
            "start": "Keep tested hand and same container visible in frame",
            "action": "Tilt bottle side slightly to keep label readable",
            "end": "Bottle and skin texture clear under steady light",
            "forbidden": "Do not change cap color, bottle shape, or background, max 2 hands",
        },
        {
            "start": "Hold same skincare item cleanly at steady POV angle",
            "action": "Frame steadily with max 2 hands for hero close-up",
            "end": "Crisp bottle label next to tested hand",
            "forbidden": "Do not alter texture or invent claims not on label, do not point",
        },
    ],
    "food": [
        {
            "start": "Package/bag/box completely sealed and intact",
            "action": "Tilt sealed pack slowly to show packaging clearly",
            "end": "Pack still completely sealed on hand/tabletop",
            "forbidden": "Do not tear, cut, or spill in Scene 1, max 2 hands",
        },
        {
            "start": "Open or cut ONCE cleanly",
            "action": "Open pack or cut once to reveal one clean inside portion beside original pack",
            "end": "Pack opened ONCE with real interior clearly visible beside packaging",
            "forbidden": "Do not re-tear/re-cut, keep strictly hands-only max 2 hands",
        },
        {
            "start": "Resume with the EXACT SAME opened pack and portion side by side",
            "action": "Tilt portion gently once under daylight to show texture closely",
            "end": "Open pack + close-up texture clear side by side",
            "forbidden": "Never add a third hand, do not re-open/re-cut, do not point",
        },
        {
            "start": "Keep opened pack and real interior portion steadily in frame",
            "action": "Slow steady tilt to highlight authentic filling",
            "end": "Clear real texture next to original pouch/box",
            "forbidden": "Do not swap color or add extra props, max 2 hands",
        },
        {
            "start": "Same opened pack cleanly upright beside sample bite",
            "action": "Steady POV hero hold near tabletop",
            "end": "Clean framing matching Scene 1 packaging",
            "forbidden": "Do not reset props or add a third hand, do not point",
        },
    ],
    "fashion": [
        {
            "start": "Item zipped/closed cleanly on hand or tabletop",
            "action": "Tilt slowly to inspect shape, true color, and stitching",
            "end": "Item intact with stitching & hardware sharp",
            "forbidden": "Do not unzip/open clasp in Scene 1, max 2 hands",
        },
        {
            "start": "Unzip/unclasp ONCE cleanly",
            "action": "Open compartment once while keeping full item clearly visible",
            "end": "Open compartment/material close-up clearly visible in hands",
            "forbidden": "Do not repeat zipping/unzipping, max 2 hands",
        },
        {
            "start": "Keep same inspected item open at steady angle in hand",
            "action": "Tilt gently once under daylight to show fabric texture and clasp",
            "end": "Natural drape and hardware matching Scene 1 color",
            "forbidden": "Never add a third hand, do not re-unzip from closed, do not point",
        },
        {
            "start": "Hold item steadily at quarter-turn angle",
            "action": "Hold steady to highlight stitching clearly",
            "end": "Crisp shape retention visible",
            "forbidden": "Do not change sleeves or background tabletop, max 2 hands",
        },
        {
            "start": "Steady hero POV hold over plain tabletop",
            "action": "Rest cleanly on palm for clear packaging/silhouette view",
            "end": "Original silhouette intact matching Anchor Image #1",
            "forbidden": "Do not invent extra pockets or add extra hands, do not point",
        },
    ],
    "home": [
        {
            "start": "Device clean, assembled, powered off",
            "action": "Turn device slowly in hand to show size and button clearly",
            "end": "Device ready on POV surface",
            "forbidden": "Do not power on or demo full action yet, max 2 hands",
        },
        {
            "start": "Press button / switch ON ONCE",
            "action": "Demonstrate its single core function once cleanly while device stays fully visible",
            "end": "Device showing clear working result on hand/tabletop",
            "forbidden": "Do not repeatedly toggle off/on, max 2 hands",
        },
        {
            "start": "Resume immediately after Scene 2 action result with same device",
            "action": "Hold steadily close-up to show result and sturdy build",
            "end": "Result + device chassis visible in same lighting",
            "forbidden": "Never add a third hand, do not reset to unused state, do not point",
        },
        {
            "start": "Keep device steadily on same plain tabletop",
            "action": "Tilt slightly once to highlight clean finish",
            "end": "Build detail clear without background shift",
            "forbidden": "Do not change color finish or add random accessories, max 2 hands",
        },
        {
            "start": "Device resting cleanly in hero palm/tabletop pose",
            "action": "Steady hero hold matching Anchor Image #1",
            "end": "Exact match to Anchor Image #1 shape & proportions",
            "forbidden": "Do not swap props, sleeve style, or add extra hands",
        },
    ],
    "tech": [
        {
            "start": "Tech accessory/device clean and closed over desk",
            "action": "Tilt slowly to inspect matte finish, ports, and compact size",
            "end": "Device closed cleanly over desk",
            "forbidden": "Do not open, plug in, or switch on in Scene 1, max 2 hands",
        },
        {
            "start": "Open magnetic lid / press button ONCE cleanly",
            "action": "Demonstrate single lid open or power indicator once with full unit visible",
            "end": "Open/active state clearly visible beside unit",
            "forbidden": "Do not repeatedly open/close, max 2 hands",
        },
        {
            "start": "Resume with open/active tech unit steadily on desk",
            "action": "Hold steadily close-up under identical desk lighting",
            "end": "Consistent active finish matching Scene 1 unit",
            "forbidden": "Never add a third hand, do not re-open from closed, do not point",
        },
        {
            "start": "Same tech device held from quarter-turn angle",
            "action": "Tilt gently once to keep ports or logo sharp",
            "end": "Consistent color and scale matching Anchor Image #1",
            "forbidden": "Do not invent unverified specs, max 2 hands",
        },
        {
            "start": "Hold product cleanly near POV center over plain desk",
            "action": "Steady hero frame matching Anchor Image #1",
            "end": "True-to-life finish matching Anchor Image #1",
            "forbidden": "Do not alter sleeve style, desk background, or hand count",
        },
    ],
    "general": [
        {
            "start": "Product packaging completely intact and closed",
            "action": "Rotate and tilt product slowly on hand in POV view",
            "end": "Closed exterior still clean and unblemished",
            "forbidden": "Do not open, unbox, or alter state in Scene 1, max 2 hands",
        },
        {
            "start": "Open or demonstrate core feature ONCE",
            "action": "Reveal real interior detail once cleanly while keeping product visible",
            "end": "Opened/tested state clearly visible beside packaging",
            "forbidden": "Do not repeat opening twice, max 2 hands",
        },
        {
            "start": "Resume directly from Scene 2 opened/tested state",
            "action": "Tilt steadily under natural light to show close-up detail",
            "end": "Consistent tested product state in same POV framing",
            "forbidden": "Never add a third hand, do not reset to closed, do not point",
        },
        {
            "start": "Keep same tested product steadily in hand",
            "action": "Show secondary clean angle under matching lighting",
            "end": "Sharp label and finish matching Anchor #1",
            "forbidden": "Do not switch background surface or sleeve style, max 2 hands",
        },
        {
            "start": "Hero angle holding same product clearly",
            "action": "Steady POV tabletop hold matching Anchor Image #1",
            "end": "Faithful shape, color, and label matching Anchor Image #1",
            "forbidden": "Keep max 2 hands only without extra random props or pointing",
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
    hand_str = p["hand_style"] or "max 2 hands total of same single reviewer, natural short unpolished nails, same simple sleeve/cuff (never add a third hand)"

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


def _count_vi_number_syllables(n: int) -> int:
    """Count conservative spoken Vietnamese syllables for a non-negative integer."""
    num = max(0, int(n))
    if num == 0:
        return 1
    if num >= 1_000_000:
        millions = num // 1_000_000
        rem = num % 1_000_000
        return _count_vi_number_syllables(millions) + 1 + (_count_vi_number_syllables(rem) if rem else 0)
    if num >= 1_000:
        thousands = num // 1_000
        rem = num % 1_000
        return _count_vi_number_syllables(thousands) + 1 + (_count_vi_number_syllables(rem) if rem else 0)
    hundreds = num // 100
    rem = num % 100
    syll = 0
    if hundreds > 0:
        syll += 2  # "<digit> trăm"
        if 0 < rem < 10:
            syll += 1  # "lẻ"
    if rem == 0:
        return syll
    if rem < 10:
        return syll + 1
    if rem == 10:
        return syll + 1
    if rem < 20:
        return syll + 2  # "mười <digit>"
    tens_rem = rem % 10
    return syll + (2 if tens_rem == 0 else 3)


def _estimate_spoken_units_vi(text: str) -> int:
    """Conservatively count spoken Vietnamese syllable/word units including numbers, units, and English/code tokens."""
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return 0
    tokens = [t for t in re.split(r"[\s,.;:!?()\"“”•—–/|]+", clean) if t]
    units = 0
    for tok in tokens:
        if re.fullmatch(r"\d+", tok):
            units += _count_vi_number_syllables(int(tok))
        elif re.fullmatch(r"\d+[kK]", tok):
            units += _count_vi_number_syllables(int(tok[:-1])) + 1
        elif re.fullmatch(r"(\d+)([A-Za-z%]+)", tok):
            m = re.fullmatch(r"(\d+)([A-Za-z%]+)", tok)
            assert m is not None
            num_part, unit_part = int(m.group(1)), m.group(2)
            units += _count_vi_number_syllables(num_part) + max(1, min(3, len(unit_part)))
        elif re.fullmatch(r"[A-Za-z0-9_-]+", tok):
            # Acronym/alphanumeric code (e.g. 3CE, BHA) vs alphabetic brand word (e.g. Hazy)
            if any(ch.isdigit() for ch in tok) or (tok.isupper() and len(tok) <= 5):
                units += max(1, len(re.sub(r"[^A-Za-z0-9]", "", tok)))
            else:
                vowel_groups = len(re.findall(r"[aeiouyAEIOUY]+", tok))
                units += max(1, min(5, vowel_groups or 1))
        else:
            units += 1
    return units


def _speech_budget_for_duration(
    target_duration_sec: float,
    voice_style: str | None = None,
) -> dict[str, Any]:
    """Compute conservative spoken-unit budget reserving at least 1.0s silent tail per clip."""
    target = max(1.0, float(target_duration_sec or 8.0))
    voice_key, _ = get_voice_profile(voice_style)
    pace_factor = 0.78 if voice_key == "asmr_soft" else 1.0
    tail_silence_sec = 1.2 if target <= 5.0 else 1.5
    usable_sec = max(1.5, target - tail_silence_sec)
    max_units = max(5, int(round(usable_sec * EST_VI_WPS_SLOW * pace_factor)))
    return {
        "target_duration_sec": target,
        "pace_factor": pace_factor,
        "tail_silence_buffer_sec": tail_silence_sec,
        "usable_sec": round(usable_sec, 2),
        "recommended_max_units": max_units,
    }


def estimate_speech_duration_vi(
    text: str,
    target_duration_sec: float,
    scene_label: str = "",
    voice_style: str | None = None,
) -> dict[str, Any]:
    """Conservatively estimate Vietnamese speaking time from spoken units/numbers/acronyms (never real audio measurement)."""
    clean = re.sub(r"\s+", " ", (text or "").strip())
    tokens = [t for t in re.split(r"[\s,.;:!?()\"“”•—–/|]+", clean) if t]
    word_count = len(tokens)
    spoken_units = _estimate_spoken_units_vi(clean)
    budget = _speech_budget_for_duration(target_duration_sec, voice_style=voice_style)
    target = budget["target_duration_sec"]
    pace_factor = budget["pace_factor"]
    max_units = budget["recommended_max_units"]

    est_low = round(spoken_units / (EST_VI_WPS_FAST * pace_factor), 2)
    est_mid = round(spoken_units / (EST_VI_WPS_MID * pace_factor), 2)
    est_high = round(spoken_units / (EST_VI_WPS_SLOW * pace_factor), 2)
    over = bool(
        spoken_units > 0
        and (est_high > (target - 1.0) or spoken_units > max_units)
    )
    prefix = f"{scene_label}: " if scene_label else ""
    warning = (
        f"{prefix}Lời thoại ~{spoken_units} tiếng ({word_count} từ), ước tính đọc {est_low:.1f}–{est_high:.1f}s "
        f"(nên giữ ≤{max_units} tiếng cho cảnh {target:.0f}s để chừa ≥1s cuối không bị cụt — "
        f"chỉ là ước tính theo độ dài chữ, chưa phải đo audio thật)."
        if over
        else ""
    )
    return {
        "word_count": word_count,
        "spoken_units": spoken_units,
        "recommended_max_units": max_units,
        "tail_silence_buffer_sec": budget["tail_silence_buffer_sec"],
        "target_duration_sec": target,
        "estimated_sec_low": est_low,
        "estimated_sec_mid": est_mid,
        "estimated_sec_high": est_high,
        "is_over_estimate": over,
        "is_audio_measurement": False,
        "method_note": "Ước tính bảo thủ theo số tiếng đọc (tính cả số, giá, tên thương hiệu), chưa phải đo audio thật.",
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
        speech_part = f'{effective_voice_lock} Dialogue ({voice_prompt}, finish at least 1s before clip ends): "{spoken_line_vi}"'
    else:
        speech_part = f"{effective_voice_lock} No spoken dialogue."
    orient = "Vertical 9:16" if aspect_ratio == "9:16" else ("Horizontal 16:9" if aspect_ratio == "16:9" else "Square 1:1")
    clean_props = _sanitize_single_line(props, 80) if (props or "").strip() else ""
    if scene_index == 1:
        subject_line = f"Subject: {product_name} (keep product completely closed and intact — do NOT swatch, cut, or open)."
    elif scene_index == 2:
        detail_part = f" Verified highlight: {clean_props}." if clean_props else ""
        subject_line = f"Subject: {product_name} (keep product body visible throughout).{detail_part}"
    else:
        subject_line = f"Subject: {product_name} (direct continuity from Scene 2: keep the exact same tested state beside the same product; never reset or add a third hand)."

    continuity_part = f"{continuity_lock_en} " if continuity_lock_en else ""
    return (
        f"[{flow_model_label} | {aspect_ratio} | {clip_duration_sec}s] "
        f"{orient} strictly hands-only first-person POV video (max 2 hands total of same reviewer, simple sleeves, no human face) in {setting_prompt}. "
        f"{layout_lock_en} {continuity_part}"
        f"CONSISTENCY LOCK: Identical camera angle, fixed lighting, same max 2 hands and sleeves, faithful Anchor #1 packaging and color. "
        f"{subject_line} {use_ref_note} "
        f"Action: {action_en}. "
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
    clip_duration_sec: float | None = None,
) -> dict[str, Any]:
    """Single source of truth validating one scene's prompt_flow against active voice, continuity, layout, product, and spoken length."""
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
        elif has_speech and line and clip_duration_sec is not None:
            est = estimate_speech_duration_vi(
                line,
                float(clip_duration_sec),
                scene_label=scene_label,
                voice_style=voice_key,
            )
            if est["is_over_estimate"]:
                errors.append(
                    f"{prefix}Câu thoại '{line}' ước tính dài ~{est['spoken_units']} tiếng "
                    f"({est['estimated_sec_low']:.1f}–{est['estimated_sec_high']:.1f}s), dễ bị cụt lời trong cảnh {est['target_duration_sec']:.0f}s "
                    f"(nên rút xuống ≤{est['recommended_max_units']} tiếng)."
                )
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
            clip_duration_sec=float(sc.get("duration_sec") or proj.get("clip_duration_sec") or 8) if req_cont else None,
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
    voice_style: str | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    estimates: list[dict[str, Any]] = []
    warnings: list[str] = []
    for sc in scenes:
        dur = float(sc.get("duration_sec") or clip_duration_sec or 8)
        if not has_speech:
            estimates.append(estimate_speech_duration_vi("", dur, f"Cảnh {sc['scene_index']}", voice_style=voice_style))
            continue
        line = _extract_dialogue_line(sc.get("prompt_flow", ""))
        est = estimate_speech_duration_vi(line, dur, f"Cảnh {sc['scene_index']}", voice_style=voice_style)
        estimates.append(est)
        if est["warning"]:
            warnings.append(est["warning"])
    return estimates, warnings


def _replace_dialogue_in_prompt_flow(prompt_flow: str, new_line: str, voice_prompt: str) -> str:
    """Replace the Dialogue quoted text inside a prompt_flow string cleanly."""
    pat = re.compile(r'(Dialogue\b[^"\n]*:\s*)"([^"]+)"', flags=re.IGNORECASE)
    if pat.search(prompt_flow or ""):
        return pat.sub(rf'\1"{new_line}"', prompt_flow, count=1)
    pat2 = re.compile(r'(Dialogue\b[^“\n]*:\s*)“([^”]+)”', flags=re.IGNORECASE)
    if pat2.search(prompt_flow or ""):
        return pat2.sub(rf'\1"{new_line}"', prompt_flow, count=1)
    return f'{(prompt_flow or "").rstrip()} Dialogue ({voice_prompt}, finish at least 1s before clip ends): "{new_line}"'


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
        if has_speech:
            cand_line = _extract_dialogue_line(sc["prompt_flow"])
            dur_sc = float(sc.get("duration_sec") or clip_duration_sec or 8)
            est_sc = estimate_speech_duration_vi(
                cand_line,
                dur_sc,
                f"Cảnh {sc['scene_index']}",
                voice_style=voice_key,
            )
            if est_sc["is_over_estimate"]:
                safe_line = _extract_dialogue_line(sc.get("prompt_flow", ""))
                # Use the pre-validated concise offline dialogue from base_plan scene
                orig_base_sc = next((bs for bs in base_plan.get("scenes") or [] if int(bs.get("scene_index") or 0) == int(sc["scene_index"])), None)
                offline_safe = _extract_dialogue_line((orig_base_sc or {}).get("prompt_flow", "")) or safe_line
                if offline_safe:
                    sc["prompt_flow"] = _replace_dialogue_in_prompt_flow(sc["prompt_flow"], offline_safe, str(voice_cfg["flow_prompt"]))
                    notes.append(
                        f"Cảnh {sc['scene_index']}: Lời thoại Gemini dài (~{est_sc['spoken_units']} tiếng), "
                        f"đã rút về câu ngắn khóa chuẩn để không bị cụt lời."
                    )
        if cand_img:
            if layout_lock_en not in cand_img:
                cand_img = f"{cand_img.rstrip()} {layout_lock_en}"
            sc["prompt_image"] = cand_img
        if cand_vid:
            sc["prompt_video"] = cand_vid
        if upd.get("caption_vi") is not None:
            sc["caption_vi"] = str(upd["caption_vi"])

    all_fell_back = fallback_count == len([s for s in final_plan["scenes"] if s["render_mode"] not in ("reverse_scene1", "smoke_outro_0d")])
    if has_speech:
        final_plan["voiceover_vi"] = " ".join(
            line for line in (_extract_dialogue_line(s.get("prompt_flow", "")) for s in final_plan["scenes"]) if line
        )
    else:
        final_plan["voiceover_vi"] = ""
    est_list, warn_list = _build_plan_speech_metrics(
        final_plan["scenes"],
        has_speech=has_speech,
        clip_duration_sec=clip_duration_sec,
        voice_style=voice_key,
    )
    final_plan["scene_speech_estimates"] = est_list
    final_plan["speech_warnings"] = warn_list
    return final_plan, notes, all_fell_back


def _extract_short_verified_prop(props_text: str, max_units: int = 5) -> str:
    """Return a concise verified first clause from user props_text if short enough & compliant, else ''."""
    clean = re.sub(r"\s+", " ", (props_text or "").strip())
    if not clean:
        return ""
    first_clause = re.split(r"[,;•.\-|\n]+", clean)[0].strip()
    if not first_clause:
        return ""
    if _estimate_spoken_units_vi(first_clause) > max_units:
        return ""
    try:
        if not check_tiktok_vn_compliance(first_clause).get("is_clean", True):
            return ""
    except Exception:
        pass
    return first_clause


def _pick_complete_line(candidates: list[str], clip_dur: int, voice_style: str) -> str:
    """Pick the first complete sentence fitting clip_dur conservatively (never chops mid-word/sentence)."""
    clean_cands = [re.sub(r"\s+", " ", c.strip()) for c in candidates if (c or "").strip()]
    for cand in clean_cands:
        est = estimate_speech_duration_vi(cand, clip_dur, voice_style=voice_style)
        if not est["is_over_estimate"]:
            return cand
    return clean_cands[-1] if clean_cands else ""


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
    raw_props = (props_text or "").strip()
    short_prop = _extract_short_verified_prop(raw_props, max_units=5)
    brand = (brand_name or "").strip() or (product_name.split()[0] if product_name else "Brand")
    price_short = format_price_short_vi(price_vnd)
    price_spoken = format_price_spoken_vi(price_vnd)
    raw_deal = (deal_text or "").strip()

    fmt_vars = {
        "name": product_name,
        "props": short_prop,
        "price_short": price_short,
        "price_spoken": price_spoken,
        "brand": brand,
    }
    s1_cands = [
        cat_cfg["voice_lines"][0].format(**fmt_vars),
        cat_cfg["voice_lines_short"][0].format(**fmt_vars),
        f"Xem cận {product_name} nhé.",
        f"Xem cận mẫu {brand} đây nhé." if brand else "",
        "Xem cận sản phẩm trên tay nhé.",
        "Xem cận trên tay nhé.",
    ]
    s2_cands: list[str] = []
    if short_prop:
        if effective_category == "makeup":
            s2_cands.append(f"Mở nắp quệt một nét thấy {short_prop} nhé.")
        else:
            s2_cands.append(f"{cat_cfg['voice_lines_short'][1].rstrip('.?!')} — {short_prop}.")
    s2_cands.extend(
        [
            cat_cfg["voice_lines"][1].format(**fmt_vars),
            cat_cfg["voice_lines_short"][1].format(**fmt_vars),
            "Mở quệt một nét lên tay nhé." if effective_category == "makeup" else "Mở xem thử chi tiết này nhé.",
            "Quệt một nét lên tay nhé." if effective_category == "makeup" else "Mở xem bên trong nhé.",
            "Xem thử trên tay nhé.",
        ]
    )
    s3_cands: list[str] = []
    if price_vnd > 0:
        s3_cands.extend(
            [
                cat_cfg["voice_lines"][2].format(**fmt_vars),
                cat_cfg["voice_lines_short"][2].format(**fmt_vars),
                f"Giá khoảng {price_spoken} ở giỏ nhé.",
            ]
        )
    s3_cands.extend(
        [
            "Mọi người xem giá ở giỏ hàng góc trái nhé.",
            "Xem giá ở giỏ hàng góc trái nhé.",
            "Xem giá giỏ góc trái nhé.",
        ]
    )
    s4_cands = [
        f"Soi cận thêm một góc mẫu {brand} nhé." if brand else "",
        "Soi cận thêm một góc nữa nhé.",
        "Xem cận thêm góc nữa nhé.",
        "Xem thêm góc này nhé.",
    ]
    s5_cands: list[str] = []
    if price_vnd > 0:
        s5_cands.extend(
            [
                f"Giá khoảng {price_spoken}, mình gắn giỏ góc trái nhé.",
                f"Giá khoảng {price_spoken} ở giỏ góc trái.",
            ]
        )
    s5_cands.extend(
        [
            "Sản phẩm mình gắn sẵn ở giỏ góc trái nhé.",
            "Xem thêm ở giỏ góc trái nhé.",
            "Bấm giỏ góc trái nhé.",
        ]
    )
    if has_speech:
        all_lines = [
            _pick_complete_line(s1_cands, clip_dur, voice_key),
            _pick_complete_line(s2_cands, clip_dur, voice_key),
            _pick_complete_line(s3_cands, clip_dur, voice_key),
            _pick_complete_line(s4_cands, clip_dur, voice_key),
            _pick_complete_line(s5_cands, clip_dur, voice_key),
        ]
    else:
        all_lines = ["", "", "", "", ""]

    extra_actions = [
        "Hands-only continuity POV (no face visible, strictly max 2 hands total of same person in same simple sleeves): Hold the tested product steadily at a clean side angle beside its tested state (do NOT reset, do NOT add a third hand, do NOT point at cart)",
        "Hands-only hero POV (no face visible, strictly max 2 hands total of same person in same simple sleeves): Steady upright tabletop hold showing Anchor #1 product packaging cleanly beside tested state (do NOT add a third hand, do NOT point at cart)",
    ]
    all_actions = [*cat_cfg["actions"], *extra_actions]
    cat_sfx_list = cat_cfg.get("sfx_cues") or []
    scene_sfx_cues = [
        cat_sfx_list[i] if i < len(cat_sfx_list) else cat_cfg["sfx_cue"]
        for i in range(5)
    ]

    tier_cfg = COST_TIERS.get(cost_tier, COST_TIERS["google_flow_135k"])
    is_flow = cost_tier == "google_flow_135k"
    is_zero = cost_tier == "zero_cost"
    is_ultra = cost_tier == "ultra_budget"
    is_mixed = cost_tier == "mixed_pipeline" or mode == "mixed_pipeline"

    primary_anchor_name = norm_cont.get("primary_anchor_filename") or "Reference Image #1"
    detail_assets = [a for a in (norm_cont.get("reference_assets") or [])[1:] if isinstance(a, dict)]
    eff_wf = norm_cont["effective_workflow_mode"]

    def _scene_detail_assets(scene_idx_1based: int) -> list[dict[str, str]]:
        if scene_idx_1based == 1:
            return [a for a in detail_assets if a.get("role") in ("back_label",)]
        if scene_idx_1based == 2:
            return [a for a in detail_assets if a.get("role") in ("texture_inside", "hand_reference", "background_reference")]
        return [a for a in detail_assets if a.get("role") in ("test_result", "hand_reference", "background_reference")]

    def _ref_note(scene_idx_1based: int) -> str:
        if eff_wf == "frames_to_video":
            if scene_idx_1based == 1:
                return f"FLOW WORKFLOW (Frames to Video): Use Anchor Image #1 ({primary_anchor_name}) as Scene 1 Start Frame (Voice Reference OFF)."
            return f"FLOW WORKFLOW (Frames to Video): Use extracted last frame of Scene {scene_idx_1based - 1} as Start Frame alongside {primary_anchor_name} (keep layout/lighting identical, Voice Reference OFF)."
        voice_clause = (
            f" + select @{norm_cont['voice_ref_name']} in Voices ONLY if your Flow account/model supports Voices and you selected that asset"
            if norm_cont["voice_ref_effective"]
            else " (Prompt-Only voice lock — Voice Reference OFF)"
        )
        matched_assets = _scene_detail_assets(scene_idx_1based)
        extra_d = (
            f" + optional same-product detail [{', '.join('#' + a['index'] + ' ' + a['filename'] + ' (' + a['role'] + ')' for a in matched_assets[:2])}]"
            if matched_assets
            else ""
        )
        if scene_idx_1based == 1:
            return f"FLOW WORKFLOW (Ingredients): Attach Primary Anchor Image #1 ({primary_anchor_name}, same variant){extra_d}{voice_clause}."
        return (
            f"FLOW WORKFLOW (Ingredients): Keep Primary Anchor Image #1 ({primary_anchor_name}, same variant){extra_d}"
            f" + optionally add Scene {scene_idx_1based - 1} last frame as an extra visual ingredient (NOT a Start Frame){voice_clause}."
        )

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
            props=raw_props,
            setting_prompt=setting_cfg["prompt_en"],
            layout_lock_en=layout_lock_en,
            action_en=all_actions[i],
            sfx_cue=scene_sfx_cues[i],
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
        f"Cảnh 1 ({clip_dur}s POV): Xoay cận bao bì đóng kín (không mở)",
        f"Cảnh 2 ({clip_dur}s POV): Thao tác mở / thử 1 lần duy nhất (giữ nguyên sản phẩm trong khung)",
        f"Cảnh 3 ({clip_dur}s POV): Soi cận nối tiếp giữ nguyên trạng thái & dẫn giỏ hàng",
        f"Cảnh 4 ({clip_dur}s POV): Soi thêm góc cạnh rõ nét trên tay",
        f"Cảnh 5 ({clip_dur}s POV): Khung chốt cận sản phẩm & giỏ hàng góc trái",
    ]

    scene1_cap = _smart_trim_vi(raw_deal, 64) if raw_deal else _smart_trim_vi(f"{product_name} • Cận cảnh thực tế", 64)
    scene2_cap = _smart_trim_vi(short_prop or raw_props or all_lines[1] or f"Thử cận {product_name}", 62)
    captions = [
        scene1_cap,
        scene2_cap,
        f"{brand} • Giá khoảng {price_short} giỏ hàng góc trái" if price_vnd > 0 else f"{brand} • Xem giỏ hàng góc trái",
        f"Cận chi tiết • {brand}",
        f"Giỏ hàng góc trái • Khoảng {price_short}" if price_vnd > 0 else "Xem giỏ hàng góc trái",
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
                    f"Vertical {aspect_ratio} hands-only POV photo (no face visible, max 2 hands) for scene {idx + 1} of {product_name} "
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
        voiceover_vi = " ".join(line for line in all_lines[:n_scenes] if line)
        voiceover_en = f"Hands-on review of {product_name}. {brand}. Check the yellow cart below."
    else:
        voiceover_vi = ""
        voiceover_en = ""

    seo_phrase = f"{product_name} — giá tham khảo khoảng {price_short}" if price_vnd > 0 else product_name
    clean_tag = re.sub(r"[^a-zA-Z0-9]", "", brand.lower()) or "dealhoi"
    hashtags = list(dict.fromkeys([*cat_cfg["hashtags"], f"#{clean_tag}"]))
    deal_suffix = f" ✨ {raw_deal}" if raw_deal else ""
    caption = (
        f"{seo_phrase}{deal_suffix}\n"
        f"Bấm giỏ hàng màu vàng góc trái để xem chi tiết sản phẩm nhé.\n"
        f"{' '.join(hashtags)}"
    )
    pinned_comment = (
        f"Link {product_name} mình gắn ở giỏ hàng góc trái, giá tham khảo khoảng {price_short} ạ."
        if price_vnd > 0
        else f"Link {product_name} mình gắn ở giỏ hàng góc trái nhé."
    )

    speech_estimates, speech_warnings = _build_plan_speech_metrics(
        scenes,
        has_speech=has_speech,
        clip_duration_sec=clip_dur,
        voice_style=voice_key,
    )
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
        "hook_text": raw_deal or scene1_cap,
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
            "Lưu ý: Prompt và ảnh tham chiếu giúp tăng độ khớp nhưng không bảo đảm Google Flow đọc đúng giọng hay đồng nhất 100%; "
            "cảnh 8s đã ưu tiên câu thoại ngắn (~15–20 tiếng) để chừa khoảng trống cuối clip."
        ),
        "speech_warnings": speech_warnings,
        "scene_speech_estimates": speech_estimates,
        "scenes": scenes,
        "posting_pack": {
            "seo_phrase": seo_phrase,
            "caption": caption,
            "hashtags": hashtags,
            "pinned_comment": pinned_comment,
            "cover_text": f"{brand} {price_short}" if price_vnd > 0 else brand,
        },
        "cost_estimate": build_cost_estimate(mode, cost_tier, usd_vnd_rate),
    }
