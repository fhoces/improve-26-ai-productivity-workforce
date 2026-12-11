# Improvement report: Artificial Intelligence, Productivity, and the Workforce

| | |
|---|---|
| Study | Artificial Intelligence, Productivity, and the Workforce: Evidence from Corporate Executives |
| Authors | Salome Baslandze, Zachary Edwards, John Graham, Ty McClure, Brent H. Meyer, Michael Sparks, Sonya R. Waddell and Daniel Weitz, 2026 |
| Version used | NBER Working Paper 34984, March 2026 |
| Census score before | 4 of 7: the authors' coded answers are public, no code; by the census rule that scores the more open of two outputs, the level rests on the exposure index of Table 6; the headline, Table 5, at 3 of 7 |
| Census score after | 6 of 7: Table 6 recomputed from the authors' processed data with code written by the census project, main output within 4 percent; marks "our code" and "the authors' coded answers (processed data)" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 6.28 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper asks financial executives which occupations AI is replacing and which it is enhancing, and condenses the
answers into a Negative Exposure Index: replacement mentions over enhancement mentions, by occupation group. The
authors publish the coded answers in a dashboard and no code. This repository computes the index from that dashboard.
The main output, the index for office and administrative support, comes out at 1.988 against 2.025 printed (1.8
percent lower), and the eight groups the paper prints come out in the printed order. It cannot reach 7 of 7, because
the coding of free-text answers to occupation groups was done by hand by the authors' assistants.

## 2. What the authors published
The coded answers of 743 responses in a public dashboard page, and no code. See `original/README.md`.

## 3. What was improved
`improved/code/nei.py` reads the dashboard's data object, recounts 185 totals the dashboard itself shows (all equal: a
check that the data were read right), then writes Table 6 (index by occupation group, groups with at least 20 mentions)
and Table 7 (share of firms exposed and the index by sector). `improved/code/checks.py` compares them with the paper.

## 4. How it was checked
- Table 6, ours against printed: office and administrative support 1.988 against 2.025 (the main output, within 4
  percent); business and financial 0.786 against 0.829; computer and information technology 0.560 against 0.596;
  legal 0.500 against 0.471; production 0.300 against 0.308; sales 0.277 against 0.298; management 0.130 against
  0.138; architecture and engineering 0.100 against 0.100.
- One difference: a ninth group, transportation and material moving (index 1.500), reaches exactly the paper's
  threshold of 20 mentions in our count and would appear in the table; the paper does not print it. The project lead
  ruled that the main output's match decides the level.
- Table 7: share exposed and index equal to three decimals in 6 of 13 sectors; others differ (finance and insurance:
  share 0.602 against 0.582, index 0.918 against 1.100), most likely because the paper's data were cleaned differently
  from the dashboard's.
- A test on made-up files with planted counts passes. The census project ran the code again from this repository's
  copy with the same outputs.

## 5. What it does not do
It does not reproduce the headline, Table 5 (employment change from AI in 2026), whose firm-level answers are not
public. It does not explain the printed count of 536 firms naming an enhanced group, or the sectors of Table 7 that
differ.

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`. The main ones: all 743 responses are used (the dashboard says its totals include
the responses it hides); a group named both as replaced and as enhanced by one firm counts as replaced (the paper's
footnote 18; switching it off gives 1.425, outside the band); one mention per firm and group; the threshold of 20 is
applied after that rule; the Table 7 index is computed at firm level (six printed cells then match exactly).

## 7. How to get the data
The dashboard page at https://people.duke.edu/~jgraham/CFO_Survey_AI_Dashboard.html. Its licence is not stated, so it
is not copied here.

## 8. How to run it
Python 3, standard library only; three commands in the README.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: our tables, the
variants and the checks. `improved/test/`: the test on made-up files. `improved/inputs/SOURCES.tsv`: the dashboard's
address and hash.
