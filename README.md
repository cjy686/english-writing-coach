# AI 英语写作过程性反馈助手 (English Writing Coach)

> 不代写、给方向 —— 一个基于大语言模型、以评分量表为依据的英语写作过程性反馈工具。

## 一、项目简介

面向中学生、大学生及英语写作学习者。学生粘贴英文作文后，工具依据所选评分量表（CET-4/6、IELTS、TEM、新课标书面表达）输出**分项评价、问题句定位、苏格拉底式自查提问、表达自然度提示与修改自查清单**。

与"一键改写/代写"类工具不同，本项目刻意**只给方向与提问，不生成整篇改写稿**，把修改权交还给学生，契合形成性评价（formative assessment）与学术诚信要求。

## 二、立项依据与社会需求

- **教育数字化**：《教育强国建设规划纲要（2024—2035年）》提出推进教育数字化、因材施教；写作反馈是英语教学中最耗时的环节之一，LLM 可承担初筛与分项诊断，减轻教师负担。
- **新文科交叉**：外语能力与提示词工程、RAG、结构化输出等技术的结合，对应"语言能力＋数字技术"复合型人才培养。
- **学术诚信与 AIGC 治理**：高校普遍关注 AI 代写问题。本工具以"过程性引导"替代"代写"，并显式提示模板化、机器感较重的表达，回应"提升写作质量而非替代写作"的现实需求。

## 三、核心设计

| 模块 | 实现 |
| --- | --- |
| 量表锚定 | `src/rubrics.py` 定义多套评分维度，注入系统/用户提示，抑制空泛评价 |
| 结构化 Prompt | `src/prompts.py` 明确 6 条教学原则 + 严格 JSON 输出 schema |
| LLM 客户端 | `src/llm_client.py` 兼容 OpenAI Chat Completions 协议，支持 OpenAI/DeepSeek/通义/智谱/Ollama |
| 离线演示 | 未配置 API Key 时返回结构化样例，保证无网络/无密钥也可答辩演示 |
| 报告导出 | `src/feedback.py` 一键导出 Markdown 反馈报告 |

## 四、安装与运行

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export LLM_API_KEY="your-api-key"                    # 可选；不设置则进入离线演示模式
export LLM_BASE_URL="https://api.openai.com/v1"      # 可选，按服务商调整
export LLM_MODEL="gpt-4o-mini"                       # 可选
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。也可在左侧边栏直接填写服务商预设、Base URL、模型与 API Key。

## 五、目录结构

```
english-writing-coach/
├── app.py                   # Streamlit 界面
├── src/
│   ├── llm_client.py        # OpenAI 兼容客户端 + 离线演示
│   ├── rubrics.py           # 评分量表定义
│   ├── prompts.py           # 结构化 Prompt 模板
│   └── feedback.py          # 反馈解析与报告导出
├── data/sample_essay.txt    # 示例作文
├── tests/test_core.py       # 基础单元测试
├── requirements.txt
└── README.md
```

## 六、实现边界

- 工具输出为**辅导参考**，不替代教师批改，最终结果需人工复核。
- 默认不提供整句或整篇改写，避免助长代写；如需更强译写辅助应由教师另行设定。
- 作文文本仅发送至用户自行配置的模型服务，本项目不另设服务器收集或留存用户数据。

## License

MIT
