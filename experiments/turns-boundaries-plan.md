# T01 · Boundaries from local click spacing

@unomat20b with OpenAI Codex. Exploratory after [the long scan](../theories/current/turns-long.md).
Already known are S19A 892 vs S01 902+903 (#169), the 569 ms gap,
2174/2461, their depth outcomes and prior use of every date. No fresh
test. Freeze before fitting or inspecting new scores.

1. Reconstruct marked arrivals from onset and active intervals in S19A
   and S01 separately. Group by tag, REC and local role, sort by time,
   hide row breaks for segmentation. Break at malformed rows, ties or
   gaps below 2 ms. Inspect other roles inside 892. Compare both March
   31 views. No continuous waveform or identity assumed.
2. Primary tag = most S19A marks per date, alphabetical tie. Omit a
   whole date to infer its cut. Equal-date Gaussian smoothing of log
   gaps 2 ms to 10 s (step .02, bandwidth .18, also .12 and .24).
   Take the deepest intervening minimum between the highest interior
   peaks in 80–400 ms and 0.8–8 s, else abstain. Longer than 10 s
   always splits. Compare >= cut to 500 ms, 1 s and a retrospective
   variant also splitting gaps >=300 ms exceeding twice the median
   of the three preceding and three following gaps together. Report
   stability, eligible edges, agreement with catalogue breaks, splits
   within 15–25 and 19, and surrounding spacing of 892-like gaps.
   Repeat smoothing in S01. Check disputed boundaries via reciprocal
   unique clicks within 0.1 ms per tag, adjacent within respective
   roles. Exclude offset sw133a from linkage. Never pool editions.
3. Secondary prediction at common landmarks. First linked click per
   30 s tag bin on primary tags with both editions and valid S06 as
   in turns_long. Predict next 20 s depth change by ridge 10 with
   depth and preceding 5 and 20 s changes vs adding log(1 + count so
   far) under either catalogue or S19A gap cut. No lookahead for
   count. Fit cut and ridge outside each test date. Equal-date MAE.
   Require >=2% less than movement alone and both catalogues and wins
   over each on a majority of days to motivate a fresh test. Otherwise
   no predictive support. Retrospective linkage and roles, no live
   detection. Check key counts independently. Local exports only.

## Input audit before fitting

Fourteen S19A rows have nonpositive or unavailable active intervals.
S01 3514 has an interval sum 6.95 s above Duration. Quarantine rows
with either defect (duration tolerance 0.1 ms), block across the span
of the larger available duration. Also break chains at same-role
overlaps of row spans (membership ambiguous) and sub-2-ms edges.
Keep these resets distinct from inferred splits. Use eligible chains of
at least two clicks for density. Report internal splits only on fully
connected rows. A local context requires all six neighbours. For
descriptive comparisons take the closest gap to 569 ms inside a long
mark on each other primary date. If a training density lacks a cut,
omit that fold and report it. In prediction train the cut on other
linked dates, restart counts at every reset, and use only the first
linked click per bin even when pressure at it fails.

## Post hoc tempo check

The nearest other long gap, 1650, has similar medians on both sides,
unlike 892. After seeing these cases and the first scores, scan every
primary S19A chain without using row boundaries. For gaps of 300–800 ms
with three neighbours on either side all below 300 ms, compare medians
before and after. List cases of at least threefold acceleration, and
repeat with four prior and thirteen later gaps for the full 5+14 shape.
Report the reverse and larger pauses too (800 exclusive lower bound to
2,000 ms). These ranges come from the case. No independent significance.
