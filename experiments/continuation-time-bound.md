# Why confidence alone could not rescue the timing rule

[Forecast](../theories/failed/continuation-time.md) · [After-score plan](continuation-time-check.md) · [Calculation](continuation_calibration.py)

The planned cue adjustment was 7% times the estimated probability p that B would repeat the catalogue type of its previous call. After the failure we let the adjustment grow in **any nondecreasing way** with p. Every row with the same p must get the same weight. We ask how well even an observer with the answers could do at blending B's pace forecast with the three waits recorded for A. This holds the roster, confidence calculation, component timings, the 1.5 s cap and the pace forecast fixed.

## A sign check

Write e = Y − P for the error before the update and x = U(a1) − P for the proposed change. Both have three coordinates in seconds. Write E for the mean within each date followed by the mean across dates. If the weight is w(p), the decrease in squared error is

    2 E[w(p) x·e / 3] − E[w(p)² x·x / 3].

For a cutoff q calculate the contribution E[1(p ≥ q) x·e / 3] **without** changing the denominator. The primary later panel had eight confidence values. Grouping by exact rational probability gives these sums in seconds squared.

| Threshold q | Contribution at q or higher |
| ---: | ---: |
| 1327/3036 | −.001753952 |
| 5/9 | −.001220703 |
| 19/28 | −.001051465 |
| 25/33 | −.001016590 |
| 19/24 | −.000791861 |
| 27/32 | −.000791137 |
| 71/82 | −.000838383 |
| 35459/38272 | −.000239821 |

Any nonnegative nondecreasing rule on these ordered values is a sum of the eight indicators multiplied by its successive increases, starting from zero. All eight contributions are negative. Therefore the linear term for **any nonzero such rule on these rows is negative**. Subtracting the quadratic cost only makes the loss worse. The best adjustment is zero.

Four dates in development and three later have designated alternatives. Cross 16 training choices with eight later choices. The largest threshold sum over all 128 later comparisons was −.000167318. Excluding training dates sharing a known wearer with a tested date left this maximum unchanged. This tests view dependence within the same data. The number of later dates is six or seven per comparison because 133a contributes no cases.

## How wide is the conclusion?

For a more general calculation, group x·e and x·x by p with the same weights. For each group with positive second sum the optimal unrestricted weight is the ratio of these sums. For ordered weights pool adjacent groups whose ratios are decreasing and recompute each pooled ratio as a ratio of sums. Stop once ordered and clip to [0,1]. This is weighted isotonic regression. For a second check take, at each group i, the maximum over left endpoints ≤ i of the minimum over right endpoints ≥ i of each block's ratio. Both calculations agree on the full panels. An [independent reconstruction](continuation-clearance.md) brackets the relevant sums with rational arithmetic and checks each mark separately. The fifth mark has the strongest bearing on this combined score.

- The earlier fits could save 2.79% to 8.19% in hindsight across the 16 earlier view choices. The later fits saved zero in all 128. Even dropping monotonicity but keeping one weight per distinct probability allowed at most .071% on those later panels under the original training split. That last limit rises to 1.31% with known-wearer exclusions.
- Dropping a single score date while keeping predictions fixed permits at most .091% under the monotone rule across 832 later omissions. Giving each case equal weight instead permits at most .072% across the 128 full later panels. Zero is specific to the prespecified date weights on the intact panels.
- All these calculations use **the recorded terminal marks**. With the forecasts fixed, the gain over a donor is affine in the actual wait vector Y. Allow missing final waits to range in order from the last observed wait (zero if none) to 1.5 s. The extreme points put an initial portion at the lower end and the rest at the upper end. Checking those splits gives the sensitivity in the report. Known marks beyond 1.5 s remain capped in the main calculation. Relaxing those too changes no primary bound.
- For the monotone ceiling, one can first maximize x·e over those same splits for each case since the coefficient is nonnegative. Then pool. On the primary later panel this allows a gain of .000305 s² against P, compared with zero on recorded marks. It is an absolute upper bound since the denominator for percentage gain can change. Marking errors can matter.

The result does not cover changing the component predictions, using other confidence scores, choosing separate weights by call or coordinate, alternative clock definitions or new encounters. It says nothing about whether the animals hear one another.

## Could missing endings rescue the original 1% test?

This further sensitivity follows the [missing-mark check](continuation-clearance.md). Changing both fourth and fifth waits can reverse the **sign** of the original forecast's gain. Would any such completion let that forecast reach the planned 1% squared-error improvement against P? The denominator also changes. Use the fixed update u = .07 p x and maximize the saving **minus** one percent of baseline loss. Before averaging, this margin is

    .99 ‖e‖² − ‖e − u‖² = 99 ‖u‖² − .01 ‖e − 100u‖².

Divide by three and average as before. Each missing suffix can be optimized separately. Choose the closest ordered waits to the corresponding coordinates of P + 100u between the preceding wait and H, leaving recorded marks fixed. The calculation uses the max-min formula with equal coordinate weights. It checks that the vector from this choice to the unconstrained optimum has nonpositive dot product (tolerance 10⁻¹²) with the direction to every endpoint split above. By convexity that also holds toward every admissible completion.

**Even this best margin was negative.** It was −.000057764 s² on the primary later dates and at most −.000029057 s² across all 128 later view choices (rounded). The result also held after excluding known shared wearers. Thus no completion of these missing terminal waits can rescue the fixed forecast's required 1% under the original weights with all predictions frozen. This bound allows simultaneous marks and says nothing about errors in observed clicks, recruitment or training.
