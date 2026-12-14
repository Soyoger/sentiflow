# 设计说明

[English](../en/design.md) | [简体中文](README.md)

本页解释 SentiFlow 的设计原因。准确签名和默认值见[参考手册](reference.md)。

## 1. 目标

SentiFlow 将 LLM 流式 token 规整为句子或块，供 UI、TTS、翻译等下游使用。

1. 纯文本与 Markdown 分开处理。
2. 同步与异步 API 共享同一套语义。
3. 切分规则数据化、可替换。
4. 默认支持中文和英文，包括混排。
5. 运行时尽量不引入第三方依赖。
6. 保持文本守恒（启用 Markdown 清理时除外），不撤回已输出内容。

## 2. 非目标

- 语义或主题分块。
- 分词与词性分析。
- 在核心包内实现框架专用管道。
- 完整 CommonMark 解析。
- HTML 清洗或内容审核。
- 1.0 不做自动语言识别。

## 3. 架构

```text
chunk → FormatParser → BoundaryScanner → Strategy → Emitter
```

| 层 | 职责 |
| --- | --- |
| 流门面 | 输入校验（只接受 `str`）、调度、生命周期 |
| 格式解析器 | 维护 plain/Markdown 状态和原子块 |
| 边界扫描器 | 只找候选边界，不做裁决 |
| 策略 | 决定切分、等待、合并或强制切 |
| Emitter | 保证文本守恒、去重和缓冲压缩 |

### 源码结构

```text
src/sentiflow/
├── engine/          # 引擎协议与内部模型
├── formats/         # 格式解析器与注册表
├── languages/       # 语言配置与注册表
├── strategies/      # 策略模型、预设、校验与解析
├── streams/         # 同步/异步门面与迭代器包装
├── enums.py
├── errors.py
└── __init__.py      # 稳定公开 API
```

`lang.py`、`strategy.py`、`window.py` 只做兼容导出。

### 依赖规则

- `strategies` 不依赖 `streams`。
- `formats` 不依赖具体策略。
- `languages` 只提供不可变数据和注册能力。
- 核心包不依赖 LLM 框架或 SDK。
- `openai` 和 `python-dotenv` 仅作为开发依赖，供 DeepSeek 真实调用集成示例使用。

## 4. 核心不变量

| 不变量 | 含义 |
| --- | --- |
| 文本守恒 | 未启用 `strip_markdown` 时 `"".join(outputs) == "".join(inputs)`；清理会按设计去除 Markdown 语法 |
| 不回退 | 已输出文本不修改、不撤回 |
| flush 幂等 | 重复 `flush()` 不产生重复输出 |
| 普通文本有界 | 普通缓冲遵守配置上限 |
| 原子块例外 | Markdown 原子块可临时超限 |

分块无关是有条件的：

| 配置 | 是否分块无关 |
| --- | --- |
| 字符规则 | 是 |
| 内容型 `token_counter` 且无时间维度 | 是 |
| 默认 feed 计数 token 窗口 | 否 |
| `max_wait` 或 `timeout` | 否 |
| Markdown 原子块 | 受块完整性约束 |

## 5. 两段式切分

`first_fast` 家族优化首次输出延迟，同时保持后续段的语义完整。`default` 与 `standard` 全程使用同一套标点。

- 首段：丰富标点和可选最小长度。
- 后续（仅 `first_fast` 家族）：句末标点加长度上界。
- `flush()` 复位后，下一轮重新应用首段规则。

这是与“全流使用同一套规则”的切分器之间的主要行为差异。

## 6. 两类策略与内置预设

### 常规 `Strategy`

使用标点、`rest_max_length` 和顶层 `timeout`，不包含 `window`。

### `WindowStrategy`

使用显式 `Window` 和 `window_cut`，不包含 `rest_max_length` 或顶层 `timeout`。

标点集默认为空，只按阈值切分；标点需要通过 `replace()` 显式开启。

这种划分避免常规策略携带无意义的 `window=None`，让常规 API 更小。

### 十档内置预设

`strategies` 恰好提供十档预设：六档常规 `Strategy`，四档 `WindowStrategy`。每档预设都是不可变实例，用 `replace()` 派生变体不会修改预设本身。名称通过 `strategies.get(name)` 解析，未知名称抛 `StrategyNotFoundError`。

| 预设 | 家族 | 切分依据 | 上界 |
| --- | --- | --- | --- |
| `default` | 常规 | 中英标点 | 仅 `hard_limit` |
| `standard` | 常规 | 中英标点加多语言标点 | 仅 `hard_limit` |
| `standard_markdown` | 常规 | 同 `standard` | 仅 `hard_limit` |
| `first_fast` | 常规 | 首段丰富标点，后续仅句末标点 | 仅 `hard_limit` |
| `first_fast_capped` | 常规 | 同 `first_fast` | `first_min_length=4`、`rest_max_length=30` |
| `tts` | 常规 | 同 `first_fast_capped`，eager | `first_min_length=4`、`rest_max_length=30`、`timeout=0.5` |
| `window_chars` | 窗口 | 仅阈值 | `chars=30` |
| `window_tokens` | 窗口 | 仅阈值 | `tokens=20` |
| `window_time` | 窗口 | 仅阈值 | `max_wait=0.1` |
| `window_hybrid` | 窗口 | 仅阈值 | `chars=30`、`tokens=20`、`max_wait=1.0` |

### 共用规则集

| 名称 | 字符 | 来源 |
| --- | --- | --- |
| `DEFAULT_TERMINATORS` | `，。？！：；,.?!:;` | `zh` 与 `en` 语言配置的并集 |
| `SENTENCE_FINAL_TERMINATORS` | `。？！.!?` | 同一批语言配置的句末标点 |
| `MULTILINGUAL_TERMINATORS` | `｡؟۔।॥።։។။།` | 尚无内置语言配置的书写系统的句末标点 |
| `DEFAULT_CLOSERS` | `”’）》」』】` 与 `"')]}` | 同一批语言配置的收尾符 |

所有配置了标点集的预设共用以下边界规则：

- 边界会吸收该标点，以及紧随其后的标点和收尾符。
- `.` 后面紧跟字母或数字时不是边界；缩写或 URL 内部的 `.` 也不是边界。
- 启用 `protect_numbers` 时，夹在两个数字之间的 `,` 或 `.` 不是边界。
- 行首的有序列表标记（`1.` 或 `1)`）不是边界。
- `confirmed` 时序下，位于缓冲末尾的句末标点暂不算确定边界；`eager` 会立即输出。
- `flush()` 是唯一可以忽略所有上限和原子块的路径，并会复位首段状态。

### 十档预设的共用默认值

| 字段 | 默认值 | 含义 |
| --- | --- | --- |
| `protect_numbers` | `True` | 数字之间的 `,` 或 `.` 不会被切开 |
| `closers` | `DEFAULT_CLOSERS` | 收尾引号和括号与它闭合的片段保持在一起 |
| `abbreviations` | `frozenset()` | 除非预设显式开启，否则不豁免缩写 |
| `strip_markdown` | `False` | 保留 Markdown 语法 |
| `merge_list_markers` | `False` | 列表标记可能单独成为一段 |
| `preserve_code` | `True` | 围栏代码块和行内代码保持原子性 |
| `timing` | `Timing.CONFIRMED` | 句末标点等待后续上下文 |

`hard_limit`（默认 4096）对所有预设生效，包括没有其他上限的预设。`strip_markdown`、`merge_list_markers`、`preserve_code` 只在 Markdown 流上生效。

### 常规预设

#### `default`

```python
default = Strategy(name="default")
```

- 首段和后续段都用 `DEFAULT_TERMINATORS`，全流同一套规则。
- 没有 `first_min_length`、`rest_max_length`、`timeout`：只有 `hard_limit` 能强制切分。
- 片段长度完全由标点决定，随输入变化。
- 适用于一套统一标点规则就够用的场景。

#### `standard`

```python
standard = Strategy(
    name="standard",
    first_terminators=DEFAULT_TERMINATORS | MULTILINGUAL_TERMINATORS,
    rest_terminators=DEFAULT_TERMINATORS | MULTILINGUAL_TERMINATORS,
)
```

- 在两个阶段都追加 10 个来自尚无内置语言配置的书写系统的句末标点。
- 没有这些标点时，这类文字没有候选边界，只能等到 `hard_limit` 或 `flush()`。
- 其余与 `default` 相同：没有长度或时间上界。
- 适用于中英与其他文字混排的多语言流。

#### `standard_markdown`

```python
standard_markdown = standard.replace(
    name="standard_markdown",
    abbreviations=EN_PROFILE.abbreviations,
    strip_markdown=True,
    merge_list_markers=True,
)
```

- 标点集与 `standard` 相同，额外加入英文缩写表，因此 `dr.`、`e.g.`、`u.s.` 不会触发切分。
- `strip_markdown=True` 会去除输出文本中的 Markdown 语法，这是文本守恒的既定例外。
- `merge_list_markers=True` 会去掉列表标记但保留缩进，标记不会单独成段。
- `preserve_code=True` 在清理语法的同时保留围栏代码块和行内代码。
- 适用于以纯文本渲染的 Markdown 模型输出。

#### `first_fast`

```python
first_fast = Strategy(name="first_fast", rest_terminators=SENTENCE_FINAL_TERMINATORS)
```

- 首段使用 `DEFAULT_TERMINATORS`，第一个逗号或冒号就能放出开头文本。
- 后续段只用 `。？！.!?`，保持语义完整。
- 没有长度或时间上界；`flush()` 之后下一轮重新应用首段规则。
- 适用于首字延迟比早期粒度更重要的场景。

#### `first_fast_capped`

```python
first_fast_capped = first_fast.replace(
    name="first_fast_capped",
    first_min_length=4,
    rest_max_length=30,
)
```

- `first_min_length=4` 要求首个边界落在偏移 4 或之后，避免一两个字符的开场单独输出。
- `rest_max_length=30` 在后续段缓冲超过 30 字符时强制切分；首段不受影响。
- 强制切分固定使用 `nearest`：先标点，再空白，最后硬切。数字、版本号和 URL 最多可把偏移外推两次，每次 25%。
- 适用于字幕和语音场景，长段无标点文本仍需有界。

#### `tts`

```python
tts = first_fast_capped.replace(
    name="tts",
    strip_markdown=True,
    preserve_code=False,
    timeout=0.5,
    timing=Timing.EAGER,
)
```

- 继承 `first_min_length=4`、`rest_max_length=30` 和两段式标点。
- `timing=EAGER` 在看到已配置标点时立即输出，不等后续上下文；下一个 token 才到的收尾引号会落到后一段。
- `timeout=0.5` 在半秒没有新输入时放出待处理文本，放出时仍通过 `nearest` 优先标点。
- `strip_markdown=True` 配合 `preserve_code=False`，Markdown 语法和代码内容都会被去除，因为语音不该朗读标记或代码。
- 适用于实时语音合成。

### 窗口预设

四档都是 `WindowStrategy`，`window_cut=WindowCut.DIRECT`，标点集为空，且都没有 `rest_max_length` 或顶层 `timeout`。只有阈值能切分：direct 切点取 `max(1, limit)`，刻意绕过标点、空白和原子保护。`flush()` 仍然放出尾部残句。

#### `window_chars`

```python
window_chars = WindowStrategy(
    name="window_chars",
    window=Window(chars=30),
    window_cut=WindowCut.DIRECT,
)
```

- 缓冲达到 30 字符即输出，切点就是偏移 30。
- 分块无关：同一段文本无论怎么分块，输出片段都相同。
- 可能把单词、数字或 URL 切成两半。
- 适用于固定字符预算比单词完整性更重要的场景。

#### `window_tokens`

```python
window_tokens = WindowStrategy(
    name="window_tokens",
    window=Window(tokens=20),
    window_cut=WindowCut.DIRECT,
)
```

- token 计数达到 20 时触发。未注入 `token_counter` 时，计数是上次输出以来的非空 `feed()` 次数，切点是整个缓冲，因此片段长度取决于分块方式。
- 注入 `token_counter` 后，阈值会通过一个小型词法切分映射回字符偏移，切点保持确定且分块无关。
- 适用于下游按 token 计费或限速的场景。

#### `window_time`

```python
window_time = WindowStrategy(
    name="window_time",
    window=Window(max_wait=0.1),
    window_cut=WindowCut.DIRECT,
)
```

- 缓冲非空累计满 100 毫秒后输出整个缓冲。
- `max_wait` 度量缓冲年龄而非空闲时间，因此持续输入的流也大致每 100 毫秒输出一次。
- 定时器在 `feed()` 和 `flush_due()` 中评估；生产者停止输入时，需要 `flush_due()` 或 `flush()` 才能放出文本。
- 适用于片段长度可变但延迟敏感的 UI。

#### `window_hybrid`

```python
window_hybrid = WindowStrategy(
    name="window_hybrid",
    window=Window(chars=30, tokens=20, max_wait=1.0),
    window_cut=WindowCut.DIRECT,
)
```

- 默认 `WindowMode.ANY`，任一维度满足即触发：30 字符、20 token 或 1 秒，谁先到谁生效。
- 切点取按 `chars`、`tokens`、`max_wait`、`timeout` 稳定顺序第一个触发的维度。
- `replace(window=Window(chars=30, tokens=20, max_wait=1.0, mode=WindowMode.ALL))` 要求所有维度都满足，并取最后一个触发维度的偏移。
- 适合作为通用上界：负载高时片段短，流停滞时有时间兜底。

### 派生变体

```python
from sentiflow import Window, WindowCut, strategies

short = strategies.window_chars.replace(window=Window(chars=20))
marked = strategies.window_chars.replace(
    first_terminators=frozenset("。！？.!?"),
    rest_terminators=frozenset("。！？.!?"),
    window_cut=WindowCut.NEAREST,
)
```

- `replace()` 会重新校验并返回新的不可变实例，预设本身不会被修改。
- 给窗口策略补回标点集就重新启用标点切分，此时 `nearest` 依次退化为标点、空白、硬切。
- 两个家族不能混用：`Strategy` 没有 `window`，`WindowStrategy` 没有 `rest_max_length` 和顶层 `timeout`。

## 7. 窗口维度

| 维度 | 度量 | 起点 |
| --- | --- | --- |
| `chars` | 缓冲字符数 | 开始缓冲时 |
| `tokens` | feed 次数或注入计数器 | 开始缓冲时 |
| `max_wait` | 累计时间 | 缓冲首次非空 |
| `timeout` | 空闲时间 | 最后一次 `feed()` |

默认使用 `WindowMode.ANY`，以保留延迟上界。`ALL` 只用于所有条件都必须满足的特殊场景。

## 8. 切点选择

`direct` 优先保证确定性下标和低成本，可能截断单词、数字或 URL。

`nearest` 优先保护语义边界：

1. 最近标点和收尾符。
2. 空白或 token 边界。
3. 硬切。

没有标点集时，`nearest` 退化为空白边界，再退化为硬切。

常规 `rest_max_length` 固定使用 `nearest`。

## 9. Markdown 兼容范围

解析器覆盖实用子集：

- ATX 标题。
- 反引号或波浪号围栏代码块。
- 单反引号和多反引号行内代码。
- 块级 HTML 标签与注释，保护到空行为止。
- 强调、列表、引用、链接、图片、表格、分割线。
- 硬换行。

块模式（`MarkdownStream`）按块结构而非句子标点输出：完整表格行、整行标题与分割线、以空行分隔的段落，以及原子的围栏代码块或 HTML 块。列表标记与首句保持在一起。

不承诺完整 CommonMark、脚注解析、实体解码、数学渲染或嵌套块语义保真。

降级规则：

- 未闭合围栏：输入结束时作为完整代码块输出。
- 未闭合行内代码：把反引号当普通字符。
- 畸形表格：降级为段落，不丢字。
- 未知 Markdown：降级为普通文本。

优先级：

1. 文本守恒。
2. 原子块完整性。
3. 窗口、`rest_max_length` 和 `hard_limit`。
4. 句子标点。

窗口预设不配置标点，第 4 条对它们不生效。

## 10. 生命周期与并发

```text
EMPTY → BUFFERING → EMPTY
  │          │
  │          └── flush() → EMPTY
  └── close() → CLOSED
```

- 流实例不是线程安全的。
- 异步实例不接受并发 `feed()`。
- 策略和窗口对象不可变，可共享。
- 取消异常原样传播。
- `close()` 不隐式调用 `flush()`。

## 11. 性能特征

当前实现在每次 `feed()` 和压缩后重新分析待处理缓冲。这保证任意分块边界下偏移正确，代价是重复扫描已缓冲文本。

- 普通文本受 `hard_limit`、`rest_max_length` 或窗口维度约束，待处理缓冲及单次 `feed()` 开销在实践中有界。
- 原子块（未闭合围栏、未闭合 HTML 块）是例外：缓冲直到闭合或显式 `flush()`，单次开销随块增长。
- 输出按已消费偏移压缩缓冲；候选边界不跨 `feed()` 缓存。
- 增量扫描是可能的未来优化，不是当前保证。

接入不可信或超长原子内容时，应限制输入规模，并用 `flush()` 作为兜底。

## 12. 设计模式

| 模式 | 应用 |
| --- | --- |
| Strategy | 规则与流编排分离 |
| State | 生命周期和 Markdown 状态机 |
| Chain of Responsibility | Parser → Scanner → Strategy → Emitter |
| Adapter | 四种格式/同步门面共享语义 |
| Factory Method | 包装函数按格式创建流 |
| Immutable Value Object | `Window`、`Strategy`、`WindowStrategy`、`LanguageProfile` |
| Template Method | 同步/异步共享生命周期模板 |
| Registry | 语言和格式扩展点 |

## 13. 决策记录

| 决策 | 原因 |
| --- | --- |
| 使用 `sentences()` / `asentences()` | 输出单位是句子或块，不提供 `split` 别名 |
| 四个流类 | plain 与 Markdown 状态机不同，同步与异步调度不同 |
| 两类策略 | 常规策略不应携带无用的 `window=None` |
| 十档预设 | 六档常规覆盖常见行为，四档窗口覆盖显式上界 |
| `first_fast` 预设的两段式切分 | 首句延迟和后续语义完整性需要不同规则；其他预设保持同一套规则 |
| 分开 `max_wait` 与 `timeout` | 最长等待和空闲残句是不同问题 |
| `first_min_length=4` | 避免过短开场，同时让常见首句快速输出 |
| `rest_max_length=30` | 适合语音和字幕片段 |
| 窗口默认 `direct` | 上界确定、处理成本低 |
| 窗口预设不带标点 | 窗口语义是纯上界截取，标点会让片段长度不可预测 |
| 不提供全局可变策略注册表 | 避免共享状态和跨请求意外修改 |

## 14. 测试策略

| 层次 | 覆盖 |
| --- | --- |
| 包级 | 版本、导出、兼容导入、`py.typed` |
| 模型 | 枚举、默认值、不可变性、校验、预设 |
| 语言 | 内置语言、组合、注册、校验 |
| 格式 | plain 解析器、Markdown 契约、注册表 |
| 流 | 构造、生命周期、同步/异步包装、异常 |
| 行为 | 表驱动规则、黄金用例、分块一致性 |
| 不变量 | 文本守恒、不回退、flush 幂等、缓冲有界 |
| 真实 LLM 集成 | 按需运行的 OpenAI-compatible 流式脚本；需要环境变量凭据，不进入默认 CI |

时间测试应使用可注入时钟，避免真实 sleep。

## 15. 开源与发布工程

仓库必需文件：

- `LICENSE`
- `README.md` 与 `README_ZH.md`
- `AGENT.md`
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SECURITY.md`
- `CHANGELOG.md`
- `NOTICE.md`
- `CITATION.cff`
- `pyproject.toml`
- CI 与发布工作流
- Issue 与 PR 模板

中文本地化版本使用 `_ZH.md` 后缀，并链接回英文原文。

打包约束：

- `src/` 布局。
- wheel 包含 `py.typed`。
- 当前版本无运行时依赖。
- Python 3.10–3.13 CI 矩阵。
- Hatchling 构建后端。

发布检查：

1. 更新版本元数据、changelog 和文档。
2. 运行测试、Ruff、mypy、build 和 `twine check`。
3. 在干净环境安装 wheel。
4. 确认目标版本尚未发布，然后创建 Git tag 和 GitHub Release。
5. 通过 PyPI Trusted Publishing 发布。
6. 验证已发布包和文档链接。
