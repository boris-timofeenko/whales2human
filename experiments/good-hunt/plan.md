# Plan: after a hunt with many feeding buzzes, does a whale hunt at the same depth again?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** To say that one whale changed another's next move, we need to know what sets that move without company. T-1376 found that neighbouring hunts of a whale are alike in depth, and left open why.
One simple reason is success: a whale that fed well goes back to the same depth, one that did not looks elsewhere.

**Data.** S429C click times and depths. A buzz is ten gaps in a row shorter than 0.1 s, the sound of a whale closing in on prey. Runs less than 1 s apart are one buzz. A buzz is an attempt, not a catch.
Hunts are those of T-1229. Many tags in this table list no buzzes, so a tag needs a median of 4 or more per hunt, and at least 5 whole hunts: 35 tags on 29 dates, 379 hunts, 21 tags off Norway.
Two tags on one whale count once.

**Score.** For every hunt, how much nearer in median depth the next hunt is than the whale's other hunts of that day. Comparing with the other hunts removes the trap that a hunt at an odd depth is far from everything.
Then the rank correlation of that nearness with buzzes per hour, within the tag. Tags are averaged within a date, dates weigh the same.

**Chance.** The buzz rates of the whale's hunts in random order, 4,999 times. One-sided: more buzzes, nearer.

**Rule.** "A good hunt is followed by the same depth" if p ≤ .05. Otherwise "not shown".

**Is it a reaction?** The same score with the hunt **before**. A layer of food that stays for hours brings both neighbours near. A reaction to success brings only the next one.
Only if next minus before also has p ≤ .05 will the page speak of a reaction.

**Power.** Made-up worlds in which a whale covers only 75% or 50% of the usual depth change after its best hunt are found in 58% and 98% of 200 tries. With no effect 8% were found, against 5% expected. We will recheck that with more tries.

**Also planned.** Norway and warm water apart. Other limits for a buzz. Without any one date.

**Seen before writing this.** Buzzes per hunt for each tag, and T-1376, whose tags partly overlap. Not how buzzes go with depth.

**Limits known now.** Buzz marks were made by several teams and may come from other whales nearby. Single whales, nothing about listening. Some tags were exposed to sonar.
