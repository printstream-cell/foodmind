"""生成 FoodMind Demo 的确定性 Mock 数据（orders / restaurants / prices）。

运行: python3 scripts/seed_data.py
输出: data/orders.json, data/restaurants.json, data/prices.json

所有数据均为模拟数据：商家名、评分、价格为构造值，仅用于验证业务算法，
不代表真实商家或真实报价。固定随机种子，保证每次生成结果一致。
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from nutrition import categories_of, nutrition_from_ingredients  # noqa: E402
from datetime import date, timedelta  # noqa: E402

DATA = BASE / "data"
RNG = random.Random(20261204)

# ---------------------------------------------------------------- 餐品库
# dish/brand/cuisine/category/price/rating/distance_km/delivery_min
# spicy/oil/salt/sweet（0-3）/ingredients[(食材,克重)]/tags
MENU = [
    # ---- 川湘菜
    dict(dish="麻辣香锅（小份）", brand="嘿辣·麻辣香锅", cuisine="川湘菜", category="麻辣烫/香锅",
         price=35.0, rating=4.7, distance_km=2.6, delivery_min=34, spicy=3, oil=3, salt=3, sweet=0,
         ingredients=[("五花肉", 80), ("土豆", 90), ("藕片", 60), ("青菜", 80), ("食用油", 18)],
         tags=["重油重辣", "分量足"]),
    dict(dish="水煮肉片饭", brand="蜀香源·川菜小炒", cuisine="川湘菜", category="盖饭便当",
         price=28.0, rating=4.6, distance_km=2.4, delivery_min=30, spicy=3, oil=3, salt=3, sweet=0,
         ingredients=[("猪里脊", 110), ("米饭", 250), ("青菜", 80), ("食用油", 20)],
         tags=["下饭", "重油"]),
    dict(dish="香辣牛肉盖饭", brand="牛味儿·湘式盖码", cuisine="川湘菜", category="盖饭便当",
         price=26.0, rating=4.8, distance_km=1.2, delivery_min=25, spicy=3, oil=2, salt=3, sweet=0,
         ingredients=[("牛肉", 110), ("米饭", 240), ("青椒", 60), ("食用油", 14)],
         tags=["牛肉", "香辣"]),
    dict(dish="剁椒鱼头饭", brand="湘里人家·剁椒", cuisine="川湘菜", category="盖饭便当",
         price=32.0, rating=4.5, distance_km=2.9, delivery_min=36, spicy=3, oil=2, salt=3, sweet=0,
         ingredients=[("鱼片", 150), ("米饭", 240), ("青菜", 80), ("食用油", 12)],
         tags=["鲜辣", "鱼"]),
    dict(dish="农家小炒肉饭", brand="灶台边·湘菜", cuisine="川湘菜", category="盖饭便当",
         price=25.0, rating=4.4, distance_km=2.1, delivery_min=28, spicy=2, oil=3, salt=3, sweet=0,
         ingredients=[("五花肉", 90), ("米饭", 240), ("青椒", 80), ("食用油", 16)],
         tags=["家常", "油多"]),
    dict(dish="辣子鸡盖饭", brand="渝味小馆", cuisine="川湘菜", category="盖饭便当",
         price=31.0, rating=4.9, distance_km=1.8, delivery_min=29, spicy=3, oil=3, salt=2, sweet=0,
         ingredients=[("鸡腿肉", 150), ("米饭", 240), ("青椒", 50), ("食用油", 22)],
         tags=["酥脆", "重辣"]),
    dict(dish="酸辣鸡杂饭", brand="巷子口·酸辣", cuisine="川湘菜", category="盖饭便当",
         price=27.0, rating=4.3, distance_km=1.6, delivery_min=27, spicy=2, oil=2, salt=3, sweet=1,
         ingredients=[("鸡腿肉", 100), ("米饭", 240), ("青菜", 70), ("食用油", 14)],
         tags=["酸辣开胃"]),

    # ---- 粤菜
    dict(dish="广式鸡肉蔬菜饭", brand="煲仔正·广式烧腊", cuisine="粤菜", category="烧腊卤味",
         price=27.8, rating=4.9, distance_km=1.5, delivery_min=26, spicy=0, oil=1, salt=2, sweet=1,
         ingredients=[("米饭", 250), ("鸡腿肉", 140), ("青菜", 100), ("西兰花", 60)],
         tags=["荤素搭配", "蒸制少油"]),
    dict(dish="广式烧腊饭", brand="陈记烧腊", cuisine="粤菜", category="烧腊卤味",
         price=28.0, rating=4.8, distance_km=1.2, delivery_min=24, spicy=0, oil=2, salt=3, sweet=2,
         ingredients=[("烧腊", 140), ("米饭", 250), ("青菜", 80)],
         tags=["咸香", "招牌"]),
    dict(dish="白切鸡饭", brand="粤膳坊", cuisine="粤菜", category="烧腊卤味",
         price=30.0, rating=4.6, distance_km=2.0, delivery_min=30, spicy=0, oil=1, salt=2, sweet=1,
         ingredients=[("鸡腿肉", 160), ("米饭", 240), ("青菜", 80)],
         tags=["清淡", "姜葱"]),
    dict(dish="港式煲仔饭", brand="煲仔正·广式烧腊", cuisine="粤菜", category="盖饭便当",
         price=34.0, rating=4.7, distance_km=1.5, delivery_min=32, spicy=0, oil=2, salt=3, sweet=1,
         ingredients=[("烧腊", 110), ("米饭", 260), ("青菜", 80), ("鸡蛋", 50)],
         tags=["锅巴", "咸香"]),
    dict(dish="港式云吞面", brand="深水埗面家", cuisine="粤菜", category="汤面粉面",
         price=24.0, rating=4.5, distance_km=2.2, delivery_min=28, spicy=0, oil=1, salt=2, sweet=0,
         ingredients=[("云吞", 120), ("面条", 150), ("青菜", 60)],
         tags=["清淡", "汤面"]),
    dict(dish="滑蛋牛肉饭", brand="粤膳坊", cuisine="粤菜", category="盖饭便当",
         price=29.0, rating=4.9, distance_km=0.9, delivery_min=22, spicy=0, oil=2, salt=2, sweet=1,
         ingredients=[("牛肉", 110), ("鸡蛋", 60), ("米饭", 240), ("青菜", 60)],
         tags=["滑蛋", "高蛋白"]),

    # ---- 日料
    dict(dish="日式咖喱饭", brand="咖喱屋·日式简餐", cuisine="日料", category="日式简餐",
         price=32.0, rating=4.9, distance_km=2.3, delivery_min=31, spicy=1, oil=2, salt=2, sweet=2,
         ingredients=[("鸡腿肉", 120), ("米饭", 250), ("土豆", 80), ("胡萝卜", 50), ("咖喱酱", 60)],
         tags=["浓郁", "微甜"]),
    dict(dish="照烧鸡排饭", brand="鸟烧·日式定食", cuisine="日料", category="日式简餐",
         price=30.0, rating=4.8, distance_km=1.7, delivery_min=27, spicy=0, oil=2, salt=2, sweet=3,
         ingredients=[("鸡腿肉", 150), ("米饭", 240), ("西兰花", 70)],
         tags=["甜咸", "鸡排"]),
    dict(dish="鳗鱼饭", brand="鳗鱼专门店", cuisine="日料", category="日式简餐",
         price=44.0, rating=4.9, distance_km=3.0, delivery_min=38, spicy=0, oil=2, salt=2, sweet=3,
         ingredients=[("鳗鱼", 130), ("米饭", 250)],
         tags=["甜口", "高价"]),
    dict(dish="三文鱼饭", brand="渔·刺身丼", cuisine="日料", category="日式简餐",
         price=40.0, rating=4.7, distance_km=2.8, delivery_min=35, spicy=0, oil=1, salt=2, sweet=0,
         ingredients=[("三文鱼", 120), ("米饭", 240), ("牛油果", 50)],
         tags=["生食", "高蛋白"]),
    dict(dish="牛肉丼", brand="牛丼屋", cuisine="日料", category="日式简餐",
         price=28.0, rating=4.4, distance_km=1.4, delivery_min=24, spicy=0, oil=2, salt=3, sweet=2,
         ingredients=[("牛肉", 120), ("米饭", 240), ("青菜", 50)],
         tags=["甜咸", "快"]),
    dict(dish="天妇罗乌冬", brand="面屋·天妇罗", cuisine="日料", category="汤面粉面",
         price=26.0, rating=4.6, distance_km=2.0, delivery_min=29, spicy=0, oil=2, salt=2, sweet=1,
         ingredients=[("面条", 160), ("鱼片", 60), ("青菜", 60), ("食用油", 12)],
         tags=["汤面", "油炸"]),

    # ---- 粉面
    dict(dish="番茄鸡蛋面", brand="家常面馆", cuisine="粉面", category="汤面粉面",
         price=18.0, rating=4.7, distance_km=0.8, delivery_min=22, spicy=0, oil=1, salt=2, sweet=1,
         ingredients=[("面条", 160), ("番茄", 100), ("鸡蛋", 60), ("青菜", 60)],
         tags=["清淡", "便宜"]),
    dict(dish="牛肉拉面", brand="兰州·牛肉面", cuisine="粉面", category="汤面粉面",
         price=24.0, rating=4.5, distance_km=1.6, delivery_min=26, spicy=1, oil=1, salt=3, sweet=0,
         ingredients=[("牛肉", 60), ("面条", 180), ("青菜", 60)],
         tags=["汤面", "咸鲜"]),
    dict(dish="桂林米粉", brand="阿婆米粉", cuisine="粉面", category="汤面粉面",
         price=20.0, rating=4.4, distance_km=1.9, delivery_min=27, spicy=1, oil=2, salt=3, sweet=0,
         ingredients=[("米粉", 170), ("猪里脊", 70), ("青菜", 60)],
         tags=["酸笋", "实惠"]),
    dict(dish="酸辣粉", brand="渝味小吃", cuisine="粉面", category="汤面粉面",
         price=16.0, rating=4.6, distance_km=1.1, delivery_min=20, spicy=3, oil=3, salt=3, sweet=1,
         ingredients=[("米粉", 130), ("花生酱", 20), ("青菜", 50), ("食用油", 15)],
         tags=["酸辣", "夜宵"]),
    dict(dish="鲜虾云吞面", brand="深水埗面家", cuisine="粉面", category="汤面粉面",
         price=22.0, rating=4.8, distance_km=2.2, delivery_min=28, spicy=0, oil=1, salt=2, sweet=0,
         ingredients=[("云吞", 110), ("面条", 140), ("青菜", 60)],
         tags=["清淡", "鲜"]),

    # ---- 轻食
    dict(dish="鸡胸肉杂粮轻食", brand="轻食研习社", cuisine="轻食", category="轻食沙拉",
         price=29.0, rating=4.8, distance_km=0.9, delivery_min=25, spicy=0, oil=1, salt=1, sweet=1,
         ingredients=[("鸡胸肉", 130), ("杂粮饭", 180), ("生菜", 80), ("西兰花", 70), ("玉米", 60)],
         tags=["高蛋白", "低油"]),
    dict(dish="牛油果鸡胸沙拉", brand="Green Bowl", cuisine="轻食", category="轻食沙拉",
         price=34.0, rating=4.7, distance_km=1.3, delivery_min=28, spicy=0, oil=2, salt=1, sweet=1,
         ingredients=[("鸡胸肉", 110), ("牛油果", 70), ("生菜", 100), ("玉米", 50)],
         tags=["沙拉", "低GI"]),
    dict(dish="藜麦虾仁碗", brand="Green Bowl", cuisine="轻食", category="轻食沙拉",
         price=36.0, rating=4.9, distance_km=1.3, delivery_min=30, spicy=0, oil=1, salt=1, sweet=0,
         ingredients=[("藜麦", 120), ("鱼片", 100), ("西兰花", 80), ("玉米", 50)],
         tags=["藜麦", "高纤"]),
    dict(dish="全麦鸡胸三明治", brand="晨食三明治", cuisine="轻食", category="轻食沙拉",
         price=19.0, rating=4.5, distance_km=0.6, delivery_min=18, spicy=0, oil=1, salt=2, sweet=1,
         ingredients=[("全麦面包", 90), ("鸡胸肉", 80), ("生菜", 40), ("芝士", 15)],
         tags=["早餐", "便携"]),

    # ---- 其他
    dict(dish="黄焖鸡米饭", brand="杨记黄焖鸡", cuisine="其他", category="盖饭便当",
         price=22.0, rating=4.6, distance_km=1.4, delivery_min=26, spicy=1, oil=2, salt=3, sweet=1,
         ingredients=[("鸡腿肉", 120), ("米饭", 250), ("青菜", 60), ("食用油", 10)],
         tags=["家常", "下饭"]),
    dict(dish="韩式拌饭", brand="首尔食堂", cuisine="其他", category="盖饭便当",
         price=28.0, rating=4.7, distance_km=2.1, delivery_min=30, spicy=2, oil=2, salt=2, sweet=1,
         ingredients=[("米饭", 240), ("牛肉", 80), ("青菜", 80), ("鸡蛋", 50)],
         tags=["拌饭", "蔬菜多"]),
    dict(dish="潮汕猪脚饭", brand="卤味铺子", cuisine="其他", category="烧腊卤味",
         price=29.0, rating=4.8, distance_km=2.3, delivery_min=31, spicy=1, oil=3, salt=3, sweet=1,
         ingredients=[("五花肉", 120), ("米饭", 250), ("青菜", 70)],
         tags=["卤味", "重油"]),
    dict(dish="皮蛋瘦肉粥套餐", brand="粥全粥到", cuisine="其他", category="粥品早餐",
         price=17.0, rating=4.4, distance_km=0.7, delivery_min=20, spicy=0, oil=1, salt=2, sweet=0,
         ingredients=[("米饭", 160), ("猪里脊", 50), ("鸡蛋", 40), ("青菜", 50)],
         tags=["养胃", "早餐"]),
    dict(dish="手抓饼加豆浆", brand="早安早餐铺", cuisine="其他", category="粥品早餐",
         price=12.0, rating=4.3, distance_km=0.5, delivery_min=15, spicy=0, oil=3, salt=2, sweet=1,
         ingredients=[("全麦面包", 80), ("鸡蛋", 50), ("豆浆", 300), ("食用油", 12)],
         tags=["早餐", "便宜"]),
    dict(dish="香辣烤串拼盘", brand="夜宵烧烤档", cuisine="其他", category="烧烤夜宵",
         price=38.0, rating=4.6, distance_km=2.7, delivery_min=35, spicy=3, oil=3, salt=3, sweet=1,
         ingredients=[("牛肉", 90), ("鸡腿肉", 90), ("青椒", 40), ("食用油", 20)],
         tags=["夜宵", "重口"]),
    dict(dish="炸鸡汉堡套餐", brand="脆皮炸鸡", cuisine="其他", category="汉堡炸鸡",
         price=33.0, rating=4.5, distance_km=1.8, delivery_min=27, spicy=1, oil=3, salt=3, sweet=2,
         ingredients=[("鸡腿肉", 150), ("全麦面包", 90), ("生菜", 30), ("可乐", 330), ("食用油", 20)],
         tags=["高油", "快乐"]),
    dict(dish="冰美式", brand="早八咖啡", cuisine="其他", category="饮品甜品",
         price=13.0, rating=4.7, distance_km=0.4, delivery_min=14, spicy=0, oil=0, salt=0, sweet=0,
         ingredients=[("咖啡", 350)],
         tags=["提神", "0糖"]),
]

CANDIDATE_COUNT = 36

# 最近 7 天 8 单：川湘 3 / 粤菜 2 / 粉面 1 / 轻食 1 / 其他 1
RECENT_PLAN = [
    (0, "午餐", "香辣牛肉盖饭", 26.0, 12),
    (0, "晚餐", "麻辣香锅（小份）", 35.0, 19),
    (1, "午餐", "广式鸡肉蔬菜饭", 27.8, 12),
    (1, "加餐", "冰美式", 13.0, 15),
    (2, "晚餐", "水煮肉片饭", 28.0, 19),
    (3, "午餐", "酸辣粉", 16.0, 12),
    (4, "午餐", "鸡胸肉杂粮轻食", 29.0, 12),
    (5, "晚餐", "港式煲仔饭", 34.0, 19),
]

OLDER_CUISINE_WEIGHT = {"川湘菜": 20, "粤菜": 13, "日料": 10, "粉面": 8, "轻食": 5, "其他": 4}

PLATFORMS = [("美团", 0.62), ("饿了么", 0.25), ("淘宝闪购", 0.13)]
SCENE_HOUR = {"早餐": 8, "午餐": 12, "晚餐": 19, "夜宵": 22, "加餐": 15}
DIST_CUISINE = {"川湘菜": 2.4, "粤菜": 1.8, "日料": 2.6, "粉面": 1.4, "轻食": 1.1, "其他": 1.6}
WEEKDAY_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def _pick_platform() -> str:
    r, acc = RNG.random(), 0.0
    for name, p in PLATFORMS:
        acc += p
        if r <= acc:
            return name
    return "美团"


def _with_nutrition(d: dict) -> dict:
    n = nutrition_from_ingredients([{"name": k, "grams": g} for k, g in d["ingredients"]])
    return {**d, "nutrition": n, "categories": sorted(categories_of(d["ingredients"]))}


def _order(oid: int, days_ago: int, scene: str, dish: dict, price: float, hour: int) -> dict:
    d = date.today() - timedelta(days=days_ago)
    full = _with_nutrition(dish)
    return {
        "order_id": f"MO{oid}",
        "days_ago": days_ago,
        "date": d.isoformat(),
        "weekday": WEEKDAY_CN[d.weekday()],
        "hour": hour,
        "scene": scene,
        "dish": full["dish"],
        "brand": full["brand"],
        "cuisine": full["cuisine"],
        "category": full["category"],
        "price": round(price, 1),
        "promo": float(RNG.choice([0, 0, 2, 3, 5, 5, 8])),
        "delivery_fee": float(RNG.choice([0, 0, 1, 2, 2, 3, 4])),
        "platform": _pick_platform(),
        "rating": full["rating"],
        "distance_km": round(max(0.4, DIST_CUISINE[full["cuisine"]] + RNG.uniform(-0.5, 0.9)), 1),
        "spicy": full["spicy"], "oil": full["oil"], "salt": full["salt"], "sweet": full["sweet"],
        "ingredients": [{"name": k, "grams": g} for k, g in full["ingredients"]],
        "nutrition": full["nutrition"],
        "categories": full["categories"],
        "payment": "mock",
    }


def build_orders() -> list[dict]:
    by_name = {d["dish"]: d for d in MENU}
    orders: list[dict] = []
    oid = 1000

    for days_ago, scene, name, price, hour in RECENT_PLAN:
        orders.append(_order(oid, days_ago, scene, by_name[name], price, hour))
        oid += 1

    weighted: list[str] = []
    for cui, w in OLDER_CUISINE_WEIGHT.items():
        weighted += [cui] * w
    RNG.shuffle(weighted)

    days = list(range(8, 60))
    for i, cui in enumerate(weighted):
        pool = [d for d in MENU if d["cuisine"] == cui]
        dish = RNG.choice(pool)
        days_ago = days[min(len(days) - 1, i * len(days) // len(weighted))]
        scene = RNG.choices(["午餐", "晚餐", "早餐", "夜宵", "加餐"], [5, 5, 3, 2, 2])[0]
        hour = SCENE_HOUR[scene] + RNG.randint(-1, 1)
        price = round(dish["price"] * RNG.uniform(0.92, 1.08), 1)
        orders.append(_order(oid, days_ago, scene, dish, price, hour))
        oid += 1

    orders.sort(key=lambda o: (o["days_ago"], o["hour"]))
    return orders


def build_restaurants() -> list[dict]:
    """当前 3km 内可点的候选池。"""
    items = sorted([d for d in MENU if d["distance_km"] <= 3.0], key=lambda d: d["distance_km"])
    out = []
    for i, d in enumerate(items[:CANDIDATE_COUNT], 1):
        full = _with_nutrition(d)
        out.append({
            "dish_id": f"D{i:02d}",
            "cuisine": full["cuisine"],
            "category": full["category"],
            "dish": full["dish"],
            "restaurant": full["brand"],
            "price": full["price"],
            "rating": full["rating"],
            "distance_km": full["distance_km"],
            "delivery_min": full["delivery_min"],
            "spicy": full["spicy"],
            "oil": full["oil"],
            "ingredients": [{"name": k, "grams": g} for k, g in full["ingredients"]],
            "tags": full["tags"],
            "source": "mock",
        })
    return out


def build_prices(restaurants: list[dict]) -> dict:
    """三平台报价：同一 SKU，差异来自优惠与配送费（确定性生成）。"""
    out = {}
    for r in restaurants:
        quotes = {}
        for platform, promos, deliveries, eta_delta in (
            ("美团", [3, 5], [0, 2, 3], 0),
            ("淘宝闪购", [4, 5, 6], [0], 4),
            ("京东外卖", [2, 3], [1, 2, 3], 2),
        ):
            quotes[platform] = {
                "item_price": round(r["price"] + 1.0, 1),
                "discount": float(RNG.choice(promos)),
                "delivery_fee": float(RNG.choice(deliveries)),
                "packaging_fee": 1.0,
                "eta_min": r["delivery_min"] + eta_delta,
                "matched": True,
                "match_key": f'{r["restaurant"]}|{r["dish"]}|标准份|1',
                "source": "mock",
                "captured_at": "2026-12-04T12:00:00+08:00",
            }
        out[r["dish_id"]] = quotes
    return out


def main() -> None:
    orders = build_orders()
    restaurants = build_restaurants()
    prices = build_prices(restaurants)

    (DATA / "orders.json").write_text(json.dumps(orders, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "restaurants.json").write_text(json.dumps(restaurants, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "prices.json").write_text(json.dumps(prices, ensure_ascii=False, indent=1), encoding="utf-8")

    n = len(orders)
    avg = sum(o["price"] for o in orders) / n
    recent = [o for o in orders if o["days_ago"] <= 6]
    print(f"orders={n}  avg=¥{avg:.1f}  recent7={len(recent)}")
    print("  长期菜系:", {k: f"{v / n * 100:.0f}%" for k, v in Counter(o["cuisine"] for o in orders).most_common()})
    print("  近7天:", Counter(o["cuisine"] for o in recent).most_common())
    print("  时段:", Counter(o["scene"] for o in orders).most_common())
    print("  平台:", Counter(o["platform"] for o in orders).most_common())
    print("  菜品去重:", len({o["dish"] for o in orders}))
    print(f"restaurants={len(restaurants)}  prices={len(prices)}")
    print("  候选价格区间:", min(r["price"] for r in restaurants), "-", max(r["price"] for r in restaurants))


if __name__ == "__main__":
    main()
