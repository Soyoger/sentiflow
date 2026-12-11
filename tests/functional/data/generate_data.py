"""Generate or validate the bilingual functional-test corpus."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any, Final

from catalog import CATEGORY_QUOTAS, TOPICS, validate_catalog

MIN_CHARS: Final = 50
MAX_CHARS: Final = 500
DATA_DIR: Final = Path(__file__).resolve().parent

CATEGORY_LABELS: Final[dict[str, tuple[str, str]]] = {
    "astronomy": ("天文", "astronomy"),
    "geography": ("地理", "geography"),
    "people": ("人物", "biography"),
    "history": ("历史", "history"),
    "scenery": ("风景", "landscape"),
    "attractions": ("名胜古迹", "cultural landmarks"),
    "universities": ("大学", "higher education"),
    "nature": ("自然", "nature"),
    "animals": ("动物", "zoology"),
    "plants": ("植物", "botany"),
    "time": ("时间", "timekeeping"),
    "computers": ("计算机", "computing"),
}

CATEGORY_CONTEXT: Final[dict[str, tuple[str, str]]] = {
    "astronomy": (
        "天体运行、观测现象与空间探索是理解它的重要角度",
        "Celestial motion, observation, and space exploration offer useful ways to understand it",
    ),
    "geography": (
        "地形、水系、气候、资源与人类活动共同塑造了它的面貌",
        "Landforms, waterways, climate, resources, and human activity shape its character",
    ),
    "people": (
        "生平经历、时代背景、主要贡献与历史影响是介绍它的主线",
        "Life experience, historical context, major contributions, and lasting influence "
        "form the main narrative",
    ),
    "history": (
        "事件脉络、时代背景、关键人物与后续影响是理解它的线索",
        "Chronology, historical context, key figures, and later consequences provide useful clues",
    ),
    "scenery": (
        "自然景观、地貌特征、季节变化与生态价值共同构成它的吸引力",
        "Natural scenery, landforms, seasonal change, and ecological value shape its appeal",
    ),
    "attractions": (
        "建筑或遗址背景、文化意义、保护状况与旅游价值是介绍重点",
        "Architectural or archaeological background, cultural meaning, preservation, "
        "and tourism value are central",
    ),
    "universities": (
        "办学历史、学科特色、校园文化、科研方向与教育理念是了解它的窗口",
        "Institutional history, academic strengths, campus culture, research, and educational "
        "values offer a window into it",
    ),
    "nature": (
        "自然过程、生态关系、环境变化与保护意义是认识它的基础",
        "Natural processes, ecological relationships, environmental change, and conservation "
        "provide a foundation",
    ),
    "animals": (
        "形态特征、栖息环境、食性、行为与保护状况是介绍的核心",
        "Physical traits, habitat, diet, behavior, and conservation status form the core "
        "of an introduction",
    ),
    "plants": (
        "形态、生境、用途、生态作用与文化联系是理解它的常见维度",
        "Form, habitat, uses, ecological roles, and cultural connections are common "
        "dimensions of study",
    ),
    "time": (
        "计时方法、历法规则、文化习俗与科学技术共同体现了它的意义",
        "Timing methods, calendar rules, cultural customs, and scientific technology "
        "express its significance",
    ),
    "computers": (
        "基本原理、硬件、软件、算法、网络与应用是了解它的常见路径",
        "Core principles, hardware, software, algorithms, networks, and applications "
        "provide a common learning path",
    ),
}


def _render_text(category: str, topic: str, language: str) -> str:
    label_zh, label_en = CATEGORY_LABELS[category]
    context_zh, context_en = CATEGORY_CONTEXT[category]
    if language == "zh":
        return (
            f"{topic}是{label_zh}领域的代表性主题。{context_zh}。"
            "本条目以自然、连贯的介绍段落作为流式切分样本，覆盖中英文标点、"
            "不同长度与分块边界，便于验证文本守恒、输出顺序和重复刷新行为。"
        )
    return (
        f"{topic} is a representative subject in {label_en}. {context_en}. "
        "This entry uses a coherent introductory paragraph as streaming test data, "
        "covering punctuation, varied lengths, and chunk boundaries so that text "
        "conservation, output order, and idempotent flushing can be checked."
    )


def build_records() -> dict[str, list[dict[str, Any]]]:
    """Build 500 bilingual pairs, exported as 1,000 language-specific records."""

    validate_catalog()
    records: dict[str, list[dict[str, Any]]] = {"zh": [], "en": []}
    for category, quota in CATEGORY_QUOTAS.items():
        for index, (topic_zh, topic_en) in enumerate(TOPICS[category][:quota], 1):
            pair_id = f"{category}-{index:04d}"
            for language, topic in (("zh", topic_zh), ("en", topic_en)):
                text = _render_text(category, topic, language)
                if not MIN_CHARS <= len(text) <= MAX_CHARS:
                    raise ValueError(
                        f"{pair_id}-{language} has {len(text)} characters; "
                        f"expected {MIN_CHARS}-{MAX_CHARS}"
                    )
                records[language].append(
                    {
                        "id": f"{pair_id}-{language}",
                        "pair_id": pair_id,
                        "language": language,
                        "category": category,
                        "topic": topic,
                        "text": text,
                        "char_count": len(text),
                    }
                )
    return records


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def build_manifest(records: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Build the manifest for a generated bilingual corpus."""

    all_rows = [*records["zh"], *records["en"]]
    return {
        "format": "sentiflow-functional-corpus-v1",
        "record_count": len(all_rows),
        "pair_count": len(records["zh"]),
        "language_counts": {language: len(rows) for language, rows in records.items()},
        "category_counts": {
            language: dict(sorted(Counter(row["category"] for row in rows).items()))
            for language, rows in records.items()
        },
        "min_chars": min(row["char_count"] for row in all_rows),
        "max_chars": max(row["char_count"] for row in all_rows),
        "source": "synthetic introductions generated from a curated bilingual topic catalog",
    }


def write_dataset(output_dir: Path) -> dict[str, Any]:
    """Write deterministic JSONL datasets and their manifest."""

    records = build_records()
    output_dir.mkdir(parents=True, exist_ok=True)
    for language, rows in records.items():
        _write_jsonl(output_dir / f"{language}.jsonl", rows)

    manifest = build_manifest(records)
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def validate_dataset(output_dir: Path) -> dict[str, Any]:
    """Validate record counts, bilingual pairing, categories, and text lengths."""

    records = {language: _read_jsonl(output_dir / f"{language}.jsonl") for language in ("zh", "en")}
    expected_records = build_records()
    if records != expected_records:
        raise ValueError("dataset is outdated; run generate_data.py")
    all_rows = [*records["zh"], *records["en"]]
    ids = [row["id"] for row in all_rows]
    if len(ids) != len(set(ids)):
        raise ValueError("dataset contains duplicate record ids")
    if len(all_rows) != 1000 or any(len(rows) != 500 for rows in records.values()):
        raise ValueError("dataset must contain 500 Chinese and 500 English records")

    zh_pairs = {row["pair_id"] for row in records["zh"]}
    en_pairs = {row["pair_id"] for row in records["en"]}
    if zh_pairs != en_pairs or len(zh_pairs) != 500:
        raise ValueError("Chinese and English records do not form 500 matching pairs")

    for language, rows in records.items():
        counts = Counter(row["category"] for row in rows)
        if dict(counts) != CATEGORY_QUOTAS:
            raise ValueError(f"unexpected category counts for {language}: {dict(counts)}")
        for row in rows:
            if row["language"] != language:
                raise ValueError(f"language mismatch for {row['id']}")
            if row["char_count"] != len(row["text"]):
                raise ValueError(f"char_count mismatch for {row['id']}")
            if not MIN_CHARS <= len(row["text"]) <= MAX_CHARS:
                raise ValueError(f"invalid text length for {row['id']}: {len(row['text'])}")

    manifest = json.loads((output_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest != build_manifest(expected_records):
        raise ValueError("dataset or manifest is outdated; run generate_data.py")
    if manifest["record_count"] != 1000 or manifest["pair_count"] != 500:
        raise ValueError("manifest counts are invalid")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate existing datasets without writing files",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DATA_DIR,
        help="dataset directory (default: the directory containing this script)",
    )
    args = parser.parse_args()

    if args.check:
        manifest = validate_dataset(args.output_dir)
    else:
        manifest = write_dataset(args.output_dir)
    print(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
