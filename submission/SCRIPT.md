# FoodMind — bilingual script

Everything below is aligned to two artefacts: the recorded walkthrough
(`media/demo_en.mp4`, 2 min 13 s) and the deck (`deck.html`, 6 slides).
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

6 slides · about 40 seconds each · roughly 4 minutes if you take every optional line.

### Slide 01 · Purpose + Step 1 — “One agent for the meal, the price and the health record”

**On screen** — three cards: pick / compare / track; the one-sentence input; four parsed fields; five budget parses.

> FoodMind is one agent for three things: which dish, what it costs on each platform, and what it does to your week. You say one sentence — lunch, thirty to forty, too much spice lately — and it comes back as four fields: scene, budget band, taste, goal. Budget stays a band, not a number: thirty to forty, around thirty, under twenty-five, at least forty, or nothing said. Five parses, five different filters.

> FoodMind 是一个 agent，管三件事：吃哪道、三个平台各多少钱、这一周营养记成什么样。你只说一句话：午饭没想好，预算三十到四十，最近辣的吃太多。它落成四个字段：场景、预算区间、口味、目标。预算按区间处理，不是一个数：三十到四十、三十左右、不超过二十五、至少四十、没说。五种说法，五种过滤。

### Slide 02 · Memory — “68 orders over 60 days, cut into three numbers”

**On screen** — 68 orders / 60 days / 31 dishes / ¥26.9; Sichuan & Hunan 33.8%, fatigue 0.75; structure score 47/100; U = 0.5L + 0.3S + 0.2C − 0.15F; six labels with thresholds.

> Sixty-eight orders, sixty days, thirty-one dishes, 26.9 yuan a meal. Sichuan and Hunan take 33.8% of them, and three of the last seven meals were spicy, so the fatigue term sits at 0.75. Vegetables are 19.5% of main meals, fibre is 3.3 grams a day, and the structure score is 47 out of 100. The score you rank on is 0.5 long-term plus 0.3 last week plus 0.2 conflict with this request minus 0.15 fatigue. Six labels, each one printed with the number behind it.

> 六十八单、六十天、三十一种菜，客单二十六块九。川湘占 33.8%，最近七顿里有三顿是辣的，疲劳项记到 0.75。蔬菜占主餐的 19.5%，每天纤维 3.3 克，结构分 47。排序用的分数是 0.5 长期加 0.3 近七天加 0.2 与本次需求的冲突，再减 0.15 疲劳。六个标签，每个都印着算出它的那个数。

### Slide 03 · Perception — “Two ways to read the phone. One is broad, one is exact”

**On screen** — ambient: 11 reads → 9 unique, 36% complete; active: 8 actions / 6 screens / 13 dishes; sweep, then fill; same schema for both paths; replay is a recorded session.

> Ambient screen reading runs in the background: eleven reads give nine unique dishes, and every field is filled only 36% of the time. An agent driving the phone is exact: eight actions across six screens, thirteen dishes, six of them unique with all six fields. Ambient widens the pool during the day; active fills price, rating and distance at the moment you decide. Both land in one schema, so the ranking never asks where a dish came from.

> 伴随读屏在后台跑：十一次读到九条唯一菜品，字段完整度只有 36%。主动感知直接操作手机：八步、六屏、十三条，去重六条，六个字段齐全。白天靠读屏把候选池铺开，决策那一刻补价格、评分和距离。两条路归一成同一份数据，排序不关心这道菜是从哪来的。

### Slide 04 · Ranking — “36 candidates, four weight sets, four different winners”

**On screen** — weight table, four modes; winners: 81.9 / 81.3 / 89.0 / 89.6; budget band price factor; same-cuisine penalty.

> Thirty-six candidates, four weight sets. Taste first puts a Cantonese chicken-and-vegetable rice on top with 81.9. Balanced gives the beef-and-egg rice 81.3. Nutrition hands 52% of the weight to nutrition, and the quinoa shrimp bowl jumps to 89.0, 7.7 ahead of the balanced winner. Cheapest gives 48% to price, and the beef-and-egg rice comes back at 89.6. Budget stays a band: 1.0 inside, 0.92 below, above the cap scaled by how far it overshoots; a repeated cuisine is multiplied by 0.9.

> 三十六道候选，四组权重。口味优先时广式鸡肉蔬菜饭第一，81.9。综合模式下滑蛋牛肉饭 81.3。营养优先把 52% 的权重给营养，藜麦虾仁碗跳到 89.0，比综合模式的第一名高 7.7 分。省钱优先把 48% 给价格，滑蛋牛肉饭回到 89.6。预算按区间算：带内 1.0，低于区间 0.92，超上限按超出比例扣，同菜系重复再乘 0.9。

### Slide 05 · Price — “Same dish, same item price, ¥6 apart at checkout”

**On screen** — item price 28.8 on all three; promo / delivery / packaging split; payable 26.8 · 23.8 · 29.8; cheapest is 4 minutes slower.

> The dish costs 28.8 on all three platforms. Meituan takes 5 off, charges 2 for delivery and 1 for packaging: 26.8. Taobao Shangou takes 6 off and charges nothing for delivery: 23.8. JD takes 3 off but charges 3 for delivery: 29.8. Six yuan apart on the same dish, and the cheapest one is four minutes slower. That trade-off is printed on the table; the choice stays with the person.

> 同一道菜，三家商品价都是 28.8。美团优惠 5、配送 2、包装 1，实付 26.8。淘宝闪购优惠 6、配送 0、包装 1，实付 23.8。京东优惠 3、配送 3、包装 1，实付 29.8。同一道菜差六块，最便宜那家慢四分钟。这个取舍就印在表里，选哪家留给人。

### Slide 06 · Health & feedback — “One like, and tomorrow's ranking differs”

**On screen** — 1730 kcal · 72 of 75 g protein · 14 g fibre; seven-day category coverage; Beta posterior 60.0 → 63.6; no automatic ordering.

> Today: three meals, 1730 kcal, 72 of 75 grams of protein, 14 grams of fibre, and seven days of coverage across staples, meat and eggs, vegetables, fruit, beans and dairy. One like moves Cantonese from 60.0 to 63.6 percent; one dislike drops it to 54.5. That posterior feeds the history weight, the history weight feeds the score, and the next ranking you open is different. What we did not build: automatic ordering. Dish and payment stay with the person.

> 今天三顿，1730 千卡，蛋白 72 克（目标 75），纤维 14 克；七天覆盖主食、肉蛋、蔬菜、水果、豆类、奶类。点一次喜欢，粤菜从 60.0% 到 63.6%；点一次不喜欢，掉到 54.5%。这个后验进历史权重，历史进分数，下次打开就是新的排序。没做的是自动下单：吃哪道、付不付，都留给人。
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
