"""营养估算：基于本地食材营养模板，计算餐品热量区间与三大营养素。

所有数值为营养学常见参考值的估算，不是实验室检测结果，也不构成医学或个体化营养诊断。
"""
from __future__ import annotations

# 每 100g 可食部参考值: kcal, protein(g), carb(g), fat(g), fiber(g)
INGREDIENTS = {
    "米饭": (116, 2.6, 25.9, 0.3, 0.3),
    "杂粮饭": (150, 4.0, 30.0, 1.0, 2.5),
    "藜麦": (368, 14.1, 64.2, 6.1, 7.0),
    "面条": (280, 8.3, 58.0, 1.5, 2.0),
    "米粉": (350, 7.0, 78.0, 0.5, 1.0),
    "鸡胸肉": (133, 31.0, 0.0, 1.5, 0.0),
    "鸡腿肉": (181, 19.0, 0.0, 11.0, 0.0),
    "牛肉": (125, 20.0, 2.0, 4.0, 0.0),
    "猪里脊": (143, 20.2, 1.0, 6.2, 0.0),
    "五花肉": (508, 9.0, 0.0, 53.0, 0.0),
    "烧腊": (290, 17.0, 2.0, 24.0, 0.0),
    "三文鱼": (208, 20.0, 0.0, 13.0, 0.0),
    "鳗鱼": (236, 18.0, 0.0, 18.0, 0.0),
    "鱼片": (110, 18.0, 0.0, 4.0, 0.0),
    "鸡蛋": (143, 13.0, 1.0, 10.0, 0.0),
    "云吞": (200, 10.0, 22.0, 8.0, 1.0),
    "青菜": (20, 1.5, 3.0, 0.3, 1.2),
    "生菜": (15, 1.4, 2.0, 0.2, 1.3),
    "西兰花": (34, 2.8, 7.0, 0.4, 2.6),
    "胡萝卜": (41, 0.9, 10.0, 0.2, 2.8),
    "番茄": (18, 0.9, 4.0, 0.2, 0.9),
    "青椒": (22, 1.0, 5.0, 0.2, 1.4),
    "土豆": (77, 2.0, 17.0, 0.1, 1.1),
    "玉米": (86, 3.3, 19.0, 1.0, 2.9),
    "牛油果": (160, 2.0, 9.0, 15.0, 6.7),
    "咖喱酱": (120, 2.0, 10.0, 8.0, 1.0),
    "食用油": (899, 0.0, 0.0, 99.9, 0.0),
    # —— 补充：早餐 / 饮品 / 沙拉 / 麻辣烫常用食材
    "藕片": (70, 0.9, 16.0, 0.1, 1.2),
    "花生酱": (588, 25.0, 20.0, 50.0, 6.0),
    "全麦面包": (246, 9.0, 45.0, 3.5, 7.0),
    "芝士": (328, 25.0, 1.3, 26.0, 0.0),
    "豆浆": (31, 3.0, 1.2, 1.6, 1.1),
    "牛奶": (54, 3.0, 4.8, 3.0, 0.0),
    "酸奶": (72, 3.2, 9.3, 2.7, 0.0),
    "咖啡": (1, 0.1, 0.0, 0.0, 0.0),
    "可乐": (43, 0.0, 10.6, 0.0, 0.0),
    "豆腐": (81, 8.1, 4.2, 3.7, 0.4),
    "腐竹": (459, 44.6, 22.0, 21.7, 1.0),
    "苹果": (52, 0.3, 13.8, 0.2, 2.4),
    "香蕉": (89, 1.1, 22.8, 0.3, 2.6),
    "蓝莓": (57, 0.7, 14.5, 0.3, 2.4),
    "橙子": (47, 0.9, 11.8, 0.1, 2.4),
}

# 食物类别 → 食材（用于「近 7 天食物类别覆盖」）
CATEGORY_MAP = {
    "主食": {"米饭", "杂粮饭", "藜麦", "面条", "米粉", "全麦面包", "土豆", "玉米"},
    "肉蛋类": {"鸡胸肉", "鸡腿肉", "牛肉", "猪里脊", "五花肉", "烧腊", "三文鱼", "鳗鱼", "鱼片", "鸡蛋", "云吞"},
    "蔬菜": {"青菜", "生菜", "西兰花", "胡萝卜", "番茄", "青椒", "藕片"},
    "水果": {"苹果", "香蕉", "蓝莓", "橙子"},
    "豆类": {"豆浆", "豆腐", "腐竹"},
    "奶类": {"牛奶", "酸奶", "芝士"},
}

# 目标摄入（示例参考值，非医学建议）
DAILY_TARGET = {
    "kcal": 2000,
    "protein": 75,
    "carb": 250,
    "fat": 65,
    "fiber": 25,
}

LOW_BOUND, HIGH_BOUND = 0.90, 1.15  # 热量区间：估算基准的 ±区间


def nutrition_from_ingredients(ingredients: list[dict] | list[tuple]) -> dict:
    """按食材克重估算营养素。"""
    kcal = protein = carb = fat = fiber = 0.0
    detail = []
    for item in ingredients:
        if isinstance(item, dict):
            name, grams = item["name"], float(item["grams"])
        else:
            name, grams = item[0], float(item[1])
        base = INGREDIENTS.get(name)
        if not base:
            continue
        k, p, c, f, fi = base
        ratio = grams / 100.0
        item_kcal = k * ratio
        kcal += item_kcal
        protein += p * ratio
        carb += c * ratio
        fat += f * ratio
        fiber += fi * ratio
        detail.append({"name": name, "grams": grams, "kcal": round(item_kcal)})

    return {
        "kcal": round(kcal),
        "kcal_low": int(round(kcal * LOW_BOUND / 10.0) * 10),
        "kcal_high": int(round(kcal * HIGH_BOUND / 10.0) * 10),
        "protein": round(protein, 1),
        "carb": round(carb, 1),
        "fat": round(fat, 1),
        "fiber": round(fiber, 1),
        "detail": detail,
        "method": "ingredient_template",
    }


def categories_of(ingredients) -> set[str]:
    names = set()
    for item in ingredients:
        names.add(item["name"] if isinstance(item, dict) else item[0])
    cats = set()
    for cat, names_set in CATEGORY_MAP.items():
        if names & names_set:
            cats.add(cat)
    return cats


def balance_score(n: dict, goal: str = "均衡") -> float:
    """营养匹配度 0~1，供推荐引擎使用。"""
    kcal = n["kcal"]
    protein = n["protein"]
    fiber = n["fiber"]
    fat = n["fat"]
    veg_cats = categories_of(n.get("detail", [])) if n.get("detail") else set()

    if goal in ("减脂", "低卡"):
        kcal_score = _clip(1 - max(0, kcal - 520) / 500)
        protein_score = _clip(protein / 30.0)
        return 0.55 * kcal_score + 0.30 * protein_score + 0.15 * _clip(fiber / 8.0)

    if goal in ("增肌", "高蛋白"):
        protein_score = _clip(protein / 40.0)
        kcal_score = _clip(kcal / 700.0)
        return 0.60 * protein_score + 0.25 * kcal_score + 0.15 * _clip(fiber / 8.0)

    # 均衡：热量适中 + 蛋白充足 + 有蔬菜 + 脂肪不过量
    kcal_score = 1 - min(1.0, abs(kcal - 650) / 500)
    protein_score = _clip(protein / 30.0)
    fiber_score = _clip(fiber / 8.0)
    fat_score = _clip(1 - max(0, fat - 30) / 40)
    veg_score = 1.0 if "蔬菜" in _categories_from_detail(n) else 0.2
    return 0.34 * kcal_score + 0.24 * protein_score + 0.18 * fiber_score + 0.12 * fat_score + 0.12 * veg_score


def _categories_from_detail(n: dict) -> set[str]:
    names = {d["name"] for d in n.get("detail", [])}
    cats = set()
    for cat, names_set in CATEGORY_MAP.items():
        if names & names_set:
            cats.add(cat)
    return cats


def _clip(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def health_summary(meals: list[dict]) -> dict:
    """今天已记录饮食的营养合计与缺口。"""
    total = {"kcal": 0.0, "protein": 0.0, "carb": 0.0, "fat": 0.0, "fiber": 0.0}
    for m in meals:
        for k in total:
            total[k] += float(m.get(k, 0) or 0)
    gaps = {k: round(max(0.0, DAILY_TARGET[k] - total[k]), 1) for k in DAILY_TARGET}
    return {
        "total": {k: round(v, 1) for k, v in total.items()},
        "target": DAILY_TARGET,
        "gaps": gaps,
    }


def recommendation_note(summary: dict, coverage: dict) -> str:
    """根据当日摄入缺口生成下一餐的结构性建议（规则生成，可替换为 LLM）。"""
    notes = []
    t, tg = summary["total"], summary["target"]
    if t["fiber"] < tg["fiber"] * 0.4:
        notes.append("膳食纤维缺口较大")
    if t["protein"] < tg["protein"] * 0.4:
        notes.append("蛋白质摄入偏低")
    low_cats = [c for c, days in coverage.items() if days <= 2]
    if "蔬菜" in low_cats:
        notes.append("蔬菜覆盖不足")
    if "水果" in low_cats:
        notes.append("水果覆盖不足")
    if "豆类" in low_cats:
        notes.append("豆类覆盖不足")
    if not notes:
        return "今日营养结构较为均衡，下一餐可优先考虑口味与价格。"
    return "已记录的饮食中" + "、".join(notes) + "，建议下一餐提高荤素搭配与多样性权重。"
