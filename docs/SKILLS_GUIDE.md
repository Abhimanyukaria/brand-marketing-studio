# Skills & Workflow Guide: Input Skills (By Role — Zero Code) vs. Output Skills (For Users)

This guide divides the **Brand Marketing Studio** into two clear layers:
1. **PART 1 — INPUT SKILLS (How Specialists Improve the Brand Engine Without Touching Code)**: Used by **Graphic Designers, Video Editors, Social Media Managers, and Paid Ads Managers**. You **never** edit code—you simply **drop files into your role's folder** (or share a link) and **tell the AI Agent in plain English** what to change. The AI Agent updates the code and brand tokens for you.
2. **PART 2 — OUTPUT SKILLS (How Users Create Campaigns)**: Used by **Brand Owners, Marketers, and Operators** who want to generate ready-to-post images, videos, captions, WhatsApp broadcasts, and ad campaigns.

---

# PART 1: INPUT SKILLS (By Role — Drop Files + Plain-English Instructions)

Every specialist role has a dedicated **Drop-In Folder** inside [`brand/inputs/`](../brand/inputs/README.md). Drop your files there (or paste a Canva / Google Drive / Instagram link in chat) and tell the Agent what you want changed in plain English.

---

## Role 1: Graphic Designers (Zero Code Required)

### How You Improve the Brand's Visual Output
You do **not** edit Python scripts or JSON files. You improve the brand's designs in two ways:
1. **Drop visual assets into `brand/inputs/graphic_designer/`** (or share a Canva / Google Drive link).
2. **Tell the AI Agent in plain English** how you want layouts, colors, fonts, spacing, or badges adjusted.

### Your Drop-In Folders
| Folder Path | What to Drop Inside | What the Agent Does Automatically |
|---|---|---|
| `brand/inputs/graphic_designer/new_packaging/` | High-res `.jpg`, `.png`, `.pdf`, or `.cdr` packaging label proofs | Reads exact label ingredients, claims & colors, and updates `brand/DESIGN.md` & `brand/products.json`. |
| `brand/inputs/graphic_designer/new_cutouts_or_photos/` | Studio product photos, transparent bottle cutouts (`.png`), ingredient photos, or updated logos | Removes backgrounds if needed, moves cutouts into `brand/assets/products/<sku>/`, and uploads them to Canva if configured. |
| `brand/inputs/graphic_designer/new_fonts/` | Any `.ttf` or `.otf` font files you want the brand to use | Installs the fonts into `brand/assets/fonts/` and updates the image/video rendering engine to use them. |
| `brand/inputs/graphic_designer/reference_designs/` | Screenshots, PSD exports, or Canva links of layouts/styles you love | Reverse-engineers the spacing, card styles, typography hierarchy, and color palette into the code engine. |

### Plain-English Prompts Graphic Designers Can Give the Agent
- *"I dropped 2 reference designs in `brand/inputs/graphic_designer/reference_designs/`. Update our Standard Brand Layout to match this card style and spacing."*
- *"I put a new serif font in `brand/inputs/graphic_designer/new_fonts/`. Use it for all main headlines and make the headline 15% larger."*
- *"Make the product cutout 20% bigger, change the background to warm sand `#E6D2B5`, and make the gold border thinner across all 3 designs."*
- *"Here is a Canva link I edited: `<Canva URL>`. Lock this in as our new master layout for future posts."*

---

## Role 2: Video Editors & Motion Designers (Zero Code Required)

### How You Improve the Brand's Video Output
You do **not** edit FFmpeg or Python code. You improve video animations and Reels in two ways:
1. **Drop video clips, audio, or overlays into `brand/inputs/video_editor/`** (or paste an Instagram Reel link).
2. **Tell the AI Agent in plain English** how to adjust the pacing, transitions, text placement, B-roll splices, or animations.

### Your Drop-In Folders
| Folder Path | What to Drop Inside | What the Agent Does Automatically |
|---|---|---|
| `brand/inputs/video_editor/b_roll_clips/` | Raw `.mp4` / `.mov` product shots, pouring shots, unboxing clips, or studio clips | Trims, color-grades, centers (`9:16`), and splices your real video clips into the Reel animations. |
| `brand/inputs/video_editor/reference_reels/` | Downloaded `.mp4` Reels, transitions, or storyboards you want to recreate | Analyzes the exact beat cuts (`0–2s`, `2–5s`, `5–8s`), text hooks, and motion style, and builds a reusable template. |
| `brand/inputs/video_editor/audio_tracks/` | `.mp3` / `.wav` background music, voiceovers, or sound effects (whooshes, pops) | Mixes the audio track into the rendered `.mp4` Reels and syncs card animations to the audio beats. |
| `brand/inputs/video_editor/overlays_or_transitions/` | Transparent `.png` badges, lower-thirds, or `.mp4` light leaks/overlays | Composites your custom overlays directly over the video frames inside the Instagram Reels Safe Zone (`y: 185–1530px`). |

### Plain-English Prompts Video Editors Can Give the Agent
- *"I dropped 2 pouring clips in `brand/inputs/video_editor/b_roll_clips/`. Use them as the first 2.5 seconds of Video Option 2, then transition into the 3-step ritual cards."*
- *"I added an `.mp3` track in `brand/inputs/video_editor/audio_tracks/`. Add it to both Hero Product A Reels and time the 4 key pointers to pop in every 0.8 seconds."*
- *"Slow down the product float-in animation, make the strike-through bar thicker, and move the closing CTA card up by 50 pixels."*
- *"Reverse-engineer this Instagram Reel link `<URL>` into a new Video Option 2 template and give me the Gemini Video Prompt as well."*

---

## Role 3: Social Media Managers & Copywriters (Zero Code Required)

### How You Improve the Brand's Voice, Hooks & Captions
Drop reference posts, customer reviews, or hook ideas into `brand/inputs/social_and_copy/` or tell the Agent in plain English how to refine the brand voice.

### Your Drop-In Folders
| Folder Path | What to Drop Inside | What the Agent Does Automatically |
|---|---|---|
| `brand/inputs/social_and_copy/customer_reviews/` | WhatsApp screenshots, DM screenshots, or text files of real customer feedback & questions | Extracts verbatim customer phrases and updates `brand/reviews.md` so captions and FAQ ads sound 100% authentic. |
| `brand/inputs/social_and_copy/past_captions/` | 3–5 of your favourite past Instagram captions or WhatsApp broadcasts | Runs `humanizer --mode profile` to lock in your exact personal writing style and brand voice cadence. |
| `brand/inputs/social_and_copy/competitor_screenshots/` | Screenshots or links of viral competitor posts/carousels | Extracts the hook formula (`IG1–IG10`) and adds it to our caption and carousel templates. |

### Plain-English Prompts Social Media Managers Can Give the Agent
- *"I dropped 6 review screenshots in `brand/inputs/social_and_copy/customer_reviews/`. Extract the customer quotes and use them for our next product hooks."*
- *"Make our captions more conversational with a warm, approachable founder tone, and never use more than 3 lines per paragraph."*
- *"Scrape the top trending Reels for `#skincareroutine` this week and save the best 5 hooks."*

---

## Role 4: Performance Marketers / Paid Ads Managers (Zero Code Required)

### Your Drop-In Folders
| Folder Path | What to Drop Inside | What the Agent Does Automatically |
|---|---|---|
| `brand/inputs/paid_ads/sku_price_sheets/` | Excel (`.xlsx`), `.csv`, or PDF price lists, bundle offers, or discount codes | Updates `brand/products.json` so all ad creatives and CTAs display accurate pricing and offers. |
| `brand/inputs/paid_ads/winning_ad_refs/` | Screenshots of high-ROAS Meta Ads Library creatives or competitor ads | Converts the winning ad layout into our `3 Hooks × 2 Visual Angles` static and video testing matrix. |

### Plain-English Prompts Paid Ads Managers Can Give the Agent
- *"I dropped our updated bundle price sheet in `brand/inputs/paid_ads/sku_price_sheets/`. Update all SKU prices and create a 3x2 Meta Ad Matrix for the Daily Essentials Bundle."*
- *"Add a new rule that every bottom CTA bar in Paid Ads must show 'Free Shipping Over \$50'."*

---

## Role 5: Developers & AI Engineers (Code & Pipeline Maintainers)

If a developer wants to inspect or extend the underlying code engine that powers the plain-English requests above:
- **System Architecture & 3-Pod Protocol**: [`architecture.md`](../architecture.md), [`ops/PROTOCOL.md`](../ops/PROTOCOL.md), & [`docs/ORCHESTRATION_GUIDE.md`](ORCHESTRATION_GUIDE.md)
- **Image & Visual Diff Engines (`Pillow`)**: [`engines/image/render_designs.py`](../engines/image/render_designs.py), [`engines/image/hybrid_composite.py`](../engines/image/hybrid_composite.py), & [`engines/common/visual_diff.py`](../engines/common/visual_diff.py)
- **Video, 51 Effects & Audio Engines**: [`engines/video/reel_simple.py`](../engines/video/reel_simple.py), [`engines/video/reel_trend_reversal.py`](../engines/video/reel_trend_reversal.py), [`engines/video/effects/`](../engines/video/effects/README.md), & [`engines/audio/voice_and_srt.py`](../engines/audio/voice_and_srt.py)
- **Orchestration & Local HQ**: [`scripts/ops.py`](../scripts/ops.py), [`scripts/build_hq.py`](../scripts/build_hq.py), [`scripts/hq_server.py`](../scripts/hq_server.py), & [`scripts/onboard_brand.py`](../scripts/onboard_brand.py)
- **Research, VOC & CRO CLIs**: [`scripts/competitor_spy.py`](../scripts/competitor_spy.py), [`scripts/harvest_voc.py`](../scripts/harvest_voc.py), & [`scripts/storefront_cro_check.py`](../scripts/storefront_cro_check.py)

---
---

# PART 2: OUTPUT SKILLS (3-Pod Pipeline OR 13 Direct Specialist Tools)

Run the full **3-Pod pipeline** (`strategy-pod` → `creative-pod` → `execution-pod`) for end-to-end orchestration, or invoke any **Tier 3 Specialist Tool** directly (`image-creator`, `video-creator`, `video-effects`, `hallmark`, `caption-writer`, `humanizer`, `trend-hook-extractor`, `paid-ads-creative`, `paid-ads-campaign`, `social-publisher`, `whatsapp-broadcaster`, `campaign-analytics`, `shopify-store`):

- **New to the studio?** Read [`START_HERE.md`](../START_HERE.md) or just type **`start`** (`studio-start`) to run the 6-Pillar Brand Onboarding Wizard.
- **Full skill directory & sample prompts:** See [`docs/SKILL_MAP.md`](SKILL_MAP.md).
- **Interactive 3-Pod Map & Local HQ:** Open [`docs/orchestration_map.html`](orchestration_map.html) and run `http://localhost:8765` (`ops/hq.html`).
- **Where files are stored:**
  1. `outputs/outputs_registry.csv` — Master spreadsheet of every generated image, video, and Canva link.
  2. `outputs/<YYYY-MM-DD>_<sku>/` — Campaign folder with `RUN.json`, `agents/*/thinking.md`, `handoff/`, `.png`, `.mp4`, `v1_vs_v2_diff.png`, and `copy_package.md`.
  3. `outputs/analytics/` — Meta Ads & organic audit reports.
  4. **Canva Workspace (Optional):** Configured in [`brand/canva.json`](../brand/canva.json).
