# Single-model extraction report

Reader: me. Two passes per chunk, one file per pass. Pass A is provision-led; pass B is a second instruction, not an independent reader.

Corpus: 28 of 28 chunks, 242 records, 242 of 242 quotes verbatim (100%).

## Score table

| split | gold rules | pass A | pass B | caveat |
| --- | --- | --- | --- | --- |
| SF-3 core (25-2-492, -555, -773, -778, -779, -513) | 39 | 32 (82%) | 31 (79%) | pass B reused pass A's provision list, so agreement is a ceiling |
| Subchapter F (1.1-3.5) | 7 | 7 (100%) | 1 (14%) | pass B is a cold read; it missed the 2.1 and 2.2 headline numbers |
| Definitions (25-1-21, 25-1-22, 25-1-23, 25-2-57) | 2 | 2 (100%) | 2 (100%) | few gold counterparts by nature: the key covers two definition rules |
| MF-2 (25-2-561) unseen | 5 | 5 (100%) | - | 5-metric hand-built key, read from the same table as the extraction |

## What this is not

- It is a single model. There is no second provider and no independent reader. Pass B is a different instruction over the same text by the same reader, so agreement between passes measures prompt sensitivity, not truth.
- The MF-2 key is five metrics, hand-built, and read from the same table as the extraction. 5 of 5 there shows the pipeline carries a second district end to end; it is not evidence of generalization.
- The definitions chunks have few gold counterparts by nature: the key covers only the BUILDING COVERAGE and IMPERVIOUS COVER definitions, so 2 of 2 is a narrow result.
- Two-pass agreement figures: SF-3 core 95.7% (ceiling, pass B derived from pass A), Subchapter F 5.4% exact-key / 52.4% metric-level, definitions 68.6%.

## Not done
- Nothing in the chunk corpus. The unseen district run covers one district only (MF-2), five metrics.
- Out of scope: watershed and Environmental Criteria Manual impervious limits, compatibility standards, historic and neighborhood overlays.
