"""Tests fuer numerische Excel-Ausgabeformate."""

from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from buchungsimporteur.excel.writer import ExcelWriter


def test_writer_exports_amount_cells_as_numeric_values(tmp_path: Path) -> None:
    """Betragsspalten werden als echte Zahlenzellen gespeichert."""
    output_path = tmp_path / "export.xlsx"
    writer = ExcelWriter(output_path)
    df = pd.DataFrame(
        {
            "Betrag Hausw": ["1.234,50"],
            "Steuerbetrag": [""],
            "Position": ["1"],
            "Zeile": ["2"],
        }
    )

    writer.write_data(df)

    workbook = load_workbook(output_path)
    worksheet = workbook["Buchungsdaten"]

    assert worksheet["A2"].data_type == "n"
    assert worksheet["A2"].value == 1234.5
    assert worksheet["A2"].number_format == "#,##0.00"
    assert worksheet["C2"].data_type == "n"
    assert worksheet["C2"].value == 1
    assert worksheet["D2"].data_type == "n"
    assert worksheet["D2"].value == 2


def test_writer_exports_date_cells_as_real_dates(tmp_path: Path) -> None:
    """Datumsspalten werden als echte Excel-Datumszellen gespeichert."""
    output_path = tmp_path / "export.xlsx"
    writer = ExcelWriter(output_path)
    df = pd.DataFrame(
        {
            "Rechnungsdatum": ["29.12.2025"],
            "Buchungsdatum": ["01.01.2026"],
        }
    )

    writer.write_data(df)

    worksheet = load_workbook(output_path)["Buchungsdaten"]

    assert worksheet["A2"].is_date
    assert worksheet["A2"].value == datetime(2025, 12, 29)
    assert worksheet["A2"].number_format == "DD.MM.YYYY"
    assert worksheet["B2"].is_date
    assert worksheet["B2"].value == datetime(2026, 1, 1)


def test_writer_keeps_unparseable_date_text(tmp_path: Path) -> None:
    """Nicht parsebare Datumswerte bleiben unverändert als Text erhalten."""
    output_path = tmp_path / "export.xlsx"
    writer = ExcelWriter(output_path)
    df = pd.DataFrame({"Rechnungsdatum": ["unbekannt"]})

    writer.write_data(df)

    worksheet = load_workbook(output_path)["Buchungsdaten"]

    assert worksheet["A2"].value == "unbekannt"
    assert not worksheet["A2"].is_date
