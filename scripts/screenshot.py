"""用 Playwright 逐步截图，验证六个步骤的真实渲染效果。

前置：streamlit run app.py --server.port 8501
运行：python3 scripts/screenshot.py [/tmp/shots]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://localhost:8501"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fm_shots")
OUT.mkdir(parents=True, exist_ok=True)


SCROLL_JS = """
window.scrollTo(0, 0);
document.documentElement.scrollTop = 0;
document.body.scrollTop = 0;
document.querySelectorAll('[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stApp"], section.main, .main')
  .forEach(e => { e.scrollTop = 0; });
"""


def shot(page, name: str) -> None:
    for _ in range(3):  # Streamlit 每步重渲染后可能回填滚动位置，多压几次
        page.evaluate(SCROLL_JS)
        time.sleep(0.45)
    page.screenshot(path=str(OUT / f"{name}.png"))
    print("saved", OUT / f"{name}.png")


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
        page.goto(URL, wait_until="networkidle")
        page.wait_for_selector("text=告诉我今天想吃什么", timeout=60000)
        shot(page, "01_step1")

        page.get_by_role("tab", name="语音输入").click()
        time.sleep(1.2)
        shot(page, "01b_step1_voice")
        page.get_by_role("tab", name="键盘输入").click()
        time.sleep(0.8)

        page.get_by_role("button", name="解析需求").click()
        page.wait_for_selector("text=Agent 意图解析结果", timeout=30000)
        shot(page, "02_step1_parsed")

        page.get_by_role("button", name="下一步：查看我的饮食记忆").click()
        page.wait_for_selector("text=我的饮食记忆", timeout=30000)
        shot(page, "03_step2")

        page.get_by_role("button", name="下一步：让 Agent 感知附近餐品").click()
        page.wait_for_selector("text=GUI 环境感知", timeout=30000)
        shot(page, "04_step3")

        page.get_by_role("radio", name="伴随感知").click()
        page.wait_for_selector("text=读屏事件流", timeout=30000)
        time.sleep(1.2)
        shot(page, "04b_step3_ambient")
        page.get_by_role("radio", name="主动感知").click()
        time.sleep(0.8)

        page.get_by_role("button", name="下一步：生成个性化推荐").click()
        page.wait_for_selector("text=今日专属推荐", timeout=30000)
        shot(page, "05_step4")

        page.get_by_text("营养优先", exact=True).first.click()
        time.sleep(1.2)
        shot(page, "05b_step4_nutrition")

        page.get_by_role("button", name="选择这道菜").first.click()
        page.wait_for_selector("text=三平台同款比价", timeout=30000)
        shot(page, "06_step5")

        page.get_by_role("button", name="选定该方案，进入健康管理").click()
        page.wait_for_selector("text=我的饮食健康记录", timeout=30000)
        shot(page, "07_step6")

        page.get_by_role("button", name="喜欢", exact=True).click()
        time.sleep(1.5)
        shot(page, "08_step6_feedback")

        page.get_by_role("button", name="回看推荐排序的变化").click()
        page.wait_for_selector("text=今日专属推荐", timeout=30000)
        shot(page, "09_after_feedback_recs")

        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
