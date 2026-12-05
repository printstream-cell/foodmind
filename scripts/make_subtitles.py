#!/usr/bin/env python3
"""Generate bilingual subtitles for the demo video.

Reads the recorded segment timeline (submission/media/demo_en.json) and a
hand-written sentence-level translation table, then writes SRF/SRT/VTT
files into submission/media. Every cue is derived from the same table, so the
subtitle files and the written script can never drift apart.
"""
from __future__ import annotations

import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
MEDIA = BASE / "submission" / "media"

# (english, chinese) — one row per spoken sentence, grouped per video segment.
# Segment boundaries and durations come from the recording, never from this file.
LINES: list[list[tuple[str, str]]] = [
    # 1 · opening
    [
        ("This is FoodMind, a delivery assistant that remembers what you have eaten.",
         "这是 FoodMind，一个记得你吃过什么的点外卖助手。"),
        ("It does not ask where to buy.", "它不问你去哪里买。"),
        ("It answers what to eat today.", "它只回答今天吃什么。"),
    ],
    # 2 · voice input and intent
    [
        ("One sentence is enough.", "一句话就够了。"),
        ("Lunch is undecided, budget is thirty to forty, and I have had too much spice lately.",
         "午饭还没想好，预算三十到四十，最近辣的吃太多了。"),
        ("Speech becomes text, and the agent extracts occasion, budget band, taste and a nutrition goal.",
         "语音变成文字，Agent 从中抽出场景、预算区间、口味和营养目标。"),
        ("Note the budget is a band, not one number.", "注意，预算是区间，不是一个数。"),
    ],
    # 3 · dietary memory
    [
        ("Then it reads your memory: sixty-eight orders across sixty days, thirty-one distinct dishes.",
         "然后它去读你的记忆：六十天、六十八单、三十一种菜。"),
        ("Sichuan and Hunan is thirty-four percent, but you have had it three times in the last seven days, so spice fatigue is already inside the formula.",
         "川湘菜占三成四，但最近七天已经吃了三次，所以辣度疲劳已经算进公式里了。"),
        ("It will not simply push spicy food again.", "它不会再把辣的推给你。"),
    ],
    # 4 · dual perception
    [
        ("What it sees is not a web page, it is a phone screen.", "它看到的不是一个网页，而是一块手机屏幕。"),
        ("On the left, ambient sensing reads screens in the background: broad coverage, incomplete fields.",
         "左边是伴随感知，在后台读屏：覆盖面广，但字段残缺。"),
        ("On the right, active sensing drives the phone itself: six screens, thirteen dishes, prices and distances filled in.",
         "右边是主动感知，直接驱动手机：六屏、十三个菜品，价格和距离都补齐了。"),
    ],
    # 5 · ranking
    [
        ("Thirty-six candidates scored live on six factors.", "三十六道候选，六个因子实时打分。"),
        ("Switch to nutrition first and the quinoa shrimp bowl jumps to the top.",
         "切到营养优先，藜麦虾仁碗立刻跳到第一。"),
        ("Switch to cheapest and the order changes again.", "切到省钱优先，排序又变了。"),
        ("Anything outside your budget band is cut, not quietly ranked lower.",
         "预算区间之外的直接剔除，而不是悄悄排在后面。"),
    ],
    # 6 · price comparison
    [
        ("Only after you choose does it compare prices.", "你选定之后，它才去比价。"),
        ("For the same dish, each platform's payable price is split into item, discount, delivery and packaging.",
         "同一道菜，每个平台的实付价拆成商品、优惠、配送、包装四项。"),
        ("The cheapest is marked on the spot, so you never do that arithmetic yourself.",
         "最低价当场标出来，这笔账不用你自己算。"),
    ],
    # 7 · feedback
    [
        ("Tap like when you are done.", "吃完点个喜欢。"),
        ("The Cantonese preference moves from sixty to sixty-three point six percent, written into the local database, and the next ranking changes immediately.",
         "粤菜偏好从六成走到六成三，写进本地数据库，下一次排序立刻不同。"),
    ],
    # 8 · boundaries
    [
        ("Every simulated figure is labelled at the source, nothing pretends to be a live platform feed.",
         "每个模拟数字都标了来源，没有假装成平台的实时数据。"),
        ("The comparison is real, the algorithm is real, the preference learning is real.",
         "比价是真的、算法是真的、偏好学习是真的。"),
        ("The decision stays with you.", "决策权始终留给你。"),
    ],
]


def ts(seconds: float, sep: str = ",") -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def cues() -> list[dict]:
    meta = json.loads((MEDIA / "demo_en.json").read_text(encoding="utf-8"))
    segments = meta["segments"]
    if len(segments) != len(LINES):
        raise SystemExit(f"segment count {len(segments)} != line groups {len(LINES)}")
    out: list[dict] = []
    for seg, group in zip(segments, LINES):
        start = float(seg["start"]) + 0.12
        span = float(seg["duration"]) - 0.35
        weights = [max(8, len(en)) for en, _ in group]
        total = sum(weights)
        cursor = start
        for (en, zh), w in zip(group, weights):
            dur = max(1.2, span * w / total)
            out.append({"start": cursor, "end": cursor + dur, "en": en, "zh": zh})
            cursor += dur
        if out:
            out[-1]["end"] = min(out[-1]["end"], start + span)
    return out


def write_srt(path: pathlib.Path, rows: list[dict], lang: str) -> None:
    blocks = []
    for i, c in enumerate(rows, 1):
        if lang == "both":
            body = f"{c['en']}\n{c['zh']}"
        else:
            body = c[lang]
        blocks.append(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{body}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


def write_vtt(path: pathlib.Path, rows: list[dict]) -> None:
    blocks = ["WEBVTT", ""]
    for i, c in enumerate(rows, 1):
        blocks.append(f"{i}\n{ts(c['start'], '.')} --> {ts(c['end'], '.')}\n{c['en']}\n{c['zh']}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


def main() -> int:
    rows = cues()
    write_srt(MEDIA / "demo_en.srt", rows, "en")
    write_srt(MEDIA / "demo_zh.srt", rows, "zh")
    write_srt(MEDIA / "demo_bilingual.srt", rows, "both")
    write_vtt(MEDIA / "demo_bilingual.vtt", rows)
    print(f"{len(rows)} cues · {ts(rows[-1]['end'])} end")
    for name in ("demo_en.srt", "demo_zh.srt", "demo_bilingual.srt", "demo_bilingual.vtt"):
        print("  ✅", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
