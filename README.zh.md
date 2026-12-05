# FoodMind · 私人饮食管家

> 基于 OpenClaw 与个人饮食记忆的智能外卖健康管家 —— 可交互黑客松 Demo

FoodMind 解决的不是「去哪里买」，而是「今天吃什么」。它把**个人饮食记忆**、**附近餐品供给**和**营养结构**放进同一个决策闭环，
在用户选定餐品后再做**三平台同款比价**，并通过反馈持续学习。

一条主链路跑完六件事：

```
语音/文字需求 → 本地长短期画像 → 伴随感知 + 主动感知附近餐品 → 偏好预测 + 多因子排序
             → 用户选定 → 美团/淘宝闪购/京东外卖同款比价 → 确认食用记入营养 → 喜欢/不喜欢 → 偏好更新 → 影响下一次推荐
```

---

## 快速开始

```bash
cd foodmind
python3 -m pip install -r requirements.txt
streamlit run app.py
# 打开 http://localhost:8501
```

首次运行会自动创建 `foodmind.db` 并写入演示数据。想恢复初始状态：侧边栏「重置全部演示数据」。

### 自检（不需要界面）

```bash
python3 selftest.py                 # 业务主链路 27 项断言
python3 mcp_server.py --selftest    # 8 类 MCP 请求（7 个工具）
python3 scripts/test_ui.py          # Streamlit 六步无头走查
python3 scripts/screenshot.py /tmp/shots   # Playwright 分步截图（需先起服务）
```

---

## 目录结构

```
foodmind/
├── app.py                 # Streamlit 单页六步交互界面
├── intent.py              # Step1 自然语言 → 结构化需求（含预算区间解析，可切 LLM）
├── voice.py               # Step1 语音输入：录音转写 / 预置语音兜底
├── memory.py              # Step2/6 画像统计、标签归纳、贝叶斯偏好、SQLite 读写
├── perception.py          # Step3 主动感知 / 伴随感知 / 截图解析 → 标准化候选池
├── recommendation.py      # Step4 多因子加权排序 + 预算带 + 多样性约束
├── nutrition.py           # Step5/6 食材模板营养估算、膳食缺口
├── comparison.py          # Step5 同款校验 + 实付价计算 + 三平台排序
├── mcp_server.py          # MCP stdio 服务，7 个工具供 OpenClaw 调用
├── skill/SKILL.md         # OpenClaw / Claude Skill 工作流定义
├── data/                  # 确定性 Mock 数据（可复现）
│   ├── orders.json          # 68 条历史订单（60 天 / 31 种菜 / 客单价 ¥26.9）
│   ├── restaurants.json     # 36 道附近餐品（¥12–44，含食材克重）
│   ├── prices.json          # 36 组三平台报价（按同一 SKU 生成）
│   ├── meituan_session.json # 主动感知采集会话（8 步动作 / 6 屏 / 13 菜品）
│   └── ambient_events.json  # 伴随感知读屏事件（11 次 / 9 条唯一）
├── assets/
│   ├── screens/            # 6 张仿真美团界面（带「仿真界面」水印）
│   └── voice/              # 预置语音 query_demo.wav（本地 TTS 生成，9 秒）
├── docs/
│   ├── media/              # 采集回放 active_session.gif / .webm
│   └── screenshots/        # 六步截图（含语音输入、伴随感知两张补充图）
├── scripts/
│   ├── seed_data.py         # 重新生成 data/orders|restaurants|prices
│   ├── build_perception_assets.py  # 生成仿真界面、采集会话、回放动图/视频
│   ├── test_ui.py           # AppTest 无头走查
│   └── screenshot.py        # Playwright 分步截图
├── selftest.py            # 端到端算法自检
└── foodmind.db            # SQLite：偏好 / 反馈 / 已记录饮食
```

---

## 六步与实现对应

| 步骤 | 页面 | 真实计算的部分 |
| --- | --- | --- |
| 1 需求理解 | 键盘 / 语音两个输入页签 → 场景/预算区间/口味/目标四张卡片 + JSON | 正则与关键词解析预算区间（区间/左右/上限/下限/兜底五种），输出固定结构 |
| 2 饮食记忆 | 4 张指标卡 + 6 个自动归纳标签 + 口味雷达 + 时段热力 + 菜系/价格带/高频菜/周趋势 + U_c 明细 | 长期 `L`、短期 `S`、疲劳 `F`、`U_c`、健康分、标签阈值全部由 68 单实时统计 |
| 3 GUI 感知 | 主动感知（采集回放 + 会话时间线 + 逐屏截图）／伴随感知（读屏事件流）／上传截图 | Agent 抽取可见字段，本地知识库补齐辣度/食材/营养；三通路产出同一结构 |
| 4 个性化推荐 | 四种模式 + 预算区间滑杆 + 预算带标尺 + 卡片 + 因子拆解 | 多因子加权、预算带打分、多样性惩罚、实时重排 |
| 5 三平台比价 | 三张报价卡 + 最低价/最快/与预算带的关系/建议 | 同款校验、实付价计算、排序 |
| 6 健康与反馈 | 今日摄入进度、7 天类别覆盖、贝叶斯面板、记录表 | 营养合计、缺口、`a/(a+b)` 更新并落库 |

### 核心公式

```text
U_c     = 0.5·L_c + 0.3·S_c + 0.2·C_c − 0.15·F_c         # C_c ∈ [-1,1]，负值表示与本次诉求冲突
history = clip( 0.90 · U_c_norm · (0.55 + 0.75·P_c) )     # P_c 来自 SQLite 贝叶斯偏好
score   = 100 · Σ wᵢ·fᵢ                                    # 因子：口味/历史/评分/距离/价格/营养
最终分   = score · (1 − 0.10 × 同菜系已出现次数)              # 多样性约束
price   = 1.0（区间内）/ 0.92（低于下限）/ 1 − 超出量/带宽（超上限）
实付价   = 商品价 − 优惠 + 配送费 + 包装费
偏好     = a / (a + b)，先验 a=6,b=4 → 60%；喜欢 a+1，不喜欢 b+1
```

四种模式的权重（口味 / 历史 / 评分 / 距离 / 价格 / 营养）：

| 模式 | taste | history | rating | distance | price | nutrition |
| --- | --- | --- | --- | --- | --- | --- |
| 口味优先 | 34% | 26% | 10% | 4% | 10% | 16% |
| 综合推荐 | 22% | 24% | 14% | 10% | 12% | 18% |
| 营养优先 | 10% | 12% | 10% | 6% | 10% | 52% |
| 省钱优先 | 12% | 12% | 10% | 8% | 48% | 10% |

> 预算按区间而非单点：默认「¥30–40」时 36 道候选里 12 道落在带内、1 道超上限被过滤；
> 拖到「¥18–26」后可选降到 14 道、过滤 22 道，排序实时重算。

### 预算区间是怎么被解析出来的

| 说法 | 解析结果 | 模式 |
| --- | --- | --- |
| 30-40 / 30 到 40 / 30~40 | ¥30–40 | `range` |
| 35 左右 / 35 上下 / 35 出头 | ¥30–40 | `around`（±5） |
| 不超过 25 / 25 以内 / 最多 30 | ¥18–25 | `cap`（上限 ×0.72 作下限） |
| 至少 40 / 40 起 | ¥40–60 | `floor`（下限 ×1.5 作上限） |
| 没说预算 | ¥25–35 | `default`（兜底） |

---

## 两条感知通路

Step 3 的两条通路不是同一个东西的两种皮肤，它们解决不同问题：

| | 主动感知（Agent 操作手机） | 伴随感知（读屏被动采集） |
| --- | --- | --- |
| 触发 | 用户真正要做决策时 | 用户自己刷 App 的日常 |
| 覆盖 | 6 屏、13 个菜品、去重后 6 条 | 11 次读屏、9 条唯一、可跨 App |
| 字段 | 6 字段/条，辣度/食材靠本地知识库补齐 | 平均完整度 36%，常缺评分/距离 |
| 代价 | 有打扰感，需无障碍/自动化权限 | 零打扰，但字段残缺、重复多 |
| 定位 | 决策前补齐关键字段 | 决策前扩大候选面 |

Demo 中的主动感知是**预先录制的采集会话**（仿真界面 + 模拟设备），不是实时真机操作；
页面用 9 秒回放动图（`docs/media/active_session.gif`）+ 会话时间线 + 逐屏截图呈现，
每张仿真界面上都打了「仿真界面」水印，采集会话 JSON 里也写明 `driver` 与 `note`。
`vision` 通路配置视觉模型后，上传真实截图即为真实解析。

---

## 真实 / Mock / 未完成

| 能力 | 状态 | 说明 |
| --- | --- | --- |
| 意图解析（含预算区间） | ✅ 真实运行 | 规则引擎（可切换 LLM，见 `intent.py`） |
| 语音输入 | 🟡 预置演示 | 未配 ASR 凭据时播放预置语音 + 已知转写；配置 `FOODMIND_ASR_KEY` 后为真实录音转写 |
| 长短期画像、重复疲劳、标签归纳 | ✅ 真实运行 | 基于 68 条 **Mock 订单**实时统计 |
| 多因子推荐、预算带、模式切换 | ✅ 真实运行 | 参数化权重，非静态列表 |
| 营养估算 | ✅ 真实运行 | 食材克重 × 营养模板，输出区间 |
| 三平台实付价计算 | ✅ 真实运行 | 报价为 Mock，计算与排序为真实逻辑 |
| 贝叶斯偏好更新 | ✅ 真实运行 | 写入 SQLite，下一次推荐立即生效 |
| 主动感知（Agent 操作手机） | 🟡 预录会话 | 采集流程与产物真实可查，但不是实时真机 |
| 伴随感知（读屏） | 🟡 Mock 事件流 | 事件结构、字段完整度按真实读屏的残缺特性建模 |
| 截图解析 | ⚙️ 可选真实 | 配置 `FOODMIND_VISION_KEY` 后调用多模态模型 |
| 历史订单 / 商家 / 报价 / 已记录饮食 | 🟡 Mock | 界面逐处标注 `source` |
| 三平台真实下单 | ⛔ 明确不做 | 决策权留给用户 |

**不会把模拟当真实**：Step 3 三条通路在字段与说明里区分「预录会话 / 读屏事件 / 真实解析」，
Step 5 每张报价卡都带「模拟报价」徽标，页面底部常驻数据来源说明。

---

## OpenClaw / MCP 集成

`mcp_server.py` 是零依赖的 stdio JSON-RPC 服务，可直接被 OpenClaw、Claude Code 等加载：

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

工具：`get_user_profile` · `observe_nearby_food`（`source=active|ambient|vision`）·
`recommend_food`（`budget_min`/`budget_max`）· `estimate_nutrition` · `compare_food_prices` ·
`record_feedback` · `get_dietary_summary`

已验证：`initialize` / `tools/list` / `tools/call` 三类请求均按协议返回（自检 8/8），
`tools/call` 结果包在 `content[].text` 中。工作流说明见 `skill/SKILL.md`。

可选环境变量：

| 变量 | 作用 |
| --- | --- |
| `FOODMIND_LLM_KEY` / `OPENAI_API_KEY` | 启用 LLM 意图解析 |
| `FOODMIND_ASR_KEY` | 启用录音转写（默认走 `whisper-1`） |
| `FOODMIND_ASR_BASE` / `FOODMIND_ASR_MODEL` | 语音识别网关与模型名 |
| `FOODMIND_VISION_KEY` | 启用截图多模态解析 |
| `FOODMIND_VISION_MODEL` | 视觉模型名，默认 `gpt-4o-mini` |
| `FOODMIND_LLM_BASE` | OpenAI 兼容网关地址 |

未配置时全部回落到本地规则、预置语音与预解析结果，界面会明确提示，不影响主链路演示。

---

## 已知限制

1. 报价按同一 SKU 生成，因此同款校验恒成立；真实接入时必须逐项核对门店、菜品名与规格。
2. 营养为食材模板估算，误差来自份量假设（未考虑烹饪用油差异），不构成医学建议。
3. 购买不等于食用：只有点击「确认食用」才写入 `meals` 表。
4. 单用户 Demo（`demo-user-001`），未做多账号隔离与并发控制。
5. 主动感知是预录会话：界面与操作序列是仿真产物，不冒充真机；真机上需接 Appium / 无障碍服务。
6. 伴随感知的事件流是 Mock：字段残缺度参考真实读屏表现，但不含用户隐私内容。
7. `foodmind.db` 的种子数据带版本号，升级种子会自动重建演示饮食记录。

---

## 字体与图标（乱码排查）

Streamlit 的界面图标来自 `static/media/MaterialSymbols-Rounded.woff2`，图标本身是一段 ligature 文本
（例如 `keyboard_arrow_right`）。这个字体一旦加载失败，那段拉丁文字会直接铺在中文标题上，
看起来就像乱码叠字。`app.py` 里已经做了两件事：

- `[data-testid="stIconMaterial"]` 统一设为 `color: transparent` + `overflow: hidden`，字体缺失时只留空白位，不会压字；
- 展开面板与侧边栏折叠按钮的箭头改用 CSS 伪元素绘制，不依赖图标字体。

另外所有数据表格都改成了原生 HTML 表格（`.fm-tbl`），不再经过画布渲染，
中文在任何浏览器下都不会出现字体回退导致的方框或乱码。

---

## 演示

2～3 分钟讲解节奏与口播稿见 [DEMO_SCRIPT.md](DEMO_SCRIPT.md)。
