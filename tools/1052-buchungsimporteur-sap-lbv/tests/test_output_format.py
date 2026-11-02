"""Tests für die wählbare Importstruktur (bisherige Vorlage vs. S/4HANA)."""

from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from buchungsimporteur.excel.writer import (
    S4HANA_HEADER_MAPPING,
    OutputFormat,
    create_s4hana_template_columns,
    create_sap_template_columns,
)
from buchungsimporteur.transform.processor import DataProcessor

# Kopfzeile aus "Excelstruktur_Vorlage_KU.xlsx" (Blatt "neue_Vorlage_KU", A1:AL1)
EXPECTED_S4HANA_HEADER = (
    "BELNR GJAHR ART BUKRS BLART BUZEI REDAT BUDAT POPER XBLNR BKTXT KUNNR LIFNR "
    "SGTXT ZUONR ZLSCHL ZTERM MABER GSBER MWSKZ SHKZG DMBTR WMWST HKONT KOSTL "
    "AUFNR POSID GEBER WAERS REF_KEY_1 GrpId Status Icon Ergebnis Zeile Fehler "
    "Warnungen Informationen"
).split()


def _write_source(path: Path) -> None:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.append(["Belegtyp", "Betrag", "C", "Datum", "E", "Referenz", "Text"])
    worksheet.append(["Vergütung", "-1234,50", "", "01.10.2026", "", "R-1", "Test"])
    workbook.save(path)


def _read_rows(path: Path) -> tuple[list[object], list[object]]:
    worksheet = load_workbook(path)["Buchungsdaten"]
    header = [cell.value for cell in worksheet[1]]
    first_data_row = [cell.value for cell in worksheet[2]]
    return header, first_data_row


def test_s4hana_columns_match_template_and_legacy_order() -> None:
    assert create_s4hana_template_columns() == EXPECTED_S4HANA_HEADER
    assert len(create_sap_template_columns()) == len(EXPECTED_S4HANA_HEADER)
    assert S4HANA_HEADER_MAPPING["Belegnummer"] == "BELNR"
    assert S4HANA_HEADER_MAPPING["Betrag Hausw"] == "DMBTR"
    assert S4HANA_HEADER_MAPPING["Referenzschl 1"] == "REF_KEY_1"


@pytest.mark.parametrize(
    ("output_format", "expected_header"),
    [
        (OutputFormat.S4HANA, EXPECTED_S4HANA_HEADER),
        (OutputFormat.LEGACY, create_sap_template_columns()),
    ],
)
def test_process_file_writes_selected_header(
    tmp_path: Path, output_format: OutputFormat, expected_header: list[str]
) -> None:
    source = tmp_path / "input.xlsx"
    output = tmp_path / "output.xlsx"
    _write_source(source)

    DataProcessor().process_file(source, output, output_format)

    header, row = _read_rows(output)
    assert header == expected_header
    # Betrag (Spalte V) bleibt unabhängig vom Format eine echte Zahl
    assert isinstance(row[21], float)


def test_process_file_defaults_to_s4hana(tmp_path: Path) -> None:
    source = tmp_path / "input.xlsx"
    output = tmp_path / "output.xlsx"
    _write_source(source)

    DataProcessor().process_file(source, output)

    header, _ = _read_rows(output)
    assert header == EXPECTED_S4HANA_HEADER


def test_formats_differ_only_in_header(tmp_path: Path) -> None:
    source = tmp_path / "input.xlsx"
    _write_source(source)
    new_path = tmp_path / "new.xlsx"
    old_path = tmp_path / "old.xlsx"

    processor = DataProcessor()
    processor.process_file(source, new_path, OutputFormat.S4HANA)
    processor.process_file(source, old_path, OutputFormat.LEGACY)

    new_ws = load_workbook(new_path)["Buchungsdaten"]
    old_ws = load_workbook(old_path)["Buchungsdaten"]
    new_body = [[c.value for c in r] for r in new_ws.iter_rows(min_row=2)]
    old_body = [[c.value for c in r] for r in old_ws.iter_rows(min_row=2)]
    assert new_body == old_body
