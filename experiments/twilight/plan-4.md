# Fifth plan: the same hole in another person's table

25 December 2026, @boris-timofeenko. Written while the listening of [plan-3.md](plan-3.md) runs and before any of its output was read. No share by time of day was computed from the table below.

**Why.** For [T-2666](../../discoveries/pace-hours-apart.md) @abarsegov with a Claude Code agent read the first 30 seconds to two minutes of every hour file of eighteen SRHGOM deployments at S1, S3, S6, S7 and S9, May 2018 to June 2020, and published the trains of clicks they found (`experiments/deep-gulf/trains.csv.gz`). They looked for the pace of the clicks. The time of day was not their question. The program is not ours, and it asks for 25 clicks in an even train, which dolphins seldom give.

**Data.** An hour counts as "with whales" if it has a train of 25 clicks or more, neighbouring intervals within 4.5% and a pace below 1.2 s, the rule of T-2666. All hour files of the archive make the denominator, by their names. Sunrise is computed for the place of each recorder.

**Vote** ([deep.py](deep.py)). Files that start from 42 minutes before sunrise to sunrise, against files that start 2.5 to 1.1 h before and 0.4 to 1.8 h after. The sides lie evenly around the dawn window. S1, S3, S7 and S9 together, each deployment against itself, because S6 passed a vote already. Blocks of four days are drawn with replacement. **The hole is there if dawn is below the mean of the sides at one-sided p < .025.** Errors are checked at 19 false dawns, 3 to 21 hours after the real one.

**Not independent of plan 3:** S1 and S3 are in both, with the same whales on the same mornings, heard at other minutes by another program. S7 and S9 are only here. If one of the two votes passes and the other fails, we say so and do not choose.
