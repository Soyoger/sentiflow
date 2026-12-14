# 参考手册

[English](../en/reference.md) | [简体中文](README.md)

本页定义公开 API 契约。安装方式与最小可运行示例见[快速开始](quickstart.md)。

## 1. 公开 API

### 流类

```python
class SentenceStream:
    def __init__(
        self,
        strategy: StrategyRef = "default",
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
    ) -> None: ...

    @property
    def strategy(self) -> Strategy | WindowStrategy: ...

    @property
    def state(self) -> StreamState: ...

    @property
    def mode(self) -> StreamMode: ...

    @property
    def hard_limit(self) -> int: ...

    @property
    def buffered_chars(self) -> int: ...

    def feed(self, chunk: str) -> list[str]: ...
    def flush(self) -> list[str]: ...
    def flush_due(self) -> list[str]: ...
    def reset(self) -> None: ...
    def close(self) -> None: ...
```

`MarkdownStream` 签名相同，默认 `strategy="standard_markdown"`。

```python
class AsyncSentenceStream:
    def __init__(
        self,
        strategy: StrategyRef = "default",
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
    ) -> None: ...

    async def feed(self, chunk: str) -> list[str]: ...
    async def flush(self) -> list[str]: ...
    async def flush_due(self) -> list[str]: ...
    async def aclose(self) -> None: ...
    def reset(self) -> None: ...
    def close(self) -> None: ...
```

`AsyncMarkdownStream` 签名相同，默认 `strategy="standard_markdown"`。

### 迭代器包装

```python
def sentences(
    chunks: Iterable[str],
    *,
    format: StreamFormat = StreamFormat.PLAIN,
    strategy: StrategyRef | None = None,
    mode: StreamMode = StreamMode.SENTENCE,
    hard_limit: int = 4096,
    token_counter: TokenCounter | None = None,
) -> Iterator[str]: ...


async def asentences(
    chunks: AsyncIterable[str],
    *,
    format: StreamFormat = StreamFormat.PLAIN,
    strategy: StrategyRef | None = None,
    mode: StreamMode = StreamMode.SENTENCE,
    hard_limit: int = 4096,
    token_counter: TokenCounter | None = None,
) -> AsyncIterator[str]: ...
```

默认策略：

| 格式 | 默认策略 |
| --- | --- |
| `StreamFormat.PLAIN` | `default` |
| `StreamFormat.MARKDOWN` | `standard_markdown` |

### 策略解析

```python
StrategyRef = str | Strategy | WindowStrategy

def resolve_strategy(strategy: StrategyRef) -> Strategy | WindowStrategy: ...
```

- 字符串解析为十档内置预设之一。
- 策略对象原样返回。
- 未知名称抛出 `StrategyNotFoundError`。
- `strategies.get(name)` 用于查询预设。

## 2. 策略模型

### `Window`

```python
@dataclass(frozen=True)
class Window:
    chars: int | None = None
    tokens: int | None = None
    max_wait: float | None = None
    timeout: float | None = None
    mode: WindowMode = WindowMode.ANY
```

| 字段 | 类型 | 默认值 | 约束 |
| --- | --- | --- | --- |
| `chars` | `int \| None` | `None` | 设置时为正整数 |
| `tokens` | `int \| None` | `None` | 设置时为正整数 |
| `max_wait` | `float \| None` | `None` | 设置时为有限正数 |
| `timeout` | `float \| None` | `None` | 设置时为有限正数 |
| `mode` | `WindowMode` | `WindowMode.ANY` | `any` 或 `all` |

至少配置一个维度。`Window.dimensions` 按 `chars`、`tokens`、`max_wait`、`timeout` 的稳定顺序返回已配置维度。

### `Strategy`

```python
@dataclass(frozen=True)
class Strategy:
    name: str = "custom"
    first_terminators: frozenset[str] = DEFAULT_TERMINATORS
    rest_terminators: frozenset[str] = DEFAULT_TERMINATORS
    first_min_length: int = 0
    rest_max_length: int | None = None
    timeout: float | None = None
    abbreviations: frozenset[str] = frozenset()
    protect_numbers: bool = True
    closers: frozenset[str] = DEFAULT_CLOSERS
    strip_markdown: bool = False
    merge_list_markers: bool = False
    preserve_code: bool = True
    timing: Timing = Timing.CONFIRMED
```

`Strategy` 不包含 `window` 或 `window_cut`。

### `WindowStrategy`

```python
@dataclass(frozen=True)
class WindowStrategy:
    window: Window
    name: str = "custom_window"
    first_terminators: frozenset[str] = frozenset()
    rest_terminators: frozenset[str] = frozenset()
    first_min_length: int = 0
    abbreviations: frozenset[str] = frozenset()
    protect_numbers: bool = True
    closers: frozenset[str] = DEFAULT_CLOSERS
    strip_markdown: bool = False
    merge_list_markers: bool = False
    preserve_code: bool = True
    timing: Timing = Timing.CONFIRMED
    window_cut: WindowCut = WindowCut.DIRECT
```

`WindowStrategy` 不包含 `rest_max_length` 或顶层 `timeout`。空闲时间使用 `Window(timeout=...)`。

标点集默认为空，窗口策略只按阈值切分，不会因标点提前切。需要标点提前切分时，用 `replace()` 显式传入标点。

### 文本处理开关

`strip_markdown`、`merge_list_markers`、`preserve_code` 只在 Markdown 流（`MarkdownStream` / `AsyncMarkdownStream`）且 `strip_markdown=True` 时生效，纯文本流忽略这三个开关。`merge_list_markers` 与 `preserve_code` 是清理的子选项，控制去除 Markdown 语法时列表标记与代码块的处理方式。清理会去除语法字符，因此启用后文本守恒不再成立。

### 不可变替换

两个策略类都提供：

```python
def replace(self, **changes: object) -> Strategy: ...
def replace(self, **changes: object) -> WindowStrategy: ...
```

`replace()` 会校验新值并返回新对象。

## 3. 内置策略

### 常规策略

| 名称 | 首句标点 | 后续标点 | `first_min_length` | `rest_max_length` | `timeout` | `timing` | 文本处理 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | 中英六类标点 | 中英六类标点 | 0 | `None` | `None` | `confirmed` | 无 |
| `standard` | 六类 + 多语言句末 | 六类 + 多语言句末 | 0 | `None` | `None` | `confirmed` | 无 |
| `standard_markdown` | 同 `standard` | 同 `standard` | 0 | `None` | `None` | `confirmed` | 剥离强调、合并列表、缩写豁免 |
| `first_fast` | 六类标点 | `。？！.!?` | 0 | `None` | `None` | `confirmed` | 无 |
| `first_fast_capped` | 六类标点 | `。？！.!?` | 4 | 30 | `None` | `confirmed` | 无 |
| `tts` | 六类标点 | `。？！.!?` | 4 | 30 | 0.5 | `eager` | 剥离强调、不保留代码块 |

六类默认标点为 `，` `。` `？` `！` `：` `；` 和 `,` `.` `?` `!` `:` `;`。

### 窗口策略

| 名称 | Window | `window_cut` | `timing` |
| --- | --- | --- | --- |
| `window_chars` | `Window(chars=30)` | `direct` | `confirmed` |
| `window_tokens` | `Window(tokens=20)` | `direct` | `confirmed` |
| `window_time` | `Window(max_wait=0.1)` | `direct` | `confirmed` |
| `window_hybrid` | `Window(chars=30, tokens=20, max_wait=1.0, mode="any")` | `direct` | `confirmed` |

窗口策略不带标点，只有阈值触发切分；窗口条件满足时强制切分。需要标点提前切分时，用 `replace()` 显式传入标点。

## 4. 切点选择

### `direct`

直接输出 `buffer[:limit]`，不搜索标点、空白或受保护原子文本。

适合确定性上界和处理成本优先于语义完整性的场景。

### `nearest`

在 `buffer[:limit]` 内按以下顺序选择切点：

1. 最近标点及右收尾符。
2. 当限制点落在单词或数字内部时，退到空白或 token 边界。
3. 在限制点硬切。

对于数字、URL 和版本号，`nearest` 最多将阈值放宽两次，每次 25%，且不超过 `hard_limit`。

没有标点集时，`nearest` 退化为空白边界，再退化为硬切。

常规 `Strategy.rest_max_length` 固定使用 `nearest` 语义。

## 5. 枚举

### `Timing`

| 值 | 含义 |
| --- | --- |
| `confirmed` | 必要时结合后续上下文确认边界 |
| `eager` | 句末标点出现后立即尝试输出 |

### `WindowCut`

| 值 | 含义 |
| --- | --- |
| `direct` | 按计算下标直接切 |
| `nearest` | 优先选择附近语义边界 |

### `WindowMode`

| 值 | 含义 |
| --- | --- |
| `any` | 任一已配置维度满足即触发 |
| `all` | 所有已配置维度均满足才触发 |

### `StreamFormat`

| 值 | 含义 |
| --- | --- |
| `plain` | 纯文本 |
| `markdown` | Markdown |

### `StreamMode`

| 值 | 含义 |
| --- | --- |
| `sentence` | 按句子片段输出 |
| `block` | 按块输出 |

### `StreamState`

| 值 | 含义 |
| --- | --- |
| `empty` | 无缓冲 |
| `buffering` | 正在缓冲 |
| `closed` | 已永久关闭 |
| `error` | 需要 `reset()` 或 `close()` 恢复 |

## 6. 异常

```text
SentiFlowError
├── StrategyNotFoundError (ValueError)
├── InvalidStrategyError (ValueError)
├── InvalidWindowError (ValueError)
├── LanguageNotFoundError (ValueError)
├── InvalidLanguageError (ValueError)
├── FormatNotFoundError (ValueError)
├── StreamClosedError (RuntimeError)
├── StreamErrorStateError (RuntimeError)
└── EngineNotImplementedError (NotImplementedError)
```

| 异常 | 触发条件 |
| --- | --- |
| `StrategyNotFoundError` | 未知内置策略名 |
| `InvalidStrategyError` | 策略字段非法 |
| `InvalidWindowError` | 窗口字段非法 |
| `LanguageNotFoundError` | 未知语言编码 |
| `InvalidLanguageError` | 语言配置非法或重复 |
| `FormatNotFoundError` | 格式没有对应解析器工厂 |
| `StreamClosedError` | 关闭后继续操作 |
| `StreamErrorStateError` | 错误态继续操作 |
| `EngineNotImplementedError` | 自定义引擎集成中的可选操作不可用；内置引擎已实现全部公开操作 |
| `TypeError` | 非字符串输入或回调非法 |

## 7. 扩展 API

```python
class LanguageProfile:
    code: str
    terminators: frozenset[str]
    sentence_final: frozenset[str]
    closers: frozenset[str]
    abbreviations: frozenset[str] = frozenset()


class LanguageRegistry:
    def register(self, profile: LanguageProfile) -> None: ...
    def get(self, code: str) -> LanguageProfile: ...
    def combine(self, *codes: str) -> LanguageProfile: ...


class FormatRegistry:
    def register(self, format_value: StreamFormat | str, factory: FormatParserFactory) -> None: ...
    def create(self, format_value: StreamFormat | str) -> FormatParser: ...
```

示例与扩展边界见[扩展指南](extending.md)。
