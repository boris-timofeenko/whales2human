# Plan · What sets the last gap of a call?

Frozen before any figure below was computed. Owner @boris-timofeenko.

**Where this comes from.** In [#1374](https://github.com/DenisSergeevitch/whales2human/pull/1374) Pacific calls of 5 to 10 clicks with an even opening and a slow last gap showed a last gap only weakly tied to the speed of the opening. That was a description after the scores. If it holds, the length of the last gap varies for reasons of its own. We ask how much belongs to careless marking, to the group met that day, to the run of calls just before, and to the single call.

Whether the ending forecasts a reply is not asked again. [#1290](https://github.com/DenisSergeevitch/whales2human/pull/1290), [T-689](../../theories/failed/last-voice.md) and others tested it and found no gain.

## Data

- [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, rows marked `clean`, and [S02](../../SOURCES.md#s02-pacific-codas) Pacific, rows with a full date. Calls of **4 clicks** were not used in #1374 and are the fresh part.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) Dominica, for marking error and for callers. One tag per date, the one with most calls.
- Order of calls: the catalogue number. In S19A, where tag time is known, 89 to 98% of steps in number go forward in time and the rank correlation is .94 to 1.
- Seen so far: counts by number of clicks, and the 5 to 10 click results of #1374. Nothing about 4-click calls, dates, runs or callers.

## Measure

- **Slow-ending call:** at least 3 gaps; the mean opening gaps differ by less than 1.3 times; the mean last gap is more than 1.3 times their median. Judged per group: place, date, clan, type and click count with at least 8 calls. Calls with a gap 50% off the group's median are left out.
- **Opening:** ln of the mean of all gaps but the last. **Ending:** ln of the last gap minus its within-date regression on Opening. The slope is common to a stratum of place, clan, type and click count.

## Questions, with the answer each result gives

- **L1. Does the loose ending repeat?** In 4-click calls the last gap is less alike to the two opening gaps than they are to each other, p < .05 by sign flip over dates, in the Mediterranean and in the Pacific separately.
- **L2. Is it careless marking?** The error of a last gap is taken from calls marked on two tags in S19A. If its variance is at least half of the variance of Ending inside a date, marking may explain the loose ending. Under a quarter, it does not.
- **L3. Does it belong to the group?** Share of the variance of Ending that lies between dates of a stratum with 3 or more dates. At least 25% in both seas: the group or its whales have their own ending. At most 10% in both: they do not. The same share is given for Opening.
- **L4. Does it carry over from call to call?** Correlation of Ending between calls of one group with catalogue numbers 1 or 2 apart, minus that of calls 10 or more apart, p < .05 in both seas.
- **L5. Is it the caller?** In S19A, all call types, Ending taken after all earlier gaps: next calls within 10 s by the same local caller are more alike than next calls by another caller, p < .05 over dates. If other callers are as alike as the same one, the source is shared.

Each question is answered on its own. L1 failing in the Mediterranean would make the finding of #1374 local to the Pacific.

**Budget.** For each sea we split the variance of Ending and of Opening into dates, run (L4 excess), marking (L2) and the rest. The rest is what varies from call to call for unknown reasons.

## Before the real score

Shuffle calls inside dates, 200 times: L4 must pass in 2 to 8% of sets. Shuffle calls between dates of a stratum: the date share must average below 2%.

## Added after the results

- 51 codas credited to the wearers of two tags are left out of L5 and of `habit.py`, both copies. This was added after the first L5 figure.
- L5 turned out to contain no call with a slow last gap. It answers the question for other call types only.

## Checks

A second program with rank correlations for L1 and L4 and medians over groups. It must give the same answers. We also leave out the stratum with the most calls.
