# 参与 SentiFlow（简体中文）

[English](CONTRIBUTING.md) | 简体中文

> 本文件是 [CONTRIBUTING.md](CONTRIBUTING.md) 的中文本地化版本。

感谢你愿意为 SentiFlow 做出贡献。提交代码前，请先阅读 [AGENT.md](AGENT.md)、[文档总入口](docs/zh/README.md)、[设计说明](docs/zh/design.md) 与 [API 参考](docs/zh/reference.md)。

## 开发环境

需要 Python 3.10 或更高版本。

```powershell
git clone https://github.com/Soyoger/sentiflow.git
cd sentiflow
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

macOS / Linux 使用：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## 本地验证

```powershell
python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80
python -m ruff check .
python -m mypy src/sentiflow
python -m build
python -m twine check dist/*
```

## 测试目录

仓库按测试类型拆分目录：

```text
tests/
├── unit/          # 模型、注册表、公开 API、引擎与流生命周期
├── functional/    # 1000 条中英文语料与同步/异步功能测试
└── manual/        # 中英文样例的十档策略输出诊断测试
examples/
├── en/            # 每个内置策略一个英文 DeepSeek 脚本（按需运行）
└── zh/            # 每个内置策略一个中文 DeepSeek 脚本（按需运行）
```

查看中英文样例在十档策略下的实际输出：

```powershell
python -m pytest tests/manual -s -rxX
```

`examples/en/` 与 `examples/zh/` 下的脚本会发起真实网络请求，默认 pytest 不会收集它们，CI 也不会执行。每个内置策略各有一个脚本，每种语言十个。脚本会自动加载仓库根目录的 `.env`；已导出的环境变量优先级更高。请将 `.env.example` 复制为 `.env` 并填写凭据。如果不需要完整开发依赖，可以安装本地包，并通过 `requirements.txt` 安装示例、文档与发布依赖：

```powershell
python -m pip install -e .
python -m pip install -r requirements.txt
python examples/zh/deepseek_default_strategy.py
python examples/en/deepseek_default_strategy.py
```

其中 `DEEPSEEK_API_KEY` 必填。不要提交 `.env` 文件或真实凭据。

功能测试语料与测试模块由脚本生成：

```powershell
python tests/functional/data/generate_data.py
python tests/functional/generate_tests.py
```

生成结果已纳入版本控制。提交前可使用 `--check` 校验生成结果是否与脚本一致：

```powershell
python tests/functional/data/generate_data.py --check
python tests/functional/generate_tests.py --check
```

## 文档站点

文档站点使用 MkDocs 与 `mkdocs-static-i18n` 插件构建。每种语言的 `README.md` 即该语言首页：英文在站点根路径，中文在 `/zh/`。每个页面顶部都有语言切换链接。

[`.github/workflows/docs.yml`](.github/workflows/docs.yml) 在每次推送到 `main` 时自动构建并部署到 GitHub Pages，也可手动触发（`workflow_dispatch`）。一次性设置：仓库 **Settings → Pages → Build and deployment → Source** 必须选择 **GitHub Actions**。无需 `gh-pages` 分支或额外密钥。站点地址为 <https://soyoger.github.io/sentiflow/>。

本地预览：

```powershell
python -m pip install mkdocs mkdocs-static-i18n
python -m mkdocs serve
```

## 提交流程

1. 先创建 issue，说明问题、期望行为与复现方式。
2. 从 `main` 创建功能分支。
3. 先写失败测试，再实现行为。
4. 运行时尽量不引入第三方依赖。
5. 更新受影响的文档、默认值与公开 API 测试。
6. 运行完整本地验证。
7. 提交 PR，并填写 PR 模板中的检查清单。

提交信息建议使用 Conventional Commits：

```text
feat: add window strategy support
fix: preserve closing quotes
docs: clarify async feed contract
test: cover mixed Chinese and English boundaries
```

## 策略变更规范

- 新增或修改策略前，先更新 `docs/en/` 与 `docs/zh/` 下的设计说明和参考手册。
- 常规策略使用 `Strategy`，不得添加 `window` 字段。
- 窗口策略使用 `WindowStrategy`，不得添加顶层 `timeout` 或 `rest_max_length`。
- 策略与窗口对象必须保持不可变。
- 每个规则至少添加一组表驱动测试。
- 涉及中英文或混排时，必须同时覆盖三种输入。
- 不得用框架特定逻辑污染核心包。

## 文档规范

- 根目录协作文档以英文为主，中文文档同步维护。
- 保持 `README.md` 与 `README_ZH.md` 同步。
- 公开 API、枚举值、默认值发生变化时，必须同步更新 `docs/en/reference.md` 与 `docs/zh/reference.md`。
- 用户操作写入 Quickstart 或 Guides，准确签名写入 Reference，设计原因写入 Design。
- 根目录中文翻译统一使用 `_ZH.md` 后缀。
- 文档必须与公开 API 和实际行为保持一致。

## 行为准则

所有参与者都需要遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。

## 安全问题

请勿在公开 issue 中提交安全漏洞。报告方式见 [SECURITY.md](SECURITY.md)。
