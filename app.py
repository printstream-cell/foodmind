"""FoodMind · 可交互 Demo（Streamlit 单页步骤式）

启动: streamlit run app.py
六个步骤对应业务闭环：需求理解 → 饮食记忆 → GUI 感知 → 个性化推荐 → 三平台比价 → 健康管理/反馈学习
"""
from __future__ import annotations

import json
from datetime import date, datetime

import plotly.graph_objects as go
import streamlit as st

import comparison
import intent as intent_mod
import memory
import nutrition
import perception
import recommendation
import voice

# ---------------------------------------------------------------- 主题
GREEN = "#16A34A"
GREEN_DARK = "#14532D"
GREEN_SOFT = "#DCFCE7"
WARM = "#F59E0B"
INK = "#17331F"
MUTED = "#6B7C72"
BORDER = "#E4EDE6"
GREY_BAR = "#CBD5E1"

st.set_page_config(
    page_title="FoodMind · 私人饮食管家",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
  /* 只作用于正文文本容器；绝对不要覆盖 [data-testid] 或图标元素，
     否则 Streamlit 的 Material 图标字体失效，图标 ligature 会以文字形式叠在标题上变成乱码 */
  html, body, .stApp, .stMarkdown, .stCaption, .stText, .stButton button, .fm-tbl {
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB",
      "Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC", system-ui, sans-serif,
      "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji"; }
  .stApp { background: #FBFCFB; }
  .block-container { padding-top: 4.1rem; padding-bottom: 3rem; max-width: 1180px; }
  #MainMenu, footer { visibility: hidden; }

  .fm-header { display: flex; align-items: center; justify-content: space-between;
    padding: 6px 0 14px 0; border-bottom: 1px solid #E4EDE6; margin-bottom: 18px; }
  .fm-brand { display: flex; align-items: baseline; gap: 10px; }
  .fm-logo { width: 34px; height: 34px; border-radius: 10px; background: linear-gradient(135deg,#16A34A,#4ADE80);
    display: inline-flex; align-items: center; justify-content: center; font-size: 18px; }
  .fm-title { font-size: 21px; font-weight: 700; color: #17331F; letter-spacing: .2px; }
  .fm-sub { font-size: 12.5px; color: #6B7C72; }
  .fm-badges { display: flex; gap: 8px; }
  .fm-badge { font-size: 11.5px; padding: 4px 10px; border-radius: 999px;
    background: #F2F7F3; color: #3F6B4E; border: 1px solid #DDEBE1; white-space: nowrap; }
  .fm-badge-warm { background: #FEF6E7; color: #92600A; border-color: #FAE3B8; }

  .fm-stepper { display: flex; gap: 4px; margin: 4px 0 22px 0; }
  .fm-step { flex: 1; padding: 9px 6px 8px 6px; border-radius: 12px; background: #FFFFFF;
    border: 1px solid #E9F0EB; text-align: center; }
  .fm-step-on { background: #F0FBF3; border: 1.5px solid #86EFAC; box-shadow: 0 2px 10px rgba(22,163,74,.08); }
  .fm-step-done { background: #FAFCFA; border: 1px solid #D6EAD9; }
  .fm-step-num { font-size: 11px; font-weight: 700; color: #9CB3A2; letter-spacing: .5px; }
  .fm-step-on .fm-step-num { color: #16A34A; }
  .fm-step-name { font-size: 12.5px; font-weight: 600; color: #6B7C72; margin-top: 2px; }
  .fm-step-on .fm-step-name, .fm-step-done .fm-step-name { color: #17331F; }

  .fm-h2 { font-size: 19px; font-weight: 700; color: #17331F; margin: 6px 0 2px 0; }
  .fm-h3 { font-size: 14.5px; font-weight: 650; color: #17331F; margin: 0 0 8px 0; }
  .fm-lead { font-size: 13px; color: #6B7C72; line-height: 1.7; margin-bottom: 14px; }

  .fm-metric { background: #FFFFFF; border: 1px solid #E9F0EB; border-radius: 14px; padding: 12px 14px; height: 100%; }
  .fm-metric-label { font-size: 11.5px; color: #6B7C72; margin-bottom: 4px; }
  .fm-metric-value { font-size: 24px; font-weight: 700; color: #17331F; line-height: 1.15; }
  .fm-metric-unit { font-size: 12px; color: #6B7C72; font-weight: 500; margin-left: 2px; }
  .fm-metric-note { font-size: 11px; color: #8CA396; margin-top: 3px; }

  .fm-bubble-user { background: #E8F7EC; border: 1px solid #CDEBD5; border-radius: 16px 16px 4px 16px;
    padding: 12px 16px; font-size: 14px; color: #17331F; margin: 0 0 10px auto; max-width: 78%; line-height: 1.65; }
  .fm-bubble-ai { background: #FFFFFF; border: 1px solid #E4EDE6; border-radius: 16px 16px 16px 4px;
    padding: 12px 16px; font-size: 13.5px; color: #3B5747; margin: 0 auto 14px 0; max-width: 88%; line-height: 1.7; }
  .fm-who { font-size: 11px; color: #5C8A6D; margin-bottom: 6px; letter-spacing: .3px; font-weight: 600; }

  .fm-chip-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .fm-chip { background: #F4FBF6; border: 1px solid #D9EFDF; border-radius: 12px; padding: 11px 13px; }
  .fm-chip-k { font-size: 11.5px; color: #6B7C72; }
  .fm-chip-v { font-size: 15.5px; font-weight: 700; color: #14532D; margin-top: 3px; }
  .fm-chip-n { font-size: 10.5px; color: #7A8F82; margin-top: 2px; line-height: 1.4; }

  .fm-card { background: #FFFFFF; border: 1px solid #E4EDE6; border-radius: 16px; padding: 16px 18px; }
  .fm-quote { border-radius: 16px; padding: 14px 16px; background: #FFFFFF; border: 1px solid #E4EDE6; height: 100%; }
  .fm-quote-best { border: 1.5px solid #86EFAC; background: #F6FDF8; box-shadow: 0 4px 16px rgba(22,163,74,.10); }
  .fm-quote-platform { font-size: 13px; font-weight: 650; color: #3B5747; display: flex; align-items: center; gap: 6px; }
  .fm-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
  .fm-quote-price { font-size: 30px; font-weight: 750; color: #17331F; margin: 6px 0 2px 0; letter-spacing: -.5px; }
  .fm-quote-price span { font-size: 16px; font-weight: 600; }
  .fm-quote-eta { font-size: 12px; color: #6B7C72; }
  .fm-quote-line { margin-top: 9px; padding-top: 9px; border-top: 1px dashed #E4EDE6; }
  .fm-cost { display: grid; grid-template-columns: 1fr 1fr; gap: 3px 20px; font-size: 11.5px; color: #7A8F82; }
  .fm-cost div { display: flex; justify-content: space-between; gap: 10px; }
  .fm-cost b { color: #3B5747; font-weight: 600; }
  .fm-pay { font-size: 11.5px; color: #8CA396; margin-top: 6px; }
  .fm-pay b { color: #15803D; font-weight: 700; }

  .fm-tag { display: inline-block; font-size: 11px; padding: 2px 8px; border-radius: 999px;
    background: #F1F6F2; color: #4C6B57; margin: 0 4px 4px 0; border: 1px solid #E4EDE6; }
  .fm-tag-green { background: #E8F7EC; color: #15803D; border-color: #CDEBD5; }
  .fm-tag-warm { background: #FEF6E7; color: #92600A; border-color: #FAE3B8; }
  .fm-tag-grey { background: #F4F5F4; color: #7A8B80; border-color: #E7E9E7; }

  .fm-score { background: #F0FBF3; border: 1px solid #D9EFDF; border-radius: 12px;
    padding: 8px 4px; text-align: center; }
  .fm-score-v { font-size: 20px; font-weight: 750; color: #15803D; line-height: 1.1; }
  .fm-score-k { font-size: 10.5px; color: #6B7C72; }

  .fm-reason { font-size: 12.5px; color: #4C6B57; line-height: 1.65; margin: 2px 0; }
  .fm-reason::before { content: "· "; color: #86EFAC; font-weight: 700; }

  .fm-pipeline { display: flex; flex-direction: column; gap: 7px; }
  .fm-pl { display: flex; align-items: center; gap: 9px; font-size: 12.5px; padding: 7px 10px;
    background: #F8FBF9; border: 1px solid #EDF3EE; border-radius: 10px; }
  .fm-pl-ok { color: #15803D; font-weight: 700; }
  .fm-pl-sim { color: #92600A; font-weight: 700; }
  .fm-pl-name { color: #17331F; font-weight: 600; flex: 1; }
  .fm-pl-time { color: #9CB3A2; font-size: 11px; }

  .fm-phone { border-radius: 22px; border: 1px solid #DDE6DF; background: #FFFFFF; padding: 12px;
    box-shadow: 0 8px 24px rgba(23,51,31,.06); }
  .fm-phone-top { display: flex; justify-content: space-between; align-items: center;
    font-size: 12px; color: #6B7C72; padding: 2px 4px 10px 4px; border-bottom: 1px solid #F0F4F1; }
  .fm-phone-title { font-weight: 700; font-size: 14px; color: #17331F; }
  .fm-shop { display: flex; gap: 10px; padding: 10px 4px; border-bottom: 1px dashed #F0F4F1; }
  .fm-thumb { width: 54px; height: 54px; border-radius: 10px; display: flex; align-items: center;
    justify-content: center; font-size: 27px; flex: 0 0 54px; }
  .fm-shop-name { font-size: 13px; font-weight: 650; color: #17331F; }
  .fm-shop-meta { font-size: 11px; color: #8CA396; margin-top: 2px; }
  .fm-shop-price { font-size: 13px; font-weight: 700; color: #17331F; margin-top: 3px; }

  .fm-note { background: #FEF6E7; border: 1px solid #FAE3B8; border-radius: 12px; padding: 10px 13px;
    font-size: 12px; color: #7A5306; line-height: 1.65; }
  /* ---- 语音输入 ---- */
  .fm-wave { display: flex; align-items: flex-end; gap: 3px; height: 26px; margin: 8px 0 2px 0; }
  .fm-wave i { display: block; width: 3px; border-radius: 2px; background: #86EFAC;
    animation: fmwave 1.15s ease-in-out infinite; }
  @keyframes fmwave { 0%, 100% { height: 5px; opacity: .55; } 50% { height: 24px; opacity: 1; } }
  .fm-asr { background: #F7FBF8; border: 1px solid #DCEDE2; border-radius: 12px;
    padding: 11px 13px; font-size: 13px; color: #24402E; line-height: 1.7; margin-top: 8px; }
  .fm-asr-k { font-size: 11px; color: #6B7C72; margin-bottom: 4px; letter-spacing: .3px; }

  /* ---- 预算区间带 ---- */
  .fm-band { display: flex; align-items: center; gap: 10px; font-size: 12px; color: #4C6B57; }
  .fm-band-track { position: relative; flex: 1; height: 8px; border-radius: 999px; background: #EDF2EE; }
  .fm-band-fill { position: absolute; height: 8px; border-radius: 999px;
    background: linear-gradient(90deg, #4ADE80, #16A34A); }
  .fm-band-cap { position: absolute; top: -3px; width: 2px; height: 14px; background: #B9CBBF; }

  /* ---- 画像标签 ---- */
  .fm-labels { display: flex; flex-wrap: wrap; gap: 8px; }
  .fm-label { font-size: 12px; padding: 6px 11px; border-radius: 999px; line-height: 1.35;
    border: 1px solid #E4EDE6; background: #fff; color: #3B5747; }
  .fm-label b { font-weight: 700; }
  .fm-label-warn { background: #FEF6E7; border-color: #FAE3B8; color: #92500A; }
  .fm-label-good { background: #F0FBF3; border-color: #CDEEDA; color: #15803D; }
  .fm-label-neutral { background: #F5F7F6; border-color: #E2E8E4; color: #4C6B57; }

  /* ---- 主动 / 伴随 对比 ---- */
  .fm-compare { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 4px; }
  .fm-cmp { border: 1px solid #E4EDE6; border-radius: 14px; padding: 14px 16px; background: #fff; }
  .fm-cmp-on { border-color: #86EFAC; background: #F7FCF9; box-shadow: 0 2px 10px rgba(22,163,74,.06); }
  .fm-cmp h4 { font-size: 13.5px; color: #17331F; margin-bottom: 6px; }
  .fm-cmp ul { margin: 0; padding-left: 16px; font-size: 11.5px; color: #5C6F63; line-height: 1.85; }

  /* ---- 采集时间线 ---- */
  .fm-tl { border-left: 2px solid #E4EDE6; margin-left: 6px; padding-left: 14px; }
  .fm-tl-row { position: relative; padding: 7px 0 9px 0; }
  .fm-tl-dot { position: absolute; left: -20px; top: 12px; width: 8px; height: 8px; border-radius: 50%;
    background: #16A34A; box-shadow: 0 0 0 3px #EAF7EF; }
  .fm-tl-h { font-size: 12.5px; font-weight: 650; color: #17331F; }
  .fm-tl-m { font-size: 11px; color: #7A8F82; line-height: 1.7; }
  .fm-tl-t { font-size: 10.5px; color: #9CB3A2; }
  .fm-phone-img { width: 100%; border-radius: 16px; border: 1px solid #E4EDE6; }

  /* Streamlit 的图标来自 Material Symbols 字体（ligature 文本）。一旦这个字体加载失败，
     图标会退化成拉丁文字（如 keyboard_arrow_right）直接压在标题上，看起来就是乱码。
     这里把字形文本隐藏，用 CSS 画箭头替代，字体在或不在都能正常显示。 */
  [data-testid="stIconMaterial"] { overflow: hidden !important; display: inline-block;
    max-width: 1.15em; white-space: nowrap; }
  [data-testid="stExpander"] summary [data-testid="stIconMaterial"] {
    color: transparent !important; position: relative; width: 1em; height: 1em;
    max-width: 1em; flex: 0 0 1em; }
  [data-testid="stExpander"] summary [data-testid="stIconMaterial"]::after {
    content: ""; position: absolute; left: 0.16em; top: 50%; width: 0.4em; height: 0.4em;
    border-right: 1.7px solid #6B7C72; border-bottom: 1.7px solid #6B7C72;
    transform: translateY(-62%) rotate(-45deg); transition: transform .15s ease; }
  [data-testid="stExpander"] details[open] summary [data-testid="stIconMaterial"]::after {
    transform: translateY(-25%) rotate(45deg); }
  [data-testid="stExpander"] summary:hover [data-testid="stIconMaterial"]::after {
    border-color: #15803D; }

  /* 侧边栏折叠按钮同理 */
  [data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"],
  [data-testid="stSidebarCollapsedControl"] [data-testid="stIconMaterial"] {
    color: transparent !important; position: relative; width: 1em; height: 1em; max-width: 1em; }
  [data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"]::after,
  [data-testid="stSidebarCollapsedControl"] [data-testid="stIconMaterial"]::after {
    content: ""; position: absolute; left: 0.3em; top: 50%; width: 0.4em; height: 0.4em;
    border-left: 1.7px solid #6B7C72; border-bottom: 1.7px solid #6B7C72;
    transform: translateY(-50%) rotate(45deg); }

  .fm-tbl { width: 100%; border-collapse: collapse; font-size: 12.5px; margin: 2px 0 2px 0; }
  .fm-tbl th { text-align: left; font-weight: 600; color: #6B7C72; font-size: 11.5px;
    padding: 6px 8px; border-bottom: 1px solid #E4EDE6; background: #FAFCFA; white-space: nowrap; }
  .fm-tbl td { padding: 7px 8px; color: #3B5747; border-bottom: 1px solid #F2F6F3;
    vertical-align: top; }
  .fm-tbl tbody tr:last-child td { border-bottom: none; }
  .fm-tbl .num { text-align: right; font-variant-numeric: tabular-nums; }
  .fm-tbl .strong { font-weight: 650; color: #17331F; }

  .fm-note-grey { background: #F7F9F8; border: 1px solid #E9EFEB; border-radius: 12px; padding: 10px 13px;
    font-size: 12px; color: #5C6F63; line-height: 1.65; }

  .fm-progress { height: 8px; border-radius: 99px; background: #EDF2EE; overflow: hidden; margin: 5px 0 2px 0; }
  .fm-progress-fill { height: 100%; border-radius: 99px; background: linear-gradient(90deg,#22C55E,#16A34A); }

  .fm-flow { display: flex; align-items: center; justify-content: space-between; gap: 6px;
    background: #FFFFFF; border: 1px solid #E9F0EB; border-radius: 14px; padding: 14px 16px; margin-top: 20px; }
  .fm-flow-item { flex: 1; text-align: center; }
  .fm-flow-k { font-size: 10.5px; color: #9CB3A2; letter-spacing: .4px; }
  .fm-flow-v { font-size: 12.5px; font-weight: 650; color: #3B5747; margin-top: 2px; }
  .fm-flow-arrow { color: #C7D8CC; font-size: 13px; }

  .fm-foot { font-size: 11.5px; color: #9CB3A2; text-align: center; margin-top: 26px; line-height: 1.8; }

  div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }
  .stButton > button { border-radius: 10px; font-size: 13px; font-weight: 600; border: 1px solid #DDEBE1; }
  .stButton > button[kind="primary"] { background: #16A34A; border-color: #16A34A; }
  .stButton > button[kind="primary"]:hover { background: #15803D; border-color: #15803D; }
  section[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #EDF2EE; }
  .fm-side-title { font-size: 12px; font-weight: 700; color: #6B7C72; letter-spacing: .6px;
    text-transform: uppercase; margin: 6px 0 8px 0; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- 工具
def hml(markup: str) -> None:
    """去掉行首缩进后渲染 HTML，避免被 Markdown 当成代码块。"""
    st.markdown("".join(line.strip() for line in markup.strip().splitlines()), unsafe_allow_html=True)


def dtable(headers: list[str], rows: list[list], numeric: tuple = ()) -> None:
    """用原生 HTML 表格替代 st.dataframe：不依赖画布字体，中文永远能正常显示。"""
    def cell(cls: str, txt) -> str:
        return f'<td class="{cls}">{txt}</td>'

    th = "".join(f'<th class="{"num" if i in numeric else ""}">{h}</th>' for i, h in enumerate(headers))
    body = ""
    for r in rows:
        tds = "".join(cell("num" if i in numeric else "", v) for i, v in enumerate(r))
        body += f"<tr>{tds}</tr>"
    hml(f'<table class="fm-tbl"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>')


def money(v: float) -> str:
    return f"¥{v:.1f}" if abs(v - round(v)) > 0.001 else f"¥{v:.0f}"


@st.cache_resource(show_spinner=False)
def get_conn():
    conn = memory.connect()
    memory.init_db(conn)
    return conn


def init_state() -> None:
    d = {
        "step": 1,
        "query": intent_mod.DEFAULT_QUERY,
        "intent": None,
        "rec_mode": "balanced",
        "budget_range": (30, 40),
        "budget_synced": False,
        "voice_result": None,
        "perception_source": "active",
        "observation": None,
        "selected_id": None,
        "chosen_platform": None,
        "cmp": None,
        "last_fb": None,
        "eaten": [],
    }
    for k, v in d.items():
        if k not in st.session_state:
            st.session_state[k] = v


def scroll_top() -> None:
    """Streamlit 换步后会保留滚动位置；用小脚本在几百毫秒内平滑回顶。"""
    try:
        st.iframe(
            """<script>
            const p = window.parent;
            let n = 0;
            const tick = () => {
              try {
                p.scrollTo(0, 0);
                p.document.documentElement.scrollTop = 0;
                p.document.body.scrollTop = 0;
                p.document.querySelectorAll('[data-testid="stMain"], .stMain').forEach(m => { m.scrollTop = 0; });
              } catch (e) {}
              if (n++ < 24) setTimeout(tick, 80);
            };
            tick();
            </script>""",
            height=0,
        )
    except Exception:
        pass  # 回顶只是体验优化，失败不影响主流程


def goto(step: int) -> None:
    st.session_state.step = step
    st.rerun()


def ensure_observation() -> dict:
    if st.session_state.observation is None:
        st.session_state.observation = perception.observe(st.session_state.perception_source)
    return st.session_state.observation


def sync_budget_from_intent() -> None:
    """解析出新需求后，把预算滑杆同步到解析出的区间（用户手动拖过则不再覆盖）。"""
    it = st.session_state.intent
    if not it:
        return
    hi = int(round(it.get("budget_max", 35)))
    lo = int(round(it.get("budget_min", 25)))
    st.session_state.budget_range = (min(lo, hi - 1), hi)
    st.session_state.budget_synced = True


def profile_now(conn) -> dict:
    orders = memory.load_orders()
    cands = memory.load_restaurants()
    return memory.build_profile(orders, cands, conn, st.session_state.intent)


def current_recs(conn) -> dict:
    profile = profile_now(conn)
    prefs = memory.all_prefs(conn)
    return recommendation.recommend(
        memory.load_restaurants(), profile, st.session_state.intent, prefs,
        mode=st.session_state.rec_mode, budget_range=st.session_state.budget_range,
    )


# ---------------------------------------------------------------- 头部 / 步骤条
STEPS = [
    (1, "需求理解"), (2, "饮食记忆"), (3, "GUI 感知"),
    (4, "个性化推荐"), (5, "三平台比价"), (6, "健康与反馈"),
]


def render_header() -> None:
    hml("""
    <div class="fm-header">
      <div class="fm-brand">
        <div class="fm-logo">🥗</div>
        <div>
          <div class="fm-title">FoodMind <span class="fm-sub">私人饮食管家</span></div>
          <div class="fm-sub">基于 OpenClaw 与个人饮食记忆的智能外卖健康管家</div>
        </div>
      </div>
      <div class="fm-badges">
        <span class="fm-badge">本地记忆 · SQLite</span>
        <span class="fm-badge fm-badge-warm">Mock 商业数据</span>
      </div>
    </div>
    """)


def render_stepper() -> None:
    cur = st.session_state.step
    cells = []
    for num, name in STEPS:
        cls = "fm-step"
        if num == cur:
            cls += " fm-step-on"
        elif num < cur:
            cls += " fm-step-done"
        cells.append(
            f'<div class="{cls}"><div class="fm-step-num">STEP {num}</div>'
            f'<div class="fm-step-name">{name}</div></div>'
        )
    hml('<div class="fm-stepper">' + "".join(cells) + "</div>")


# ---------------------------------------------------------------- Step 1
def apply_query(text: str) -> None:
    st.session_state.query = (text or "").strip() or intent_mod.DEFAULT_QUERY
    st.session_state.intent = intent_mod.parse_intent(st.session_state.query)
    st.session_state.observation = None
    st.session_state.selected_id = None
    st.session_state.cmp = None
    sync_budget_from_intent()
    st.rerun()


def budget_band(lo: float, hi: float, cap: float = 60.0) -> str:
    left = max(0.0, min(100.0, lo / cap * 100))
    width = max(4.0, min(100.0 - left, (hi - lo) / cap * 100))
    return f"""
    <div class="fm-band" style="margin:10px 0 2px 0">
      <span>¥0</span>
      <div class="fm-band-track">
        <div class="fm-band-fill" style="left:{left:.1f}%;width:{width:.1f}%"></div>
      </div>
      <span>¥{cap:.0f}</span>
    </div>"""


def voice_panel() -> None:
    avail = voice.asr_available()
    if avail:
        hml('<div class="fm-note-grey">已检测到语音识别接口，录完音会自动转写成文字。</div>')
    else:
        hml('<div class="fm-note">未配置语音识别凭据（<code>FOODMIND_ASR_KEY</code> / '
            '<code>OPENAI_API_KEY</code>），因此本机录音无法自动转写。'
            '可以先播放下面的<b>预置语音</b>，体验「说一句话 → 直接出方案」的完整链路。</div>')

    audio = st.audio_input("点击开始录音，再点一次结束", key="voice_rec")
    if audio is not None:
        if avail:
            with st.spinner("正在转写…"):
                res = voice.transcribe(audio.getvalue(), getattr(audio, "name", "audio.wav"),
                                       getattr(audio, "type", "") or "audio/wav")
        else:
            res = {"ok": False, "source": "none",
                   "error": "这段录音需要语音识别接口才能转写"}
        st.session_state.voice_result = res

    res = st.session_state.voice_result
    if res and res.get("ok"):
        hml(f"""<div class="fm-asr"><div class="fm-asr-k">{res.get('label', '转写结果')}</div>
        {res['text']}</div>""")
        c1, c2 = st.columns([1, 1])
        if c1.button("用这句话解析需求", type="primary", width="stretch"):
            apply_query(res["text"])
        if c2.button("清空录音", width="stretch"):
            st.session_state.voice_result = None
            st.rerun()
    elif res:
        hml(f'<div class="fm-note">{res.get("error", "转写失败")}' +
            (f'<br>{res["hint"]}' if res.get("hint") else "") + "</div>")

    st.write("")
    st.markdown('<div class="fm-h3" style="font-size:13px">预置语音 · 一句话说出需求</div>',
                unsafe_allow_html=True)
    preset = voice.preset()
    st.audio(preset["audio"])
    hml(f"""<div class="fm-asr"><div class="fm-asr-k">{preset['label']}</div>{preset['text']}</div>
    <div style="font-size:11px;color:#9CB3A2;line-height:1.7;margin-top:6px">{preset['note']}</div>""")
    if st.button("用预置语音开始演示", type="primary", width="stretch"):
        apply_query(preset["text"])


def step1(conn) -> None:
    st.markdown('<div class="fm-h2">告诉我今天想吃什么</div>', unsafe_allow_html=True)
    st.markdown('<div class="fm-lead">说一句或打一句都行。Agent 会先解析用餐场景、<b>预算区间</b>、'
                '临时口味和健康目标，再结合历史饮食记忆与附近餐品给出方案。</div>',
                unsafe_allow_html=True)

    hml(f"""
    <div class="fm-bubble-user"><div class="fm-who">你</div>{st.session_state.query}</div>
    <div class="fm-bubble-ai"><div class="fm-who">FoodMind</div>
      收到。我会先用你的历史订单算出这顿该吃什么，再去附近餐品里找具体可点的菜。</div>
    """)

    tab_key, tab_voice = st.tabs(["键盘输入", "语音输入"])
    with tab_key:
        with st.form("intent_form", border=False):
            text = st.text_area("需求描述", value=st.session_state.query, height=80,
                                label_visibility="collapsed")
            c1, c2 = st.columns([1, 3])
            submitted = c1.form_submit_button("解析需求", type="primary", width="stretch")
            c2.caption("示例：今天中午不知道吃什么，预算 30 到 40 之间，最近吃了太多辣的，"
                       "希望营养均衡一点。")
        if submitted:
            apply_query(text)
    with tab_voice:
        voice_panel()

    it = st.session_state.intent
    if not it:
        return

    engine = "LLM" if it["engine"] == "llm" else "规则引擎 v1（离线可复现）"
    spicy = {"reduce": "减少辛辣", "want": "想吃辣", "neutral": "无特别要求"}[it["spicy_pref"]]
    mode_cn = {"range": "明确区间", "around": "约数 → 自动展开 ±5",
               "cap": "上限 → 下探 28% 作为区间", "floor": "下限 → 上浮 50%",
               "default": "未提及 → 默认区间"}.get(it.get("budget_mode", "default"), "")
    hml(f"""
    <div class="fm-h3" style="margin-top:18px">Agent 意图解析结果
      <span class="fm-tag fm-tag-green">解析引擎 · {engine}</span>
      <span class="fm-tag">置信度 {it['confidence']:.0%}</span></div>
    <div class="fm-chip-grid">
      <div class="fm-chip"><div class="fm-chip-k">用餐场景</div><div class="fm-chip-v">{it['scene']}</div></div>
      <div class="fm-chip"><div class="fm-chip-k">预算区间</div>
        <div class="fm-chip-v">{it['budget_label']}</div>
        <div class="fm-chip-n">{mode_cn}</div></div>
      <div class="fm-chip"><div class="fm-chip-k">临时口味</div><div class="fm-chip-v">{spicy}</div></div>
      <div class="fm-chip"><div class="fm-chip-k">决策目标</div><div class="fm-chip-v">{it['health_goal']}</div></div>
    </div>
    {budget_band(it['budget_min'], it['budget_max'])}
    """)

    with st.expander("结构化输出 JSON（下游工具的真实输入）"):
        st.code(json.dumps({k: v for k, v in it.items() if k != "raw_text"},
                           ensure_ascii=False, indent=2), language="json")

    hml("""
    <div class="fm-flow">
      <div class="fm-flow-item"><div class="fm-flow-k">STEP 1</div><div class="fm-flow-v">需求解析</div></div>
      <div class="fm-flow-arrow">→</div>
      <div class="fm-flow-item"><div class="fm-flow-k">STEP 2</div><div class="fm-flow-v">饮食记忆</div></div>
      <div class="fm-flow-arrow">→</div>
      <div class="fm-flow-item"><div class="fm-flow-k">STEP 3</div><div class="fm-flow-v">环境感知</div></div>
      <div class="fm-flow-arrow">→</div>
      <div class="fm-flow-item"><div class="fm-flow-k">STEP 4</div><div class="fm-flow-v">个性化推荐</div></div>
      <div class="fm-flow-arrow">→</div>
      <div class="fm-flow-item"><div class="fm-flow-k">STEP 5</div><div class="fm-flow-v">同款比价</div></div>
      <div class="fm-flow-arrow">→</div>
      <div class="fm-flow-item"><div class="fm-flow-k">STEP 6</div><div class="fm-flow-v">反馈学习</div></div>
    </div>
    """)
    st.write("")
    if st.button("下一步：查看我的饮食记忆  →", type="primary"):
        goto(2)


# ---------------------------------------------------------------- Step 2
def bar_cuisine(dist: dict, title: str, total_label: str, height: int = 232) -> go.Figure:
    items = sorted(dist.items(), key=lambda kv: -kv[1])
    colors = [GREEN if i == 0 else "#4ADE80" if i < 3 else "#BBF7D0" for i in range(len(items))]
    fig = go.Figure(go.Bar(
        x=[v * 100 for _, v in items], y=[k for k, _ in items], orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{v * 100:.0f}%" for _, v in items], textposition="outside",
        textfont=dict(size=11, color="#3B5747"),
        hovertemplate="%{y}：%{x:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        height=height, margin=dict(l=8, r=52, t=6, b=6), plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(range=[0, max([v for _, v in items] + [0.1]) * 132], showgrid=True,
                   gridcolor="#F0F4F1", zeroline=False, ticksuffix="%",
                   tickfont=dict(size=10.5, color="#9CB3A2")),
        yaxis=dict(autorange="reversed", tickfont=dict(size=11.5, color="#3B5747")),
        bargap=0.4, showlegend=False,
    )
    return fig


def fig_recent7(recent: list[dict]) -> go.Figure:
    x = [d["weekday"] for d in recent]
    y = [d["spicy"] + d["other"] for d in recent]
    colors = [GREEN if d["spicy"] > 0 else GREY_BAR for d in recent]
    labels = ["川湘菜" if d["spicy"] > 0 else "其他" for d in recent]
    fig = go.Figure(go.Bar(
        x=x, y=y, marker_color=colors, width=0.52, customdata=labels,
        hovertemplate="%{x} · %{customdata}<extra></extra>",
    ))
    fig.update_layout(
        height=232, margin=dict(l=8, r=8, t=10, b=8),
        plot_bgcolor="white", paper_bgcolor="white", showlegend=False, bargap=0.45,
        xaxis=dict(tickfont=dict(size=11, color="#3B5747"), showgrid=False),
        yaxis=dict(dtick=1, range=[0, 1.35], gridcolor="#F0F4F1", zeroline=False,
                   tickfont=dict(size=10.5, color="#9CB3A2"), title=None),
    )
    return fig


def fig_taste(taste: dict) -> go.Figure:
    dims = ["辣度", "油腻", "咸度", "甜度", "清淡"]
    vals = [taste[d] for d in dims]
    fig = go.Figure(go.Scatterpolar(
        r=vals + [vals[0]], theta=dims + [dims[0]], fill="toself",
        line=dict(color=GREEN, width=2), fillcolor="rgba(22,163,74,.18)",
        hovertemplate="%{theta} %{r:.2f}<extra></extra>",
    ))
    fig.update_layout(
        height=232, margin=dict(l=46, r=46, t=28, b=18), paper_bgcolor="white",
        polar=dict(domain=dict(x=[0.10, 0.90], y=[0.08, 0.94]),
                   bgcolor="#FBFDFC", radialaxis=dict(range=[0, 1], showticklabels=False, ticks="",
                                                     gridcolor="#E4EDE6", linecolor="#E4EDE6"),
                   angularaxis=dict(tickfont=dict(size=11, color="#3B5747"), linecolor="#E4EDE6",
                                    ticks="", gridcolor="#E4EDE6")),
        showlegend=False,
    )
    return fig


def fig_time_heat(heat: dict) -> go.Figure:
    scenes = ["夜宵", "晚餐", "加餐", "午餐", "早餐"]
    z = [heat.get(sc, [0] * 7) for sc in scenes]
    fig = go.Figure(go.Heatmap(
        z=z, x=memory.WEEKDAY_CN, y=scenes,
        colorscale=[[0, "#F7FAF8"], [0.35, "#DCFCE7"], [0.7, "#86EFAC"], [1, "#15803D"]],
        showscale=False, xgap=3, ygap=3,
        text=[[str(v) if v else "" for v in row] for row in z],
        texttemplate="%{text}", textfont=dict(size=10.5, color="#1B3A26"),
        hovertemplate="%{x} · %{y} %{z} 单<extra></extra>",
    ))
    fig.update_layout(
        height=232, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor="white", plot_bgcolor="white",
        xaxis=dict(tickfont=dict(size=10.5, color="#3B5747"), showgrid=False, side="bottom"),
        yaxis=dict(tickfont=dict(size=11, color="#3B5747"), showgrid=False),
    )
    return fig


def fig_price_bands(bands: list[dict]) -> go.Figure:
    fig = go.Figure(go.Bar(
        x=[b["band"] for b in bands], y=[b["count"] for b in bands],
        marker_color=[GREEN if b["band"] == "25–35" else "#BBF7D0" for b in bands],
        width=0.55, text=[b["count"] for b in bands], textposition="outside",
        textfont=dict(size=11, color="#3B5747"),
        hovertemplate="%{x} 元：%{y} 单<extra></extra>",
    ))
    fig.update_layout(
        height=232, margin=dict(l=8, r=8, t=16, b=8), plot_bgcolor="white", paper_bgcolor="white",
        showlegend=False, bargap=0.4,
        xaxis=dict(tickfont=dict(size=10.5, color="#3B5747"), showgrid=False, title=None),
        yaxis=dict(gridcolor="#F0F4F1", zeroline=False, tickfont=dict(size=10.5, color="#9CB3A2"),
                   title=None),
    )
    return fig


def fig_top_dishes(top: list[dict]) -> go.Figure:
    rows = list(reversed(top))
    fig = go.Figure(go.Bar(
        x=[r["times"] for r in rows], y=[r["dish"] for r in rows], orientation="h",
        marker_color=GREEN, width=0.5,
        text=[f'{r["times"]} 次 · 最近 {r["last_days_ago"]} 天前' for r in rows],
        textposition="outside", textfont=dict(size=10.5, color="#3B5747"),
        customdata=[[r["brand"], r["avg_price"]] for r in rows],
        hovertemplate="%{y}<br>%{customdata[0]} · 均价 ¥%{customdata[1]}<extra></extra>",
    ))
    fig.update_layout(
        height=232, margin=dict(l=8, r=120, t=8, b=8), plot_bgcolor="white", paper_bgcolor="white",
        showlegend=False, bargap=0.4,
        xaxis=dict(range=[0, max([r["times"] for r in rows] + [1]) * 2.6], showgrid=True,
                   gridcolor="#F0F4F1", zeroline=False, dtick=1,
                   tickfont=dict(size=10.5, color="#9CB3A2"), title=None),
        yaxis=dict(tickfont=dict(size=11, color="#3B5747")),
    )
    return fig


def fig_weekly(weekly: list[dict]) -> go.Figure:
    fig = go.Figure()
    fig.add_bar(
        x=[w["label"] for w in weekly], y=[w["veg_ratio"] * 100 for w in weekly],
        marker_color="#BBF7D0", width=0.5, name="蔬菜克重占比",
        hovertemplate="%{x} · 蔬菜 %{y:.0f}%<extra></extra>",
    )
    fig.add_scatter(
        x=[w["label"] for w in weekly], y=[w["avg_kcal"] for w in weekly],
        mode="lines+markers", name="午晚餐均热量", yaxis="y2",
        line=dict(color=WARM, width=2.4), marker=dict(size=6),
        hovertemplate="%{x} · %{y:.0f} kcal<extra></extra>",
    )
    fig.update_layout(
        height=232, margin=dict(l=8, r=8, t=24, b=8), plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10)),
        xaxis=dict(tickfont=dict(size=10, color="#3B5747"), showgrid=False),
        yaxis=dict(ticksuffix="%", range=[0, 45], gridcolor="#F0F4F1", zeroline=False,
                   tickfont=dict(size=10, color="#9CB3A2"), title=None),
        yaxis2=dict(overlaying="y", side="right", showgrid=False, range=[400, 900],
                    tickfont=dict(size=10, color="#C29A6B"), title=None),
        bargap=0.45,
    )
    return fig


def step2(conn) -> None:
    p = profile_now(conn)
    st.markdown('<div class="fm-h2">我的饮食记忆</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="fm-lead">本地 JSON / SQLite 里的 <b>{p["order_count"]} 条模拟历史订单、'
                f'{p["distinct_dishes"]} 种菜品、跨 {p["days_span"]} 天</b>，不依赖任何平台账号。'
                '画像不是一张标签，而是口味、时段、价格、复购、结构五组证据。</div>',
                unsafe_allow_html=True)

    c = st.columns(4)
    hp = p["health"]
    cards = [
        ("历史订单", f'{p["order_count"]}', "条", f'{p["distinct_dishes"]} 种菜品 · {p["days_span"]} 天'),
        ("平均客单价", money(p["avg_price"]), "", f'平均优惠 ¥{p["avg_promo"]:.0f}'),
        ("常购菜系", p["top_cuisine"], "", f'占历史 {p["long_term"][p["top_cuisine"]] * 100:.0f}%'),
        ("结构健康分", f'{hp["score"]}', "/100", f'蔬菜克重占比 {hp["veg_ratio"] * 100:.0f}%'),
    ]
    for col, (k, v, u, n) in zip(c, cards):
        with col:
            hml(f"""<div class="fm-metric"><div class="fm-metric-label">{k}</div>
            <div class="fm-metric-value">{v}<span class="fm-metric-unit">{f" {u}" if u else ""}</span></div>
            <div class="fm-metric-note">{n}</div></div>""")

    st.write("")
    labels = "".join(
        f'<span class="fm-label fm-label-{l["tone"]}"><b>{l["label"]}</b> · {l["note"]}</span>'
        for l in p["labels"]
    )
    hml(f'<div class="fm-h3" style="font-size:13px">系统自动归纳的画像标签</div>'
        f'<div class="fm-labels">{labels}</div>')

    st.write("")
    left, right = st.columns([1, 1.15])
    with left:
        st.markdown(f'<div class="fm-h3">口味结构（{p["main_meals"]} 单正餐的均值）</div>',
                    unsafe_allow_html=True)
        st.plotly_chart(fig_taste(p["taste"]), width="stretch", config={"displayModeBar": False})
        st.caption(f'辣度 {p["taste"]["辣度"]:.2f} · 油腻 {p["taste"]["油腻"]:.2f} · '
                   f'咸度 {p["taste"]["咸度"]:.2f} · 清淡指数 {p["taste"]["清淡"]:.2f}（0–1，越大越重）')
    with right:
        st.markdown('<div class="fm-h3">什么时候点什么（周 × 餐次）</div>', unsafe_allow_html=True)
        st.plotly_chart(fig_time_heat(p["time_heat"]), width="stretch",
                        config={"displayModeBar": False})
        hot = max(((sc, d, n) for sc, row in p["time_heat"].items() for d, n in zip(memory.WEEKDAY_CN, row)),
                  key=lambda x: x[2])
        st.caption(f'最密集的时段是{hot[0]}（{hot[1]}，{hot[2]} 单）。'
                   '这解释了为什么推荐会按当前餐次调整权重。')

    st.write("")
    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="fm-h3">长期菜系分布</div>', unsafe_allow_html=True)
        st.plotly_chart(bar_cuisine(p["long_term"], "长期", "share", 228), width="stretch",
                        config={"displayModeBar": False})
    with right:
        st.markdown('<div class="fm-h3">客单价分布</div>', unsafe_allow_html=True)
        st.plotly_chart(fig_price_bands(p["price_bands"]), width="stretch",
                        config={"displayModeBar": False})
        st.caption(f'本次预算区间 {st.session_state.intent["budget_label"] if st.session_state.intent else "—"} '
                   f'落在历史最集中的价格带附近，属于可长期维持的消费水平。')

    st.write("")
    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="fm-h3">复购 TOP5（疲劳度来源）</div>', unsafe_allow_html=True)
        st.plotly_chart(fig_top_dishes(p["top_dishes"]), width="stretch",
                        config={"displayModeBar": False})
    with right:
        st.markdown('<div class="fm-h3">近 8 周饮食结构</div>', unsafe_allow_html=True)
        st.plotly_chart(fig_weekly(p["weekly"]), width="stretch",
                        config={"displayModeBar": False})
        st.caption(f'整体复购率 {p["repeat_rate"] * 100:.0f}%，'
                   + "、".join(f'{k} {v * 100:.0f}%' for k, v in list(p["platform_mix"].items())))

    st.write("")
    with st.container(border=True):
        st.markdown('<div class="fm-h3">Agent 偏好预测</div>', unsafe_allow_html=True)
        hml(f"""<div class="fm-bubble-ai" style="margin:0 0 12px 0;max-width:100%">
        {memory.predict_text(p, st.session_state.intent)}</div>""")
        hml(f"""<div class="fm-note-grey">决策公式：<b>U<sub>c</sub> = 0.5·L<sub>c</sub> + 0.3·S<sub>c</sub>
        + 0.2·C<sub>c</sub> − 0.15·F<sub>c</sub></b>　（长期偏好 / 短期兴趣 / 当前需求 / 重复疲劳），
        最后按最大值归一化。近 7 天川湘菜占短期的
        {p['short_term']['川湘菜'] * 100:.0f}%，重复疲劳项被扣满；本次「减少辛辣」又让 C 转负。</div>""")
        order = sorted(p["u_scores"], key=lambda k: -p["u_scores"][k])
        dtable(
            ["菜系", "长期 L", "短期 S", "当前需求 C", "重复疲劳 F", "综合 U"],
            [[f'<b>{cui}</b>',
              f'{p["long_term"][cui] * 100:.1f}%',
              f'{p["short_term"][cui] * 100:.1f}%',
              f'{p["current_match"][cui]:+.2f}',
              f'{p["fatigue"][cui]:.2f}',
              f'<b>{p["u_scores"][cui]:.3f}</b>'] for cui in order],
            numeric=(1, 2, 3, 4, 5),
        )
        st.caption("模拟用户画像，仅用于验证推荐逻辑，不代表真实用户偏好。")

    st.write("")
    if st.button("下一步：让 Agent 感知附近餐品  →", type="primary"):
        goto(3)


# ---------------------------------------------------------------- Step 3
MODE_CN = {"active": "主动感知", "ambient": "伴随感知", "vision": "上传截图"}
SRC_CN = {"active_agent": "主动感知", "ambient": "伴随感知", "vision": "截图解析",
          "mock": "模拟", "preset": "预解析"}


def compare_cards(cur: str) -> None:
    def cls(m: str) -> str:
        return "fm-cmp fm-cmp-on" if m == cur else "fm-cmp"

    hml(f"""
    <div class="fm-compare">
      <div class="{cls('active')}">
        <h4>主动感知 · Agent 操作手机</h4>
        <ul>
          <li>Agent 自己启动 App、点筛选、滑列表、进店铺页</li>
          <li>动作序列可控，能主动补齐缺失字段</li>
          <li>代价：有打扰感，需要无障碍/自动化权限</li>
          <li>本页展示：预录的 8 步采集会话</li>
        </ul>
      </div>
      <div class="{cls('ambient')}">
        <h4>伴随感知 · 读屏被动采集</h4>
        <ul>
          <li>用户自己刷 App 时，常驻读屏顺手记录屏幕内容</li>
          <li>零打扰、覆盖广，能拿到用户真实浏览的商家</li>
          <li>代价：字段残缺、重复多、无主动补全能力</li>
          <li>本页展示：近 3 天 11 条读屏事件</li>
        </ul>
      </div>
    </div>
    """)


def render_timeline(log: list[dict], limit: int = 12) -> None:
    rows = ""
    for l in log[:limit]:
        rows += f"""
        <div class="fm-tl-row">
          <div class="fm-tl-dot"></div>
          <div class="fm-tl-h">{l['name']}</div>
          <div class="fm-tl-m">{l['detail']}</div>
          <div class="fm-tl-t">{l.get('note', '')}</div>
        </div>"""
    hml(f'<div class="fm-tl">{rows}</div>')


def active_view(obs: dict) -> None:
    sess = obs["session"]
    st.markdown('<div class="fm-h3">采集过程回放</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 1.25])
    with left:
        gif = obs["media"]["gif"]
        st.image(gif, width=300)
        st.caption("回放 9 秒 · 界面为自绘仿真页，操作序列来自预录会话")
        stt = obs["stats"]
        hml(f"""<div style="display:flex;gap:8px;margin-top:4px">
          <div class="fm-metric" style="flex:1;padding:9px 10px">
            <div class="fm-metric-label">截图</div>
            <div class="fm-metric-value" style="font-size:19px">{stt['screens']}</div></div>
          <div class="fm-metric" style="flex:1;padding:9px 10px">
            <div class="fm-metric-label">菜品条目</div>
            <div class="fm-metric-value" style="font-size:19px">{stt['dishes_seen']}</div></div>
          <div class="fm-metric" style="flex:1;padding:9px 10px">
            <div class="fm-metric-label">去重后</div>
            <div class="fm-metric-value" style="font-size:19px">{stt['in_pool']}</div></div>
        </div>""")
    with right:
        hml(f"""
        <div class="fm-note-grey" style="margin-bottom:10px">
          <b>会话 {sess['id']}</b><br>
          平台 {sess['platform']} {sess['app_version']} ｜ {sess['device']}<br>
          驱动 {sess['driver']}<br>
          定位 {sess['location']} ｜ 时长 {sess['duration_s']}s ｜ 状态：已回退，未下单
        </div>""")
        st.markdown('<div class="fm-h3" style="font-size:13px">采集时间线'
                    '<span class="fm-tag fm-tag-green" style="margin-left:6px">录制回放</span></div>',
                    unsafe_allow_html=True)
        render_timeline(obs["log"])
    with st.expander("逐屏查看采集截图（6 屏）"):
        cols = st.columns(3)
        for i, sc in enumerate(obs["screens"]):
            with cols[i % 3]:
                st.image(sc["file"], width="stretch")
                step = next((x for x in obs["steps"] if x["screen"] == sc["id"]), None)
                st.caption(f'{i + 1}. {sc["title"]}' +
                           (f' · {step["action"]} ({step["ms"]}ms)' if step else ""))
    with st.expander("录屏原片（webm，可直接拖进 PPT / 转 GIF）"):
        st.video(obs["media"]["video"])


def ambient_view(obs: dict) -> None:
    st.markdown('<div class="fm-h3">读屏事件流'
                '<span class="fm-tag" style="margin-left:6px">被动采集</span></div>',
                unsafe_allow_html=True)
    left, right = st.columns([1.3, 1])
    with left:
        render_timeline(obs["log"], 12)
    with right:
        stt = obs["stats"]
        hml(f"""
        <div class="fm-metric"><div class="fm-metric-label">读屏事件</div>
        <div class="fm-metric-value">{stt['events']}<span class="fm-metric-unit"> 条</span></div>
        <div class="fm-metric-note">{obs['window']} · 去重后 {stt['unique']} 个餐品</div></div>
        <div style="height:10px"></div>
        <div class="fm-metric"><div class="fm-metric-label">字段平均完整度</div>
        <div class="fm-metric-value">{stt['avg_complete'] * 100:.0f}<span class="fm-metric-unit">%</span></div>
        <div class="fm-metric-note">只有菜名和价格，缺评分/距离/规格</div></div>
        <div class="fm-note" style="margin-top:12px">这正是需要<b>主动感知</b>的原因：
        读屏能告诉你「附近有哪些店」，但拿不到可比较的完整字段，
        也无法在用户选完之后再去核价。两条通路共用同一个候选池结构。</div>
        """)


def step3(conn) -> None:
    st.markdown('<div class="fm-h2">GUI 环境感知</div>', unsafe_allow_html=True)
    st.markdown('<div class="fm-lead">两条通路：<b>伴随感知</b>负责在你日常刷 App 时安静收集，'
                '<b>主动感知</b>负责在你真正要决策时让 Agent 上手操作手机补齐字段。'
                '产出的都是同一套标准化候选池。</div>', unsafe_allow_html=True)

    cur = st.session_state.perception_source
    compare_cards(cur)
    st.write("")
    pick = st.segmented_control(
        "感知通路", ["active", "ambient", "vision"],
        format_func=lambda m: MODE_CN[m], default=cur, label_visibility="collapsed",
    ) or cur
    if pick != cur or st.session_state.observation is None:
        st.session_state.perception_source = pick
        obs = perception.observe(pick)
        st.session_state.observation = obs
        st.session_state.selected_id = None
        st.rerun()

    upload = None
    if pick == "vision":
        upload = st.file_uploader("上传一张真实外卖截图（png / jpg）", type=["png", "jpg", "jpeg"])
        if not perception.vision_available():
            hml("""<div class="fm-note">未检测到视觉模型凭据（<code>FOODMIND_VISION_KEY</code> /
            <code>OPENAI_API_KEY</code>）。配置后可真实解析上传截图；未配置时请用上面两条通路。</div>""")
        if upload is not None:
            obs = perception.observe("vision", upload.getvalue(), upload.type or "image/png")
            st.session_state.observation = obs

    obs = st.session_state.observation
    if obs is None or not obs.get("ok"):
        if obs and not obs.get("ok"):
            hml(f'<div class="fm-note">解析未完成：{obs.get("error", "未知错误")}'
                f'<br>{obs.get("hint", "")}</div>')
        return

    st.write("")
    if obs["source"] == "active_agent":
        active_view(obs)
    elif obs["source"] == "ambient":
        ambient_view(obs)

    st.write("")
    st.markdown(f'<div class="fm-h3">标准化候选池 · {len(obs["dishes"])} 条</div>',
                unsafe_allow_html=True)
    if obs["source"] == "active_agent":
        stt = obs["stats"]
        hml(f"""<div class="fm-note-grey">采集到 {stt['dishes_seen']} 个菜品条目，去重后
        {stt['in_pool']} 条进入候选池；界面可见字段（菜名/商家/价格/评分/距离/时效）由 Agent 抽取，
        <b>{'、'.join(stt['missing_fields'])}</b> 这类不可见属性由本地餐品知识库补全。</div>""")
    elif obs["source"] == "ambient":
        hml(f'<div class="fm-note-grey">{obs["note"]}</div>')
    else:
        hml(f'<div class="fm-note-grey">{obs.get("note", "")}</div>')

    dtable(
        ["菜品", "商家", "菜系", "价格", "评分", "距离", "配送", "辣度", "来源"],
        [[d["dish"], d["restaurant"], d["cuisine"], money(d["price"]), d["rating"],
          f'{d["distance_km"]} km', f'{d["delivery_min"]} min', d["spicy"],
          SRC_CN.get(d["source"], d["source"])]
         for d in obs["dishes"]],
        numeric=(3, 4, 7),
    )
    with st.expander("标准化结果 JSON（下游推荐引擎的真实输入）"):
        st.code(json.dumps([{
            "dish": d["dish"], "restaurant": d["restaurant"], "price": d["price"],
            "rating": d["rating"], "distance_km": d["distance_km"],
            "cuisine": d["cuisine"], "source": d["source"],
        } for d in obs["dishes"]], ensure_ascii=False, indent=2), language="json")

    st.write("")
    if st.button("下一步：生成个性化推荐  →", type="primary"):
        goto(4)


# ---------------------------------------------------------------- Step 4
def factor_fig(item: dict, weights: dict) -> go.Figure:
    keys = list(weights)
    vals = [round(weights[k] * item["factors"][k] * 100, 1) for k in keys]
    labels = [recommendation.FACTOR_CN[k] for k in keys]
    fig = go.Figure(go.Bar(
        x=vals, y=labels, orientation="h", marker_color=GREEN,
        text=[f"{v:.1f}" for v in vals], textposition="outside",
        textfont=dict(size=11, color="#3B5747"),
        hovertemplate="%{y} 贡献 %{x:.1f} 分<extra></extra>",
    ))
    fig.update_layout(
        height=210, margin=dict(l=8, r=34, t=4, b=4), plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor="#F0F4F1", zeroline=False,
                   tickfont=dict(size=10.5, color="#9CB3A2")),
        yaxis=dict(autorange="reversed", tickfont=dict(size=11.5, color="#3B5747")),
        bargap=0.4,
    )
    return fig


def dish_card(item: dict, weights: dict, selected: bool) -> bool:
    with st.container(border=True):
        c1, c2 = st.columns([3.2, 1])
        with c1:
            tags = "".join(f'<span class="fm-tag">{t}</span>' for t in item["tags"][:2])
            hml(f"""
            <div style="font-size:15px;font-weight:700;color:#17331F">{item['dish']}</div>
            <div style="font-size:11.5px;color:#8CA396;margin:3px 0 6px 0">
              {item['cuisine']} · ⭐ {item['rating']} · {item['distance_km']} km ·
              预计 {item['eta_min']} 分钟 · {item['restaurant']}</div>
            <div style="font-size:12px;color:#4C6B57">估算 {item['nutrition']['kcal_low']}–{item['nutrition']['kcal_high']} kcal
              · 蛋白 {item['nutrition']['protein']:.0f}g · 纤维 {item['nutrition']['fiber']:.1f}g</div>
            <div style="margin-top:8px">{tags}</div>
            """)
        with c2:
            hml(f"""<div class="fm-score"><div class="fm-score-v">{item['final_score']:.0f}</div>
            <div class="fm-score-k">推荐分</div></div>
            <div style="text-align:center;font-size:14px;font-weight:700;color:#17331F;margin-top:6px">
            {money(item['price'])}</div>""")

        for r in item["reasons"][:3]:
            hml(f'<div class="fm-reason">{r}</div>')

        with st.expander("为什么是它 · 因子拆解"):
            st.plotly_chart(factor_fig(item, weights), width="stretch",
                            config={"displayModeBar": False})
            st.caption(
                f"加权得分 {item['score']:.1f} × (1 − 多样性惩罚 {item['diversity_penalty']:.2f}) "
                f"= {item['final_score']:.1f}；历史偏好项 = 0.90 × U_c × (0.55 + 0.75 × P_c)")

        return st.button("选择这道菜", key=f'sel_{item["dish_id"]}',
                         type="primary" if selected else "secondary", width="stretch")


def step4(conn) -> None:
    rec = current_recs(conn)
    st.markdown('<div class="fm-h2">今日专属推荐</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="fm-lead">从 <b>{rec["total_candidates"]}</b> 道附近餐品中，'
                f'按你的记忆与本轮目标实时排序。预算带 '
                f'<b>¥{rec["budget_min"]:.0f}–{rec["budget_max"]:.0f}</b> 内 {rec["in_band"]} 道，'
                f'超上限被过滤 {rec["filtered_out"]} 道。</div>',
                unsafe_allow_html=True)

    c1, c2 = st.columns([1.7, 1])
    with c1:
        mode_label = st.segmented_control(
            "推荐模式", list(recommendation.MODES.keys()),
            format_func=lambda m: recommendation.MODES[m][0],
            default=st.session_state.rec_mode, label_visibility="collapsed",
        )
        if mode_label:
            st.session_state.rec_mode = mode_label
    with c2:
        lo_now, hi_now = int(st.session_state.budget_range[0]), int(st.session_state.budget_range[1])
        picked = st.slider("预算区间（元）", 10, 80, (lo_now, hi_now), 1)
        if picked != (lo_now, hi_now):
            st.session_state.budget_range = (picked[0], picked[1])
            st.session_state.budget_synced = False

    if (st.session_state.rec_mode != rec["mode"]
            or (not rec["budget_relaxed"]
                and (int(st.session_state.budget_range[0]), int(st.session_state.budget_range[1]))
                != (int(rec["budget_min"]), int(rec["budget_max"])))):
        rec = current_recs(conn)

    w = rec["weights"]
    hml(f"""<div class="fm-note-grey" style="margin-bottom:12px">
      <b>{rec['mode_label']}</b> 权重：
      口味 {w['taste']:.0%} · 历史 {w['history']:.0%} · 评分 {w['rating']:.0%} ·
      距离 {w['distance']:.0%} · 价格 {w['price']:.0%} · 营养 {w['nutrition']:.0%}
      ｜ 切换模式或拖动预算，排序会立即重算，不是静态写死的列表。</div>""")
    hml(budget_band(rec["budget_min"], rec["budget_max"]))
    if rec["budget_relaxed"]:
        hml(f'<div class="fm-note">预算区间内可选餐品过少，已临时放宽上限到 ¥{rec["budget_max"]:.0f}。</div>')

    items = rec["items"]
    if not items:
        hml('<div class="fm-note">当前预算下没有可用餐品，请调高预算。</div>')
        return

    for i in range(0, len(items), 2):
        cols = st.columns(2)
        for j, item in enumerate(items[i:i + 2]):
            with cols[j]:
                clicked = dish_card(item, w, item["dish_id"] == st.session_state.selected_id)
                if clicked:
                    st.session_state.selected_id = item["dish_id"]
                    goto(5)

    st.write("")
    nav1, nav2 = st.columns([1, 1])
    with nav1:
        if st.button("← 返回上一步", width="stretch"):
            goto(3)
    with nav2:
        sel = st.session_state.selected_id
        label = ("下一步：为已选餐品比价  →" if sel
                 else "请先选择一道餐品")
        if st.button(label, type="primary", disabled=not sel, width="stretch"):
            goto(5)


# ---------------------------------------------------------------- Step 5
def step5(conn) -> None:
    rec = current_recs(conn)
    item = recommendation.find_item(rec, st.session_state.selected_id or "")
    if item is None:
        hml('<div class="fm-note">还没有选择餐品，或所选餐品已被新的预算过滤掉。</div>')
        if st.button("← 回到推荐列表"):
            goto(4)
        return

    cmp_res = comparison.compare(item["dish_id"], item)
    st.session_state.cmp = cmp_res

    st.markdown('<div class="fm-h2">三平台同款比价</div>', unsafe_allow_html=True)
    hml(f"""
    <div class="fm-lead">
      <b>{cmp_res['dish']}</b> · {cmp_res['restaurant']} · {cmp_res['spec']} · 数量 {cmp_res['qty']}
      ｜ 同款校验：门店 + 菜品名 + 规格 + 数量一致（{cmp_res['sku']['method']}）</div>
    """)

    quotes = cmp_res["quotes"]
    cols = st.columns(3)
    for col, q in zip(cols, quotes):
        best = q["platform"] == cmp_res["cheapest"]
        with col:
            badge = ('<span class="fm-tag fm-tag-green">最低价</span>' if best else
                     '<span class="fm-tag fm-tag-grey">—</span>')
            hml(f"""
            <div class="fm-quote {'fm-quote-best' if best else ''}">
              <div class="fm-quote-platform"><span class="fm-dot" style="background:{q['color']}"></span>
                {q['platform']} {badge}</div>
              <div class="fm-quote-price"><span>¥</span>{q['payable']:.1f}</div>
              <div class="fm-quote-eta">预计 {q['eta_min']} 分钟送达</div>
              <div class="fm-quote-line">
                <div class="fm-cost">
                  <div><span>商品</span><b>{money(q['item_price'])}</b></div>
                  <div><span>优惠</span><b>−{money(q['discount'])}</b></div>
                  <div><span>配送</span><b>{money(q['delivery_fee'])}</b></div>
                  <div><span>包装</span><b>{money(q['packaging_fee'])}</b></div>
                </div>
                <div class="fm-pay">实付 = {q['formula']} = <b>{money(q['payable'])}</b></div>
              </div>
              <div style="margin-top:8px"><span class="fm-tag {'fm-tag-warm' if q['source'] == 'mock' else 'fm-tag-green'}">
                {q['source_cn']}</span></div>
            </div>
            """)

    st.write("")
    lo_b = float(rec["budget_min"])
    hi_b = float(rec["budget_max"])
    pay = float(cmp_res["cheapest_price"])
    if pay > hi_b:
        verdict_k, verdict_v = "超出预算上限", f"贵 ¥{pay - hi_b:.1f}"
    elif pay < lo_b:
        verdict_k, verdict_v = "低于预算下限", f"省 ¥{lo_b - pay:.1f}"
    else:
        verdict_k, verdict_v = "落在预算区间", f"距上限 ¥{hi_b - pay:.1f}"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        hml(f"""<div class="fm-metric"><div class="fm-metric-label">最低实付</div>
        <div class="fm-metric-value">{cmp_res['cheapest']}<span class="fm-metric-unit"> {money(cmp_res['cheapest_price'])}</span></div>
        <div class="fm-metric-note">较最高报价节省 {money(cmp_res['saving'])}</div></div>""")
    with c2:
        hml(f"""<div class="fm-metric"><div class="fm-metric-label">最快配送</div>
        <div class="fm-metric-value">{cmp_res['fastest']}<span class="fm-metric-unit"> {cmp_res['fastest_eta']} min</span></div>
        <div class="fm-metric-note">价格 {money(next(q['payable'] for q in quotes if q['platform'] == cmp_res['fastest']))}</div></div>""")
    with c3:
        hml(f"""<div class="fm-metric"><div class="fm-metric-label">与预算带的关系</div>
        <div class="fm-metric-value" style="font-size:15px;line-height:1.5">{verdict_k}</div>
        <div class="fm-metric-note">{verdict_v} · 区间 ¥{lo_b:.0f}–{hi_b:.0f}</div></div>""")
    with c4:
        hml(f"""<div class="fm-metric"><div class="fm-metric-label">决策建议</div>
        <div class="fm-metric-value" style="font-size:14px;line-height:1.5">
        {'价格与时效同一平台，无需权衡' if cmp_res['cheapest'] == cmp_res['fastest'] else '省钱选 ' + cmp_res['cheapest'] + '，赶时间选 ' + cmp_res['fastest']}</div>
        <div class="fm-metric-note">用户选择后才触发比价，不打扰浏览</div></div>""")

    st.write("")
    hml(f'<div class="fm-note">{cmp_res["disclaimer"]}<br>{cmp_res["sku"]["note"]}</div>')

    st.write("")
    n1, n2 = st.columns([1, 1])
    with n1:
        if st.button("← 重新选择餐品", width="stretch"):
            goto(4)
    with n2:
        if st.button("选定该方案，进入健康管理  →", type="primary", width="stretch"):
            st.session_state.chosen_platform = cmp_res["cheapest"]
            goto(6)


# ---------------------------------------------------------------- Step 6
def macro_row(label: str, value: float, target: float, unit: str = "g") -> None:
    pct = min(1.0, value / target if target else 0)
    hml(f"""
    <div style="margin-bottom:10px">
      <div style="display:flex;justify-content:space-between;font-size:12.5px;color:#4C6B57">
        <span>{label}</span><span style="color:#17331F;font-weight:600">{value:.0f}<span
        style="color:#9CB3A2;font-weight:400">/{target:.0f} {unit}</span></span></div>
      <div class="fm-progress"><div class="fm-progress-fill" style="width:{pct * 100:.1f}%"></div></div>
    </div>
    """)


def coverage_fig(coverage: dict) -> go.Figure:
    cats = list(coverage.keys())
    vals = [coverage[c] for c in cats]
    colors = [GREEN if v >= 5 else "#4ADE80" if v >= 3 else "#FCD34D" if v >= 1 else "#E5E7EB" for v in vals]
    fig = go.Figure(go.Bar(
        x=vals, y=cats, orientation="h", marker_color=colors,
        text=[f"{v} 天" for v in vals], textposition="outside",
        textfont=dict(size=11.5, color="#3B5747"),
        hovertemplate="%{y}：%{x} 天<extra></extra>",
    ))
    fig.update_layout(
        height=230, margin=dict(l=8, r=42, t=6, b=6), plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(range=[0, 8], dtick=2, gridcolor="#F0F4F1", zeroline=False,
                   tickfont=dict(size=11, color="#9CB3A2")),
        yaxis=dict(autorange="reversed", tickfont=dict(size=12, color="#3B5747")),
        bargap=0.42, showlegend=False,
    )
    return fig


def step6(conn) -> None:
    st.markdown('<div class="fm-h2">我的饮食健康记录</div>', unsafe_allow_html=True)
    sel = st.session_state.selected_id
    cmp_res = st.session_state.cmp
    eaten = conn.execute(
        "SELECT dish, kcal FROM meals WHERE user_id=? AND source='user' AND substr(ts,1,10)=?",
        (memory.USER_ID, date.today().isoformat())).fetchall()

    left, right = st.columns([1.12, 1])
    with left:
        meals = memory.today_meals(conn)
        summary = nutrition.health_summary(meals)
        t = summary["total"]
        cover = memory.category_coverage(conn, 7)

        with st.container(border=True):
            hml(f"""<div style="display:flex;justify-content:space-between;align-items:baseline">
            <div class="fm-h3" style="margin:0">今日已记录</div>
            <div style="font-size:11.5px;color:#9CB3A2">{len(meals)} 条记录 · 参考目标
            {summary['target']['kcal']:.0f} kcal</div></div>
            <div style="margin:10px 0 4px 0;font-size:32px;font-weight:750;color:#17331F">
            {t['kcal']:.0f}<span style="font-size:14px;color:#9CB3A2;font-weight:500"> kcal
            ／ 目标 {summary['target']['kcal']:.0f}</span></div>""")
            macro_row("蛋白质", t["protein"], summary["target"]["protein"])
            macro_row("碳水化合物", t["carb"], summary["target"]["carb"])
            macro_row("脂肪", t["fat"], summary["target"]["fat"])
            macro_row("膳食纤维", t["fiber"], summary["target"]["fiber"])

        st.write("")
        with st.container(border=True):
            hml('<div class="fm-h3">近 7 天食物类别覆盖</div>')
            st.plotly_chart(coverage_fig(cover), width="stretch",
                            config={"displayModeBar": False})
            hml(f'<div class="fm-note-grey"><b>下一餐推荐依据：</b>'
                f'{nutrition.recommendation_note(summary, cover)}</div>')
            st.caption("营养数值为基于食材模板的估算，仅分析已记录饮食，不构成医学或个体营养诊断。")

        if sel and cmp_res:
            st.write("")
            with st.container(border=True):
                hml(f'<div class="fm-h3">确认食用</div>'
                    f'<div style="font-size:12.5px;color:#6B7C72;line-height:1.7">'
                    f'比价结果只是「买了一单」，不等于「吃完了」。确认食用后再记入今日摄入，'
                    f'避免把购买直接等同于实际饮食。</div>')
                st.write("")
                already = any(r["dish"] == cmp_res["dish"] for r in eaten)
                if already:
                    st.success(f"「{cmp_res['dish']}」已记入今日摄入")
                elif st.button(f"确认食用并记入今日：{cmp_res['dish']}", type="primary",
                               width="stretch"):
                    item = recommendation.find_item(current_recs(conn), sel)
                    if item:
                        memory.record_meal(conn, item["dish"], item["cuisine"],
                                           st.session_state.intent["scene"],
                                           item["nutrition"], item["categories"])
                        st.toast(f"已记录 {item['dish']} · {item['nutrition']['kcal']} kcal")
                        st.rerun()
                if eaten:
                    st.caption("今日由本 Demo 记入：" + "、".join(f"{r['dish']}（{r['kcal']:.0f} kcal）"
                                                              for r in eaten))

    with right:
        with st.container(border=True):
            hml('<div class="fm-h3">偏好学习演示 · 贝叶斯更新</div>')
            cuisines = list(memory.CUISINES)
            default_idx = cuisines.index("粤菜") if "粤菜" in cuisines else 0
            deal = st.selectbox("菜系", cuisines, index=default_idx, label_visibility="collapsed")
            pref = memory.get_pref(conn, deal)
            hml(f"""
            <div style="display:flex;gap:10px;align-items:stretch;margin:4px 0 10px 0">
              <div style="flex:1;background:#F7F9F8;border-radius:12px;padding:10px 12px">
                <div style="font-size:11.5px;color:#6B7C72">先验估计</div>
                <div style="font-size:20px;font-weight:700;color:#7A8B80">60.0%</div></div>
              <div style="flex:1;background:#F0FBF3;border:1px solid #D9EFDF;border-radius:12px;padding:10px 12px">
                <div style="font-size:11.5px;color:#6B7C72">当前偏好估计</div>
                <div style="font-size:20px;font-weight:750;color:#15803D">{pref['p'] * 100:.1f}%</div></div>
            </div>
            <div class="fm-note-grey">P = a / (a + b) = {pref['alpha']:.0f} / ({pref['alpha']:.0f}
              + {pref['beta']:.0f}) = <b>{pref['p']:.4f}</b><br>
              正向反馈 {pref['likes']} 次 · 负向反馈 {pref['dislikes']} 次 · 已写入 SQLite</div>
            """)
            b1, b2 = st.columns(2)
            if b1.button("喜欢", width="stretch"):
                fb = memory.record_feedback(conn, deal, cmp_res["dish"] if cmp_res else "未指定", "like")
                st.session_state.last_fb = {"cuisine": deal, **fb}
                st.rerun()
            if b2.button("不喜欢", width="stretch"):
                fb = memory.record_feedback(conn, deal, cmp_res["dish"] if cmp_res else "未指定", "dislike")
                st.session_state.last_fb = {"cuisine": deal, **fb}
                st.rerun()
            if st.button("重置演示数据", width="stretch"):
                memory.reset_demo(conn)
                st.session_state.last_fb = None
                st.session_state.eaten = []
                st.toast("已恢复先验 60% 并清空反馈")
                st.rerun()

        fb = st.session_state.last_fb
        if fb:
            delta = (fb["after"]["p"] - fb["before"]["p"]) * 100
            hml(f"""<div class="fm-note" style="margin-top:10px">
              刚刚的反馈让「{fb['cuisine']}」偏好从 {fb['before']['p'] * 100:.1f}% 变为
              <b>{fb['after']['p'] * 100:.1f}%</b>（{delta:+.1f} pp）。
              下一次推荐会用更新后的 P 重新计算历史偏好项。</div>""")
            if st.button("回看推荐排序的变化  →", type="primary", width="stretch"):
                goto(4)
        elif sel:
            if st.button("回看推荐列表  →", width="stretch"):
                goto(4)

        st.write("")
        with st.container(border=True):
            hml('<div class="fm-h3">反馈记录（SQLite）</div>')
            rows = conn.execute(
                "SELECT ts, cuisine, dish, action, alpha_after, beta_after FROM feedback "
                "WHERE user_id=? ORDER BY id DESC LIMIT 5", (memory.USER_ID,)).fetchall()
            if rows:
                dtable(
                    ["时间", "菜系", "餐品", "反馈", "a", "b", "P"],
                    [[r["ts"][11:19], r["cuisine"], r["dish"],
                      "喜欢" if r["action"] == "like" else "不喜欢",
                      f'{r["alpha_after"]:.0f}', f'{r["beta_after"]:.0f}',
                      f'<b>{r["alpha_after"] / (r["alpha_after"] + r["beta_after"]) * 100:.1f}%</b>']
                     for r in rows],
                    numeric=(4, 5, 6),
                )
            else:
                st.caption("还没有反馈记录。点一下「喜欢」就能看到闭环生效。")

        st.write("")
        with st.container(border=True):
            hml('<div class="fm-h3">今日记录明细</div>')
            meals = memory.today_meals(conn)
            dtable(
                ["时间", "餐次", "餐品", "热量 kcal", "蛋白 g", "碳水 g"],
                [[m["ts"][11:16], m["scene"], m["dish"], f'{m["kcal"]:.0f}',
                  f'{m["protein"]:.0f}', f'{m["carb"]:.0f}'] for m in meals],
                numeric=(3, 4, 5),
            )

    # 闭环与能力边界
    st.write("")
    with st.expander("完整闭环与能力边界（提交说明）"):
        hml("""
        <div class="fm-note-grey" style="margin-bottom:10px">
        <b>闭环：</b>需求理解 → 本地长短期画像 → GUI 感知附近餐品 → 偏好预测 →
        餐品分类与多因子排序 → 营养估算 → 用户选择 → 三平台同款比价 →
        确认食用记入摄入 → 喜欢/不喜欢 → 贝叶斯更新写回 SQLite → 影响下一次推荐。
        </div>""")
        dtable(["能力", "状态", "实现"], [
            ["自然语言意图解析", "真实运行", "规则引擎，可切换 LLM"],
            ["长短期画像 / 重复疲劳", "真实运行", "Python 统计，30 条 Mock 订单"],
            ["推荐排序与模式切换", "真实运行", "多因子加权 + 多样性约束"],
            ["营养估算", "真实运行", "食材克重 × 营养模板"],
            ["三平台实付价计算", "真实运行", "商品价 - 优惠 + 配送 + 包装"],
            ["贝叶斯偏好更新", "真实运行", "SQLite + a/(a+b)"],
            ["GUI 截图解析", "可选真实", "多模态模型；未配置凭据时用预解析样例"],
            ["平台报价 / 商家数据", "Mock", "内置 JSON，界面逐条标注"],
            ["三平台真实 GUI 操作", "未接入", "预留 OrderWise / Open-AutoGLM 接口"],
            ["自动下单", "未开发", "明确不做，避免误操作"],
        ])
        st.caption("Mock 用户 user_id=demo-user-001，与任何真实账号隔离。")

    st.write("")
    n1, n2 = st.columns([1, 1])
    with n1:
        if st.button("← 返回比价", width="stretch"):
            goto(5)
    with n2:
        if st.button("从需求重新开始", type="primary", width="stretch"):
            st.session_state.intent = None
            st.session_state.selected_id = None
            st.session_state.cmp = None
            st.session_state.last_fb = None
            st.session_state.observation = None
            goto(1)


# ---------------------------------------------------------------- 侧边栏
def render_sidebar(conn) -> None:
    with st.sidebar:
        hml('<div class="fm-side-title">演示流程</div>')
        for num, name in STEPS:
            done = num < st.session_state.step
            label = ("✓ " if done else "") + f"{num}. {name}"
            if st.button(label, key=f"nav_{num}", width="stretch",
                         type="primary" if num == st.session_state.step else "secondary",
                         disabled=num > 1 and st.session_state.intent is None):
                goto(num)

        st.divider()
        hml('<div class="fm-side-title">数据来源</div>')
        hml("""
        <div style="margin-bottom:12px">
          <div><span class="fm-tag fm-tag-green" style="margin:0">真实运行</span></div>
          <div style="font-size:11.5px;color:#5C6F63;line-height:1.7;margin-top:5px">
            意图解析 · 画像统计 · 推荐排序 · 营养估算 · 价格计算 · 贝叶斯更新</div></div>
        <div style="margin-bottom:12px">
          <div><span class="fm-tag fm-tag-warm" style="margin:0">Mock 数据</span></div>
          <div style="font-size:11.5px;color:#5C6F63;line-height:1.7;margin-top:5px">
            68 条历史订单 · 36 道附近餐品 · 三平台报价 · 已记录饮食<br>
            美团采集会话（仿真界面 + 预录操作）</div></div>
        <div>
          <div><span class="fm-tag fm-tag-grey" style="margin:0">未接入</span></div>
          <div style="font-size:11.5px;color:#5C6F63;line-height:1.7;margin-top:5px">
            实时真机操作 · 平台真实报价 · 自动下单</div></div>
        """)

        st.divider()
        hml('<div class="fm-side-title">当前状态</div>')
        it = st.session_state.intent
        budget = it["budget_label"] if it else "—（未解析）"
        pref_count = conn.execute("SELECT COUNT(*) FROM feedback WHERE user_id=?",
                                  (memory.USER_ID,)).fetchone()[0]
        hml(f"""
        <div style="font-size:12px;color:#4C6B57;line-height:2">
          模拟用户：demo-user-001<br>
          预算区间：{budget}<br>
          反馈条数：{pref_count} 条<br>
          数据库：foodmind.db（本地）
        </div>""")
        if st.button("重置全部演示数据", width="stretch"):
            memory.reset_demo(conn)
            for k in ("intent", "observation", "selected_id", "cmp", "last_fb"):
                st.session_state[k] = None
            st.session_state.step = 1
            st.toast("演示数据已重置")
            st.rerun()

        st.divider()
        st.caption("FoodMind Demo · 面向评审的可交互原型\n所有模拟数据均已标注，不冒充真实平台能力。")


# ---------------------------------------------------------------- 主入口
def main() -> None:
    init_state()
    conn = get_conn()
    render_header()
    render_stepper()

    step = st.session_state.step
    if st.session_state.get("_last_step") != step:
        scroll_top()
        st.session_state["_last_step"] = step
    if step > 1 and st.session_state.intent is None:
        st.session_state.step = 1
        step = 1

    if step == 1:
        step1(conn)
    elif step == 2:
        step2(conn)
    elif step == 3:
        step3(conn)
    elif step == 4:
        step4(conn)
    elif step == 5:
        step5(conn)
    else:
        step6(conn)

    hml("""
    <div class="fm-foot">
      FoodMind · 基于 OpenClaw 与个人饮食记忆的智能外卖健康管家<br>
      历史订单、附近餐品与平台报价均为明确标注的模拟数据；营养数值为食材模板估算，不构成医学建议。
    </div>
    """)
    render_sidebar(conn)


if __name__ == "__main__":
    main()
