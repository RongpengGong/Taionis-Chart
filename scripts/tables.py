"""Write native, literal cells; formula creation is never inferred from imported text."""

import csv
import math
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from shared import require


def literal(c, v):
    if isinstance(v, str):
        require(len(v) <= 32767, "Cell text exceeds Excel limit")
    if isinstance(v, float):
        require(math.isfinite(v), "Nonfinite number")
    c.value = v
    if isinstance(v, str):
        c.data_type = "s"


def records(path, sheet=None):
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        wb = load_workbook(path, read_only=True, data_only=False)
        require(sheet or len(wb.sheetnames) == 1, "Choose data sheet")
        ws = wb[sheet] if sheet else wb.active
        data = []
        for row in ws.iter_rows():
            require(
                not any(c.data_type in ("e", "f") for c in row),
                "Use a values-only copy of input data",
            )
            data.append(
                [
                    c.value.isoformat() if hasattr(c.value, "isoformat") else c.value
                    for c in row
                ]
            )
        wb.close()
    else:
        require(path.suffix.lower() in (".csv", ".tsv"), "Use CSV, TSV or XLSX")
        with path.open(encoding="utf-8-sig", newline="") as f:
            data = list(
                csv.reader(f, delimiter="\t" if path.suffix.lower() == ".tsv" else ",")
            )
    require(len(data) > 1, "Missing header or rows")
    fields = [str(c or "").strip() for c in data[0]]
    require(
        all(fields) and len(set(fields)) == len(fields),
        "Headers must be unique and nonempty",
    )
    require(all(len(r) == len(fields) for r in data[1:]), "Ragged table")
    return [dict(zip(fields, row)) for row in data[1:]]


def sheet(headers, rows, widths, name="Review"):
    wb = Workbook()
    ws = wb.active
    ws.title = name
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False
    for i, rec in enumerate([headers, *rows], 1):
        for j, value in enumerate(rec, 1):
            c = ws.cell(i, j)
            literal(c, value)
            c.fill = PatternFill(
                "solid",
                fgColor="153451" if i == 1 else ("EDF5FB" if i % 2 == 0 else "FFFFFF"),
            )
            c.font = Font(
                name="Arial",
                size=11,
                color="FFFFFF" if i == 1 else "163853",
                bold=i == 1,
            )
            c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[i].height = (
            30
            if i == 1
            else min(
                240,
                max(
                    32,
                    16
                    * max(
                        math.ceil(len(str(v)) * 1.65 / w) for v, w in zip(rec, widths)
                    ),
                ),
            )
        )
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    return wb


def check_rows(path, count):
    ws = load_workbook(path).active
    require(ws.max_row == count + 1, "Review row count changed")
    require(
        not any(c.data_type == "f" for row in ws for c in row), "Unexpected formula"
    )
