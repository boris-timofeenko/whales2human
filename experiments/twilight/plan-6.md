# Seventh plan: eleven places in the Atlantic

25 December 2026, @boris-timofeenko. Written before any count of sperm whales by time of day was made from this table. What the paper says about them was read and is named below.

**Why.** In the Gulf the drop before sunrise stands at recorders on 685 to about 1,100 m and not on 1,300 m or more ([plan-5.md](plan-5.md)). That depth was seen after the fact and in one sea. Another sea can say whether whales over such slopes are quiet before sunrise at all.

**Data.** Cohen, Frasier, Baumann-Pickering and Hildebrand (2023), [doi 10.6076/D1WS32](https://doi.org/10.6076/D1WS32), CC0, the copy at [Zenodo](https://zenodo.org/records/10017459): sperm whale clicks per five minutes at eleven recorders along the slope from Georges Bank to Florida, May 2016 to April 2019, 750 to 1,210 m (one lay on 450 m at first). `SpermWhale_5minBin.csv`, SHA-256 `b21add8d0d98d1f9cd00e453a188bb0a32eeb8faf6b4f330037fd206a8e71cfd`. The readme does not name the time zone. The common dolphins of the same archive stop at sunrise if the times are read as UTC and nowhere near it if they are read as local, so they are UTC.

**Known before.** [The paper](https://doi.org/10.3354/meps14396) smooths the day with five knots, finds patterns that change with place and season and among them "dawn avoidance". Its supplement shows the curves. By eye one place, BS, is low near sunrise, two, NC and HAT, are low late at night and rising by sunrise. A half-hour drop could not show in such curves.

**Vote** ([atlantic.py](atlantic.py)). A bin has whales with 20 clicks or more, the limit of the paper. Windows as in plan 4: from 42 minutes before sunrise to sunrise, against 2.5 to 1.1 h before and 0.4 to 1.8 h after, which cancels a straight slide from night to day. All eleven places together, each against itself, weighted by its dawn bins. Blocks of four days drawn anew, the same for all places. **It passes if dawn is lower at one-sided p < .025.** All eleven lie at the depths where the Gulf has the drop, so -15% or more is foreseen. If the interval excludes -10%, the drop is not a rule of the slope outside the Gulf.

**No vote:** the limit of one click, sunset, each place, and whether shallower places drop more. The range of depths is too small to test the absence on 1,300 m.

## Note after the score, 25 December 2026

The vote passed by its letter, -5% (-8 to -2), p .001, and **it does not show a drop.** By half hours ([output](results/atlantic.txt)) the share of bins with whales is .069 to .071 through the end of the night, .073 half an hour before sunrise, .081 at sunrise and .099 four hours later. Dawn is not below the night. The curve steps up, and a bent step lies below the straight line between its sides. The windows cancel a straight slide only, which the plan did not think of. The interval leaves out -10%, so by the last sentence of the vote the drop of the Gulf is not a rule of the slope elsewhere. Only the part of the program for sunset was mended before the score (a negative number of a block), nothing in the vote.
