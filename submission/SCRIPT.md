# FoodMind — bilingual script

Everything below is aligned to two artefacts: the recorded walkthrough
(`media/demo_en.mp4`, 2 min 13 s) and the deck (`deck.html`, 12 slides).
English and Chinese are paired sentence by sentence, so the same page works as
a teleprompter, a subtitle source, or a handout.

**How to use it**

| I need to… | Use |
| --- | --- |
| Narrate over the video | Part A — each block starts at a timecode you can read off the player |
| Present the deck live | Part B — one block per slide, with the on-screen points listed first |
| Add subtitles to the video | `media/demo_en.srt`, `media/demo_zh.srt`, `media/demo_bilingual.srt` (SRT), `media/demo_bilingual.vtt` (WebVTT) |
| Answer judge questions | Part D — eight questions, paired answers |

Speaking pace used throughout: about 145 English words per minute, or about
4.2 Chinese characters per second. If you run long, drop the sentences marked
*(optional)*.

---

## Part A · The demo video, segment by segment

Video: `media/demo_en.mp4` · 1280×904 · 2:12.7 · eight chapters.

### 00:00 – 00:10 · Opening (Step 1, cover frame)

**On screen** — Step 1 of the app, the sentence input box and the four parsed cards.

> This is FoodMind, a delivery assistant that remembers what you have eaten. It does not ask where to buy. It answers what to eat today.

> 这是 FoodMind，一个记得你吃过什么的点外卖助手。它不问你去哪里买，它只回答今天吃什么。

### 00:10 – 00:30 · Voice input becomes a structured request

**On screen** — the voice tab, the preset clip playing, then the four cards: occasion, budget band, taste, goal.

> One sentence is enough. Lunch is undecided, budget is thirty to forty, and I have had too much spice lately. Speech becomes text, and the agent extracts occasion, budget band, taste and a nutrition goal. Note the budget is a band, not one number.

> 一句话就够了。午饭还没想好，预算三十到四十，最近辣的吃太多了。语音变成文字，Agent 从中抽出场景、预算区间、口味和营养目标。注意，预算是区间，不是一个数。

*(optional)* Add: “Thirty to forty, not thirty-five — the lower bound protects quality, the upper bound protects your wallet.” / “三十到四十，不是三十五——下限保品质，上限保钱包。”

### 00:30 – 00:50 · The memory: 68 orders, 60 days, 31 dishes

**On screen** — Step 2: four metric cards, six persona labels, the taste radar, the weekday heatmap, the weekly trend.

> Then it reads your memory: sixty-eight orders across sixty days, thirty-one distinct dishes. Sichuan and Hunan is thirty-four percent, but you have had it three times in the last seven days, so spice fatigue is already inside the formula. It will not simply push spicy food again.

> 然后它去读你的记忆：六十天、六十八单、三十一种菜。川湘菜占三成四，但最近七天已经吃了三次，所以辣度疲劳已经算进公式里了。它不会再把辣的推给你。

*(optional)* Add: “Six labels, each one printing its own evidence — heavy oil 0.62, night eating seven orders, a vegetable gap of twenty percent.” / “六个标签，每个都带着自己的判断依据——重油 0.62、夜宵七单、蔬菜缺口两成。”

### 00:50 – 01:11 · Two perception paths

**On screen** — Step 3: the replay animation on the left, the session timeline on the right; then the ambient view.

> What it sees is not a web page, it is a phone screen. On the left, ambient sensing reads screens in the background: broad coverage, incomplete fields. On the right, active sensing drives the phone itself: six screens, thirteen dishes, prices and distances filled in.

> 它看到的不是一个网页，而是一块手机屏幕。左边是伴随感知，在后台读屏：覆盖面广，但字段残缺。右边是主动感知，直接驱动手机：六屏、十三个菜品，价格和距离都补齐了。

*(optional)* Add: “Nine of eleven reads survive deduplication, thirty-six percent complete — that is why the second path exists.” / “十一次读屏去重后剩九条，完整度三成六——这就是为什么还需要第二条通路。”

### 01:11 – 01:29 · Ranking, live

**On screen** — Step 4: budget-band ruler, candidate cards, then switching nutrition / cheapest / balanced.

> Thirty-six candidates scored live on six factors. Switch to nutrition first and the quinoa shrimp bowl jumps to the top. Switch to cheapest and the order changes again. Anything outside your budget band is cut, not quietly ranked lower.

> 三十六道候选，六个因子实时打分。切到营养优先，藜麦虾仁碗立刻跳到第一。切到省钱优先，排序又变了。预算区间之外的直接剔除，而不是悄悄排在后面。

### 01:29 – 01:45 · Price comparison, last

**On screen** — Step 5: three platform cards, the payable breakdown, the cheapest tag, the gap to the band.

> Only after you choose does it compare prices. For the same dish, each platform's payable price is split into item, discount, delivery and packaging. The cheapest is marked on the spot, so you never do that arithmetic yourself.

> 你选定之后，它才去比价。同一道菜，每个平台的实付价拆成商品、优惠、配送、包装四项。最低价当场标出来，这笔账不用你自己算。

### 01:45 – 01:58 · One tap, and the next ranking differs

**On screen** — Step 6: today's intake, the 7-day category coverage, then the like button; the Cantonese preference moves 60% → 63.6%.

> Tap like when you are done. The Cantonese preference moves from sixty to sixty-three point six percent, written into the local database, and the next ranking changes immediately.

> 吃完点个喜欢。粤菜偏好从六成走到六成三，写进本地数据库，下一次排序立刻不同。

### 01:58 – 02:13 · Boundaries

**On screen** — the capability table, then the closing frame.

> Every simulated figure is labelled at the source, nothing pretends to be a live platform feed. The comparison is real, the algorithm is real, the preference learning is real. The decision stays with you.

> 每个模拟数字都标了来源，没有假装成平台的实时数据。比价是真的、算法是真的、偏好学习是真的。决策权始终留给你。

---

## Part B · The deck, slide by slide

12 slides · about 25 seconds each · roughly 5 minutes if you take every optional line.

### Slide 01 · Cover — “It never asks where to buy”

**On screen** — title, one-line positioning, four chips: OpenClaw Skill + MCP, SQLite local memory, ambient + active perception, six computed steps.

> FoodMind is a personal food butler. It remembers what you ate, it sees what is actually around you, and only then does it compare prices. The whole demo runs today, on your laptop.

> FoodMind 是一个私人饮食管家。它记得你吃过什么，看得清附近真实有什么，最后才去比价。整个演示今天就能跑起来，就在你的笔记本上。

### Slide 02 · Problem — three things, no single app

**On screen** — three columns: your history / nearby supply / today's gap; the ten-minute loop underneath.

> Three things decide this meal: your history, the nearby supply, and today's nutrition gap. No single app holds all three. So the loop becomes: open three apps, scroll, compare by feel, order the same few dishes — ten minutes a day, and the sixty-day trend gets worse.

> 决定这一餐的有三件事：你的历史、附近的真实供给、今天的营养缺口。没有任何一个 App 同时具备。于是流程变成：打开三个 App、滑动、凭感觉比较、又点了老几样——每天十分钟，六十天的趋势越来越差。

### Slide 03 · Insight — conversion versus trajectory

**On screen** — what ranking rewards vs what the user needs; the bet line.

> The feed optimises conversion. The more fried and spicy you order, the more it pushes. What you need is a decision that holds last month's taste, last week's fatigue and today's nutrition gap at once — and then a price check, not a price hunt.

> 信息流优化的是转化率：你越点重油重辣，它越推重油重辣。你真正需要的，是一个能同时装下上月口味、上周疲劳和今天营养缺口的决定——然后是比价，而不是找价。

### Slide 04 · The loop — six steps, all computed

**On screen** — six numbered steps with their formula tags.

> Six steps. Intent, memory, perception, ranking, comparison, learning. Every number on screen is computed — none of it is written into the copy. The MCP layer exposes the same pipeline as eight tools, so an agent can run it without the UI.

> 六步：意图、记忆、感知、排序、比价、学习。屏幕上每个数字都是算出来的，没有一个是写死的文案。同一套链路通过 MCP 以八个工具暴露，Agent 不用界面也能跑。

### Slide 05 · Memory — what six weeks actually say

**On screen** — 68 orders / 34% Sichuan-Hunan / 47 out of 100; U_c formula; the label list.

> Sixty-eight orders, sixty days, thirty-one distinct dishes, fifty-four percent repeats. Sichuan and Hunan is thirty-four percent — and three of the last seven orders, so fatigue is already inside the formula. Health score forty-seven out of a hundred: vegetables in twenty percent of main meals, three point three grams of fibre a day.

> 六十八单、六十天、三十一种菜，复购五成四。川湘菜占三成四，而且最近七单里有三单，所以疲劳已经进了公式。结构健康分四十七：正餐里含蔬菜的只有两成，膳食纤维每天三点三克。

### Slide 06 · Algorithm — weighting you can open up

**On screen** — the four formulas, then the weight table for four modes.

> Preference is a weighted sum, not a label: long-term taste, last seven days, a conflict term for this request, minus a fatigue penalty. Switching mode swaps the whole weight vector, so re-ranking is instant and reproducible — no patched-up ifs.

> 偏好是一个加权和，不是标签：长期口味、近七天、与本次需求的冲突项，再减去疲劳惩罚。切换模式是整组权重一起换，所以重排即时且可复现——不是打补丁的 if。

### Slide 07 · Budget as a band

**On screen** — the five parse modes; the live effect numbers.

> “Around thirty-five” and “under thirty-five” are different constraints. A single number forces the price factor to chase the minimum: you get cheap, not right. A band rewards the inside and still filters absurd outliers — at the default band, twelve of thirty-six candidates qualify and one is cut above the cap.

> “三十五左右”和“不超过三十五”是两种不同的约束。一个数字会逼着价格因子去追最低价：你得到的是便宜，不是合适。区间奖励带内、也过滤离谱的越界——默认区间下三十六道里十二道合格，一道因超上限被剔除。

### Slide 08 · Perception — two senses, deliberately different

**On screen** — ambient box and active box; the replay animation above.

> Ambient sensing reads screens in the background: zero friction, spans apps, but ratings and distance are usually missing. Active sensing drives the phone itself: eight actions, six screens, thirteen dishes, six fields each — precise, but intrusive. So we sweep first, then complete.

> 伴随感知在后台读屏：零打扰、能跨 App，但通常缺评分和距离。主动感知直接驱动手机：八个动作、六屏、十三个菜品、每条六个字段——精确,但有打扰。所以先扫面，再补齐。

### Slide 09 · Recommendation — ranking you can take apart

**On screen** — a recommendation card with its factor breakdown; then the price step.

> Every card exposes its factors: score, where the price sits in your band, the kcal range, protein and fibre, and the two or three reasons that moved it up. Then — and only then — the same dish across three platforms, with the gap to your band stated in yuan.

> 每张卡片都摊开自己的因子：分数、价格在区间里的位置、热量区间、蛋白与纤维，以及把它顶上去的两三条理由。然后——也只有然后——才去比同一道菜在三个平台的价，并把与预算带的差额写成具体金额。

### Slide 10 · Feedback — one tap, different next ranking

**On screen** — prior 60% → 63.6% after one like → 54.5% after one dislike; the note that meals feed nutrition too.

> One like moves Cantonese from sixty to sixty-three point six percent, written into the local database. That posterior feeds the history weight, history feeds the score, and Step 4 reorders on the next render. Confirmed meals write into nutrition from the same record, so the health view and the ranking are not two separate storylines.

> 一次“喜欢”把粤菜从六成推到六成三点六，写进本地库。这个后验喂给历史权重，历史权重喂给分数，Step 4 下一次渲染就重排。确认食用的餐也写进营养，用的是同一条记录——健康视图和排序不是两条各自为政的故事线。

### Slide 11 · Reality check

**On screen** — the capability table with Real / Preset / Mock / Optional / Not built.

> The first question this demo gets is “is this real”. So: intent parsing, profile, ranking, nutrition, payable price and the Bayesian update are computed live — twenty-eight assertions cover them. The orders, quotes, ambient events and the phone session are mock, from a fixed seed, labelled in the UI. Screenshot parsing becomes real with a vision key. Ordering is deliberately not built.

> 这个演示最常被问的是“这是真的吗”。所以：意图解析、画像、排序、营养、实付价、贝叶斯更新都是实时算的，二十八条断言覆盖它们。订单、报价、伴随事件和手机会话是 Mock，固定种子生成，界面上逐处标注。截图解析配了视觉模型就是真的。下单我们刻意不做。

### Slide 12 · Next

**On screen** — three roadmap cards; two-command reproduce line.

> Two more weeks buys three things: Appium on a real device instead of recorded sessions, real coupons and dynamic delivery pricing, and per-account memory with dish fields only — export and erase on demand. Meanwhile it runs from two commands, and the whole thing is MIT licensed.

> 再给两周，能做三件事：用 Appium 上真机，替掉预录会话；接入真实优惠券与动态配送价；把记忆按账户隔离，只留餐品字段，可导出、可清除。眼下它两条命令就能跑，全部 MIT 许可。

---

## Part C · 30-second version (no video, no slides)

> FoodMind answers one question: what to eat today. It reads sixty days of your own orders, sees the real nearby supply through two perception paths, and ranks by six explainable factors inside a budget band. Price comparison comes last, because price is the cheapest thing to compute and the worst thing to start with.

> FoodMind 只回答一个问题：今天吃什么。它读你自己六十天的订单，用两条感知通路看清附近真实供给，在预算区间内按六个可解释因子排序。比价放在最后——因为价格是最容易算、也最不该拿来做起点的那件事。

---

## Part D · Q&A, paired

**1. Is this real, or is it a mock?**
> The algorithms are real and reproducible: intent parsing, profile statistics, fatigue, ranking, nutrition estimates, payable price, Bayesian updates. What is mocked is the input side — sixty-eight orders, thirty-six nearby dishes, the three-platform quotes and the phone session — all generated from a fixed seed and labelled on screen. Twenty-eight self-test assertions cover the real half.

> 算法是真的、可复现的：意图解析、画像统计、疲劳、排序、营养估算、实付价、贝叶斯更新。被 Mock 的是输入侧——六十八单、三十六道附近菜、三平台报价、手机会话——都是固定种子生成，界面上逐处标注。二十八条自检断言覆盖真实的那一半。

**2. Why not just use the platform's recommendation?**
> Because it optimises conversion, not your sixty-day trajectory. It cannot see your other two apps, and it has no reason to tell you that you have eaten Sichuan food three times this week.

> 因为它优化的是转化率，不是你的六十天趋势。它看不到你另外两个 App，也没有理由告诉你这周已经吃了三次川菜。

**3. How do you get phone-screen data, and is it legal?**
> Ambient sensing only extracts dish fields — name, price, rating, distance — never raw screen text, and nothing leaves the device. Active sensing needs an accessibility or automation permission the user grants explicitly, and it is the user's own phone and own account. In the demo both are recorded sessions, watermarked as simulated; real devices would use Appium or an accessibility service.

> 伴随感知只提取餐品字段——名称、价格、评分、距离——不留原文，也不出本机。主动感知需要用户显式授权的无障碍或自动化权限，操作的是用户自己的手机和账号。演示里两条都是预录会话，打了仿真水印；真机走 Appium 或无障碍服务。

**4. Why is the budget a band and not a number?**
> “Around thirty-five” and “under thirty-five” are different constraints, and collapsing them into one number makes the price factor chase the minimum — you get cheap, not right. A band lets the system reward the inside and still cut absurd outliers.

> “三十五左右”和“不超过三十五”是两种约束，压成一个数会让价格因子去追最低价——得到便宜，不是合适。区间既能奖励带内，也能剔除离谱的越界。

**5. What happens with a brand-new user, no history?**
> The profile falls back to priors: fifty-fifty cuisine preference, no fatigue, and the ranking leans on rating, distance and the request itself. Every confirmed meal and every like starts moving the posterior within one session.

> 画像回落到先验：菜系偏好五五开、没有疲劳，排序靠评分、距离和本次需求。每一次确认食用、每一个“喜欢”，都会在一次会话内把后验推动起来。

**6. Does it place the order for me?**
> No, deliberately. It ends at a decision and a price, and hands both back. Payment and ordering stay with the user — that is a product boundary, not a missing feature.

> 不做，是刻意的。它停在“决定 + 价格”，然后交回给你。支付和下单留在用户手里——这是产品边界，不是缺失的功能。

**7. Why two perception paths instead of one?**
> They fail differently. Ambient is cheap and wide but incomplete — thirty-six percent of fields. Active is precise but intrusive and needs permission. Sweeping first and completing second keeps the cost where the decision is.

> 它们的失败方式不同。伴随便宜、面广，但字段只有三成六；主动精确，但打扰且要权限。先扫面、再补齐，把成本花在真正要做决定的那一刻。

**8. What would two more weeks buy?**
> Real device control instead of recorded sessions, real coupons and dynamic delivery pricing with per-item same-dish verification, and multi-account memory isolation. The ranking engine and the composition layer would not change.

> 真机控制替掉预录会话、真实优惠券与动态配送价并逐项校验同款、记忆按账户隔离。排序引擎和整个编排层不用改。

---

## Subtitles

Generated from the same table as Part A, by `scripts/make_subtitles.py`:

| File | Content |
| --- | --- |
| `media/demo_en.srt` | English only |
| `media/demo_zh.srt` | Chinese only |
| `media/demo_bilingual.srt` | English line above the Chinese line |
| `media/demo_bilingual.vtt` | Same content as WebVTT, for browsers and HTML5 players |

25 cues, first at 00:01.41, last ends 02:12.45. Regenerate after re-recording with
`python3 scripts/make_subtitles.py`.
