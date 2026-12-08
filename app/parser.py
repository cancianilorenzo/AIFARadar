from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import io
from pathlib import Path
import re
import unicodedata

import pandas as pd


class SpreadsheetFormatError(ValueError):
    """The AIFA workbook did not contain the required columns."""


@dataclass(frozen=True)
class ShortageRow:
    aic: str
    name: str
    active_principle: str | None
    presentation: str | None
    start_date: date | None
    expected_end_date: date | None
    reason: str | None


def _header(value: object) -> str:
    value = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "", value.lower())


COLUMN_ALIASES = {
    "aic": {"codiceaic", "aic"},
    "name": {"nomecommerciale", "nomemedicinale", "denominazione", "farmaco"},
    "active_principle": {"principioattivo", "principiattivi"},
    "presentation": {"formafarmaceuticaedosaggio", "formafarmaceutica", "confezione"},
    "start_date": {"datainiziocarenza", "iniziocarenza", "datainizio"},
    "expected_end_date": {"datapresuntafinecarenza", "finecarenzapresunta", "datapresuntafine", "finepresunta"},
    "reason": {"motivo", "motivocarenza", "motivazioni", "motivazione"},
}


def _clean_text(value: object) -> str | None:
    if pd.isna(value):
        return None
    cleaned = str(value).strip()
    return cleaned or None


def _clean_aic(value: object) -> str | None:
    text = _clean_text(value)
    if not text:
        return None
    # Excel frequently turns numeric AIC values into floats; preserve leading zeros
    # when they appear in textual cells and strip only a synthetic trailing .0.
    return re.sub(r"\.0$", "", text)


def _clean_date(value: object) -> date | None:
    if pd.isna(value) or not str(value).strip():
        return None
    parsed = pd.to_datetime(value, errors="coerce", dayfirst=True)
    return None if pd.isna(parsed) else parsed.date()


def parse_workbook(path: str | Path) -> list[ShortageRow]:
    path = Path(path)
    if path.suffix.lower() == ".csv":
        # The current AIFA CSV is Windows-1252 encoded and starts with two
        # explanatory rows. Detect the actual header instead of depending on
        # a fixed number of preamble rows.
        raw = None
        for encoding in ("utf-8-sig", "cp1252", "latin1"):
            try:
                raw = path.read_text(encoding=encoding)
                break
            except UnicodeDecodeError:
                continue
        if raw is None:
            raise SpreadsheetFormatError("Unable to decode AIFA CSV")
        header_row = next((index for index, line in enumerate(raw.splitlines()) if "codiceaic" in _header(line)), None)
        if header_row is None:
            raise SpreadsheetFormatError("Missing AIFA CSV header row")
        delimiter = ";" if ";" in raw.splitlines()[header_row] else ","
        frame = pd.read_csv(io.StringIO(raw), dtype=object, sep=delimiter, engine="python", header=header_row)
    else:
        frame = pd.read_excel(path, dtype=object)
    normalized_headers = {_header(column): column for column in frame.columns}
    resolved: dict[str, object] = {}
    for field, aliases in COLUMN_ALIASES.items():
        column = next((normalized_headers[alias] for alias in aliases if alias in normalized_headers), None)
        if column is None and field in {"aic", "name"}:
            raise SpreadsheetFormatError(f"Missing required AIFA column for {field}")
        resolved[field] = column

    rows: list[ShortageRow] = []
    seen_aics: set[str] = set()
    for _, row in frame.iterrows():
        aic = _clean_aic(row[resolved["aic"]])
        name = _clean_text(row[resolved["name"]])
        if not aic or not name or aic in seen_aics:
            continue
        seen_aics.add(aic)
        rows.append(ShortageRow(
            aic=aic,
            name=name,
            active_principle=_clean_text(row[resolved["active_principle"]]) if resolved["active_principle"] else None,
            presentation=_clean_text(row[resolved["presentation"]]) if resolved["presentation"] else None,
            start_date=_clean_date(row[resolved["start_date"]]) if resolved["start_date"] else None,
            expected_end_date=_clean_date(row[resolved["expected_end_date"]]) if resolved["expected_end_date"] else None,
            reason=_clean_text(row[resolved["reason"]]) if resolved["reason"] else None,
        ))
    return rows
