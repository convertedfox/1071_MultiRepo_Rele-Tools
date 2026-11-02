from __future__ import annotations

import pytest

from dashboard.integrations.base import ToolKey, register_tool_import_paths

register_tool_import_paths(ToolKey.PDF_1049)

from main import extract_verwendungszweck  # type: ignore  # noqa: E402


@pytest.mark.parametrize(
    "pdf_line",
    [
        # Übliche Schreibweise
        "2350119018139 Erst.: 09/2026 A + 10/2026 B",
        # Abrechnungsstelle 7003: kein Leerzeichen nach "+"
        "2350119018139 Erst.: 09/2026 A +10/2026 B",
        # Weitere denkbare Varianten
        "2350119018139 Erst.: 09/2026 A+ 10/2026 B",
        "2350119018139 Erst.: 09/2026 A+10/2026 B",
        "2350119018139 Erst.:09/2026 A + 10/2026 B",
        "2350119018139  Erst.:  09/2026 A  +  10/2026 B",
    ],
)
def test_extract_verwendungszweck_tolerates_spacing(pdf_line: str) -> None:
    text = (
        "ständig an den ersten 13 Stellen des Verwendungszwecks an:\n"
        f"{pdf_line}\n"
        "(Bitte bei jeder Überweisung die ersten 13 Stellen ohne Vorzeichen angeben)"
    )

    assert (
        extract_verwendungszweck(text) == "2350119018139 Erst.: 09/2026 A + 10/2026 B"
    )


def test_extract_verwendungszweck_keeps_compact_period_suffix() -> None:
    text = "1234567890123 Erst.: 09/2026A + 10/2026B"

    assert extract_verwendungszweck(text) == "1234567890123 Erst.: 09/2026A + 10/2026B"


def test_extract_verwendungszweck_returns_empty_string_without_match() -> None:
    assert extract_verwendungszweck("Kassenzeichen 2350119018139") == ""
