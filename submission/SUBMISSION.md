# Submission package — FoodMind

Three fields the form asks for, plus everything needed to reproduce them.

| Field | Value |
| --- | --- |
| GitHub repository URL | https://github.com/printstream-cell/foodmind |
| Pitch deck URL | https://foodmind-demo.app.workbuddy.host/deck.html?sharecode=OZLFUSIVSE · PDF: https://foodmind-demo.app.workbuddy.host/deck.pdf?sharecode=OZLFUSIVSE |
| Demo video URL | https://foodmind-demo.app.workbuddy.host/media/demo_en.mp4?sharecode=OZLFUSIVSE |

Bilingual script (EN / 中文): https://foodmind-demo.app.workbuddy.host/script.html?sharecode=OZLFUSIVSE
Landing page for both links: https://foodmind-demo.app.workbuddy.host/?sharecode=OZLFUSIVSE
(file `index.html`; the deck and the player are one click away, all assets are relative paths)

The same three artefacts work offline: open `submission/index.html` in a browser — deck,
video, screenshots and the animated replay all load from disk with no server.

---

## 1. GitHub repository

Live at **https://github.com/printstream-cell/foodmind** (`main`, one semantic commit per module,
clean tree). To run it from a fresh clone:

```bash
git clone https://github.com/printstream-cell/foodmind.git
cd foodmind
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

**Commit history** (read top-down for the build order):

```
docs(media): 2:13 walkthrough, replay GIF/WebM and bilingual subtitles
docs(media): twelve six-step screenshots served by the case page
refactor: keep every media asset inside the submission bundle
docs: bilingual (EN / 中文) script aligned to the video and the deck
docs: record the live submission links
docs: regenerate screenshots and English walkthrough after the date re-anchor fix
fix(memory): re-anchor demo meals when the calendar day rolls over
docs: stable wording for commit history
docs: correct commit count in submission package
docs: submission package with the three form fields and reproduction steps
chore: one-shot GitHub push helper
docs+submission: screenshots, replay media, landing page, pitch deck
docs: README and demo script in English (Chinese kept alongside)
test: 27 pipeline assertions, MCP self-test and headless UI walkthrough
feat(mcp): zero-dependency MCP server and OpenClaw skill manifest
feat(ui): six-step Streamlit demo with voice input and budget-band ruler
feat(perception): ambient screen-reading plus active agent session
feat(engine): dietary memory, persona profile and explainable ranking
feat(data): 68 deterministic orders, 36 nearby candidates, 3-platform quotes
feat(core): per-dish nutrition estimate and cross-platform payable price
feat(intent): parse free text into scene, budget band, taste and goal
chore: project scaffold (deps, MIT license, Streamlit config, CI)
Initial commit
```

**What a reviewer finds at the root**

```
README.md              problem, six-step loop, formulas, honest capability table
DEMO_SCRIPT.md         2.5-minute spoken walkthrough, beat by beat
app.py                 the Streamlit demo (six steps, one page)
intent.py              需求 → scene / budget band / taste / goal
memory.py              dietary memory, fatigue, persona labels, Bayesian prefs
recommendation.py      six-factor scoring, budget-band price factor, diversity
perception.py          ambient screen-reading + active agent session
comparison.py          payable price across Meituan / Ele.me / Taobao Shangou
nutrition.py           per-dish nutrition estimate from ingredients
mcp_server.py          MCP stdio server, 8 tools, zero dependencies
skill/SKILL.md         OpenClaw skill manifest
selftest.py            28 assertions over the whole pipeline
scripts/               seed data, perception assets, screenshots, demo video, push
data/                  68 orders, 36 candidates, 3×36 quotes, 2 perception sessions
submission/            landing page, deck, this file
submission/media/      screenshots, replay GIF, narrated demo MP4, subtitles
```

Reproduce in three commands:

```bash
python3 -m pip install -r requirements.txt
python3 selftest.py              # 28/28
streamlit run app.py             # http://localhost:8501
```

The database is created on first run and seeded deterministically (seed `20261204`);
the sidebar reset returns to a clean state.

## 2. Pitch deck

`submission/deck.html` — 6 slides, one per step, every line paired EN / 中文; arrow-key navigation, self-contained CSS/JS, no build step. `submission/deck.pdf` is the same six pages, 16:9, print-ready.
Narrative: the stuck decision → why existing apps cannot answer it → the six-step loop →
the formulas → dual perception → the demo → honest boundaries → roadmap.
It embeds two screenshots and the 9-second replay animation, so it can be presented straight
from a browser or exported to PDF with the browser's print dialog.

## 3. Demo video

`submission/media/demo_en.mp4`.

- 2 min 13 s, 1280×904 — full UI frame on top, caption band below, Chinese-free narration in English
- Eight chapters, timestamps in `submission/media/demo_en.json`, mirrored in the landing page player
- Recorded from the running app with Playwright; narration synthesised locally; frames composited with ffmpeg
- Chapter starts: 1.4 · 10.8 · 30.0 · 50.3 · 71.3 · 89.0 · 105.5 · 118.3

## 4. Bilingual script and subtitles

`submission/SCRIPT.md` and `submission/script.html` pair every line: English on the left, Chinese on
the right, aligned to the video's eight timecodes and the deck's twelve slides, plus eight paired Q&A
answers. Subtitles are generated from the same table by `scripts/make_subtitles.py`, so the written
script and the subtitle files cannot drift apart:

| File | Content |
| --- | --- |
| `submission/media/demo_en.srt` | English only, 25 cues |
| `submission/media/demo_zh.srt` | Chinese only, 25 cues |
| `submission/media/demo_bilingual.srt` | English above Chinese |
| `submission/media/demo_bilingual.vtt` | WebVTT, also attached to the player in the landing page |

## Publishing

```bash
# the submission folder is a static site; serve it or publish it as-is
python3 -m http.server 8000 --bind 0.0.0.0   # from submission/
```

Live now at https://foodmind-demo.app.workbuddy.host/?sharecode=OZLFUSIVSE — the link serves
`index.html`; `deck.html`, `media/demo_en.mp4`,
`media/active_session.gif` and `media/shots/*.png` resolve as relative paths.

## Verification before submitting

| Check | Result |
| --- | --- |
| `python3 selftest.py` | 28/28 assertions |
| `python3 mcp_server.py --selftest` | 8/8 protocol requests |
| `python3 scripts/test_ui.py` | six steps, pick → compare → feedback, no exceptions |
| Database state | 0 feedback rows, Cantonese preference 60%, 3 meals 1730 kcal today |
| Screenshots | 12, regenerated from a clean database |

## Honest boundaries (also printed in the UI)

Real: intent parsing with budget bands, profile statistics, fatigue, persona labels,
ranking, nutrition estimate, payable price, Bayesian preference update, MCP protocol.
Mock: the 68 historical orders, 36 nearby dishes and three-platform quotes (deterministic seed),
the ambient screen-reading events, and the active agent session — a pre-recorded session,
not live phone control, with every simulated screen watermarked.
Optional real: speech-to-text and screenshot parsing once a key is configured.
Not built: real ordering and payment — the decision stays with the user.
