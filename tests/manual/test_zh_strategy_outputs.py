"""Print the Chinese sample output for every built-in strategy.

Run with: pytest tests/manual/test_zh_strategy_outputs.py -s -rxX
"""

import pytest

from sentiflow import SentenceStream
from sentiflow.strategy import STRATEGY_NAMES

TEXT = "boss说：“今天要好好上班。”，明天周末就可以休息了。"
TOKENS = (
    "boss",
    "说",
    "：",
    "“",
    "今天",
    "要",
    "好好",
    "上班",
    "。",
    "”",
    "，",
    "明天",
    "周末",
    "就可以",
    "休息",
    "了",
    "。",
)


@pytest.mark.parametrize("strategy_name", STRATEGY_NAMES)
def test_strategy_output(strategy_name: str) -> None:
    """Feed mixed Chinese/English tokens and print each emitted segment."""

    print(f"\n=== {strategy_name} ===")
    print(f"input: {TEXT!r}")

    stream = SentenceStream(strategy_name)
    outputs: list[str] = []
    try:
        for token in TOKENS:
            outputs.extend(stream.feed(token))
        outputs.extend(stream.flush())
        assert stream.flush() == []
    finally:
        stream.close()

    for index, output in enumerate(outputs, start=1):
        print(f"output[{index}]: {output!r}")
    assert "".join(outputs) == TEXT
