# T01 · One pause, two rhythms on March 2

@unomat20b with OpenAI Codex. [Plan](../../experiments/turns-boundaries-plan.md)
25a8a63aa, input audit f7764ee98, post-hoc tempo extension 8b37daf58.
[Reproduce](../../experiments/README.md#click-boundaries).
All dates previously used. This follows the [long scan](turns-long.md)
and [#169](../failed/listener-clock.md), which identified the split.

**Keep two levels of description.** The 19 marked clicks on March 2
form a single group by the broad spacing rule. Within it the fifth
click is a plausible rhythm boundary. The first four intervals have
median 202.87 ms and the last thirteen 44.42 ms. A pause of almost
the same length on March 26 separates groups of similar tempo.
Neither a change of caller nor a decision follows from a change of pace.

## A clock independent of the proposed break

In sw061b S19A row 892, role 3, the first click occurs at 17286.053100 s.
Click five is at +0.8194365 s, six at +1.3886725 s and nineteen at
+1.9707055 s. No other retained role has a marked click in the open
569.236 ms interval. S01 rows 902 and 903 give all 19 arrivals to
within 2.5 microseconds. A role 2 mark overlaps the start. The
[S07 audio mapping](audio-ipi.md) covers S19A 2–219, outside this
case. The stream covers annotated clicks only. Missing sounds, echoes,
merged trains and errors of caller assignment remain possible.

The primary S19A cut fitted without March 2 is 934.489 ms (S01,
915.985 ms). But the gap between 895 and 897 in role 3 is just
892.4641 ms. A different role starts 896 during 895. Sorting groups
by first click and allowing each role to finish its own group gives
the following readings of the same beginning.

| Rule | First groups from 892 onward |
| --- | --- |
| S19A rows | 19 / 5 / 5 / 5 / 10 / 4 |
| Learned cut | 19 / 5 / 5 / 9 / 10 |
| 500 ms or context rule | 5 / 14 / 5 / 5 / 5 / 5 / 4 / 5 |
| S01 rows | 5 / 14 / 5 / 5 / 5 / 5 / 4 / 5 |

To keep both the initial 19 and the last five with a single threshold,
the cut must exceed 569.236 and be at most 892.4641 ms. A post-hoc
750 ms illustrates this sensitivity. The narrower smoothing also
puts the cut in this range. On March 31, 2174 and 2461 retain
19 / 5 / 5 / 5 under all four planned rules, with largest internal
opening gaps 219.442 and 219.233 ms. These are two views of one event
with different local role partitions. The March 2 example is weak
evidence for recurrence of that exact motif.

## What repeats?

Times in ms. S19A row numbers count the header. Before and after use
all internal intervals on either side of the largest gap. Depth is
the wearer's depth in m at the final click of the indicated rows.
The last column is change over the next 20 s, positive down. The extra
depth comparisons were added for context after seeing the rhythms.
For 892 and 2174 this clock starts before the subsequent three fives.

| Date 2015 | Rows | S01 sizes | Before | Gap | After | Depth | Change |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mar 2 | 892 | 5 + 14 | 202.9 | 569.2 | 44.4 | 3.39 | +4.54 |
| Mar 19 | 1340 | 8 + 9 | 84.0 | 481.7 | 79.8 | 2.74 | +0.57 |
| Mar 26 | 1650 | 9 + 12 | 80.7 | 564.8 | 75.0 | 3.78 | +0.36 |
| Mar 31 | 2174 | 19 | 41.6 | 219.4 | — | 2.93 | +1.57 |

Row 1650 is the closest internal gap on another primary date among
fully connected 15–25 click marks. The two gaps differ by 4.481 ms.
For 2174 the maximum precedes a single click. Row 1753 on March 26
has two pauses of 634.7 and 651.6 ms and S01 divides it 5 + 5 + 5.

**Post-hoc tempo scan.** Without using proposed breaks, require all
three flanking intervals on each side to be below 300 ms. Among
17 gaps of 300–800 ms (eight on March 2, nine across three other
dates), only 892 has a threefold or larger fall in median interval
(163.89 to 44.42 ms, factor 3.69). None has the reverse. With four
before and thirteen after, just two windows qualify. The ratios are
4.57 at 892 and 2.12 at 1347 on March 19 (inside a 39-click row).
These limits were chosen with the example visible.

Widening to gaps above 800 through 2,000 ms gives 10 accelerations
and four decelerations among 73 shorter-context windows. With full
context there are two accelerations in 18, both later on March 2,
1064–1065 and 1066–1067. The pauses are 1,788.5 and 911.1 ms,
the factors 8.73 and 8.36. Those five-to-fast transitions end at
127.35 and 128.04 m with subsequent changes +3.40 and +3.29 m.
The time windows overlap. The pattern can occur well below the surface.

## Reconstruction and sensitivity

Inputs are DSWP recordings as tabulated by Assayag, Gero, Paradise
and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) and
Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues).
Use the same pinned editions and [S82R](../../SOURCES.md#s82r-recording-identifiers)
deployment dates as the long scan. Add each active inter-click interval
to the onset in integer ns. Require positive complete intervals and a
duration check within 0.1 ms. Exclude 14/3,933 S19A rows and S01
3514 (6.95 s disagreement) out of 3,840. Block across damaged spans
and gaps under 2 ms. There are 22,152 and 21,654 retained clicks,
respectively. Keep tag, REC and local role separate. This relies on
catalogue assignments even with the proposed breaks hidden. REC
boundaries and some names differ across editions.

One primary tag per date by S19A row count, alphabetical tie.
For each date fit on the rest. Smooth equal-day histograms of log ms
from 2 ms through 10 s with a Gaussian (step .02, bandwidth .18).
Choose the minimum between the highest interior peaks in 80–400
and 800–8,000 ms. These bands assume a separation. All folds had
both peaks. S19A cuts ranged 916–953 ms across 14 dates, S01
898–934 ms across 13. At bandwidths .12 and .24 S19A ranges were
829–846 and 1,075–1,119 ms. None separates the first five in 892.
The context rule also splits at gaps of at least 300 ms exceeding
twice the median of the previous and next three intervals together.
It requires future context and was excluded from prediction.

| Rule on 17,422 S19A edges | Shared breaks | Extra breaks | Missed breaks |
| --- | ---: | ---: | ---: |
| Learned | 2,857 | 0 | 8 |
| Context | 2,865 | 1,103 | 0 |
| 500 ms | 2,865 | 179 | 0 |
| 1 s | 2,852 | 0 | 13 |

In 86 fully connected primary long rows the learned cut splits none,
context splits six and 500 ms splits five. Of 16 fully connected
19s, only 892 splits with context or 500 ms. In S01 the learned cut
matches 2,772 of 2,803 breaks among 16,966 edges, adding none.
Across editions link reciprocal unique times within 0.1 ms per tag,
omitting offset sw133a. Of 15,966 primary edges adjacent in both
local streams, 13,333 stay within rows and 2,616 cross rows in both.
All 17 disputes split only in S01. Coverage is selective. Shared
recordings and editorial spacing conventions can explain high agreement.

## Movement check

At the first linked click in each 30 s tag bin, measure depth as in
[the long scan](turns-long.md) using Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0.
Keep 424 of 436 landmarks over 13 dates with finite pressure and
release guards. Train standardised ridge (penalty 10) and the cut
outside each test date. Predict the next 20 s net change from depth
and previous 5 and 20 s changes. Add one log(1 + count so far)
feature per alternative. Landmark selection and roles are retrospective.

| Predictor | Mean of daily absolute errors, m |
| --- | ---: |
| Movement | 2.528455 |
| Plus S19A position | 2.535592 |
| Plus S01 position | 2.535077 |
| Plus learned run length | 2.534430 |

The learned count wins on 7/13 dates against each comparator but
fails the 2% criterion. Each pair of counts differs at just two
test landmarks. There is little leverage to decide among segmentations.
The [checker](../../experiments/turns_boundaries_check.py) uses decimal
times, separate linkage, another pressure reader and another solver.
This verifies arithmetic on reused data. A useful next test would
blindly annotate continuous audio around candidate transitions,
compare the same roles with and without acceleration at similar
depth, and score independent encounters once each.
