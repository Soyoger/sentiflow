# SentiFlow

[![CI](https://github.com/Soyoger/sentiflow/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/Soyoger/sentiflow/actions/workflows/ci.yml)
[![Python versions](https://img.shields.io/pypi/pyversions/sentiflow?style=flat-square)](https://pypi.org/project/sentiflow/)
[![PyPI version](https://img.shields.io/pypi/v/sentiflow?style=flat-square)](https://pypi.org/project/sentiflow/)
[![Java port](https://img.shields.io/badge/Java-sentiflow4j%201.0.0-007396?style=flat-square)](https://github.com/Soyoger/sentiflow4j)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](./LICENSE)

**[文档站](https://soyoger.github.io/sentiflow/zh/)** · [安装](#安装) · [快速开始](#快速开始) · [切分规则](#切分规则) · [Java 版](https://github.com/Soyoger/sentiflow4j) · [English](./README.md)

> 按自然语言句子逻辑，规整流式 Token 输出的 Python SDK。

大模型流式返回的 token 是按模型分词的切碎片段，不是按句子切的：

```
"今天" "天气" "很好" "，" "我们" "出去" "走" "走吧" "。"
```

直接把这些片段吐到 UI、TTS 或翻译管道里，会出现半句话、断在标点中间、Markdown 语法被截断等问题。SentiFlow 在中间加一层缓冲，只在**语义完整的句子边界**处向外输出，让下游拿到的是能直接读、直接播、直接翻译的完整句子。

![逐 token 输出与按句输出的对比](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/token-vs-sentence.png)

## 特性

- **句子级切分**：缓存 token，按策略在标点处输出完整片段；`default` 全程认六类标点，`first_fast` 系列首句保留富标点、后续只认句末标点
- **中英混排**：同时处理 CJK 标点与英文句点，标点判定保护数字、版本号（`3.14`、`v1.2.0`），`nearest` 就近切优先避开这些原子文本；`direct` 窗口仍可能按下标硬切，缩写（`e.g.`、`Mr.`）从 `standard_markdown` 起豁免
- **流式友好**：末句无需等待，`flush()` 保证收尾不丢字
- **精简运行时依赖**：纯 Python 实现，运行时尽量不引入第三方依赖
- **可嵌入**：同步迭代器与异步接口并存，适配 FastAPI / Flask / CLI / 桌面端

## 语言支持

中文与英文都在默认规则内，混排文本无需事先判断语种：

| 语言 | 句末标记 | 典型难点 |
| --- | --- | --- |
| 中文 | `。` `！` `？` `……` | 全角标点、连续省略号、引号收尾（`。”`） |
| 英文 | `.` `!` `?` | 小数点、缩写词、版本号、括号内句点 |
| 混排 | 以上并集 | 中文句末紧跟英文、英文句点后紧跟中文 |

`。` 与 `.` 在标点判定中不会互相误判：`Pi is 3.14` 不会因小数点切句，`第 1 点。` 会切；`direct` 窗口仍可能按窗口下标硬切。

## 安装

要求 Python 3.10+。

### pip 安装（推荐）

```bash
python -m pip install --no-cache-dir --index-url https://pypi.org/simple sentiflow
```

固定使用官方索引并跳过 pip 缓存，即使配置的镜像尚未同步新版本也能装到。

### 源码安装

本地开发 SentiFlow 时，使用可编辑安装：

```bash
git clone https://github.com/Soyoger/sentiflow.git
cd sentiflow
python -m pip install -e .
```

## 快速开始

完整策略示例、自定义策略、语言/格式扩展与错误处理见 [Quickstart](docs/zh/quickstart.md)。

### 同步流

```python
from sentiflow import SentenceStream

stream = SentenceStream()

for token in ["今天", "天气", "很好", "，", "我们", "出去", "走", "走吧", "。", "顺便", "买点", "菜", "。"]:
    for sentence in stream.feed(token):
        print(sentence)          # 今天天气很好，我们出去走走吧。
                                 # 顺便买点菜。

for sentence in stream.flush():  # 处理末尾没有标点的残句
    print(sentence)
```

### 异步流

```python
from sentiflow import AsyncSentenceStream

stream = AsyncSentenceStream()

async for token in llm_client.stream(prompt):      # 任意异步 token 源
    for sentence in await stream.feed(token):
        await tts.speak(sentence)

for sentence in await stream.flush():              # 播报末尾残句
    await tts.speak(sentence)
```

### 直接包装迭代器

```python
from sentiflow import sentences

for sentence in sentences(llm_client.stream(prompt)):
    print(sentence, end="")
```

## 工作原理

每次 `feed()` 都经过同一条流水线：格式解析、边界扫描、策略裁决、输出缓冲和流门面。

![SentiFlow 处理流水线](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/pipeline.png)

## 切分规则

SentiFlow 内置十档策略，分为两类。常规策略按标点断句，并可组合首句优先、长度上限、Markdown 处理和超时规则；Window 策略在字符数、token 数或时间阈值触发时输出。

![十档内置策略总览](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/strategy-presets.png)

### 常规策略

常规 `Strategy` 不使用 `Window`。`default` 在中英文中都识别六类标点：`，` `。` `？` `！` `：` `；` 与 `,` `.` `?` `!` `:` `;`。

| 策略 | 行为 |
| --- | --- |
| `default` | 六类标点都切，最直接 |
| `standard` | 加多语言标点 |
| `standard_markdown` | 加 Markdown 强调剥离、列表序号合并、句末缩写断句 |
| `first_fast` | 首句用富标点尽快开口，后续只用句末标点 |
| `first_fast_capped` | 首句至少 4 个字，后续最多 30 字，超限按就近边界切 |
| `tts` | 首句优先 + 30 字上限 + Markdown 剥离 + 0.5 秒空闲超时 |

边界示例：

| 输入片段 | 是否输出 | 说明 |
| --- | --- | --- |
| `你好。` | 是 | 句号 |
| `Hello.` | 是 | 英文句点 |
| `真的吗？` | 是 | 问号 |
| `Wow!` | 是 | 感叹号 |
| `第一，` | 是 | 逗号也切（`default` 的取舍：切得更碎，但开口更快） |
| `综上：` | 是 | 冒号 |
| `Pi is 3.` | 暂未 | 数字后的句点要等下一个字符排除小数（`3.14`）；确认后或 `flush()` 时输出 |
| `See e.g.` | 视策略 | `default` 在后续文本到达后会切；`standard_markdown` 豁免缩写 |

> `first_fast_capped` 的 30 字上限是常规字段 `rest_max_length`，固定按就近边界切，不使用 `Window`。

### Window 策略

`WindowStrategy` 通过字符数、token 数、累计时间、空闲时间或组合维度限制输出。默认在触发下标直接切分；设置 `window_cut="nearest"` 后优先就近选择语言边界。

| 策略 | 行为 |
| --- | --- |
| `window_chars` | 默认到 30 字直接按下标切，可切换就近切 |
| `window_tokens` | 默认到第 20 个 token 边界直接切，可切换就近切 |
| `window_time` | 默认累计 1 秒到缓冲末尾直接切，可切换就近切 |
| `window_hybrid` | 默认由最先触发的维度决定下标直接切，可切换就近切 |

> 可用 `.replace(window_cut="nearest")` 切换。

> 判定细则、兜底顺序与自定义方式见[设计说明](docs/zh/design.md)；类、方法、枚举、默认值与扩展设计见[参考手册](docs/zh/reference.md)和[扩展指南](docs/zh/extending.md)。

## 为什么需要它

- **TTS 播放**：逐 token 送入语音合成会断续、破音，按句送入才自然
- **实时翻译**：半句翻译质量极差，句子级输入才稳定
- **前端渲染**：避免 Markdown、代码块、表格在渲染中途被撕裂
- **阅读体验**：按句上屏比逐字跳动更接近人的阅读节奏

## 其他语言实现

| 语言 | 仓库 | 状态 |
| --- | --- | --- |
| Java | [Soyoger/sentiflow4j](https://github.com/Soyoger/sentiflow4j) | 已发布 1.0.0 —— Java 21+，零运行时依赖，`io.github.soyoger:sentiflow4j:1.0.0` |

如果你维护了某个移植版，或希望支持其他语言，欢迎提 issue。

## 相关项目对比

这个需求已经有人做过，而且做得不浅。诚实地列在这里，方便你判断是否还需要 SentiFlow：

![SentiFlow 在流式切分与文本切分工具中的定位](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/positioning.png)

| 项目 | 语言 / 分发 | 流式分句 | Markdown / 代码块感知 | 说明 |
| --- | --- | --- | --- | --- |
| [sentence-stream](https://github.com/OHF-Voice/sentence-stream) | Python · PyPI · Apache-2.0 | 完整 | 否（仅剥离强调标记） | 规则最细：缩写、首字母、`U.S.`、CJK 标点、引号收尾。月下载 75 万+，GitHub 3 星 |
| [streamcut](https://github.com/acus9345/streamcut) | TypeScript · npm · MIT | 完整 | 是（sentence + block 双模式） | 功能最接近本项目的设想，但没有 Python 版 |
| [pipecat](https://github.com/pipecat-ai/pipecat) `SentenceAggregator` | Python · 框架内建 | 基础 | 否 | 只能用在它的 frame pipeline 里 |
| [LiveKit Agents](https://github.com/livekit/agents) | Python · 框架内建 | 基础 | 否 | 只能用在 `AgentSession` 里 |
| [pySBD](https://github.com/nipunsadvilkar/pySBD) / [Chonkie](https://github.com/chonkie-inc/chonkie) | Python | 不适用 | 否 | 全文切分器，解决的是 RAG 分块，不是流式延迟 |

一句话总结：**`sentence-stream` 证明了需求真实，`streamcut` 证明了 Markdown 分块这条路可行，而 Python 侧的 Markdown 分块仍然是空的。**

> 数据为 2026 年 12 月调研结果，会随时间变化。

## 设计差异点

规则层不打算声称原创——`sentence-stream` 把"中英标点 + 缩写豁免 + 切分结果与 chunk 边界无关"这套启发式做得比我们最初的草案更细。SentiFlow 只在它没覆盖的地方追加：

1. **两段式切分**：`first_fast` 预设首句用富标点集（`，。？！：；`）尽快开口，后续只认句末标点以保持语义完整。Window 策略是独立的另一类，用字符数 / token 数 / 累计时长 / 空闲时长约束长度与延迟。`sentence-stream` 与 `streamcut` 对全流使用同一套规则。
2. **Markdown / 代码块感知**：block 模式按段落、标题、列表、表格、围栏代码块输出；代码块内部永不切分，表格不吐半行。这是 Python 生态当前的空白，也是本项目存在的主要理由。
3. **首字延迟可调**：现有实现都在句号后"再等一个字符"才敢判定边界，代价是最后一句晚一拍。SentiFlow 提供 `eager` 模式，句末标点即输出，用极小的误切风险换更低的首字延迟，适合对延迟敏感的 TTS 场景。
4. **中文收尾与混排细节**：`。”`、`）`、`》` 等右收尾符与句号同行输出；中文列表序号（`1.`）不单独成句；标点判定与 `nearest` 模式会尽量保护中英混排下的数字、单位和版本号，`direct` 窗口优先保证长度上界，可能硬切。

**明确不做的事**：语义分块（那是 Chonkie / SemanticChunker 的领域）、分词、绑定任何框架。

## 版本记录

各版本的新增、修改、修复与升级注意事项见 [CHANGELOG_ZH.md](CHANGELOG_ZH.md)。

## 贡献

欢迎提 issue 描述你遇到的切分问题（附上原始 token 序列更有帮助）。提交代码前请先开 issue 对齐规则，避免规则打架。完整流程见 [CONTRIBUTING_ZH.md](CONTRIBUTING_ZH.md)，协作规范见 [AGENT_ZH.md](AGENT_ZH.md)。

## 许可证

[MIT](./LICENSE) © 2026 Soyoger
