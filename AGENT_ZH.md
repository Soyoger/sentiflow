# AGENT.md（简体中文）

[English](AGENT.md) | 简体中文

> 本文件是 [AGENT.md](AGENT.md) 的中文本地化版本。

本文件面向参与 SentiFlow 仓库开发的人类协作者与 AI 代理。开始修改前，必须先阅读：

1. [docs/en/design.md](docs/en/design.md)：产品目标、策略语义与架构约束。
2. [docs/en/reference.md](docs/en/reference.md)：公开 API、默认值与扩展约束。
3. [CONTRIBUTING.md](CONTRIBUTING.md)：开发、测试与提交流程。

## 项目定位

SentiFlow 是一个纯 Python SDK，把 LLM 流式 token 按自然语言句子或 Markdown 块规整后输出，供 UI、TTS、实时翻译等下游使用。

## 必须遵守的设计约束

- 支持 Python 3.10+，运行时尽量不引入第三方依赖。
- 便捷函数只命名为 `sentences()` / `asentences()`，不提供 `split` / `asplit` 别名。
- 策略分为两类：
  - `Strategy`：常规策略，不含 `window`，使用 `rest_max_length` 与顶层 `timeout`。
  - `WindowStrategy`：窗口策略，携带 `window` / `window_cut`，不含 `rest_max_length` 与顶层 `timeout`。
- 窗口预设统一放在 `strategies` 命名空间，不另设 `windows` 命名空间。
- `Strategy`、`WindowStrategy`、`Window` 是不可变值对象，可跨流共享。
- 流实例非线程安全；一个实例同一时间只服务一条流。
- 所有实现必须保持：拼合守恒（启用 Markdown 清理时除外）、不回退、`flush()` 幂等、普通文本缓冲有界。
- Markdown 原子块完整性优先于窗口、`rest_max_length` 与 `hard_limit`。
- 源码文件、类、函数与行内注释统一使用英文；注释解释关键约束的原因，不逐行复述代码。
- 根目录协作文档英文优先，中文翻译统一使用 `_ZH.md` 后缀，包括 `README_ZH.md`。
- 模块保持单一职责：模型、校验、预设、注册、生命周期与调度分开，避免重新出现“大杂烩”文件。

## 代码组织

```text
src/sentiflow/
├── __init__.py          # 稳定公开 API
├── enums.py             # 公开枚举
├── errors.py            # 异常层级
├── engine/              # 引擎协议与内部模型
├── strategies/          # 策略模型、校验、预设与解析
├── streams/             # 生命周期、同步/异步门面与便捷函数
├── formats/             # 格式解析器与格式注册表
├── languages/           # LanguageProfile、语言注册表与 en/zh 语言包
├── lang.py              # 兼容层
├── strategy.py          # 兼容层
└── window.py            # 兼容层
```

新增语言必须放在 `languages/<code>/`，通过 `LanguageProfile` 描述数据，并注册到 `LanguageRegistry`。新增格式必须实现 `FormatParser` 并注册到 `FormatRegistry`；注册表支持自定义字符串格式名，内置 `StreamFormat` 值会自动归一化。兼容层只做 re-export，不放新实现。

## 开发命令

```powershell
python -m pip install -e ".[dev]"
python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80
python -m ruff check .
python -m mypy src/sentiflow
python -m build
python -m mkdocs build --strict
```

提交前至少运行：

```powershell
python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80
python -m ruff check .
python -m mypy src/sentiflow
python -m build
python -m mkdocs build --strict
```

## 修改策略

1. 先写失败测试，再写实现。
2. 策略语义变更必须同步更新 `docs/en/design.md`、`docs/zh/design.md`、两份语言目录下的 `reference.md` 和两份 README。
3. 新增公开符号必须更新 `src/sentiflow/__init__.py`、`__all__` 与 API 测试。
4. 不得在热路径编译正则，不得反复拼接长字符串造成二次方复杂度。
5. 不得把框架适配器引入核心包；pipecat、LiveKit、LangChain 适配器必须在核心包之外独立实现。
6. 不得在没有用户明确要求时执行 `git commit`、`git push` 或修改 Git 配置。

## Definition of Done

- 新增或修改的行为有测试覆盖。
- 公开 API、默认值、枚举值与详细设计一致。
- `ruff`、`mypy`、`pytest`、构建命令通过。
- 除非有明确理由，否则不引入新的运行时依赖。
- 不破坏拼合守恒、不回退、幂等复位与缓冲上界。
- 文档与公开 API、默认值和实际行为保持一致。
