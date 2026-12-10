---
name: caption-writer
description: Draft high-converting Instagram captions, 5-to-10 slide carousel copy, Facebook posts, and WhatsApp broadcasts using the 10 canonical 2026 Instagram hook formulas (IG1-IG10), first-125-char hook fold rule, 3-5 sized hashtags, and an automatic humanizer plus ad-standards compliance pass.
---

# Caption & Carousel Writer (`caption-writer`)

*Adapted from [sergebulaev/instagram-skills](https://github.com/sergebulaev/instagram-skills) (`ig-caption-writer` & `ig-carousel-planner`) and [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (`copywriting` & `social`), MIT licensed. See THIRD_PARTY_NOTICES.md.*

Use this skill whenever writing Instagram captions, Reel captions, slide-by-slide carousel copy, Facebook posts, or WhatsApp broadcasts for your brand. It is calibrated to your brand via `brand/` files.

---

## 1. Mandatory Pre-Load Context
Before drafting any copy, read:
1. [brand/products.json](/brand/products.json): exact SKU name, size/variant, verified price, compare-at price, and real ingredients/features. **Never invent ingredients, prices, or statistics.**
2. [brand/VOICE.md](/brand/VOICE.md) & [brand/COMPLIANCE.md](/brand/COMPLIANCE.md): tone and ad-standards guardrails.
3. [references/hook-formulas.md](/.agents/skills/caption-writer/references/hook-formulas.md): the 10 canonical Instagram formulas (`IG1-IG10`).

---

## 2. Pick the Formula by Engagement Goal First

Instagram's 2026 ranking prioritizes **Saves** (reference value) and **Sends/Shares** (DMing to a friend or sharing to Story) far ahead of passive likes.

| Code | Formula Name | Surface | Primary Goal | Generic Use Case |
|---|---|---|---|---|
| **IG1** | **Number-First Result** | Caption | **Saves** | Concrete count/timing (*"3 steps, 10 minutes, one Hero Product"*) |
| **IG2** | **Contrarian Truth** | Caption | **Shares / Sends** | Challenge a common category habit (*"Most {category} products promise X and deliver Y."*) |
| **IG3** | **Relatable Cold-Open** | Caption / Reel | **Comments** | A hyper-specific moment your audience recognizes instantly |
| **IG4** | **Mini-Story / Tradition** | Caption | **Comments & Follows** | Origin story, founder story, or a ritual behind the product |
| **IG5** | **Listicle Carousel** | Carousel | **Saves** | *"4 things inside Hero Product (most people overlook #3)"* |
| **IG6** | **Before / After Ritual** | Carousel | **Saves & Follows** | Switching from the old routine to a better one |
| **IG7** | **Myth-Buster Carousel** | Carousel | **Shares / Sends** | *"3 {category} myths costing you results"* |
| **IG8** | **Steal-This Ritual Framework** | Carousel | **Saves** | *"The 3-Step {Your Brand} Weekly Routine"* |
| **IG9** | **Pattern-Interrupt Reel** | Reel | **Shares** | Visual texture/pour/unboxing + bold 3-sec on-screen claim |
| **IG10** | **How-I / Routine Teardown** | Reel | **Saves** | Step-by-step use or application of Product A |

---

## 3. Execution Steps

1. **Select SKU & Goal**: Confirm the product from `brand/products.json` and choose the target signal (`saves`, `shares`, `comments`, or `follows`).
2. **Draft the Hook (First 125 Characters)**:
   - Instagram hides everything after ~125 characters behind `"more"`.
   - Line 1 MUST land the payoff, tension, or specific number on its own without needing Line 2 to make sense.
   - Always output the exact character count of Line 1 (`[Hook: XX/125 chars]`).
3. **Draft the Body (Skimmable Beats)**:
   - One idea per caption. Short lines with white space between beats.
   - Reference the actual ingredients/features listed for the SKU in `brand/products.json`.
4. **If Planning a Carousel (5-to-7 Slides)**:
   - **Slide 1 (Hook + Open Loop)**: Promise headline + real product shot + `Swipe to hear me out >>`.
   - **Slide 2 (Problem Callout Pointers)**: 3 pointer lines (`•───`) naming the relatable problem.
   - **Slide 3 (Feature/Ingredient Spotlight)**: 4 callouts + 4-word conversational benefit below each.
   - **Slide 4 (What It Fixes)**: 3-4 checkmarks (`✓ Benefit one`, `✓ Benefit two`, `✓ Benefit three`).
   - **Slide 5 (Payoff & Brand CTA)**: Brand logo/seal + `SHOP TODAY` + store URL and contact from `brand/brand_tokens.json` + save/send prompt.
5. **Write One Clear CTA**:
   - Use a specific save or send trigger (*"Save this for your next routine"*, *"Send this to someone who needs it"*) + direct store link. Include the discount code and free-shipping threshold only if they are set in `brand/products.json` / `.env` (e.g. `FREE_SHIPPING_THRESHOLD`, `DISCOUNT_CODE`).
   - Never end with dead prompts like *"What do you think?"* or engagement bait (*"Comment YES"*).
6. **Size 3-5 Hashtags (2026 Sized Model, Not 30)**:
   - **1-2 Niche Tags** (10k-50k posts): `#YourBrandTag`, `#YourNicheTag`
   - **2 Mid-Tier Tags** (50k-500k posts): `#YourCategoryTag`, `#YourAudienceTag`
   - **1 Broad Tag** (500k+ posts): `#YourBroadTag`
   - Replace placeholders with niche tags from `brand/brand_tokens.json` or your own research.
7. **Run the Mandatory `humanizer` Pass**:
   - Before outputting, run all 4 passes from [humanizer/SKILL.md](/.agents/skills/humanizer/SKILL.md) to strip AI tells, check em-dash density, and verify ad-standards compliance.
