# Target Audience & Buyer Personas (`brand/AUDIENCE.md`)

> Replace the placeholder personas, geographies, and thresholds below with your brand's customer intelligence. Skills (`paid-ads-campaign`, `paid-ads-creative`, `caption-writer`) read this file automatically.

---

## 1. Demographic & Geographic Profile

- **Primary Geographies**:
  - **Core Regions (High-Intent Markets):** `<Region / State / Metro 1>`, `<Region / State / Metro 2>`, `<Region / State / Metro 3>`
  - **Broad Expansion Markets:** `<Nationwide / International Tier-1 & Tier-2 Cities>`
- **Core Age Range**:
  - **Website Purchase (`PC`) Core Buyers:** `<e.g., 28–55 (adjust from Meta Analytics)>`
  - **Messaging / Discovery (`CTWA` / `LC`) Responders:** `<e.g., 24–54>`
- **Gender Split**: `<e.g., 65% Women / 35% Men, or All Genders>`
- **Average Order Value (AOV)**: Target `{{CURRENCY}} <target AOV>` (calibrated around your free-shipping threshold in `brand/brand_tokens.json`)

---

## 2. Core Buyer Personas

### Persona 1: `<"The Routine-Seeking Daily Buyer" — Name, Age, City>`
- **Background:** `<Lifestyle, daily habits, and purchase context>`
- **Pain Points:** `<Top 2–3 concrete frustrations your product solves>`
- **Desire:** `<What a successful outcome looks like in plain language>`
- **Hero Products:** `Hero Product A`, `Daily Essential B`
- **Key Conversion Trigger:** `<Ingredient transparency, value bundle, fast shipping, social proof>`

---

### Persona 2: `<"The Clean-Switch Household Shopper" — Name, Age, City>`
- **Background:** `<Family or household decision-maker profile>`
- **Pain Points:** `<Concerns with harsh additives, inconsistent quality, or high salon/clinic cost>`
- **Desire:** `<Safe, trustworthy everyday essentials for the household>`
- **Hero Products:** `Daily Essential B`
- **Key Conversion Trigger:** `<Safety assurances, clear usage instructions, repeat-order convenience>`

---

### Persona 3: `<"The Goal-Driven New Tester" — Name, Age, City>`
- **Background:** `<First-time brand explorer discovering via Reels or comparison ads>`
- **Pain Points:** `<Skeptical of exaggerated claims; wants proof before committing>`
- **Desire:** `<Low-friction entry SKU and honest timeline expectations>`
- **Hero Products:** `Hero Product A (Starter Size)`
- **Key Conversion Trigger:** `<Real customer reviews, before/after texture demo, welcome offer>`

---

## 2.5 Customer Win Points vs. Pain Points (From Reviews & Ratings)

> Populated during onboarding (`brand-setup`) and updated via `scripts/harvest_voc.py` from `brand/reviews.md`.

| Category | Exact Customer Themes / Quotes | How Campaigns Use This |
|---|---|---|
| **Win Points (Why Customers Love Us)** | `<e.g., "Lightweight non-sticky texture", "Gentle enough for daily use", "Noticeable difference in 2 weeks">` | Opening hooks, social proof callouts, review carousels |
| **Pain Points & Objections (Why Prospects Hesitate)** | `<e.g., "Worried about shipping cost on 1 bottle", "Skeptical of harsh hidden additives", "Unsure how much to use">` | Myth-reversal Reels, FAQ/how-to slides, storefront CRO fixes |

---

## 3. Seasonal Campaign & Marketing Hooks

| Season / Window | Consumer Mindset | Core Problems | Campaign Hook & Hero SKUs |
|---|---|---|---|
| **Q1 / New Year Reset** | Fresh routines, decluttering | Post-holiday dryness / fatigue | `"Reset Your Daily Routine"` • `Hero Product A` |
| **Spring / Summer** | Heat, humidity, travel-ready essentials | Sweat, oiliness, lightweight hydration | `"Light, Clean Everyday Care"` • `Daily Essential B` |
| **Festive / Peak Gifting** | Celebrations, gifting, camera-ready prep | Gift bundles, last-minute delivery | `"Thoughtful Ritual Gifting"` • `Hero Product A + Daily Essential B` |
| **Winter / Year-End** | Dry air, deep nourishment, restocking | Flakiness, barrier protection | `"Deep Seasonal Nourishment"` • `Hero Product A` |
