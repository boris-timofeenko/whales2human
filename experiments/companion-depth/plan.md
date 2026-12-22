# Plan: does a companion's last hunt tell how deep a whale goes next?

Owner @katymyk. Agent: Claude Opus 5.6 through Claude Code. Committed before the score was run.

A sperm whale rests at the surface and is about to dive. Its companion has just been clicking at,
say, 900 m. Does the first whale now hunt nearer to 900 m than its own earlier dives suggest?

| Explanation | What it predicts |
| --- | --- |
| The listener uses what it heard | Its next hunt shifts towards the depth of the companion's **latest** hunt |
| Food lies at one depth that day | Both hunt at like depths, but any other hunt of the companion that day tells as much as the latest |
| Each whale has its own habit | The companion adds nothing to the listener's own earlier hunts |

The second is the strongest rival. The test is built to tell it from the first.

## The test in short

- **Caller and listener.** Two or more whales tagged on one day, each in both roles. The data are the click times and tag depths of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Nobody measured whether the listener heard the clicks.
- **When.** The moment the listener leaves the surface for its next hunt. No later click of the companion is used.
- **Cue.** The median depth at which the companion clicked in its latest hunt, up to that moment.
- **Outcome.** The median depth of the listener's next hunt.
- **Own history.** Its last hunting depth and the mean of its last three.
- **Score.** One regression of the outcome on own history and the cue, each date weighing the same. The slope of the cue is in metres per metre: at 0.2 the listener goes 20 m deeper for each 100 m the companion was deeper.
- **Chance 1, which decides: another hunt of the same companion.** Each companion's hunts of that day are rotated against its real timetable. What the two whales share over the day stays, only *latest* is lost.
- **Chance 2: a companion from another date.** What the day shares is lost too.
- **Direction.** Towards the companion. One-sided p, 9,999 draws, seeds 1 and 2.

## Decision

The first line that fits is the verdict.

| Result | Verdict |
| --- | --- |
| p ≤ .05 against rotated hunts, forecasts of held-out dates improve, slope above 0 without any one date | Supported on reused recordings. New encounters needed |
| p ≤ .05 against other dates only, held-out forecasts improve | Whales of one day share a depth. The latest hunt is not shown to matter |
| One-sided 95% upper bound of the slope below 0.2 | Failed. A pull of 0.2 or more is excluded |
| Anything else | Not shown, and a pull of 0.2 is not excluded |

A pull of 0.2 is the smallest we would call useful. A whale's hunts vary by about 70 m, so smaller pulls would move a forecast by a few metres.

## Which recordings

Females and young in warm water, ten dates, 23 tags, on the clocks printed in [T-1229's plan](../companion-stop/plan.md#exact-definitions).

| Date | Cases per listener | Clock |
| --- | --- | --- |
| 2002-09-11 Gulf of Mexico | a 4, b 1, c 2 | Published local times. Hunts begun before 15:20 are dropped, air guns ran until 14:20 |
| 2010-08-10 Azores | a 6, b 6 | Printed starts, good to a minute |
| 2010-08-16 Azores | a 14, b 13 | same |
| 2014-04-29 Dominica | a 6, b 4 | Sounds both tags recorded |
| 2015-03-02 Dominica | b 5, c 4 | same |
| 2015-03-19 Dominica | a 7, b 2, c 7, d 9 | same |
| 2015-03-31 Dominica | a 5, b 4 | same |
| 2015-04-01 Dominica | a 7, b 6 | same |
| 2018-05-20 Dominica | a 7, b 7 | same |
| 2021-08-03 Azores | a 5, b 6 | same |
| **All** | **137** | 180 companion hunts, 44 of them still going when the listener left |

2003-09-10 in the Mediterranean is a check only, because sonar was tried on tagged whales that week. Adult males off Norway are left out. They have had this kind of test (below).

**Every date has been used here before, so the result is exploratory whatever it says.**

## What this can see

`--plan` lets a random wrong rotation play the true cue, pulls the listener's hunts and its later history towards it, and runs the test. 300 trials per row. It never uses the true pairing.

| Planted, metres per metre | p ≤ .05 | Upper bound below 0.2 |
| ---: | ---: | ---: |
| 0 | 6% | 65% |
| 0.1 | 20% | 30% |
| **0.2** | **56%** | 6% |
| 0.3 | 86% | 1% |
| 0.4 | 98% | 0% |

A pull of 0.1 would mostly be missed. With no pull at all, one run in three would still end in "not shown".

## Asked before

| Neighbour | It asked | Here |
| --- | --- | --- |
| [T-326](../../theories/failed/buzz-layer-depth.md), [T-331](../../theories/failed/dive-layer.md) | Do the depths of a companion's *feeding buzzes* over the last 20 to 30 minutes forecast a male's dive off Norway? Both retired | Females in warm water, all clicks of the latest hunt, and a comparison with other hunts of the same day |
| [T-428](../../theories/current/dive-depth.md) | Do *codas* heard at the surface forecast the depth of the next dive? 7 cue dives, inconclusive | Hunting clicks, whose depth is known |
| [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) | Does a whale at depth drift towards its neighbours within two minutes? r = .13 | The choice of depth a whole dive ahead |
| [T-1284](../../theories/failed/sonar-on.md) | Does a companion's clicking change where a diving whale starts to click? Not found | How deep it then hunts |

## Already seen

- The pages above, with the median dive depths by date and seven single dives that T-428 prints.
- On whales tagged alone, from the same table: median, 90% and late-hunt depth. The median varied least within a whale (67 m) and was the easiest to forecast, so it is the outcome.
- On the ten dates: counts, and slopes under *wrong* rotations inside `--plan`. They average +0.10, which is the part whales of one day share. No slope, difference or forecast with the true pairing was printed.

## Checks, reported and never deciding

| Doubt | Check |
| --- | --- |
| Both whales go deeper as the day passes | A straight trend for each date added to own history |
| It can only hear a companion that is still clicking | Cases with every companion still clicking when the listener leaves, and cases with none |
| Clocks, one place, one tag with short hunts | Without the two printed clocks, Dominica only, without 078d |
| Our depth measure or window | The depth 90% of minutes stay above, a companion heard within 30 minutes |
| One date | Each date, and the slope without it |
| Our arithmetic | A second program written from this text, with other code |

A plain count goes with the score: how often the listener moved from its last depth towards the companion, against rotated hunts.

## Exact definitions

**Clicks.** Per tag, unique times, tag depth 20 m or more. A *usual* click has no neighbour in its list within 0.2 s.

**Hunts,** as in [#1326](https://github.com/DenisSergeevitch/whales2human/pull/1326). A train is ten or more usual clicks with every gap at most 5 s. Trains less than 300 s apart are one hunt.
A hunt lasts 600 s or more with a median depth of 200 m or more over all its usual clicks, those between trains included.

**Hunting depth.** Count minutes from the first click of the hunt. Average the depths of the usual clicks in each minute that has any. Take the median of these minutes.

**Leaving the surface.** First click of the hunt minus (mean depth of its first five usual clicks) / 1.4 m/s.

**Companion's latest hunt.** Among its hunts of 900 s or more, the last one that began at least 900 s before the listener leaves. Its last click is at most 3,600 s before that moment, or still to come.
The cue is the median of its minute depths from minute 5 on, using only minutes that ended by the time the listener leaves. With two or three such companions, the mean of their cues.

**Case.** A hunt of the listener that is not its first, with a cue.

**Regression.** Outcome on a constant, the last hunting depth, the mean of up to three last hunting depths and the cue. Weight of a case: 1 / cases of its date. Held-out forecasts fit the other nine dates. Errors are absolute and dates weigh the same.

**Rotated hunts.** Each companion has n hunts of 900 s or more. Draw r from 0 to n − 1 for each companion. Its k-th hunt is replaced by hunt k + r, the end joining the start, cut at the same number of seconds after its first click. Timetable and cases stay.

**Other date.** Each companion gets a random tag of another date, rotated in the same way.

**p.** (1 + draws at or above the score) / 10,000. **Bounds.** Take g times the cue away from the outcome and test again, g in steps of 0.01.

**Seconds to add to each tag's own time:** [T-1229's table](../companion-stop/plan.md#exact-definitions), with sw15_078a, b, c and d on one clock. The skip of 9 to 17 s in 078c does not matter for depths averaged over minutes. For 2003-09-10: sw03_253a 0, b 582.55, c 2,363.91, from [#1326](https://github.com/DenisSergeevitch/whales2human/pull/1326).

## Run

Get `clall.txt` through Related Files in the [Marques et al. supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and keep it outside the repository. The script checks its SHA-256. Python 3.11 or newer with NumPy.

```sh
"$P" -I experiments/companion-depth/companion_depth.py "$D/S429C/clall.txt" --plan
"$P" -I experiments/companion-depth/companion_depth.py "$D/S429C/clall.txt"
```
