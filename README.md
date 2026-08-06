# BukoClubo Dashboard 📚

A tiny, free-forever dashboard for our book club's reading stats, built with
plain HTML/JS + [Vega-Lite](https://vega.github.io/vega-lite/) and hosted on
**GitHub Pages**.

**Live site:** https://\<your-github-username\>.github.io/bukoclubo.data/

## How it works

- `data/books.xlsx` is the source spreadsheet (exported/maintained in Excel).
- A GitHub Action (`.github/workflows/convert-data.yml`) runs `scripts/xlsx_to_json.py`
  every time `data/books.xlsx` is pushed to `main`, regenerating `data/books.json`
  and committing it back to the repo automatically.
- `index.html` fetches `data/books.json` at page load and renders 8 charts:
  - Books by genre
  - Books by author
  - Pages by genre
  - Pages by Nominated by
  - Average rating by Nominated by
  - Books by release decade
  - Meetings by location
  - Average rating distribution (plus overall average rating as a KPI)

## Updating the data

1. Edit `data/books.xlsx` (keep the "Books" worksheet/table structure: columns
   `Book title`, `Author`, `Release Year`, `Release Decade`, `Genre`, `Pages`,
   `Nominated by`, `Meeting date`, `Meeting location`, `Avg`, plus one column
   per club member rating).
2. Commit and push the updated `data/books.xlsx` to `main`.
3. The GitHub Action regenerates `data/books.json` automatically — no local
   scripts needed. GitHub Pages picks up the change within a minute or two.

### Running the conversion locally (optional)

```bash
pip install -r scripts/requirements.txt
python scripts/xlsx_to_json.py
```

## Enabling GitHub Pages (one-time setup)

Settings → Pages → Build and deployment → Source: **Deploy from a branch** →
Branch: `main` / `/(root)`.
