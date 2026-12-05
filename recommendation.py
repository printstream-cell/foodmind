"""Step 4 · 个性化推荐引擎：多因子加权排序 + 菜系多样性约束。

U_c = 0.5·L_c + 0.3·S_c + 0.2·C_c − 0.15·F_c   （长期 / 短期 / 当前需求 / 重复疲劳）
history = clip(U_c × (0.55 + 0.75 × P_c))        （P_c 为贝叶斯反馈偏好，先验 0.6）
score   = 100 × Σ wᵢ · fᵢ                        （fᵢ 归一到 0~1）
"""
from __future__ import annotations

from nutrition import balance_score, nutrition_from_ingredients, categories_of

MODES = {
    "taste": ("口味优先", {"taste": 0.34, "history": 0.26, "rating": 0.10,
                          "distance": 0.04, "price": 0.10, "nutrition": 0.16}),
    "balanced": ("综合推荐", {"taste": 0.22, "history": 0.24, "rating": 0.14,
                            "distance": 0.10, "price": 0.12, "nutrition": 0.18}),
    "nutrition": ("营养优先", {"taste": 0.10, "history": 0.12, "rating": 0.10,
                              "distance": 0.06, "price": 0.10, "nutrition": 0.52}),
    "cheap": ("省钱优先", {"taste": 0.12, "history": 0.12, "rating": 0.10,
                          "distance": 0.08, "price": 0.48, "nutrition": 0.10}),
}
FACTOR_CN = {
    "taste": "口味匹配", "history": "历史偏好", "rating": "商家评分",
    "distance": "距离", "price": "价格", "nutrition": "营养匹配",
}
DIVERSITY_PENALTY = 0.10  # 同为第二道同菜系时扣 10%


def _clip(x: float) -> float:
    return max(0.0, min(1.0, x))


def score_factors(dish: dict, profile: dict, intent: dict, prefs: dict, mode: str,
                  budget_range: tuple[float, float], price_range: tuple[float, float]) -> dict:
    target_spicy = intent.get("target_spicy")
    spicy = dish["spicy"]
    if target_spicy is None:
        taste = 0.55 + 0.25 * (1 - spicy / 3)
    else:
        taste = 1 - abs(target_spicy - spicy) / 3

    u = profile["u_scores"].get(dish["cuisine"], 0.0)
    p = prefs.get(dish["cuisine"], {}).get("p", 0.6)
    # 0.90 的系数为反馈留出上升空间；p 由 SQLite 中的 a/(a+b) 实时提供
    history = _clip(0.90 * u * (0.55 + 0.75 * p))

    rating = _clip((dish["rating"] - 4.0) / 1.0)
    distance = _clip(1 - dish["distance_km"] / 3.5)

    lo_b, hi_b = budget_range
    price = dish["price"]
    if mode == "cheap":
        # 省钱优先：在预算带内越便宜越好
        price_fit = 1.0 if hi_b <= lo_b else _clip(1 - max(0.0, price - lo_b) / (hi_b - lo_b))
    elif price <= hi_b:
        # 落在预算区间：给满分；低于下限说明比预期省，但不完全按用户想要的档位
        price_fit = 1.0 if price >= lo_b else 0.92
    else:
        price_fit = _clip(1 - (price - hi_b) / max(5.0, hi_b - lo_b))

    goal = intent.get("health_goal", "均衡")
    nutrition_fit = balance_score(dish["nutrition"], goal)

    return {
        "taste": round(taste, 4),
        "history": round(history, 4),
        "rating": round(rating, 4),
        "distance": round(distance, 4),
        "price": round(price_fit, 4),
        "nutrition": round(nutrition_fit, 4),
    }


def _reasons(item: dict, profile: dict, intent: dict, prefs: dict,
             budget_range: tuple[float, float], weights: dict | None = None) -> list[str]:
    """按当前模式的因子权重排序，优先解释最影响这条结果的因子。"""
    f = item["factors"]
    n = item["nutrition"]
    cand: list[tuple[str, str]] = []

    if intent.get("spicy_pref") == "reduce" and item["spicy"] <= 1:
        cand.append(("taste", f"口味清淡（辣度 {item['spicy']}/3），符合本次「减少辛辣」"))
    elif intent.get("spicy_pref") == "want" and item["spicy"] >= 2:
        cand.append(("taste", f"辣度 {item['spicy']}/3，符合本次想吃辣的诉求"))

    if f["history"] >= 0.55:
        p = prefs.get(item["cuisine"], {}).get("p", 0.6)
        if abs(p - 0.6) >= 0.03:
            cand.append(("history",
                         f"{item['cuisine']}偏好已由{'正向' if p > 0.6 else '负向'}反馈更新至"
                         f"{p * 100:.1f}%（先验 60%）"))
        else:
            cand.append(("history",
                         f"匹配长期画像（{item['cuisine']}占历史订单 "
                         f"{profile['long_term'].get(item['cuisine'], 0) * 100:.0f}%）"))

    if f["nutrition"] >= 0.62:
        cand.append(("nutrition",
                     f"蛋白质 {n['protein']:.0f}g、膳食纤维 {n['fiber']:.1f}g，"
                     f"热量 {n['kcal_low']}–{n['kcal_high']} kcal，契合「{intent.get('health_goal', '均衡')}」目标"))
    if f["rating"] >= 0.7:
        cand.append(("rating", f"评分 {item['rating']}，附近同品类中处于高位"))
    lo_b, hi_b = budget_range
    if lo_b <= item["price"] <= hi_b:
        cand.append(("price",
                     f"¥{item['price']:.1f} 落在预算带 ¥{lo_b:.0f}–{hi_b:.0f} 内，距上限还有 ¥{hi_b - item['price']:.1f}"))
    elif item["price"] < lo_b:
        cand.append(("price",
                     f"¥{item['price']:.1f} 低于预算下限 ¥{lo_b:.0f}，比预期更省"))
    if f["distance"] >= 0.7:
        cand.append(("distance", f"{item['distance_km']} km，预计 {item['eta_min']} 分钟送达"))
    if profile["fatigue"].get(item["cuisine"], 0) >= 0.75:
        cand.append(("diversity",
                     f"注意：近 7 天已吃 {profile['recent_counts'].get(item['cuisine'], 0)} 次，"
                     f"重复消费疲劳已计入扣分"))

    w = weights or {}
    cand.sort(key=lambda c: -w.get(c[0], 0.05))
    return [t for _, t in cand][:3]


def recommend(candidates: list[dict], profile: dict, intent: dict, prefs: dict,
              mode: str = "balanced", budget_range: tuple[float, float] | None = None,
              budget: float | None = None, top_k: int = 6) -> dict:
    """budget_range=(下限, 上限)；为兼容旧调用仍接受单个 budget（视作上限）。"""
    if mode not in MODES:
        mode = "balanced"
    label, weights = MODES[mode]

    if budget_range is None:
        if intent.get("budget_min") is not None and intent.get("budget_max") is not None:
            budget_range = (float(intent["budget_min"]), float(intent["budget_max"]))
        elif budget is not None:
            budget_range = (float(budget) * 0.72, float(budget))
        else:
            budget_range = (25.0, 35.0)
    lo_b, hi_b = float(budget_range[0]), float(budget_range[1])
    if hi_b < lo_b:
        lo_b, hi_b = hi_b, lo_b

    enriched = []
    for d in candidates:
        n = nutrition_from_ingredients(d["ingredients"])
        item = {**d, "nutrition": n, "categories": sorted(categories_of(d["ingredients"]))}
        item["eta_min"] = d["delivery_min"]
        enriched.append(item)

    feasible = [d for d in enriched if d["price"] <= hi_b]
    relaxed = False
    if len(feasible) < 4:
        hi_b = round(hi_b * 1.15, 1)
        feasible = [d for d in enriched if d["price"] <= hi_b]
        relaxed = True

    prices = [d["price"] for d in feasible] or [lo_b, hi_b]
    price_range = (min(prices), max(prices))

    for d in feasible:
        d["factors"] = score_factors(d, profile, intent, prefs, mode, (lo_b, hi_b), price_range)
        d["score"] = round(100 * sum(weights[k] * d["factors"][k] for k in weights), 1)
        d["reasons"] = _reasons(d, profile, intent, prefs, (lo_b, hi_b), weights)

    ranked = sorted(feasible, key=lambda x: (-x["score"], x["distance_km"]))
    seen: dict[str, int] = {}
    for d in ranked:
        cnt = seen.get(d["cuisine"], 0)
        d["diversity_penalty"] = round(cnt * DIVERSITY_PENALTY, 2)
        d["final_score"] = round(d["score"] * (1 - cnt * DIVERSITY_PENALTY), 1)
        seen[d["cuisine"]] = cnt + 1
    ranked.sort(key=lambda x: -x["final_score"])

    in_band = sum(1 for d in feasible if lo_b <= d["price"] <= hi_b)
    return {
        "mode": mode,
        "mode_label": label,
        "weights": weights,
        "budget": hi_b,
        "budget_min": lo_b,
        "budget_max": hi_b,
        "budget_range": (lo_b, hi_b),
        "budget_relaxed": relaxed,
        "in_band": in_band,
        "filtered_out": len(enriched) - len(feasible),
        "items": ranked[:top_k],
        "all_scored": ranked,
        "total_candidates": len(enriched),
    }


def find_item(recommendation: dict, dish_id: str) -> dict | None:
    for d in recommendation["all_scored"]:
        if d["dish_id"] == dish_id:
            return d
    return None
