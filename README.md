# Improvement of "Artificial Intelligence, Productivity, and the Workforce: Evidence from Corporate Executives" (Baslandze and others)

NBER Working Paper 34984, March 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our results, and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published the coded survey answers (a dashboard page) and no code | the authors' data are linked, not copied |
| `improved/` | Python code that computes the paper's Negative Exposure Index by occupation group (Table 6) and by sector (Table 7) from the dashboard, the comparison with the printed tables, a test on made-up files, and the list of choices | the census project |

## How to get the data

Download the authors' dashboard page, https://people.duke.edu/~jgraham/CFO_Survey_AI_Dashboard.html (one HTML file),
into `improved/inputs/`. Its sha256 on 10 December 2026 is in `improved/inputs/SOURCES.tsv`. The page states no licence,
so this repository does not copy it.

## Running

Python 3, standard library only. From `improved/`:

    python3 code/nei.py --dashboard inputs/CFO_Survey_AI_Dashboard.html --out out/main
    python3 code/checks.py out
    python3 test/run_test.py

The switches and the variants are listed in `improved/README.md`. The census project ran the first command again from
this repository's copy: all four output files came out byte for byte the same as the ones here.
