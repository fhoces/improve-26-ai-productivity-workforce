# Negative Exposure Index of Baslandze et al. (2026), recomputed from the authors' dashboard

Study: Salome Baslandze, Zachary Edwards, John Graham, Ty McClure, Brent H. Meyer, Michael Sparks, Sonya R. Waddell
and Daniel Weitz, "Artificial Intelligence, Productivity, and the Workforce: Evidence from Corporate Executives",
NBER Working Paper 34984, March 2026 (also Atlanta Fed Working Paper 2026-4).

The authors published the coded survey answers in a dashboard page and no code. This folder holds code, written
from the paper, that computes Table 6 (the index by occupation group) and Table 7 (share of firms exposed and the
index by sector) from those coded answers, and compares them with the printed tables.

## Input

- `inputs/CFO_Survey_AI_Dashboard.html`: the authors' dashboard, one self-contained HTML page with a JavaScript data
  object (743 responses; per response: sector, SOC groups named as replaced and as enhanced with the text fragments,
  task categories, a no-replacement flag). Public, at https://people.duke.edu/~jgraham/CFO_Survey_AI_Dashboard.html .
  Fetched by script on 2026-12-10; address, date and sha256 in `inputs/SOURCES.tsv`. Its licence is not stated:
  fetch it from the address above rather than redistributing the copy.
- Nothing else. The research assistants' coding of free text to SOC groups is taken as the authors published it.

## Scripts

- `code/nei.py`: parses the data object, runs a parser gate (recounts 185 aggregates the dashboard ships, from the
  per-response records; all must be equal, otherwise it stops), then writes `table6.csv`, `table7.csv`,
  `summary.json` and `parser_gate.txt` to the output folder. Python 3, standard library only.
- `code/checks.py`: compares the default run and the variants with the printed tables; writes `out/checks.txt` and
  `out/variants.csv`.
- `test/run_test.py`: builds a made-up dashboard file in a temporary folder (header line "MADE UP, FOR EXECUTION
  ONLY") with planted counts and checks the code's rules; writes passed or failed to `test/RESULT.txt`.

## Switches of nei.py

- `--both replace|count-both|drop`: a SOC group a firm names both as replaced and as enhanced. Default `replace`
  (footnote 18 of the paper).
- `--sample all|panel`: all responses (default) or only the responses not hidden on the dashboard's cards.
- `--threshold N` (default 20) and `--threshold-before` (count mentions before the footnote 18 rule).
- `--t7-level firms|pairs`: Table 7 index with each firm counted once (default) or per firm and group pair.
- `--no-gate`: skip the parser gate. Used for the variants, after the gate passed on the same file, and for the test.

## How to run

    python3 code/nei.py --dashboard inputs/CFO_Survey_AI_Dashboard.html --out out/main
    for v in "count-both:--both count-both" "drop:--both drop" "panel:--sample panel" \
             "panel_countboth:--sample panel --both count-both" "threshold_before:--threshold-before" \
             "t7pairs:--t7-level pairs"; do
      n=${v%%:*}; args=${v#*:}
      python3 code/nei.py --dashboard inputs/CFO_Survey_AI_Dashboard.html --out out/variants/$n --no-gate $args
    done   # bash; in zsh write ${=args}
    python3 code/checks.py out
    python3 test/run_test.py

## Outputs

`out/main/` (default run), `out/variants/` (diagnostics), `out/checks.txt` (each pair of numbers and the verdict),
`out/variants.csv`, `out/choices.tsv` (every choice the paper does not settle, with the evidence).
