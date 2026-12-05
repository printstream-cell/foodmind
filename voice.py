"""Step 1 · 语音输入：录音 → 文本。

两条路径，界面会明确标注走的是哪一条：
  real   已配置 ASR 端点（FOODMIND_ASR_KEY / OPENAI_API_KEY）→ 调用 /audio/transcriptions 真实转写
  preset 未配置凭据 → 使用随项目附带的预置语音与已知转写文本，仅用于演示交互链路
"""
from __future__ import annotations

import json
import os
import urllib.request
import uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
PRESET_AUDIO = BASE / "assets" / "voice" / "query_demo.wav"
PRESET_TEXT = "今天中午不知道吃什么，预算三十到四十之间，最近吃了太多辣的，想清淡一点，营养均衡一些。"


def asr_available() -> bool:
    return bool(os.environ.get("FOODMIND_ASR_KEY") or os.environ.get("OPENAI_API_KEY"))


def preset() -> dict:
    return {
        "ok": True,
        "source": "preset",
        "label": "预置语音 · 已知转写",
        "text": PRESET_TEXT,
        "audio": str(PRESET_AUDIO),
        "note": "这段音频由本地语音合成生成，转写文本即原始句子。它只演示「说 → 解析」的交互，"
                "不代表本机具备实时语音识别能力。",
    }


def transcribe(data: bytes, filename: str = "audio.wav", mime: str = "audio/wav") -> dict:
    """调用 OpenAI 兼容的 /audio/transcriptions 接口。"""
    key = os.environ.get("FOODMIND_ASR_KEY") or os.environ.get("OPENAI_API_KEY")
    if not key:
        return {"ok": False, "source": "none", "error": "未配置语音识别凭据",
                "hint": "设置 FOODMIND_ASR_KEY 或 OPENAI_API_KEY 后即可真实转写录音"}
    base = os.environ.get("FOODMIND_ASR_BASE", os.environ.get("FOODMIND_LLM_BASE", "https://api.openai.com/v1")).rstrip("/")
    model = os.environ.get("FOODMIND_ASR_MODEL", "whisper-1")

    boundary = "----foodmind" + uuid.uuid4().hex
    parts: list[bytes] = []
    for name, value in (("model", model), ("language", "zh"), ("response_format", "json")):
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
        )
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode() + data + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    body = b"".join(parts)

    req = urllib.request.Request(
        f"{base}/audio/transcriptions", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                 "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode())
        text = (payload.get("text") or "").strip()
        if not text:
            return {"ok": False, "source": "real", "error": "转写结果为空"}
        return {"ok": True, "source": "real", "label": "本地录音 · 真实转写", "text": text,
                "model": model, "note": f"由 {model} 转写，语言 zh"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "source": "real", "error": f"转写失败：{exc}"}
