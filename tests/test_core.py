"""基础单元测试：无需 API Key 即可运行。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.feedback import analyze, to_markdown, word_count
from src.llm_client import LLMClient, LLMConfig
from src.rubrics import RUBRICS


def test_word_count():
    assert word_count("Hello, world! Don't stop.") == 4


def test_demo_analysis():
    client = LLMClient(LLMConfig(api_key=""))
    res = analyze("Nowadays, more and more people...", list(RUBRICS)[0], client)
    assert res["_demo"] is True
    assert len(res["dimensions"]) >= 1
    md = to_markdown("Nowadays, more and more people...", list(RUBRICS)[0], res)
    assert "英语写作过程性反馈报告" in md


if __name__ == "__main__":
    test_word_count()
    test_demo_analysis()
    print("ALL TESTS PASSED")
