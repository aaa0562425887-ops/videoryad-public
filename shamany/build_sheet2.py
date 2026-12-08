#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собрать .xlsx из JSON (headers+sheets) — выполняется в GitHub Actions, не локально.

    python3 build_sheet2.py sheet_round2.json out.xlsx
"""
import json
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter


def main():
    src, out = sys.argv[1], sys.argv[2]
    data = json.load(open(src, encoding="utf-8"))
    headers = data["headers"]
    wb = Workbook()
    wb.remove(wb.active)
    for sheet in data["sheets"]:
        ws = wb.create_sheet(title=sheet["name"][:31])
        ws.append(headers)
        for c in range(1, len(headers) + 1):
            ws.cell(row=1, column=c).font = Font(bold=True)
        widths = [22, 44, 26, 30, 22, 60]
        for i, w in enumerate(widths[: len(headers)], 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in sheet["rows"]:
            ws.append(row)
            r = ws.max_row
            for c in range(1, len(headers) + 1):
                ws.cell(row=r, column=c).alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(out)
    print("OK", out)


if __name__ == "__main__":
    main()
