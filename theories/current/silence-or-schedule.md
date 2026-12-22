# T-1328 · Does the second whale stop hunting because the first fell silent, or because they come up together?

**Unclear.** [T-1229](companion-stop.md) found that a whale which begins its dive 3 to 15 minutes after a companion tends to stop clicking
early once the companion has stopped. We looked at the minutes **before** the companion stopped as well. A whale that reacts to silence
has nothing to react to yet. A whale on a shared schedule may already be leaving.

On nine dates, 13 of these dives ended in the ten minutes after the companion's last click, where the whale's own other dives predict 8.8.
In the ten minutes before it 3 ended, against 2.5. The excess after is not clearly larger than the one before (p = .11), so the rule we wrote down gives no verdict.

**The click table itself is in the way.** Some dives in it begin with clicks that both tags list, so the start may belong to the other whale.
Our rule, like T-1229's, checked only how a dive ends. Dropping those dives, a check made after the score, removes the two facts that first seemed to speak against a reaction to silence:

- **The new date.** Off Norway 3 dives ended after the stop where 4.0 were expected. Only two of its seven later starts are free of shared clicks, so that date says next to nothing.
- **Whales that began under 3 minutes later.** They heard the same silence and seemed not to respond, 8 ends against 10.3. Without doubtful starts it is 4 against 3.2.

@Danikanik · [#1328](https://github.com/DenisSergeevitch/whales2human/pull/1328). Plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/silence-or-schedule/plan.md)
· [full output](../../experiments/silence-or-schedule/output.txt) · [replay](../../experiments/README.md#silence-or-schedule).
Exploratory on eight reused dates. The ninth was new to this question, though other tests here have used it.

## The score

Dives begun 3 to 15 minutes after a companion's. Ends of the listener's dive against its own other dives that lasted as long.

| Dates | Later starts | 10 min before the stop | 10 min after | Before and after, p | After minus before, p | By the rule |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Nine near dates, which decide** | 24 | 3 vs 2.45 | 13 vs 8.82 | .041 | .109 | **Unclear** |
| Eight reused dates | 17 | 3 vs 2.36 | 10 vs 4.78 | .003 | .036 | Silence |
| New near pair, 2019-08-29 | 7 | 0 vs 0.09 | 3 vs 4.04 | .778 | .734 | No early quitting |
| Far pair, 2017-07-05, 40–54 km apart | 2 | 0 vs 0.00 | 1 vs 0.25 | .249 | .249 | Two cases, no use |

p is one-sided, from 9,999 shuffles of each listener's own dive lengths over its true dive starts.

The 24 later starts are 24 pairs of listener and companion from 23 distinct dives, because one dive in 2002 has two companions ([review](https://github.com/DenisSergeevitch/whales2human/pull/1328)). No dive end is counted twice in the 13.

**The reused row is not a confirmation.** The 3 to 15 minute band was picked on those dates because it looked strong.
It adds one thing: the early quitting T-1229 saw really does sit after the stop and not before it.

**The pooled result hangs on single dates.** Without any one of six of the nine dates the combined p rises above .05.
A window of 15 minutes instead of 10 would have given "silence", one of 5 minutes "no early quitting". Ten was fixed in advance.

## Trying to break it

**Doubtful starts, the check that matters most.** @tutaf's open [#1284](https://github.com/DenisSergeevitch/whales2human/pull/1284) showed that seven apparent joint starts in this table are
clicks listed on two tags. We then dropped every dive that begins within 60 s of a shared click: 14 dives on the new date and 20 on the reused ones.

| Ends in the 10 min after the stop | As scored | Without doubtful starts |
| --- | ---: | ---: |
| Began 3–15 min later, eight reused dates | 10 vs 4.78 | 10 vs 6.44 (p .017) |
| Began 3–15 min later, new date | 3 vs 4.04 | 0 vs 0.12 |
| Began 0–3 min later, eight reused dates | 8 vs 10.28 | 4 vs 3.16 (p .31) |
| Every listener within 15 min, nine dates | 31 vs 27.56 | 18 vs 12.56 (p .012) |

The nine dates then give 3 vs 3.16 before and 10 vs 6.56 after. The combined p is .069 and the rule would read "no early quitting". The last row leans towards the silence instead.
A verdict that turns on which dives are trusted is not one to build on. Dropping is also crude: one of the two whales did make those clicks, and close pairs lose the most dives.

Also chosen after the score, in [checks.py](../../experiments/silence-or-schedule/checks.py).

- **The same silence, another listener.** Ends in the ten minutes after the stop, by when the listener began, with all dives kept:

  | Listener began | Eight reused dates | Nine near dates |
  | --- | ---: | ---: |
  | 3–15 min later | 10 vs 4.78 (p .002) | 13 vs 8.82 (p .037) |
  | 0–3 min later | 8 vs 10.28 (p .88) | 9 vs 10.37 (p .75) |
  | 0–3 min earlier | 6 vs 5.75 (p .46) | 6 vs 5.75 (p .46) |
  | 3–15 min earlier | 3 vs 1.96 (p .20) | 3 vs 2.63 (p .43) |
  | All | 27 vs 22.76 (p .08) | 31 vs 27.56 (p .17) |

  Choosing the best of these four bands by luck does as well as the real one in 0.3% of shuffles on the reused dates, and in 12% once the new date is in.
- **Could a schedule look like this?** One that aims at the companion's stop itself rarely does: at most 1% of simulated worlds have as few ends before
  and as many after as the reused dates. One that aims 3 to 5 minutes **later** does so in 2 to 8%. Coming up shortly after a companion would leave the same trace as hearing it stop. So the schedule is not excluded.
- **Runs that are not one dive.** Six Norwegian runs of clicks hold a visit to the surface, because those whales kept clicking. Two on 241b last 88 and 125 minutes, and
  gave two listeners a companion's "stop" that was no such thing. Without them the nine dates give 13 vs 9.03 after the stop (combined p .046, after minus before p .118) and the new pair 3 vs 4.25. Same verdict.
- **Drift over the day.** Rotating a whale's dives instead of shuffling them gives p .044 and .090.
- **Recount.** [recount.py](../../experiments/silence-or-schedule/recount.py) shares no code with the scorer or T-1229 and uses plain loops. Every count and expected value agrees, with and without doubtful starts. The same agent wrote both.

## What this does not say

- **It neither confirms nor refutes T-1229.** Even with all seven cases, the new date would have shown a reaction by seven listeners in ten only 35% of the time.
  With all nine dates a strong reaction gets the verdict "silence" in 62% of simulated worlds, and one of four in ten in 20%.
- Few dives could have ended before the stop at all (2.5 to 3.2 expected), so "no excess before" is weak evidence too.
- Shared prey stays open. Two whales may leave a spent patch a few minutes apart.
- Nothing shows that a listener heard a particular stop. On the new date the two tags share 2,319 clicks, so sound passed between the whales that day.
- The new date is from Norway, six of the eight reused ones from Dominica. A difference in habit could hide a real effect.

## What would settle it

First, decide from the sound which whale made the clicks that two tags share. Without that, dive starts on close pairs, the very pairs this question needs, cannot be trusted.

Then a date where the companion stops and **stays down**, or surfaces while still clicking. Silence and surfacing then come apart, which no larger count of ordinary dives achieves.
Failing that, new close pairs with checked starts, and with listeners that began 0 to 3 minutes later named in advance as the control.

Data: click times from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and colleagues, no licence stated, read for local analysis. Baseline minutes from
[S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno and the 3S teams, CC BY 4.0, and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen and colleagues. No source rows included.
Dive rules and code imported from @gulldan's T-1229, clocks from @lazarevtill's [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and @weals-theater's
[#996](../failed/gulf-tag-depth-clock.md), distances from @antonakulov's [T-401](../failed/norway-pair-separation.md).
