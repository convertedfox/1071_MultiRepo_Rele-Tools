"""Briefdatum vs. Zahlungsziel im LBV-Extraktor (1049); erfundene Daten."""

from __future__ import annotations

import pytest

from dashboard.integrations.base import ToolKey, register_tool_import_paths

register_tool_import_paths(ToolKey.PDF_1049)

from main import extract_letter_date  # type: ignore  # noqa: E402


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Beschriftetes Briefdatum, Zahlungsziel danach (bisheriges Layout)
        (
            "Datum: 29.12.2025\n"
            "Es wird gebeten, den Betrag in Höhe von 1,00 EUR bis zum 15.01.2026 auf",
            "29.12.2025",
        ),
        # Zahlungsziel steht VOR dem Briefdatum (Fehlerfall 7010)
        (
            "Es wird gebeten, den Betrag in Höhe von 1,00 EUR bis zum 15.01.2026 auf\n"
            "Datum: 29.12.2025",
            "29.12.2025",
        ),
        # Unbeschriftetes Briefdatum hinter dem Ort
        (
            "Fellbach 03.11.2025\n"
            "Es wird gebeten, den Betrag in Höhe von 1,00 EUR bis zum 17.11.2025 auf",
            "03.11.2025",
        ),
        # Unbeschriftet, Zahlungsziel zuerst
        (
            "Es wird gebeten, den Betrag in Höhe von 1,00 EUR bis zum 17.11.2025 auf\n"
            "Fellbach 03.11.2025",
            "03.11.2025",
        ),
        # Zahlungsziel mit Zeilenumbruch zwischen "bis zum" und Datum
        (
            "den Betrag bis zum\n15.01.2026 auf das Konto\nFellbach 29.12.2025",
            "29.12.2025",
        ),
        # Nur ein Zahlungsziel, kein Briefdatum
        ("den Betrag bis zum 15.01.2026 auf das Konto", None),
        # Gar kein Datum
        ("kein Datum vorhanden", None),
    ],
)
def test_extract_letter_date_ignores_payment_deadline(
    text: str, expected: str | None
) -> None:
    assert extract_letter_date(text) == expected
