"""录一段真实的演示视频：Playwright 操作页面 + 中文 TTS 旁白 + 独立字幕带。

前置：`streamlit run app.py --server.port 8501` 已在跑。
运行：python3 scripts/make_demo_video.py [--silent] [--out submission/media/demo_en.mp4]

成片结构
    上部 1280×800 为真实录屏（1440×900 渲染后等比缩放，不裁切内容）
    下部 1280×100 为字幕带，旁白逐句打在带子里，永远不遮住界面

流程
  1. macOS `say` 合成每段中文旁白 → 用时长决定画面停多久；
  2. Playwright 全程录屏，逐步记录时间戳；
  3. 按时间戳把旁白铺成一条与视频等长的音轨；
  4. 用 Pillow 画字幕条；ffmpeg 缩放 + 加带 + 叠加字幕 + H.264/AAC 封装。
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
TMP = Path(tempfile.mkdtemp(prefix="fm_demo_"))
URL = "http://localhost:8501"
SR = 22050

# --lang en 时生成英文旁白成片（界面仍是中文，旁白与字幕为英文）
LANG = "en" if "--lang" in sys.argv and "en" in sys.argv else "zh"
VOICE = "Flo (英语（美国）)" if LANG == "en" else "Flo (中文（中国大陆）)"
RATE = 168 if LANG == "en" else 185
BRAND = "FoodMind · Personal Food Butler" if LANG == "en" else "FoodMind · 私人饮食管家"
CAP_FONT = "/System/Library/Fonts/HelveticaNeue.ttc" if LANG == "en" else "/System/Library/Fonts/Hiragino Sans GB.ttc"
CAP_SIZE = 27 if LANG == "en" else 30
CAP_X = 168 if LANG == "en" else 190

W, H = 1280, 800          # 内容区
BAND = 104                # 字幕带高度
FONT = CAP_FONT

SCROLL_JS = """
(y) => {
  document.querySelectorAll('[data-testid="stMain"], [data-testid="stAppViewContainer"]')
    .forEach(e => { e.scrollTop = y; });
  window.scrollTo(0, y);
}
"""

# (字幕, 旁白, 动作, 动作后额外停留秒)
SEGMENTS_ZH = [
    ("它不问你去哪买，只回答今天吃什么",
     "这是 FoodMind，一个能记住你吃过什么的外卖助手。它不问你去哪买，只回答今天吃什么。",
     "open", 0.6),
    ("语音输入 → 场景 / 预算区间 / 口味 / 目标",
     "说一句就够了。中午不知道吃什么，预算三十到四十，最近辣吃太多。语音转成文字，"
     "Agent 拆出场景、预算区间、口味和营养目标。注意预算是区间，不是死数字。",
     "voice", 0.8),
    ("读它对你的记忆：68 单 / 60 天 / 31 种菜",
     "接着读它对你的记忆：六十八单、六十天、三十一种菜。川湘菜占三成四，"
     "但最近七天已经吃了三次，辣度疲劳已经算进公式，所以这次不会只推川湘。",
     "memory", 1.0),
    ("伴随感知 = 被动读屏 ｜ 主动感知 = Agent 操作手机",
     "它看见的不是网页，是手机屏幕。左边是伴随感知，平时被动读屏，覆盖面广但字段残缺；"
     "右边是主动感知，Agent 真的去点手机，六屏十三道菜，补齐价格和距离。",
     "perceive", 1.0),
    ("36 道候选 · 6 个因子实时打分，换模式即刻重排",
     "三十六道候选、六个因子实时打分。换成营养优先，藜麦虾仁碗顶到第一；"
     "换成省钱优先，排序又变。预算区间外的餐品直接被砍掉，不会混进结果。",
     "recommend", 1.2),
    ("你选定之后才比价：商品 / 优惠 / 配送 / 包装",
     "你选定之后，才去比价。同一份餐，三个平台的实付价拆到商品、优惠、配送、包装四项，"
     "最低价那家当场标出来，不用你自己算。",
     "compare", 1.0),
    ("吃完点个喜欢：偏好 60% → 63.6%，写进本地库",
     "吃完了点个喜欢，粤菜偏好从六成涨到六成三，写进本地数据库，下一次推荐立刻不同。",
     "feedback", 1.0),
    ("模拟数据都标注来源，决策权留给你",
     "所有模拟数据都标了来源，没有假装接进平台。比价是真的、算法是真的、偏好学习是真的，"
     "决策权始终留给你。",
     "outro", 0.5),
]

# 同一套操作序列，英文旁白 + 英文字幕；界面本身是中文（产品初版面向中国市场）
SEGMENTS_EN = [
    ("It never asks where to buy, only what to eat today",
     "This is FoodMind, a delivery assistant that remembers what you have eaten. "
     "It does not ask where to buy. It answers what to eat today.",
     "open", 0.6),
    ("Voice in: occasion, budget band, taste, goal",
     "One sentence is enough. Lunch is undecided, budget is thirty to forty, and I have had too much spice lately. "
     "Speech becomes text, and the agent extracts occasion, budget band, taste and a nutrition goal. "
     "Note the budget is a band, not one number.",
     "voice", 0.8),
    ("It reads your memory: 68 orders / 60 days / 31 dishes",
     "Then it reads your memory: sixty-eight orders across sixty days, thirty-one distinct dishes. "
     "Sichuan and Hunan is thirty-four percent, but you have had it three times in the last seven days, "
     "so spice fatigue is already inside the formula. It will not simply push spicy food again.",
     "memory", 1.0),
    ("Ambient = passive screen reading | Active = agent on the phone",
     "What it sees is not a web page, it is a phone screen. On the left, ambient sensing reads screens in the "
     "background: broad coverage, incomplete fields. On the right, active sensing drives the phone itself: "
     "six screens, thirteen dishes, prices and distances filled in.",
     "perceive", 1.0),
    ("36 candidates, 6 factors scored live, switch mode and re-rank",
     "Thirty-six candidates scored live on six factors. Switch to nutrition first and the quinoa shrimp bowl "
     "jumps to the top. Switch to cheapest and the order changes again. Anything outside your budget band is "
     "cut, not quietly ranked lower.",
     "recommend", 1.2),
    ("Compare only after you choose: item, promo, delivery, packaging",
     "Only after you choose does it compare prices. For the same dish, each platform's payable price is split "
     "into item, discount, delivery and packaging. The cheapest is marked on the spot, so you never do that "
     "arithmetic yourself.",
     "compare", 1.0),
    ("One tap on like: preference 60% to 63.6%, written locally",
     "Tap like when you are done. The Cantonese preference moves from sixty to sixty-three point six percent, "
     "written into the local database, and the next ranking changes immediately.",
     "feedback", 1.0),
    ("Every mock figure is labelled; the decision stays with you",
     "Every simulated figure is labelled at the source, nothing pretends to be a live platform feed. "
     "The comparison is real, the algorithm is real, the preference learning is real. "
     "The decision stays with you.",
     "outro", 0.5),
]

SEGMENTS = SEGMENTS_EN if LANG == "en" else SEGMENTS_ZH


def tts(text: str, out: Path) -> float:
    aiff = out.with_suffix(".aiff")
    subprocess.run(["say", "-v", VOICE, "-r", str(RATE), "-o", str(aiff), text], check=True)
    subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{SR}", str(aiff), str(out)], check=True)
    aiff.unlink(missing_ok=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        exe = shutil.which("ffmpeg")
        if not exe:
            raise SystemExit("需要 ffmpeg：pip install imageio-ffmpeg")
        return exe


def caption_strip(idx: int, text: str, out: Path) -> None:
    """画一条 1280×BAND 的字幕带：左侧序号、中间字幕、右侧品牌。"""
    img = Image.new("RGB", (W, BAND), (9, 38, 23))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 3], fill=(22, 163, 74))

    f_num = ImageFont.truetype(FONT, 20)
    f_txt = ImageFont.truetype(FONT, CAP_SIZE)
    f_brand = ImageFont.truetype(FONT, 16 if LANG == "en" else 18)

    num = f"{idx + 1:02d} / {len(SEGMENTS):02d}"
    d.text((34, BAND // 2), num, font=f_num, fill=(120, 168, 138), anchor="lm")
    d.text((CAP_X, BAND // 2), text, font=f_txt, fill=(244, 251, 246), anchor="lm")
    d.text((W - 34, BAND // 2), BRAND, font=f_brand, fill=(120, 168, 138), anchor="rm")
    img.save(out)


def record(durations: list[float], out_dir: Path) -> tuple[Path, list[float], float]:
    from playwright.sync_api import sync_playwright

    marks: list[float] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--hide-scrollbars"])
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900},
            record_video_dir=str(out_dir),
            record_video_size={"width": 1440, "height": 900},
        )
        page = ctx.new_page()
        t0 = time.monotonic()
        page.goto(URL, wait_until="networkidle")
        page.wait_for_selector("text=告诉我今天想吃什么", timeout=60000)
        page.wait_for_timeout(500)

        def hold(seconds: float) -> None:
            if seconds > 0:
                page.wait_for_timeout(int(seconds * 1000))

        for idx, (_, _, action, extra) in enumerate(SEGMENTS):
            marks.append(time.monotonic() - t0)
            started = time.monotonic()

            if action == "open":
                hold(extra)
            elif action == "voice":
                page.get_by_role("tab", name="语音输入").click()
                page.wait_for_timeout(1200)
                page.get_by_role("button", name="用预置语音开始演示").click()
                page.wait_for_selector("text=Agent 意图解析结果", timeout=30000)
                page.evaluate(SCROLL_JS, 470)   # 让场景/预算/口味/目标四张卡进画面
                hold(1.0)
            elif action == "memory":
                page.get_by_role("button", name="下一步：查看我的饮食记忆").click()
                page.wait_for_selector("text=我的饮食记忆", timeout=30000)
                page.wait_for_timeout(900)
                page.evaluate(SCROLL_JS, 380)
                hold(extra)
            elif action == "perceive":
                page.get_by_role("button", name="下一步：让 Agent 感知附近餐品").click()
                page.wait_for_selector("text=GUI 环境感知", timeout=30000)
                page.evaluate(SCROLL_JS, 0)
                page.wait_for_timeout(2200)      # 回放动图多跑几帧
                page.get_by_role("radio", name="伴随感知").click()
                page.wait_for_timeout(1500)
                page.get_by_role("radio", name="主动感知").click()
                page.evaluate(SCROLL_JS, 0)
                hold(0.6)
            elif action == "recommend":
                page.get_by_role("button", name="下一步：生成个性化推荐").click()
                page.wait_for_selector("text=今日专属推荐", timeout=30000)
                page.evaluate(SCROLL_JS, 0)
                page.wait_for_timeout(900)
                page.get_by_text("营养优先", exact=True).first.click()
                page.wait_for_timeout(1400)
                page.get_by_text("省钱优先", exact=True).first.click()
                page.wait_for_timeout(1200)
                page.get_by_text("综合推荐", exact=True).first.click()
                page.evaluate(SCROLL_JS, 0)
                hold(0.6)
            elif action == "compare":
                page.get_by_role("button", name="选择这道菜").first.click()
                page.wait_for_selector("text=三平台同款比价", timeout=30000)
                page.evaluate(SCROLL_JS, 0)
                hold(1.4)
            elif action == "feedback":
                page.get_by_role("button", name="选定该方案，进入健康管理").click()
                page.wait_for_selector("text=我的饮食健康记录", timeout=30000)
                page.evaluate(SCROLL_JS, 0)
                page.wait_for_timeout(700)
                page.get_by_role("button", name="喜欢", exact=True).click()
                hold(1.2)
            elif action == "outro":
                page.get_by_role("button", name="回看推荐排序的变化").click()
                page.wait_for_selector("text=今日专属推荐", timeout=30000)
                page.evaluate(SCROLL_JS, 0)
                page.wait_for_timeout(800)
                hold(extra)

            spent = time.monotonic() - started
            hold(max(extra, durations[idx] - spent))

        span = time.monotonic() - t0
        video = Path(page.video.path())
        ctx.close()
        browser.close()
    return video, marks, span


def build_audio(marks: list[float], wavs: list[Path], lead: float, total: float, out: Path) -> None:
    with wave.open(str(out), "wb") as dst:
        dst.setnchannels(1)
        dst.setsampwidth(2)
        dst.setframerate(SR)
        total_frames = int(total * SR) + SR // 3
        buf = bytearray(total_frames * 2)
        for t, path in zip(marks, wavs):
            start = max(0, int((t + lead) * SR))
            with wave.open(str(path)) as w:
                data = w.readframes(w.getnframes())
            end = min(total_frames * 2, start * 2 + len(data))
            if end > start * 2:
                buf[start * 2:end] = data[: end - start * 2]
        dst.writeframes(bytes(buf))


def main() -> int:
    silent = "--silent" in sys.argv
    out_arg = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--out"), None)
    default_name = "demo_en.mp4" if LANG == "en" else "demo.mp4"
    out = Path(out_arg) if out_arg else BASE / "submission" / "media" / default_name
    out.parent.mkdir(parents=True, exist_ok=True)

    print("① 合成旁白…")
    wavs, durations = [], []
    for i, (_, text, _, _) in enumerate(SEGMENTS):
        w = TMP / f"seg{i}.wav"
        d = tts(text, w)
        wavs.append(w)
        durations.append(d)
        print(f"   seg{i} {d:5.2f}s  {text[:16]}…")
    print(f"   预计成片 {sum(durations) + sum(s[3] for s in SEGMENTS):.1f}s")

    print("② 画字幕带…")
    strips = []
    for i, (caption, _, _, _) in enumerate(SEGMENTS):
        p = TMP / f"cap{i}.png"
        caption_strip(i, caption, p)
        strips.append(p)

    print("③ 录制页面操作…")
    video, marks, span = record(durations, TMP)
    print(f"   {video.name}  {video.stat().st_size // 1024}KB, 录制跨度 {span:.1f}s")

    ff = ffmpeg_exe()
    probe = subprocess.run([ff, "-i", str(video)], capture_output=True, text=True).stderr
    vdur = span
    for line in probe.splitlines():
        if "Duration:" in line:
            hh, mm, ss = line.split("Duration:")[1].split(",")[0].strip().split(":")
            vdur = int(hh) * 3600 + int(mm) * 60 + float(ss)
            break

    print("④ 合成音轨…")
    audio = TMP / "narration.wav"
    lead = 0.0
    if not silent:
        lead = max(0.0, min(vdur - span, 1.0))
        build_audio(marks, wavs, lead, vdur, audio)
        print(f"   视频 {vdur:.2f}s / 录制 {span:.2f}s → 前置 {lead:.2f}s")

    print("⑤ 合成 mp4…")
    inputs = ["-i", str(video)] + ([] if silent else ["-i", str(audio)])
    for p in strips:
        inputs += ["-i", str(p)]

    base_idx = 1 if silent else 2
    chain = [f"[0:v]scale={W}:{H}:flags=lanczos,pad={W}:{H + BAND}:0:0:color=0x092617[v0]"]
    for i in range(len(strips)):
        a = (marks[i] + lead)
        b = (marks[i + 1] + lead) if i + 1 < len(marks) else vdur + 1
        src = f"[v{i}]" if i == 0 else f"[v{i}]"
        chain.append(f"{src}[{base_idx + i}:v]overlay=0:{H}:enable='between(t,{a:.3f},{b:.3f})'[v{i + 1}]")
    fc = ";".join(chain)

    cmd = [ff, "-y"] + inputs + ["-filter_complex", fc, "-map", f"[v{len(strips)}]"]
    if not silent:
        cmd += ["-map", "1:a", "-c:a", "aac", "-b:a", "128k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
            "-r", "30", "-movflags", "+faststart"]
    if not silent:
        cmd += ["-shortest"]
    cmd += [str(out)]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"   ✅ {out}  {out.stat().st_size // 1024}KB")

    meta = {"width": W, "height": H + BAND, "duration": round(vdur, 2),
            "marks": [round(m + lead, 2) for m in marks],
            "segments": [{"caption": s[0], "narration": s[1], "start": round(t + lead, 2),
                          "duration": round(d, 2)}
                         for s, d, t in zip(SEGMENTS, durations, marks)]}
    meta_name = "demo_en.json" if LANG == "en" else "demo.json"
    (BASE / "submission" / "media" / meta_name).write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"   ✅ submission/media/{meta_name}（章节时间轴）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
