# 快速开始

[English](../en/quickstart.md) | [简体中文](README.md)

## 安装

```bash
python -m pip install --no-cache-dir --index-url https://pypi.org/simple sentiflow
```

固定使用官方索引并跳过 pip 缓存，即使配置的镜像尚未同步新版本也能装到。

要求 Python 3.10 或更高版本。如需从源码安装：

```bash
git clone https://github.com/Soyoger/sentiflow.git
cd sentiflow
pip install -e .
```

## 选择流类型

| 输入 | 同步 | 异步 |
| --- | --- | --- |
| 纯文本 | `SentenceStream` | `AsyncSentenceStream` |
| Markdown | `MarkdownStream` | `AsyncMarkdownStream` |
| 迭代器包装 | `sentences()` | `asentences()` |

## 同步纯文本

```python
from sentiflow import SentenceStream

stream = SentenceStream("default")

for token in ["今天", "天气", "很好", "，", "我们", "出去", "走", "走吧", "。"]:
    for sentence in stream.feed(token):
        print(sentence)

for sentence in stream.flush():
    print(sentence)
```

`feed()` 返回已完成片段。输入结束时必须调用 `flush()`。

## 异步纯文本

```python
from sentiflow import AsyncSentenceStream

stream = AsyncSentenceStream("first_fast")

async for token in llm_client.stream(prompt):
    for sentence in await stream.feed(token):
        await tts.speak(sentence)

for sentence in await stream.flush():
    await tts.speak(sentence)

await stream.aclose()
```

## 包装迭代器

```python
from sentiflow import sentences

for sentence in sentences(llm_client.stream(prompt), strategy="tts"):
    print(sentence)
```

```python
from sentiflow import asentences

async for sentence in asentences(llm_client.stream(prompt), strategy="first_fast"):
    await tts.speak(sentence)
```

## 接入真实大模型

SentiFlow 本身不依赖大模型 SDK。下面的可选示例使用 `openai` 连接 OpenAI-compatible 接口：

```bash
python -m pip install openai
```

```python
import os

from openai import OpenAI
from sentiflow import sentences

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL"),
)


def text_deltas():
    with client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": "Say hello in two short sentences."}],
        stream=True,
    ) as response:
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


for sentence in sentences(text_deltas(), strategy="first_fast"):
    print(sentence)

client.close()
```

使用 DeepSeek 时，在上面的示例中设置 `OPENAI_API_KEY`、`OPENAI_BASE_URL=https://api.deepseek.com` 和 `OPENAI_MODEL=deepseek-chat`。仓库还在 `examples/en/` 与 `examples/zh/` 下提供了按需运行的英文与中文 DeepSeek 脚本，它们读取的是 `DEEPSEEK_*` 变量（见 [`.env.example`](../../.env.example)），详见[参与贡献](../../CONTRIBUTING_ZH.md#测试目录)。

## 选择策略

SentiFlow 当前定义 10 档预设：6 档常规策略和 4 档窗口策略。

```python
from sentiflow import MarkdownStream, SentenceStream

SentenceStream("default")
SentenceStream("standard")
MarkdownStream("standard_markdown")
SentenceStream("first_fast")
SentenceStream("first_fast_capped")
SentenceStream("tts")

SentenceStream("window_chars")
SentenceStream("window_tokens", token_counter=count_tokens)
SentenceStream("window_time")
SentenceStream("window_hybrid")
```

| 策略 | 使用场景 |
| --- | --- |
| `default` | 通用标点切分 |
| `standard` | 多语言句末标点 |
| `standard_markdown` | Markdown 渲染 |
| `first_fast` | 首句延迟优先 |
| `first_fast_capped` | 首句快，后续长度有界 |
| `tts` | 语音合成 |
| `window_chars` | 字符上界 |
| `window_tokens` | token 上界 |
| `window_time` | 累计时间上界 |
| `window_hybrid` | 组合上界 |

窗口策略不带标点：不看标点，只在阈值满足时切分。

准确默认值见[参考手册 → 内置策略](reference.md#3-内置策略)。

## 自定义策略

```python
from sentiflow import SentenceStream, Strategy

custom = Strategy(
    name="support",
    first_terminators=frozenset("，。？！：；,.?!:;"),
    rest_terminators=frozenset("。！？.!?"),
    first_min_length=4,
    rest_max_length=80,
    timeout=0.8,
)

stream = SentenceStream(custom)
```

窗口策略、语言包和格式解析器扩展见[扩展指南](extending.md)。

## 下一步

- [使用指南](guides.md)：流式模式、Markdown、时间、生命周期和生产接入。
- [参考手册](reference.md)：公开 API、策略、窗口、枚举和异常。
- [扩展指南](extending.md)：自定义与扩展点。
- [设计说明](design.md)：架构和决策记录。
