# T-255 · Does a whale that keeps calling silence the others?

**Retire this lead. It disappears once the baseline knows when the recording's marks began.** Corrected after review: equal-date gain **+0.00124** on seven development dates (positive on 4/7), p = 0.0010 for a shuffled cue and 0.0060 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00950 (4/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #255](https://github.com/DenisSergeevitch/whales2human/pull/255) · [Frozen plan](../../experiments/floor-holding-plan.md) · [Replay](../../experiments/README.md#t-255) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Like a speaker holding the floor, a whale calling repeatedly could keep others quiet. **Rival:** The others' silence follows their own recent activity. A caller's run only reflects that nobody else is calling.

- **Cue.** The number of the caller's own codas that started in the 30 s before the cue.
- **Outcome.** No other role has an annotated coda start in the 10 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/floor-holding-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/bf5bcc9716a225d3396571d1c5f089f803cc04c6/theories/current/floor-holding.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/bf5bcc9716a225d3396571d1c5f089f803cc04c6/experiments/floor_holding.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,496 | +0.00097 | 4/7 | +0.1064 | 0.0050 | not run | +0.00916 (4/6) | inconclusive |
| **Corrected, 2026-12-22** | 1,496 | +0.00124 | 4/7 | +0.1104 | 0.0010 | 0.0060 | +0.00950 (4/6) | inconclusive |
| Corrected, only windows with another mark in the following 10 s | 1,440 | +0.00120 | 5/7 | +0.1175 | 0.0010 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,496 | −0.00049 | 2/7 | +0.0194 | 0.7193 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 287, 'calls': 2491, 'eligible': 1496, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 124, 'calls': 592, 'eligible': 331, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 62 | 22 | 0.19411 | 0.19301 | +0.00110 |
| sw114b | 2014-04-24 | 25 | 7 | 0.06275 | 0.06553 | −0.00278 |
| sw119a | 2014-04-29 | 65 | 48 | 0.17789 | 0.17545 | +0.00243 |
| sw061b | 2015-03-02 | 832 | 209 | 0.13931 | 0.13525 | +0.00406 |
| sw078a | 2015-03-19 | 104 | 20 | 0.14639 | 0.14901 | −0.00263 |
| sw085a | 2015-03-26 | 220 | 34 | 0.12691 | 0.12692 | −0.00001 |
| sw090a | 2015-03-31 | 188 | 72 | 0.21210 | 0.20560 | +0.00649 |
| sw091b | later | 71 | 23 | 0.09134 | 0.08741 | +0.00393 |
| sw097a | later | 29 | 12 | 0.20456 | 0.17690 | +0.02766 |
| sw100b | later | 102 | 21 | 0.16125 | 0.14889 | +0.01236 |
| sw115b | later | 34 | 10 | 0.16679 | 0.17215 | −0.00536 |
| sw133b | later | 80 | 25 | 0.09675 | 0.09788 | −0.00113 |
| sw134a | later | 15 | 0 | 0.11702 | 0.09751 | +0.01952 |

- **Equal-date gain** +0.00124, positive on 4/7 development dates. Dropping each date gives +0.00036 to +0.00191.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00024, 95th percentile +0.00031. p = 0.0010.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00023, 95th percentile +0.00043. p = 0.0060.
- **Pooled coefficient** +0.1104 (expected positive).
- **Later dates** (reuse check): +0.00950, positive on 4/6.

**Reading.** The frozen lead does not survive. When no other role has been marked yet, the frozen baseline assumes 60 s of quiet even if the marks began seconds ago, and the caller's own 30 s count then also measures how long the recording has been marked. Once the baseline knows when the marks began, the gain turns negative (−0.00049 on 2/7 dates, shuffle p = 0.72). [@lemonleks](https://github.com/lemonleks) found this in an [audit posted on this PR](https://github.com/DenisSergeevitch/whales2human/pull/255), made for [#343](https://github.com/DenisSergeevitch/whales2human/pull/343), and this independent rerun agrees.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 1791 | sw085a, role 1, 5 | +10.000 | 0 | 0.1308 | 0.3081 | +0.1773 |
| hurt | 3452 | sw119a, role 3, 5 | +0.000 | 1 | 0.5915 | 0.7299 | +0.1384 |
| hurt | 2080 | sw090a, role 3, 5 | +0.000 | 1 | 0.5509 | 0.6749 | +0.1240 |
| helped | 3428 | sw119a, role 2, 5 | +8.000 | 1 | 0.4095 | 0.2777 | −0.1318 |
| helped | 204 | sw061b, role 2, 6 | +8.000 | 1 | 0.5563 | 0.4260 | −0.1303 |
| helped | 3224 | sw106a, role 1, 11 | +0.000 | 0 | 0.5730 | 0.4453 | −0.1277 |

## Transfer to three new dates

**Descriptive only. The p-values, the verdicts and the power of this transfer are withdrawn.** Without knowing when the marks began, the rule gains +0.00282. With that in the baseline, only +0.00038 is left (0.24% of baseline error), on one of three dates. [#1300](https://github.com/DenisSergeevitch/whales2human/pull/1300) shows that 143 of the 281 windows contain another scored start, and that every simulated baseline draw contradicts some of the starts it keeps. Both nulls and the planned power draw every case independently, which breaks that link. A valid null would have to generate whole sequences of starts and rebuild the windows. The printed lines are kept below as a record of what was run.

### Corrected replay, 2026-12-22

Same dates and same decision rule, with the corrections above. These outcomes had already been seen, so this can only weaken or withdraw the frozen result. Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'annotation ends too early': 65, 'calls': 445, 'eligible': 281, 'other voice already calling': 99}`.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 66 | 25 | 0.19108 | 0.18253 | +0.00855 |
| sw140b | 2018-05-20 | 112 | 20 | 0.10132 | 0.10180 | −0.00048 |
| sw143a | 2018-05-23 | 103 | 50 | 0.15303 | 0.15263 | +0.00040 |

- `transfer equal-date gain +0.00282; positive on 2/3 dates; p against no-effect simulations = 0.0200 (threshold 0.0125); verdict: INCONCLUSIVE`
- `post hoc residual permutation: gain +0.00282, p = 0.0020; relative gain 1.90% of baseline error`
- With a baseline that knows when the marks began (`--rec-start`): `transfer equal-date gain +0.00038; positive on 1/3 dates; p against no-effect simulations = 0.0639 (threshold 0.0125); verdict: INCONCLUSIVE`; `post hoc residual permutation: gain +0.00038, p = 0.0070; relative gain 0.24% of baseline error`

### Frozen score, 2026-12-20

[Transfer plan](../../experiments/floor-holding-transfer-plan.md), frozen and pushed before scoring. Fitted on the seven development dates and scored once on 12 April 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment) `sw103a`) and on 20 and 23 May 2018 ([S04](../../SOURCES.md#s04-may-recordings) `sw140b`, `sw143a`, focal against pooled others). Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'calls': 445, 'eligible': 281, 'no annotation coverage': 65, 'other voice already calling': 99}`.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 66 | 25 | 0.19129 | 0.18295 | +0.00834 |
| sw140b | 2018-05-20 | 112 | 20 | 0.10266 | 0.10362 | −0.00096 |
| sw143a | 2018-05-23 | 103 | 50 | 0.15284 | 0.15255 | +0.00029 |

- `transfer equal-date gain +0.00256; positive on 2/3 dates; p against no-effect simulations = 0.0280 (threshold 0.0125); verdict: INCONCLUSIVE`
- `post hoc residual permutation: gain +0.00256, p = 0.0030; relative gain 1.72% of baseline error`
- Planned power: no effect (baseline fit true): {'INCONCLUSIVE': 20, 'FAIL': 80} of 100 simulated transfers; development effect true: {'FAIL': 24, 'SUPPORT': 32, 'INCONCLUSIVE': 44} of 100 simulated transfers. These simulations draw independent outcomes, so they can overstate sensitivity.

The gain is positive on 2 of 3 dates, and p = 0.028 misses the transfer threshold of 0.0125. Almost all of the gain comes from 12 April 2016 (+0.00834). Without that date the two May days average −0.00034. A post hoc permutation of the new dates' own residuals gives p = 0.003. It was added after scoring and does not change the frozen verdict. **Next:** more independent dates with several labelled voices, so that no single day carries the result.

**Independent check.** [transfer_check.py](../../experiments/transfer_check.py) is a standard-library and xlrd recount, written by a separate agent from the two plans alone. It reproduces the cases and outcome summaries on all three dates for all four transfer tests. Its first run disagreed on 20 May for two reasons, both errors in the check. It had read three worksheets outside the pinned manifest (`sw140b_Coda_19/21/26`, the overlapping views the README omits). It also had not sorted worksheet rows by time, and the May sheets are not in time order. After both fixes it matches exactly. With the overlap correction it again matches the main script on every case count and outcome summary.

## Independent check

[floor_holding_check.py](../../experiments/floor_holding_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## What would reopen it

Independent encounters with localized, continuously marked voices, scored once with the corrected rule. The baseline must know when the marks begin.
