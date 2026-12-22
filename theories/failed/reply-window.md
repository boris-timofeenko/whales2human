# T02 · A delayed peak did not identify when this whale would return

**The forecast got worse on each of the three later dates.**
With a clock started by the recipient, the next marked return cost
3.814 bits from history alone and 3.873 after accounting for a low-rate
window and a delayed peak after the other voice. Lower is better.
The early shortage alone looked useful. A clock set by the recipient's
own last click did at least as well on average in both groups.

@vezmenov with OpenAI Codex · [#200](https://github.com/DenisSergeevitch/whales2human/pull/200)
· [plan and revisions](../../experiments/reply-window-plan.md)
· [replay](../../experiments/README.md#delayed-reply-window)
· [shared rhythm](../current/shared-rhythm.md).

## From more pairs than expected to a prediction

[#138](https://github.com/DenisSergeevitch/whales2human/pull/138)
by @Linklow counted 107 other-role starts against 74.70 expected
2.5–3.5 s after a coda on three later dates. It also reported fewer
early starts, as in [#124](https://github.com/DenisSergeevitch/whales2human/pull/124).
We tested a different implication. If we are already waiting for one
particular B to return, should we increase the forecast probability
in that delayed window? An excess against rotating a whole series
need not survive conditioning on the recipient's previous rhythm.
The published PR ratios come from these same later dates. No blind
test, independent replication or correction to those counts.

Use the [early entry](early-entry.md) reader and checksums from
[S01](../../SOURCES.md#s01-dominica-dialogues),
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S04](../../SOURCES.md#s04-may-recordings). B is wearer or focal,
A pools the other labels. One view per S01 development date. Exclude
six spent dates. Flag both role-1 rows for same-day matches on different
tags with equal counts ≥4 and all gaps within 2 ms (90 rows). Omit
two disputed May sheets and eight with incomplete binary roles. Block
onsets within 2 ms of another row's click. Retrospective labels can
be wrong, and hearing, preparation and direct paths are unknown.

## What the forecast knew

Two seconds after B starts, forecast which quarter-second in the
next four contains B's **immediate next** recorded start, given a
return in that time. Require B history within eight seconds and
at least two clicks so far in the latest A series. Use the last A
click through issue, .25–3.5 s old. Do not look ahead for a final
click or skip contested returns. A continued after issue in three
of the 311 tagged cases. An unmarked interval cannot establish silence.

Use similar histories from the other six development dates for each
development date, then all seven for each later date. A Gaussian
kernel on B's previous start gap, current duration and click count,
recent counts for both roles and **age of A's start** weights the
16-bin histogram. Add .5 per bin. The [first plan](../../experiments/reply-window-plan.md)
gives the fixed scales. Multiply mass by .586 at .25–2 s and by
1.432 at 2.5–3.5 s from A's latest observed mark. Average weights
within bins and renormalize. Score negative log base two probability
of the observed bin. Unlike [#19](https://github.com/DenisSergeevitch/whales2human/pull/19),
nothing updates as more marks arrive.

| Date | Cases | Wins | History | Both windows | Peak only | Early only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 5 | 3.066 | 2.920 | 2.947 | 3.035 |
| 2014-04-24 | 2 | 0 | 2.715 | 2.775 | 2.915 | 2.551 |
| 2014-04-29 | 4 | 2 | 3.333 | 3.318 | 3.337 | 3.309 |
| 2015-03-02 | 157 | 80 | 3.343 | 3.321 | 3.325 | 3.331 |
| 2015-03-19 | 18 | 6 | 3.778 | 3.876 | 3.815 | 3.831 |
| 2015-03-26 | 59 | 40 | 3.391 | 3.304 | 3.330 | 3.353 |
| 2015-03-31 | 4 | 2 | 2.986 | 2.933 | 2.955 | 2.958 |
| Development, equal dates | 250 | 135 | 3.230 | 3.207 | 3.232 | 3.195 |
| 2016-04-12 | 11 | 4 | 3.756 | 3.804 | 3.846 | 3.705 |
| 2018-05-20 | 38 | 16 | 3.748 | 3.772 | 3.781 | 3.733 |
| 2018-05-23 | 12 | 1 | 3.937 | 4.042 | 4.054 | 3.923 |
| Later, equal dates | 61 | 21 | 3.814 | 3.873 | 3.894 | 3.787 |

Development saved .0236 bits but only three dates reached ten cases
(four required). Both windows on B's own last click cost 3.187.
All three later dates reached ten cases. The .02 bit saving failed.
Dropping any date leaves savings of .0032 to .0439 in development
and **losses** of .0362 to .0770 later. These ranges reflect date
influence, not sampling intervals. Dropping the largest file and
refitting gave +.0417 and −.0588 bits. Without later A continuations
+.0256 and −.0770. With at least .5 s A age +.0369 on six dates
and −.0786 on three. The two results on May 20 file sw140b_Coda_25
illustrate the trade. A row 11, B rows 12 → 13, first bin, 5.351 →
6.374 bits. A row 58, B rows 57 → 60, tenth bin, 3.755 → 3.309.

Rotating A ages through all nonzero shifts within each file gave
3.212 and 3.879, retaining singletons. A start plus one second gave
3.257 and 3.763. A clock based on B gave 3.900 later.

## How much of the early penalty was specific to A?

Post hoc checks [688fc4f and 3faede8](../../experiments/reply-window-plan.md#after-the-primary-run).
Under the unadjusted forecast, integrating each window over bins,
there were 13 early returns vs 21.93 expected and 124 delayed vs
102.44 in development. Later, **one vs 3.39 early, 23 vs 26.58
delayed**. These are counts of eligible next B returns, each
counted once. They use a different denominator and null from #138.

| Early penalty alone | Development | Later |
| --- | ---: | ---: |
| After A | 3.1954 | 3.7869 |
| Assume A ended one second ago | 3.2011 | 3.7913 |
| After B | 3.1923 | 3.7852 |
| After A start plus one second | 3.2290 | 3.7627 |
| Rotate A ages | 3.2019 | 3.7976 |
| After B and A together | 3.1695 | 3.7674 |
| After B twice | 3.1705 | 3.7745 |
| B plus constant | 3.1757 | 3.7749 |
| B plus A start approximation | 3.2023 | 3.7418 |
| B plus rotated A | 3.1761 | 3.7784 |

Penalizing early returns after A in addition to B saved .0228 and
.0178 bits. On the later dates the start approximation beat this on
every date. Reducing the per-bin pseudo-count to .05 shrank those
savings to .0149 and .0087 and reversed the May 20 result
(3.8861 → 3.8898). The original full profile with less smoothing
gave 3.2011 → 3.1981 and 3.8777 → 3.9589. **Specificity to the
other voice's ending remains unresolved.**

## Coverage

| Sequential filter | Development | Later |
| --- | ---: | ---: |
| Files / rows | 101 / 2,453 | 31 / 533 |
| B anchors | 860 | 275 |
| No prior / history conflict | 165 / 70 | 71 / 0 |
| Missing or late / already back / contested | 133 / 14 / 7 | 71 / 6 / 0 |
| No A / contested / short / wrong age | 40 / 8 / 16 / 157 | 22 / 5 / 2 / 37 |
| Scored / distinct A rows | 250 / 249 | 61 / 61 |

One [S05 birth](../../SOURCES.md#s05-birth-encounter) encounter,
5,731 rows across 17 files, gave 4.414 → 4.853 bits on 608 of
3,969 first-role anchors. Reassigning the first free track as in
[the timing check](early-entry.md#why-the-birth-labels-need-separate-treatment)
gave 4.383 → 4.809 on 611 of 4,149 anchors. The synthetic version
uses the same marks. Neither can prove how a particular animal timed
its reply. Per-date exclusions are in the replay.

Codex chose and implemented the test. A separate reader with explicit
timestamp comparisons, scalar distances and differences of cumulative
weight functions reproduced the 1,530 case keys and seven original
losses to the printed precision. A fresh environment reproduced the
output. Test the early penalty against B and an onset clock on new
identified recordings before relying on it.
