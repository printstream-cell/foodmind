"""端到端自检：不依赖 Streamlit，直接跑通六个模块的主链路。

运行: python3 selftest.py

覆盖点：
  Step1 意图解析 + 预算区间四种解析模式 + 语音输入的预置通路
  Step2 画像（长期/短期/疲劳/U_c、健康分、标签、时段热力）
  Step3 主动感知 vs 伴随感知（字段完整度、去重、媒体资源）
  Step4 预算区间过滤 + 三档策略排序
  Step5 三平台实付价
  Step6 营养估算 + 贝叶斯反馈闭环
"""
from __future__ import annotations

import json
from pathlib import Path

import comparison
import intent as intent_mod
import memory
import nutrition
import perception
import recommendation
import voice

BASE = Path(__file__).resolve().parent
PASS, FAIL = "✅", "❌"
results = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, cond, detail))
    print(f"{PASS if cond else FAIL} {name}" + (f"  → {detail}" if detail else ""))


def main() -> int:
    conn = memory.connect()
    memory.init_db(conn)
    memory.reset_demo(conn)

    # ------------------------------------------------------------ 1 意图解析
    it = intent_mod.parse_intent(intent_mod.DEFAULT_QUERY)
    check("Step1 意图解析（场景/预算/少辣/均衡）",
          (it["budget_min"], it["budget_max"]) == (30, 40) and it["budget_mode"] == "range"
          and it["spicy_pref"] == "reduce" and it["health_goal"] == "均衡" and it["scene"] == "午餐",
          json.dumps({k: it[k] for k in ("scene", "budget_min", "budget_max", "budget_mode",
                                         "spicy_pref", "health_goal")}, ensure_ascii=False))

    cases = {
        "30-40": ((30, 40), "range"),
        "35左右": ((30, 40), "around"),
        "不超过25": ((18, 25), "cap"),
        "至少40": ((40, 60), "floor"),
        "随便吃点": ((25, 35), "default"),
    }
    bad = []
    for text, (band, mode) in cases.items():
        lo, hi, m = intent_mod._parse_budget(text)
        if (lo, hi) != band or m != mode:
            bad.append(f"{text}→{(lo, hi, m)}")
    check("Step1 预算四种模式解析（区间/左右/上限/下限/兜底）", not bad,
          "；".join(f"{t}→{intent_mod._budget_label(*intent_mod._parse_budget(t)[:2])}"
                    for t in cases) if not bad else ", ".join(bad))

    cn_cases = {
        "预算三十到四十": (30, 40),
        "三十五左右": (30, 40),
        "不超过二十五": (18, 25),
        "至少四十": (40, 60),
        "三十元以内": (22, 30),
    }
    cn_bad = [f"{t}→{intent_mod._parse_budget(t)[:2]}" for t, want in cn_cases.items()
              if intent_mod._parse_budget(t)[:2] != want]
    check("Step1 语音里的中文数字同样能解析预算", not cn_bad,
          "；".join(f"{t}→{intent_mod._budget_label(*intent_mod._parse_budget(t)[:2])}"
                    for t in cn_cases) if not cn_bad else ", ".join(cn_bad))

    vp = voice.preset()
    check("Step1 语音预置通路可用",
          vp["ok"] and len(vp["text"]) > 20 and Path(vp["audio"]).exists()
          and Path(vp["audio"]).stat().st_size > 100_000,
          f"{Path(vp['audio']).name} {Path(vp['audio']).stat().st_size // 1024}KB, "
          f"转写「{vp['text'][:16]}…」")

    # ------------------------------------------------------------ 2 画像
    orders = memory.load_orders()
    cands = memory.load_restaurants()
    neutral_it = dict(it, spicy_pref="neutral", target_spicy=None)
    profile_neutral = memory.build_profile(orders, cands, conn, neutral_it)
    check("Step2 无少辣诉求时川湘菜居首",
          max(profile_neutral["u_scores"], key=profile_neutral["u_scores"].get) == "川湘菜",
          f"U={ {k: round(v, 3) for k, v in profile_neutral['u_scores'].items()} }")

    profile = memory.build_profile(orders, cands, conn, it)
    check("Step2 历史订单规模与跨度",
          profile["order_count"] == len(orders) >= 60 and profile["days_span"] >= 50
          and profile["distinct_dishes"] >= 25,
          f"{profile['order_count']} 单 / {profile['days_span']} 天 / "
          f"{profile['distinct_dishes']} 种菜 / 客单 ¥{profile['avg_price']}")
    check("Step2 长短期偏好可区分（短期辣度疲劳显现）",
          profile["short_term"]["川湘菜"] > profile["long_term"]["川湘菜"] > 0.2
          and profile["fatigue"]["川湘菜"] >= 0.7,
          f"L={profile['long_term']['川湘菜']:.3f} S={profile['short_term']['川湘菜']:.3f} "
          f"fatigue={profile['fatigue']['川湘菜']:.2f}")
    check("Step2 U_c 使粤菜反超川湘菜",
          profile["u_scores"]["粤菜"] > profile["u_scores"]["川湘菜"],
          f"U粤={profile['u_scores']['粤菜']:.3f} U川湘={profile['u_scores']['川湘菜']:.3f}")

    labels = [l["label"] if isinstance(l, dict) else l for l in profile["labels"]]
    check("Step2 画像标签由数据生成（≥4 条）",
          len(labels) >= 4 and all(isinstance(x, str) and x for x in labels),
          "、".join(labels))
    h = profile["health"]
    check("Step2 结构健康分与蔬菜缺口可解释",
          0 < h["score"] < 100 and h["veg_ratio"] < 0.25 and h["avg_fiber"] > 0,
          f"健康分 {h['score']} / 蔬菜占比 {h['veg_ratio']*100:.0f}% / "
          f"膳食纤维 {h['avg_fiber']}g / 重油 {h['oily_share']*100:.0f}%")
    heat = profile["time_heat"]
    bands = profile["price_bands"]
    check("Step2 时段×星期热力与价格带齐备",
          bool(heat) and sum(b["count"] for b in bands) == len(orders)
          and len(profile["weekly"]) >= 4,
          f"{len(heat)} 个时段网格, 价格带 "
          + "/".join(f"{b['band']}:{b['count']}" for b in bands)
          + f", {len(profile['weekly'])} 周趋势")

    # ------------------------------------------------------------ 3 GUI 感知
    act = perception.observe("active")
    check("Step3 主动感知：Agent 操作手机抽 6 道菜",
          act["ok"] and len(act["dishes"]) == 6
          and all(d["source"] == "active_agent" for d in act["dishes"])
          and len(act["steps"]) >= 6,
          f"{len(act['dishes'])} 道 / {act['stats']['screens']} 屏 / "
          f"{len(act['steps'])} 步动作 / 去重 {act['stats']['dedup_removed']}")

    amb = perception.observe("ambient")
    check("Step3 伴随感知：读屏事件去重后并入候选池",
          amb["ok"] and len(amb["dishes"]) >= 6
          and all(d["source"] == "ambient" for d in amb["dishes"])
          and amb["stats"]["events"] > amb["stats"]["unique"],
          f"{amb['stats']['events']} 次读屏 → {amb['stats']['unique']} 条唯一 → "
          f"入池 {len(amb['dishes'])} 条")
    check("Step3 主动感知字段完整度高于伴随感知",
          act["stats"]["fields_per_dish"] >= 6 and amb["stats"]["avg_complete"] < 0.5,
          f"主动 {act['stats']['fields_per_dish']} 字段/条 vs "
          f"伴随完整度 {amb['stats']['avg_complete']*100:.0f}%")

    media = act["media"]
    check("Step3 采集会话媒体资源就位（GIF + 视频）",
          Path(media["gif"]).exists() and Path(media["video"]).exists()
          and Path(media["gif"]).stat().st_size > 30_000,
          f"{Path(media['gif']).name} {Path(media['gif']).stat().st_size // 1024}KB / "
          f"{Path(media['video']).name} {Path(media['video']).stat().st_size // 1024}KB")

    # ------------------------------------------------------------ 4 推荐
    prefs = memory.all_prefs(conn)
    band = (it["budget_min"], it["budget_max"])
    rec = recommendation.recommend(cands, profile, it, prefs, mode="balanced", budget_range=band)
    check("Step4 预算区间过滤生效",
          all(i["price"] <= band[1] for i in rec["items"])
          and rec["filtered_out"] >= 1 and rec["in_band"] > 0,
          f"候选 {rec['total_candidates']} → 区间内 {rec['in_band']} 条, 超上限 {rec['filtered_out']} 条, "
          f"区间 {rec['budget_range']}")
    check("Step4 减少辛辣 → 川湘菜不进前列",
          all(i["spicy"] <= 2 for i in rec["items"][:4]),
          "Top4 辣度: " + ", ".join(f"{i['dish']}={i['spicy']}" for i in rec["items"][:4]))
    lo_b, hi_b = band
    in_band_items = [i for i in rec["items"] if lo_b <= i["price"] <= hi_b]

    rec_taste = recommendation.recommend(cands, profile, it, prefs, mode="taste", budget_range=band)
    rec_nut = recommendation.recommend(cands, profile, it, prefs, mode="nutrition", budget_range=band)
    rec_cheap = recommendation.recommend(cands, profile, it, prefs, mode="cheap", budget_range=band)
    check("Step4 价格因子按预算带打分并可解释",
          all(i["factors"]["price"] >= 0.9 for i in in_band_items)
          and any("预算带" in r or "预算下限" in r
                  for i in rec_cheap["items"] for r in i["reasons"]),
          f"区间内 {len(in_band_items)} 条价格因子 ≥0.9（带内 1.0 / 低于下限 0.92）；"
          f"省钱档理由：{rec_cheap['items'][2]['reasons'][0]}")

    orders_of = lambda r: [i["dish_id"] for i in r["items"]]
    check("Step4 切换模式后排序变化",
          orders_of(rec) != orders_of(rec_nut) and orders_of(rec) != orders_of(rec_cheap),
          f"\n      综合={orders_of(rec)}\n      营养={orders_of(rec_nut)}\n      省钱={orders_of(rec_cheap)}")
    check("Step4 省钱优先首个更便宜",
          rec_cheap["items"][0]["price"] <= rec["items"][0]["price"],
          f"cheap 头名 ¥{rec_cheap['items'][0]['price']} vs 综合头名 ¥{rec['items'][0]['price']}")

    rec_low = recommendation.recommend(cands, profile, it, prefs, mode="balanced",
                                       budget_range=(18, 26))
    check("Step4 收窄预算区间 → 可选变少",
          len(rec_low["all_scored"]) < len(rec["all_scored"])
          and all(i["price"] <= 26 for i in rec_low["items"]),
          f"¥18–26 下可选 {len(rec_low['all_scored'])} 条, 过滤 {rec_low['filtered_out']} 条")

    # ------------------------------------------------------------ 5 比价
    pick = rec["items"][0]
    cmp_res = comparison.compare(pick["dish_id"], pick)
    payables = [q["payable"] for q in cmp_res["quotes"]]
    recomputed = [round(q["item_price"] - q["discount"] + q["delivery_fee"] + q["packaging_fee"], 2)
                  for q in cmp_res["quotes"]]
    check("Step5 三平台报价与实付价计算",
          len(cmp_res["quotes"]) == 3 and payables == recomputed
          and cmp_res["cheapest_price"] == min(payables),
          f"{[(q['platform'], q['payable']) for q in cmp_res['quotes']]} "
          f"省¥{cmp_res['saving']} 最快{cmp_res['fastest']} {cmp_res['fastest_eta']}min")

    # ------------------------------------------------------------ 6 营养 + 闭环
    n = pick["nutrition"]
    check("Step6 营养估算区间有效",
          n["kcal_low"] < n["kcal"] < n["kcal_high"] and n["protein"] > 0,
          f"{pick['dish']} {n['kcal_low']}-{n['kcal_high']} kcal, P{n['protein']}g F{n['fiber']}g")
    summary = nutrition.health_summary(memory.today_meals(conn))
    coverage = memory.category_coverage(conn, 7)
    check("Step6 今日摄入与 7 日覆盖",
          summary["total"]["protein"] > 0 and max(coverage.values()) == 7,
          f"今日 P{summary['total']['protein']}/75g, 覆盖={coverage}")

    before = memory.get_pref(conn, pick["cuisine"])
    memory.record_feedback(conn, pick["cuisine"], pick["dish"], "like")
    for _ in range(2):  # 模拟连续 3 次正向反馈
        memory.record_feedback(conn, pick["cuisine"], pick["dish"], "like")
    after = memory.get_pref(conn, pick["cuisine"])
    check("Step6 贝叶斯更新并落库",
          after["p"] > before["p"] and after["alpha"] == before["alpha"] + 3,
          f"{before['p']*100:.1f}% ({before['alpha']:.0f}/{before['alpha']+before['beta']:.0f}) → "
          f"{after['p']*100:.1f}% ({after['alpha']:.0f}/{after['alpha']+after['beta']:.0f})")

    prefs2 = memory.all_prefs(conn)
    profile2 = memory.build_profile(orders, cands, conn, it)
    rec2 = recommendation.recommend(cands, profile2, it, prefs2, mode="balanced", budget_range=band)
    target = next(i for i in rec2["all_scored"] if i["dish_id"] == pick["dish_id"])
    check("Step6 反馈影响下一次推荐分数",
          target["final_score"] - pick["final_score"] >= 1.0,
          f"history {pick['factors']['history']:.4f} → {target['factors']['history']:.4f}, "
          f"分数 {pick['final_score']} → {target['final_score']} "
          f"（偏好 {before['p']*100:.1f}% → {after['p']*100:.1f}%）")

    fb_down = memory.record_feedback(conn, pick["cuisine"], pick["dish"], "dislike")
    check("Step6 负向反馈降低偏好",
          fb_down["after"]["p"] < fb_down["before"]["p"],
          f"{fb_down['before']['p']*100:.1f}% → {fb_down['after']['p']*100:.1f}%")

    memory.reset_demo(conn)
    check("Step6 重置演示恢复先验", abs(memory.get_pref(conn, pick["cuisine"])["p"] - 0.6) < 1e-9)

    ok = sum(1 for _, c, _ in results if c)
    print(f"\n{ok}/{len(results)} 项通过")
    conn.close()
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
