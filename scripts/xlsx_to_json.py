#!/usr/bin/env python3
"""Convert the BukoClubo book-club spreadsheet into data/books.json.

Reads the "Books" worksheet (falls back to the first worksheet), locates the
header row (the one containing "Book title"), and maps known columns to a
stable JSON schema used by the dashboard (index.html). Any extra columns to
the right of "Avg" are treated as individual member ratings, so adding a new
club member column in the spreadsheet just works without code changes.
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "books.xlsx"
OUT = ROOT / "data" / "books.json"

FIXED_COLUMNS = {
    "Book title": "title",
    "Author": "author",
    "Release Year": "releaseYear",
    "Release Decade": "releaseDecade",
    "Genre": "genre",
    "Pages": "pages",
    "Nominated by": "nominatedBy",
    "Meeting date": "meetingDate",
    "Meeting location": "meetingLocation",
    "Avg": "avgRating",
}


def to_iso_date(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return None


def main():
    if not SRC.exists():
        print(f"Source workbook not found: {SRC}", file=sys.stderr)
        sys.exit(1)

    wb = openpyxl.load_workbook(SRC, data_only=True)
    ws = wb["Books"] if "Books" in wb.sheetnames else wb.worksheets[0]

    rows = list(ws.iter_rows(values_only=True))

    header_row_idx = None
    for idx, row in enumerate(rows):
        if row and row[0] == "Book title":
            header_row_idx = idx
            break
    if header_row_idx is None:
        print("Could not find a header row containing 'Book title'", file=sys.stderr)
        sys.exit(1)

    headers = rows[header_row_idx]
    col_map = {}
    rater_columns = []
    for i, h in enumerate(headers):
        if h is None or h == "":
            continue
        if h in FIXED_COLUMNS:
            col_map[i] = FIXED_COLUMNS[h]
        else:
            rater_columns.append((i, str(h)))

    # Use display text for the title column so book titles that look like
    # numbers or dates (e.g. "1984", "11/28/1963") aren't corrupted by
    # Excel's automatic type coercion.
    title_col_idx = next((i for i, name in col_map.items() if name == "title"), 0)

    books = []
    for row in rows[header_row_idx + 1 :]:
        if not row or row[0] in (None, ""):
            continue

        book = {"ratings": {}}
        for i, value in enumerate(row):
            if i == title_col_idx:
                # Prefer the human-readable displayed text when the underlying
                # value was coerced to a date by Excel (e.g. the title
                # "11/28/1963" would otherwise become a date serial number).
                if isinstance(value, (datetime, date)):
                    book["title"] = _format_display(value)
                else:
                    book["title"] = str(value)
                continue
            if i in col_map:
                key = col_map[i]
                if key == "meetingDate":
                    book[key] = to_iso_date(value)
                else:
                    book[key] = value
            else:
                for ci, name in rater_columns:
                    if ci == i:
                        book["ratings"][name] = value

        books.append(book)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(books)} books to {OUT}")


def _format_display(value):
    """Format a date/datetime the way Excel would display a short date (M/D/YYYY)."""
    return f"{value.month}/{value.day}/{value.year}"


if __name__ == "__main__":
    main()
