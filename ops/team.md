# Studio Roles & Decision Hats (`ops/team.md`)

This studio works identically whether **one founder wears all 4 hats** or **a team of specialists** splits them. Every approval gate (`G1`, `G2`, `G3/T4`) and drop-in folder (`brand/inputs/`) routes through these 4 clear hats:

| Hat | Owns | Input Drop Folder (`brand/inputs/`) | Approves | 1-Page Playbook |
|---|---|---|---|---|
| **Owner / CEO** | Budget, offers, pricing, final brand vetoes, live ad spend & public launches | `brand/inputs/ceo/` | **Tier `T4` HARD LOCK** (activating ads, live IG/FB publish, WhatsApp sends, live store edits) | [`docs/playbooks/ceo.md`](../docs/playbooks/ceo.md) |
| **Strategist** | Market hypotheses, competitor notes, channel mix, A/B tests | `brand/inputs/strategist/` & `brand/inputs/paid_ads/` | **Gate `G1`** (Strategy briefs, `Explore` creative bets) | [`docs/playbooks/strategist.md`](../docs/playbooks/strategist.md) |
| **Graphic Designer** | Packaging proofs, product cutouts, custom fonts, reference layouts | `brand/inputs/graphic_designer/` | **Gate `G2`** (Static & carousel craft, visual diffs) | [`docs/playbooks/graphic_designer.md`](../docs/playbooks/graphic_designer.md) |
| **Video Editor** | Raw B-roll clips, reference Reels, music/SFX, overlays | `brand/inputs/video_editor/` | **Gate `G2`** (Reels, voiceovers, safe zones, video effects) | [`docs/playbooks/video_editor.md`](../docs/playbooks/video_editor.md) |

> **Zero-Code Rule:** None of these roles need to touch Python or JSON. Drop assets in your folder or leave a note in Local HQ (`http://localhost:8765`), and the agents route and execute inside Docker.
