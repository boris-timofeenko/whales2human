# Plan: does a whale's next dive resemble its last one more than its other dives of the day?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** A listener test needs to know what the whale would have done anyway. T-1229, T-1328 and T-1357 take that from the whale's own other dives in any order.
If dives drift through the day, the last dive is a better guide than the rest, those baselines are too blunt, and two whales drifting together can look like one answering the other. #1369 met exactly that for depth.

**Data.** S429C click times and depths, tags that are the only one of their date in the table. No companion test here could use them, so these dates are new to this question.
Hunts are those of T-1229: usual clicks without 8 silent minutes, 10 minutes or longer, median depth 200 m or more. The first hunt of a record is left out, because tagging may disturb it. At least 4 dives: 43 tags on 43 dates, 421 dives, 15 tags off Norway.

**Three quantities.** Length of the hunt, silence before it, median depth of its clicks.

**Score.** Ranks within each tag. Mean product of neighbours' ranks, averaged over tags with equal weight. Chance: the same dives of the same whale in random order, 4,999 times. One-sided, neighbours alike.

**Rule.** For each quantity "the last dive counts more" if p ≤ .05 / 3. Otherwise "not shown".

**Power.** A true likeness of .2, .3 and .4 between neighbours is found in 49%, 88% and 98% of 200 made-up sets, none in 2%.

**Then, whatever the score says.** (1) Is it a trend through the day or memory from dive to dive? Repeat with a straight line taken out of each tag, against the same treatment of shuffled dives.
(2) How well is the next dive forecast on dates left out, from other whales, the whale's earlier mean, and its last dive? What is left is what a companion test has to beat.
(3) Warm water and Norway apart, tags with exposure to sonar or air guns are not marked in this table.

**Seen before writing this.** How many dives each tag has. #1369's report of a common drift in depth on pairs. No order effect on these tags.

**Limits known now.** One whale per date says nothing about listening. A likeness of neighbours can come from food, hour, or the whale. Clicks stand in for hunts.
