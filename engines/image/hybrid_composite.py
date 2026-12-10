"""Way 1 Hybrid compositor: AI-generated background scene + mathematically centered real bottle, seal, and text."""

import argparse
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from engines.common.brand import load_brand_meta, load_palette, load_sku, load_tokens, resolve_hero_and_bgs
from engines.common.copy_schema import load_copy
from engines.common.fonts import get_font
from engines.common.layout import (
    IMAGE_ASPECTS,
    aspect_suffix,
    draw_centered_card,
    draw_centered_text,
    fit_aspect_box,
    paste_centered,
    paste_centered_shadow,
)
from engines.image.render_designs import _build_badges


def main() -> None:
    parser = argparse.ArgumentParser(description="Composite real product cutout, seal, and callouts onto an AI background scene.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--bg", required=True, help="Path to AI-generated background scene (.jpg/.png)")
    parser.add_argument("--copy", required=True, help="Path to creative_copy.json")
    parser.add_argument("--aspect", default="4:5", choices=list(IMAGE_ASPECTS.keys()), help="Target aspect ratio")
    parser.add_argument("--palette", default="warm_sand", help="Palette key from brand_tokens.json")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    tokens = load_tokens()
    pal = load_palette(args.palette or None, tokens)
    meta = load_brand_meta(tokens)
    sku_info = load_sku(args.sku)
    copy = load_copy(args.copy)

    cutout_p, _, flatlay_p = resolve_hero_and_bgs(sku_info)
    bottle = Image.open(cutout_p).convert("RGBA")
    logo = Image.open(meta["logo_main"]).convert("RGBA")
    flatlay_bg = Image.open(flatlay_p).convert("RGBA")

    w, h = IMAGE_ASPECTS[args.aspect]
    cx = w // 2
    scale_y = lambda y_ref: int(round(y_ref * (h / 1350.0)))

    seal_col = pal["seal_bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    white = pal["text"]
    bg_tint = pal["bg"]

    canvas = Image.open(args.bg).convert("RGBA").resize((w, h), Image.LANCZOS)

    top_grad = Image.new("RGBA", (w, 240), (0, 0, 0, 0))
    tgd = ImageDraw.Draw(top_grad)
    for y in range(240):
        a = int(175 * (1.0 - (y / 240.0)))
        tgd.line([(0, y), (w, y)], fill=(bg_tint[0], bg_tint[1], bg_tint[2], a))
    canvas.alpha_composite(top_grad, (0, 0))

    badges = _build_badges(sku_info, flatlay_bg, gold, size=140)
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle([22, 22, w - 22, h - 22], radius=26, outline=seal_col, width=4)
    draw.rounded_rectangle([28, 28, w - 28, h - 28], radius=24, outline=gold, width=2)

    head_cy = scale_y(118)
    draw_centered_card(draw, cx, head_cy, int(w * 0.896), 142, radius=22, fill=seal_col, outline=gold, width=2)
    logo_sm = fit_aspect_box(logo, 118, 118)
    paste_centered(canvas, logo_sm, 128, head_cy)
    title_size = 44 if len(copy["headline"]) <= 22 else 34
    draw_centered_text(draw, cx + 48, head_cy - 24, copy["headline"], get_font(title_size, bold=True, serif=True), gold_light)
    draw_centered_text(draw, cx + 48, head_cy + 28, copy["subhead"], get_font(23, bold="semi"), white)

    b1 = fit_aspect_box(bottle, int(w * 0.28), int(h * 0.72))
    paste_centered_shadow(canvas, b1, cx, scale_y(705), (0, 22), 24, 165)

    left_cx = 192
    right_cx = w - 192
    slots = [
        (left_cx, 1, scale_y(385), scale_y(470), scale_y(522)),
        (left_cx, 1, scale_y(745), scale_y(745), scale_y(882)),
        (right_cx, -1, scale_y(385), scale_y(470), scale_y(522)),
        (right_cx, -1, scale_y(745), scale_y(745), scale_y(882)),
    ]
    for idx, (col_cx, dir_sign, badge_cy, ptr_y, card_cy) in enumerate(slots):
        paste_centered_shadow(canvas, badges[idx], col_cx, badge_cy, (0, 8), 12, 110)
        sx = col_cx + dir_sign * 74
        ex = cx - dir_sign * 128
        draw.line([(sx, badge_cy), (ex, ptr_y)], fill=seal_col, width=5)
        draw.line([(sx, badge_cy), (ex, ptr_y)], fill=gold, width=3)
        draw.ellipse([ex - 7, ptr_y - 7, ex + 7, ptr_y + 7], fill=gold, outline=seal_col, width=2)
        draw_centered_card(draw, col_cx, card_cy, 272, 92, radius=16, fill=seal_col, outline=gold, width=2)
        draw_centered_text(draw, col_cx, card_cy - 17, copy["callouts"][idx]["title"], get_font(22, bold=True), gold)
        draw_centered_text(draw, col_cx, card_cy + 18, copy["callouts"][idx]["benefit"], get_font(19, bold="semi"), white)

    foot_y = h - scale_y(88)
    footer_txt = f"{copy['cta']}   •   {meta['domain']}" if meta["domain"] else copy["cta"]
    draw_centered_card(draw, cx, foot_y, int(w * 0.89), 80, radius=20, fill=seal_col, outline=gold, width=2)
    draw_centered_text(draw, cx, foot_y, footer_txt, get_font(24, bold=True), gold_light)

    os.makedirs(args.out, exist_ok=True)
    suf = aspect_suffix(args.aspect, "4:5")
    out_path = os.path.join(args.out, f"hybrid_hero{suf}.png")
    canvas.convert("RGB").save(out_path, "PNG")
    print("Saved Hybrid Hero:", out_path)


if __name__ == "__main__":
    main()
