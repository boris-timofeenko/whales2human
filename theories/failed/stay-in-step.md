# T-1357 · Companions start hunting together, and no adjustment dive by dive was detected

**Failed: that whales tagged side by side keep in step by adjusting to each other's dives.** [T-1351](../current/hunt-together.md) found them hunting in the same minutes, except two of the 14 pairs.
Keep only their common starts after a rest, put each whale's own hunts and pauses in between in another order, and they coincide just as much: +.31 against the real +.29 (p = .76).

**What survives is narrower and rests on few events.** With only the first start of the day kept, chance falls to +.09 (p = .0004), so later common starts matter. But both whales ended a rest within five minutes of each other
**only six times, on four of the nine dates**. Without those four dates nothing is left to explain (+.10 against +.05, p = .30). The end of a rest, when somebody has to go first, is a place to look, not yet a habit shown.

@Danikanik · [#1357](https://github.com/DenisSergeevitch/whales2human/pull/1357). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/stay-in-step/plan.md)
· [output](../../experiments/stay-in-step/output.txt) · [replay](../../experiments/README.md#stay-in-step). Exploratory: every date has been used here before.

## Why this test

Whales are tagged together at the surface, so they begin together. If their cycles are about as long, they stay in step for hours with no link at all. T-1351 turned each record round to get its chance level, and that destroys the common start too.
The rival is therefore built into the way the data were collected.

| Chance worlds: each whale's own hunts and pauses in another order | Real | Chance | p |
| --- | ---: | ---: | ---: |
| First start of the day kept | +.291 | +.085 | .0004 |
| **Every start after a rest of more than 25 min kept too** | **+.291** | **+.311** | **.76** |

Nine dates, only minutes more than 20 minutes from a click that both tags list. 13 of the 14 pairs keep at least 60 such minutes and count. The second row decides. The rule reads "in step only through shared starts".

## Trying to break it

Chosen after the score, always with the starts after rests kept.

| Variation | Real against chance | p |
| --- | ---: | ---: |
| A rest is a pause over 15, 20, 40 or 60 min | +.29 against +.31, +.32, +.28, +.29 | .92, .89, .43, .50 |
| Without any one date | | .54 to .84 |
| Without the first two common hours | +.38 against +.43 | .90 |
| Without 241a/b, the pair exposed to sonar | +.27 against +.27 | .52 |
| All minutes, also beside shared clicks | +.39 against +.34 | .052 |
| A second program sharing no code | +.302 against +.318 | .71 |

The one variation that comes close uses the minutes beside clicks heard on both tags. Those minutes were picked by both whales being under water at once, which is why the plan left them out.

## Pressure sees more than clicks

*Added 2026-12-22.* In [#1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) @tutaf reads the dives of five of these dates from pressure sensors. Companions often leave the surface together, also after ordinary stays:
with both stays under 25 minutes, the second whale left within a minute in 8 of 17 dives, against 1.5 by luck (p = .00003, found after the score, count corrected there). We have not repeated this.

It does not contradict the score above, which uses clicks and finds a weak pull only 35% of the time. But it means that **"no sign in clicks" must not be read as "no adjustment"**. Joint departures are the better place to look.

## Common rests and sonar

*Added 2026-12-22 after the maintainer's review.* The six common ends of a rest over 25 minutes fall on 11 September 2002, 31 March 2015 (three), 29 August 2019 and 3 August 2021.

241a/b, on 29 August 2019, were in a naval sonar experiment ([S164F](../../SOURCES.md#s164f-double-deployments), Table 3.4). Our first version did not say so. Of their 172 minutes away from shared clicks 127 precede the first sonar run, and 241a hunts in none of them.
Without the pair the verdict stays: with the first start kept +.27 against +.09 (p = .005), with starts after rests kept +.27 against +.27 (p = .52).

## What it does not say

- **A weak pull is not excluded.** If each pause removed all of the lag to the other whale, the test would have found it 98% of the time. At half of the lag it finds 55%, at a quarter 35%.
- It fits [T-373](../current/dive-phase.md), which also found no pull of one whale's cycle on the next dive of another and was too weak to exclude it.
- Common rests can come from the group, the prey, the hour or a sound. Nothing here tells these apart.

## What would settle it

The ends of rests. When two whales have rested together for half an hour, does the second leave sooner after the first than its own rests predict, and only when it can hear the first?
Here 14 pairs hold only a handful of common rests, so this needs new paired tags with sound.
