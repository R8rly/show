# SHOW ↔ audiovisual classification alignment — shared brief

Purpose: before r8rly.org approaches the Australian Classification Branch (and other regulators), find out exactly how the SHOW Standard v2.1 lines up with every audiovisual rating system it could be mapped to — in BOTH directions — and where it doesn't.

## Read first (SHOW itself)
- `/home/claude/show/SHOW-Standard-v2.1.md` — the four axes and level tables (S 0–6, H 0–5, O 0–5, W 0–10), content tags, axis independence.
- `/home/claude/show/platforms/SHOW-for-Platforms.md` — section 1.3 short-form rules (peak rule, audio counts, clips inherit), 1.4 platform examples, 1.5 parent ceilings + the current "closest AU film classification" table (Under 10 → G, 10–12 → PG, 13–15 → M, 16–17 → MA15+, labelled "not an official equivalence"), Part 2 flags (self-harm-ed, dangerous-challenge, bullying, gambling, scam), Part 3 youth account defaults.
- `/home/claude/show/show.json` and `/home/claude/show/skills/show-rate/SKILL.md` — machine-readable standard and the rating procedure.
Use SHOW's level tables exactly as written. Do not invent new levels.

## Two directions, every system
1. **System → SHOW.** For each rating/category/label in the system: what does the official definition permit, element by element, and what is the highest SHOW value on each axis consistent with it (S max, H max, O max, W max)? Which SHOW flags/tags would also be needed?
2. **SHOW → System.** For each SHOW axis level (S0…S6, H0…H5, O0…O5, W bands 0–2/3–4/5–6/7–8/9–10): what is the lowest rating in that system that content at that level would typically need? Mark "depends" where the system's answer turns on context (e.g. justification, treatment, realism, interactivity).
3. **Gaps.** (a) Things the system regulates that SHOW does not capture on its axes (e.g. coarse language, drug use, non-sexual nudity, horror/fear for young children, discrimination, simulated gambling/loot boxes, interactivity, in-game purchases, online interaction). (b) Things SHOW captures that the system ignores (e.g. Heat, WTF taboo dynamics). For each gap: severity (high/med/low for a regulator's confidence) and a suggested fix that does NOT change SHOW v2.1 levels (e.g. a content tag, a flag, scoring guidance, a jurisdiction-table entry).

## Rules
- Use primary/official sources (legislation, official guidelines, regulator pages, codes of practice). Cite a URL for every factual claim about a system. If a fact is from memory and you couldn't verify it, mark it `UNVERIFIED`.
- Note dates/versions (e.g. guidelines updated 2025/2026; Stage 1 reforms) — these change.
- Separate what the official text says from your interpretation. Mapping judgements are interpretation; label confidence high/med/low.
- Web: load tools with ToolSearch "select:WebSearch,WebFetch" if not already available. Use "standard" search mode by default.
- Write ONLY inside your own folder `/home/claude/show/analysis/classification-alignment/<your-area>/`. Do not edit any other repo file. Do not commit or push.

## Deliverables in your folder (exact names)
1. `system_to_show.csv` — columns:
   `system,jurisdiction,media,rating,official_summary,s_max,h_max,o_max,w_max,flags_tags_needed,fit,confidence,source_url,notes`
   (fit = clean | partial | poor; one row per rating/category; use `n/a` where the axis is not constrained by the system — and say why in notes)
2. `show_to_system.csv` — columns:
   `system,axis,level,lowest_rating,depends_on,confidence,notes`
   (one row per axis level per system)
3. `gaps.csv` — columns:
   `system,element,direction,severity,suggested_fix,source_url,notes`
   (direction = system_not_in_show | show_not_in_system | definitional_mismatch)
4. `report.md` — ≤1,200 words: how the system works (brief), headline fit, the 5 most important mismatches, recommended fixes, and a Sources list. Start with a 3-line summary.

Your final message back: the 3-line summary, the count of rows in each CSV, and anything you could not verify.
