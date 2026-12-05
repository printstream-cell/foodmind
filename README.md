# FoodMind

**A personal food butler that answers "what to eat today" — not "where to buy".**

FoodMind is a hackathon build that puts three things into one decision loop: your personal dietary
memory, what is actually available nearby, and your nutrition structure. It ranks candidates,
compares the same dish across three delivery platforms *after* you pick, records the meal, and
learns from a single like or dislike.

```
voice / text → local long- & short-term profile → ambient + active GUI perception of nearby food
             → preference prediction + weighted ranking → user picks → 3-platform price compare
             → confirm eaten → nutrition record → like / dislike → preference update → next ranking
```

> Interface ships in Chinese for the first market; code, tests, docs and the demo video are in English.
> 中文说明见 [README.zh.md](README.zh.md)。

---

## Quick start

```bash
python3 -m pip install -r requirements.txt
streamlit run app.py
# open http://localhost:8501
```

The first run creates `foodmind.db` and seeds the demo data. To get back to a clean state, use
**Reset all demo data** in the sidebar.

### Self-tests (no browser needed)

```bash
python3 selftest.py                      # 27 pipeline assertions
python3 mcp_server.py --selftest         # 8 MCP protocol requests over 7 tools
python3 scripts/test_ui.py               # headless six-step UI walkthrough
python3 scripts/screenshot.py /tmp/shots # Playwright step screenshots (server must be running)
```

Latest run: `selftest 28/28`, `MCP 8/8`, UI walkthrough passes all six steps.

---

## Repository layout

```
foodmind/
├── app.py                 # Streamlit single-page, six-step UI
├── intent.py              # text → structured request (budget-band parsing, LLM switchable)
├── voice.py               # speech input: real transcription or preset clip fallback
├── memory.py              # profile statistics, persona labels, Bayesian preference, SQLite
├── perception.py          # active / ambient / vision paths → one candidate schema
├── recommendation.py      # weighted ranking, budget band, diversity constraint
├── nutrition.py           # ingredient-template nutrition estimate, dietary gaps
├── comparison.py          # same-dish check + payable price + platform ordering
├── mcp_server.py          # stdio MCP server, 7 tools for OpenClaw / Claude
├── skill/SKILL.md         # agent workflow definition
├── data/                  # deterministic mock data (reproducible from a seed)
│   ├── orders.json           # 68 orders / 60 days / 31 dishes / ¥26.9 average
│   ├── restaurants.json      # 36 nearby dishes, ¥12–44, with ingredient weights
│   ├── prices.json           # 36 three-platform quotes for the same SKU
│   ├── meituan_session.json  # active perception session (8 actions, 6 screens, 13 dishes)
│   └── ambient_events.json   # ambient screen-read events (11 reads, 9 unique)
├── assets/
│   ├── screens/              # 6 simulated delivery-app screens, watermarked
│   └── voice/                # preset query clip (local TTS, 9 s)
├── submission/               # English case page + pitch deck (static, self-contained)
│   └── media/                # screenshots, replay GIF, demo video (MP4), subtitles
├── scripts/                  # seed data, perception assets, UI test, screenshots, video
├── selftest.py               # end-to-end algorithm self-test
└── foodmind.db               # SQLite: preferences / feedback / recorded meals
```

---

## Six steps and what is actually computed

| Step | Screen | Computed, not written |
| --- | --- | --- |
| 1 Intent | Keyboard / voice tabs → occasion, budget band, taste, goal + JSON | Budget parser with five modes (range / around / cap / floor / default) |
| 2 Memory | 4 metric cards, 6 persona labels, taste radar, hour × weekday heatmap, cuisine / price band / top dishes / weekly trend, U_c table | Long-term L, short-term S, fatigue F, U_c, health score and label thresholds from 68 orders |
| 3 Perception | Active (replay + session timeline + per-screen shots) / ambient (event stream) / screenshot upload | Agent extracts visible fields; local catalog fills spice, ingredients, nutrition; all three paths emit one schema |
| 4 Ranking | Four modes, budget-band slider, band ruler, cards, factor breakdown | Weighted score, budget-band price factor, diversity penalty, live re-rank |
| 5 Compare | Three quote cards, breakdown, lowest / fastest / relation to band, advice | Same-dish check, payable price, ordering |
| 6 Health & feedback | Intake progress, 7-day category coverage, Bayesian panel, record table | Nutrition totals, gaps, `a/(a+b)` update written to SQLite |

### Core formulas

```text
U_c     = 0.50·L_c + 0.30·S_c + 0.20·C_c − 0.15·F_c     # C_c ∈ [-1,1]; negative = conflicts with this request
history = clip(0.90 · U_c_norm · (0.55 + 0.75·P_c))     # P_c from the local Beta posterior
score   = 100 · Σ wᵢ·fᵢ                                  # taste / history / rating / distance / price / nutrition
final   = score · (1 − 0.10 × same-cuisine count)        # diversity constraint
price   = 1.0 in band / 0.92 below lower / 1 − over-run ÷ width above upper
payable = item − promo + delivery + packaging
P       = a / (a + b), prior a=6, b=4 → 60%; like a+1, dislike b+1
```

Weights per mode (taste / history / rating / distance / price / nutrition):

| Mode | taste | history | rating | distance | price | nutrition |
| --- | --- | --- | --- | --- | --- | --- |
| Taste first | 34% | 26% | 10% | 4% | 10% | 16% |
| Balanced | 22% | 24% | 14% | 10% | 12% | 18% |
| Nutrition first | 10% | 12% | 10% | 6% | 10% | 52% |
| Cheapest | 12% | 12% | 10% | 8% | 48% | 10% |

> At the default band of ¥30–40, 12 of 36 candidates fall inside and 1 is filtered above the cap.
> Drag to ¥18–26 and only 14 remain selectable while 22 are filtered — re-ranked live.

### How the budget band is parsed

| User says | Parsed | Mode |
| --- | --- | --- |
| 30-40 / 30 to 40 / 30~40 | ¥30–40 | `range` |
| around 35 / 35-ish / just over 35 | ¥30–40 | `around` (±5) |
| no more than 25 / at most 30 | ¥18–25 | `cap` (upper × 0.72) |
| at least 40 | ¥40–60 | `floor` (lower × 1.5) |
| not mentioned | ¥25–35 | `default` |

---

## Two perception paths

Step 3's two paths are not the same thing twice — they solve different problems:

| | Active (agent operates the phone) | Ambient (passive screen reading) |
| --- | --- | --- |
| Trigger | When the user is actually deciding | Everyday browsing the user does anyway |
| Coverage | 6 screens, 13 dishes → 6 unique | 11 reads → 9 unique, spans apps |
| Fields | 6 per dish; spice and ingredients filled locally | 36% average completeness, ratings and distance often missing |
| Cost | Intrusive; needs accessibility / automation permission | Zero friction, but partial and repetitive |
| Role | Completes key fields before deciding | Widens the pool before deciding |

The active path in this demo is a **pre-recorded capture session** (simulated screens, simulated
device), not live phone control. The UI shows a 9-second replay (`submission/media/active_session.gif`), a
session timeline, and per-screen screenshots; every simulated screen carries a watermark and the
session JSON states its `driver` and `note`. The `vision` path is genuine once a vision model is
configured and you upload a real screenshot.

---

## Real, mock, and deliberately not built

| Capability | Status | Notes |
| --- | --- | --- |
| Intent parsing incl. budget band | ✅ real | Rule engine in `intent.py`, LLM optional |
| Voice input | 🟡 preset | Preset clip + known transcript; real transcription with `FOODMIND_ASR_KEY` |
| Long/short-term profile, fatigue, labels | ✅ real | Computed from 68 **mock orders** |
| Ranking, budget band, mode switch | ✅ real | Parameterised weights, not a static list |
| Nutrition estimate | ✅ real | Ingredient weights × reference table, output as a range |
| Three-platform payable price | ✅ real | Quotes are mock; arithmetic and ordering are real |
| Bayesian preference update | ✅ real | Written to SQLite, takes effect on the next ranking |
| Active perception | 🟡 recorded | Process and artefacts are inspectable, not live device control |
| Ambient perception | 🟡 mocked | Field sparsity modelled on real screen reads |
| Screenshot parsing | ⚙️ optional real | Multi-modal model with `FOODMIND_VISION_KEY` |
| Orders / merchants / quotes / recorded meals | 🟡 mock | UI labels the source everywhere |
| Automatic ordering on platforms | ⛔ not built | Decision and payment stay with the user |

Nothing simulated is passed off as live: Step 3 distinguishes recorded session / screen events /
real parsing, every Step 5 quote card carries a "mock quote" badge, and the footer states the data
source.

---

## OpenClaw / MCP integration

`mcp_server.py` is a zero-dependency stdio JSON-RPC server:

```json
{
  "mcpServers": {
    "foodmind": {
      "command": "python3",
      "args": ["/absolute/path/to/foodmind/mcp_server.py"]
    }
  }
}
```

Tools: `get_user_profile` · `observe_nearby_food` (`source=active|ambient|vision`) ·
`recommend_food` (`budget_min`/`budget_max`) · `estimate_nutrition` · `compare_food_prices` ·
`record_feedback` · `get_dietary_summary`

Verified: `initialize` / `tools/list` / `tools/call` all return protocol-correct responses (8/8),
with results wrapped in `content[].text`. Workflow definition in `skill/SKILL.md`.

Optional environment variables:

| Variable | Purpose |
| --- | --- |
| `FOODMIND_LLM_KEY` / `OPENAI_API_KEY` | Enable LLM intent parsing |
| `FOODMIND_ASR_KEY` | Enable real transcription (default model `whisper-1`) |
| `FOODMIND_ASR_BASE` / `FOODMIND_ASR_MODEL` | Speech gateway and model name |
| `FOODMIND_VISION_KEY` | Enable multi-modal screenshot parsing |
| `FOODMIND_VISION_MODEL` | Vision model, default `gpt-4o-mini` |
| `FOODMIND_LLM_BASE` | OpenAI-compatible gateway |

Without keys everything falls back to local rules, the preset clip and pre-parsed results — the UI
says so explicitly, and the main loop still runs end to end.

---

## Known limitations

1. Quotes are generated from one SKU, so same-dish checks trivially hold. A real integration must
   verify store, dish name and spec line by line.
2. Nutrition is an ingredient-template estimate; error comes from portion assumptions and cooking
   oil. Not medical advice.
3. Buying is not eating: only "confirm eaten" writes into `meals`.
4. Single-user demo (`demo-user-001`); no account isolation or concurrency control.
5. Active perception is a recorded session — real devices need Appium or an accessibility service.
6. Ambient events are mock data modelled on real partial reads; they contain no private content.
7. Seed data carries a version string; upgrading the seed rebuilds demo meals.

---

## Fonts and icons (why text once looked garbled)

Streamlit's icons come from `static/media/MaterialSymbols-Rounded.woff2`; each icon is a ligature
string such as `keyboard_arrow_right`. If that font fails to load, the Latin text is painted straight
over Chinese headings and looks like overlapping garbage. `app.py` handles this in two ways:

- `[data-testid="stIconMaterial"]` is set to `color: transparent` with `overflow: hidden`, so a
  missing font leaves a blank slot instead of text on top of a title;
- expander and sidebar chevrons are drawn with CSS pseudo-elements, not the icon font.

All data tables are native HTML tables (`.fm-tbl`) rather than canvas widgets, so Chinese text never
falls back to a boxed glyph.

---

## Demo materials

- `submission/index.html` — English case page (what it does, formulas, dual perception, video, screenshots, boundaries)
- `submission/deck.html` — 6-slide deck, one slide per step, every line in English with 中文 underneath (arrow keys / F for fullscreen); `submission/deck.pdf` for handing in
- `submission/media/demo_en.mp4` — 2:13 walkthrough, English narration and captions
  (the earlier Chinese-narration cut is not shipped: it was recorded before the date
  re-anchor fix and showed an empty "today"; use `demo_zh.srt` with the English video instead)
- `DEMO_SCRIPT.md` — 2.5–3 minute live demo script (English); `DEMO_SCRIPT.zh.md` for Chinese
- `submission/SCRIPT.md` — bilingual (EN / 中文) script aligned to the video timecodes and the deck slides
- `submission/media/demo_*.srt`, `demo_bilingual.vtt` — bilingual subtitles, rebuilt by `scripts/make_subtitles.py`

MIT licensed.
