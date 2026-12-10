"""Brand-neutral Option 2 Trend Reversal Video renderer with mathematical centering and safe zones."""

import argparse
import json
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


def _ease_out_cubic(x: float) -> float:
    return 1.0 - pow(1.0 - max(0.0, min(1.0, x)), 3)


def _ffmpeg_bin() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Option 2 Trend Reversal MP4 inside Instagram safe zones.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--aspect", default="9:16", choices=list(VIDEO_ASPECTS.keys()), help="Target video aspect ratio")
    parser.add_argument("--palette", default="", help="Palette key from brand_tokens.json")
    parser.add_argument("--copy", required=True, help="Path to creative_copy.json")
    parser.add_argument("--trend", default="", help="Optional trends_report.json path to surface trend hook")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    tokens = load_tokens()
    pal = load_palette(args.palette or None, tokens)
    meta = load_brand_meta(tokens)
    sku_info = load_sku(args.sku)
    copy = load_copy(args.copy)

    if args.trend and os.path.exists(args.trend):
        with open(args.trend, "r", encoding="utf-8") as f:
            _ = json.load(f)  # Validated trend context available for future hooks

    cutout_p, studio_p, flatlay_p = resolve_hero_and_bgs(sku_info)
    bottle = Image.open(cutout_p).convert("RGBA")
    logo = Image.open(meta["logo_main"]).convert("RGBA")
    studio_bg = Image.open(studio_p).convert("RGBA")
    flatlay_bg = Image.open(flatlay_p).convert("RGBA")

    w, h = VIDEO_ASPECTS[args.aspect]
    cx = w // 2
    safe_top, safe_bot = safe_zone(args.aspect, w, h)
    safe_h = safe_bot - safe_top
    scale_f = min(1.0, safe_h / 1345.0)
    sy = lambda ref_offset: safe_top + int(round(ref_offset * (safe_h / 1345.0)))

    bg_col = pal["bg"]
    card_col = pal["card"]
    seal_col = pal["seal_bg"]
    gold = pal["accent"]
    gold_light = pal["accent_light"]
    white = pal["text"]
    muted = pal["text_muted"]
    danger = pal["danger"]
    danger_card = pal["danger_card"]

    fps = 24
    duration = 8.0
    total_frames = int(fps * duration)

    bg_part1 = flatlay_bg.resize((w, h), Image.LANCZOS)
    ov1 = Image.new("RGBA", (w, h), (28, 18, 14, 212))
    bg_part1 = Image.alpha_composite(bg_part1, ov1)

    bg_part2 = Image.new("RGBA", (w, h), bg_col)
    ped_top = studio_bg.resize((w, int(w * 1.25)), Image.LANCZOS)
    bg_part2.paste(ped_top, (0, int((h - ped_top.height) // 2)))
    ov2 = Image.new("RGBA", (w, h), (bg_col[0], bg_col[1], bg_col[2], 200))
    bg_part2 = Image.alpha_composite(bg_part2, ov2)

    logo_cta = fit_aspect_box(logo, int(210 * scale_f), int(210 * scale_f))
    bottle_hero = fit_aspect_box(bottle, int(w * 0.25), int(safe_h * 0.60))
    bottle_cta = fit_aspect_box(bottle, int(w * 0.22), int(safe_h * 0.50))

    os.makedirs(args.out, exist_ok=True)
    suf = aspect_suffix(args.aspect, "9:16")
    mp4_path = os.path.join(args.out, f"reel_option_2_trend_reversal{suf}.mp4")

    cmd = [
        _ffmpeg_bin(), "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20",
        mp4_path,
    ]
    print(f"Rendering Option 2 Video ({w}x{h}) -> {mp4_path}...")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    mistakes_raw = copy.get("reel_mistakes", [])[:3]
    mistakes = [(0.2 + i * 0.6, m["title"], m["desc"]) for i, m in enumerate(mistakes_raw)]
    steps_raw = copy.get("ritual_steps", [])[:3]
    ritual_steps = [(2.7 + i * 0.8, s["title"], s["line"]) for i, s in enumerate(steps_raw)]

    contact_line = f"{meta['domain']}  |  {meta['phone']}" if meta["phone"] else meta["domain"]
    footer_txt = f"{copy['cta']}   •   {meta['domain']}" if meta["domain"] else copy["cta"]

    for f_idx in range(total_frames):
        t = f_idx / float(fps)

        if t < 2.6:
            frame = bg_part1.copy()
            d = ImageDraw.Draw(frame)
            d.rounded_rectangle([32, max(12, safe_top - 15), w - 32, min(h - 12, safe_bot + 15)], radius=26, outline=gold, width=2)

            head_cy = sy(115)
            draw_centered_card(d, cx, head_cy, int(w * 0.83), int(195 * scale_f), radius=24, fill=seal_col, outline=gold, width=3)
            draw_centered_text(d, cx, head_cy - int(52 * scale_f), copy.get("mistake_kicker", "THE #1 MISTAKE"), get_font(max(16, int(25 * scale_f)), bold=True), gold)
            draw_centered_text(d, cx, head_cy + int(14 * scale_f), copy.get("mistake_headline", copy["headline"]), get_font(max(24, int(44 * scale_f)), bold=True, serif=True), white)
            draw_centered_text(d, cx, head_cy + int(66 * scale_f), copy["subhead"], get_font(max(16, int(26 * scale_f)), bold="semi"), gold_light)

            cy = sy(355)
            for t_start, m_title, m_desc in mistakes:
                if t >= t_start:
                    p = _ease_out_cubic((t - t_start) / 0.35)
                    y_off = int((1 - p) * 45)
                    card_cy = cy + y_off
                    draw_centered_card(d, cx, card_cy, int(w * 0.81), int(190 * scale_f), radius=22, fill=danger_card, outline=danger, width=3)
                    draw_centered_text(d, cx, card_cy - int(28 * scale_f), f"✕   {m_title}", get_font(max(20, int(32 * scale_f)), bold=True), white)
                    draw_centered_text(d, cx, card_cy + int(32 * scale_f), m_desc, get_font(max(15, int(23 * scale_f)), bold="semi"), (255, 215, 210, 255))
                    if t >= t_start + 0.35:
                        sp = _ease_out_cubic((t - (t_start + 0.35)) / 0.25)
                        half_w = int(sp * int(w * 0.29))
                        d.line([(cx - half_w, card_cy - int(28 * scale_f)), (cx + half_w, card_cy - int(28 * scale_f))], fill=danger, width=5)
                cy += int(235 * scale_f)

            bot_cy = safe_bot - int(65 * scale_f)
            draw_centered_card(d, cx, bot_cy, int(w * 0.81), int(92 * scale_f), radius=20, fill=bg_col, outline=gold, width=2)
            draw_centered_text(d, cx, bot_cy, copy.get("reel_fix_line", copy["cta"]), get_font(max(16, int(24 * scale_f)), bold=True), gold_light)

        elif t < 6.0:
            frame = bg_part2.copy()
            d = ImageDraw.Draw(frame)
            d.rounded_rectangle([32, max(12, safe_top - 15), w - 32, min(h - 12, safe_bot + 15)], radius=26, outline=gold, width=2)

            head_cy = sy(105)
            draw_centered_card(d, cx, head_cy, int(w * 0.83), int(175 * scale_f), radius=22, fill=seal_col, outline=gold, width=3)
            draw_centered_text(d, cx, head_cy - int(42 * scale_f), copy.get("reel_ritual_kicker", copy.get("ritual_kicker", "DAILY RITUAL")), get_font(max(16, int(24 * scale_f)), bold=True), gold)
            draw_centered_text(d, cx, head_cy + int(22 * scale_f), copy.get("reel_ritual_headline", copy["headline"]), get_font(max(22, int(40 * scale_f)), bold=True, serif=True), white)

            bp = _ease_out_cubic((t - 2.6) / 0.45)
            bot_cx = int(int(w * 0.19) - (1 - bp) * 60)
            paste_centered(frame, bottle_hero, bot_cx, sy(695))

            step_cx = int(w * 0.625)
            step_y = sy(365)
            for st_time, st_head, st_line in ritual_steps:
                if t >= st_time:
                    sp = _ease_out_cubic((t - st_time) / 0.35)
                    cur_cx = int(step_cx + (1 - sp) * 70)
                    draw_centered_card(d, cur_cx, step_y, int(w * 0.57), int(210 * scale_f), radius=22, fill=card_col, outline=gold, width=3)
                    draw_centered_text(d, cur_cx, step_y - int(34 * scale_f), st_head, get_font(max(18, int(31 * scale_f)), bold=True), gold)
                    draw_centered_text(d, cur_cx, step_y + int(28 * scale_f), st_line, get_font(max(15, int(22 * scale_f)), bold="semi"), white)
                step_y += int(265 * scale_f)

            foot_cy = safe_bot - int(62 * scale_f)
            draw_centered_card(d, cx, foot_cy, int(w * 0.83), int(84 * scale_f), radius=20, fill=seal_col, outline=gold, width=2)
            draw_centered_text(d, cx, foot_cy, footer_txt, get_font(max(16, int(24 * scale_f)), bold=True), gold_light)

        else:
            frame = bg_part2.copy()
            d = ImageDraw.Draw(frame)
            d.rounded_rectangle([32, max(12, safe_top - 15), w - 32, min(h - 12, safe_bot + 15)], radius=26, outline=gold, width=3)

            paste_centered(frame, logo_cta, cx, sy(120))
            paste_centered(frame, bottle_cta, cx, sy(575))

            cta_cy = safe_bot - int(210 * scale_f)
            draw_centered_card(d, cx, cta_cy, int(w * 0.81), int(360 * scale_f), radius=26, fill=seal_col, outline=gold, width=3)
            draw_centered_text(d, cx, cta_cy - int(120 * scale_f), copy["headline"], get_font(max(24, int(42 * scale_f)), bold=True, serif=True), gold)
            draw_centered_text(d, cx, cta_cy - int(62 * scale_f), copy.get("reel_cta_sub", copy["subhead"]), get_font(max(16, int(26 * scale_f)), bold="semi"), white)

            draw_centered_card(d, cx, cta_cy + int(18 * scale_f), int(480 * scale_f), int(82 * scale_f), radius=41, fill=gold, outline=gold, width=1)
            draw_centered_text(d, cx, cta_cy + int(18 * scale_f), copy.get("reel_cta_button", "SHOP TODAY"), get_font(max(22, int(36 * scale_f)), bold=True), seal_col)
            draw_centered_text(d, cx, cta_cy + int(102 * scale_f), contact_line, get_font(max(16, int(26 * scale_f)), bold="semi"), muted)

        if f_idx == 115 and args.aspect == "9:16":
            frame.convert("RGB").save(os.path.join(args.out, "reel_option_2_preview.png"), "PNG")

        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with code {rc}")
    print("Saved Option 2 Video:", mp4_path, os.path.getsize(mp4_path))


if __name__ == "__main__":
    main()
