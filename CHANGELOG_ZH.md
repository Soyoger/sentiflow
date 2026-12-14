# 变更记录（简体中文）

[English](CHANGELOG.md) | 简体中文

> 本文件是 [CHANGELOG.md](CHANGELOG.md) 的中文本地化版本。

本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式。

## [1.0.2] - 2026-12-14

### Changed

- 两份 README 与两份快速上手的 pip 安装命令改为固定官方索引并跳过 pip 缓存：`python -m pip install --no-cache-dir --index-url https://pypi.org/simple sentiflow`。镜像尚未同步时，新版本不会再看起来装不到。

### Fixed

- README 的四张配图改用 `raw.githubusercontent.com` 绝对地址，不再使用仓库相对路径，PyPI 项目页与 GitHub 都能正常显示。

## [1.0.1] - 2026-12-14

### Added

- `examples/en/` 与 `examples/zh/` 各有十个 DeepSeek 实网脚本，每档内置策略一个；四个窗口脚本还演示通过 `replace(window=Window(...))` 自定义阈值。
- `requirements.txt` 新增 `build>=1.2` 与 `twine>=5.0`，不装完整 `dev` extra 也能执行 `python -m build`、`twine check` 与 `twine upload`。

### Changed

- 窗口策略不再按标点切分。`WindowStrategy` 的标点集默认为空，`window_chars`、`window_tokens`、`window_time`、`window_hybrid` 只在阈值满足时切分。需要标点提前切分时，通过 `replace()` 传入 `first_terminators` / `rest_terminators`。
- `window_time` 的默认窗口由 `Window(max_wait=1.0)` 改为 `Window(max_wait=0.1)`。

### Removed

- 删除 `examples/deepseek/` 及其共享的 `examples.deepseek._deepseek_chat` 辅助模块，同时删除 `tests/unit/test_llm_config.py`。脚本改为直接导入 `sentiflow`，`examples.deepseek` 不再可导入，`.env` 只保留 `DEEPSEEK_API_KEY`、`DEEPSEEK_BASE_URL` 与 `DEEPSEEK_MODEL`。

## [1.0.0] - 2026-12-11

### Added

- 新增中英文流式切分引擎，支持缩写与数字保护、首句两段式规则、字符/token/时间窗口、就近切分和 `hard_limit`。
- 新增十档内置策略、同步/异步流 API，以及 `sentences()` / `asentences()` 便捷函数。
- 新增增量 Markdown 解析，保护围栏代码与行内代码，并支持基础清理和块级输出。
- 新增 `LanguageRegistry` 与 `FormatRegistry`，支持扩展语言配置和格式解析器。
- 新增英文优先的文档与社区文件，并同步维护中文本地化版本。
- 新增可选的 DeepSeek 集成脚本，支持环境变量配置和中英文入口。
- 新增单元、功能与手工诊断测试，包含 1000 条双语功能语料，共 4112 项测试通过。

### Changed

- 统一要求 Python 3.10+，采用稳定版 PEP 440 版本 `1.0.0`，源码注释使用英文，并采用模块化 `src/` 结构。
- 新增 CI、覆盖率、Ruff、mypy、构建与 PyPI 发布工作流。

### Fixed

- 减少窗口策略在标点边界处输出孤立纯标点片段的情况；窗口上限触发的强制切分仍可能单独切出标点，末尾标点由 `flush()` 保证保留。

[1.0.2]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.2
[1.0.1]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.1
[1.0.0]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.0
