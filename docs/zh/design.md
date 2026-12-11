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

## 6. 两类策略

### 常规 `Strategy`

使用标点、`rest_max_length` 和顶层 `timeout`，不包含 `window`。

### `WindowStrategy`

使用显式 `Window` 和 `window_cut`，不包含 `rest_max_length` 或顶层 `timeout`。

这种划分避免常规策略携带无意义的 `window=None`，让常规 API 更小。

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
