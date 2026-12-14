# 使用指南

[English](../en/guides.md) | [简体中文](README.md)

## 1. 流式模型

SentiFlow 提供四个流类和两个迭代器包装函数。

| API | 输入 | 输出方式 |
| --- | --- | --- |
| `SentenceStream` | 同步纯文本分块 | 推模式 |
| `AsyncSentenceStream` | 异步纯文本分块 | 推模式 |
| `MarkdownStream` | 同步 Markdown 分块 | 推模式 |
| `AsyncMarkdownStream` | 异步 Markdown 分块 | 推模式 |
| `sentences()` | 同步可迭代对象 | 拉模式 |
| `asentences()` | 异步可迭代对象 | 拉模式 |

### 推模式

当应用需要控制分块到达、调度或背压时，使用推模式。

```python
from sentiflow import SentenceStream

stream = SentenceStream("default")

for chunk in chunks:
    for sentence in stream.feed(chunk):
        handle(sentence)

for sentence in stream.flush():
    handle(sentence)

stream.close()
```

### 拉模式

当输入已经是可迭代对象或异步可迭代对象时，使用拉模式。

```python
from sentiflow import StreamFormat, sentences

for sentence in sentences(
    chunks,
    format=StreamFormat.PLAIN,
    strategy="standard",
):
    handle(sentence)
```

包装函数在正常结束、异常或提前退出时都会关闭内部流。

### 异步推模式

```python
from sentiflow import AsyncSentenceStream

stream = AsyncSentenceStream("first_fast")

async for chunk in chunks:
    for sentence in await stream.feed(chunk):
        await handle(sentence)

for sentence in await stream.flush():
    await handle(sentence)

await stream.aclose()
```

## 2. Markdown

`MarkdownStream` 和 `AsyncMarkdownStream` 默认使用 `standard_markdown`。

Markdown 解析先保护原子块，再执行句子策略：

| 结构 | 目标行为 |
| --- | --- |
| 围栏代码块 | 作为完整块输出 |
| 行内代码 | 反引号内部不切分 |
| 表格 | 按完整行或完整表输出，不吐半行 |
| 标题、引用 | 行内允许按句切，块边界也输出 |
| 列表项 | 序号与首句合并 |
| HTML 块 | 作为原子块保留，直到空行 |
| 未知 Markdown | 降级为普通文本，不丢字 |

解析器覆盖实用的 Markdown 子集，不承诺完整 CommonMark。未闭合围栏、畸形表格和未知结构必须安全降级。

### 句子模式与块模式

- `StreamMode.SENTENCE`：按句子输出，同时遵守原子块边界。
- `StreamMode.BLOCK`：按段落、标题、列表项、表格、围栏等块输出。

```python
from sentiflow import MarkdownStream, StreamMode

stream = MarkdownStream(
    "standard_markdown",
    mode=StreamMode.BLOCK,
)
```

## 3. 时间与窗口

两类时间语义刻意分开：

| 概念 | 起点 | 用途 |
| --- | --- | --- |
| `Window.max_wait` | 缓冲首次非空 | 限制最长等待 |
| `Window.timeout` | 最后一次 `feed()` | 刷新空闲残句 |
| `Strategy.timeout` | 最后一次 `feed()` | 常规策略的空闲超时 |

### 同步时间驱动

同步流没有后台计时器。需要由调用方在合适时机调用 `flush_due()`。

```python
from sentiflow import SentenceStream

stream = SentenceStream("window_time")

for chunk in chunks:
    for sentence in stream.feed(chunk):
        handle(sentence)
    for sentence in stream.flush_due():
        handle(sentence)

for sentence in stream.flush():
    handle(sentence)
```

### token 窗口

未注入自定义计数器时，一次 `feed()` 计为一个 token。它适合控制节奏，但结果受分块边界影响。

需要模型 token 语义或分块无关结果时，注入按内容计数的函数。

```python
from sentiflow import SentenceStream


def count_tokens(text: str) -> int:
    return len(text.split())


stream = SentenceStream("window_tokens", token_counter=count_tokens)
```

### 直接切与就近切

- `WindowCut.DIRECT`：按配置下标直接切，确定性高、成本低，但可能截断单词、数字或 URL。
- `WindowCut.NEAREST`：优先选择附近标点或空白，找不到再硬切。

```python
from sentiflow import SentenceStream, WindowCut, strategies

nearest = strategies.window_chars.replace(window_cut=WindowCut.NEAREST)
stream = SentenceStream(nearest)
```

窗口策略不带标点，标点不会触发切分，`NEAREST` 会退化为空白边界，再退化为硬切。需要语义边界时显式加回标点：

```python
marked = strategies.window_chars.replace(
    first_terminators=frozenset("。！？.!?"),
    rest_terminators=frozenset("。！？.!?"),
    window_cut=WindowCut.NEAREST,
)
```

## 4. 生命周期

| 方法 | 用途 |
| --- | --- |
| `feed(chunk)` | 追加一个字符串并返回已完成片段 |
| `flush()` | 输出剩余缓冲并复位 |
| `flush_due()` | 检查时间阈值，不关闭流 |
| `reset()` | 清空打开状态的流，用于恢复或复用 |
| `close()` / `aclose()` | 关闭流，之后创建新实例 |

`close()` 不会隐式调用 `flush()`。需要保留剩余文本时，先调用 `flush()`。

## 5. 错误与恢复

| 错误 | 含义 | 处理 |
| --- | --- | --- |
| `StrategyNotFoundError` | 未知预设名 | 使用有效名称或传入策略对象 |
| `InvalidStrategyError` | 策略字段非法 | 修正构造参数 |
| `InvalidWindowError` | 窗口配置非法 | 至少配置一个有效维度 |
| `StreamClosedError` | 关闭后继续操作 | 创建新流 |
| `StreamErrorStateError` | 错误态继续操作 | 调用 `reset()` 或 `close()` |
| `EngineNotImplementedError` | 自定义引擎集成中的可选操作不可用 | 检查自定义引擎实现 |
| `TypeError` | `feed()` 收到非字符串 | 传入 `str` |

`token_counter` 等用户组件应为纯函数。组件抛错后，应将流视为状态未知，复位后再使用。

## 6. 并发约束

- 流实例不是线程安全的。
- 不要在并发请求间共享同一个实例。
- 不要对同一个异步实例并发调用 `feed()`。
- 策略和窗口对象不可变，可以共享。
- 迭代器是单消费者模型。

## 7. 生产接入清单

- 所有完成路径都调用 `flush()`。
- 同步时间策略要调用 `flush_due()`。
- token 窗口使用按内容计数的 `token_counter`。
- 每个请求或会话使用独立流实例。
- 根据内存预算设置 `hard_limit`。
- Markdown 原子块可能临时超过普通缓冲上界。
- 取消时不要吞掉 `CancelledError`。
- 使用真实分块源和下游组件补充集成测试。

## 8. 性能

当前实现在每次 `feed()` 后重新扫描待处理缓冲：

- 普通文本受 `hard_limit`、`rest_max_length` 或窗口维度约束，单次 `feed()` 开销在实践中有界。
- 未闭合原子块（围栏、HTML 块）缓冲直到闭合或 `flush()`；单次开销随块增长。
- 增量扫描是可能的未来优化，不是当前保证。

细节见[设计说明 §11](design.md#11-性能特征)。
