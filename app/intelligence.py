"""Universal Multi-Niche Hands-Only POV Intelligence distilled from tody-agent, vdat-18, and Vanszs."""

from __future__ import annotations

import json
import re
import unicodedata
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
        # actions and sfx_cues are generated from the physical scene specs below.
        "hashtags": ["#sonmoi", "#reviewson", "#makeup", "#tiktokshop", "#swatchson"],
        "voice_lines": [
            "Xem cận vỏ thỏi {name} này nhé.",
            "Mình thử một nét lên tay nhé.",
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


def _product_text(value: str) -> str:
    # Normalize decomposed Vietnamese accents, punctuation and repeated spaces.
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", value or "").casefold()))


def _detect_effective_category(category: str, product_name: str, props_text: str) -> str:
    """A clear lipstick title beats the default food selection, even on a saved project."""
    name = _product_text(product_name)
    if category in ("food", "general", "beauty", ""):
        # Never infer lipstick from a generic substring ("son", "lip"), a tool
        # ("đầu cọ"), or a passing mention in a food description.
        if _LIP_PRODUCT_RE.search(name) and not _OTHER_PRODUCT_RE.search(name):
            return "makeup"
    if category == "beauty":
        haystack = f" {name} {_product_text(props_text)} "
        if any(f" {kw} " in haystack for kw in MAKEUP_KEYWORDS):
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
        "label": "Veo 3.1 Lite (Google Flow — chi phí thấp hơn theo quan sát; hỗ trợ Frames to Video & Ingredients, chưa kiểm chứng giọng/hình)",
        "prompt_note": "Veo 3.1 Lite",
        "cost_note_vi": "Veo 3.1 Lite (720p, 9:16, 8s, x1): tham khảo 10 cr/cảnh (~30 cr/3 cảnh, thấp hơn Omni theo quan sát 17/12/2026, chưa kiểm chứng giọng/hình); hỗ trợ Frames to Video (4/6/8s) và Ingredients (8s).",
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
                f"hỗ trợ Frames to Video (4/6/8s) và Ingredients (8s). {tail}"
            )
        return (
            f"{unverified_prefix} Veo 3.1 Lite ({n} cảnh, {ar}, gợi ý 720p, x1): "
            f"hỗ trợ Frames to Video và Ingredients, chưa kiểm chứng giọng/hình. {unverified_tail}"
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
            "Chế độ Frames to Video độc lập (KHÔNG dùng @Voice): Cảnh 1 dùng Ảnh gốc #1 làm khung đầu (Start Frame); Cảnh 2 dùng khung cuối tốt tách từ Cảnh 1 làm khung đầu; Cảnh 3 dùng khung cuối tốt tách từ Cảnh 2 làm khung đầu (không đính kèm ảnh sản phẩm thay cho khung đầu). Kiểm tra model và số credit hiển thị trên Flow trước khi tạo."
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

LIQUID_WAND_LIPSTICK_KEYWORDS: tuple[str, ...] = (
    "son kem",
    "son bùn",
    "son tint",
    "son bóng",
    "son nước",
    "lip clay",
    "lip tint",
    "lip cream",
    "lip gloss",
    "lip glaze",
    "lip mousse",
    "liquid lip",
    "velvet lip",
    "có cọ",
    "đầu cọ",
)
STICK_LIPSTICK_KEYWORDS: tuple[str, ...] = (
    "son thỏi",
    "son sáp",
    "son dưỡng",
    "thỏi son",
    "lip balm",
    "lipstick bullet",
    "bullet lipstick",
)
_LIP_PRODUCT_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(k) for k in (
        *LIQUID_WAND_LIPSTICK_KEYWORDS, *STICK_LIPSTICK_KEYWORDS,
        "son môi", "son lì", "lipstick",
    ) if k not in {"có cọ", "đầu cọ"}) + r")\b"
)
_OTHER_PRODUCT_RE = re.compile(
    r"^(?:bánh|kẹo|socola|sô cô la|chocolate|túi đựng|hộp đựng|kệ đựng|khay đựng|cọ đánh|cọ tô|móc khóa)\b"
)
COMPACT_MAKEUP_KEYWORDS: tuple[str, ...] = (
    "cushion",
    "phấn nước",
    "phấn phủ",
    "compact",
    "má hồng",
    "bảng mắt",
    "phấn mắt",
)
BAG_ZIPPER_KEYWORDS: tuple[str, ...] = (
    "túi",
    "ví",
    "balo",
    "cặp",
    "clutch",
    "wallet",
    "backpack",
    "crossbody",
    "khóa kéo",
    "ngăn",
    "khóa bấm",
    "nắp gập",
    "zipper",
    "clasp",
)
GARMENT_KEYWORDS: tuple[str, ...] = (
    "áo",
    "váy",
    "quần",
    "đầm",
    "sơ mi",
    "hoodie",
    "sweater",
    "cardigan",
    "jeans",
    "shirt",
    "dress",
    "pant",
    "jacket",
    "coat",
    "tee",
    "blouse",
    "chân váy",
)
BEAUTY_DISPENSER_KEYWORDS: tuple[str, ...] = (
    "sữa rửa mặt",
    "kem",
    "serum",
    "toner",
    "gel",
    "lotion",
    "tuýp",
    "vòi",
    "pump",
    "xịt",
    "chống nắng",
    "tẩy trang",
    "dưỡng ẩm",
    "cleanser",
)
FOOD_PACK_KEYWORDS: tuple[str, ...] = (
    "gói",
    "hộp",
    "bánh",
    "kẹo",
    "snack",
    "mochi",
    "trà",
    "nước",
    "chai",
    "lon",
    "nhân",
    "cắt",
    "bóc",
    "xé",
)
BUTTON_SWITCH_KEYWORDS: tuple[str, ...] = (
    "nút",
    "bấm",
    "công tắc",
    "phím",
    "button",
    "switch",
    "nhấn",
)
LID_COVER_KEYWORDS: tuple[str, ...] = (
    "nắp",
    "hộp sạc",
    "mở hộp",
    "gập",
    "lid",
    "cover",
    "case",
)


def detect_product_structure(
    category: str,
    product_name: str = "",
    props_text: str = "",
    packaging_details: str = "",
) -> str:
    """Detect concrete physical structure from known product text without guessing unverified parts."""
    eff_cat = _detect_effective_category(category, product_name, props_text)
    haystack = f"{product_name} {props_text} {packaging_details}".lower()

    if eff_cat == "makeup":
        haystack = _product_text(haystack)
        if any(k in haystack for k in LIQUID_WAND_LIPSTICK_KEYWORDS):
            return "makeup_liquid_wand"
        if any(k in haystack for k in STICK_LIPSTICK_KEYWORDS):
            return "makeup_stick_lip"
        if any(k in haystack for k in COMPACT_MAKEUP_KEYWORDS):
            return "makeup_compact"
        return "makeup_safe"

    if eff_cat == "fashion":
        if any(k in haystack for k in BAG_ZIPPER_KEYWORDS):
            return "fashion_bag_zipper"
        if any(k in haystack for k in GARMENT_KEYWORDS):
            return "fashion_garment"
        return "fashion_safe"

    if eff_cat == "beauty":
        if any(k in haystack for k in BEAUTY_DISPENSER_KEYWORDS):
            return "beauty_dispenser"
        return "beauty_safe"

    if eff_cat == "food":
        if any(k in haystack for k in FOOD_PACK_KEYWORDS):
            return "food_pack"
        return "food_safe"

    if eff_cat == "home":
        if any(k in haystack for k in BUTTON_SWITCH_KEYWORDS):
            return "home_button"
        if any(k in haystack for k in LID_COVER_KEYWORDS):
            return "home_lid"
        return "home_safe"

    if eff_cat == "tech":
        if any(k in haystack for k in LID_COVER_KEYWORDS):
            return "tech_lid"
        if any(k in haystack for k in BUTTON_SWITCH_KEYWORDS):
            return "tech_button"
        return "tech_safe"

    return "general_safe"


def _make_safe_tilt_specs(
    item_noun: str,
    focus_detail: str,
    room_tone: str = "Quiet natural indoor room tone and light tabletop handling only.",
    dialogue_s2: str = "Mình nghiêng nhẹ xem kỹ chi tiết sản phẩm nhé.",
) -> list[dict[str, Any]]:
    """Safe 5-scene progression when physical structure lacks verified caps, buttons, or compartments."""
    return [
        {
            "start": f"{item_noun} rests flat and steady on the tabletop, left hand touching the edge softly while right hand lifts one side lightly.",
            "action": f"Tilt {item_noun} slowly left and right over the tabletop to show overall shape, {focus_detail}, then hold still for a beat.",
            "end": f"{item_noun} rests squarely on the tabletop angled slightly toward the camera with both hands clear at its sides.",
            "sfx": room_tone,
            "forbidden": "Inspect visible exterior and real details only, max 2 hands",
        },
        {
            "start": f"Continue from Scene 1 end pose: {item_noun} rests on the tabletop angled toward the camera.",
            "action": f"Lift {item_noun} slightly with the right hand while the left palm supports beneath, rotating gently once to inspect {focus_detail}, then set it back on the tabletop and hold still for a beat.",
            "end": f"{item_noun} rests steadily on the tabletop in clean close-up showing {focus_detail} clearly.",
            "sfx": room_tone,
            "forbidden": "Inspect visible surface and real construction only, max 2 hands",
            "default_dialogue_s2": dialogue_s2,
        },
        {
            "start": f"Continue from Scene 2 end pose: {item_noun} rests cleanly in close-up on the tabletop.",
            "action": f"Steadily tilt the camera-facing side of {item_noun} once by a small angle with fingers in gentle contact to catch natural daylight on {focus_detail}, then hold still for a beat.",
            "end": f"{item_noun} sits still on the tabletop in clear daylight showing authentic {focus_detail}.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Keep same pose progression, do not point at cart, max 2 hands",
        },
        {
            "start": f"Continue from Scene 3 end pose: {item_noun} rests still on the tabletop.",
            "action": f"Hold {item_noun} steady at a gentle quarter-turn with light finger support on the tabletop, then hold still for a beat.",
            "end": f"{item_noun} rests evenly on the tabletop at a clean side angle.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not shift lighting or background, do not point at cart, max 2 hands",
        },
        {
            "start": f"Continue from Scene 4 end pose: {item_noun} rests cleanly at the center of the tabletop.",
            "action": "Hold one steady hero tabletop frame showing exact proportions and printed details, then hold still.",
            "end": f"{item_noun} remains completely steady on the tabletop.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not add random props or point at cart, max 2 hands",
        },
    ]


_STRUCTURE_SCENE_TEMPLATES: dict[str, list[dict[str, Any]]] = {
    "makeup_stick_lip": [
        {
            "start": "Closed lipstick tube rests upright on the tabletop, right hand holding the tube lightly while left hand stays relaxed beside it.",
            "action": "Rotate the closed lipstick tube slowly left and right above the tabletop to show casing and label clearly, set it back upright, and hold still for a beat.",
            "end": "Closed lipstick tube rests upright on the tabletop with both hands beside it.",
            "sfx": "Quiet natural indoor room tone and subtle tube handling only (cap closed).",
            "forbidden": "Keep cap closed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: closed lipstick tube stands on the tabletop, left hand rests palm down with back of hand facing the camera.",
            "action": "Left hand holds the base while right hand pulls off the cap once and places the cap cleanly on the tabletop, twists the solid lipstick bullet up slightly, draws one clean swatch stroke onto the back of the left hand, then holds still for a beat.",
            "end": "Open solid lipstick tube and cap sit cleanly beside the left hand displaying one crisp swatch on the back of the hand.",
            "sfx": "Soft single lipstick cap pull and gentle solid swatch glide on skin, quiet room tone.",
            "forbidden": "Keep swatch strictly on back of left hand, leave finished stroke untouched, max 2 hands",
            "default_dialogue_s2": "Mình thử một nét lên mu tay xem chất son nhé.",
        },
        {
            "start": "Continue from Scene 2 end pose: open lipstick tube and cap rest steadily on the tabletop beside the left hand with the same swatch.",
            "action": "Leave the tube and cap untouched on the tabletop while gently tilting the back of the left hand once under steady daylight to show the finished swatch clearly, then hold still for a beat.",
            "end": "Same open lipstick tube and cap on the tabletop beside the clear tilted swatch on the back of the left hand.",
            "sfx": "Quiet natural indoor room tone only (no cap click or second swatch).",
            "forbidden": "Do not blend swatch, do not swatch again, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: open lipstick tube, cap, and tested left hand remain steady over the tabletop.",
            "action": "Angle the back of the tested left hand slightly toward the lipstick label side, then hold still for a beat.",
            "end": "Open lipstick and tested swatch remain crisp side by side.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not swap shade or point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: open lipstick tube and tested left hand rest in frame.",
            "action": "Hold one steady hero frame over the tabletop with the swatch clearly visible beside the tube, then hold still.",
            "end": "Same lipstick and swatch rest cleanly in frame.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not add a third hand or point at cart, max 2 hands",
        },
    ],
    "makeup_compact": [
        {
            "start": "Closed compact case rests flat on the tabletop with the right hand steadying one edge.",
            "action": "Tilt the closed compact slowly left and right above the tabletop to show casing and label clearly, set it back flat, and hold still for a beat.",
            "end": "Closed compact case rests flat on the tabletop with both hands beside it.",
            "sfx": "Quiet natural indoor room tone only (compact stays closed).",
            "forbidden": "Keep compact closed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: closed compact rests flat on the tabletop, left hand rests palm down beside it.",
            "action": "Open the compact lid once cleanly on the tabletop, tap the puff lightly once on the product and dab one clean swatch onto the back of the left hand, rest the puff inside the open compact, and hold still for a beat.",
            "end": "Open compact with puff rests on the tabletop beside the left hand showing one neat swatch on the back of the hand.",
            "sfx": "Soft single compact clasp open click and gentle dab on skin, quiet room tone.",
            "forbidden": "Do not vanish compact, do not scrub/blend repeatedly, max 2 hands",
            "default_dialogue_s2": "Mình chấm nhẹ một lớp lên tay xem chất nhé.",
        },
        {
            "start": "Continue from Scene 2 end pose: open compact rests steadily on the tabletop beside the tested back of the left hand.",
            "action": "Keep the open compact still on the tabletop while gently tilting the back of the left hand once under daylight to show the finish clearly, then hold still for a beat.",
            "end": "Same open compact on the tabletop beside the clear swatch on the back of the left hand.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not re-dab or re-open lid, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: open compact and tested left hand remain steady.",
            "action": "Hold a gentle quarter-turn beside the open compact label, then hold still for a beat.",
            "end": "Open compact and tested swatch remain clearly aligned.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: open compact and tested hand rest in frame.",
            "action": "Hold a steady hero frame over the tabletop, then hold still.",
            "end": "Compact and tested swatch stay crisp in frame.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not add a third hand or point at cart, max 2 hands",
        },
    ],
    "makeup_safe": _make_safe_tilt_specs(
        "Closed cosmetic item",
        "true shade label and finish",
        "Quiet natural indoor room tone and light tabletop handling only.",
        "Mình nghiêng nhẹ xem kỹ chất liệu và chi tiết nhé.",
    ),
    "beauty_dispenser": [
        {
            "start": "Closed skincare bottle or tube rests upright on the tabletop between calm hands.",
            "action": "Tilt the closed bottle or tube slowly left and right above the tabletop to show the front label clearly, set it back upright, and hold still for a beat.",
            "end": "Closed skincare container rests upright on the tabletop with left hand ready palm down beside it.",
            "sfx": "Quiet natural indoor room tone and subtle palm handling only (cap closed).",
            "forbidden": "Keep cap closed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: container stands on the tabletop, left hand rests palm down with back of hand facing the camera.",
            "action": "Open the cap or press the pump once to dispense one small neat drop onto the back of the left hand, set the container visibly beside the hand on the tabletop, and hold still for a beat.",
            "end": "Skincare container rests visibly on the tabletop beside the left hand holding one clean drop on the back of the hand.",
            "sfx": "Soft single cap open or pump press once and gentle cream dab sound, quiet room tone.",
            "forbidden": "Do not squeeze repeatedly, do not scrub, do not swatch in palm, max 2 hands",
        },
        {
            "start": "Continue from Scene 2 end pose: container rests on the tabletop beside the left hand with the same single drop on the back of the hand.",
            "action": "Keep the container untouched on the tabletop while gently tilting the back of the left hand once under daylight to show texture clearly, then hold still for a beat.",
            "end": "Same skincare container on the tabletop beside the clear textured drop on the back of the left hand.",
            "sfx": "Quiet natural indoor room tone only (no cap click or second squeeze).",
            "forbidden": "Do not re-dispense, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: skincare container and tested hand stay steady on the tabletop.",
            "action": "Tilt the container slightly to show label clarity next to the tested hand, then hold still for a beat.",
            "end": "Container label and skin texture clear side by side.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not swap cap or background, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: container and tested hand sit cleanly in frame.",
            "action": "Hold one steady POV close-up frame over the tabletop, then hold still.",
            "end": "Crisp bottle label next to tested hand.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not add random props or point at cart, max 2 hands",
        },
    ],
    "beauty_safe": _make_safe_tilt_specs(
        "Closed skincare item",
        "front label and packaging texture",
        "Quiet natural indoor room tone and light tabletop handling only.",
        "Mình nghiêng nhẹ xem kỹ bao bì và nhãn nhé.",
    ),
    "food_pack": [
        {
            "start": "Sealed food pack rests cleanly on the tabletop with light finger contact at its sides.",
            "action": "Tilt the sealed food pack slowly left and right above the tabletop to show front packaging clearly, set it back down, and hold still for a beat.",
            "end": "Sealed food pack rests intact on the tabletop with both hands beside it.",
            "sfx": "Quiet natural indoor room tone and gentle intact package rustle only.",
            "forbidden": "Keep pack completely sealed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: sealed food pack rests flat on the tabletop.",
            "action": "Open or cut the food pack once cleanly over the tabletop to reveal one clear inside portion resting beside the original pack, and hold still for a beat.",
            "end": "Food pack opened once resting on the tabletop beside one clean visible portion.",
            "sfx": "Soft crisp single pack open or clean food cut sound once above tabletop, quiet room tone.",
            "forbidden": "Do not tear or cut repeatedly, max 2 hands",
        },
        {
            "start": "Continue from Scene 2 end pose: opened food pack and revealed portion rest side by side on the tabletop.",
            "action": "Pick up and tilt the already-opened portion gently once beside the untouched original pack under daylight to show texture clearly, then rest it back and hold still for a beat.",
            "end": "Same opened pack and close-up food texture resting side by side on the tabletop.",
            "sfx": "Quiet natural indoor room tone only (no tearing or re-opening sound).",
            "forbidden": "Do not re-open or re-cut, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: opened food pack and portion rest steadily on the tabletop.",
            "action": "Hold a slow steady tilt once to highlight real filling texture beside the pouch, then hold still for a beat.",
            "end": "Clear authentic filling next to original pack.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not swap props or point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: opened pack and sample sit neatly on the tabletop.",
            "action": "Hold one steady POV tabletop frame cleanly, then hold still.",
            "end": "Clean hero framing matching Scene 1 packaging.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not reset pack or point at cart, max 2 hands",
        },
    ],
    "food_safe": _make_safe_tilt_specs(
        "Sealed food item",
        "packaging and visible food appearance",
        "Quiet natural indoor room tone and light tabletop handling only.",
        "Để mình xoay một chút cho bạn nhìn rõ bao bì.",
    ),
    "fashion_garment": [
        {
            "start": "Neatly folded garment rests flat on the tabletop with both hands touching its upper edges gently.",
            "action": "Lift the front edge slightly with both hands to tilt and show the overall silhouette, collar, and true fabric color over the tabletop, then lay it neatly and hold still for a beat.",
            "end": "Garment rests smoothly on the tabletop facing the camera with hands holding the edges lightly.",
            "sfx": "Quiet natural indoor room tone and very soft natural cloth movement only.",
            "forbidden": "Inspect garment silhouette and surface only, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: garment rests smoothly on the tabletop.",
            "action": "Hold one section of the garment softly with both hands just above the tabletop to show real fabric weave, stretch/drape, and neat stitching cleanly, rest it gently back on the tabletop, and hold still for a beat.",
            "end": "Garment rests smoothly on the tabletop in close-up showing crisp fabric weave and clean seams.",
            "sfx": "Soft natural fabric brush once over tabletop, quiet room tone.",
            "forbidden": "Show fabric weave and clean seams only, max 2 hands",
            "default_dialogue_s2": "Mình cầm cận chất vải và đường may nhé.",
        },
        {
            "start": "Continue from Scene 2 end pose: garment rests in close-up on the tabletop showing fabric weave and seams.",
            "action": "Gently tilt one edge of the fabric once under steady daylight with light fingertip contact to highlight seam finish and natural drape, rest it back down, and hold still for a beat.",
            "end": "Same garment resting evenly on the tabletop showing true fabric color, weave, and clean stitching.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Keep fabric angle steady, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: garment rests steadily on the tabletop.",
            "action": "Hold a smooth quarter-turn fabric edge steadily over the tabletop, then hold still for a beat.",
            "end": "Crisp stitching and true garment color visible.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not change sleeves or background, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: garment sits neatly centered on the tabletop.",
            "action": "Hold one steady POV tabletop frame of the garment silhouette, then hold still.",
            "end": "Garment matches Anchor #1 silhouette cleanly.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Keep garment neatly centered, do not point at cart, max 2 hands",
        },
    ],
    "fashion_bag_zipper": [
        {
            "start": "Closed zipped bag or wallet rests upright on the tabletop with light finger contact.",
            "action": "Tilt the closed item slowly left and right on the tabletop to show true color, shape, and stitching, set it back upright, and hold still for a beat.",
            "end": "Closed bag or wallet rests upright on the tabletop with right hand near the zipper pull.",
            "sfx": "Quiet natural indoor room tone and soft fabric handling only (zipper stays closed).",
            "forbidden": "Keep zipper or clasp closed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: bag or wallet rests upright on the tabletop.",
            "action": "Unzip or unfasten the main closure once cleanly while steadying the base with the left hand on the tabletop to show the interior lining, then pause holding the opening clearly visible.",
            "end": "Same bag or wallet resting upright on the tabletop opened once with interior visible.",
            "sfx": "Single smooth zipper pull or clasp open sound once, quiet room tone.",
            "forbidden": "Do not zip and unzip repeatedly, max 2 hands",
        },
        {
            "start": "Continue from Scene 2 end pose: same opened bag or wallet rests steadily on the tabletop.",
            "action": "Keep the item open on the tabletop and tilt it gently once under daylight to show hardware and stitching clearly, then rest it steady and hold still for a beat.",
            "end": "Same opened item resting evenly on the tabletop matching Scene 1 color and shape.",
            "sfx": "Quiet natural indoor room tone only (no repeated zipping/unzipping).",
            "forbidden": "Do not re-unzip from closed, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: item rests cleanly at a quarter-turn angle on the tabletop.",
            "action": "Hold steady to highlight stitching and hardware detail, then hold still for a beat.",
            "end": "Crisp shape retention and stitching clear.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: item sits neatly at the center of the tabletop.",
            "action": "Hold one steady hero tabletop frame matching Anchor #1 silhouette, then hold still.",
            "end": "Original silhouette intact matching Anchor #1.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not invent extra pockets or point at cart, max 2 hands",
        },
    ],
    "fashion_safe": _make_safe_tilt_specs(
        "Fashion item",
        "material texture, stitching, and true shape",
        "Quiet natural indoor room tone and soft fabric handling only.",
        "Mình nghiêng nhẹ xem kỹ chất liệu và đường may nhé.",
    ),
    "home_button": [
        {
            "start": "Assembled home device rests powered off and upright on the tabletop.",
            "action": "Turn the unpowered device slowly on the tabletop to show build, size, and existing control button clearly, set it steady, and hold still for a beat.",
            "end": "Powered-off device rests steadily on the tabletop with right fingertip near the button.",
            "sfx": "Quiet natural indoor room tone and light tabletop handling only (device powered off).",
            "forbidden": "Do not power on in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: home device rests steadily on the tabletop.",
            "action": "Press the existing button once cleanly while steadying the base with the left hand on the tabletop to demonstrate one brief run, release, and hold still for a beat.",
            "end": "Same home device rests steadily on the tabletop after one brief activation.",
            "sfx": "Single crisp button click once and brief smooth device hum, quiet room tone.",
            "forbidden": "Do not repeatedly toggle on/off, do not invent unverified accessories, max 2 hands",
        },
        {
            "start": "Continue from Scene 2 end pose: same idle device rests steadily on the tabletop.",
            "action": "Tilt the resting device slightly once under even light to show sturdy finish clearly without touching the button, then hold still for a beat.",
            "end": "Same idle device chassis clear on the tabletop in steady lighting.",
            "sfx": "Quiet natural indoor room tone only (device idle, no repeat switching).",
            "forbidden": "Do not reset or press button again, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: home device rests on the tabletop.",
            "action": "Tilt slightly once to highlight clean finish, then hold still for a beat.",
            "end": "Build detail clear without background shift.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: home device rests cleanly in hero tabletop pose.",
            "action": "Hold one steady POV tabletop frame matching Anchor #1 proportions, then hold still.",
            "end": "Exact match to Anchor #1 shape and proportions.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
    ],
    "home_lid": [
        {
            "start": "Closed home item rests steadily on the tabletop.",
            "action": "Tilt the closed item gently on the tabletop to show outer build and lid seam clearly, set it back flat, and hold still for a beat.",
            "end": "Closed home item rests flat on the tabletop.",
            "sfx": "Quiet natural indoor room tone and light tabletop handling only.",
            "forbidden": "Keep lid closed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: closed home item rests flat on the tabletop.",
            "action": "Lift or open the existing lid once cleanly while steadying the body with the left hand on the tabletop, rest the lid safely, and hold still for a beat.",
            "end": "Same home item rests steadily on the tabletop with lid opened cleanly once.",
            "sfx": "Soft single lid open sound once, quiet room tone.",
            "forbidden": "Keep lid open once cleanly, max 2 hands",
            "default_dialogue_s2": "Mình mở nắp xem kỹ bên trong nhé.",
        },
        {
            "start": "Continue from Scene 2 end pose: opened home item rests steadily on the tabletop.",
            "action": "Tilt the item gently once to show clean interior finish under even light, then hold still for a beat.",
            "end": "Same opened item resting clearly on the tabletop.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not re-open lid, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: home item rests on the tabletop.",
            "action": "Hold a steady side angle for build clarity, then hold still for a beat.",
            "end": "Build finish sharp over tabletop.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: home item rests at center of tabletop.",
            "action": "Hold one steady hero tabletop frame matching Anchor #1, then hold still.",
            "end": "Item rests steadily on tabletop.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
    ],
    "home_safe": _make_safe_tilt_specs(
        "Home item",
        "surface finish, thickness, and sturdy joints",
        "Quiet natural indoor room tone and light tabletop handling only.",
        "Mình nghiêng nhẹ xem kỹ chất liệu và chi tiết nhé.",
    ),
    "tech_lid": [
        {
            "start": "Closed tech case or accessory rests steadily on the desk.",
            "action": "Tilt the closed case slowly over the desk to show matte finish and compact shape clearly, set it back flat, and hold still for a beat.",
            "end": "Closed tech case rests flat on the desk.",
            "sfx": "Quiet natural indoor room tone only (keep case closed, no snap sound).",
            "forbidden": "Keep case closed in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: closed tech case rests flat on the desk.",
            "action": "Steadying the case base with the left hand on the desk, open the existing lid once cleanly with the right thumb, then hold still for a beat.",
            "end": "Same tech case rests steadily on the desk with its lid opened once.",
            "sfx": "Single clean lid open sound once, quiet desk room tone.",
            "forbidden": "Keep lid open cleanly without unverified light effects, max 2 hands",
        },
        {
            "start": "Continue from Scene 2 end pose: opened tech case rests steadily on the desk.",
            "action": "Keep the lid open on the desk and tilt the case slightly once under identical desk lighting for close-up clarity, then hold still for a beat.",
            "end": "Same opened tech case resting steadily on the desk.",
            "sfx": "Quiet natural indoor room tone only (no repeated lid snaps).",
            "forbidden": "Do not re-open from closed, do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: opened tech case rests steadily on the desk.",
            "action": "Hold a gentle quarter-turn over the desk to show edge details cleanly, then hold still for a beat.",
            "end": "Consistent color and scale matching Anchor #1.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: tech item rests cleanly at center of desk.",
            "action": "Hold one steady POV desk frame matching Anchor #1, then hold still.",
            "end": "True-to-life finish matching Anchor #1.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
    ],
    "tech_button": [
        {
            "start": "Unpowered tech accessory rests steadily on the desk.",
            "action": "Tilt the accessory slowly over the desk to show finish, ports, and existing button clearly, set it back flat, and hold still for a beat.",
            "end": "Tech accessory rests flat on the desk with right fingertip near the existing button.",
            "sfx": "Quiet natural indoor room tone and subtle desk handling only.",
            "forbidden": "Do not press or power on in Scene 1, max 2 hands",
        },
        {
            "start": "Continue from Scene 1 end pose: tech accessory rests steadily on the desk.",
            "action": "Steadying the unit with the left hand on the desk, press the existing button once cleanly, release, and hold still for a beat.",
            "end": "Same tech accessory rests cleanly on the desk after one single button press.",
            "sfx": "Single crisp tactile button click once, quiet desk room tone.",
            "forbidden": "Show single button click cleanly, max 2 hands",
        },
        {
            "start": "Continue from Scene 2 end pose: same tech accessory rests steadily on the desk.",
            "action": "Tilt the resting unit gently once under identical desk lighting to show build detail closely, then hold still for a beat.",
            "end": "Consistent finish matching Scene 1 unit on desk.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not press repeatedly or point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 3 end pose: tech accessory rests on the desk.",
            "action": "Hold a gentle quarter-turn to keep ports or logo crisp, then hold still for a beat.",
            "end": "Consistent color and scale matching Anchor #1.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
        {
            "start": "Continue from Scene 4 end pose: tech accessory sits cleanly on the desk.",
            "action": "Hold one steady hero desk frame matching Anchor #1, then hold still.",
            "end": "True-to-life finish matching Anchor #1.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "Do not point at cart, max 2 hands",
        },
    ],
    "tech_safe": _make_safe_tilt_specs(
        "Tech accessory",
        "surface finish, frame edges, and physical details",
        "Quiet natural indoor room tone and subtle desk handling only.",
        "Mình nghiêng nhẹ xem kỹ chất liệu và chi tiết nhé.",
    ),
    "general_safe": _make_safe_tilt_specs(
        "Product",
        "packaging, surface texture, and printed label",
        "Quiet natural indoor room tone and light tabletop handling only.",
        "Mình nghiêng nhẹ xem kỹ chi tiết sản phẩm nhé.",
    ),
}


# Exact motion text saved by earlier Flow plans. Keep their original validation
# lock, but update the default movement in copies without rewriting the project.
_OLD_WAND_STROKE = (
    "Touch the tip to bare skin near the wrist. Drag it 2 cm toward the knuckles "
    "in one pass. Color appears only behind the moving tip on contact."
)
_OLD_WAND_LIFT = "Lift straight off the skin and move right, away from the hand."

_HISTORICAL_WAND_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    (
        "just above the bare skin near the wrist.",
        "just above the bare skin on the center of the back of the left hand (mid-hand, well below the knuckles).",
    ),
    (
        "One narrow 2 cm stripe runs toward the knuckles on the back of the hand near the wrist.",
        "One narrow 2 cm stripe sits on the center of the back of the left hand (mid-hand, well below the knuckles).",
    ),
    (
        "Lower the flat tip to bare skin near the wrist at ",
        "Lower the flat tip to bare skin on the center of the back of the left hand (mid-hand, well below the knuckles) at ",
    ),
    (
        "Glide once 2 cm toward the knuckles in ",
        "Glide once 2 cm across the center of the back of the hand in ",
    ),
)


def _upgrade_historical_wand_defaults(text: str) -> str:
    """Upgrade exact historical liquid-wand default phrases in-memory without altering custom edits or loosening locks."""
    out = text
    for old_phrase, new_phrase in _HISTORICAL_WAND_REPLACEMENTS:
        if old_phrase in out:
            out = out.replace(old_phrase, new_phrase)
    return out


def resolve_scene_action_specs(
    category: str,
    product_name: str = "",
    props_text: str = "",
    workflow_mode: str = "ingredients_voice_ref",
    packaging_details: str = "",
    clip_duration_sec: int = 8,
    reference_assets: list[dict[str, str]] | None = None,
) -> list[dict[str, Any]]:
    """Single source of truth returning synchronized 5-scene specs (Start, Move, End, SFX, Keep) matched to physical structure."""
    structure = detect_product_structure(category, product_name, props_text, packaging_details)
    dur = max(4, min(10, int(clip_duration_sec or 8)))

    if structure == "makeup_liquid_wand":
        is_ftv = workflow_mode == "frames_to_video"
        ing_tube_setup = (
            "One uncapped lip tube stands upright and still on the upper-left tabletop throughout, "
            "clear of both hands and the wand path. Its open neck is visible and its label faces the camera. "
            "Match the tube and cap to the reference. The only cap is the wand handle in the right hand."
        )
        ing_wand_tip = (
            "The lip wand has a small, slightly flattened oval doe-foot tip with a smooth, fine velvet surface "
            "and a soft rounded edge. Its shape stays constant as it turns, free of ridges, teeth or spiral bristles."
        )
        ing_ref_note = f"{ing_tube_setup} {ing_wand_tip}"
        # This role can also be a swatch. Only borrow geometry that is visible.
        use_wand_detail = (
            not is_ftv and reference_assets is not None and len(reference_assets) == 2
            and reference_assets[1].get("role") == "texture_inside"
        )
        tip = "smooth oval doe-foot tip"
        if use_wand_detail:
            tip = "velvet lip tip"
            ing_ref_note = (
                "Two views of ONE product. Image #1 (closed) alone sets packaging color, finish, scale, cap and logo. "
                "Use Image #2 only for visible details of the hollow threaded neck, wand and tip. "
                "Ignore its colors and both photos' hands, poses, clothing and backgrounds. "
                "One open tube stands fixed at upper left, label facing camera, clear of the wand. "
                "The right hand holds the only cap, permanently attached to the wand. "
                "Match the tip in #2 where visible: elongated, slightly flat, tapering to a soft point. Fine velvet, no spiral bristles."
            )
        scene1: dict[str, Any] = {
            "sfx": ("Soft single cap unscrew and smooth wand pull once, quiet natural room tone."
                    if is_ftv else "Quiet room tone only. No cap click or opening sound."),
            "forbidden": "One cap attached to the wand, max 2 hands",
            "use_photo_reference_note": (
                "Use the photo for packaging, color, and logo details only. Only the tube carries the logo from the photo."
                if is_ftv else ing_ref_note
            ),
        }
        # Share the actual poses and upper-left uncapped tube layout across all
        # 3 scenes so both join points stay aligned even when copied singly.
        ready = (
            "Left hand palm down, nails visible, fingers up-frame. "
            "The back of the hand is clean and completely unmarked. "
            "Right hand grips the attached cap. Loaded wand tip hovers "
            "just above the bare skin on the center of the back of the left hand (mid-hand, well below the knuckles)."
        )
        result = (
            "Left hand palm down, fingers up-frame. One narrow 2 cm stripe sits "
            "on the center of the back of the left hand (mid-hand, well below the knuckles). "
            "Wand held still at frame right, off the skin."
        )
        parked = "The open tube stays upright in the upper left, beyond the wand path. "
        ing_parked = "Uncapped tube upright at upper left. "
        framing = parked if is_ftv else ing_parked
        scene1["end"] = framing + ready
        scene1["action"] = (
            "Unscrew and lift the single cap-wand smoothly from the tube. Leave the tube standing, "
            "rest the left hand palm down and bring the tip just above the bare skin."
            if is_ftv else
            f"Show the {tip} loaded with product, then move it directly over the bare left hand without touching it. "
            "Keep the wand clear of the open tube neck and leave the tube still at upper left."
        )
        scene1["start"] = (
            "Closed tube stands upright on the tabletop matching the first-frame photo at upper left, left hand steadying the base and right hand gripping its cap."
            if is_ftv else
            "From the first frame, the uncapped lip tube stands upright and still at upper left, clear of both hands and the wand path. "
            f"The right hand holds the wand by its cap handle, showing the {tip}. "
            "The clean left hand rests palm down in the center."
        )
        scene1["intro_vi"] = "Mình mở ra xem đầu cọ nhé." if is_ftv else "Mình thử màu son này trên tay nhé."
        times = (0, round(dur * .375, 1), dur / 2, round(dur * .8125, 1), dur)
        ranges = tuple(f"{a:g}–{b:g}s" for a, b in zip(times, times[1:]))
        contact = round(dur / 8, 1)
        away = "" if is_ftv else " Do not return the wand to the tube neck."
        moves = (
            f"Left hand still. Lower the flat tip to bare skin on the center of the back of the left hand (mid-hand, well below the knuckles) at {contact:g}s. "
            f"Glide once 2 cm across the center of the back of the hand in {times[1] - contact:g}s. "
            "One stripe grows only where the tip has touched. Skin ahead stays bare.",
            "Lift straight up. The stripe stops growing at lift-off. Then move right." + away,
            "Hold the wand at frame right.",
            "Hold this pose in silence.",
        )
        scene2 = {
            "start": "Continue directly from Scene 1 end pose: " + framing + ready,
            "action": " ".join(f"{t} {m}" for t, m in zip(ranges, moves)),
            "end": result if is_ftv else (framing + result),
            "sfx": "Quiet room tone only. No cap click or added effects.",
            "forbidden": (
                "One continuous take, only the tip touches skin, max 2 hands"
                if is_ftv else
                "One continuous take, only the tip touches skin, never return wand to tube neck, max 2 hands"
            ),
            "beat_moves": moves,
            "previous_contact_moves": (_OLD_WAND_STROKE, _OLD_WAND_LIFT + away),
            "timed_beats": True,
            "beat_ranges": ranges,
            "default_dialogue_s2_beats": (
                "Mình quẹt nhẹ một nét thôi." if dur >= 7 else "Một nét thôi.",
                "Một lớp trên tay mình đây." if dur >= 7 else "Đây này.",
            ),
        }
        scene3 = {
            "start": "Continue directly from Scene 2 end pose: " + framing + result,
            "action": "Tilt the left hand slightly toward the light once. Keep the stripe unchanged "
                      "in color, length, position and edges. Hold the wand motionless at frame right.",
            "end": (
                "Hold the slight tilt. One unchanged stripe visible, wand still at frame right."
                if is_ftv else
                "Hold the slight tilt. Tube stays still at upper left, one unchanged stripe visible, wand still at frame right."
            ),
            "sfx": "Quiet room tone only. No cap click or second swatch sound.",
            "forbidden": "No blending, do not point at cart, max 2 hands",
        }
        if use_wand_detail:
            for shot in (scene1, scene2, scene3):
                shot["use_wand_detail"] = True
        for shot in (scene2, scene3):
            shot["use_photo_reference_note"] = (
                "Only the tube carries the logo from the photo." if is_ftv else ing_ref_note
            )

        scene4 = {
            "start": "Continue directly from Scene 3 end pose: untouched open tube, side-held wand, and tested left hand stay steady over the tabletop.",
            "action": "Hold a clean slightly closer angle on the back of the tested hand beside the open tube label, then hold still for a beat.",
            "end": "Tube label and finished swatch stay aligned and crisp.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "No second cap, no pointing at cart, max 2 hands",
        }
        scene5 = {
            "start": "Continue directly from Scene 4 end pose: open tube, steady side wand, and tested left hand sit in frame.",
            "action": "Hold one steady POV tabletop hero frame showing the tube packaging and finished swatch side by side, then hold still.",
            "end": "Open tube, side wand, and tested swatch remain completely steady.",
            "sfx": "Quiet natural indoor room tone only.",
            "forbidden": "No third hand, no pointing at cart, max 2 hands",
        }
        return [dict(s) for s in (scene1, scene2, scene3, scene4, scene5)]

    template = _STRUCTURE_SCENE_TEMPLATES.get(structure, _STRUCTURE_SCENE_TEMPLATES["general_safe"])
    shots = [dict(s) for s in template]
    # Never describe an unverified benefit while the camera shows a mechanical action.
    demo_lines = {
        "beauty_dispenser": "Mình lấy một chút ra tay nhé.",
        "food_pack": "Mình mở gói nhé.",
        "fashion_bag_zipper": "Mình mở ngăn chính nhé.",
        "home_button": "Mình bấm thử nút này nhé.",
        "tech_button": "Mình bấm thử nút này nhé.",
        "tech_lid": "Mình mở hộp nhé.",
    }
    if structure in demo_lines:
        shots[1]["default_dialogue_s2"] = demo_lines[structure]
    return shots


_CATEGORY_DEFAULT_FIXTURES: dict[str, tuple[str, str]] = {
    "makeup": ("Son Kem Bùn", "son kem"),
    "beauty": ("Sữa Rửa Mặt", "tuýp kem"),
    "food": ("Bánh Trung Thu", "gói bánh"),
    "fashion": ("Túi Đeo Chéo", "khóa kéo"),
    "home": ("Máy Xay Mini", "bấm nút"),
    "tech": ("Tai Nghe Bluetooth", "hộp sạc mở nắp"),
    "general": ("Sản Phẩm Mẫu", ""),
}

SCENE_PROGRESSIONS: dict[str, list[dict[str, str]]] = {}
for _cat_key, (_def_name, _def_props) in _CATEGORY_DEFAULT_FIXTURES.items():
    _specs = resolve_scene_action_specs(_cat_key, _def_name, _def_props)
    SCENE_PROGRESSIONS[_cat_key] = [
        {
            "start": s["start"],
            "action": s["action"],
            "end": s["end"],
            "forbidden": s["forbidden"],
        }
        for s in _specs
    ]
    if _cat_key in CATEGORIES:
        CATEGORIES[_cat_key]["actions"] = [
            f"Hands-only POV (two hands only): Start={s['start']} Move={s['action']} End={s['end']}"
            for s in _specs
        ]
        CATEGORIES[_cat_key]["sfx_cues"] = [s["sfx"] for s in _specs]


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
    props_text: str = "",
    clip_duration_sec: int = 8,
    saved_progressions: list[dict[str, str]] | None = None,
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
    specs = resolve_scene_action_specs(
        category=category,
        product_name=product_name,
        props_text=props_text,
        workflow_mode=p["effective_workflow_mode"],
        packaging_details=p["packaging_details"],
        reference_assets=p.get("reference_assets"),
        clip_duration_sec=clip_duration_sec,
    )
    prog = specs[min(max(scene_index, 1), len(specs)) - 1]
    # Validate the saved opening against its original lock after a change of photos.
    if (scene_index == 1 and specs[1].get("timed_beats") and p["effective_workflow_mode"] != "frames_to_video"
            and isinstance(saved_progressions, list) and saved_progressions
            and isinstance(saved_progressions[0], dict)):
        current_tip, prior_tip = "velvet lip tip", "smooth oval doe-foot tip"
        if not specs[0].get("use_wand_detail"):
            current_tip, prior_tip = prior_tip, current_tip
        previous = {k: prog[k].replace(current_tip, prior_tip) for k in ("start", "action", "end", "forbidden")}
        if all(saved_progressions[0].get(k) == v for k, v in previous.items()):
            prog = previous
    if (scene_index == 2 and prog.get("previous_contact_moves")
            and isinstance(saved_progressions, list) and len(saved_progressions) >= 2
            and isinstance(saved_progressions[1], dict)):
        old_action = prog["action"]
        for new, old in zip(prog["beat_moves"], prog["previous_contact_moves"]):
            old_action = old_action.replace(new, old, 1)
        if saved_progressions[1].get("action") == old_action:
            prog = {**prog, "action": old_action}
    # Older saved wand plans must still be editable and exportable. Check
    # their original state verbatim, while rebuilding all identity/voice locks.
    if (specs[1].get("timed_beats") and isinstance(saved_progressions, list)
            and len(saved_progressions) >= max(2, scene_index) and scene_index in (1, 2, 3)
            and isinstance(saved_progressions[1], dict)
            and "single-cap wand" in str(saved_progressions[1].get("start", ""))):
        old = saved_progressions[scene_index - 1]
        if isinstance(old, dict) and all(old.get(k) for k in ("start", "action", "end", "forbidden")):
            prog = old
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
        f"[State: START={prog['start']} -> ONCE={prog['action']} -> END={prog['end']} | KEEP: {prog['forbidden']}]"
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
    scene_spec: dict[str, Any] | None = None,
    scene2_beat_lines: tuple[str, str] | None = None,
) -> str:
    voice_key, voice_cfg = get_voice_profile(voice_style)
    effective_voice_lock = voice_lock_en or str(voice_cfg["voice_lock_en"])
    has_speech = bool(voice_cfg.get("has_speech", voice_key != "no_speech"))
    orient = "Vertical 9:16" if aspect_ratio == "9:16" else ("Horizontal 16:9" if aspect_ratio == "16:9" else "Square 1:1")
    spec = scene_spec or {}
    effective_sfx = str(spec.get("sfx") or sfx_cue)
    photo_note = f" {spec['use_photo_reference_note']}" if spec.get("use_photo_reference_note") else ""
    subject_line = f"Subject: {product_name}.{photo_note}"
    continuity_part = f"{continuity_lock_en} " if continuity_lock_en else ""
    consistency_line = (
        "CONSISTENCY LOCK: Keep camera angle, lighting, background, sleeves, colors, scale, and label placement fixed; "
        "every released item rests on a solid surface with real hand contact."
    )

    if spec.get("timed_beats"):
        b1, b2 = scene2_beat_lines or spec["default_dialogue_s2_beats"]
        moves = list(spec["beat_moves"])
        if has_speech:
            moves[0] = f"Say “{b1}” {moves[0]}"
            moves[2] += f" With the finished swatch visible, say “{b2}”"
            audio_tail = f"{effective_voice_lock} Voice delivery: {voice_prompt}."
        else:
            audio_tail = f"{effective_voice_lock} No spoken dialogue."
        timeline_block = "\n".join(f"{t}: {m}" for t, m in zip(spec["beat_ranges"], moves))
        return (
            f"[{flow_model_label} | {aspect_ratio} | {clip_duration_sec}s] "
            f"{orient} strictly hands-only first-person POV video (max 2 hands total of same reviewer, simple sleeves, no human face) in {setting_prompt}. "
            f"{layout_lock_en} {continuity_part}"
            f"{consistency_line} "
            f"{subject_line} {use_ref_note}\n"
            f"Start: {spec['start']}\n"
            f"{timeline_block}\n"
            f"End: {spec['end']}\n"
            f"Audio: {effective_sfx} {audio_tail}"
        )

    if has_speech and spoken_line_vi:
        speech_part = f'{effective_voice_lock} Dialogue ({voice_prompt}, finish at least 1s before clip ends): "{spoken_line_vi}"'
    else:
        speech_part = f"{effective_voice_lock} No spoken dialogue."

    action_block = (
        f"Start: {spec['start']} Move: {spec['action']} End: {spec['end']}"
        if spec
        else f"Action: {action_en}."
    )
    return (
        f"[{flow_model_label} | {aspect_ratio} | {clip_duration_sec}s] "
        f"{orient} strictly hands-only first-person POV video (max 2 hands total of same reviewer, simple sleeves, no human face) in {setting_prompt}. "
        f"{layout_lock_en} {continuity_part}"
        f"{consistency_line} "
        f"{subject_line} {use_ref_note} "
        f"{action_block} "
        f"Audio: {effective_sfx} {speech_part}"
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


def build_compact_flow_copy_prompt(
    proj: dict[str, Any],
    sc: dict[str, Any],
    cont_profile: dict[str, Any] | None = None,
) -> str:
    """Format a deduplicated, concise Flow prompt for clipboard copy and TXT export without altering stored internal data."""
    eff_cat = _detect_effective_category(
        str(proj.get("category") or "general"),
        str(proj.get("name") or ""),
        str(proj.get("props_text") or ""),
    )
    active_key, voice_cfg = get_voice_profile(proj.get("voice_style"))
    has_speech = bool(voice_cfg.get("has_speech", active_key != "no_speech"))
    pov_key = str(proj.get("pov_setting") or "auto")
    pov_cfg = POV_SETTINGS.get(pov_key, POV_SETTINGS["auto"])
    cp = cont_profile or normalize_continuity_profile(
        proj.get("continuity_profile"),
        product_name=str(proj.get("name") or ""),
        pov_setting=pov_key,
        voice_style=active_key,
        flow_model=str(proj.get("flow_model") or "omni_flash"),
        product_images=list(proj.get("product_images") or []),
    )
    aspect_ratio = str(proj.get("aspect_ratio") or "9:16")
    orient = "Vertical 9:16" if aspect_ratio == "9:16" else ("Horizontal 16:9" if aspect_ratio == "16:9" else "Square 1:1")
    clip_dur = int(sc.get("duration_sec") or proj.get("clip_duration_sec") or 8)
    sc_idx = int(sc.get("scene_index") or 1)

    specs = resolve_scene_action_specs(
        category=eff_cat,
        product_name=str(proj.get("name") or ""),
        props_text=str(proj.get("props_text") or ""),
        workflow_mode=str(cp.get("effective_workflow_mode") or "prompt_only_ingredients"),
        packaging_details=str(cp.get("packaging_details") or ""),
        reference_assets=cp.get("reference_assets"),
        clip_duration_sec=clip_dur,
    )
    spec = specs[min(max(sc_idx, 1), len(specs)) - 1]

    if pov_key == "auto":
        setting_desc = pov_cfg["prompt_en"].strip().rstrip(".")
    else:
        setting_desc = re.sub(r"^FIXED\s+LAYOUT\s+LOCK\s*\([^)]*\):\s*", "", pov_cfg.get("layout_lock_en", ""), flags=re.IGNORECASE).strip().rstrip(".")
        if not setting_desc:
            setting_desc = pov_cfg["prompt_en"].strip().rstrip(".")

    product_name = str(proj.get("name") or "").strip()
    detail_bits = [
        str(cp.get(k) or "").strip()
        for k in ("variant_shade", "packaging_details", "label_logo_text", "dimensions_scale")
        if str(cp.get(k) or "").strip()
    ]
    prod_str = product_name + (f" ({'; '.join(detail_bits)})" if detail_bits else "")
    photo_note = str(spec.get("use_photo_reference_note") or "Use the reference photo for product packaging, color, and label.").strip()
    hand_text = str(cp.get("hand_style") or "").strip() or "max 2 hands of same reviewer, no human face, natural short unpolished nails, same simple sleeves"

    wand_tip_lock = (
        "The lip wand has an elongated, slightly flattened doe-foot tip with a smooth, fine velvet surface "
        "and a soft beveled edge, completely smooth and uniform. "
        "The only cap is permanently attached to the wand in the right hand from the first frame, "
        "with no spare cap on the tabletop."
    )

    raw_pf = str(sc.get("prompt_flow") or "")
    is_ftv = str(cp.get("effective_workflow_mode") or "") == "frames_to_video"
    is_liquid_wand = detect_product_structure(
        eff_cat, product_name, str(proj.get("props_text") or ""), str(cp.get("packaging_details") or "")
    ) == "makeup_liquid_wand"
    has_img2 = len(list(proj.get("product_images") or [])) >= 2
    if is_liquid_wand:
        hand_text = re.sub(r",?\s*no human face\b", "", hand_text, flags=re.IGNORECASE).strip(", ")
        if "bottom edge" not in hand_text.lower():
            hand_text = f"{hand_text}, entering from the bottom edge"
    observation = re.search(r"^Photo details: ([^\n]{1,240})$", raw_pf, re.MULTILINE)
    if is_liquid_wand and not is_ftv:
        obs_prefix = (observation.group(0).rstrip(". ") + ". ") if observation else ""
        img_ref = (
            "Match body and color to image #1 and applicator geometry to #2."
            if has_img2
            else "Match body, color, cap, and label to image #1."
        )
        photo_note = (
            f"{obs_prefix}One uncapped lip tube stands upright and still on the upper-left tabletop throughout, "
            "clear of both hands and the wand path. Its open neck is visible and its label faces the camera. "
            f"{wand_tip_lock} {img_ref}"
        )
    elif is_liquid_wand and is_ftv:
        obs_prefix = (observation.group(0).rstrip(". ") + ". ") if observation else ""
        ftv_tip = (
            "When visible after opening, the lip wand has an elongated, slightly flattened doe-foot tip with a smooth, "
            "fine velvet surface and a soft beveled edge, completely smooth and uniform; the single cap stays attached "
            "to the wand with no spare cap."
        )
        photo_note = f"{obs_prefix}{photo_note.rstrip('. ')}. {ftv_tip}"
    elif observation:
        photo_note = observation.group(0).rstrip(". ") + ". " + photo_note
    body_for_parse = re.sub(
        r"CONTINUITY\s+LOCK\s*\([^)]*\):.*?(?=CONSISTENCY\s+LOCK:|$)",
        " ",
        raw_pf,
        flags=re.IGNORECASE | re.DOTALL,
    )
    timed_lines = [
        ln.strip()
        for ln in raw_pf.splitlines()
        if re.match(r"^\d+(?:\.\d+)?[–-]\d+(?:\.\d+)?s:\s*.+$", ln.strip())
    ]

    is_ftv = str(cp.get("effective_workflow_mode") or "") == "frames_to_video"

    def _clean_ingredients_start(raw_s: str) -> str:
        if is_ftv:
            return raw_s
        cleaned = re.sub(
            r"^Continue(?:\s+directly)?\s+from\s+Scene\s+\d+\s+end\s+pose:\s*",
            "",
            raw_s.strip(),
            flags=re.IGNORECASE,
        ).strip()
        if cleaned:
            cleaned = cleaned[0].upper() + cleaned[1:]
        return cleaned or raw_s

    if spec.get("previous_contact_moves") and len(timed_lines) == len(spec["beat_moves"]):
        # Match the old default pair exactly. Keep custom actions, timing and speech intact.
        stroke, lift = spec["previous_contact_moves"]
        t0, t1 = spec["beat_ranges"][:2]
        prefix = timed_lines[0].removesuffix(stroke)
        if (timed_lines[0].endswith(stroke)
                and re.fullmatch(re.escape(t0) + r': (?:Say [“"][^”"]+[”"] )?', prefix)
                and timed_lines[1] == f"{t1}: {lift}"):
            timed_lines[0] = prefix + spec["beat_moves"][0]
            timed_lines[1] = f"{t1}: {spec['beat_moves'][1]}"

    if timed_lines:
        timed_lines = [_upgrade_historical_wand_defaults(ln) for ln in timed_lines]
        m_start = re.search(r"(?:^|\n)Start:\s*(.+)$", body_for_parse, flags=re.MULTILINE)
        m_end = re.search(r"(?:^|\n)End:\s*(.+)$", body_for_parse, flags=re.MULTILINE)
        start_text = _upgrade_historical_wand_defaults(
            _clean_ingredients_start((m_start.group(1).strip() if m_start else spec["start"]).strip())
        )
        end_text = _upgrade_historical_wand_defaults((m_end.group(1).strip() if m_end else spec["end"]).strip())
        seq_lines = [f"Start: {start_text}", *timed_lines, f"End: {end_text}"]
    else:
        m_start = re.search(r"\bStart:\s*(.+?)(?=\s+Move:\s*|\s+End:\s*|\n|$)", body_for_parse, flags=re.DOTALL)
        m_move = re.search(r"\bMove:\s*(.+?)(?=\s+End:\s*|\n|$)", body_for_parse, flags=re.DOTALL)
        m_end = re.search(r"\bEnd:\s*(.+?)(?=\s+Audio:\s*|\n|$)", body_for_parse, flags=re.DOTALL)
        start_text = _upgrade_historical_wand_defaults(
            _clean_ingredients_start((m_start.group(1).strip() if m_start else spec["start"]).strip())
        )
        move_text = _upgrade_historical_wand_defaults((m_move.group(1).strip() if m_move else spec["action"]).strip())
        end_text = _upgrade_historical_wand_defaults((m_end.group(1).strip() if m_end else spec["end"]).strip())
        if sc_idx >= 3 and "point at cart" not in move_text.lower():
            move_text = f"{move_text.rstrip('.')}." + " Do not point at cart."
        seq_lines = [f"Start: {start_text}", f"Action: {move_text}", f"End: {end_text}"]

    sfx_text = str(spec.get("sfx") or "").strip()
    if has_speech:
        vref_tag = (
            f" (@{cp['voice_ref_name']})"
            if cp.get("voice_ref_effective") and cp.get("voice_ref_name")
            else ""
        )
        voice_desc = str(voice_cfg["flow_prompt"]).strip().rstrip(".")
        voice_desc += _delivery_hint(active_key, len(proj.get("scenes") or []), sc_idx)
        if timed_lines and _extract_dialogue_line("\n".join(timed_lines)):
            audio_line = f"Audio: {sfx_text} Voice{vref_tag}: {voice_desc}."
        else:
            live_dialogue = _extract_dialogue_line(raw_pf)
            say_part = f' Say: “{live_dialogue}” (finish at least 1s before clip ends).' if live_dialogue else ""
            audio_line = f"Audio: {sfx_text} Voice{vref_tag}: {voice_desc}.{say_part}"
    else:
        audio_line = f"Audio: {sfx_text} AUDIO LOCK (STRICT NO-SPEECH): No spoken dialogue."

    if has_speech:
        audio_line += " One speaker. Each line once. No echo or background voices. Strictly silent after speech ends; zero breathing, zero vocalization, zero groaning or background murmur."
        if timed_lines:
            audio_line += " Only room tone in gaps."

    visual = "Keep packaging, color, scale, and label matched to the photo."
    if is_liquid_wand:
        if is_ftv and sc_idx == 1:
            visual = (
                "High-angle downward POV filling the frame with the tabletop, tilted slightly so the upright "
                "tube label stays clearly visible; only hands and product are in frame."
            )
        else:
            visual = (
                "High-angle downward POV filling the frame with the tabletop, tilted slightly so the upright "
                "label and open neck stay visible; only hands and product are in frame."
            )
    if spec.get("use_wand_detail"):
        # Only adapt the old default text. Keep custom directions verbatim.
        if sc_idx == 1:
            for idx, key in enumerate(("start", "action")):
                old_default = spec[key].replace("velvet lip tip", "smooth oval doe-foot tip")
                if seq_lines[idx].partition(": ")[2] == old_default:
                    seq_lines[idx] = seq_lines[idx].partition(": ")[0] + ": " + spec[key]
    elif spec.get("detail_crop"):
        visual = "Match skin tone and sleeves."
    lines = [
        f"{orient} hands-only first-person POV: {setting_desc}. Fixed camera angle and lighting. {visual}",
        f"Product: {prod_str}. {photo_note}",
        f"Hands: {hand_text}.",
        *seq_lines,
        audio_line,
    ]
    return "\n".join(ln for ln in lines if ln)


def adapt_copy_prompt_for_frame_continue(prompt_flow: str, scene_index: int) -> str:
    """Adapt an already-validated Copy prompt (Scenes 2+) for single-start-frame continuation without mutating saved data."""
    idx = int(scene_index or 1)
    if idx < 2 or not prompt_flow:
        return prompt_flow
    prev_idx = idx - 1
    out = prompt_flow
    frame_ref = (
        f"Continue directly from the single start frame extracted from the end of Scene {prev_idx}; "
        "keep the exact tube, single attached cap-wand, hands, and lighting from that start frame without re-opening the cap."
    )
    out = re.sub(
        r"Match body and color to image #1 and applicator geometry to #2\.",
        frame_ref,
        out,
    )
    out = re.sub(
        r"Match body, color, cap, and label to image #1\.",
        frame_ref,
        out,
    )
    if not re.search(r"(?m)^Start:\s*Continue(?:\s+directly)?\s+from\s+Scene\s+\d+\s+end\s+pose:", out, flags=re.IGNORECASE):
        out = re.sub(
            r"(?m)^Start:[ \t]*",
            f"Start: Continue directly from Scene {prev_idx} end pose: ",
            out,
            count=1,
        )
    return out


def validate_project_flow_prompts(
    proj: dict[str, Any],
    scene_id: str | None = None,
    frame_continue: bool = False,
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
            props_text=str(proj.get("props_text") or ""),
            clip_duration_sec=int(sc.get("duration_sec") or proj.get("clip_duration_sec") or 8),
            saved_progressions=script.get("scene_progressions"),
        )
        # Require continuity lock when project/script has continuity profile or lock already present
        raw_scene_pf = str(sc.get("prompt_flow") or "")
        req_cont = expected_cont_lock if ("continuity_profile" in script or "CONTINUITY LOCK" in raw_scene_pf) else ""
        chk = validate_flow_prompt_against_voice(
            prompt_flow=_upgrade_historical_wand_defaults(raw_scene_pf),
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
    if not errors:
        for idx_v, vs in enumerate(validated_scenes):
            compact_pf = build_compact_flow_copy_prompt(
                proj,
                target_scenes[idx_v],
                cont_profile=cont_profile,
            )
            if frame_continue and int(vs.get("scene_index") or 1) >= 2:
                compact_pf = adapt_copy_prompt_for_frame_continue(compact_pf, int(vs.get("scene_index") or 1))
            vs["prompt_flow"] = compact_pf
        if scene_id is not None and validated_scenes:
            target_prompt = validated_scenes[0]["prompt_flow"]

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
        "\n\n".join(f"=== {vs['role']} ===\n{vs['prompt_flow']}" for vs in validated_scenes)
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
    text = prompt_flow or ""
    m = re.search(r'Dialogue\b[^"\n]*:\s*"([^"]+)"', text, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()
    m2 = re.search(r'Dialogue\b[^“\n]*:\s*“([^”]+)”', text, flags=re.IGNORECASE)
    if m2:
        return m2.group(1).strip()
    say_matches = re.findall(r'\bSay\s+[“"]([^”"]+)[”"]', text, flags=re.IGNORECASE)
    return " ".join(x.strip() for x in say_matches if x.strip())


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
    """Replace Dialogue or timed Say quoted text inside prompt_flow cleanly without duplication."""
    text = prompt_flow or ""
    pat = re.compile(r'(Dialogue\b[^"\n]*:\s*)"([^"]+)"', flags=re.IGNORECASE)
    if pat.search(text):
        return pat.sub(rf'\1"{new_line}"', text, count=1)
    pat2 = re.compile(r'(Dialogue\b[^“\n]*:\s*)“([^”]+)”', flags=re.IGNORECASE)
    if pat2.search(text):
        return pat2.sub(rf'\1"{new_line}"', text, count=1)
    say_pat = re.compile(r'(\bSay\s+)([“"])([^”"]+)([”"])', flags=re.IGNORECASE)
    matches = list(say_pat.finditer(text))
    if matches:
        parts = [p.strip() for p in re.split(r'(?<=[.!?])\s+', (new_line or "").strip()) if p.strip()]
        b1 = parts[0] if parts else (new_line or "").strip()
        b2 = " ".join(parts[1:]).strip() if len(parts) > 1 else ""
        idx_counter = [0]

        def _sub_say(m: re.Match[str]) -> str:
            cur = idx_counter[0]
            idx_counter[0] += 1
            if cur == 0:
                return f"{m.group(1)}{m.group(2)}{b1}{m.group(4)}"
            if b2:
                return f"{m.group(1)}{m.group(2)}{b2}{m.group(4)}"
            return f"{m.group(1)}{m.group(2)}{b1}{m.group(4)}"

        if len(matches) >= 2 and not b2:
            out = say_pat.sub(_sub_say, text, count=1)
            out = re.sub(
                r'With the finished swatch visible,\s*say\s+[“"][^”"]+[”"]',
                "Keep the finished swatch clearly visible in silence.",
                out,
                count=1,
                flags=re.IGNORECASE,
            )
            return out
        return say_pat.sub(_sub_say, text)
    return f'{text.rstrip()} Dialogue ({voice_prompt}, finish at least 1s before clip ends): "{new_line}"'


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
        # The three wand shots share contact points and timed lines. A second
        # model rewriting one shot independently can reverse cause and effect.
        if sc.get("preserve_flow_sequence") and cand_flow != sc["prompt_flow"]:
            cand_flow = sc["prompt_flow"]
            notes.append(f"Cảnh {sc['scene_index']}: giữ nhịp thoại và động tác của chuỗi thử son.")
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
                f"{cand_flow.rstrip()} CONSISTENCY LOCK: Keep camera angle, lighting, background, sleeves, colors, scale, and label placement fixed; "
                f"every released item rests on a solid surface with real hand contact."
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
        if upd.get("caption_vi") is not None and not sc.get("preserve_flow_sequence"):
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


# Open on a detail the viewer can actually check in the next shot.
# Keep the wording deterministic so copying one scene never changes its neighbours.
def _delivery_hint(voice_key: str, count: int, index: int) -> str:
    if voice_key != "female_north" or count != 3:
        return ""
    return {
        1: ". Speak to one friend with gentle curiosity",
        2: ". Speak to one friend and let the action set the pace",
        3: ". Keep the same warmth and soften the invitation",
    }.get(index, "")


_REVIEW_LINES = {
    "makeup_stick_lip": ("Lúc chọn son, bạn có hay thử màu trên tay trước không?", "Mình nghiêng tay cho bạn nhìn rõ màu son hơn."),
    "makeup_compact": ("Dặm một lớp mỏng lên tay thì trông thế nào nhỉ?", "Bạn nhìn chỗ mình vừa dặm phấn này."),
    "beauty_dispenser": ("Chất bên trong đặc hay lỏng nhỉ? Để mình thử trên tay.", "Mình nghiêng tay một chút cho bạn nhìn rõ phần vừa lấy."),
    "food_pack": ("Bạn có tò mò bên trong gói này trông thế nào không?", "Bạn nhìn phần bên trong này."),
    "fashion_garment": ("Xem quần áo qua màn hình, khó nhất là hình dung chất vải, nhỉ?", "Bạn nhìn kỹ đường may ở mép vải này."),
    "fashion_bag_zipper": ("Nhìn bên ngoài thế này, bạn đoán ngăn chính rộng đến đâu?", "Mình nghiêng một chút cho bạn nhìn rõ đường may."),
    "home_button": ("Bạn nhìn chỗ đặt nút này. Để mình thử bấm một lần.", "Nhìn nghiêng sẽ dễ hình dung kích thước hơn."),
    "tech_button": ("Bạn nhìn chỗ đặt nút này nhé, mình sẽ bấm thử một lần.", "Mình nghiêng sang một bên cho bạn nhìn rõ hơn."),
    "home_lid": ("Bên trong trông thế nào nhỉ? Để mình mở ra nhé.", "Nhìn từ góc này sẽ rõ lòng bên trong hơn."),
    "tech_lid": ("Nhìn hộp đóng thế này, bạn đoán bên trong được xếp ra sao?", "Để mình nghiêng hộp cho bạn nhìn rõ bên trong."),
}


def _review_lines(structure: str, name: str, brand: str, shade: str) -> tuple[str, str]:
    if structure == "makeup_liquid_wand":
        # Ignore unrelated preset brands. Do not infer a shade from the packaging.
        brand = brand.strip()
        label = ""
        if (brand and brand.casefold() in name.casefold() and re.fullmatch(r"[\w -]+", brand)
                and _estimate_spoken_units_vi(brand) <= 4):
            label = brand
        if shade and _estimate_spoken_units_vi(shade) <= 4 and re.fullmatch(r"[\w -]+", shade):
            subject = f"Màu {shade}"
        else:
            subject = f"Son {label} này" if label else "Son này"
        return (f"{subject} lên tay có giống màu trên đầu cọ không nhỉ?",
                "Để mình nghiêng tay cho dễ nhìn. Ưng màu này thì xem trong giỏ nhé.")
    return _REVIEW_LINES.get(structure, (
        "Bạn nhìn tổng thể trước nhé. Mình xoay một chút cho dễ xem.",
        "Mình nghiêng nhẹ cho bạn nhìn rõ hơn.",
    ))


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
    resolved_specs = resolve_scene_action_specs(
        category=effective_category,
        product_name=product_name,
        props_text=raw_props,
        workflow_mode=norm_cont["effective_workflow_mode"],
        packaging_details=norm_cont.get("packaging_details", ""),
        reference_assets=norm_cont.get("reference_assets"),
        clip_duration_sec=clip_dur,
    )
    structure = detect_product_structure(
        effective_category,
        product_name,
        raw_props,
        norm_cont.get("packaging_details", ""),
    )
    spec2 = resolved_specs[1]
    s2_beats = spec2.get("default_dialogue_s2_beats")

    s1_cands = [
        cat_cfg["voice_lines"][0].format(**fmt_vars),
        cat_cfg["voice_lines_short"][0].format(**fmt_vars),
        f"Xem cận {product_name} nhé.",
        f"Xem cận mẫu {brand} đây nhé." if brand else "",
        "Xem cận sản phẩm trên tay nhé.",
        "Xem cận trên tay nhé.",
    ]
    if resolved_specs[0].get("intro_vi"):
        s1_cands = [resolved_specs[0]["intro_vi"], "Đầu cọ đây nhé."]
    s2_cands: list[str] = []
    if structure == "makeup_liquid_wand" and s2_beats:
        s2_cands = [f"{s2_beats[0]} {s2_beats[1]}"]
    elif spec2.get("default_dialogue_s2"):
        s2_cands = [
            str(spec2["default_dialogue_s2"]),
            "Xem kỹ hơn nhé.",
        ]
    else:
        if short_prop:
            s2_cands.append(f"{cat_cfg['voice_lines_short'][1].rstrip('.?!')} — {short_prop}.")
        s2_cands.extend(
            [
                cat_cfg["voice_lines"][1].format(**fmt_vars),
                cat_cfg["voice_lines_short"][1].format(**fmt_vars),
                "Mở xem thử chi tiết này nhé.",
                "Xem thử trên tay nhé.",
            ]
        )
    s3_cands: list[str] = []
    if s2_beats and price_vnd > 0:
        s3_cands.append(f"Giá khoảng {price_spoken}. Bạn xem ở giỏ hàng nhé.")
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
    if n_scenes == 3 and clip_dur >= 7 and norm_cont["effective_workflow_mode"] != "frames_to_video":
        opening, result = _review_lines(
            structure, product_name, brand_name or "", str(norm_cont.get("variant_shade") or "").strip()
        )
        s1_cands.insert(0, opening)
        if structure == "makeup_liquid_wand":
            if price_vnd > 0:
                # Shorten the invitation before dropping the price. Never round the spoken amount.
                s3_cands[:0] = [
                    f"Mình nghiêng tay cho dễ nhìn nha. Giá chỉ {price_spoken}. Ưng màu này thì xem trong giỏ nhé.",
                    f"Mình nghiêng tay nha. Giá chỉ {price_spoken}. Ưng màu này, xem giỏ nhé.",
                    f"Mình nghiêng tay nha. Giá chỉ {price_spoken}. Ưng thì xem giỏ nhé.",
                    f"Mình nghiêng tay nhé. Giá {price_spoken}. Xem giỏ nhé.",
                    f"Giá {price_spoken}. Xem trong giỏ nhé.",
                ]
            else:
                s3_cands[:0] = [result, "Mình nghiêng tay một chút. Bạn xem màu trong giỏ nhé."]
        else:
            cta = f"{price_spoken}, xem trong giỏ nhé." if price_vnd > 0 else "Mình để trong giỏ nhé."
            s3_cands.insert(0, f"{result} {cta}")
    if has_speech:
        all_lines = [
            _pick_complete_line(s1_cands, clip_dur, voice_key),
            (f"{s2_beats[0]} {s2_beats[1]}" if (structure == "makeup_liquid_wand" and s2_beats) else _pick_complete_line(s2_cands, clip_dur, voice_key)),
            _pick_complete_line(s3_cands, clip_dur, voice_key),
            _pick_complete_line(s4_cands, clip_dur, voice_key),
            _pick_complete_line(s5_cands, clip_dur, voice_key),
        ]
    else:
        all_lines = ["", "", "", "", ""]

    all_actions = [
        f"Hands-only POV (two hands only): Start={s['start']} Move={s['action']} End={s['end']}"
        for s in resolved_specs
    ]
    scene_sfx_cues = [s["sfx"] for s in resolved_specs]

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
            return f"FLOW WORKFLOW (Frames to Video): Use the clean extracted last frame of Scene {scene_idx_1based - 1} as Start Frame (do not attach product photo in place of Start Frame; Voice Reference OFF)."
        voice_clause = (
            f" + select @{norm_cont['voice_ref_name']} in Voices ONLY if your Flow account/model supports Voices and you selected that asset"
            if norm_cont["voice_ref_effective"]
            else " (Prompt-Only voice lock — Voice Reference OFF)"
        )
        if resolved_specs[scene_idx_1based - 1].get("use_wand_detail"):
            return (
                f"FLOW WORKFLOW (Ingredients): Attach both images in order: "
                f"#1 {primary_anchor_name}, #2 {detail_assets[0]['filename']}{voice_clause}."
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
            props_text=raw_props,
            clip_duration_sec=clip_dur,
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
            voice_prompt=str(voice_cfg["flow_prompt"]) + _delivery_hint(voice_key, n_scenes, i + 1),
            spoken_line_vi=all_lines[i],
            voice_style=voice_key,
            use_ref_note=_ref_note(i + 1),
            scene_index=i + 1,
            aspect_ratio=aspect_ratio,
            clip_duration_sec=clip_dur,
            flow_model_label=flow_cfg["prompt_note"],
            voice_lock_en=voice_lock_en,
            continuity_lock_en=cont_locks[i],
            scene_spec=resolved_specs[i],
            scene2_beat_lines=(s2_beats if (i == 1 and structure == "makeup_liquid_wand" and has_speech and s2_beats) else None),
        )
        for i in range(n_scenes)
    ]

    roles = [
        f"Cảnh 1 ({clip_dur}s POV): Giới thiệu sản phẩm & bố cục đầu",
        f"Cảnh 2 ({clip_dur}s POV): Thao tác thử chính nối tiếp (1 lần duy nhất)",
        f"Cảnh 3 ({clip_dur}s POV): Soi cận kết quả nối tiếp & dẫn giỏ hàng",
        f"Cảnh 4 ({clip_dur}s POV): Soi thêm góc cạnh rõ nét trên tay",
        f"Cảnh 5 ({clip_dur}s POV): Khung chốt cận sản phẩm & giỏ hàng góc trái",
    ]

    scene1_cap = _smart_trim_vi(raw_deal, 64) if raw_deal else _smart_trim_vi(f"{product_name} • Cận cảnh thực tế", 64)
    scene2_cap = _smart_trim_vi(short_prop or raw_props or all_lines[1] or f"Thử cận {product_name}", 62)
    if s2_beats:
        scene2_cap = "Một nét son trên mu bàn tay"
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
                    f"Hands-only POV {aspect_ratio}, {setting_cfg['prompt_en']}. {resolved_specs[idx]['start']}"
                    if resolved_specs[idx].get("detail_crop") else
                    f"Vertical {aspect_ratio} hands-only POV photo (no face visible, max 2 hands) for scene {idx + 1} of {product_name} "
                    f"in {setting_cfg['prompt_en']}, {layout_lock_en} {theme['props_default']}, sharp label"
                ),
                "prompt_video": all_actions[idx],
                "prompt_flow": flow_prompts[idx],
                "continuity_lock_en": cont_locks[idx],
                "preserve_flow_sequence": bool(s2_beats and idx < 3),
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

    prog_list = [
        {
            "start": s["start"],
            "action": s["action"],
            "end": s["end"],
            "forbidden": s["forbidden"],
        }
        for s in resolved_specs[:n_scenes]
    ]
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
