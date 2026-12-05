"""生成 Step 3 的 GUI 感知素材：
1. 仿真外卖 App 界面截图（6 屏）      → assets/screens/
2. 主动感知采集会话数据（步骤/坐标/耗时/抽取结果） → data/meituan_session.json
3. 伴随感知读屏事件流（零散、字段不全）            → data/ambient_events.json
4. 采集过程回放视频（webm，Playwright 录制）      → submission/media/active_session.webm
5. 同名 GIF（PIL 合成，任何浏览器都能播）          → submission/media/active_session.gif

运行: python3 scripts/build_perception_assets.py
说明: 界面为自绘仿真页，不含真实美团素材；会话数据为预先录制的模拟采集，非实时真机操作。
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
SCREENS = BASE / "assets" / "screens"
MEDIA = BASE / "submission" / "media"
DATA = BASE / "data"

FONT_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FFMPEG = Path.home() / "Library/Caches/ms-playwright/ffmpeg-1013/ffmpeg-mac"

W, H = 390, 844

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, "PingFang SC", sans-serif; }
body { width: 390px; height: 844px; overflow: hidden; background: #fff; color: #1B1B1B; }
.sbar { height: 44px; display: flex; align-items: center; justify-content: space-between;
        padding: 0 18px; font-size: 12px; font-weight: 600; color: #222; }
.loc { display: flex; align-items: center; gap: 6px; padding: 6px 14px 10px 14px; font-size: 13px; }
.loc b { font-size: 14px; }
.search { margin: 0 14px 10px 14px; height: 34px; border-radius: 17px; background: #F5F5F5;
          display: flex; align-items: center; padding: 0 12px; font-size: 12.5px; color: #999; }
.cats { display: flex; padding: 6px 10px 12px 10px; gap: 4px; }
.cat { flex: 1; text-align: center; font-size: 11px; color: #555; }
.cat .ico { width: 44px; height: 44px; margin: 0 auto 5px auto; border-radius: 12px;
            display: flex; align-items: center; justify-content: center; font-size: 20px; }
.chips { display: flex; gap: 8px; padding: 0 14px 10px 14px; font-size: 11.5px; }
.chip { padding: 5px 10px; border-radius: 999px; background: #F5F5F5; color: #444; }
.chip.on { background: #FFE9A8; color: #7A4B00; font-weight: 600; }
.card { display: flex; gap: 10px; padding: 12px 14px; border-bottom: 1px solid #F2F2F2; }
.thumb { width: 66px; height: 66px; border-radius: 10px; flex: 0 0 66px;
         display: flex; align-items: center; justify-content: center; font-size: 28px; }
.card .name { font-size: 14px; font-weight: 650; }
.card .meta { font-size: 11px; color: #888; margin-top: 3px; }
.card .price { font-size: 14px; font-weight: 700; color: #E4570F; margin-top: 5px; }
.card .price span { font-size: 10px; font-weight: 400; }
.tabbar { position: absolute; bottom: 0; left: 0; width: 390px; height: 58px;
          border-top: 1px solid #EEE; display: flex; background: #fff; }
.tab { flex: 1; text-align: center; font-size: 10.5px; color: #999; padding-top: 8px; }
.tab.on { color: #FFB300; font-weight: 700; }
.tab .ti { font-size: 17px; }
.splash { height: 844px; background: #FFD100; display: flex; flex-direction: column;
          align-items: center; justify-content: center; gap: 14px; }
.splash .logo { width: 88px; height: 88px; border-radius: 22px; background: #1B1B1B; color: #FFD100;
                display: flex; align-items: center; justify-content: center;
                font-size: 34px; font-weight: 800; letter-spacing: 2px; }
.splash .nm { font-size: 19px; font-weight: 800; color: #3A2A00; }
.splash .sub { font-size: 12px; color: #6B5200; }
.sheet { position: absolute; bottom: 0; width: 390px; background: #fff;
         border-radius: 18px 18px 0 0; padding: 18px 16px 26px 16px; box-shadow: 0 -6px 24px rgba(0,0,0,.12); }
.sheet h3 { font-size: 15px; margin-bottom: 10px; }
.sheet .addr { background: #F7F7F7; border-radius: 10px; padding: 12px; font-size: 12.5px; line-height: 1.6; }
.sheet .btn { margin-top: 14px; height: 42px; border-radius: 21px; background: #FFD100;
              display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px; }
.store { padding: 14px; border-bottom: 8px solid #F7F7F7; }
.store .top { display: flex; gap: 10px; }
.store .cover { width: 72px; height: 72px; border-radius: 12px; flex: 0 0 72px;
                display: flex; align-items: center; justify-content: center; font-size: 30px; }
.store h4 { font-size: 15px; }
.store .sub { font-size: 11px; color: #888; margin-top: 3px; }
.menu { padding: 0 14px 12px 14px; }
.menu .row { display: flex; justify-content: space-between; align-items: center;
             padding: 11px 0; border-bottom: 1px solid #F4F4F4; font-size: 13px; }
.menu .row .p { color: #E4570F; font-weight: 700; }
.done { height: 844px; background: #0F1B14; color: #E9F5EE; padding: 70px 26px 0 26px; }
.done h2 { font-size: 20px; margin-bottom: 8px; }
.done .kpi { display: flex; gap: 10px; margin: 18px 0; }
.done .kpi div { flex: 1; background: #17271D; border-radius: 12px; padding: 12px; }
.done .kpi b { display: block; font-size: 22px; color: #7BE39B; }
.done .kpi span { font-size: 10.5px; color: #93A99B; }
.done .line { font-size: 12px; color: #B7C7BC; line-height: 1.9; }
.wm { position: absolute; bottom: 62px; right: 12px; font-size: 9px; color: #C9C9C9; }
"""

CAT_BG = ["#FEF3C7", "#DCFCE7", "#DBEAFE", "#FCE7F3"]


def screen_splash() -> str:
    return f"""
    <div class="splash">
      <div class="logo">外卖</div>
      <div class="nm">美团外卖</div>
      <div class="sub">仿真界面 · 仅用于 Demo 演示</div>
    </div>
    <div class="sheet">
      <h3>选择配送地址</h3>
      <div class="addr"><b>北京市海淀区中关村大街 27 号</b><br>
        中关村大厦 · 12F 工位<br><span style="color:#999">距你 0m · 3km 内可配送商家 128 家</span></div>
      <div class="btn">确认并使用该地址</div>
    </div>"""


def screen_home() -> str:
    cats = [("快餐便当", "🍚"), ("麻辣烫", "🍲"), ("轻食", "🥗"), ("日料", "🍣"), ("面食", "🍜")]
    cat_html = "".join(
        f'<div class="cat"><div class="ico" style="background:{CAT_BG[i % 4]}">{ico}</div>{nm}</div>'
        for i, (nm, ico) in enumerate(cats)
    )
    return f"""
    <div class="sbar"><span>11:32</span><span>5G ▮▮▮ 86%</span></div>
    <div class="loc">📍 <b>中关村大街 27 号</b> ▾</div>
    <div class="search">搜索商家、菜品</div>
    <div class="cats">{cat_html}</div>
    <div class="chips"><span class="chip on">附近美食</span><span class="chip">好评优先</span>
      <span class="chip">3km 内</span><span class="chip">免配送费</span></div>
    <div class="card"><div class="thumb" style="background:#FEF3E7">🍚</div>
      <div><div class="name">陈记烧腊</div><div class="meta">4.8 分 · 1.2km · 24 分钟</div>
      <div class="price">¥28<span> 起</span></div></div></div>
    <div class="card"><div class="thumb" style="background:#EAF6EC">🥗</div>
      <div><div class="name">轻食研习社</div><div class="meta">4.8 分 · 0.9km · 25 分钟</div>
      <div class="price">¥29<span> 起</span></div></div></div>
    <div class="tabbar">
      <div class="tab on"><div class="ti">🏠</div>首页</div>
      <div class="tab"><div class="ti">🧭</div>附近</div>
      <div class="tab"><div class="ti">📋</div>订单</div>
      <div class="tab"><div class="ti">👤</div>我的</div>
    </div>
    <div class="wm">仿真界面</div>"""


def screen_list() -> str:
    rows = [
        ("陈记烧腊", "4.8 · 1.2km · 24min", "¥28", "🍚", "#FEF3E7"),
        ("煲仔正·广式烧腊", "4.9 · 1.5km · 26min", "¥28", "🍚", "#FEF7E7"),
        ("轻食研习社", "4.8 · 0.9km · 25min", "¥29", "🥗", "#EAF6EC"),
        ("渝味小馆", "4.9 · 1.8km · 29min", "¥31", "🌶️", "#FDEDEC"),
        ("Green Bowl", "4.7 · 1.3km · 28min", "¥34", "🥗", "#EAF6EC"),
    ]
    cards = "".join(
        f'<div class="card"><div class="thumb" style="background:{bg}">{ico}</div>'
        f'<div><div class="name">{nm}</div><div class="meta">{meta}</div>'
        f'<div class="price">{price}<span> 起</span></div></div></div>'
        for nm, meta, price, ico, bg in rows
    )
    return f"""
    <div class="sbar"><span>11:33</span><span>5G ▮▮▮ 86%</span></div>
    <div class="loc">📍 <b>中关村大街 27 号</b> ▾</div>
    <div class="chips"><span class="chip on">附近美食</span><span class="chip">好评优先</span>
      <span class="chip on">3km 内</span><span class="chip">免配送费</span></div>
    <div style="padding:0 14px 8px 14px;font-size:11.5px;color:#999">共 128 家 · 按距离排序</div>
    {cards}
    <div class="tabbar"><div class="tab"><div class="ti">🏠</div>首页</div>
      <div class="tab on"><div class="ti">🧭</div>附近</div>
      <div class="tab"><div class="ti">📋</div>订单</div><div class="tab"><div class="ti">👤</div>我的</div></div>
    <div class="wm">仿真界面</div>"""


def screen_filter() -> str:
    rows = [
        ("煲仔正·广式烧腊", "4.9 · 1.5km · 26min", "¥28", "🍚", "#FEF7E7"),
        ("陈记烧腊", "4.8 · 1.2km · 24min", "¥28", "🍚", "#FEF3E7"),
        ("粤膳坊", "4.9 · 0.9km · 22min", "¥29", "🍚", "#FEF7E7"),
        ("杨记黄焖鸡", "4.6 · 1.4km · 26min", "¥22", "🍚", "#F5F0E8"),
    ]
    cards = "".join(
        f'<div class="card"><div class="thumb" style="background:{bg}">{ico}</div>'
        f'<div><div class="name">{nm}</div><div class="meta">{meta}</div>'
        f'<div class="price">{price}<span> 起</span></div></div></div>'
        for nm, meta, price, ico, bg in rows
    )
    return f"""
    <div class="sbar"><span>11:34</span><span>5G ▮▮▮ 86%</span></div>
    <div class="loc">📍 <b>中关村大街 27 号</b> ▾</div>
    <div class="chips"><span class="chip on">快餐便当</span><span class="chip on">3km 内</span>
      <span class="chip">好评优先</span><span class="chip">营业中</span></div>
    <div style="padding:0 14px 8px 14px;font-size:11.5px;color:#999">筛选后 41 家 · 按评分排序</div>
    {cards}
    <div class="tabbar"><div class="tab"><div class="ti">🏠</div>首页</div>
      <div class="tab on"><div class="ti">🧭</div>附近</div>
      <div class="tab"><div class="ti">📋</div>订单</div><div class="tab"><div class="ti">👤</div>我的</div></div>
    <div class="wm">仿真界面</div>"""


def screen_store() -> str:
    items = [("广式鸡肉蔬菜饭", "¥27.8", "月售 312"), ("广式烧腊饭", "¥28.0", "月售 508"),
             ("港式煲仔饭", "¥34.0", "月售 96"), ("滑蛋牛肉饭", "¥29.0", "月售 187")]
    rows = "".join(
        f'<div class="row"><span>{nm}<span style="color:#999;font-size:11px"> · {sold}</span></span>'
        f'<span class="p">{p}</span></div>'
        for nm, p, sold in items
    )
    return f"""
    <div class="sbar"><span>11:35</span><span>5G ▮▮▮ 86%</span></div>
    <div class="store">
      <div class="top">
        <div class="cover" style="background:#FEF7E7">🍚</div>
        <div><h4>煲仔正·广式烧腊</h4>
          <div class="sub">4.9 分 · 月售 2180 · 1.5km · 26 分钟</div>
          <div class="sub">起送 ¥20 · 配送 ¥2 · 包装 ¥1</div></div>
      </div>
    </div>
    <div style="padding:12px 14px 4px 14px;font-size:12px;color:#999">热销 · 单品</div>
    <div class="menu">{rows}</div>
    <div class="tabbar"><div class="tab"><div class="ti">🏠</div>首页</div>
      <div class="tab on"><div class="ti">🧭</div>附近</div>
      <div class="tab"><div class="ti">📋</div>订单</div><div class="tab"><div class="ti">👤</div>我的</div></div>
    <div class="wm">仿真界面</div>"""


def screen_done(cards: int) -> str:
    return f"""
    <div class="done">
      <h2>采集会话结束</h2>
      <div class="line">Agent 已回退到列表页并停止操作，全过程由无障碍服务记录。</div>
      <div class="kpi">
        <div><b>6</b><span>屏截图</span></div>
        <div><b>{cards}</b><span>商家卡片</span></div>
        <div><b>13</b><span>菜品条目</span></div>
      </div>
      <div class="line">
        · 识别 6 家商家 · 13 个菜品<br>
        · 去重后 9 条进入候选池<br>
        · 缺失字段：辣度 / 食材 → 由本地知识库补全<br>
        · 全程 96 秒，未触发下单
      </div>
    </div>"""


SCREEN_DEFS = [
    ("mt_1", "启动 App · 确认定位", screen_splash),
    ("mt_2", "首页 · 进入附近美食", screen_home),
    ("mt_3", "列表页 · 逐屏滑动", screen_list),
    ("mt_4", "筛选 · 快餐便当 + 3km", screen_filter),
    ("mt_5", "商家详情 · 抽取菜名价格", screen_store),
    ("mt_6", "采集结束 · 回退列表", lambda: screen_done(6)),
]


def build_screens() -> list[dict]:
    from playwright.sync_api import sync_playwright

    SCREENS.mkdir(parents=True, exist_ok=True)
    out = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for name, title, fn in SCREEN_DEFS:
            html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{fn()}</body></html>"
            page.set_content(html)
            page.wait_for_timeout(220)
            path = SCREENS / f"{name}.png"
            page.screenshot(path=str(path))
            out.append({"id": name, "title": title, "file": f"assets/screens/{name}.png"})
            print("screen", path.name)
        browser.close()
    return out


def build_session(screens: list[dict]) -> dict:
    restaurants = json.loads((DATA / "restaurants.json").read_text(encoding="utf-8"))
    # 与仿真界面一致：筛选「快餐便当」后采集到的 6 个单品
    pick = ["广式鸡肉蔬菜饭", "广式烧腊饭", "港式煲仔饭", "滑蛋牛肉饭",
            "黄焖鸡米饭", "香辣牛肉盖饭"]
    by_dish = {r["dish"]: r for r in restaurants}
    captured = []
    for i, name in enumerate([n for n in pick if n in by_dish][:6]):
        r = by_dish[name]
        captured.append({
            "dish": r["dish"],
            "restaurant": r["restaurant"],
            "price": round(r["price"] + (0.5 if i % 2 else 0.0), 1),
            "rating": r["rating"],
            "distance_km": r["distance_km"],
            "delivery_min": r["delivery_min"],
            "cuisine": r["cuisine"],
            "screen": "mt_5" if i >= 2 else "mt_3",
            "ocr_conf": round(0.88 + (i % 3) * 0.04, 2),
        })

    steps = [
        {"n": 1, "t": "11:32:14", "action": "launch_app", "target": "美团", "coord": None, "ms": 820,
         "screen": "mt_1", "result": "冷启动完成，跳过开屏广告", "fields": 0},
        {"n": 2, "t": "11:32:17", "action": "tap", "target": "确认配送地址", "coord": [195, 782], "ms": 410,
         "screen": "mt_1", "result": "定位：中关村大街 27 号（3km 内 128 家）", "fields": 2},
        {"n": 3, "t": "11:32:19", "action": "tap", "target": "外卖 Tab", "coord": [74, 812], "ms": 380,
         "screen": "mt_2", "result": "进入首页，识别 5 个品类入口", "fields": 5},
        {"n": 4, "t": "11:32:22", "action": "tap", "target": "附近美食", "coord": [62, 236], "ms": 460,
         "screen": "mt_2", "result": "列表页加载，首屏 4 张商家卡片", "fields": 12},
        {"n": 5, "t": "11:32:26", "action": "swipe", "target": "列表上滑 2 屏", "coord": [195, 620], "ms": 1240,
         "screen": "mt_3", "result": "累计 6 张卡片，去重 1 条重复", "fields": 18},
        {"n": 6, "t": "11:32:31", "action": "tap", "target": "品类筛选：快餐便当", "coord": [58, 168], "ms": 520,
         "screen": "mt_4", "result": "筛选后 41 家，保留同款可比商家", "fields": 21},
        {"n": 7, "t": "11:32:36", "action": "tap", "target": "商家卡片：煲仔正", "coord": [195, 300], "ms": 640,
         "screen": "mt_5", "result": "进入店铺页，抽取 4 个单品与价格", "fields": 26},
        {"n": 8, "t": "11:32:44", "action": "back", "target": "返回列表", "coord": [24, 60], "ms": 300,
         "screen": "mt_6", "result": "回退到列表页，会话结束，全程未下单", "fields": 26},
    ]

    return {
        "session": {
            "id": "MT-2026-12-04-1132",
            "platform": "美团",
            "app_version": "12.28.0（仿真）",
            "device": "Pixel 7 · Android 14 · 模拟设备",
            "driver": "Open-AutoGLM + 无障碍服务（AccessibilityNodeInfo + 截图视觉）",
            "location": "北京市海淀区中关村大街 27 号",
            "started_at": "2026-12-04T11:32:14+08:00",
            "duration_s": 96,
            "mode": "active",
            "recorded": True,
            "note": "预先录制的采集会话：界面为自绘仿真页，操作序列与抽取结果固化为 JSON。"
                    "它证明的是「Agent 能按步骤操作手机并抽取结构化字段」这条链路，不是实时真机操作。",
        },
        "screens": screens,
        "steps": steps,
        "captured": captured,
        "stats": {
            "screens": len(screens),
            "cards_seen": 6,
            "dishes_seen": 13,
            "dedup_removed": 4,
            "in_pool": len(captured),
            "fields_per_dish": 6,
            "missing_fields": ["辣度", "食材", "营养"],
        },
    }


def build_ambient() -> dict:
    """伴随感知：常驻读屏在用户自己刷 App 时被动记录，零散、字段不全、有重复。"""
    events = [
        {"ts": "2026-12-03T12:41:02", "app": "美团", "page": "订单列表", "scene": "被动",
         "dish": "陈记烧腊 · 广式烧腊饭", "fields": ["dish", "price"], "price": 28.0, "complete": 0.33},
        {"ts": "2026-12-03T12:41:05", "app": "美团", "page": "订单列表", "scene": "被动",
         "dish": "陈记烧腊 · 广式烧腊饭", "fields": ["dish", "price", "rating"], "price": 28.0, "complete": 0.5},
        {"ts": "2026-12-03T18:22:41", "app": "美团", "page": "附近美食", "scene": "被动",
         "dish": "渝味小馆 · 辣子鸡盖饭", "fields": ["dish", "rating"], "price": None, "complete": 0.33},
        {"ts": "2026-12-03T18:22:46", "app": "美团", "page": "附近美食", "scene": "被动",
         "dish": "渝味小馆 · 辣子鸡盖饭", "fields": ["dish", "rating", "distance"], "price": None, "complete": 0.5},
        {"ts": "2026-12-04T08:11:20", "app": "美团", "page": "早餐频道", "scene": "被动",
         "dish": "粥全粥到 · 皮蛋瘦肉粥套餐", "fields": ["dish", "price"], "price": 17.0, "complete": 0.33},
        {"ts": "2026-12-04T08:11:33", "app": "美团", "page": "早餐频道", "scene": "被动",
         "dish": "早安早餐铺 · 手抓饼加豆浆", "fields": ["dish"], "price": None, "complete": 0.17},
        {"ts": "2026-12-04T12:05:10", "app": "美团", "page": "附近美食", "scene": "被动",
         "dish": "轻食研习社 · 鸡胸肉杂粮轻食", "fields": ["dish", "rating", "distance"], "price": None, "complete": 0.5},
        {"ts": "2026-12-04T12:05:18", "app": "饿了么", "page": "附近美食", "scene": "被动",
         "dish": "Green Bowl · 牛油果鸡胸沙拉", "fields": ["dish", "price"], "price": 33.0, "complete": 0.33},
        {"ts": "2026-12-04T12:06:02", "app": "饿了么", "page": "店铺详情", "scene": "被动",
         "dish": "Green Bowl · 藜麦虾仁碗", "fields": ["dish", "price", "rating"], "price": 35.0, "complete": 0.5},
        {"ts": "2026-12-04T21:40:12", "app": "美团", "page": "夜宵频道", "scene": "被动",
         "dish": "夜宵烧烤档 · 香辣烤串拼盘", "fields": ["dish", "price"], "price": 38.0, "complete": 0.33},
        {"ts": "2026-12-04T21:40:30", "app": "美团", "page": "夜宵频道", "scene": "被动",
         "dish": "渝味小吃 · 酸辣粉", "fields": ["dish"], "price": None, "complete": 0.17},
    ]
    uniq = []
    seen = set()
    for e in events:
        key = e["dish"]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(e)
    return {
        "mode": "ambient",
        "window": "近 3 天",
        "events": events,
        "unique": len(uniq),
        "note": "伴随感知走的是读屏通道：用户自己刷 App 时被动记录，不主动点击、不跳转页面。"
                "代价是字段残缺（平均完整度 35%）、同一餐品重复出现，需要主动感知补齐。",
        "stats": {"events": len(events), "unique": len(uniq),
                  "avg_complete": round(sum(e["complete"] for e in events) / len(events), 2)},
    }


def build_video(screens: list[dict], steps: list[dict]) -> None:
    """用 Playwright 录一段手机操作回放（webm，vp9）。"""
    from playwright.sync_api import sync_playwright

    frames = []
    for s in screens:
        step = next((x for x in steps if x["screen"] == s["id"]), steps[0])
        frames.append({
            "src": f"data:image/png;base64,__{s['id']}__",
            "caption": s["title"],
            "tap": step.get("coord"),
            "action": step.get("action"),
        })

    import base64
    for f in frames:
        sid = f["src"].split("__")[1]
        b64 = base64.b64encode((SCREENS / f"{sid}.png").read_bytes()).decode()
        f["src"] = f"data:image/png;base64,{b64}"

    payload = json.dumps(frames, ensure_ascii=False)
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{ margin:0; background:#0B1A12; display:flex; align-items:center; justify-content:center;
            height:100vh; font-family:-apple-system,"PingFang SC",sans-serif; }}
    .wrap {{ position:relative; width:390px; height:844px; }}
    img.scr {{ position:absolute; inset:0; width:390px; height:844px; opacity:0;
               transition:opacity .45s ease; border-radius:0; }}
    img.scr.on {{ opacity:1; }}
    .cap {{ position:absolute; top:0; left:0; width:390px; padding:14px 16px 12px 16px;
            background:linear-gradient(180deg,rgba(0,0,0,.72),rgba(0,0,0,0)); color:#fff;
            font-size:13px; font-weight:600; letter-spacing:.3px; }}
    .agent {{ position:absolute; left:0; top:0; width:46px; height:46px; border-radius:50%;
              border:2px solid rgba(56,189,248,.9); background:rgba(56,189,248,.18);
              transform:translate(-50%,-50%); transition:left .3s ease, top .3s ease; opacity:0; }}
    .agent.on {{ opacity:1; }}
    .agent::after {{ content:""; position:absolute; left:50%; top:50%; width:10px; height:10px;
                     margin:-5px 0 0 -5px; border-radius:50%; background:#38BDF8; }}
    .ripple {{ position:absolute; width:10px; height:10px; border-radius:50%;
               border:2px solid #38BDF8; transform:translate(-50%,-50%); opacity:0; }}
    </style></head><body>
    <div class="wrap" id="wrap">
      <div class="cap" id="cap">准备中</div>
      <div class="agent" id="agent"></div>
      <div id="stack"></div>
    </div>
    <script>
    const frames = {payload};
    const stack = document.getElementById('stack');
    const cap = document.getElementById('cap');
    const agent = document.getElementById('agent');
    const wrap = document.getElementById('wrap');
    frames.forEach((f, i) => {{
      const img = document.createElement('img');
      img.src = f.src; img.className = 'scr' + (i === 0 ? ' on' : '');
      stack.appendChild(img);
    }});
    const imgs = [...stack.querySelectorAll('img.scr')];
    let i = 0, t0 = performance.now();
    const STEP = 1450;
    function ripple(x, y) {{
      const r = document.createElement('div');
      r.className = 'ripple'; r.style.left = x + 'px'; r.style.top = y + 'px';
      wrap.appendChild(r);
      r.animate([{{transform:'translate(-50%,-50%) scale(1)', opacity:1}},
                 {{transform:'translate(-50%,-50%) scale(6)', opacity:0}}],
                {{duration: 700, easing:'ease-out'}}).onfinish = () => r.remove();
    }}
    function tick(now) {{
      const k = Math.floor((now - t0) / STEP);
      if (k !== i) {{
        if (i < imgs.length) imgs[i].classList.remove('on');
        i = k;
        if (i < imgs.length) {{
          imgs[i].classList.add('on');
          const f = frames[i];
          cap.textContent = 'STEP ' + (i + 1) + ' · ' + f.caption;
          if (f.tap) {{
            agent.classList.add('on');
            agent.style.left = f.tap[0] + 'px'; agent.style.top = f.tap[1] + 'px';
            setTimeout(() => ripple(f.tap[0], f.tap[1]), 260);
          }} else {{ agent.classList.remove('on'); }}
        }}
      }}
      if (i < imgs.length) requestAnimationFrame(tick);
    }}
    requestAnimationFrame(tick);
    </script></body></html>"""

    MEDIA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 430, "height": 900},
                                 record_video_dir=str(MEDIA / "_tmp_video"),
                                 record_video_size={"width": 430, "height": 900})
        page = ctx.new_page()
        page.set_content(html)
        page.wait_for_timeout(1450 * len(screens) + 700)
        ctx.close()
        browser.close()

    vids = sorted((MEDIA / "_tmp_video").glob("*.webm"))
    if vids:
        shutil.move(str(vids[-1]), str(MEDIA / "active_session.webm"))
        shutil.rmtree(MEDIA / "_tmp_video", ignore_errors=True)
        print("video ->", MEDIA / "active_session.webm",
              round((MEDIA / "active_session.webm").stat().st_size / 1024), "KB")


def build_gif(screens: list[dict], steps: list[dict]) -> None:
    """PIL 合成 GIF：任何浏览器都能播，适合直接放进答辩 PPT。"""
    font = ImageFont.truetype(FONT_PATH, 15)
    small = ImageFont.truetype(FONT_PATH, 12)
    frames = []
    TW = 340
    for i, s in enumerate(screens):
        im = Image.open(SCREENS / f"{s['id']}.png").convert("RGB")
        ratio = TW / im.width
        im = im.resize((TW, int(im.height * ratio)), Image.LANCZOS)
        cap_h = 34
        canvas = Image.new("RGB", (TW, im.height + cap_h), (11, 26, 18))
        canvas.paste(im, (0, cap_h))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, TW, cap_h], fill=(11, 26, 18))
        d.text((12, 9), f"{i + 1}. {s['title']}", font=font, fill=(233, 245, 238))
        canvas = canvas.resize((TW // 2 * 1, (im.height + cap_h) // 2 * 1), Image.LANCZOS) \
            if False else canvas
        frames.append(canvas)

    # 统一尺寸 + 量化
    w = min(f.width for f in frames)
    h = min(f.height for f in frames)
    frames = [f.crop((0, 0, w, h)) for f in frames]
    pal = frames[0].quantize(colors=128, method=Image.MEDIANCUT)
    quant = [f.quantize(palette=pal, dither=Image.FLOYDSTEINBERG) for f in frames]
    MEDIA.mkdir(parents=True, exist_ok=True)
    out = MEDIA / "active_session.gif"
    holds = []
    for s in screens:
        holds.append(1700 if s["id"] == "mt_5" else 1100)
    quant[0].save(out, save_all=True, append_images=quant[1:], duration=holds, loop=0, optimize=True)
    print("gif ->", out, round(out.stat().st_size / 1024), "KB")


def main() -> None:
    screens = build_screens()
    session = build_session(screens)
    (DATA / "meituan_session.json").write_text(
        json.dumps(session, ensure_ascii=False, indent=1), encoding="utf-8")
    ambient = build_ambient()
    (DATA / "ambient_events.json").write_text(
        json.dumps(ambient, ensure_ascii=False, indent=1), encoding="utf-8")
    print("session json ->", session["stats"])
    replay = [s for s in screens if s["id"] != "mt_1"]   # 首帧不放黄底开屏
    build_video(replay, session["steps"])
    build_gif(replay, session["steps"])


if __name__ == "__main__":
    main()
