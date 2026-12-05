"""Step 1 · 用户需求理解：自然语言 → 结构化 JSON。

默认使用确定性规则引擎（离线可用、可复现）；
若配置了 OpenAI 兼容接口的凭据，则改用 LLM 解析，失败时自动回落到规则引擎。
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import datetime

DEFAULT_QUERY = "今天中午不知道吃什么，预算 30 到 40 之间，最近吃了太多辣的，希望营养均衡一点。"

_SPICY_REDUCE = ["太多辣", "太辣", "少辣", "不要辣", "不吃辣", "减少辛辣", "清淡点", "清淡一点", "解腻", "换个口味"]
_SPICY_WANT = ["想吃辣", "来点辣", "重口味", "麻辣", "香辣"]
_HEALTH = {
    "减脂": ["减脂", "减肥", "低卡", "控卡", "瘦"],
    "增肌": ["增肌", "高蛋白", "健身", "练肌肉"],
    "均衡": ["均衡", "营养", "健康", "膳食", "搭配"],
}
_SCENE = {
    "早餐": ["早餐", "早上", "早饭"],
    "午餐": ["中午", "午餐", "午饭"],
    "晚餐": ["晚上", "晚餐", "晚饭"],
    "夜宵": ["夜宵", "宵夜", "深夜"],
}
_AVOID = ["不想吃", "不要", "别给我", "吃腻了"]


def parse_intent(text: str, now: datetime | None = None) -> dict:
    """规则引擎解析。返回结构固定，便于前端与 MCP 工具复用。"""
    text = (text or "").strip()
    engine = "rule"
    result = _rule_parse(text, now)
    llm = _try_llm(text)
    if llm:
        engine = "llm"
        result.update({k: v for k, v in llm.items() if v not in (None, "", [])})
        result["engine"] = "llm"
    result["engine"] = engine
    result["raw_text"] = text or DEFAULT_QUERY
    return result



# ---------------------------------------------------------------- 预算区间
_NUM = r"(\d+(?:\.\d+)?)"
_CN_CHARS = "零一二三四五六七八九十百两"
_CN_DIGIT = {"零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4,
             "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def _cn2num(s: str) -> float | None:
    """中文数字 → 数值。「三十五」35、「十五」15、「四十」40、一百零五 105。"""
    if not s:
        return None
    if "百" in s:
        head, _, tail = s.partition("百")
        h = _cn2num(head) if head else 1
        t = _cn2num(tail) if tail else 0
        return None if h is None or t is None else h * 100 + t
    if "十" in s:
        head, _, tail = s.partition("十")
        h = _CN_DIGIT.get(head, 1) if head else 1
        t = _cn2num(tail) if tail else 0
        return None if t is None else h * 10 + t
    if all(c in _CN_DIGIT for c in s):
        return sum(_CN_DIGIT[c] * 10 ** (len(s) - 1 - i) for i, c in enumerate(s))
    return None


def _merge_say(b: float, c: float) -> float | None:
    """语音里的「两」既可能是 2，也可能是「两三百」这类模糊量，先按个位处理。"""
    return None if b is None or c is None else b * 10 + c


def _normalize_numbers(text: str) -> str:
    """只在「预算语境」里把中文数字换成阿拉伯数字，避免误伤「清淡一点」这类表述。"""
    pat_range = re.compile(rf"([{_CN_CHARS}]+)\s*(?:到|至|-|~)\s*([{_CN_CHARS}]+)")
    pat_cap = re.compile(rf"(预算|不超过|最多|至少|低于)\s*([{_CN_CHARS}]+)")
    pat_money = re.compile(rf"([{_CN_CHARS}]+)\s*(?:元|块|左右|上下|以内|以下|之内|出头)")

    def sub(m: re.Match, groups: tuple[int, ...]) -> str:
        out = m.group(0)
        for g in groups:
            v = _cn2num(m.group(g))
            if v is not None:
                out = out.replace(m.group(g), str(int(v)), 1)
        return out

    text = pat_range.sub(lambda m: sub(m, (1, 2)), text)
    text = pat_cap.sub(lambda m: sub(m, (2,)), text)
    text = pat_money.sub(lambda m: sub(m, (1,)), text)
    return text


def _clean(x: float) -> float:
    return int(x) if float(x) == int(x) else round(float(x), 1)


def _budget_label(lo: float, hi: float) -> str:
    return f"¥{_clean(lo)}–{_clean(hi)}"


def _parse_budget(text: str) -> tuple[float, float, str]:
    """把各种说法统一成 (下限, 上限, 模式)。支持阿拉伯数字与中文数字。

    30-40 / 30到40 / 三十到四十        → range    (30, 40)
    35左右 / 大概35 / 三十五左右        → around   (30, 40)
    预算35 / 35以内 / 不超过三十五      → cap      (25, 35)
    至少30 / 至少三十                  → floor    (30, 45)
    未提及                            → default  (25, 35)
    """
    t = _normalize_numbers(text.replace("－", "-").replace("—", "-").replace("～", "~"))

    m = re.search(_NUM + r"\s*(?:-|~|到|至)\s*" + _NUM, t)
    if m:
        a, b = sorted((float(m.group(1)), float(m.group(2))))
        a, b = max(5.0, a), max(a + 5, b)
        return _clean(a), _clean(b), "range"

    m = re.search(_NUM + r"\s*(?:元|块|rmb|RMB|¥)?\s*(?:左右|上下|来块|出头)", t)
    if m:
        x = float(m.group(1))
        return _clean(max(5.0, x - 5)), _clean(x + 5), "around"

    m = re.search(r"至少\s*" + _NUM, t)
    if m:
        x = float(m.group(1))
        return _clean(x), _clean(x * 1.5), "floor"

    m = (re.search(r"预算\s*" + _NUM, t)
         or re.search(r"(?:不超过|最多|不要超过|低于)\s*" + _NUM, t)
         or re.search(_NUM + r"\s*(?:元|块|rmb|RMB|¥)", t)
         or re.search(_NUM + r"\s*(?:以内|以下|之内)", t))
    if m:
        x = float(m.group(1))
        return _clean(max(5.0, round(x * 0.72))), _clean(x), "cap"

    return 25, 35, "default"


def _rule_parse(text: str, now: datetime | None = None) -> dict:
    now = now or datetime.now()
    t = text

    scene = None
    for name, kws in _SCENE.items():
        if any(k in t for k in kws):
            scene = name
            break
    if scene is None:
        h = now.hour
        scene = "早餐" if h < 10 else "午餐" if h < 15 else "晚餐" if h < 21 else "夜宵"

    budget_min, budget_max, budget_mode = _parse_budget(t)

    health_goal = "均衡"
    for goal, kws in _HEALTH.items():
        if any(k in t for k in kws):
            health_goal = goal
            break

    spicy_pref = "neutral"
    if any(k in t for k in _SPICY_REDUCE):
        spicy_pref = "reduce"
    if any(k in t for k in _SPICY_WANT):
        spicy_pref = "want"
    if any(k in t for k in ["营养均衡", "均衡"]) and "不要辣" not in t and "太多辣" not in t:
        pass

    target_spicy = {"reduce": 0, "neutral": None, "want": 3}[spicy_pref]

    avoid = []
    for phrase in _AVOID:
        for mm in re.finditer(re.escape(phrase) + r"([^\s，。,.!?？]{1,6})", t):
            word = mm.group(1)
            if word and word not in avoid and not any(w in word for w in ["辣", "油"]):
                avoid.append(word)

    # 简单的置信度：命中的字段越多越高
    hits = sum([scene is not None, True, spicy_pref != "neutral",
                health_goal != "均衡", bool(avoid)])
    confidence = round(min(0.95, 0.55 + 0.1 * hits), 2)

    return {
        "scene": scene,
        "budget_min": budget_min,
        "budget_max": budget_max,
        "budget": budget_max,          # 兼容旧字段：按上限理解
        "budget_mode": budget_mode,    # range / around / cap / default
        "budget_label": _budget_label(budget_min, budget_max),
        "spicy_pref": spicy_pref,
        "target_spicy": target_spicy,
        "health_goal": health_goal,
        "avoid": avoid,
        "confidence": confidence,
        "engine": "rule",
    }


def _try_llm(text: str) -> dict | None:
    key = os.environ.get("FOODMIND_LLM_KEY") or os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    base = os.environ.get("FOODMIND_LLM_BASE", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("FOODMIND_LLM_MODEL", "gpt-4o-mini")
    prompt = (
        "你是外卖需求解析器。把用户的话解析为 JSON，只输出 JSON，字段："
        '{"scene":"早餐|午餐|晚餐|夜宵","budget_min":数字,"budget_max":数字,"spicy_pref":"reduce|neutral|want",'
        '"target_spicy":0|1|2|3|null,"health_goal":"均衡|减脂|增肌","avoid":[字符串]}'
        f"\n用户：{text}"
    )
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        f"{base}/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode())
        content = data["choices"][0]["message"]["content"].strip()
        content = re.sub(r"^```(?:json)?|```$", "", content, flags=re.M).strip()
        parsed = json.loads(content)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None
