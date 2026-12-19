# Austin zoning rule extraction - single model, two passes

SF-3 front setback: **25 ft** by the base table (25-2-492(D)), **15 ft** for a duplex or a two- to three-unit project (25-2-773(B)(2)), **10 ft** on a small lot (25-2-779(F)(4)(c)).
A summary that gives a flat 25 ft is wrong for both of the common cases.
That is the whole point of this repo, and the reason every number here carries its clause and its quote.

## The problem

A city's site rules are not one number per metric: they are a base value plus overrides, and most extraction attempts collapse them to one number and are wrong on the common cases. This repo measures how often a model gets that right, with the clause for every answer.

## Scores

| split | gold rules | pass A | pass B |
| --- | --- | --- | --- |
| SF-3 core | 39 | 32 (82%) | 31 (79%) |
| Subchapter F | 7 | 7 (100%) | 1 (14%) |
| Definitions | 2 | 2 (100%) | 2 (100%) |
| MF-2 (unseen) | 5 | 5 (100%) | - |

The MF-2 score shows the pipeline carries a second district end to end; it is not a generalisation result, because its key is five rules and was built by the same reader.

28 of 28 chunks extracted, 242 records, 242 of 242 quotes verbatim.

Read the caveats before the table: single model; pass B is a second instruction, not an independent reader; the MF-2 key is small and hand-built from the same table as its extraction; the definitions chunks have few gold counterparts by nature.

## How to run offline
```
python3 score.py gold/sf3_key.json self
python3 score.py gold/mf2_key.json mf2
```
No keys, no network. `score.py` checks every predicted quote against `chunks/chunks.json`.

## Layout
- `gold/sf3_key.json` 48 verified rules + 6 conflict rules (Supplement 175)
- `gold/mf2_key.json` 5-rule hand-built MF-2 key
- `chunks/chunks.json` 28 chunks with clause ids and breadcrumbs
- `self/` per-pass extraction, one file per chunk per pass
- `report.md`, `report.html`, `split_scores.json`
- `score.py` offline scorer; `extractor.py`, `providers.py`, `agreement.py`, `mkprompts.py`, `schema.json` the API harness kept for a later two-model run

## Out of scope
Watershed and Environmental Criteria Manual impervious limits, compatibility standards, historic and neighborhood overlays, and districts other than SF-3 and MF-2. 25-2-561 is titled MF-2 in the code; the brief called it MF-1.
