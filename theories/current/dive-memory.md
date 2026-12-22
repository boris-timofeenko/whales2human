# T-1376 · A whale's next dive resembles its last one, so its dives cannot be shuffled freely

**On 43 dates with one tagged whale each, neighbouring dives were alike in depth and in the silence before them, more than the same dives in random order** (p = .0002 for both).
For the length of the hunt this was not shown (p = .052).

**Why it matters here.** A listener test asks what a whale would have done without the other whale. Several take the answer from the whale's own other dives in any order.
[T-1229](companion-stop.md) and [T-1328](silence-or-schedule.md) shuffle the **lengths** of hunts, where we found no clear problem. Our [T-1357](https://github.com/DenisSergeevitch/whales2human/pull/1357) also shuffles **pauses**, which are not quite free. A test on depth would be affected most.
**The damage we could measure is small:** a false alarm rate of 7 to 8% instead of 5%.

@Danikanik · [#1376](https://github.com/DenisSergeevitch/whales2human/pull/1376). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/dive-memory/plan.md)
· [output](../../experiments/dive-memory/output.txt) · [replay](../../experiments/README.md#dive-memory). This is about single whales. It says nothing about communication.

## The score

421 hunts of 43 whales, each the only tag of its date in the click table S429C. The first hunt of each record is left out, because tagging may disturb it. The score is the mean product of neighbours' ranks within a tag.

| | Neighbours | Same dives in random order | p | Rule (p ≤ .017) |
| --- | ---: | ---: | ---: | --- |
| Silence before the hunt | +.06 | -.16 | .0002 | the last dive counts more |
| Median depth of the hunt | +.14 | -.16 | .0002 | the last dive counts more |
| Length of the hunt | -.08 | -.16 | .052 | not shown |

Random order gives less than zero because a dive is never its own neighbour. The gap between the columns is the effect, about .2 to .3.

## Trying to break it

The first three rows were named in the plan, the others chosen after the score.

| Check | Silence | Depth |
| --- | --- | --- |
| A straight line through the day taken out | holds, p .003 | weaker, p .039 |
| Warm water, 28 tags | p .0005 | p .0005 |
| **Off Norway, 15 tags** | **not shown, p .09** | **not shown, p .26** |
| Any one tag left out | p at most .0005 | p at most .0005 |
| Without Norway and the air-gun years 2001 to 2003, 24 tags | p .0005 | p .0005 |
| Two dives back | p .13 | p .008 |
| A second program sharing no code | same score, 0 of 2,000 as high | same score, 0 of 2,000 as high |

So it is a warm-water result. For depth, part of it is slow drift through the day. Most of it fades within two or three dives. The table does not mark which tags were exposed to sonar or air guns.

## What it means for listener tests

**It hardly improves a forecast.** For dives on dates left out, adding the last dive to the whale's earlier mean removes 9% of the squared error for silence (95% range -4 to 19%) and 5% for depth (-19 to 22%). Neither is clearly above zero.
What is left is large: a typical error of 25 minutes for the length of a hunt and 156 m for its depth. A companion's effect has to show against that.

**It makes false links a little more common.** We paired whales tagged on different dates, which never heard each other, ten pairs to a made-up study.

| Share of 4,000 studies that find a link at p ≤ .05 | Dives shuffled | Day turned round, order kept |
| --- | ---: | ---: |
| Length | 5.6% | 5.9% |
| Silence | 6.6% | 6.7% |
| **Depth** | **8.1%** | 6.5% |

The studies reuse 31 tags, so these rates are rough. Whales of one group may also drift together, which strangers cannot show. [#1369](https://github.com/DenisSergeevitch/whales2human/pull/1369) found that a shared drift in depth passes a companion test in 67% of its trials.
That is the larger danger, and this page shows that single whales do drift.

## What to do with it

- For depth, compare with the neighbouring dives or keep the order of the day. Do not shuffle.
- Test the companion's **next** dive too, as #1369 did. If a dive that has not happened yet predicts as well, it is drift.
- A p-value just under .05 from shuffled dives is weaker than it looks.

## What would settle it

Tags with position and prey echoes, to see whether the likeness follows a food layer or the whale. New warm-water tags, one per date, to repeat the unchanged score.
