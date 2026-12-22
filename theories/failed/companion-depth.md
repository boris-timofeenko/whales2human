# T-1369 · Does a companion's last hunt tell how deep a whale goes next?

**No sign that the whale uses what it heard, although our own rule said yes.** A sperm whale is about to dive. Its tagged companion has just been
clicking at some depth. Over 137 dives the whale then hunted a little nearer to that depth than its own earlier dives suggest: 27 m for each 100 m
the companion was deeper. Other hunts of the same companion that day gave 9 m (p = .002). That passed the test we had written down.

**Then we tried a hunt nobody could have heard yet.** In 90 of these dives the companion had not started its next hunt when the first whale left the surface.
That later hunt told more, 47 m per 100 m. The one just heard told nothing on the same 90 dives, −1 m.
A cue that works better before it exists is not a cue.
The other 47 dives have no later hunt to compare. There the hunt just heard did tell more than chance (54 m against 20 m, p = .003), so [this check cannot speak for them](#the-other-47-dives).

**What is left is a depth the two whales share.** They go shallower or deeper together over the hours. Allow each day a steady drift and the latest hunt
no longer stands out (p = .16). Food at a common depth, or whales that keep together below, would both do this. We cannot tell which.

@katymyk with Claude Opus 5.6 through Claude Code · [#1369](https://github.com/DenisSergeevitch/whales2human/pull/1369)
· [plan](../../experiments/companion-depth/plan.md), [committed before the score](https://github.com/katymyk/whales2human/commit/df3f012063911c4814b8e739bf5b50f6de31eda0)
· [score](../../experiments/companion-depth/output.txt) · [checks](../../experiments/companion-depth/checks.txt) · [replay](../../experiments/README.md#a-companions-last-hunt).
Exploratory: every date was used here before, for other questions.

## The question

Hunting whales click about twice a second, so a resting whale may hear a companion at work below. Knowing where it found food could be useful.

| Explanation | What it predicts | What we saw |
| --- | --- | --- |
| The listener uses what it heard | The companion's latest hunt tells more than its other hunts, the next one included | The next one told more |
| Food lies at one depth that day, and the depth drifts | Hunts close in time are alike, heard or not | Fits |
| Each whale has its own habit | The companion adds nothing | Does not fit |

We used the [click times and depths of tagged whales](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Marques et al. and the tag teams:
23 tags on ten dates in the Gulf of Mexico, the Azores and Dominica. The forecast is made when the listener leaves the surface.
It starts from the listener's last hunting depth and the mean of its last three, then adds the median depth of the companion's clicks in its latest hunt.
The [plan](../../experiments/companion-depth/plan.md) has the exact rules.

## The planned score

| | Result |
| --- | ---: |
| Slope of the companion's latest hunt | +0.274 m per m (95% +0.08 to +0.40) |
| Its other hunts of that day instead | +0.093 on average, p = .0021 |
| A whale from another date instead | p = .0002 |
| Slope without any one date | +0.22 to +0.36 |
| Forecast error on held-out dates | 67.4 m from own history, 65.8 m with the companion |

By the plan this reads "supported on reused recordings". Three things in the same output spoke against it:

- **A plain count shows nothing.** The listener moved from its last depth towards the companion in 73 of 137 dives. With other hunts of the companion it is 76.
- **The gain is 1.6 m.** Simply repeating the listener's last depth does better than either forecast, 64.7 m.
- **A straight drift for each date removes the result.** The slope is then +0.204 against +0.146 for other hunts, p = .17. This check was in the plan, without a vote.

## Breaking it

All of this was chosen after the score.

**A hunt that had not begun.** Same dives, same rule, one hunt of the companion against another. Slopes in metres per metre.

| Compared with the latest hunt | Dives | Latest | The other | Latest minus other, 95% over dates |
| --- | ---: | ---: | ---: | ---: |
| One hunt earlier | 122 | +0.27 | +0.10 | +0.02 to +0.39 |
| **Next hunt, not begun when the listener left** | **90** | **−0.01** | **+0.47** | **−0.80 to −0.08** |
| Of these, begun within 15 min | 47 | −0.17 | +0.44 | −1.14 to −0.12 |
| Of these, begun later | 50 | +0.19 | +0.36 | −0.68 to +0.24 |

The next hunt wins without any one date (+0.44 to +0.52, against −0.12 to +0.19 for the latest). Among hunts begun more than 15 minutes later the lead is smaller and could be chance.
The rows overlap, because a listener can have several companions.

<a id="the-other-47-dives"></a>**The other 47 dives point the other way.** @yesetsissenov noticed this [in review](https://github.com/DenisSergeevitch/whales2human/pull/1369), and we get the same. All of the planned slope sits where the companion had no later hunt that we could use.

| Dives | Latest hunt | Its other hunts of that day | p | p with a drift for each date |
| --- | ---: | ---: | ---: | ---: |
| 90 with a later hunt | −0.01 | −0.01 | .49 | .51 |
| **47 without one** | **+0.54** | +0.20 | **.003** | .07 |

This holds without any one date (+0.43 to +0.88). It does not rescue the theory: the split was made after the score, random splits of the same size differ as much in 6% of cases, and a drift takes most of it away.
But the check that retired the theory could not be run on these dives.

**One trap.** A companion's later hunt might also follow the listener's. So +0.47 does not prove a shared food layer.
But if whales followed the last hunt they heard, the latest hunt should have told something on these 90 dives too.

**Drift alone passes our test.** We shuffled every whale's own hunts, so that nobody could respond, and gave both whales of a date one common drift.

| Common drift, SD in m per hour | Frozen test passes |
| ---: | ---: |
| 0 | 3% |
| 10 | 23% |
| 20 | 67% |
| 30 | 89% |

On the real dates a straight line through the listeners' hunts rises or falls by 16 to 45 m per hour, part of it noise. Listener and companion drifted the same way on nine of ten.
Our comparison with other hunts of the day assumed that a day has one depth. It has a moving one. **The rule was built with a hole, and the pass fell through it.**
With a drift allowed for each date, the test would still find a pull of 0.2 in 72% of trials.

**Few dives carry it.** Taking away the four dives that help most, of 137, leaves +0.10 (p = .06). Choosing the worst four always hurts, so this only shows how thin the result is.
In the 108 dives within 100 m of the listener's own recent mean the slope is +0.003.

**The arithmetic holds.** [recount.py](../../experiments/companion-depth/recount.py) shares no code with the scorer. It gives the same 137 cases, slope +0.2736, p between .001 and .005 over four seeds,
and the same −0.009 and +0.471 for the 90 dives. The same agent wrote both.

## What this does not say

- **A small pull stays possible.** The test would miss 0.1 most of the time, 90 dives are few, and the other 47 lean towards a pull.
- **Nobody measured hearing** or the distance between the whales.
- **Drift is not explained.** Prey that moves through the day, the sea floor under a travelling group and whales that keep in touch below would look alike. [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) finds neighbours at similar depths in the same minute on a different kind of recording. How long that lasts is not shown there.
- **Independence.** All dates are reused, and two of the whales each wore a tag on two dates.

## Keep this

**Test a heard cue against the same kind of event that comes just after the decision.** Shuffling a companion's day removes the slow drift that two whales share, so a shared drift looks like listening.
It costs one line, and it turned our p = .002 around.

**What would settle it:** new tag pairs with measured prey depth, or days when the companion's last hunt and the group's drift point in opposite directions.
