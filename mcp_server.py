"""FoodMind MCP Server（stdio, JSON-RPC 2.0，零第三方依赖）。

把 Python 主链路的六个核心能力封装为 MCP 工具，供 OpenClaw / Claude Code 等 Agent 调用：
  get_user_profile · observe_nearby_food · recommend_food
  estimate_nutrition · compare_food_prices · record_feedback · get_dietary_summary

启动：python3 mcp_server.py
配置（mcp.json 或 OpenClaw skill 配置）：
  {"mcpServers": {"foodmind": {"command": "python3", "args": ["/abs/path/foodmind/mcp_server.py"]}}}
自检：python3 mcp_server.py --selftest
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import comparison  # noqa: E402
import intent as intent_mod  # noqa: E402
import memory  # noqa: E402
import nutrition  # noqa: E402
import perception  # noqa: E402
import recommendation  # noqa: E402

SERVER_INFO = {"name": "foodmind", "version": "0.1.0"}
PROTOCOL_VERSION = "2024-11-05"

_conn = None


def conn():
    global _conn
    if _conn is None:
        _conn = memory.connect()
        memory.init_db(_conn)
    return _conn


# ---------------------------------------------------------------- 工具实现
def tool_get_user_profile(args: dict) -> dict:
    query = args.get("query") or intent_mod.DEFAULT_QUERY
    it = intent_mod.parse_intent(query)
    orders = memory.load_orders()
    cands = memory.load_restaurants()
    profile = memory.build_profile(orders, cands, conn(), it)
    prefs = memory.all_prefs(conn())
    return {
        "intent": {k: v for k, v in it.items() if k != "raw_text"},
        "profile": {
            "order_count": profile["order_count"],
            "avg_price": profile["avg_price"],
            "avg_distance": profile["avg_distance"],
            "top_cuisine": profile["top_cuisine"],
            "long_term": profile["long_term"],
            "short_term": profile["short_term"],
            "u_scores": profile["u_scores"],
        },
        "preference_p": {c: round(v["p"], 4) for c, v in prefs.items()},
        "prediction": memory.predict_text(profile, it),
        "data_source": "mock_orders",
    }


def _b64(text: str) -> bytes:
    """兼容带 data:image/...;base64, 前缀的入参。"""
    if "," in text and text.strip().startswith("data:"):
        text = text.split(",", 1)[1]
    return base64.b64decode(text)


def tool_observe_nearby_food(args: dict) -> dict:
    source = args.get("source", "active")
    image_b64 = args.get("image_base64")
    obs = perception.observe(source,
                            image_bytes=_b64(image_b64) if image_b64 else None)
    return {
        "ok": obs["ok"],
        "source": obs["source"],
        "label": obs.get("label"),
        "dishes": obs["dishes"],
        "stats": obs.get("stats", {}),
        "note": obs.get("note"),
        "error": obs.get("error"),
    }


def tool_recommend_food(args: dict) -> dict:
    query = args.get("query") or intent_mod.DEFAULT_QUERY
    it = intent_mod.parse_intent(query)
    lo_b, hi_b = it["budget_min"], it["budget_max"]
    if args.get("budget_min") is not None and args.get("budget_max") is not None:
        lo_b, hi_b = float(args["budget_min"]), float(args["budget_max"])
    elif args.get("budget") is not None:
        lo_b, hi_b = round(float(args["budget"]) * 0.72, 1), float(args["budget"])
    if args.get("health_goal"):
        it["health_goal"] = args["health_goal"]
    orders = memory.load_orders()
    cands = memory.load_restaurants()
    profile = memory.build_profile(orders, cands, conn(), it)
    rec = recommendation.recommend(cands, profile, it, memory.all_prefs(conn()),
                                   mode=args.get("mode", "balanced"),
                                   budget_range=(lo_b, hi_b), top_k=int(args.get("top_k", 5)))
    return {
        "mode": rec["mode_label"],
        "budget_min": rec["budget_min"],
        "budget_max": rec["budget_max"],
        "in_band": rec["in_band"],
        "items": [{
            "dish_id": d["dish_id"],
            "dish": d["dish"],
            "restaurant": d["restaurant"],
            "cuisine": d["cuisine"],
            "price": d["price"],
            "rating": d["rating"],
            "distance_km": d["distance_km"],
            "eta_min": d["eta_min"],
            "kcal_range": f'{d["nutrition"]["kcal_low"]}-{d["nutrition"]["kcal_high"]}',
            "score": d["final_score"],
            "reasons": d["reasons"],
        } for d in rec["items"]],
        "filtered_out": rec["filtered_out"],
        "engine_note": "排序由本地多因子加权算法实时计算，非静态列表",
    }


def tool_estimate_nutrition(args: dict) -> dict:
    dish = args.get("dish", "")
    cands = memory.load_restaurants()
    hit = next((d for d in cands if d["dish"] == dish or d["dish_id"] == dish), None)
    if not hit:
        return {"ok": False, "error": f"未找到餐品：{dish}", "available": [d["dish"] for d in cands]}
    n = nutrition.nutrition_from_ingredients(hit["ingredients"])
    return {
        "ok": True, "dish": hit["dish"], "nutrition": n,
        "balance_score": round(nutrition.balance_score(n, args.get("goal", "均衡")), 3),
        "method": "ingredient_template",
        "disclaimer": "食材模板估算，不构成医学或个体营养诊断",
    }


def tool_compare_food_prices(args: dict) -> dict:
    dish_id = args.get("dish_id") or ""
    cands = memory.load_restaurants()
    hit = next((d for d in cands if d["dish_id"] == dish_id or d["dish"] == dish_id), None)
    if not hit:
        return {"ok": False, "error": f"未找到餐品：{dish_id}"}
    res = comparison.compare(hit["dish_id"], hit,
                             spec=args.get("spec", "标准份"), qty=int(args.get("qty", 1)))
    return res


def tool_record_feedback(args: dict) -> dict:
    cuisine = args.get("cuisine") or ""
    action = args.get("action") or "like"
    if cuisine not in memory.CUISINES:
        return {"ok": False, "error": f"未知菜系：{cuisine}", "available": memory.CUISINES}
    if action not in ("like", "dislike"):
        return {"ok": False, "error": "action 只能是 like / dislike"}
    fb = memory.record_feedback(conn(), cuisine, args.get("dish", ""), action)
    return {
        "ok": True,
        "cuisine": cuisine,
        "before_p": round(fb["before"]["p"], 4),
        "after_p": round(fb["after"]["p"], 4),
        "alpha": fb["after"]["alpha"],
        "beta": fb["after"]["beta"],
        "persisted": "sqlite:foodmind.db",
    }


def tool_get_dietary_summary(args: dict) -> dict:
    meals = memory.today_meals(conn())
    summary = nutrition.health_summary(meals)
    coverage = memory.category_coverage(conn(), int(args.get("days", 7)))
    return {
        "today_meals": len(meals),
        "total": summary["total"],
        "target": summary["target"],
        "gaps": summary["gaps"],
        "category_coverage_days": coverage,
        "note": nutrition.recommendation_note(summary, coverage),
        "disclaimer": "仅分析已记录饮食，不构成医学建议",
    }


TOOLS = {
    "get_user_profile": {
        "fn": tool_get_user_profile,
        "description": "解析用户自然语言需求并返回本地长短期饮食画像（含 U_c 与贝叶斯偏好）。",
        "schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "用户自然语言需求"}},
        },
    },
    "observe_nearby_food": {
        "fn": tool_observe_nearby_food,
        "description": ("感知附近外卖餐品，返回标准化候选池。"
                        "source=active 为 Agent 主动操作手机（预录采集会话，字段最全）；"
                        "source=ambient 为伴随读屏（覆盖广但字段残缺）；"
                        "source=vision 为上传截图实时解析（需视觉模型凭据）。"),
        "schema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "enum": ["active", "ambient", "vision"],
                           "default": "active"},
                "image_base64": {"type": "string", "description": "可选，配合 vision 模式"},
            },
        },
    },
    "recommend_food": {
        "fn": tool_recommend_food,
        "description": "按口味/营养/省钱/综合四种模式生成个性化推荐，返回排序、分数与推荐理由。预算以区间表达。",
        "schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "budget_min": {"type": "number", "description": "预算区间下限（元）"},
                "budget_max": {"type": "number", "description": "预算区间上限（元）"},
                "budget": {"type": "number", "description": "兼容字段：单个上限，会按 72% 推出下限"},
                "mode": {"type": "string", "enum": ["taste", "balanced", "nutrition", "cheap"]},
                "health_goal": {"type": "string", "enum": ["均衡", "减脂", "增肌"]},
                "top_k": {"type": "integer", "default": 5},
            },
        },
    },
    "estimate_nutrition": {
        "fn": tool_estimate_nutrition,
        "description": "按食材克重估算餐品热量区间与蛋白质/碳水/脂肪/纤维。",
        "schema": {
            "type": "object",
            "properties": {
                "dish": {"type": "string", "description": "餐品名或 dish_id"},
                "goal": {"type": "string", "enum": ["均衡", "减脂", "增肌"], "default": "均衡"},
            },
            "required": ["dish"],
        },
    },
    "compare_food_prices": {
        "fn": tool_compare_food_prices,
        "description": "美团/淘宝闪购/京东外卖同款比价，返回实付价、优惠明细、配送时效与最低价方案。",
        "schema": {
            "type": "object",
            "properties": {
                "dish_id": {"type": "string"},
                "spec": {"type": "string", "default": "标准份"},
                "qty": {"type": "integer", "default": 1},
            },
            "required": ["dish_id"],
        },
    },
    "record_feedback": {
        "fn": tool_record_feedback,
        "description": "记录喜欢/不喜欢，按贝叶斯规则更新本地画像并写入 SQLite。",
        "schema": {
            "type": "object",
            "properties": {
                "cuisine": {"type": "string"},
                "dish": {"type": "string"},
                "action": {"type": "string", "enum": ["like", "dislike"]},
            },
            "required": ["cuisine", "action"],
        },
    },
    "get_dietary_summary": {
        "fn": tool_get_dietary_summary,
        "description": "返回今日营养摄入、与目标的缺口、近 7 天食物类别覆盖及下一餐建议。",
        "schema": {
            "type": "object",
            "properties": {"days": {"type": "integer", "default": 7}},
        },
    },
}


# ---------------------------------------------------------------- 协议
def _ok(mid, result):
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def _err(mid, code, message):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


def handle(msg: dict) -> dict | None:
    method = msg.get("method")
    mid = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        return _ok(mid, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO,
        })
    if method in ("notifications/initialized", "notifications/cancelled"):
        return None
    if method == "ping":
        return _ok(mid, {})
    if method == "tools/list":
        return _ok(mid, {"tools": [
            {"name": name, "description": t["description"], "inputSchema": t["schema"]}
            for name, t in TOOLS.items()
        ]})
    if method == "tools/call":
        name = params.get("name")
        tool = TOOLS.get(name)
        if not tool:
            return _err(mid, -32602, f"unknown tool: {name}")
        try:
            result = tool["fn"](params.get("arguments") or {})
            return _ok(mid, {
                "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                "isError": not result.get("ok", True),
            })
        except Exception as exc:  # noqa: BLE001
            return _ok(mid, {
                "content": [{"type": "text", "text": f"工具执行失败：{exc}"}],
                "isError": True,
            })
    if mid is None:
        return None
    return _err(mid, -32601, f"method not found: {method}")


def serve() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def selftest() -> int:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "get_user_profile", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
         "params": {"name": "recommend_food",
                    "arguments": {"budget_min": 30, "budget_max": 40, "top_k": 3}}},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call",
         "params": {"name": "observe_nearby_food",
                    "arguments": {"source": "ambient"}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
         "params": {"name": "compare_food_prices", "arguments": {"dish_id": "D06"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
         "params": {"name": "record_feedback", "arguments": {"cuisine": "粤菜", "action": "like"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
         "params": {"name": "get_dietary_summary", "arguments": {}}},
    ]
    memory.reset_demo(conn())
    passed = 0
    for r in requests:
        out = handle(r)
        text = json.dumps(out, ensure_ascii=False)
        ok = out is not None and "error" not in out
        passed += 1 if ok else 0
        print(("✅" if ok else "❌"), r["method"], r["params"].get("name", ""), "→", text[:220])
    memory.reset_demo(conn())
    print(f"\n{passed}/{len(requests)} 项通过")
    return 0 if passed == len(requests) else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    serve()
