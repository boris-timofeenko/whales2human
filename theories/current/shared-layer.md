# T-1401 · Do whales share a hunting depth because the food is there, or because they are together?

**Undecided.** Whales that we took for companions drift in hunting depth together (agreement +.36, where 1 is full and 0 is none, p = .015). For whales that are apart this is not shown (+.10, p = .30).
But the pairs apart are too few to say that the two groups differ.

**In warm water the agreement is stronger: +.55 on 14 pairs (p = .0001).** One pair off Norway holds 73% of the weight of +.36 and hides this.

**On the way we found a trap.** Whales in warm water hunt shallower and shallower as the tag record goes on, by about 13 m per hour, on 11 of 13 dates (p = .023). So two whales
that never met can look linked in depth.

@katymyk with Claude Opus 5.6 through Claude Code · [#1401](https://github.com/DenisSergeevitch/whales2human/pull/1401) · follows [T-1369](../failed/companion-depth.md)
· [plan](../../experiments/shared-layer/plan.md), [committed before the score](https://github.com/katymyk/whales2human/commit/1a21df20b02b46fd858a733067f387820f2ef4bd), locally until this PR
· [score](../../experiments/shared-layer/output.txt) · [checks](../../experiments/shared-layer/checks.txt) · [replay](../../experiments/README.md#a-shared-hunting-depth).
Exploratory: every date was used here before.

## The test

[T-1369](../failed/companion-depth.md) found that whales of one day share a depth that drifts. A layer of prey that rises and sinks over a wide area would move distant whales alike too. Whales that only keep together would
agree when near and not when apart.

| Pairs, by [click times and depths](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) | Agreement | p | By date |
| --- | ---: | ---: | --- |
| Together, 15 pairs, 11 dates | **+.36** | .015 | 95% +.29 to +.77 |
| of these, 241a/b off Norway | +.29 | .12 | one date, 73% of the weight |
| of these, 14 pairs in warm water | **+.55** | .0001 | |
| Apart, 7 of 10 pairs, 4 dates | +.10 | .30 | +.87, +.05, +.14, +.02 |
| Difference | | | 95% -.43 to +.67 |

The four dates apart are 24 April 2014, 19 March 2015, 5 July 2017 and 12 September 2019. The last two hold 96% of the weight. The program also prints an interval for Apart, +.02 to +.80. It cannot reach zero, because all four dates are above it, so do not read it as evidence.

Each hunt is compared with its own whale's mean of the day, for hunts of two whales that overlap by five minutes or more. Chance turns each whale's depths round within its day. The plan asked for a clear difference to say "together" and for a
yes in Apart to say "a wide layer". Neither happened.

**A weak no.** If two distant whales had half of their drift in common, Apart would have passed in 54 to 60% of tries. Three of its ten pairs had fewer than three matched hunts.

## Were the companions near each other?

@yesetsissenov asked this [in review](https://github.com/DenisSergeevitch/whales2human/pull/1401). Our plan put pairs together because the clicks of one whale are on the other's list. **In this table that does not show for seven of the 15 pairs**: they
share no more clicks than 60 wrong clocks give ([count](../../experiments/shared-layer/near.txt)).

| Pairs | What we know | Agreement | Each pair the same |
| --- | --- | ---: | ---: |
| 119a/b, 061b/c, 078c/d, 090a/b, 091a/b, 241a/b | More shared clicks than any wrong clock | +.33 (p .07) | +.61 (p .0004) |
| with 140a/b and 215a/b | Well above the usual wrong clock, not above every one | +.32 (p .06) | +.50 (p .0009) |
| 254a/b/c, 222a/b, 228a/b, 078a/c, 078a/d | No more than wrong clocks | +.58 (p .002) | +.50 (p .009) |

- **Five of the seven have other evidence.** The distances between 254a, b and c were measured from their own clicks ([S344L](../../SOURCES.md#s344l-three-tag-distances)). 222a and 222b were seen together over several years
  ([S300D](../../SOURCES.md#a-separate-azores-pair)). 078a and 078c share nine codas ([#1363](https://github.com/DenisSergeevitch/whales2human/pull/1363)).
- **For 228a/b and 078a/d we know of none.** The clocks of 2010 are printed starts, so shared clicks could not show there anyway.
- **On the pairs with clear shared clicks alone the planned score would not have passed**, because 241a/b then weighs even more. Counting each pair the same, it would.

## Trying to break it

All chosen after the score.

- **Every pair counted the same.** Together gives +.50 (p .0002), pairs 5 to 65 km apart +.03 (p .42).
- **Three warm-water pairs with few shared sounds gave +.80 (p .018), but that is one pair.** 114a/b has +.87 on 6 hunts. The other two rest on the 3 hunts of 078b.
- **The course of the day does not explain the companions.** We took out what whales of other dates do at the same time after tag-on. Together in warm water stays at +.56 (it was +.55).
- **A straight trend taken out of each whale** leaves Together at +.23 (p .10). With so few hunts per whale this also removes slow drift that two whales really share.
- **Without any one date** Together stays between +.33 and +.55, p at most .04.
- **A second program** by the same agent, sharing no code, gives [+.3620 and +.0992](../../experiments/shared-layer/recount.txt) on the same 122 and 55 matches. @yesetsissenov's own scorer gives +.362 and +.099.

## The trap

Laid over each other from tag-on, 307 warm-water pairs from different dates agree a little (+.15). In the first hour after tag-on whales hunt 64 m deeper than their own mean, and after 8 to 12 hours 58 m shallower.
Time of day and getting used to the tag would both do this, and we did not separate them. Off Norway we do not see it (+1 m per hour, five dates).

**For companion tests on this table:** compare with whales of other dates at the same time after tag-on. Shuffling a whale's own day hides this course.

## What this does not say

- **Nothing about communication.** T-1369 could not show that a whale uses the depth at which it heard another one.
- **Distance, sex and place are mixed.** The pairs known to be far apart are males off Norway. Most near pairs are from warm water. For the other pairs apart nobody measured the distance.
- **Sonar.** Distant whales off Norway may have heard the same sonar. Leaving out hunts after the first active sonar of 2017 changes nothing (+.09). For 2019 we had no exposure times.
- [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) finds similar depths in the same minute on seafloor recordings, between whales near one lander. It has no far pairs either.

**What would settle it:** more pairs tagged on one day in warm water, a known distance of several kilometres apart.
