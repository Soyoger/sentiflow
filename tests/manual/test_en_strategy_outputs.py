"""Print the English sample output for every built-in strategy.

Run with: pytest tests/manual/test_en_strategy_outputs.py -s -rxX
"""

import pytest

from sentiflow import SentenceStream
from sentiflow.strategy import STRATEGY_NAMES

TEXT = "Today is busy: the meeting is at 10 a.m., and the deadline is 5 p.m."
TOKENS = (
    "Today",
    " is",
    " busy",
    ":",
    " the",
    " meeting",
    " is",
    " at",
    " 10",
    " a",
    ".m",
    ".",
    ",",
    " and",
    " the",
    " deadline",
    " is",
    " 5",
    " p",
    ".m",
    ".",
)


@pytest.mark.parametrize("strategy_name", STRATEGY_NAMES)
def test_strategy_output(strategy_name: str) -> None:
    """Feed abbreviation-splitting tokens and print each emitted segment."""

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
