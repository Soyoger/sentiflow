"""Behavioral tests for the streaming split engine."""

import pytest

from sentiflow import (
    MarkdownStream,
    SentenceStream,
    Strategy,
    StreamErrorStateError,
    StreamMode,
    Window,
    WindowMode,
    WindowStrategy,
    sentences,
    strategies,
)
from sentiflow.engine import StreamingSplitEngine
from sentiflow.formats import MarkdownFormatParser, PlainFormatParser


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_default_punctuation_and_confirmed_period() -> None:
    stream = SentenceStream()
    assert stream.feed("One, two.") == ["One,"]
    assert stream.feed(" Three!") == [" two."]
    assert stream.flush() == [" Three!"]


def test_period_waits_for_following_context() -> None:
    stream = SentenceStream()
    assert stream.feed("One.") == []
    assert stream.feed(" Two.") == ["One."]
    assert stream.flush() == [" Two."]


def test_confirmed_boundary_keeps_closers_and_trailing_punctuation() -> None:
    stream = SentenceStream()
    assert stream.feed("boss说：“今天要好好上班。") == ["boss说："]
    assert stream.feed("”") == []
    assert stream.feed("，") == []
    assert stream.feed("明天") == ["“今天要好好上班。”，"]
    assert stream.flush() == ["明天"]


def test_first_fast_uses_rich_first_and_final_rest_punctuation() -> None:
    stream = SentenceStream("first_fast")
    assert stream.feed("First, second. Third, fourth!") == [
        "First,",
        " second.",
    ]
    assert stream.flush() == [" Third, fourth!"]


def test_first_fast_capped_respects_minimum_and_rest_limit() -> None:
    stream = SentenceStream("first_fast_capped")
    assert stream.feed("Hi, hello world. Next sentence.") == ["Hi, hello world."]
    assert stream.flush() == [" Next sentence."]

    long_text = "Start. abcdefghij klmnopqrst uvwxyzabcd efghijklmn"
    outputs = list(sentences([long_text], strategy="first_fast_capped"))
    assert "".join(outputs) == long_text
    assert outputs[0] == "Start."
    assert all(len(output) <= 30 for output in outputs[1:])


def test_abbreviations_and_numbers_are_not_boundaries() -> None:
    text = "Mr. Smith measured pi as 3.14."
    outputs = list(sentences([text], strategy="standard_markdown"))
    assert outputs == [text]

    text_with_time = "Meet at 10 a.m. and leave at 5 p.m."
    assert list(sentences([text_with_time], strategy="standard_markdown")) == [text_with_time]


def test_window_chars_cuts_directly_at_threshold() -> None:
    stream = SentenceStream("window_chars")
    text = "abcdefghijklmnopqrstuvwxyz12345"
    assert stream.feed(text) == [text[:30]]
    assert stream.flush() == [text[30:]]


def test_window_direct_keeps_orphan_punctuation_with_next_text() -> None:
    stream = SentenceStream("window_chars")
    assert stream.feed("a" * 30) == ["a" * 30]
    assert stream.feed(".") == []
    assert stream.feed("Next") == []
    assert stream.flush() == [".Next"]


def test_window_chars_ignores_punctuation() -> None:
    stream = SentenceStream("window_chars")
    text = "一二三，四五六。七八九，" * 4
    outputs = stream.feed(text) + stream.flush()
    assert [len(item) for item in outputs] == [30, 18]
    assert "".join(outputs) == text


def test_window_strategy_can_opt_back_into_punctuation() -> None:
    strategy = strategies.window_chars.replace(
        first_terminators=frozenset("。"),
        rest_terminators=frozenset("。"),
    )
    stream = SentenceStream(strategy)
    assert stream.feed("第一句。第二句") == ["第一句。"]
    assert stream.flush() == ["第二句"]


def test_window_tokens_defaults_to_feed_count() -> None:
    stream = SentenceStream("window_tokens")
    assert [stream.feed("x") for _ in range(19)] == [[]] * 19
    assert stream.feed("x") == ["x" * 20]
    assert stream.flush() == []


def test_window_tokens_with_content_counter_is_chunk_independent() -> None:
    strategy = WindowStrategy(Window(tokens=10), name="content_tokens")
    whole = list(sentences(["abcdefghij"], strategy=strategy, token_counter=len))
    split = list(
        sentences(
            ["abc", "def", "ghij"],
            strategy=strategy,
            token_counter=len,
        )
    )
    assert whole == split == ["abcdefghij"]


def test_regular_timeout_uses_idle_time() -> None:
    clock = FakeClock()
    engine = StreamingSplitEngine(
        Strategy(timeout=1.0),
        PlainFormatParser(),
        clock=clock,
    )
    assert engine.feed("hello") == []
    clock.now = 0.5
    assert engine.flush_due() == []
    clock.now = 1.1
    assert engine.flush_due() == ["hello"]
    assert engine.flush_due() == []


@pytest.mark.parametrize("dimension", ["max_wait", "timeout"])
def test_window_time_dimensions_emit_due_text(dimension: str) -> None:
    clock = FakeClock()
    window = Window(**{dimension: 1.0})
    engine = StreamingSplitEngine(
        WindowStrategy(window),
        PlainFormatParser(),
        clock=clock,
    )
    assert engine.feed("hello") == []
    clock.now = 1.1
    assert engine.flush_due() == ["hello"]


def test_window_all_waits_for_every_dimension() -> None:
    clock = FakeClock()
    engine = StreamingSplitEngine(
        WindowStrategy(Window(chars=5, max_wait=1.0, mode=WindowMode.ALL)),
        PlainFormatParser(),
        clock=clock,
    )
    assert engine.feed("abc") == []
    clock.now = 2.0
    assert engine.flush_due() == []
    assert engine.feed("de") == ["abcde"]


def test_hard_limit_and_flush_conserve_text() -> None:
    text = "hello world"
    stream = SentenceStream(hard_limit=5)
    outputs = stream.feed(text)
    outputs += stream.flush()
    assert outputs == ["hello", " worl", "d"]
    assert "".join(outputs) == text
    # A nearest whitespace cut must never push a segment past hard_limit.
    assert all(len(segment) <= 5 for segment in outputs)
    assert stream.flush() == []


def test_markdown_atomic_fence_is_not_split() -> None:
    stream = MarkdownStream(hard_limit=5)
    assert stream.feed("```\nprint('.')\n") == []
    assert stream.feed("```\n") == ["```\nprint('.')\n```\n"]
    assert stream.flush() == []


def test_inline_triple_backticks_do_not_stall_the_stream() -> None:
    # ```code``` on a line is inline code, not an unclosed fence; treating it as
    # a fence used to buffer every later sentence forever.
    text = "Intro. ```code``` tail. Another sentence."
    stream = MarkdownStream()
    outputs = stream.feed("Intro. ```code``` tail.")
    outputs += stream.feed(" Another sentence.")
    outputs += stream.flush()
    assert "".join(outputs) == text
    assert len(outputs) > 1


def test_open_fence_reports_no_timeout_to_avoid_busy_polling() -> None:
    stream = MarkdownStream("tts")
    stream.feed("```python\ncode")
    assert stream.buffered_chars > 0
    assert stream.next_timeout is None


def test_markdown_stripping_and_list_merging() -> None:
    assert list(sentences(["**Hello**, world."], format="markdown")) == [
        "Hello,",
        " world.",
    ]
    stream = MarkdownStream(mode=StreamMode.BLOCK)
    assert stream.feed("- first\n\n- second\n\n") == ["first\n\n", "second\n\n"]
    assert stream.flush() == []


def test_block_mode_emits_complete_table_rows() -> None:
    stream = MarkdownStream(mode=StreamMode.BLOCK)
    rows = stream.feed("| Name | Note |\n| Bob | Hi. |\n")
    assert rows == ["| Name | Note |\n", "| Bob | Hi. |\n"]
    assert stream.flush() == []


def test_block_mode_emits_blocks_not_sentence_fragments() -> None:
    stream = MarkdownStream(mode=StreamMode.BLOCK)
    outputs = stream.feed("# Title. Sub\ncontent here. more\n\npara2")
    outputs += stream.flush()
    assert outputs == ["Title. Sub\n", "content here. more\n\n", "para2"]


def test_html_block_is_not_sentence_split() -> None:
    text = "<div>\nHello. World. Again.\n</div>\n\nnext"
    stream = MarkdownStream()
    outputs = stream.feed(text)
    outputs += stream.flush()
    assert outputs == [text]


def test_ordered_list_marker_stays_with_first_sentence() -> None:
    stream = SentenceStream("standard_markdown")
    outputs = stream.feed("1. first item. second item.\n")
    outputs += stream.flush()
    assert "1." not in outputs
    assert outputs[0].startswith("1. first item.")


def test_token_counter_errors_move_stream_to_error_state() -> None:
    def broken_counter(text: str) -> int:
        raise RuntimeError("counter failed")

    stream = SentenceStream("window_tokens", token_counter=broken_counter)
    with pytest.raises(RuntimeError, match="counter failed"):
        stream.feed("text")
    with pytest.raises(StreamErrorStateError):
        stream.feed("text")
    stream.reset()
    assert stream.state.value == "empty"


def test_markdown_parser_compacts_with_engine() -> None:
    parser = MarkdownFormatParser()
    engine = StreamingSplitEngine("default", parser, markdown=True)
    assert engine.feed("`code`.") == []
    assert engine.feed(" Next") == ["`code`."]
    assert engine.buffered_chars == len(" Next")
    assert engine.flush() == [" Next"]
