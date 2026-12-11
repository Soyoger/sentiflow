"""Package-level public API tests."""

from pathlib import Path

import sentiflow
from sentiflow.lang import EN_TERMINATORS
from sentiflow.strategy import Strategy as LegacyStrategy
from sentiflow.streams import SentenceStream as LegacySentenceStream
from sentiflow.window import Window as LegacyWindow


def test_version_is_beta() -> None:
    assert sentiflow.__version__ == "1.0.0b0"


def test_public_api_exports() -> None:
    expected = {
        "SentenceStream",
        "AsyncSentenceStream",
        "MarkdownStream",
        "AsyncMarkdownStream",
        "sentences",
        "asentences",
        "Strategy",
        "WindowStrategy",
        "Window",
        "strategies",
        "LanguageProfile",
        "LanguageRegistry",
        "FormatParser",
        "FormatRegistry",
        "languages",
        "formats",
    }
    assert expected <= set(sentiflow.__all__)


def test_legacy_module_imports_remain_compatible() -> None:
    assert LegacyStrategy is sentiflow.Strategy
    assert LegacyWindow is sentiflow.Window
    assert LegacySentenceStream is sentiflow.SentenceStream
    assert "." in EN_TERMINATORS


def test_pep561_marker_is_packaged() -> None:
    package_dir = Path(sentiflow.__file__).parent
    assert (package_dir / "py.typed").is_file()
