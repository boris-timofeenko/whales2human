# Which clicks make the difference?

[Forecast](../theories/failed/continuation-time.md) · [Threshold argument](continuation-time-bound.md) · [Sequence of checks](continuation-clearance-plan.md) · [Independent program](continuation_clearance.py)

The third and fourth marks can favor a small pull toward A. The fifth mark erases that advantage in the joint score. How certain must we be about these waits?

I rebuilt the earlier training labels and later forecasts from the two pinned tables using a separate implementation after seeing the joint result. Use the same external input directory as in the [report](../theories/failed/continuation-time.md), with Python 3.11+ and the standard library.

```sh
python3 -I -B experiments/continuation_clearance.py "$DATA"
```

All calculations below hold the original forecasts, training, weights and membership fixed. A later target may enter the history of another forecast. These exercises change its value as a target only. They do not model reannotation of the source archive.

## What if waits are slightly wrong?

Let x = A's continuation minus the starter's own pace forecast P, and e = observed waits minus P. For each distinct repeat probability threshold, average x·e over coordinates, cases within date and then dates, replacing below-threshold cases with zero. As in the [derivation](continuation-time-bound.md), a positive sum for any threshold permits a sufficiently small positive step above it. Nonpositive sums for all thresholds rule out improvements by any nonnegative nondecreasing function of this probability.

Every nonempty threshold group gave a negative sum. The highest was −.000239821 s² on the primary later dates and at most −.000167318 s² across the 128 training and scoring choices. These choices reuse dates. We represented the probabilities exactly and bracketed the square root in P between consecutive multiples of 10⁻¹⁵ using integer square root. Products, sums and all ratios use integer or rational bounds until display.

For an error bounded by ε on **each** future wait, the increase in a threshold sum is at most ε times the corresponding average absolute x. Take the smallest ratio of the negative sum's magnitude to this average. The primary roster requires more than **24.20 ms** for any improvement and the most permissive roster more than **8.108 ms**. Even this allows errors chosen independently in every coordinate, potentially breaking click order. These bounds concern future waits, with no uncertainty allowed in forecast inputs.

Keep capped targets fixed at 1.5 s, require order and optimize within the intervals [0, 1.5] intersected with ±ε around the original waits. Each run of equal waits at a vertex must touch an interval endpoint. Otherwise the entire run could move in either direction. Enumerate these vertices per case and add the largest directional scores at each threshold. At .1, 1, 5, 10 and 50 ms respectively, **0, 0, 0, 32 and 128 of 128** rosters permit any improvement. The primary roster first permits one at 50 ms on this grid. The counts hold when excluding training dates with a known wearer in common.

## Separate weights for each mark

After seeing the signs, allow each horizon its own function of the planned probability. Within each horizon sum x·e and x² by probability, using the original weights. A group with totals A and B saves 2Aw−Bw². For ordered weights pool adjacent violations of the optimum and clip to [0,1]. For unrestricted weights fit each probability separately in that interval. Bounding A upward and B downward gives an upper bound because w is nonnegative. Reverse both choices and divide by the upper baseline risk for a lower bound. Add saved squared losses across horizons before dividing by their combined risk.

| Wait to mark | Rosters allowing positive ordered gain | Primary maximum | Largest over 128 |
|---|---:|---:|---:|
| 3 | 128 | .00046% | 1.64508% |
| 4 | 112 | .00124% | .38100% |
| 5 | 0 | 0 | 0 |
| Combined, three ordered functions | 128 | .00015% | .05613% |

The ordered gains are tiny in aggregate. Excluding training dates sharing known wearers raises the combined ceiling slightly to .05618%. Without ordering, fitting weights by mark and probability in hindsight can save up to .10604% on ordinary splits and **1.35102%** with wearer exclusions. Such fitted weights lack an out-of-sample test.

## What if a final mark was missed?

Of 110 primary later targets, 0, 2 and 9 lack a third, fourth and fifth mark respectively under the consecutive-positive-gap rule. The alternative 67 have 0, 2 and 8 missing. None of the observed targets in either roster reaches the cap with a known later mark. If we zero the contributions from missing fifth outcomes, all 128 ordinary rosters allow a positive direction at mark five alone. The result holds when also zeroing terms where either predictor is capped. That selection uses the answer.

Instead, keep every case. Give a missing fifth any time from the fourth to the cap, leaving an absent fourth at the cap. For each threshold, each case's maximum contribution to the linear term comes from an endpoint. Sort the possible increases and add the largest k to see whether changing k cases suffices. The same calculation works for missing suffixes with tied times allowed, checking every split between the last observed wait and the cap. Optimizing each row separately is exact for this sensitivity because scores add and nothing else changes.

**One hypothetical fifth mark suffices** for a positive direction in the joint score. On the primary roster, S19A line 3901 at threshold 35459/38272 requires moving that wait down by just over .7772424358 s from the cap, placing the mark within about 240.54 ms after the fourth. This is the least required change in a single missing fifth. The same line supplies a minimum in all 128 combinations, with the amount ranging from .4648 to .8863 s. There is no evidence here of an overlooked click.

**The original .07 p forecast still loses.** Even jointly optimizing all missing fifth marks alone cannot beat P on any of the 128 rosters. For this additional check, use 2w times each linear increment at its actual w = .07 p. The quadratic cost stays fixed. Allow missing fourth marks to move too and the primary forecast can improve only with at least four changed calls. Across the 128 rosters, 16 require three, 48 require four and 64 still cannot improve. This concerns any improvement in squared loss against P, short of the full planned standard. A failure on the supplied waits and sensitivity to unknown endings can both be true.
