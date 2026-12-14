"""English entry point for the live DeepSeek integration example."""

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

DEFAULT_QUERY = "Happy Friday! Give me a short encouragement."
DEFAULT_SYSTEM_PROMPT = "You are a helpful assistant."


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Demonstrate streaming sentence segmentation with DeepSeek"
    )
    parser.add_argument(
        "query",
        nargs="?",
        default=DEFAULT_QUERY,
        help="Question to send to DeepSeek",
    )
    args = parser.parse_args(argv)

    try:
        load_local_env()
        config = DeepSeekConfig.from_env(default_system_prompt=DEFAULT_SYSTEM_PROMPT)
        for streaming in (False, True):
            mode = "Streaming" if streaming else "Non-streaming"
            print("=" * 60)
            print(f"[{mode}] query: {args.query}")
            result = run_chat(
                config,
                args.query,
                stream=streaming,
                on_sentence=lambda sentence: print(f"    [emit] {sentence}"),
            )
            print(f"[{mode}] id: {result.request_id}")
            if result.usage is not None:
                print(f"[{mode}] usage: {result.usage}")
            print(f"[{mode}] reply: {result.reply}")
            print(f"[{mode}] emitted {len(result.delivered)} sentences")
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    except (OpenAIError, RuntimeError, ValueError) as exc:
        print(f"DeepSeek request failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
