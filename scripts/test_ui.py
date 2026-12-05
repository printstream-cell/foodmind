"""用 Streamlit AppTest 无头走完六个步骤，捕获运行时异常。

运行: python3 scripts/test_ui.py
"""
from __future__ import annotations

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from streamlit.testing.v1 import AppTest  # noqa: E402


def label_of(b) -> str:
    return getattr(b, "label", "") or ""


def click(at: AppTest, label_contains: str) -> bool:
    for b in at.button:
        if label_contains in label_of(b):
            b.click().run()
            return True
    return False


def main() -> int:
    at = AppTest.from_file(str(BASE / "app.py"), default_timeout=90)
    at.run()
    print("step1 exception:", [str(e.value)[:200] for e in at.exception])
    assert not at.exception, at.exception

    ok = click(at, "解析需求")
    print("解析需求 clicked:", ok, "| step =", at.session_state["step"],
          "| intent =", at.session_state["intent"])
    it0 = at.session_state["intent"]
    assert ok and (it0["budget_min"], it0["budget_max"]) == (30, 40), it0
    assert at.session_state["budget_range"] == (30, 40), at.session_state["budget_range"]

    # 逐步骤：直接设置 step 后重跑，避免依赖按钮文案
    for step in (2, 3, 4, 5, 6):
        at.session_state["step"] = step
        at.run()
        errs = [str(e.value)[:300] for e in at.exception]
        print(f"step{step} exception: {errs}")
        assert not errs, errs

    # Step 4 需要选中一道餐品才能进 Step 5
    at.session_state["step"] = 4
    at.run()
    sel = None
    for b in at.button:
        if "选择这道菜" in label_of(b):
            sel = b
            break
    assert sel is not None, "Step4 未渲染选择按钮"
    sel.click().run()
    print("选中餐品 → step", at.session_state["step"], "|", at.session_state["selected_id"])
    assert at.session_state["step"] == 5
    assert not at.exception

    # Step 5 比价结果
    cmpres = at.session_state["cmp"]
    print("比价:", [(q["platform"], q["payable"]) for q in cmpres["quotes"]],
          "| 最低", cmpres["cheapest"], cmpres["cheapest_price"])
    assert len(cmpres["quotes"]) == 3

    # Step 6 反馈
    at.session_state["step"] = 6
    at.run()
    assert not at.exception, at.exception
    liked = click(at, "喜欢")
    print("点击喜欢:", liked, "| 最新反馈:", (at.session_state["last_fb"] or {}).get("after"))
    assert liked and at.session_state["last_fb"]["after"]["p"] > 0.6

    # 回看推荐：反馈后分数应变化
    at.session_state["step"] = 4
    at.run()
    assert not at.exception, at.exception

    # 预算区间调整 + 模式切换
    at.session_state["rec_mode"] = "cheap"
    at.session_state["budget_range"] = (20, 26)
    at.run()
    assert not at.exception, at.exception
    cheap = [b for b in at.button if "选择这道菜" in label_of(b)]
    print("预算区间 (20,26) 下候选数:", len(cheap))
    assert len(cheap) >= 1

    print("\nUI 全流程通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
