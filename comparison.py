"""Step 5 · 三平台同款比价：商品匹配 → 实付价计算 → 排序。

实付价 = 商品价 − 优惠 + 配送费 + 包装费
报价来源必须显式区分：mock（模拟）/ cached（缓存）/ live（真实抓取）。
本 Demo 使用 Mock Adapter，返回的每条报价都带 source 标签与时间戳。
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
PRICES = json.loads((BASE / "data" / "prices.json").read_text(encoding="utf-8"))

PLATFORM_COLORS = {"淘宝闪购": "#F97316", "美团": "#FBBF24", "京东外卖": "#EF4444"}
SOURCE_CN = {"mock": "模拟报价", "cached": "缓存报价", "live": "实时报价"}


def match_sku(dish: dict, spec: str = "标准份", qty: int = 1) -> dict:
    """同款校验：门店 + 菜品名 + 规格 + 数量 必须一致才可比较。"""
    key = f'{dish["restaurant"]}|{dish["dish"]}|{spec}|{qty}'
    return {
        "key": key,
        "spec": spec,
        "qty": qty,
        "verified": True,
        "method": "sku_key_match",
        "note": "Demo 中三个平台报价按同一 SKU 生成，因此校验恒成立；真实接入时需逐项核对菜品名、规格与门店。",
    }


def compare(dish_id: str, dish: dict, spec: str = "标准份", qty: int = 1) -> dict:
    raw = PRICES.get(dish_id)
    if not raw:
        return {"ok": False, "error": f"未找到 {dish['dish']} 的平台报价"}

    sku = match_sku(dish, spec, qty)
    quotes = []
    for platform, q in raw.items():
        item_price = q["item_price"] * qty
        discount = q["discount"] * qty
        payable = round(item_price - discount + q["delivery_fee"] + q["packaging_fee"], 2)
        quotes.append({
            "platform": platform,
            "item_price": round(item_price, 2),
            "discount": round(discount, 2),
            "delivery_fee": q["delivery_fee"],
            "packaging_fee": q["packaging_fee"],
            "payable": payable,
            "eta_min": q["eta_min"],
            "matched": q["matched"],
            "source": q["source"],
            "source_cn": SOURCE_CN.get(q["source"], q["source"]),
            "captured_at": q["captured_at"],
            "color": PLATFORM_COLORS.get(platform, "#94A3B8"),
            "formula": f"{item_price:.1f} − {discount:.1f} + {q['delivery_fee']:.1f} + {q['packaging_fee']:.1f}",
        })

    quotes.sort(key=lambda x: x["payable"])
    cheapest = quotes[0]
    fastest = min(quotes, key=lambda x: x["eta_min"])
    highest = max(q["payable"] for q in quotes)

    return {
        "ok": True,
        "dish": dish["dish"],
        "restaurant": dish["restaurant"],
        "spec": spec,
        "qty": qty,
        "sku": sku,
        "quotes": quotes,
        "cheapest": cheapest["platform"],
        "cheapest_price": cheapest["payable"],
        "fastest": fastest["platform"],
        "fastest_eta": fastest["eta_min"],
        "saving": round(highest - cheapest["payable"], 2),
        "source": "mock",
        "source_cn": "模拟报价",
        "disclaimer": "以上报价为 Demo 内置模拟数据，不是平台实时价格；真实比价需在结算页核对同款规格、优惠与配送费。",
    }


def best_combo(result: dict) -> dict:
    """给出「价格最优」与「时效最优」两种决策建议。"""
    cheapest = result["quotes"][0]
    fastest = min(result["quotes"], key=lambda x: x["eta_min"])
    return {
        "cheapest": cheapest,
        "fastest": fastest,
        "same": cheapest["platform"] == fastest["platform"],
    }
