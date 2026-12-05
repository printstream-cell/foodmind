# Submission package — FoodMind

Three fields the form asks for, plus everything needed to reproduce them.

| Field | Value |
| --- | --- |
| GitHub repository URL | `https://github.com/<your-github-user>/foodmind` — folder is already a git repo with a full commit history; run `./scripts/push_to_github.sh <your-github-user>` to create and push it (this machine has no GitHub credentials) |
| Pitch deck URL | `<site-link>/deck.html` — 12-slide HTML deck in `submission/deck.html`; a PDF export is not required because the deck is a self-contained page |
| Demo video URL | `<site-link>/media/demo_en.mp4` — 2 min 13 s, 1280×904, H.264 + AAC, English narration; local copy at `docs/media/demo_en.mp4` |

`<site-link>` is the public link returned by the publish step for the `submission/` folder
(a fresh deploy of that folder; see *Publishing* below). If the sandbox is unavailable and the
publish cannot complete, the same three files work offline: open `submission/index.html`
in a browser — deck, video, screenshots and the animated replay are all relative paths,
so they load from disk with no server.

---

## 1. GitHub repository

The folder `foodmind/` is a ready-to-push repository (`main`, one semantic commit per module, clean tree).

```bash
cd foodmind
./scripts/push_to_github.sh <your-github-user>          # with gh CLI: creates the repo and pushes
# or, without gh:
#   create an empty repo at https://github.com/new?name=foodmind
#   git remote add origin git@github.com:<your-github-user>/foodmind.git
#   git push -u origin main
```

**Commit history** (read top-down for the build order):

```
docs: submission package and form fields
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
docs/                  screenshots, replay GIF/webm, narrated demo MP4
submission/            landing page, deck, video, this file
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

`submission/deck.html` — 12 slides, arrow-key navigation, self-contained CSS/JS, no build step.
Narrative: the stuck decision → why existing apps cannot answer it → the six-step loop →
the formulas → dual perception → the demo → honest boundaries → roadmap.
It embeds two screenshots and the 9-second replay animation, so it can be presented straight
from a browser or exported to PDF with the browser's print dialog.

## 3. Demo video

`docs/media/demo_en.mp4` (also `submission/media/demo_en.mp4`).

- 2 min 13 s, 1280×904 — full UI frame on top, caption band below, Chinese-free narration in English
- Eight chapters, timestamps in `docs/media/demo_en.json`, mirrored in the landing page player
- Recorded from the running app with Playwright; narration synthesised locally; frames composited with ffmpeg
- Chapter starts: 1.4 · 10.8 · 30.0 · 50.3 · 71.3 · 89.0 · 105.5 · 118.3

## Publishing

```bash
# the submission folder is a static site; serve it or publish it as-is
python3 -m http.server 8000 --bind 0.0.0.0   # from submission/
```

The published link serves `index.html`; `deck.html`, `media/demo_en.mp4`,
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
