# FoodMind — live demo script (2.5–3 minutes)

Chinese version: [DEMO_SCRIPT.zh.md](DEMO_SCRIPT.zh.md)

## 30-second pre-flight

```bash
cd foodmind
streamlit run app.py
```

1. Click **Reset all demo data** in the sidebar — preference starts at 60%, feedback count at 0.
2. Make sure you are on Step 1 with the default query in the box, and that the preset clip in the
   voice tab plays (0:09).
3. Browser zoom 100%, window height ≥ 900 px, otherwise full cards are cut off.
4. If the room has no network, open `submission/media/active_session.gif` separately as a backup — it is
   the Step 3 replay.

---

## Timeline

| Time | Screen | Action | What to say |
| --- | --- | --- | --- |
| 0–20 s | — | Stay on Step 1 | Three pains: you never know what to eat; prices are opaque across three apps; long-term delivery food is nutritionally lopsided. Platforms solve "where to buy". We solve "what to eat, is it worth it, is it healthy". |
| 20–45 s | Step 1 | Switch to **Voice input**, play the preset clip → **Start with the preset clip** | One sentence is enough: speech becomes text, and the agent extracts **lunch, ¥30–40, less spice, balanced**. Note the budget is a *band*, not a point — people think about money in ranges. Be explicit: without an ASR key this is a preset clip, not live microphone transcription. |
| 45–80 s | Step 1 → 2 | **Next** | Read the memory: **68 orders, 60 days, 31 dishes, ¥26.9 average**, Sichuan & Hunan at 34%. But **3 of the last 7 orders were Sichuan/Hunan and 2 were Cantonese** — so this recommendation cannot just follow long-term taste. |
| 80–100 s | Step 2 | Point at the labels, radar, heatmap | "A persona is not one label, it is five pieces of evidence": six labels all computed (heavy oil 0.62, vegetable gap 20%, price-aware, 54% repeats…); the heatmap shows Thursday dinner is the densest slot. Then U_c: long-term 0.5 + short-term 0.3 + request 0.2 − fatigue 0.15. Sichuan/Hunan gets a *negative* request term, Cantonese overtakes at 1.0. |
| 100–130 s | Step 3 | Watch the **active** replay and session timeline → switch to **ambient** | Two paths, two problems: **ambient** reads screens during normal browsing — broad coverage, incomplete fields (11 reads, 9 unique, 36% average completeness); **active** has an agent actually drive the phone — 8 actions, 6 screens, 13 dishes, filling in ratings and distance. ⚠️ Say it plainly: this is a **pre-recorded capture session** on simulated screens, not a live device right now; production needs Appium or an accessibility service. |
| 130–165 s | Step 4 | Click **Nutrition first**, then **Cheapest**, then drag the band to ¥18–26 | Same 36 candidates, ranking changes immediately: balanced puts egg-beef rice first at 89; nutrition pushes the quinoa shrimp bowl to 92. Narrow the band to ¥18–26 and selectable drops from 35 to 14, 22 filtered. The **budget band** also acts as a filter: ¥36 sits inside, ¥44 is cut. |
| 165–195 s | Step 5 | Pick the first dish → comparison opens | "Comparison only after you choose": Meituan ¥33 / Taobao Shangou ¥33 / JD Delivery ¥38 — ¥5 saved, fastest 30 minutes. The page also states the relation to your band: inside ¥30–40, ¥7 below the cap. Quotes are mock; **the arithmetic is real**. |
| 195–225 s | Step 6 | Click **Like** → **See how the ranking changed** | The loop closes: Cantonese preference 60% → 63.6% (66.7% after two more likes), written into SQLite, and Step 4 scores move immediately. Next to it, dietary structure: vegetables on 4 days, fruit 2, legumes 3, 3.3 g fibre/day — so the next meal recommendation raises vegetable share. |
| 225–240 s | — | Open **Full loop and capability boundaries** | Close: personal memory + environment perception + health goal in one cross-platform decision system that optimises for the user. Every mock is labelled; nothing pretends to be a platform integration. |

---

## Four technical details worth pointing at

1. **C_c can be negative.** "Too much spice lately" makes Sichuan/Hunan's request match negative,
   dropping U_c from 1.0 to 0.458 — a subtraction, not a filter bolted on afterwards.
2. **The budget is a band.** `no more than 25 / around 35 / at least 40` parse into three different
   bands (¥18–25 / ¥30–40 / ¥40–60); the price factor scores 1.0 inside, 0.92 below the lower bound,
   and decays by over-run above the cap.
3. **Diversity constraint.** From the second dish of the same cuisine, 10% is deducted, so the list
   is not flooded by one cuisine — visible under "why this one".
4. **Feedback is multiplicative.** `history = 0.90 × U_c × (0.55 + 0.75 × P)`, so a like changes the
   score, not just the copy.

---

## Likely questions

**Q: Are the three platforms really integrated?**
No. Quotes are built-in mock data and every quote card is badged "mock quote". Real integration
plugs into the adapter in `comparison.py`; the signature is already final (item, promo, delivery,
packaging).

**Q: Is active perception real device control?**
It is a **recorded capture session**: the action sequence, coordinates, timings and per-screen
fields are fixed in `data/meituan_session.json`, simulated screens are watermarked, and the UI states
"not live device". Swapping in Appium or an accessibility service changes only that step — the
candidate pool downstream keeps the same schema, which is exactly why it was designed as one schema.

**Q: Why split ambient and active perception?**
Ambient screen reading is zero-friction and broad but incomplete (36% average completeness here) —
without price and distance you cannot compare. Active perception is complete but intrusive and needs
permissions. So the product logic is: widen the pool passively during the day, complete key fields
before the decision.

**Q: Is the ranking hard-coded?**
No. 36 candidates, 6 factors, 4 weight sets, all computed live. The self-test contains the control:
on the same data without "less spice", Sichuan/Hunan still ranks first on U_c; with it, Cantonese
overtakes at 1.0. That is request-driven, not script-driven.

**Q: Is the voice input live?**
With `FOODMIND_ASR_KEY` (or `OPENAI_API_KEY`) it posts to `/audio/transcriptions` for real
transcription. Without a key it plays the bundled clip with a known transcript, and the UI says
"no speech-to-text credentials configured, so local recordings cannot be transcribed".

**Q: Is the nutrition data trustworthy?**
Ingredient weights × per-100 g references, output as a range, labelled "not medical advice". A real
product needs restaurant recipes or portion estimation from photos.

**Q: Can this ship?**
Engineering-wise yes: `mcp_server.py` is a standard MCP server (8/8 self-test) and `skill/SKILL.md` is
an executable agent workflow. What is missing is platform authorisation and anti-scraping compliance —
a business and legal question, not an algorithmic one.

---

## Sprint scoreboard

| Area | Planned | Delivered |
| --- | --- | --- |
| Data | 60+ orders / 30 dishes / three-platform quotes / nutrition table | ✅ 68 orders over 60 days, 31 dishes, 36 dishes nearby, 36 × 3 quotes, 40+ ingredient entries |
| Core algorithms | profile, statistics, ranking, pricing | ✅ `memory.py` / `recommendation.py` / `comparison.py`, including the budget band |
| Nutrition & feedback | kcal range, coverage, Bayesian | ✅ `nutrition.py` + SQLite feedback table |
| Streamlit | six modules, one continuous flow | ✅ single page, six steps, sidebar navigation, voice tab |
| Perception demo | active / ambient paths + visualisation | ✅ 6 simulated screens, 8-step session, 9-second replay GIF/WebM, screen-read event stream |
| Tests | end-to-end walkthrough | ✅ algorithms 28/28, MCP 8/8, UI six steps, every screenshot reviewed |
