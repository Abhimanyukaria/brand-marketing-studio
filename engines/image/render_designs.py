"""Brand-neutral, mathematically centered 3-design image renderer (Designs 1, 2, 3)."""

import argparse
import os
import sys
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from engines.common.brand import load_brand_meta, load_palette, load_sku, load_tokens, resolve_hero_and_bgs
from engines.common.copy_schema import load_copy
from engines.common.fonts import get_font
from engines.common.layout import (
    IMAGE_ASPECTS,
    aspect_suffix,
    draw_centered_card,
    draw_centered_text,
    draw_check_badge,
    draw_cross_badge,
    fit_aspect_box,
    make_circular_badge_from_file,
    make_circular_crop,
    paste_centered,
    paste_centered_shadow,
)


DEFAULT_CROP_BOXES: List[Tuple[float, float, float, float]] = [
    (0.0, 0.0, 0.22, 0.22),
    (0.08, 0.28, 0.24, 0.44),
    (0.40, 0.80, 0.60, 0.98),
    (0.75, 0.0, 0.99, 0.22),
]


def _build_badges(sku_info: Dict, flatlay_bg: Image.Image, gold, size: int = 144) -> List[Image.Image]:
    badges: List[Image.Image] = []
    for p in sku_info.get("badges", [])[:4]:
        if os.path.exists(p):
            badges.append(make_circular_badge_from_file(Image.open(p).convert("RGBA"), size, gold, 4))
    sw, sh = flatlay_bg.size
    while len(badges) < 4:
        rx0, ry0, rx1, ry1 = DEFAULT_CROP_BOXES[len(badges)]
        box = (int(rx0 * sw), int(ry0 * sh), int(rx1 * sw), int(ry1 * sh))
        badges.append(make_circular_crop(flatlay_bg, box, size, gold, 4))
    return badges


def _scale_y(y_ref: float, h: int, ref_h: float = 1350.0) -> int:
    return int(round(y_ref * (h / ref_h)))


def render_design_1(
    w: int, h: int, pal: Dict, meta: Dict, copy: Dict,
    logo: Image.Image, bottle: Image.Image, studio_bg: Image.Image, badges: List[Image.Image]
) -> Image.Image:
    cx = w // 2
    bg_col = pal["bg"]
    card_col = pal["card"]
    seal_col = pal["seal_bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    white = pal["text"]

    d1 = Image.new("RGBA", (w, h), bg_col)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    max_r = min(w, h) // 2
    for r in range(max_r, 40, -10):
        a = int(75 * (1 - r / float(max_r)))
        gd.ellipse([cx - r, (h // 2) - r, cx + r, (h // 2) + r], fill=(gold[0], gold[1], gold[2], a))
    d1 = Image.alpha_composite(d1, glow)

    ped_h = int(h * 0.32)
    sbw, sbh = studio_bg.size
    pedestal_crop = studio_bg.crop((0, int(sbh * 0.68), sbw, sbh)).resize((w, ped_h), Image.LANCZOS)
    ped_mask = Image.new("L", (w, ped_h), 0)
    pmd = ImageDraw.Draw(ped_mask)
    for y in range(ped_h):
        pmd.line([(0, y), (w, y)], fill=int(min(255, (y / max(1.0, ped_h * 0.25)) * 255)))
    d1.paste(pedestal_crop, (0, h - ped_h), ped_mask)

    draw1 = ImageDraw.Draw(d1)
    draw1.rounded_rectangle([26, 26, w - 26, h - 26], radius=24, outline=gold, width=2)

    if h < 700:
        # Compact 1.91:1 landscape banner layout
        logo_sm = fit_aspect_box(logo, 96, 96)
        paste_centered_shadow(d1, logo_sm, 95, 95, (0, 4), 8, 120)
        b1 = fit_aspect_box(bottle, 220, int(h * 0.78))
        paste_centered_shadow(d1, b1, cx, int(h * 0.50), (0, 14), 18, 150)
        draw_centered_text(draw1, cx * 0.45, int(h * 0.38), copy["headline"], get_font(30, bold=True, serif=True), white)
        draw_centered_text(draw1, cx * 0.45, int(h * 0.48), copy["subhead"], get_font(18, bold="semi"), gold_light)
        for i, c_item in enumerate(copy["callouts"][:2]):
            cy_c = int(h * (0.64 + i * 0.16))
            draw_centered_card(draw1, cx * 0.45, cy_c, 260, 66, radius=14, fill=card_col, outline=gold)
            draw_centered_text(draw1, cx * 0.45, cy_c - 12, c_item["title"], get_font(17, bold=True), gold_light)
            draw_centered_text(draw1, cx * 0.45, cy_c + 14, c_item["benefit"], get_font(15), white)
        for i, c_item in enumerate(copy["callouts"][2:4]):
            cy_c = int(h * (0.34 + i * 0.24))
            draw_centered_card(draw1, w - cx * 0.45, cy_c, 260, 66, radius=14, fill=card_col, outline=gold)
            draw_centered_text(draw1, w - cx * 0.45, cy_c - 12, c_item["title"], get_font(17, bold=True), gold_light)
            draw_centered_text(draw1, w - cx * 0.45, cy_c + 14, c_item["benefit"], get_font(15), white)
        draw_centered_card(draw1, w - cx * 0.45, h - 85, 310, 56, radius=16, fill=seal_col, outline=gold, width=2)
        draw_centered_text(draw1, w - cx * 0.45, h - 85, meta["domain"], get_font(19, bold=True), gold_light)
        return d1

    logo_sm = fit_aspect_box(logo, 126, 126)
    paste_centered_shadow(d1, logo_sm, 125, _scale_y(115, h), (0, 6), 10, 120)
    title_size = 46 if len(copy["headline"]) <= 22 else 36
    draw_centered_text(draw1, cx + 45, _scale_y(92, h), copy["headline"], get_font(title_size, bold=True, serif=True), white)
    draw_centered_text(draw1, cx + 45, _scale_y(146, h), copy["subhead"], get_font(24, bold="semi"), gold_light)

    b1 = fit_aspect_box(bottle, int(w * 0.30), int(h * 0.72))
    paste_centered_shadow(d1, b1, cx, int(h * 0.52), (0, 20), 24, 160)

    left_cx = 190
    right_cx = w - 190
    y_positions = [
        (left_cx, 1, _scale_y(390, h), _scale_y(475, h), _scale_y(530, h)),
        (left_cx, 1, _scale_y(750, h), _scale_y(750, h), _scale_y(890, h)),
        (right_cx, -1, _scale_y(390, h), _scale_y(475, h), _scale_y(530, h)),
        (right_cx, -1, _scale_y(750, h), _scale_y(750, h), _scale_y(890, h)),
    ]
    for idx, (col_cx, dir_sign, badge_cy, ptr_y, card_cy) in enumerate(y_positions):
        paste_centered(d1, badges[idx], col_cx, badge_cy)
        line_start_x = col_cx + dir_sign * 76
        line_end_x = cx - dir_sign * 130
        draw1.line([(line_start_x, badge_cy), (line_end_x, ptr_y)], fill=gold, width=3)
        draw1.ellipse([line_end_x - 7, ptr_y - 7, line_end_x + 7, ptr_y + 7], fill=gold)
        draw_centered_card(draw1, col_cx, card_cy, 270, 90, radius=16, fill=card_col, outline=gold, width=2)
        draw_centered_text(draw1, col_cx, card_cy - 16, copy["callouts"][idx]["title"], get_font(22, bold=True), gold_light)
        draw_centered_text(draw1, col_cx, card_cy + 18, copy["callouts"][idx]["benefit"], get_font(19), white)

    footer_txt = f"{copy['cta']}   •   {meta['domain']}" if meta["domain"] else copy["cta"]
    foot_y = h - _scale_y(92, h) if h >= 1080 else h - 65
    draw_centered_card(draw1, cx, foot_y, int(w * 0.88), 78, radius=20, fill=seal_col, outline=gold, width=2)
    draw_centered_text(draw1, cx, foot_y, footer_txt, get_font(24, bold=True), gold_light)
    return d1


def render_design_2(
    w: int, h: int, pal: Dict, meta: Dict, copy: Dict,
    logo: Image.Image, bottle: Image.Image, flatlay_bg: Image.Image
) -> Image.Image:
    cx = w // 2
    bg_col = pal["bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    seal_col = pal["seal_bg"]
    white = pal["text"]
    danger = pal["danger"]
    danger_card = pal["danger_card"]

    bg2 = flatlay_bg.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(radius=8))
    overlay2 = Image.new("RGBA", (w, h), (242, 229, 208, 225))
    d2 = Image.alpha_composite(bg2, overlay2)
    draw2 = ImageDraw.Draw(d2)

    head_cy = _scale_y(132, h)
    draw_centered_card(draw2, cx, head_cy, int(w * 0.93), min(192, int(h * 0.16)), radius=24, fill=bg_col, outline=gold, width=3)
    logo_d2 = fit_aspect_box(logo, 132, 132)
    paste_centered(d2, logo_d2, 128, head_cy)
    draw_centered_text(draw2, cx + 55, head_cy - 36, copy.get("mistake_kicker", "THE #1 MISTAKE"), get_font(22, bold=True), gold)
    draw_centered_text(draw2, cx + 55, head_cy + 18, copy.get("mistake_headline", copy["headline"]), get_font(42, bold=True, serif=True), white)

    card_cy = int(h * 0.525)
    card_h = int(h * 0.62)
    pill_cy = card_cy - card_h // 2 + 65
    # Left Card
    draw_centered_card(draw2, 228, card_cy, 384, card_h, radius=24, fill=danger_card, outline=(210, 90, 80, 255), width=2)
    draw_centered_card(draw2, 228, pill_cy, 340, 70, radius=14, fill=danger, outline=danger, width=1)
    draw_centered_text(draw2, 228, pill_cy, copy.get("mistake_left_title", "REGULAR"), get_font(21, bold=True), white)

    bad_items = copy.get("mistake_left", [])[:4]
    step_y = max(90, (card_h - 170) // max(len(bad_items), 1))
    yy = pill_cy + 115
    for item in bad_items:
        draw_cross_badge(draw2, 84, yy, r=16, bg=danger, fg=white)
        draw2.text((118, yy), item, font=get_font(23, bold="semi"), fill=(255, 220, 215, 255), anchor="lm")
        yy += step_y

    # Middle Card
    draw_centered_card(draw2, 634, card_cy, 384, card_h, radius=24, fill=bg_col, outline=gold, width=3)
    draw_centered_card(draw2, 634, pill_cy, 340, 70, radius=14, fill=(34, 98, 62, 255), outline=gold, width=1)
    draw_centered_text(draw2, 634, pill_cy, copy.get("mistake_right_title", copy["headline"]), get_font(21, bold=True), gold_light)

    good_items = copy.get("mistake_right", [])[:4]
    yy = pill_cy + 115
    for item in good_items:
        draw_check_badge(draw2, 490, yy, r=16, outline=gold, fg=white)
        draw2.text((524, yy), item, font=get_font(23, bold=True), fill=white, anchor="lm")
        yy += step_y

    b2 = fit_aspect_box(bottle, 245, int(h * 0.64))
    paste_centered_shadow(d2, b2, 950, int(h * 0.53), (0, 18), 22, 155)

    foot_y = h - _scale_y(95, h) if h >= 1080 else h - 65
    footer_txt = f"{copy['headline']}   •   {meta['domain']}" if meta["domain"] else copy["headline"]
    draw_centered_card(draw2, cx, foot_y, int(w * 0.93), 92, radius=20, fill=seal_col, outline=gold, width=2)
    draw_centered_text(draw2, cx, foot_y, footer_txt, get_font(25, bold=True), gold)
    return d2


def render_design_3(
    w: int, h: int, pal: Dict, meta: Dict, copy: Dict,
    logo: Image.Image, studio_bg: Image.Image
) -> Image.Image:
    cx = w // 2
    bg_col = pal["bg"]
    card_col = pal["card"]
    seal_col = pal["seal_bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    white = pal["text"]

    d3 = Image.new("RGBA", (w, h), bg_col)
    sbw, sbh = studio_bg.size
    left_scene = studio_bg.crop((int(sbw * 0.22), 0, int(sbw * 0.89), sbh)).resize((int(w * 0.58), h), Image.LANCZOS)
    d3.paste(left_scene, (0, 0))

    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd3 = ImageDraw.Draw(grad)
    x_start, x_end = int(w * 0.35), int(w * 0.52)
    for x in range(x_start, x_end):
        a = int(255 * ((x - x_start) / float(max(1, x_end - x_start))))
        gd3.line([(x, 0), (x, h)], fill=(bg_col[0], bg_col[1], bg_col[2], a))
    gd3.rectangle([x_end, 0, w, h], fill=bg_col)
    d3 = Image.alpha_composite(d3, grad)

    draw3 = ImageDraw.Draw(d3)
    draw3.rounded_rectangle([24, 24, w - 24, h - 24], radius=24, outline=gold, width=2)

    right_panel_cx = int(w * 0.70)
    logo_d3 = fit_aspect_box(logo, 124, 124)
    paste_centered(d3, logo_d3, int(w * 0.507), _scale_y(128, h))
    draw_centered_text(draw3, int(w * 0.755), _scale_y(82, h), copy.get("ritual_kicker", "DAILY RITUAL"), get_font(21, bold=True), gold)
    draw_centered_text(draw3, int(w * 0.755), _scale_y(128, h), copy.get("ritual_title_1", copy["headline"]), get_font(38, bold=True, serif=True), white)
    draw_centered_text(draw3, int(w * 0.755), _scale_y(178, h), copy.get("ritual_title_2", "in 3 Simple Steps"), get_font(34, bold=True, serif=True), gold_light)

    steps = copy.get("ritual_steps", [])[:3]
    sy = _scale_y(395, h)
    step_gap = _scale_y(265, h)
    card_h = min(210, int(step_gap * 0.79))
    for step in steps:
        draw_centered_card(draw3, right_panel_cx, sy, 540, card_h, radius=22, fill=card_col, outline=gold, width=2)
        draw_centered_text(draw3, right_panel_cx, sy - 32, step["title"], get_font(28, bold=True), gold)
        draw_centered_text(draw3, right_panel_cx, sy + 28, step["line"], get_font(22, bold="semi"), white)
        sy += step_gap

    foot_y = h - _scale_y(95, h) if h >= 1080 else h - 65
    footer_txt = f"{copy['cta']}   •   {meta['domain']}" if meta["domain"] else copy["cta"]
    draw_centered_card(draw3, cx, foot_y, int(w * 0.92), 88, radius=20, fill=seal_col, outline=gold, width=2)
    draw_centered_text(draw3, cx, foot_y, footer_txt, get_font(25, bold=True), gold_light)
    return d3


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 1–3 brand-neutral social designs for any SKU.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--aspect", default="4:5", choices=list(IMAGE_ASPECTS.keys()), help="Target aspect ratio")
    parser.add_argument("--palette", default="", help="Palette key from brand_tokens.json (defaults to first)")
    parser.add_argument("--copy", required=True, help="Path to creative_copy.json")
    parser.add_argument("--designs", default="1,2,3", help="Comma-separated design numbers to render (1,2,3)")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    tokens = load_tokens()
    pal = load_palette(args.palette or None, tokens)
    meta = load_brand_meta(tokens)
    sku_info = load_sku(args.sku)
    copy = load_copy(args.copy)

    cutout_p, studio_p, flatlay_p = resolve_hero_and_bgs(sku_info)
    bottle = Image.open(cutout_p).convert("RGBA")
    logo = Image.open(meta["logo_main"]).convert("RGBA")
    studio_bg = Image.open(studio_p).convert("RGBA")
    flatlay_bg = Image.open(flatlay_p).convert("RGBA")
    badges = _build_badges(sku_info, flatlay_bg, pal["accent"])

    w, h = IMAGE_ASPECTS[args.aspect]
    suf = aspect_suffix(args.aspect, "4:5")
    os.makedirs(args.out, exist_ok=True)
    wanted = {x.strip() for x in args.designs.split(",") if x.strip()}

    if "1" in wanted:
        out1 = os.path.join(args.out, f"design_1_standard{suf}.png")
        render_design_1(w, h, pal, meta, copy, logo, bottle, studio_bg, badges).convert("RGB").save(out1, "PNG")
        print("Saved:", out1)
    if "2" in wanted:
        out2 = os.path.join(args.out, f"design_2_trend_mistake_hook{suf}.png")
        render_design_2(w, h, pal, meta, copy, logo, bottle, flatlay_bg).convert("RGB").save(out2, "PNG")
        print("Saved:", out2)
    if "3" in wanted:
        out3 = os.path.join(args.out, f"design_3_trend_ritual_hook{suf}.png")
        render_design_3(w, h, pal, meta, copy, logo, studio_bg).convert("RGB").save(out3, "PNG")
        print("Saved:", out3)


if __name__ == "__main__":
    main()
