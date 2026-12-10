---
name: humanizer
description: Scrub AI tells, robotic vocabulary clusters, reveal bridges, staccato fragment stacks, and ad-standards compliance violations from captions, carousel slides, WhatsApp broadcasts, and ad copy. Includes a 4-pass rewrite workflow and --mode audit pre-publish scorecard.
---

# Copy Humanizer & Pre-Publish Auditor (`humanizer`)

*Adapted from [sergebulaev/instagram-skills](https://github.com/sergebulaev/instagram-skills) (`ig-humanizer` V3) and [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (`copy-editing`), MIT licensed. See THIRD_PARTY_NOTICES.md. Calibrated to your brand via `brand/` files (voice in [brand/VOICE.md](/brand/VOICE.md)).*

Use this skill before finalizing **any** caption, carousel slide text, WhatsApp message, or ad copy, or when the user asks to humanize, de-AI, or audit a draft.

---

## 1. The Four Humanizer Passes (Run in Order)

### Pass 1 - SCRUB (Vocabulary Density, Reveal Bridges & Dead Phrases)
1. **Always-Banned Single-Hit Phrases (Delete on Sight)**:
   - **Negative Parallelisms**: *"It's not just a product, it's a ritual"*, *"Not X, but Y"*.
   - **Reveal Bridges**: *"The result?"*, *"Here's the thing:"*, *"Here's what happened:"*, *"Let's talk about..."*, *"Plot twist:"*.
   - **Sincerity Announcements**: *"Let me be honest"*, *"Real talk"*, *"Not gonna lie"*, *"To be direct"*, *"Unpopular opinion:"*. State the fact flat instead.
   - **Corporate / AI Buzzwords**: *"game-changer"*, *"level up"*, *"deep dive"*, *"in today's fast-paced world"*, *"unlock the secret"*, *"delve"*, *"tapestry"*, *"testament"*, *"elevate"*, *"revolutionize"*.
   - **Engagement Bait**: *"Double tap if you agree"*, *"Comment YES below"*, *"Tag 3 friends"*, *"What do you think?"*.
2. **Density-Scored Vocabulary (Max 1 per paragraph; rewrite paragraph at 3+)**:
   - *significant, crucial, notably, comprehensive, robust, leverage, foster, landscape, nuanced, streamline, empower, harness, cultivate*.
3. **Em-Dash Cap (`—`)**:
   - Cap em dashes at **1 per 100 words** (max 1-2 per caption, max 1 per carousel slide). Replace excess em dashes with a comma, colon, parentheses, or line break. Never split them into staccato periods.

### Pass 2 - RHYTHM (Anti-Uniformity Guard Without Staccato Drama)
- **Ban Staccato Humanizer Tells**: Rewrite artificial fragment runs like *"No drama. No mess. Just results."* or *"Simple. Pure. Effective."* or one-word drama lines (*"Still."*, *"Period."*) into natural conversational sentences (unless quoting an existing approved creative headline verbatim).
- **Fix Machine-Flat Paragraphs**: If every sentence in a paragraph has the exact same word length and cadence, vary one sentence naturally. Keep clean line breaks between distinct beats.

### Pass 3 - ADD (Grounded Specificity)
Replace vague adjectives (*"quality ingredients"*, *"affordable price"*, *"great results"*) with concrete facts from [brand/products.json](/brand/products.json) and approved creatives:
- **Named Ingredients/Features**: Name the exact ingredients or features on the label (e.g. *Ingredient 1, Ingredient 2 & Ingredient 3 for Product A*).
- **Specific Numbers & Formats**: `{size} ({{CURRENCY}}{price})`, free-shipping threshold and discount code only if configured in `brand/products.json` / `.env`.
- **Conversational Register**: Match the voice defined in `brand/VOICE.md` (punchy, warm, grounded) rather than generic marketing speak.

### Pass 4 - SELF-CHECK & AD-STANDARDS COMPLIANCE GATE
Before returning the final text, verify:
1. **Did Passes 1-3 accidentally flatten the warmth or introduce staccato fragments?** If so, restore natural flow.
2. **Ad-Standards Check ([brand/COMPLIANCE.md](/brand/COMPLIANCE.md); e.g. ASCI in India, FTC in the US, ASA in the UK)**:
   - Zero permanent cure or guaranteed-result claims.
   - Zero *"100% Chemical-Free"* claims (use the compliant phrasing in `brand/COMPLIANCE.md`).
   - Zero fairness/whitening or other prohibited appearance claims.

---

## 2. Audit Mode (`--mode audit`)

When asked to audit a draft caption or post, output this structured scorecard:

```markdown
### Pre-Publish Audit Scorecard
- **First-125-Char Hook**: [PASS/FAIL] - (XX/125 chars) Stands alone before "more" fold?
- **AI Tell Density**: [PASS/FAIL] - Any banned reveal bridges, negative parallelisms, or 3+ buzzword clusters?
- **Em-Dash Count**: [PASS/FAIL] - Within ≤1 per 100 words?
- **Product & Ingredient Specificity**: [PASS/FAIL] - Uses real ingredients/prices from `brand/products.json`?
- **Hashtag & Emoji Sizing**: [PASS/FAIL] - 3-5 sized hashtags and ≤3 intentional emojis?
- **Ad-Standards Compliance**: [PASS/FAIL] - No unsubstantiated cure, fairness, or "chemical-free" claims (see brand/COMPLIANCE.md)?
- **Reader Verdict**: [Reads Human & On-Brand / Needs Touch-Up / Reads AI]
```
