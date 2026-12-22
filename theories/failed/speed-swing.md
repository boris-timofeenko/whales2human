# Did a feeding buzz warn of a change in another whale's vertical speed?

**Retire the prediction.** On four Norwegian pairs, the second whale's
own history gave the lowest average error. Adding a feeding buzz from
the first whale to both histories raised error on three pairs. The
apparent difference in movement was larger **before** the buzz minute
than after it.

[T01](../current/dive-intention.md) · @storozhukkk with OpenAI Codex ·
[#1396](https://github.com/DenisSergeevitch/whales2human/pull/1396) ·
[plan 214b34ad0](https://github.com/storozhukkk/whales2human/blob/214b34ad042a124dc16230b7afc7d25c39353605/experiments/speed-swing-plan.md)
· [replay](../../experiments/README.md#t01-1396-feeding-buzzes-and-vertical-speed)

## Two minutes still ahead

A feeding buzz is a rapid series of clicks. If it marks a patch worth
searching, a second whale might switch between travelling quickly and
lingering around one depth. [Which minute was slower](buzz-travel-order.md)
and [whether B reversed direction](buzz-retrace.md) are separate questions.
Here 5 m down then 25 m down scores **20 m/min**. Down 20 m then up
20 m scores **zero**. This measures the change in the size of two
one-minute depth steps. Movement within each minute can disappear.

At a minute boundary on B's tag, use A's last eligible minute, which
ended 35–85 seconds earlier. A mark means at least one feeding buzz
started. Zero permits ongoing clicks. Assume the annotations would be
available at bin close. Exclude missing histories, never infer silence.

* **B** uses five minutes of B's depth, vertical pace, changes in
  pace, stroke activity and feeding history.
* **Both** adds A's motion through the cue minute, its earlier buzz
  history, the lag, depth gap and B's direction relative to A's depth.
* **Buzz** adds 2 × (mark − expected probability of a mark) m/min.
  Thus a mark raises the forecast most when unexpected. Both histories
  can capture shared dive phases or movement already in progress.

Fit all three on [Isojunno and the field teams' S148M](../../SOURCES.md#s148m-norwegian-minute-records)
from 2005 and 2017. Score [Wensveen et al.'s S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
from 2019. These encounters have been studied repeatedly. The plan
preceded this score. It freezes the [tag inventory](../../experiments/buzz-interval-plan.md#freeze-the-recordings)
and the [history and clock rules](../../experiments/speed-swing-plan.md).

## What happened

Mean squared error in (m/min)², lower is better. Give equal weight to
each direction within a pair, then to each pair. Counts pool directions.
Positive gain means the buzz helped relative to both histories.

| 2019 pair | Marked / scored | B | Both | Buzz | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 451 / 1,276 | 468.500 | 476.253 | 476.875 | −0.621 |
| Sep 1–2 · 244a/245a | 88 / 462 | 391.786 | 393.611 | 393.503 | +0.108 |
| Sep 12 · 255b/c | 211 / 725 | 439.160 | 439.682 | 439.738 | −0.056 |
| Sep 16 · 259a/b | 199 / 383 | 407.533 | 410.578 | 412.491 | −1.912 |
| **Overall** | **949 / 2,846** | **426.745** | **430.031** | **430.652** | **−0.620** |

We required a 1% saving over each baseline and improvement over both
histories on at least three pairs including 241. The buzz helped on
1,453 windows and hurt on 1,393. Bigger misses outweighed more frequent
wins. The windows overlap. There are only **four** pair comparisons.

For example, take the first two marked forecasts for 241b (R row
names). At B row **29153**, A row **27813** raised the forecast from
12.78 to 14.25 m/min when the observed change was only **12.50**.
One minute later, A row **27814** raised it from 18.24 to 18.89
when the change was **66.09**. The same adjustment hurt then helped
in windows sharing a minute. The [scorer](../../experiments/speed_swing.py)
writes all cases, including every miss, outside the checkout.

## Attempts to break the comparison

* The average difference in speed variation between marked and zero
  windows was **+0.318 m/min** after, against **+1.440 m/min** in two minutes
  ending strictly before A's cue minute. Pool directions within each
  pair for these raw contrasts and weight pairs equally. Shared activity
  or earlier movement remains a plausible explanation.
* Replace the mark by one from the first full A minute starting after
  or at the end of B's outcome, keeping the original expected probability.
  This impossible forecast scored **429.329**, better than **430.250**
  for the real one on the same 2,822 windows. Require both ends of the
  decoy minute inside the mask. Counting just its start in a separate
  check gave 428.221 vs 429.102 on 2,835 windows.
* Removing any pair left a loss, gains **−0.863 to −0.190**. Without
  the largest pair, 241, gain was −0.620. Flipping the signs of whole
  pair gains tied or beat the observed gain in 14/16 arrangements.
  Only four pairs limit precision.
* Rotating the adjustment within each B and clock hour tied or beat
  the gain **1,212/1,999** times (plus-one tail .6065). Of 2,846
  decisions, 2,640 had both marks and zeros in their block. Rotations
  compress missing windows and move expected probabilities even in
  constant-flag blocks. This checks timing under one disruption.
* Even B row numbers removed overlapping interiors within B (1,429
  forecasts, gain **−1.532**). Moving A's clock −20 s gave **+0.112**
  on 2,851 forecasts and +20 s gave **−0.718** on 2,844. The small
  improvement at −20 s still missed 1% and lost to B alone.

## Could a different weight have rescued it?

For an adjustment of k times the surprise r (mark minus expected
probability), the gain over prediction C from both histories is
`2k mean[r(Y−C)] − k² mean[r²]`, with the same weights as above.
Those means were **−0.024452** and **0.130657**. Even choosing k
afterwards, the best common nonnegative weight was **zero**.

Two additional checks used outcomes in hindsight. Giving each of the
eight directions its own best nonnegative weight could save at most
**0.1943**, or **0.0452%**. This bound applies only to these additive
adjustments on these windows.

On marked minutes alone the adjustment helped seven of eight wearers
on average. But the baseline underestimated variation for seven of
eight even on zero minutes. Giving each B its best constant correction
lowered error to 415.380. Allowing a separate correction for marked
and zero minutes within each B lowered it only another **0.31%** to
414.089. Neither calculation is a forecast on new observations.

## Coverage and limits

Exclusions applied in order, including the study masks. The fit used
199a → b → c → a and both directions on 182 and 186. Each overnight
recording and its other views remained in one group.

| Split | B boundaries | Missing history or mask on B | B shallower than 20 m | Missing A history or clock match | Later loss zero / marked | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit | 6,895 | 2,917 | 1,178 | 509 | 7 / 0 | 2,284 |
| Test | 8,774 | 1,796 | 2,033 | 2,072 | 21 / 6 | 2,846 |

The teams' wearer assignments and [deployment audit](two-tags.md)
separate animals independently of this timing test. We excluded double
tags 248 and 250. [Only 241](norway-pair-separation.md) has evidence
of sustained proximity. The summaries cannot verify attachment at
each instant, echoes, competing sources, transmission time or whether B
heard the sound. The baseline mask can include post-exposure periods.
This tests added forecast value after visible movement. It cannot
exclude an earlier reaction or a response on other time scales.

A second implementation read the same source tables, matched integer
tenths of seconds and refit the models by different numerical methods.
All 2,846 rows agreed within the [checker tolerances](../../experiments/speed_swing_check.py).
This verifies computation on reused data. The next test needs new
nearby pairs with synchronized audio on both animals, measured arrivals,
continuous movement before arrival and independent prey observations.
