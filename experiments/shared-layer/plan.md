# Plan: do two whales hunt at the same depth because they are together, or because the food is there?

22 December 2026. @katymyk with Claude Opus 5.6 through Claude Code. Committed before the score. Follows [T-1369](../../theories/failed/companion-depth.md).

**Question.** T-1369 found that whales of one day share a hunting depth that drifts, and could not say why. If a layer of prey moves up and down over a wide area, two whales
that are apart should drift alike too. If they drift alike only because they stay together, whales apart should not.

**Data.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), pinned checksum. Hunts and hunting depth (median of minute depths) exactly as in T-1369: `hunts()` is imported from `companion_depth.py`.

| Set | Pairs | Why they are in it |
| --- | --- | --- |
| **Together**, 15 pairs, 11 dates | 254a/b/c, 222a/b, 228a/b, 119a/b, 061b/c, 078a/c, 078a/d, 078c/d, 090a/b, 091a/b, 140a/b, 215a/b, 241a/b | Clicks of one whale are on the other's list, printed starts for 2010, or logged diving together (241a/b) |
| **Apart**, 10 pairs, 7 dates | 182a/b, 186a/b, 255b/c, 254a/255b, 254a/255c | 5 to 65 km apart by [T-401](../../theories/failed/norway-pair-separation.md) |
| | 078a/b, 078b/c, 106a/b, 114a/b, 100a/b | Almost no shared sounds ([#1351](https://github.com/DenisSergeevitch/whales2human/pull/1351), [#1363](https://github.com/DenisSergeevitch/whales2human/pull/1363)). Distance not measured |

Clocks: T-1369 for its dates, 4,230 s for 241b, tag-on log for 106, 114 and 100 (#1363), S148M origins for 182 and 186 (#1351), tag-on gaps of T-401 for 254 and 255 (good to minutes).

**Score.** For every two hunts of a pair that overlap by at least 5 minutes, multiply how far each is from its own whale's mean depth of the day. Sum over hunts and pairs, divide by the same
sum of sizes, so +1 is full agreement and 0 none. A pair needs three matched hunts on both sides. **Chance:** the depths of each whale are turned round by its own random amount, 9,999 times. One-sided.

**Power**, on made-up depths at the real hunt times (`--plan`). Share is the part of the variance that two whales have in common.

| Share in common | 0 | .3 | .5 | .7 |
| --- | ---: | ---: | ---: | ---: |
| Together passes | 4 to 8% | 59 to 78% | 95 to 100% | 100% |
| **Apart passes** | 4 to 8% | 25 to 30% | 54 to 60% | 84 to 89% |

If Together shares half and Apart nothing, the rule below says so in 58% of tries.

**Rule.**

- **A wide layer** if Apart has p at most .05.
- **Being together** if Together has p at most .05, Apart does not, and the difference between the two has a 95% interval above zero (dates drawn with replacement, 4,999 times).
- **Undecided** otherwise. Given the power, this is a likely outcome.

**Checks that do not decide.** Without any one date. Apart by measured distance and by few shared sounds separately. Apart in 2017 before the first active sonar (28,687 s on 182a, 55,689 s on 186a), since one sonar can move two
distant whales. Overlap of 1 and 10 minutes. If Apart passes: the same score with partners from another date at the same hour of the record.

**Known before the score.** Together is not new: T-1369 already found a link of +.47 on most of these pairs. For Apart I know the hunt times, the counts and each whale's spread of depths, printed for the power table, and not
how the depths of two whales line up. T-401 printed correlations of minute depth for some Norwegian pairs. These follow the dive cycle and not the hunting depth.

**Limits known in advance.** The far pairs are mostly males off Norway, the near ones mostly females and young in warm water, so place and sex differ along with distance. Exposure times for 2019 are not in the table.
