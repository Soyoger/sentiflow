"""Load generated functional-test records and derive deterministic chunking."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"


@dataclass(frozen=True)
class FunctionalRecord:
    """One language-specific record from the generated corpus."""

    id: str
    pair_id: str
    language: str
    category: str
    topic: str
    text: str


def load_records(language: str | None = None) -> list[FunctionalRecord]:
    """Load Chinese, English, or all generated records."""

    languages = ("zh", "en") if language is None else (language,)
    records: list[FunctionalRecord] = []
    for code in languages:
        path = DATA_DIR / f"{code}.jsonl"
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                records.append(
                    FunctionalRecord(
                        id=row["id"],
                        pair_id=row["pair_id"],
                        language=row["language"],
                        category=row["category"],
                        topic=row["topic"],
                        text=row["text"],
                    )
                )
    return records


def chunk_size_for(record_id: str) -> int:
    """Return a stable chunk size in the 1..17 character range."""

    return 1 + sum(ord(char) for char in record_id) % 17
