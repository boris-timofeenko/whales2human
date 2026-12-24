# Plan: does a blue whale choose the course of a lunge by the sun?

Written on 2026-12-24 before the course of any lunge was looked at.

**Question.** White sharks come at a bait with the sun behind them (Huveneers and colleagues 2015). A whale that feeds near the surface by day could do the same, or swim towards the sun and see krill as a dark cloud against the light. We found no paper that asked this of a whale.

**Data.** 25 blue whales off California with 37,816 marked lunges, course, depth and positions (Fahlbusch and colleagues, Stanford Digital Repository vr124gm5897). Seen so far: how many lunges there are by depth, hour and height of the sun. The course of the body was compared with the way between two positions, to check the compass, and with the light sensor of the tag. Neither looks at lunges.

**Units.** Lunges above 50 m with the sun 5 to 70 degrees high. Lunges less than 5 minutes apart are one burst. Whales with 10 bursts or more: seven, 280 bursts.

**Course.** Mean course of the 10 s before the mark of a lunge, turned by the mean difference between the compass and the way made good of the same tag. Seconds with the nose more than 60 degrees up or down do not count.

**Score.** For each burst the mean of cos(course minus bearing of the sun): +1 straight at the sun, -1 sun behind. Mean over all bursts, minus what the same whale's courses give with the sun of its other bursts. For that the row of bearings of a whale is turned round against its row of courses by a random number of bursts, 5,000 times, all whales at once. So a whale that always swims along the coast scores nothing.

**Vote.** Two-sided p below .05, and the same sign in at least five of seven whales.

**What makes it fail:** anything else.

**Rival, if it passes.** Wind, swell and tide change with the hour as the sun does. The same score for lunges below 100 m, where no direction of the light is left, at the same heights of the sun. If these show it too, it is the hour and not the light. The same for lunges by night against the bearing of the sun below the horizon.

**Limits known now.** Two whales give 201 of the 280 bursts. Clouds are not known. Off California in the morning there is often fog.

**Power** (`results/planted.txt`, made-up courses): if 20% of the bursts go by the sun the vote passes in 42% of sets, at 30% in 73%, at 40% in 92%. With none it passes in 6%, a little over the 5% promised.
