"""Chinese entry point for the live DeepSeek integration example."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from openai import OpenAIError

if __package__:
    from ._deepseek_chat import (
        ConfigurationError,
        DeepSeekConfig,
        load_local_env,
        run_chat,
    )
else:
    from _deepseek_chat import (  # type: ignore[import-not-found,no-redef]
        ConfigurationError,
        DeepSeekConfig,
        load_local_env,
        run_chat,
    )

DEFAULT_QUERY = "好开心，又到周五了。"
DEFAULT_SYSTEM_PROMPT = "你是一个乐于助人的中文助手。"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="使用 DeepSeek 和 SentiFlow 演示流式句子切分")
    parser.add_argument("query", nargs="?", default=DEFAULT_QUERY, help="要发送给 DeepSeek 的问题")
    args = parser.parse_args(argv)

    try:
        load_local_env()
        config = DeepSeekConfig.from_env(default_system_prompt=DEFAULT_SYSTEM_PROMPT)
        for streaming in (False, True):
            mode = "流式" if streaming else "非流式"
            print("=" * 60)
            print(f"[{mode}] query: {args.query}")
            result = run_chat(
                config,
                args.query,
                stream=streaming,
                on_sentence=lambda sentence: print(f"    [下发] {sentence}"),
            )
            print(f"[{mode}] id: {result.request_id}")
            if result.usage is not None:
                print(f"[{mode}] usage: {result.usage}")
            print(f"[{mode}] reply: {result.reply}")
            print(f"[{mode}] 共下发 {len(result.delivered)} 句")
    except ConfigurationError as exc:
        print(f"配置错误：{exc}", file=sys.stderr)
        return 2
    except (OpenAIError, RuntimeError, ValueError) as exc:
        print(f"DeepSeek 调用失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
