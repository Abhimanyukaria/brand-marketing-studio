# Gemini Video Master Prompt Template

Save the populated prompt to `outputs/<YYYY-MM-DD>_<sku>/gemini_video_prompt.md`.

```markdown
# Gemini Video Generation Prompt — <Product Title>

## Attachments
1. Base Design / Product Cutout: `<cutout_or_design_1_path>`
2. Brand Seal: `<logo_main_path>`

## Visual & Brand Rules
- Brand: `<brand_name>` (`<domain>`)
- Aspect Ratio: `<9:16 | 4:5 | 1:1 | 16:9>`
- Safe Zone: Keep all text and logos inside the center 65% vertical band (top 185px and bottom 390px clear on 9:16).
- Palette: Background `<bg_hex>`, Card `<card_hex>`, Accent `<accent_hex>`, Text `<text_hex>`.
- Product Fidelity: Preserve the exact bottle/jar label, cap, and proportions from Attachment 1. Do not invent new packaging.

## Timecoded Shot List (8 Seconds)
- **[0.0s – 2.5s] Hook:** <hook_visual_and_on_screen_text>
- **[2.5s – 6.0s] Proof / Ritual:** <middle_visual_and_3_short_callouts>
- **[6.0s – 8.0s] Brand Seal & CTA:** <closing_hero_bottle_seal_and_cta>
```
