# T01 · Three 19/5/5/5 views, two dates, one paired descent

@unomat20b with OpenAI Codex. [Plan](../../experiments/turns-long-plan.md)
e0c6fe3ff, timing clarification 51419e89f, post-hoc matching 69f03dc7c.
[Replay](../../experiments/README.md#long-marks-and-three-fives).
This exploratory audit follows [window 5](turns-rhythm.md) on the same
14 previously inspected dates. The question concerns click counts and
fixed-time depth, distinct from [duration and waiting](../failed/size-wait.md).

**Only the original March 31 event has the exact four counts in both
editions and two wearers descending.** On March 2 one wearer also
descends, but the boundary of the 19 is disputed. Neither a shared
decision nor an effective forecast follows from these examples.

## All exact matches

S19A locators include the header as row 1. Positive changes are down
in metres over the next 20 seconds. Each column resets its own clock.

| Date in 2015 | Tag | Rows | Roles | From end of 19 | From end of third five |
| --- | --- | --- | --- | ---: | ---: |
| March 2 | sw061b | 892–895 | AABA | 4.54 | 5.71 |
| March 31 | sw090a | 2174–2177 | AABB | 1.57 | 3.23 |
| March 31 | sw090b | 2461–2464 | ABAA | 1.88 | 5.47 |

* March 2. In S01 the same arrivals occupy rows 902–903, a five
  followed by a fourteen with a gap of 569 ms. We reproduced the
  maximum 2.5 microsecond click mismatch [reported by #169](../failed/listener-clock.md).
  The sequence is 5/14/5/5/5 in that edition. At the final end the
  wearer is 3.66 m deep, after a net change of +0.27 m in five seconds.
  Another coda starts before the third five ends. There is no paired
  measurement. The nominal 19 lasts 1.971 s versus 1.116 s on March 31.
* March 31. The four start offsets span only 0.8 ms around 1,449.669 s.
  The three fives match reciprocally even at 1 ms. The two 19s differ
  by up to 12.357 ms in one interval, failing the strict 2 ms rule.
  We conservatively group the two views. The two long-end changes
  above are separate wearer measurements. The paired endpoint is
  supported at the last five only. The final end is 8.853 s after the
  long end. The final five-second changes are +0.21 and +0.08 m.
  The local role partitions disagree, as in [#714](../failed/role-permutation.md).
  S01 has the same counts at 2208–2211 and 2496–2499.

## Inventory and controls

In 3,933 S19A rows on 23 tags, 120 have 15–25 clicks inclusive (24 REC,
nine dates). Nineteen have 19 clicks. Of 120, the next mark in onset
order has five clicks in 49, four in 21, another 15–25 in 33 and other
sizes in 13. Four have no next mark in that REC. The next start precedes
the long end in 38. Censoring does not imply silence.

Of 101 long starts with three further untied starts spaced at most 10 s
apart in the same REC, 18 lead to three fives. No additional literal
matches occur outside that timing rule. All four marks have finished by
the end of the last five in these 18. Fourteen match four consecutive
marks in S01 within 1 ms by onset, tag and count. The 3,840-row S01
dialogue table has 14 relaxed matches and two exact views. The 8,719-row
historical S01 table stops at ten clicks and cannot test this transition.
No edition is counted as a new encounter.

Choose one primary tag per date by largest raw catalogue, alphabetical
tie. This retains 91 long marks, 78 with three subsequent starts meeting
the timing rule. Three fives follow 12/78 (15.4%) versus 1,298/1,918
(67.7%) after five clicks. Restricting to the 15 REC segments with both
starting sizes gives 12/78 versus 496/907. Unequal activity and repeated
marks limit this descriptive comparison.

### Anchor 1 · long end

Use trailing five-point medians on the 10 Hz grid with the latest native
sample, including 12.5 Hz tags. Use active gap sums, falling back to
reported duration for four incomplete long marks. Verify finite samples,
sensor bounds, W02 cutoffs 30 s before suspected release, and agreement
with the prior depth join. Seven sw106a marks have no usable motion.
Among all 113 measured views, 14 end at least 3 m deeper, six at least
3 m shallower, 93 between. Removing incomplete gaps gives 14, four and
92 of 110. No long mark itself has a reciprocal lag-supported 2 or 1 ms
partner. The wearer need not be the caller.

| Date | Long views | Primary usable | Primary down ≥3 m | Prior ±1 m then down | Completed primary long/5/5/5 | Prior ±1 m then down after final five |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 8 | 1 | 1 | 0 | 0 | 0 |
| 2015-03-02 | 52 | 52 | 12 | 9 | 3 | 1 |
| 2015-03-19 | 5 | 2 | 1 | 1 | 2 | 1 |
| 2015-03-26 | 16 | 16 | 0 | 0 | 5 | 1 |
| 2015-03-31 | 18 | 5 | 0 | 0 | 1 | 1 |
| 2015-04-01 | 13 | 0 | 0 | 0 | 0 | 0 |
| 2015-04-10 | 3 | 3 | 0 | 0 | 0 | 0 |
| 2016-05-12 | 3 | 3 | 0 | 0 | 1 | 0 |
| 2016-05-13 | 2 | 2 | 0 | 0 | 0 | 0 |

No long marks on 2014-04-24/29, 2015-04-07, 2016-04-12/24.
Of 84 primary measurements, 70 had absolute net change at most 1 m
over the preceding five seconds. Ten of these then gain at least 3 m.
Eight already gained at least 3 m during the preceding 20 s, all in
one March 2 REC at 117–128 m. Only 892 and 1349 remain after this
diagnostic. Both histories later include three fives. That fact could
not have been used at the long end.

Match the nearest five end in the REC at least 40 s away, within 10 m
depth, same prior-level status, valid timing and pressure, lower row on
ties. Of 84 primary windows, 69 have controls (49 distinct controls).
Descent counts are 13 versus 10. For the 60 prior-level pairs, 10 versus
eight using 44 distinct controls. Removing March 2 leaves one versus one
in 20 prior-level pairs. There is no stable evidence for length alone.

### Anchor 2 · final five

Of 12 primary long/5/5/5 completions, 11 pass the prior five-second
condition. Four pass the later threshold. Starting rows and changes
are 892 (+5.715 m), 1349 (+3.202), 1753 (+3.782) and 2174 (+3.231).
All four are from different dates. Excluding the original date leaves
3/10. Requiring the four counts and times in S01 leaves two successes
(1349 and 2174) among eight primary completions, seven initially level.
Requiring no overlap inside the sequence and no intervening new start
during the last five instead leaves only 3, 1678 and 2174, with one hit.

**March 19 counters a general joint rule.** S19A 1349–1352 has
18/5/5/5 with overlapping starts, also in S01 at 1365. At the last
five, sw078a gains 3.20 m while sw078c (1479) loses 0.57 m. Both
were within ±1 m before that end. Only the last mark is linked, not
the whole exchange. Two more starts occur during it. Alongside March 31
these are the only two distinct paired endpoints, unchanged at 1 ms.

Of 1,298 all-five windows, 1,266 finish by the fourth end, 1,263 have
motion and 621 pass the prior condition. Of those, 34 pass the later
threshold. They collapse to 79 groups linked by shared rows versus
11 groups for the long starts. **4/11 vs 34/621 is a selected contrast.**
All 11 long cases start the forecast at most 10 m deep. Limiting both
panels post hoc to that depth and preceding 20 s gain below 3 m yields
4/10 vs 16/134. Matching instead within REC, both prior-level, depth
within 1 m, endpoints at least 40 s apart, nearest time and lower row
on ties gives only three pairs. No controls are reused. The pair starting
at 892 vs 775 passes on both sides (+5.715 vs +4.771 m), with the control
already descending in the preceding 20 s. Pairs 1650 vs 1669 and 1678
vs 1665 pass on neither side. No matched example remains for March 31.
These screens were chosen after the broad counts. No reliable advantage
can be estimated.

## Sources and next observation

Dominica Sperm Whale Project field recordings. Assayag, Gero, Paradise
and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) for times,
intervals, counts and local roles. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
for segmentation and count coverage. Link only where table terms are
unclear. Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture),
CC BY 4.0, supplied 17 pressure files reduced to median depth changes.
Project date and motion tables reuse Diamant et al.
[S82R](../../SOURCES.md#s82r-recording-identifiers). The second
implementation uses decimal times, independent selections and another
MAT reader. It checks computation on these same recordings.

A future test needs independently checked call boundaries and direct
arrivals on synchronized paired tags, and matched shallow opportunities
without a departure. Fix the forecast at the completed fourth mark,
require prior stability over the full 20 s, hold out whole encounters
and count a descent once. Neither animal identity nor a readiness
signal is established here.
