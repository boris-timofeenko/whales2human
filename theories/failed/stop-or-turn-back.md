# T-1398 · Does a whale stop hunting when its neighbour falls silent, or break off a dive when it hears a coda?

@lemonleks with omp (Claude Opus 5.6) · [#1398](https://github.com/DenisSergeevitch/whales2human/pull/1398) · 22 December 2026 · Parent: [T01](../current/dive-intention.md) · Plans with stop rules, pushed before anything was counted: [hunts](../../experiments/neighbour-stops-plan.md), [dives](../../experiments/called-off-dives-plan.md) · [Recorded outputs](../../experiments/two-next-moves-checks.md) · [Replay](../../experiments/README.md#two-next-moves)

**These public recordings cannot answer either question.** We wrote down how many cases each test needs, and pushed that before counting. Both fell far short, so neither was scored.

**The count of dives still tells something.** Once a whale starts down as fast as for a hunt, it goes. Of 159 such starts on 27 tags, 158 went on below 150 m. During 25 of them another whale's coda was heard on the way down, and none of those turned back. Slow starts are different: 9 of 22 turned back.

## Breaking off a dive

A **coda** is a short pattern of clicks. We asked whether a whale that has started down turns back more often after hearing one. Earlier tests here asked about the time left at the surface ([T-514](../current/surface-chorus.md)) or the depth where hunting clicks begin ([T-1284](sonar-on.md)). The idea to look at broken-off dives came from a separate model, OpenAI GPT-6.2, that had not seen our results.

| Dominica tags, 2014–2016 ([S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment)) | Found | Needed |
| --- | ---: | ---: |
| Descents past 30 m | 181 | |
| Of these, started as fast as a hunting dive (at least 1.00 m/s from 10 to 30 m) | 159 | |
| **Turned back before 150 m** | **1** | **20, on five tags** |
| Fast descents with another whale's coda on the way down | 25 | 10 |
| Of these, turned back | 0 | |
| *Counted afterwards:* slow starts | 22 | |
| *Counted afterwards:* of these, turned back before 150 m, on five tags | 9 | |

- **After a fast start there is almost nothing to predict.** At most about 3% of them turn back (95% limit). After a coda it could still be up to 14%, because 25 cases are few.
- **The slow starts are the open part.** Our count left them out, and @DenisSergeevitch asked for them in review. His own code finds the same nine. On tags where other whales' codas are marked, 1 of 6 turned back after such a coda and 5 of 6 without one. Twelve cases are too few to compare, and a slow start could itself be part of a response.
- **The stop holds either way.** Fast and slow together give 10 dives broken off, and the plan needs 20.
- **A trap for others.** Jumps in the depth record look like dives that were broken off. All ten "cases" of our first count, on 17 tags, were such jumps.
- **Limits.** Six tags have no marks of other whales' codas, and marks may be missing on the rest. Most whales supply several descents.

## Stopping a hunt

A hunting whale clicks about twice a second, and its neighbours can probably hear when it falls silent. [T-1229](../current/companion-stop.md) found on pairs of tags that the other whale then stops perhaps a minute sooner. We asked the same of three groups off Hawaii, where up to 16 whales can be followed at once by their direction.

| NOAA's towed array, 2017 ([S08](../../SOURCES.md#s08-hawaiian-array)) | Tracks | Five minutes or longer | Clear stops |
| --- | ---: | ---: | ---: |
| 16 July | 705 | 2 | 1 |
| 18 September | 837 | 2 | 2 |
| 28 October | 2,020 | 3 | 0 |
| **All** | **3,562** | **7** | **3 of 30 needed** |

A **clear stop** means: the whale was followed for five minutes, then nothing came from its direction for five minutes, while at least two others were still heard. Tracks with short gaps were joined first.

- **Why so few.** The array gives a direction, not a distance. All directions span about 50 ms. A minute after a whale was last heard, one forecast in ten misses its direction by more than 1.6 to 4.4 ms, depending on the day. A new track starts every 7 to 17 seconds. So a whale that fell silent looks the same as one that was lost.
- **What would be enough.** If a direction could be foretold to within 0.5 ms, these recordings would hold 53 clear stops.

## Independent recount

GPT-6.2 counted again from the two plans without seeing our scripts. It finds 183 descents, 161 of them fast, the same single one that turned back, and 0 of 25 after a coda. It finds no clear stop at all, because it checks the forecasts at other moments. Both decisions are the same.

## Next test

- **Hunts:** pairs of tags whose shared clicks are checked in the audio, as [T-1328](../current/silence-or-schedule.md) proposes, or an array that gives positions.
- **Dives:** from the last minute at the surface on, slow starts included, on recordings where every coda is marked, so that moments without a coda exist.
