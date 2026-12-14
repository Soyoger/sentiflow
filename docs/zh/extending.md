# 扩展指南

[English](../en/extending.md) | [简体中文](README.md)

SentiFlow 提供三个扩展点：

1. 策略对象：标点、长度、时间和文本清理规则。
2. 语言配置：标点、收尾符和缩写。
3. 格式解析器：格式相关的原子块。

## 1. 自定义常规策略

构造 `Strategy` 后直接传给流或包装函数，无需全局注册。

```python
from sentiflow import SentenceStream, Strategy

support = Strategy(
    name="support",
    first_terminators=frozenset("，。？！：；,.?!:;"),
    rest_terminators=frozenset("。！？.!?"),
    first_min_length=4,
    rest_max_length=80,
    timeout=0.8,
    timing="eager",
)

stream = SentenceStream(support)
```

策略对象不可变。使用 `replace()` 派生变体：

```python
stricter = support.replace(rest_max_length=50)
```

## 2. 自定义窗口策略

需要字符、token、累计时间或空闲时间窗口时，使用 `WindowStrategy`。

```python
from sentiflow import SentenceStream, Window, WindowCut, WindowMode, WindowStrategy

bounded = WindowStrategy(
    name="bounded",
    window=Window(
        chars=120,
        tokens=40,
        max_wait=1.5,
        mode=WindowMode.ANY,
    ),
    window_cut=WindowCut.NEAREST,
)

stream = SentenceStream(bounded)
```

`WindowStrategy` 默认不带标点，只按阈值切分。需要标点提前切分时传入 `first_terminators` / `rest_terminators`；使用 `WindowCut.NEAREST` 且没有标点集时，切点退化为空白边界，再退化为硬切。

只有需要所有配置维度都满足时才使用 `WindowMode.ALL`。

## 3. 基于内置预设派生

```python
from sentiflow import SentenceStream, Window, WindowCut, strategies

fast = strategies.first_fast_capped.replace(rest_max_length=24)

windowed = strategies.window_chars.replace(
    name="long_chunks",
    window=Window(chars=160),
    window_cut=WindowCut.NEAREST,
)

SentenceStream(fast)
SentenceStream(windowed)
```

内置预设是共享的不可变值，不要原地修改。

## 4. 语言配置

语言配置只包含数据。注册后与现有语言组合，再把规则用于自定义策略。

```python
from sentiflow import LanguageProfile, Strategy, languages

languages.register(
    LanguageProfile(
        code="es",
        terminators=frozenset(".!?¡¿"),
        sentence_final=frozenset(".!?"),
        closers=frozenset(")]}\"'"),
    )
)

profile = languages.combine("zh", "en", "es")

custom = Strategy(
    name="zh_en_es",
    first_terminators=profile.terminators,
    rest_terminators=profile.sentence_final,
    closers=profile.closers,
    abbreviations=profile.abbreviations,
)
```

约束：

- `sentence_final` 必须是 `terminators` 的子集。
- 字符集合只包含单字符。
- 重复语言编码会被拒绝。
- 内置预设只在导入时组合一次 `zh + en`，后续注册不会静默改变内置预设。

## 5. 格式解析器

实现 `FormatParser`，并把工厂注册到 `FormatRegistry`。

```python
from sentiflow import FormatParser, formats


class TableFormatParser(FormatParser):
    @property
    def atomic(self) -> bool:
        return False

    def feed(self, text: str) -> None:
        pass

    def flush(self) -> None:
        pass

    def reset(self) -> None:
        pass


formats.register("table", TableFormatParser)
parser = formats.create("table")
```

`FormatRegistry` 支持自定义字符串格式名。高层 `sentences()` / `asentences()` 的 `format` 参数当前只接受 `StreamFormat.PLAIN` 或 `StreamFormat.MARKDOWN`；自定义注册名是解析器层扩展点。

测试或插件可使用独立注册表：

```python
from sentiflow import FormatRegistry

registry = FormatRegistry()
registry.register("table", TableFormatParser)
parser = registry.create("table")
```

## 6. 扩展边界

扩展必须遵守：

- 不执行 I/O、不启动线程、不创建全局计时器。
- 不绕过文本守恒，不重复输出已发射文本。
- 不关闭格式层的原子保护。
- 策略和窗口对象保持不可变。
- 每条新规则添加表驱动测试。
- 相关场景同时覆盖中文、英文和混排。
- 中英文文档在同一次变更中更新。

## 7. 扩展点选择

| 需求 | 扩展点 |
| --- | --- |
| 不同标点或长度策略 | `Strategy` |
| 字符/token/时间窗口 | `WindowStrategy` |
| 新语言标点或缩写 | `LanguageProfile` |
| 新原子格式结构 | `FormatParser` |
| 框架专用管道 | 外部适配器包 |
