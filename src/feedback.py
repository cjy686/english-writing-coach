"""反馈生成与报告导出逻辑。"""
from __future__ import annotations

import json
import re
from typing import Any, Dict

from .llm_client import LLMClient
from .prompts import SYSTEM_PROMPT, build_user_prompt
from .rubrics import RUBRIC_CONTEXT


def _extract_json(text: str) -> Dict[str, Any]:
    """容错解析：去掉可能的代码围栏后再解析 JSON。"""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.S)
        if match:
            return json.loads(match.group(0))
        raise ValueError("模型未返回合法 JSON，请重试或检查模型是否支持 JSON 模式。")


def analyze(essay: str, rubric_name: str, client: LLMClient, focus: str = "") -> Dict[str, Any]:
    if not essay.strip():
        raise ValueError("作文内容不能为空。")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(essay, rubric_name, RUBRIC_CONTEXT[rubric_name], focus),
        },
    ]
    result = _extract_json(client.chat(messages, json_mode=client.config.is_live))
    result.setdefault("dimensions", [])
    result.setdefault("issue_sentences", [])
    result.setdefault("ai_tone_hints", [])
    result.setdefault("revision_checklist", [])
    result["_demo"] = bool(result.get("_demo")) or not client.config.is_live
    return result


def word_count(essay: str) -> int:
    return len(re.findall(r"[A-Za-z]+(?:['-][A-Za-z]+)*", essay))


def to_markdown(essay: str, rubric_name: str, result: Dict[str, Any]) -> str:
    lines = [
        "# 英语写作过程性反馈报告",
        "",
        f"- 评分量表：{rubric_name}",
        f"- 英文词数：{word_count(essay)}",
        f"- 模式：{'离线演示（未接入大模型）' if result.get('_demo') else '大模型实时反馈'}",
        "",
        "## 总体评语",
        result.get("overall_comment", ""),
        f"\n参考等级：{result.get('estimated_band', '')}",
        "",
        "## 分项评价",
        "| 维度 | 分值/等级 | 反馈 |",
        "| --- | --- | --- |",
    ]
    for d in result.get("dimensions", []):
        lines.append(f"| {d.get('name', '')} | {d.get('score', '')} | {d.get('comment', '')} |")
    lines += ["", "## 问题句与引导式修改"]
    for i, s in enumerate(result.get("issue_sentences", []), 1):
        lines += [
            f"### {i}. {s.get('sentence', '')}",
            f"- 问题：{s.get('problem', '')}",
            f"- 自查提问：{s.get('socratic_question', '')}",
            f"- 修改方向：{s.get('direction', '')}",
            "",
        ]
    if result.get("ai_tone_hints"):
        lines += ["## 表达自然度提示"] + [f"- {h}" for h in result["ai_tone_hints"]] + [""]
    if result.get("revision_checklist"):
        lines += ["## 修改自查清单"] + [f"- [ ] {c}" for c in result["revision_checklist"]] + [""]
    lines += [
        "> 说明：本报告为过程性辅导参考，不代替教师批改，也不提供整篇代写。",
    ]
    return "\n".join(lines)
