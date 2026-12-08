from datetime import date

import pandas as pd

from app.parser import parse_workbook


def test_parser_normalizes_values(tmp_path):
    path = tmp_path / "source.xlsx"
    pd.DataFrame({
        " Codice AIC ": ["00123 ", None],
        "Nome Commerciale": [" Farmaco ", "Ignored"],
        "Principio Attivo": [" Principio ", None],
        "Data Inizio Carenza": ["01/02/2025", None],
        "Data Presunta Fine Carenza": [None, None],
        "Motivo": [" Produzione ", None],
    }).to_excel(path, index=False)
    rows = parse_workbook(path)
    assert len(rows) == 1
    assert rows[0].aic == "00123"
    assert rows[0].start_date == date(2025, 2, 1)
    assert rows[0].name == "Farmaco"


def test_parser_handles_aifa_csv_preamble_and_legacy_encoding(tmp_path):
    path = tmp_path / "source.csv"
    path.write_bytes((
        "Nota sulla lista;;;;\n"
        "Elenco aggiornato;;;;\n"
        "Nome medicinale;Codice AIC;Principio attivo;Data inizio;Fine presunta;Motivazioni\n"
        "Farmaco;00123;Principio;01/02/2025;;Problemi produttivi\n"
    ).encode("cp1252"))
    rows = parse_workbook(path)
    assert rows == [rows[0]]
    assert rows[0].aic == "00123"
    assert rows[0].reason == "Problemi produttivi"
