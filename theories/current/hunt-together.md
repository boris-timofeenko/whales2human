# T-1351 · Whales tagged side by side mostly hunt at the same time

**On nine dates, whales tagged near each other clicked for prey in the same minutes far more than their own rhythms give by chance** (correlation +.39, chance .00, p = .0002).
Whales 5 to 54 km apart on two dates did not (-.06).
**Not every pair does.** Of 14 pairs 12 score above zero, six of them clearly on their own. Two of 19 March 2015, both with whale 078b, score below zero ([below](#which-pairs)).

This is coordination of when they hunt and rest. Coordination of single dives is not shown, and it is not yet a signal. It says there is something for a listener test to explain. Several tests here took it for granted:
[T-373](dive-phase.md), [T-1229](companion-stop.md), [T-1284](../failed/sonar-on.md) and [T-1328](silence-or-schedule.md).

@Danikanik · [#1351](https://github.com/DenisSergeevitch/whales2human/pull/1351). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/hunt-together/plan.md)
· [output](../../experiments/hunt-together/output.txt) · [replay](../../experiments/README.md#hunt-together). Exploratory: every date has been used here before.

## The score

A minute counts as hunting if the tag lists at least 10 clicks. Clicks on both lists were dropped first. Chance turns each whale's record round by its own random amount.

| Whales | All minutes | More than 20 min from any shared click |
| --- | ---: | ---: |
| **Side by side, nine dates, 14 pairs** | **+.39** (p .0002) | **+.29** (p .0002) |
| 5 to 54 km apart, two dates | -.06 (p .85) | -.09 (p .91) |

The second column rests on 13 of the 14 pairs. One pair of 19 March 2015 keeps only 38 such minutes, below the 60 that the program asks for.

**Why the second column.** For seven dates the clock is known only because both tags once heard the same clicks. Those whales were under water together at least once, which favours a yes. The rule asked both columns to pass, and both did.

## Trying to break it

All in the stricter form, chosen after the score.

| Attack | Result |
| --- | --- |
| Without any one date | +.24 to +.35, p at most .004 |
| Only the two dates whose clocks do not rest on shared clicks | +.53, p .0005 |
| Only the other seven | +.22, p .014 |
| 3 or 30 clicks a minute instead of 10 | +.30, +.28 |
| 45 minutes around shared clicks left out | +.35 |
| Chance moves of only 15 to 90 min, which keep long spells of hunting and rest | chance rises to +.13, p .004 |
| Without 241a/b, the pair exposed to sonar | +.38 for all minutes, +.27 away from shared clicks, p .0005 and .002 |
| A second program sharing no code | +.386 and +.302, far pairs the same to three decimals |

Moving one record by 10 minutes still gives +.25, by 30 minutes +.12. They overlap in time and need not leave together.

**Corrected 2026-12-22.** The first version of this page read the last chance level as "most of it is shared dives". That does not follow, and dive-by-dive coordination is **not shown** here.
A stricter follow-up, pending in [#1357](https://github.com/DenisSergeevitch/whales2human/pull/1357) ([page at that commit](https://github.com/DenisSergeevitch/whales2human/blob/4feaf0451/theories/failed/stay-in-step.md)), asks whether starting together after a rest is enough.

## Which pairs

@tutaf [compared](https://github.com/DenisSergeevitch/whales2human/pull/1351) each pair's score with the number of clicks that both tags list. We get the same numbers. The comparison was made after the score.

| Pairs | Clicks on both lists | All minutes | More than 20 min from them |
| --- | ---: | ---: | ---: |
| 19 March 2015, a and b | 0 | **-.37** | -.37 |
| 19 March 2015, b and c | 6 | **-.36** | -.37 |
| The other 12 | 20 to 3,036 | +.14 to +.79 | -.01 to +.73, one with too few minutes |

**The count does not separate the pairs as we first wrote.** @yesetsissenov [set one clock wrong](https://github.com/DenisSergeevitch/whales2human/pull/1351) by 1 to 10 minutes and counted again. We did the same with single clicks only, so that buzzes cannot match:

| Pairs | Clicks on both lists, single ones | Same, wrong clock | |
| --- | ---: | ---: | --- |
| 119a/b, 061b/c, 090a/b, 091a/b, 140a/b, 241a/b | 202 to 2,319 | 5 to 31 | far above chance |
| 078c/d, 215a/b | 42, 29 | 7, 0 | above chance |
| 078a/c | 25 | 14 | not clear |
| The 2002 trio | 20, 85, 41 | 28, 76, 54 | **what chance gives** |
| 078a/b, 078b/c | 0, 6 | 4, 3 | what chance gives |
| Far apart, 182a/b and 186a/b | 0, 0 | 0, 1 | what chance gives |

The trio hunts together (+.45 to +.74) without any sign of shared clicks. Its clock does not rest on shared clicks either.

**One by one, six of the 12 do not pass p = .05:** 119a/b (+.14, p .26), 078c/d (+.25, .26), 215a/b (+.27, .13), 140a/b (+.29, .11), 091a/b (+.34, .07) and 078a/c (+.47, .09). The result is about the group.

- **More shared clicks do not mean more in step.** The pair with 519 scores +.14, the one with 20 scores +.45.
- **For the pairs above chance it is partly circular.** Tags list the same clicks only if the whales were near each other while at least one was clicking.
- **A check with pressure sensors agrees.** In [#1363](https://github.com/DenisSergeevitch/whales2human/pull/1363) @tutaf finds +.41 on five of these dates, and -.05 (p = .64) for three pairs of other dates that share almost no sounds.

**It is uneven.** By date the correlation runs from .00 on 19 March 2015, where two of four pairs hunt at opposite times (-.37 and -.36), to +.79 on 31 March 2015.

## Sonar

241a/b were in a naval sonar experiment on 29 August 2019 ([S164F](../../SOURCES.md#s164f-double-deployments), Table 3.4, first run at 16:43 UTC). Our first version did not say so.
Of their 172 minutes away from shared clicks 127 precede that run, and 241a hunts in none of them, so no unexposed score exists for this pair in the stricter form. Without the pair the result holds (table above).

## What it does not say

- **Not who leads, or how.** Sight, touch, habit, prey and sound would all do this. T-373 found no pull of one whale's dive cycle on the next dive of another, on some of the same days.
- **The far pairs are a thin control.** Two dates, both in Norway, where males hunt alone. They argue against a shared time of day there, not in the Caribbean.
- "Side by side" is known from tagging and shared clicks, not from positions. For 078b, tagging on the same day did not mean it.

## What would settle it

Pairs with GPS or measured ranges, where the same two whales are near for hours and then apart. In [T-1349](https://github.com/DenisSergeevitch/whales2human/pull/1349) one such pair showed no link between distance and being in step, up to 2.4 km.
To reach a signal, find moments when only one whale could have known that the other was leaving.
