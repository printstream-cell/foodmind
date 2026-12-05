"""Step 3 · GUI 环境感知：两种感知通路 + 独立的截图解析。

主动感知（active）
    Agent 主动操作手机：启动 App → 确认定位 → 进附近美食 → 品类筛选 → 逐屏滑动 →
    进店铺详情 → 抽取字段 → 回退。动作序列、坐标、耗时、每屏抽取值都固化为会话数据。
    本 Demo 使用的是**预先录制的采集会话**（仿真界面 + 模拟设备），不是实时真机操作。

伴随感知（ambient）
    常驻读屏通道：用户自己刷 App 时被动记录屏幕上的商家/菜品，不点击、不跳转。
    覆盖广、零打扰，但字段残缺、重复多，需要主动感知补齐。

vision
    用户上传一张真实截图 → 多模态模型实时解析（需凭据）。

三条通路产出的都是同一个标准化候选池结构，下游推荐引擎不关心数据从哪来。
"""
from __future__ import annotations

import base64
import difflib
import json
import os
import time
import urllib.request
from pathlib import Path

from memory import load_restaurants

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
PRESET_DISH_IDS = ["D01", "D02", "D03", "D05", "D06", "D25"]

SOURCE_CN = {
    "active_agent": "主动感知 · Agent 操作手机（预录会话）",
    "ambient": "伴随感知 · 读屏被动采集",
    "vision": "上传截图 · 多模态实时解析",
}


# ---------------------------------------------------------------- 标准化
def _std(item: dict, source: str, extra: dict | None = None) -> dict:
    out = {
        "dish_id": item["dish_id"],
        "dish": item["dish"],
        "restaurant": item["restaurant"],
        "cuisine": item["cuisine"],
        "category": item.get("category", "其他"),
        "price": item["price"],
        "rating": item["rating"],
        "distance_km": item["distance_km"],
        "delivery_min": item["delivery_min"],
        "spicy": item["spicy"],
        "ingredients": item["ingredients"],
        "tags": item["tags"],
        "source": source,
        "attributes_from": "local_knowledge_base",
        "matched": True,
    }
    if extra:
        out.update(extra)
    return out


def _catalog() -> dict[str, dict]:
    return {r["dish_id"]: r for r in load_restaurants()}


def _by_name(name: str, catalog: dict[str, dict]) -> dict | None:
    """把采集到的菜名对齐到本地知识库，补全辣度/食材等界面不可见属性。"""
    names = {r["dish"]: r for r in catalog.values()}
    if name in names:
        return names[name]
    best, score = None, 0.0
    for cand in names:
        s = difflib.SequenceMatcher(None, name, cand).ratio()
        if s > score:
            best, score = cand, s
    return names[best] if score >= 0.55 else None


# ---------------------------------------------------------------- 主动感知
def active_session() -> dict:
    raw = json.loads((DATA / "meituan_session.json").read_text(encoding="utf-8"))
    catalog = _catalog()
    dishes = []
    for i, c in enumerate(raw["captured"]):
        base = _by_name(c["dish"], catalog)
        item = dict(base) if base else {
            "dish_id": f"A{i + 1:02d}", "dish": c["dish"], "restaurant": c["restaurant"],
            "cuisine": c.get("cuisine", "其他"), "price": c["price"], "rating": c["rating"],
            "distance_km": c["distance_km"], "delivery_min": c["delivery_min"],
            "spicy": 1, "ingredients": [], "tags": [],
        }
        item = dict(item)
        item["price"] = c["price"]
        item["rating"] = c["rating"]
        item["distance_km"] = c["distance_km"]
        item["delivery_min"] = c["delivery_min"]
        item["restaurant"] = c["restaurant"]
        dishes.append(_std(item, "active_agent", {
            "screen": c.get("screen"), "ocr_conf": c.get("ocr_conf", 0.9),
            "visible_fields": ["dish", "restaurant", "price", "rating", "distance", "eta"],
        }))

    log = [{
        "step": s["n"], "name": s["action_cn"] if "action_cn" in s else _action_cn(s["action"]),
        "detail": f'{s["target"]}  ·  {s["result"]}',
        "status": "done", "label": "录制回放",
        "elapsed_ms": s["ms"], "note": f'{s["t"]} · 坐标 {s["coord"] or "—"}',
        "screen": s["screen"], "coord": s["coord"], "fields": s["fields"],
    } for s in raw["steps"]]

    return {
        "ok": True,
        "source": "active_agent",
        "label": SOURCE_CN["active_agent"],
        "session": raw["session"],
        "steps": raw["steps"],
        "screens": raw["screens"],
        "stats": raw["stats"],
        "dishes": dishes,
        "log": log,
        "media": {
            "gif": str(BASE / "submission" / "media" / "active_session.gif"),
            "video": str(BASE / "submission" / "media" / "active_session.webm"),
        },
        "note": raw["session"]["note"],
    }


def _action_cn(a: str) -> str:
    return {"launch_app": "启动 App", "tap": "点击", "swipe": "滑动", "back": "返回"}.get(a, a)


# ---------------------------------------------------------------- 伴随感知
def ambient() -> dict:
    raw = json.loads((DATA / "ambient_events.json").read_text(encoding="utf-8"))
    catalog = _catalog()
    seen, dishes = set(), []
    for e in raw["events"]:
        name = e["dish"].split(" · ")[-1]
        if name in seen:
            continue
        seen.add(name)
        base = _by_name(name, catalog)
        if not base:
            continue
        item = dict(base)
        if e.get("price"):
            item["price"] = e["price"]
        dishes.append(_std(item, "ambient", {
            "complete": e["complete"],
            "visible_fields": e["fields"],
            "captured_at": e["ts"],
            "app": e["app"],
        }))

    log = [{
        "step": i + 1, "name": e["app"], "detail": f'{e["page"]} · {e["dish"]}',
        "status": "done", "label": "读屏",
        "elapsed_ms": 0,
        "note": f'{e["ts"][11:16]} · 字段 {"/".join(e["fields"])} · 完整度 {e["complete"] * 100:.0f}%',
    } for i, e in enumerate(raw["events"])]

    return {
        "ok": True,
        "source": "ambient",
        "label": SOURCE_CN["ambient"],
        "dishes": dishes,
        "log": log,
        "stats": raw["stats"],
        "window": raw["window"],
        "note": raw["note"],
    }


# ---------------------------------------------------------------- 上传截图解析
def vision_available() -> bool:
    return bool(os.environ.get("FOODMIND_VISION_KEY") or os.environ.get("FOODMIND_LLM_KEY")
                or os.environ.get("OPENAI_API_KEY"))


def observe_vision(image_bytes: bytes, mime: str = "image/png") -> dict:
    if not image_bytes:
        return {"ok": False, "source": "vision", "error": "未提供截图", "dishes": [], "log": []}
    parsed = _vision_parse(image_bytes, mime)
    if not parsed.get("ok"):
        return {"ok": False, "source": "vision", "error": parsed.get("error", "解析失败"),
                "dishes": [], "log": [],
                "hint": "未配置视觉模型凭据时，请使用「主动感知」或「伴随感知」通路"}
    dishes = _merge_catalog(parsed["items"], _catalog())
    return {
        "ok": True, "source": "vision", "label": SOURCE_CN["vision"],
        "model": parsed["model"], "raw_text": parsed.get("raw_text", ""),
        "dishes": dishes, "log": [],
        "note": "商家/菜品/价格/评分/距离由模型从截图中真实识别；辣度、食材等不可见属性由本地餐品知识库补全。",
    }


def observe(mode: str = "active", image_bytes: bytes | None = None,
            mime: str = "image/png") -> dict:
    """统一入口。mode: active / ambient / vision（兼容旧值 mock / preset）。"""
    t0 = time.time()
    if mode in ("active", "mock", "preset"):
        obs = active_session()
    elif mode == "ambient":
        obs = ambient()
    elif mode == "vision":
        obs = observe_vision(image_bytes or b"", mime)
    else:
        obs = active_session()
    obs["elapsed_ms"] = int((time.time() - t0) * 1000)
    return obs


# ---------------------------------------------------------------- 视觉模型
def _vision_parse(image_bytes: bytes, mime: str) -> dict:
    key = (os.environ.get("FOODMIND_VISION_KEY") or os.environ.get("FOODMIND_LLM_KEY")
           or os.environ.get("OPENAI_API_KEY"))
    if not key:
        return {"ok": False, "error": "未检测到视觉模型凭据（FOODMIND_VISION_KEY / OPENAI_API_KEY）"}
    base = os.environ.get("FOODMIND_VISION_BASE", os.environ.get("FOODMIND_LLM_BASE", "https://api.openai.com/v1")).rstrip("/")
    model = os.environ.get("FOODMIND_VISION_MODEL", "gpt-4o-mini")
    b64 = base64.b64encode(image_bytes).decode()
    prompt = (
        "这是一张外卖 App 截图。请识别其中可见的餐品卡片，输出 JSON 数组，每项字段："
        '{"dish":菜品名,"restaurant":商家名,"price":数字,"rating":数字或null,'
        '"distance_km":数字或null,"raw_text":卡片原文}。'
        "只输出 JSON，不要解释；无法确定的字段填 null。"
    )
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        ]}],
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        f"{base}/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode())
        content = data["choices"][0]["message"]["content"].strip()
        content = content.replace("```json", "").replace("```", "").strip()
        items = json.loads(content)
        if isinstance(items, dict):
            items = items.get("items", [])
        return {"ok": True, "items": items, "model": model,
                "raw_text": json.dumps(items, ensure_ascii=False)}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"视觉解析失败：{exc}"}


def _merge_catalog(items: list[dict], catalog: dict) -> list[dict]:
    out = []
    names = {r["dish"]: r for r in catalog.values()}
    for it in items:
        name = str(it.get("dish") or "").strip()
        if not name:
            continue
        best, score = None, 0.0
        for cand in names:
            s = difflib.SequenceMatcher(None, name, cand).ratio()
            if s > score:
                best, score = cand, s
        if best and score >= 0.5:
            base = dict(names[best])
            base["price"] = it.get("price") if it.get("price") is not None else base["price"]
            base["rating"] = it.get("rating") if it.get("rating") is not None else base["rating"]
            base["distance_km"] = it.get("distance_km") if it.get("distance_km") is not None else base["distance_km"]
            base["restaurant"] = it.get("restaurant") or base["restaurant"]
            base["dish"] = name
            out.append(_std(base, "vision", {
                "matched": True, "match_confidence": round(score, 2),
                "raw_text": it.get("raw_text", ""),
            }))
        else:
            out.append({
                "dish_id": f"V{len(out) + 1:02d}", "dish": name,
                "restaurant": it.get("restaurant") or "未知商家",
                "cuisine": "其他", "category": "其他", "price": it.get("price") or 0,
                "rating": it.get("rating") or 0, "distance_km": it.get("distance_km") or 0,
                "delivery_min": 30, "spicy": 1, "ingredients": [], "tags": [],
                "source": "vision", "matched": False, "match_confidence": round(score, 2),
                "attributes_from": "none", "raw_text": it.get("raw_text", ""),
            })
    return out
