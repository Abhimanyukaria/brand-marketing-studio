"""Brand-neutral Option 1 Simple Animation Video renderer with mathematical centering and Instagram safe zones."""

import argparse
import math
import os
import subprocess
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from engines.common.brand import load_brand_meta, load_palette, load_sku, load_tokens, resolve_hero_and_bgs
from engines.common.copy_schema import load_copy
from engines.common.fonts import get_font
from engines.common.layout import (
    VIDEO_ASPECTS,
    aspect_suffix,
    draw_centered_card,
    draw_centered_text,
    fit_aspect_box,
    paste_centered,
    safe_zone,
)
from engines.image.render_designs import _build_badges


def _ease_out_cubic(x: float) -> float:
    return 1.0 - pow(1.0 - max(0.0, min(1.0, x)), 3)


def _ffmpeg_bin() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Option 1 Simple Animation MP4 inside Instagram safe zones.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--aspect", default="9:16", choices=list(VIDEO_ASPECTS.keys()), help="Target video aspect ratio")
    parser.add_argument("--palette", default="", help="Palette key from brand_tokens.json")
    parser.add_argument("--copy", required=True, help="Path to creative_copy.json")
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

    w, h = VIDEO_ASPECTS[args.aspect]
    cx = w // 2
    safe_top, safe_bot = safe_zone(args.aspect, w, h)
    safe_h = safe_bot - safe_top
    safe_cy = (safe_top + safe_bot) // 2
    sy = lambda ref_offset: safe_top + int(round(ref_offset * (safe_h / 1345.0)))

    bg_col = pal["bg"]
    card_col = pal["card"]
    seal_col = pal["seal_bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    white = pal["text"]
    muted = pal["text_muted"]

    badge_size = max(84, int(132 * min(1.0, safe_h / 1345.0)))
    badges = _build_badges(sku_info, flatlay_bg, gold, size=badge_size)

    fps = 24
    duration = 8.0
    total_frames = int(fps * duration)

    base_bg = Image.new("RGBA", (w, h), bg_col)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    max_r = min(580, min(w, h) // 2)
    for r in range(max_r, 40, -15):
        a = int(75 * (1 - r / float(max_r)))
        gd.ellipse([cx - r, safe_cy - r, cx + r, safe_cy + r], fill=(gold[0], gold[1], gold[2], a))
    base_bg = Image.alpha_composite(base_bg, glow)

    ped_h = int(h * 0.30)
    sbw, sbh = studio_bg.size
    ped_crop = studio_bg.crop((0, int(sbh * 0.68), sbw, sbh)).resize((w, ped_h), Image.LANCZOS)
    ped_mask = Image.new("L", (w, ped_h), 0)
    pmd = ImageDraw.Draw(ped_mask)
    for y in range(ped_h):
        pmd.line([(0, y), (w, y)], fill=int(min(220, (y / max(1.0, ped_h * 0.25)) * 220)))
    base_bg.paste(ped_crop, (0, h - ped_h), ped_mask)

    scale_f = min(1.0, safe_h / 1345.0)
    logo_top = fit_aspect_box(logo, int(118 * scale_f), int(118 * scale_f))
    logo_cta = fit_aspect_box(logo, int(210 * scale_f), int(210 * scale_f))
    bottle_main = fit_aspect_box(bottle, int(w * 0.28), int(safe_h * 0.65))
    bottle_cta = fit_aspect_box(bottle, int(w * 0.22), int(safe_h * 0.50))

    particles = [
        (140 + (i * 97) % max(1, w - 280), safe_top + (i * 173) % max(1, safe_h), 4 + (i % 4), 0.6 + (i % 4) * 0.3)
        for i in range(24)
    ]

    os.makedirs(args.out, exist_ok=True)
    suf = aspect_suffix(args.aspect, "9:16")
    mp4_path = os.path.join(args.out, f"reel_option_1_simple_animation{suf}.mp4")

    cmd = [
        _ffmpeg_bin(), "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20",
        mp4_path,
    ]
    print(f"Rendering Option 1 Video ({w}x{h}) -> {mp4_path}...")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    left_cx = int(w * 0.19)
    right_cx = w - left_cx
    card_w = min(290, int(w * 0.27))
    card_h = max(72, int(96 * scale_f))
    f_title = get_font(max(24, int(44 * scale_f)), bold=True, serif=True)
    f_sub = get_font(max(16, int(23 * scale_f)), bold="semi")
    f_c1 = get_font(max(16, int(22 * scale_f)), bold=True)
    f_c2 = get_font(max(14, int(19 * scale_f)))

    contact_line = f"{meta['domain']}  |  {meta['phone']}" if meta["phone"] else meta["domain"]
    footer_txt = f"{copy['cta']}   •   {meta['domain']}" if meta["domain"] else copy["cta"]

    for f_idx in range(total_frames):
        t = f_idx / float(fps)
        frame = base_bg.copy()
        d = ImageDraw.Draw(frame)

        d.rounded_rectangle([32, max(12, safe_top - 15), w - 32, min(h - 12, safe_bot + 15)], radius=26, outline=gold, width=2)

        for px0, py0, rad, spd in particles:
            py = py0 - int(t * 40 * spd)
            px = px0 + int(math.sin(t * 2.0 + px0) * 12)
            if safe_top < py < safe_bot:
                d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=(gold_light[0], gold_light[1], gold_light[2], 105))

        if t < 6.0:
            hook_p = _ease_out_cubic(t / 0.7)
            hy = int(sy(68) - (1 - hook_p) * 25)
            paste_centered(frame, logo_top, cx, hy)
            draw_centered_text(d, cx, hy + int(94 * scale_f), copy["headline"], f_title, white)
            draw_centered_text(d, cx, hy + int(144 * scale_f), copy["subhead"], f_sub, gold_light)

            bot_p = _ease_out_cubic(t / 1.2)
            float_y = int(math.sin(t * 2.4) * 8)
            bot_cy = int(sy(690) + (1 - bot_p) * 120) + float_y
            paste_centered(frame, bottle_main, cx, bot_cy)

            if t < 2.0:
                pill_p = _ease_out_cubic(max(0.0, (t - 0.25) / 0.5))
                p_cy = int((safe_bot - int(80 * scale_f)) + (1 - pill_p) * 50)
                draw_centered_card(d, cx, p_cy, int(w * 0.81), int(118 * scale_f), radius=24, fill=seal_col, outline=gold, width=3)
                draw_centered_text(d, cx, p_cy - int(20 * scale_f), copy.get("reel_hook_title", copy["headline"]), get_font(max(18, int(30 * scale_f)), bold=True), gold)
                draw_centered_text(d, cx, p_cy + int(24 * scale_f), copy.get("reel_hook_sub", copy["subhead"]), f_sub, white)

            top_badge_cy = sy(390)
            top_card_cy = sy(525)
            bot_badge_cy = sy(760)
            bot_card_cy = sy(895)

            callout_slots = [
                (2.0, left_cx, 1, top_badge_cy, top_card_cy, 55),
                (2.9, left_cx, 1, bot_badge_cy, bot_card_cy, 0),
                (3.8, right_cx, -1, top_badge_cy, top_card_cy, 55),
                (4.7, right_cx, -1, bot_badge_cy, bot_card_cy, 0),
            ]
            for idx, (t_start, col_cx, dir_sign, bcy, ccy, dy) in enumerate(callout_slots):
                if t >= t_start:
                    p = _ease_out_cubic((t - t_start) / 0.4)
                    paste_centered(frame, badges[idx], col_cx, bcy)
                    x_from = col_cx + dir_sign * int(70 * scale_f)
                    x_target = cx - dir_sign * int(118 * scale_f)
                    x_end = int(x_from + p * (x_target - x_from))
                    y_end = bcy + int(dy * scale_f)
                    d.line([(x_from, bcy), (x_end, y_end)], fill=gold, width=3)
                    if p > 0.8:
                        d.ellipse([x_target - 7, y_end - 7, x_target + 7, y_end + 7], fill=gold)
                    draw_centered_card(d, col_cx, ccy, card_w, card_h, radius=16, fill=card_col, outline=gold, width=2)
                    draw_centered_text(d, col_cx, ccy - int(16 * scale_f), copy["callouts"][idx]["title"], f_c1, gold_light)
                    draw_centered_text(d, col_cx, ccy + int(18 * scale_f), copy["callouts"][idx]["benefit"], f_c2, white)

            if t >= 4.7:
                foot_cy = safe_bot - int(62 * scale_f)
                draw_centered_card(d, cx, foot_cy, int(w * 0.83), int(84 * scale_f), radius=20, fill=seal_col, outline=gold, width=2)
                draw_centered_text(d, cx, foot_cy, footer_txt, get_font(max(16, int(24 * scale_f)), bold=True), gold_light)
        else:
            paste_centered(frame, logo_cta, cx, sy(120))
            paste_centered(frame, bottle_cta, cx, sy(575))
            cta_cy = safe_bot - int(210 * scale_f)
            draw_centered_card(d, cx, cta_cy, int(w * 0.81), int(360 * scale_f), radius=26, fill=seal_col, outline=gold, width=3)
            draw_centered_text(d, cx, cta_cy - int(120 * scale_f), copy["headline"], get_font(max(24, int(42 * scale_f)), bold=True, serif=True), gold)
            draw_centered_text(d, cx, cta_cy - int(62 * scale_f), copy["subhead"], get_font(max(16, int(25 * scale_f)), bold="semi"), white)
            draw_centered_card(d, cx, cta_cy + int(18 * scale_f), int(480 * scale_f), int(82 * scale_f), radius=41, fill=gold, outline=gold, width=1)
            draw_centered_text(d, cx, cta_cy + int(18 * scale_f), copy.get("reel_cta_button", "SHOP TODAY"), get_font(max(22, int(36 * scale_f)), bold=True), seal_col)
            draw_centered_text(d, cx, cta_cy + int(102 * scale_f), contact_line, get_font(max(16, int(26 * scale_f)), bold="semi"), muted)

        if f_idx == 132 and args.aspect == "9:16":
            frame.convert("RGB").save(os.path.join(args.out, "reel_option_1_preview.png"), "PNG")

        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with code {rc}")
    print("Saved Option 1 Video:", mp4_path, os.path.getsize(mp4_path))


if __name__ == "__main__":
    main()
