"""Generate structural wireframe (Way 3) or triple-reference anchor (Way 4) PNGs for AI image conditioning."""

import argparse
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from engines.common.brand import load_brand_meta, load_palette, load_sku, load_tokens, resolve_hero_and_bgs
from engines.common.copy_schema import load_copy
from engines.common.fonts import get_font
from engines.common.layout import IMAGE_ASPECTS, aspect_suffix, draw_centered_card, draw_centered_text, fit_aspect_box, paste_centered


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Way 3 wireframe blueprint or Way 4 reference anchor PNG.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--way", required=True, choices=["3", "4"], help="3 = wireframe blueprint, 4 = full reference anchor")
    parser.add_argument("--copy", required=True, help="Path to creative_copy.json")
    parser.add_argument("--aspect", default="1:1", choices=list(IMAGE_ASPECTS.keys()), help="Target aspect ratio")
    parser.add_argument("--palette", default="", help="Palette key from brand_tokens.json")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    tokens = load_tokens()
    pal = load_palette(args.palette or None, tokens)
    meta = load_brand_meta(tokens)
    sku_info = load_sku(args.sku)
    copy = load_copy(args.copy)

    cutout_p, _, _ = resolve_hero_and_bgs(sku_info)
    bottle = Image.open(cutout_p).convert("RGBA")
    logo = Image.open(meta["logo_main"]).convert("RGBA")

    w, h = IMAGE_ASPECTS[args.aspect]
    cx = w // 2
    sy = lambda y_ref: int(round(y_ref * (h / 1080.0)))

    bg_col = pal["bg"]
    card_col = pal["card"]
    seal_col = pal["seal_bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    white = pal["text"]

    wf = Image.new("RGBA", (w, h), bg_col)
    wfd = ImageDraw.Draw(wf)
    wfd.rounded_rectangle([24, 24, w - 24, h - 24], radius=24, outline=gold, width=3)

    head_cy = sy(102)
    draw_centered_card(wfd, cx, head_cy, int(w * 0.907), 120, radius=20, fill=card_col, outline=gold, width=2)
    logo_sm = fit_aspect_box(logo, 98, 98)
    paste_centered(wf, logo_sm, 112, head_cy)
    draw_centered_text(wfd, cx + 42, head_cy - 20, copy["headline"], get_font(38, bold=True, serif=True), white)
    draw_centered_text(wfd, cx + 42, head_cy + 26, copy["subhead"], get_font(20, bold="semi"), gold_light)

    ped_y = sy(750)
    wfd.ellipse([cx - 220, ped_y - 60, cx + 220, ped_y + 60], fill=card_col, outline=gold, width=3)
    hero = fit_aspect_box(bottle, int(w * 0.35), int(h * 0.42))
    paste_centered(wf, hero, cx, sy(520))

    left_cx, right_cx = 175, w - 175
    badge_positions = [
        (left_cx, 1, sy(335), sy(430)),
        (left_cx, 1, sy(625), sy(720)),
        (right_cx, -1, sy(335), sy(430)),
        (right_cx, -1, sy(625), sy(720)),
    ]
    for idx, (col_cx, dir_sign, bcy, ccy) in enumerate(badge_positions):
        wfd.ellipse([col_cx - 56, bcy - 56, col_cx + 56, bcy + 56], fill=card_col, outline=gold, width=3)
        if args.way == "4":
            draw_centered_text(wfd, col_cx, bcy, copy["callouts"][idx]["title"].split()[0], get_font(16, bold=True), gold_light)
        wfd.line([(col_cx + dir_sign * 56, bcy), (cx - dir_sign * 130, bcy + 30)], fill=gold, width=3)
        draw_centered_card(wfd, col_cx, ccy, 250, 74, radius=14, fill=card_col, outline=gold, width=2)
        draw_centered_text(wfd, col_cx, ccy - 12, copy["callouts"][idx]["title"], get_font(18, bold=True), gold_light)
        draw_centered_text(wfd, col_cx, ccy + 16, copy["callouts"][idx]["benefit"], get_font(16), white)

    foot_y = h - sy(74)
    footer_txt = f"{copy['cta']}   •   {meta['domain']}" if meta["domain"] else copy["cta"]
    draw_centered_card(wfd, cx, foot_y, int(w * 0.90), 68, radius=18, fill=seal_col, outline=gold, width=2)
    draw_centered_text(wfd, cx, foot_y, footer_txt, get_font(20, bold=True), gold_light)

    os.makedirs(args.out, exist_ok=True)
    suf = aspect_suffix(args.aspect, "1:1")
    tag = "way3_wireframe_blueprint" if args.way == "3" else "way4_code_reference_anchor"
    out_path = os.path.join(args.out, f"{tag}{suf}.png")
    wf.convert("RGB").save(out_path, "PNG")
    print(f"Saved Way {args.way} asset:", out_path)


if __name__ == "__main__":
    main()
