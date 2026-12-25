"""统一的 LLM 客户端：兼容 OpenAI Chat Completions API。

支持 OpenAI / DeepSeek / 通义千问 / 智谱 / Ollama 等任意 OpenAI 兼容端点，
并内置"离线演示模式"，在未配置 API Key 时仍可用规则化示例跑通完整流程，
方便课程答辩与无网络环境演示。
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class LLMConfig:
    base_url: str = field(
        default_factory=lambda: os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    )
    api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", ""))
    model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "gpt-4o-mini"))
    temperature: float = 0.3
    timeout: int = 90

    @property
    def is_live(self) -> bool:
        return bool(self.api_key.strip())


PRESETS = {
    "OpenAI": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "DeepSeek": ("https://api.deepseek.com/v1", "deepseek-chat"),
    "通义千问 DashScope": ("https://dashscope.aliyuncs.com/compatible-mode/v1", "qwen-plus"),
    "智谱 GLM": ("https://open.bigmodel.cn/api/paas/v4", "glm-4-flash"),
    "Ollama 本地": ("http://localhost:11434/v1", "qwen2.5:7b"),
}


class LLMClient:
    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig()

    def chat(self, messages: List[Dict[str, str]], json_mode: bool = False) -> str:
        if not self.config.is_live:
            return self._demo_response(messages)
        url = self.config.base_url.rstrip("/") + "/chat/completions"
        payload: Dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"LLM 请求失败（HTTP {e.code}）：{detail[:300]}") from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"无法连接 LLM 服务：{e.reason}") from e

    @staticmethod
    def _demo_response(messages: List[Dict[str, str]]) -> str:
        """离线演示：返回结构化样例，保证无 Key 时也能体验界面与流程。"""
        user_text = messages[-1]["content"] if messages else ""
        sample = {
            "overall_comment": "（离线演示模式）文章观点清楚，但部分句式较模板化，建议增加具体例证并调整衔接方式。",
            "estimated_band": "中等偏上",
            "dimensions": [
                {"name": "内容与立意", "score": 7, "comment": "主题切合，论点可再具体化，建议补充个人经历或数据支撑。"},
                {"name": "结构与衔接", "score": 6.5, "comment": "段落完整，但连接词使用较单一，可尝试更自然的逻辑承接。"},
                {"name": "语言准确性", "score": 7, "comment": "语法整体正确，注意冠词与介词搭配。"},
                {"name": "词汇与表达", "score": 6.5, "comment": "存在模板化表达，建议替换为更贴合语境的措辞。"},
            ],
            "issue_sentences": [
                {
                    "sentence": "Nowadays, more and more people are paying attention to this issue.",
                    "problem": "高频套话，信息量低，且 'more and more' 略显重复。",
                    "socratic_question": "能否用一个具体的场景或数据来替代这句泛泛的开场？",
                    "direction": "以真实现象切入，而非套用万能开头。",
                }
            ],
            "ai_tone_hints": ["'Nowadays, more and more...' 属典型模板化开头，建议改写以体现个人表达。"],
            "revision_checklist": [
                "是否用具体例子替换了笼统表述？",
                "每段是否只有一个中心句？",
                "是否通读并检查了冠词、时态与复数？",
            ],
            "_demo": True,
            "_source_hint": user_text[:60],
        }
        return json.dumps(sample, ensure_ascii=False)
