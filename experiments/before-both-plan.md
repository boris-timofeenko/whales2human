# T02 · Predict the second entry before either voice starts

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

**Exploratory.** [#737](../theories/current/wearer-join.md) asks about
joining once another voice begins. [#1099](../theories/failed/last-round.md)
already tested a pull from the last round. [#413](../theories/failed/return-history.md)
allowed peaks near a role's own period. After [#1375](https://github.com/DenisSergeevitch/whales2human/pull/1375)
we ask whether a shared pace predicts **who comes second and when**
from the past alone, even when there might be no switch.

## Freeze the opportunities

- Use every whole second t of each excerpt on the supplied clock.
  Read only times and local labels of starts in [t−15,t). Require
  exactly two known labels, at least two starts each and no onset
  ties. Call the latest role X and the other Y. Forecast both orders.
  No current click, future interval, duration or real first start
  will enter the predictors. Check by truncation.
- A hit requires the very next start in [t+0.25,t+1.25) and the
  following start by the other of these two roles 0.05 to under
  1 s later. Classify by which role is second and which of four
  0.5 s bins it enters, beginning at t+0.25. All other outcomes
  score in a ninth class, including early starts, repeats and
  intervening roles. One opening has at most one qualifying tick.
- After issuing, require follow-up to t+2.25 by the last marked
  click (file duration for S04). Remove unresolved labels, ties or
  invalid records in the observation and scoring windows. No mark
  means no *marked* event. Local labels can be wrong. No assumption
  of hearing, attachment, direct arrivals or a reply.
- Primary S19A uses local Whale labels, even if the wearer field
  is missing. Rebuild the shortened sw061b00 sections using S01.
  A feasibility count before fitting found about 4,177 eligible
  S19A ticks and 424 switches before quality checks. No fit or
  comparison yet. Counts used the published duration at the edge.

## Compare explanations

Use a nine-outcome ridge multinomial logit with a reference class
of no qualifying pair. Train by summed log loss with squared
coefficient penalty 1, exempting intercepts. Also score training
class frequencies. Compare these nested alternatives.

1. Pooled activity and recent spacing regardless of labels.
2. Add **two clocks**. Use each role's age, counts, last and
   median periods (up to three recent between-start intervals),
   which role repeated, and peaks for possible first and second
   starts. Include their product, so two independent rhythms
   can already predict a close pair.
3. Add a **common period**. For each possible order project each
   role from its own last start by the mean of the two medians.
   Average the product of Gaussian peaks of width 0.5 s over
   candidate starts for each class. Fit one nonnegative coefficient.
   Compare to the same shrinkage toward a fixed typical training
   period instead of the partner. Ordinary smoothing, previous
   activity and independent cycles could explain a gain.

Primary score is the sum of squared errors across all classes,
averaged within dates then equally across dates. Also report
timing error in probabilities conditional on real switches, collapsing
order, and alarms above each model's training 90th percentile for
any switch. For alarms name the highest probability switch class.
Count false alarms, wrong order or bin, and exact hits separately.

## Groups and decision

All dates reused. Develop by leaving one date out on 2014-04-16,
04-24, 04-29 and 2015-03-02, 03-19, 03-26, 03-31. Freeze the fit
on those seven for 2015-04-01, 04-07, 04-10 and 2016-04-12,
04-24, 05-12, 05-13. Keep all views of a day together. Replay that
same fit on the overlapping S01 and S81A later dates and separately
on S04 (2018-05-20 and 05-23), where focal and nonfocal are only
two bins. Check all 30 worksheets and files, omit three repeated
views per launch. Also remove 140b 27 and 143a 8. Audit anonymous
sources separately. No inferred identity from rhythm.

Require at least 60 scored switches on five later S19A dates.
For advance timing evidence, two clocks must beat activity on
overall and conditional timing scores. For a common pace require
the added term to lower overall error at least 1% vs two clocks,
beat fixed shrinkage, improve conditional timing, win at least five
dates, stay positive on every date deletion and on moving the grid
0.5 s. Require fewer than 50 of 999 cyclic rotations of its fitted
contribution within excerpt and ordered past labels to do as well
(seed 1375). Ties count against. Check one tag per day and a stricter
label and shared-click screen. Insufficient support is inconclusive,
otherwise retire failed rules here. Recount opportunities, check
fits independently and show counterexamples. Next seek synchronized
localized pairs on new dates.
