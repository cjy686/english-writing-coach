"""AI 英语写作过程性反馈助手 —— Streamlit 主程序。"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from src.feedback import analyze, to_markdown, word_count
from src.llm_client import LLMClient, LLMConfig, PRESETS
from src.rubrics import RUBRICS

st.set_page_config(page_title="AI 英语写作过程性反馈助手", page_icon="✍️", layout="wide")

with open(Path(__file__).parent / "data" / "sample_essay.txt", encoding="utf-8") as f:
    SAMPLE_ESSAY = f.read()

st.title("✍️ AI 英语写作过程性反馈助手")
st.caption("不代写、给方向 —— 依据评分量表的分项诊断与引导式修改建议")

with st.sidebar:
    st.header("⚙️ 模型设置")
    preset = st.selectbox("服务商预设", list(PRESETS.keys()))
    default_url, default_model = PRESETS[preset]
    base_url = st.text_input("Base URL", value=st.session_state.get("base_url", default_url))
    model = st.text_input("模型名称", value=st.session_state.get("model", default_model))
    api_key = st.text_input("API Key", type="password", help="留空则进入离线演示模式")
    st.session_state["base_url"], st.session_state["model"] = base_url, model
    st.info("未填 API Key 时自动使用离线演示数据，可完整体验界面与流程。")
    st.header("📐 反馈设置")
    rubric_name = st.selectbox("评分量表", list(RUBRICS.keys()))
    focus = st.text_input("特别关注的方面（可选）", placeholder="如：衔接词、论点展开、冠词用法")

col1, col2 = st.columns([1.2, 1])
with col1:
    st.subheader("📝 输入作文")
    if st.button("载入示例作文"):
        st.session_state["essay"] = SAMPLE_ESSAY
    essay = st.text_area(
        "粘贴英文作文",
        value=st.session_state.get("essay", ""),
        height=340,
        placeholder="Paste your English essay here...",
        key="essay",
    )
    st.caption(f"英文词数：{word_count(essay)}")
    run = st.button("开始过程性反馈", type="primary", use_container_width=True)

with col2:
    st.subheader("📊 反馈结果")
    if run:
        client = LLMClient(
            LLMConfig(base_url=base_url, api_key=api_key, model=model)
        )
        try:
            with st.spinner("正在依据量表生成反馈…"):
                result = analyze(essay, rubric_name, client, focus)
            st.session_state["result"] = result
            st.session_state["essay_used"] = essay
            st.session_state["rubric_used"] = rubric_name
        except Exception as e:
            st.error(str(e))
    result = st.session_state.get("result")
    if result:
        if result.get("_demo"):
            st.warning("当前为离线演示模式（未接入大模型）。配置 API Key 后将生成真实反馈。")
        st.markdown("**总体评语**")
        st.write(result.get("overall_comment", ""))
        st.caption(result.get("estimated_band", ""))
        st.markdown("**分项评价**")
        for d in result.get("dimensions", []):
            with st.expander(f"{d.get('name', '')} · {d.get('score', '')}"):
                st.write(d.get("comment", ""))
        st.markdown("**问题句与引导式修改**")
        for s in result.get("issue_sentences", []):
            st.info(f"原句：{s.get('sentence', '')}")
            st.write(f"- 问题：{s.get('problem', '')}")
            st.write(f"- 自查提问：{s.get('socratic_question', '')}")
            st.write(f"- 修改方向：{s.get('direction', '')}")
        if result.get("ai_tone_hints"):
            st.markdown("**表达自然度提示**")
            for h in result["ai_tone_hints"]:
                st.write(f"- {h}")
        if result.get("revision_checklist"):
            st.markdown("**修改自查清单**")
            for c in result["revision_checklist"]:
                st.checkbox(c)
        report = to_markdown(
            st.session_state.get("essay_used", essay),
            st.session_state.get("rubric_used", rubric_name),
            result,
        )
        st.download_button("导出反馈报告 (.md)", report, file_name="writing_feedback.md")
    else:
        st.info("输入作文并点击「开始过程性反馈」。")

st.caption("⚠️ 本工具提供辅导参考，不替代教师批改，也不提供整篇代写。")
