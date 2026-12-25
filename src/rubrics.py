"""评分量表与反馈维度定义（可按需扩展）。"""

RUBRICS = {
    "CET-4/6 作文": {
        "dimensions": ["内容与切题", "结构与衔接", "语言准确性", "词汇与表达"],
        "scale": "15 分制 / 百分制参考",
        "focus": "切题、连贯、语言错误密度、表达得体性",
    },
    "IELTS Writing Task 2": {
        "dimensions": ["Task Response", "Coherence & Cohesion", "Lexical Resource", "Grammatical Range & Accuracy"],
        "scale": "Band 0–9",
        "focus": "立场明确、论证充分、逻辑衔接、词汇与句式多样性",
    },
    "英语专业四级/八级 (TEM)": {
        "dimensions": ["内容完整性", "篇章组织", "语言准确度", "语体与得体性"],
        "scale": "100 分制",
        "focus": "论证深度、语域恰当、表达地道",
    },
    "新课标高中英语书面表达": {
        "dimensions": ["内容要点", "语言运用", "篇章结构", "交际得体"],
        "scale": "25 分制",
        "focus": "覆盖全部要点、语言准确、符合交际情境与文化得体",
    },
}

RUBRIC_CONTEXT = {
    k: f"评分标准：{v['scale']}；维度：{'、'.join(v['dimensions'])}；重点：{v['focus']}"
    for k, v in RUBRICS.items()
}
