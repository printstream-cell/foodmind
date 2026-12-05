"""Step 2 / Step 6 · 本地个人饮食记忆。

- 历史订单（Mock JSON）→ 长期偏好 L、短期频率 S、重复疲劳 F
- 反馈（SQLite）→ 贝叶斯偏好更新 P = a / (a + b)
- 已记录饮食（SQLite）→ 营养摄入与食物类别覆盖

说明：购买记录不等于实际食用，两者在数据结构上严格分离。
"""
from __future__ import annotations

import json
import sqlite3
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

from nutrition import CATEGORY_MAP, balance_score, categories_of, nutrition_from_ingredients

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DB_PATH = BASE / "foodmind.db"
USER_ID = "demo-user-001"
PRIOR_ALPHA, PRIOR_BETA = 6.0, 4.0  # 先验 60%
SEED_VERSION = "2026-12-05.3"  # 种子数据版本，变化时自动重建演示饮食记录

WEEKDAY_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
CUISINES = ["川湘菜", "粤菜", "日料", "粉面", "轻食", "其他"]


# ---------------------------------------------------------------- 数据加载
def load_orders() -> list[dict]:
    orders = json.loads((DATA / "orders.json").read_text(encoding="utf-8"))
    today = date.today()
    for o in orders:
        o["date"] = (today - timedelta(days=o["days_ago"])).isoformat()
        o["weekday"] = WEEKDAY_CN[(today - timedelta(days=o["days_ago"])).weekday()]
    return orders


def load_restaurants() -> list[dict]:
    return json.loads((DATA / "restaurants.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- 数据库
def connect(check_same_thread: bool = False) -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=check_same_thread)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS preference (
            user_id TEXT, cuisine TEXT, alpha REAL, beta REAL, updated_at TEXT,
            PRIMARY KEY (user_id, cuisine)
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, user_id TEXT,
            cuisine TEXT, dish TEXT, action TEXT, source TEXT,
            alpha_after REAL, beta_after REAL
        );
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, user_id TEXT,
            dish TEXT, cuisine TEXT, scene TEXT,
            kcal REAL, protein REAL, carb REAL, fat REAL, fiber REAL,
            categories TEXT, source TEXT
        );
        """
    )
    for c in CUISINES:
        conn.execute(
            "INSERT OR IGNORE INTO preference VALUES (?,?,?,?,?)",
            (USER_ID, c, PRIOR_ALPHA, PRIOR_BETA, datetime.now().isoformat(timespec="seconds")),
        )
    conn.commit()
    row = conn.execute("SELECT value FROM meta WHERE key='seed_version'").fetchone()
    if row is None or row["value"] != SEED_VERSION:
        conn.execute("DELETE FROM meals")
        conn.commit()
        _seed_demo_meals(conn)
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('seed_version', ?)", (SEED_VERSION,))
        conn.commit()
    else:
        # 日期滚动：种子数据锚定在「运行当天」，跨天后今日摄入页会空白，
        # 所以一旦发现最新记录不是今天，就把演示记录整体重锚一次。
        newest = conn.execute(
            "SELECT MAX(date(ts)) FROM meals WHERE user_id=?", (USER_ID,)).fetchone()[0]
        if newest and newest != date.today().isoformat():
            conn.execute("DELETE FROM meals WHERE user_id=? AND source='mock'", (USER_ID,))
            conn.commit()
            _seed_demo_meals(conn)


def _seed_demo_meals(conn: sqlite3.Connection) -> None:
    """预置近 7 天已记录饮食，使「食物类别覆盖」图表有真实数据来源。"""
    today = date.today()
    # (days_ago, dish, cuisine, scene, kcal, protein, carb, fat, fiber, categories)
    rows = [
        (0, "全麦三明治 + 豆浆", "其他", "早餐", 420, 18, 55, 12, 5, ["主食", "豆类"]),
        (0, "广式鸡肉蔬菜饭", "粤菜", "午餐", 690, 34, 88, 26, 4, ["主食", "肉蛋类", "蔬菜"]),
        (0, "番茄鸡蛋面", "粉面", "晚餐", 620, 20, 96, 14, 5, ["主食", "肉蛋类", "蔬菜"]),
        (1, "牛肉面", "粉面", "午餐", 640, 26, 88, 14, 4, ["主食", "肉蛋类", "蔬菜"]),
        (1, "苹果", "其他", "加餐", 95, 1, 25, 0, 4, ["水果"]),
        (1, "鸡腿饭", "粤菜", "晚餐", 780, 32, 92, 30, 3, ["主食", "肉蛋类"]),
        (2, "红烧豆腐饭", "其他", "午餐", 700, 24, 96, 22, 8, ["主食", "豆类", "蔬菜"]),
        (2, "番茄炒蛋", "其他", "晚餐", 520, 22, 40, 28, 5, ["肉蛋类", "蔬菜"]),
        (3, "鸡腿饭", "粤菜", "午餐", 780, 32, 92, 30, 3, ["主食", "肉蛋类"]),
        (3, "青菜豆腐汤", "其他", "晚餐", 260, 14, 20, 10, 6, ["豆类", "蔬菜"]),
        (4, "三明治", "其他", "早餐", 380, 15, 46, 14, 3, ["主食"]),
        (4, "香蕉", "其他", "加餐", 105, 1, 27, 0, 3, ["水果"]),
        (5, "麻辣香锅", "川湘菜", "午餐", 900, 30, 80, 52, 4, ["主食", "肉蛋类"]),
        (5, "炒饭", "其他", "晚餐", 720, 18, 110, 24, 2, ["主食"]),
        (6, "燕麦牛奶", "其他", "早餐", 300, 12, 42, 9, 5, ["主食", "奶类"]),
        (6, "水饺", "其他", "晚餐", 600, 22, 74, 22, 3, ["主食", "肉蛋类"]),
    ]
    for (d, dish, cui, scene, kcal, p, c, f, fi, cats) in rows:
        clock = {"早餐": "08:10:00", "午餐": "12:30:00", "晚餐": "19:05:00", "加餐": "15:40:00"}
        ts = (today - timedelta(days=d)).isoformat() + " " + clock.get(scene, "12:30:00")
        conn.execute(
            "INSERT INTO meals (ts,user_id,dish,cuisine,scene,kcal,protein,carb,fat,fiber,categories,source)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (ts, USER_ID, dish, cui, scene, kcal, p, c, f, fi, json.dumps(cats, ensure_ascii=False), "mock"),
        )
    conn.commit()


def reset_demo(conn: sqlite3.Connection) -> None:
    """重置演示：清空反馈与当日新增记录，恢复先验。"""
    conn.execute("DELETE FROM feedback WHERE user_id=?", (USER_ID,))
    conn.execute("DELETE FROM preference WHERE user_id=?", (USER_ID,))
    conn.execute("DELETE FROM meals WHERE user_id=? AND source='user'", (USER_ID,))
    for c in CUISINES:
        conn.execute("INSERT INTO preference VALUES (?,?,?,?,?)",
                     (USER_ID, c, PRIOR_ALPHA, PRIOR_BETA, datetime.now().isoformat(timespec="seconds")))
    conn.commit()


# ---------------------------------------------------------------- 偏好（贝叶斯）
def get_pref(conn: sqlite3.Connection, cuisine: str) -> dict:
    row = conn.execute("SELECT * FROM preference WHERE user_id=? AND cuisine=?", (USER_ID, cuisine)).fetchone()
    if row is None:
        return {"cuisine": cuisine, "alpha": PRIOR_ALPHA, "beta": PRIOR_BETA, "p": PRIOR_ALPHA / (PRIOR_ALPHA + PRIOR_BETA)}
    a, b = float(row["alpha"]), float(row["beta"])
    likes = conn.execute("SELECT COUNT(*) FROM feedback WHERE user_id=? AND cuisine=? AND action='like'",
                         (USER_ID, cuisine)).fetchone()[0]
    dislikes = conn.execute("SELECT COUNT(*) FROM feedback WHERE user_id=? AND cuisine=? AND action='dislike'",
                            (USER_ID, cuisine)).fetchone()[0]
    return {"cuisine": cuisine, "alpha": a, "beta": b, "p": a / (a + b), "likes": likes, "dislikes": dislikes}


def all_prefs(conn: sqlite3.Connection) -> dict[str, dict]:
    return {c: get_pref(conn, c) for c in CUISINES}


def record_feedback(conn: sqlite3.Connection, cuisine: str, dish: str, action: str) -> dict:
    """action: like / dislike。a/b 更新后立即落库，下次推荐生效。"""
    da = 1.0 if action == "like" else 0.0
    db = 1.0 if action == "dislike" else 0.0
    before = get_pref(conn, cuisine)
    new_a, new_b = before["alpha"] + da, before["beta"] + db
    conn.execute(
        "UPDATE preference SET alpha=?, beta=?, updated_at=? WHERE user_id=? AND cuisine=?",
        (new_a, new_b, datetime.now().isoformat(timespec="seconds"), USER_ID, cuisine),
    )
    conn.execute(
        "INSERT INTO feedback (ts,user_id,cuisine,dish,action,source,alpha_after,beta_after) VALUES (?,?,?,?,?,?,?,?)",
        (datetime.now().isoformat(timespec="seconds"), USER_ID, cuisine, dish, action, "user",
         new_a, new_b),
    )
    conn.commit()
    after = get_pref(conn, cuisine)
    return {"before": before, "after": after}


def record_meal(conn: sqlite3.Connection, dish: str, cuisine: str, scene: str, nutrition: dict,
                categories: list[str]) -> None:
    conn.execute(
        "INSERT INTO meals (ts,user_id,dish,cuisine,scene,kcal,protein,carb,fat,fiber,categories,source)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (datetime.now().isoformat(timespec="seconds"), USER_ID, dish, cuisine, scene,
         nutrition["kcal"], nutrition["protein"], nutrition["carb"], nutrition["fat"], nutrition["fiber"],
         json.dumps(categories, ensure_ascii=False), "user"),
    )
    conn.commit()


def today_meals(conn: sqlite3.Connection) -> list[dict]:
    today = date.today().isoformat()
    rows = conn.execute(
        "SELECT * FROM meals WHERE user_id=? AND substr(ts,1,10)=? ORDER BY ts", (USER_ID, today)
    ).fetchall()
    return [dict(r) for r in rows]


def category_coverage(conn: sqlite3.Connection, days: int = 7) -> dict[str, int]:
    """近 N 天每个食物类别被摄入的天数（去重按天）。"""
    start = (date.today() - timedelta(days=days - 1)).isoformat()
    rows = conn.execute(
        "SELECT substr(ts,1,10) AS d, categories FROM meals WHERE user_id=? AND substr(ts,1,10)>=?",
        (USER_ID, start),
    ).fetchall()
    cov = {c: set() for c in ["主食", "肉蛋类", "蔬菜", "水果", "豆类", "奶类"]}
    for r in rows:
        for c in json.loads(r["categories"] or "[]"):
            if c in cov:
                cov[c].add(r["d"])
    return {c: len(v) for c, v in cov.items()}


# ---------------------------------------------------------------- 画像与偏好预测
TASTE_DIMS = [("辣度", "spicy"), ("油腻", "oil"), ("咸度", "salt"), ("甜度", "sweet")]
SCENES = ["早餐", "午餐", "加餐", "晚餐", "夜宵"]
PRICE_BANDS = [("<15", 0, 15), ("15–25", 15, 25), ("25–35", 25, 35), ("35–45", 35, 45), ("≥45", 45, 999)]


def taste_profile(orders: list[dict]) -> dict:
    """口味四维（0~1）+ 清淡指数。只统计午/晚/夜宵正餐，避免咖啡与早餐把均值稀释。"""
    meals = [o for o in orders if o.get("scene") in ("午餐", "晚餐", "夜宵")] or orders
    dims = {}
    for label, key in TASTE_DIMS:
        dims[label] = round(sum(float(o.get(key, 0)) for o in meals) / (3 * len(meals)), 3)
    dims["清淡"] = round(max(0.0, 1 - (dims["辣度"] + dims["油腻"] + dims["咸度"]) / 3), 3)
    return dims


VEG_NAMES = CATEGORY_MAP["蔬菜"]


def veg_share(order: dict) -> float:
    """蔬菜克重占整份的比例，比「有没有青菜」更能反映结构。"""
    total = sum(float(i["grams"]) for i in order.get("ingredients", [])) or 1.0
    veg = sum(float(i["grams"]) for i in order.get("ingredients", []) if i["name"] in VEG_NAMES)
    return round(veg / total, 3)


def time_heat(orders: list[dict]) -> dict:
    """周几 × 餐次的下单次数，用于热力图。"""
    grid = {sc: [0] * 7 for sc in SCENES}
    for o in orders:
        wd = WEEKDAY_CN.index(o["weekday"]) if o.get("weekday") in WEEKDAY_CN else 0
        sc = o.get("scene") or "午餐"
        if sc in grid:
            grid[sc][wd] += 1
    return grid


def price_bands(orders: list[dict]) -> list[dict]:
    out = []
    for label, lo, hi in PRICE_BANDS:
        cnt = sum(1 for o in orders if lo <= o["price"] < hi)
        out.append({"band": label, "count": cnt})
    return out


def top_dishes(orders: list[dict], k: int = 5) -> list[dict]:
    cnt = Counter(o["dish"] for o in orders)
    rows = []
    for dish, times in cnt.most_common(k):
        same = [o for o in orders if o["dish"] == dish]
        rows.append({
            "dish": dish,
            "brand": same[0]["brand"],
            "times": times,
            "last_days_ago": min(o["days_ago"] for o in same),
            "avg_price": round(sum(o["price"] for o in same) / times, 1),
            "cuisine": same[0]["cuisine"],
        })
    return rows


def weekly_trend(orders: list[dict], weeks: int = 8) -> list[dict]:
    """按周聚合：单量、午晚餐平均热量、含蔬菜比例。用于看饮食结构的变化趋势。"""
    out = []
    for w in range(weeks - 1, -1, -1):
        lo, hi = w * 7, w * 7 + 6
        chunk = [o for o in orders if lo <= o["days_ago"] <= hi]
        main = [o for o in chunk if o.get("scene") in ("午餐", "晚餐")]
        base = main or chunk
        label = "本周" if w == 0 else ("上周" if w == 1 else f"{w}周前")
        out.append({
            "label": label,
            "orders": len(chunk),
            "avg_kcal": round(sum(o["nutrition"]["kcal"] for o in base) / len(base)) if base else 0,
            "veg_ratio": round(sum(veg_share(o) for o in base) / len(base), 3) if base else 0,
        })
    return out


def health_index(orders: list[dict]) -> dict:
    """结构性健康指数（规则计算，非医学评估）。"""
    main = [o for o in orders if o.get("scene") in ("午餐", "晚餐")] or orders
    veg = sum(veg_share(o) for o in main) / len(main)
    spicy = sum(1 for o in main if o.get("spicy", 0) >= 3) / len(main)
    oily = sum(1 for o in main if o.get("oil", 0) >= 3) / len(main)
    fiber = sum(float(o["nutrition"]["fiber"]) for o in main) / len(main)
    score = 100 * (0.42 * veg + 0.20 * (1 - spicy) + 0.20 * (1 - oily) + 0.18 * min(1.0, fiber / 8))
    return {"score": round(score), "veg_ratio": round(veg, 3), "spicy_share": round(spicy, 3),
            "oily_share": round(oily, 3), "avg_fiber": round(fiber, 1)}


def platform_mix(orders: list[dict]) -> dict:
    cnt = Counter(o.get("platform", "美团") for o in orders)
    return {k: round(v / len(orders), 3) for k, v in cnt.most_common()}


def category_mix(orders: list[dict], top: int = 6) -> list[dict]:
    cnt = Counter(o.get("category", "其他") for o in orders)
    return [{"category": k, "count": v, "share": round(v / len(orders), 3)}
            for k, v in cnt.most_common(top)]


def persona_labels(orders: list[dict], taste: dict, hp: dict, mix: dict) -> list[dict]:
    """从数据自动归纳的画像标签，带判断依据，避免只做装饰。"""
    main = [o for o in orders if o.get("scene") in ("午餐", "晚餐")] or orders
    spicy_share = sum(1 for o in orders if o.get("spicy", 0) >= 2) / len(orders)
    night = sum(1 for o in orders if o.get("scene") == "夜宵") / len(orders)
    breakfast = sum(1 for o in orders if o.get("scene") == "早餐") / len(orders)
    coffee = sum(1 for o in orders if o["dish"] == "冰美式")
    light = sum(1 for o in orders if o["cuisine"] == "轻食")
    repeat = 1 - len({o["dish"] for o in orders}) / len(orders)
    avg_price = sum(o["price"] for o in orders) / len(orders)
    top_platform = max(mix.items(), key=lambda kv: kv[1])[0] if mix else "美团"

    out = []
    if taste["辣度"] >= 0.50:
        out.append({"label": "重口偏好", "tone": "warn",
                    "note": f"辣度均值 {taste['辣度']:.2f}/1.0，{spicy_share * 100:.0f}% 的订单在中辣以上"})
    if taste["油腻"] >= 0.60:
        out.append({"label": "重油", "tone": "warn", "note": f"油腻均值 {taste['油腻']:.2f}/1.0"})
    if night >= 0.10:
        out.append({"label": "夜宵体质", "tone": "warn",
                    "note": f"夜宵占 {night * 100:.0f}%，共 {sum(1 for o in orders if o.get('scene') == '夜宵')} 单"})
    if breakfast >= 0.14:
        out.append({"label": "早餐规律", "tone": "good", "note": f"早餐占比 {breakfast * 100:.0f}%，作息相对稳定"})
    if coffee >= 3:
        out.append({"label": "咖啡续命", "tone": "neutral", "note": f"累计 {coffee} 杯冰美式，集中在下午"})
    if light >= 3:
        out.append({"label": "有减脂意识", "tone": "good", "note": f"{light} 单轻食沙拉，占 {light / len(orders) * 100:.0f}%"})
    if hp["veg_ratio"] < 0.5:
        out.append({"label": "蔬菜缺口", "tone": "warn",
                    "note": f"午晚餐含蔬菜仅 {hp['veg_ratio'] * 100:.0f}%，纤维日均 {hp['avg_fiber']}g"})
    if avg_price <= 28:
        out.append({"label": "价格敏感", "tone": "neutral",
                    "note": f"平均 ¥{avg_price:.1f}，集中在 ¥25–35 价格带"})
    if repeat >= 0.45:
        out.append({"label": "复购型", "tone": "neutral", "note": f"{repeat * 100:.0f}% 的订单是重复菜品，换新意愿低"})
    if mix and mix[top_platform] < 0.7:
        out.append({"label": "多平台比价", "tone": "good",
                    "note": "、".join(f"{k} {v * 100:.0f}%" for k, v in list(mix.items())[:3])})
    return out[:6]


def build_profile(orders: list[dict], candidates: list[dict], conn: sqlite3.Connection,
                  intent: dict | None = None) -> dict:
    total = len(orders)
    l_cnt = Counter(o["cuisine"] for o in orders)
    recent = [o for o in orders if o["days_ago"] <= 6]
    s_cnt = Counter(o["cuisine"] for o in recent)

    l_dist = {c: round(l_cnt.get(c, 0) / total, 4) for c in CUISINES}
    s_dist = {c: round(s_cnt.get(c, 0) / max(1, len(recent)), 4) for c in CUISINES}

    # 近 7 天逐日（含无订单的日期）
    today = date.today()
    by_day = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        day_orders = [o for o in orders if o["days_ago"] == i]
        by_day.append({
            "date": d.isoformat(),
            "weekday": WEEKDAY_CN[d.weekday()],
            "spicy": sum(1 for o in day_orders if o["cuisine"] == "川湘菜"),
            "other": sum(1 for o in day_orders if o["cuisine"] != "川湘菜"),
        })

    fatigue = {c: min(1.0, s_cnt.get(c, 0) / 4.0) for c in CUISINES}

    # 当前需求匹配 C_c ∈ [-1, 1]：负值表示与本次诉求冲突（如明确要求少辣却全是重辣）
    goal = (intent or {}).get("health_goal", "均衡")
    spicy_pref = (intent or {}).get("spicy_pref", "neutral")
    cuisines_present = {x["cuisine"] for x in candidates}
    c_match = {}
    for c in CUISINES:
        dishes = [x for x in candidates if x["cuisine"] == c]
        if not dishes:
            c_match[c] = 0.0
            continue
        avg_spicy = sum(d["spicy"] for d in dishes) / len(dishes)
        veg_ratio = sum(1 for d in dishes if "蔬菜" in categories_of(d["ingredients"])) / len(dishes)
        health_fit = sum(
            balance_score(nutrition_from_ingredients(d["ingredients"]), goal) for d in dishes
        ) / len(dishes)
        norm_spicy = avg_spicy / 3.0
        if spicy_pref == "reduce":
            spicy_fit = 1 - 2 * norm_spicy          # 重辣 → 负值
        elif spicy_pref == "want":
            spicy_fit = 2 * norm_spicy - 1
        else:
            spicy_fit = 0.75 - 0.15 * norm_spicy
        c_match[c] = round(max(-0.6, 0.60 * spicy_fit + 0.25 * health_fit + 0.15 * veg_ratio), 4)

    u_scores, raw_vals = {}, {}
    for c in CUISINES:
        if c not in cuisines_present:
            continue
        raw_vals[c] = (0.5 * l_dist[c] + 0.3 * s_dist[c]
                       + 0.2 * c_match[c] - 0.15 * fatigue[c])
    mx = max(raw_vals.values()) if raw_vals else 1.0
    for c, raw in raw_vals.items():
        u_scores[c] = round(max(0.0, raw / mx) if mx > 0 else 0.0, 4)

    top_cuisine = max(l_cnt.items(), key=lambda kv: kv[1])[0]
    recent_top = max(s_cnt.items(), key=lambda kv: kv[1])[0] if s_cnt else None

    taste = taste_profile(orders)
    hp = health_index(orders)
    mix = platform_mix(orders)

    return {
        "order_count": total,
        "days_span": max(o["days_ago"] for o in orders) + 1,
        "distinct_dishes": len({o["dish"] for o in orders}),
        "avg_price": round(sum(o["price"] for o in orders) / total, 1),
        "avg_distance": round(sum(o.get("distance_km", 0) for o in orders) / total, 1),
        "avg_promo": round(sum(o.get("promo", 0) for o in orders) / total, 1),
        "top_cuisine": top_cuisine,
        "recent_top_cuisine": recent_top,
        "long_term": l_dist,
        "short_term": s_dist,
        "recent_counts": {c: s_cnt.get(c, 0) for c in CUISINES},
        "fatigue": fatigue,
        "current_match": c_match,
        "u_scores": u_scores,
        "recent7": by_day,
        "recent_spicy_ratio": round(s_cnt.get("川湘菜", 0) / max(1, len(recent)), 3),
        # ---- 画像扩展
        "taste": taste,
        "time_heat": time_heat(orders),
        "price_bands": price_bands(orders),
        "top_dishes": top_dishes(orders),
        "weekly": weekly_trend(orders),
        "health": hp,
        "platform_mix": mix,
        "category_mix": category_mix(orders),
        "repeat_rate": round(1 - len({o["dish"] for o in orders}) / total, 3),
        "main_meals": sum(1 for o in orders if o.get("scene") in ("午餐", "晚餐", "夜宵")),
        "labels": persona_labels(orders, taste, hp, mix),
    }


def predict_text(profile: dict, intent: dict) -> str:
    """生成「Agent 偏好预测」的自然语言说明（规则模板，可替换为 LLM）。"""
    top = profile["top_cuisine"]
    ranked = sorted(profile["u_scores"].items(), key=lambda kv: kv[1], reverse=True)
    preferred = "、".join(c for c, _ in ranked[:2])
    parts = [f"长期 {profile['order_count']} 单里{top}占 {profile['long_term'].get(top, 0) * 100:.0f}%"]
    taste = profile.get("taste", {})
    if taste:
        parts.append(f"辣度均值 {taste['辣度']:.2f}/1.0、油腻 {taste['油腻']:.2f}/1.0")
    recent = profile["recent_top_cuisine"]
    if recent == top:
        parts.append(f"近 7 天{top}又下了 {profile['recent_counts'].get(top, 0)} 单，重复疲劳上升")
    if intent.get("spicy_pref") == "reduce":
        parts.append("且本次明确要求减少辛辣")
    elif intent.get("spicy_pref") == "want":
        parts.append("并明确表达想吃辣")
    goal = intent.get("health_goal", "均衡")
    if goal != "均衡":
        parts.append(f"本次健康目标是{goal}")
    parts.append(f"综合长短期偏好与本轮需求，本轮优先考虑{preferred}")
    return "，".join(parts) + "。"
