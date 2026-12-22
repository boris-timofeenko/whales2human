# Which recodings can change the verdict?

[Forecast](../theories/failed/scheduled-copy.md) · [Plan](scheduled-copy-plan.md) · [Replay](README.md#scheduled-copy)

These are **post hoc** checks of sensitivity, chosen after the small positive gains and the reversal between the two baselines were known. The original prediction failed. Its numerical result depends on how the gaps are coded. Its failure on one later timing comparison is more stable.

## Changing the strength of the history forecast

[Question and formula](scheduled-copy-shrinkage.md) · [Calculation](scheduled_copy_check.py)

Hold the original cue fixed. At all five positions multiply the fitted forecast by the same weight w between zero and one. For each panel write a(w) = p + qw and baseline loss L(w) = c + dw + ew² as in the note. Both a endpoints are positive. Baseline loss stays positive. For the best nonnegative cue step, differentiate a(w)² / L(w). The derivative has the sign of 2qc − pd + (qd − 2pe)w. Neither panel has an interior stationary point. The endpoint ceilings in percent are

| Panel | Persistence | Full history |
| --- | ---: | ---: |
| Earlier | 0.180 | 0.859 |
| Later | 4.446 | 0.328 |

Even separate optimization of w and the step on the earlier dates falls short of 1% there. On the later dates the slope a at B minus its counterpart at P₀ is 0.000489706 − 0.031972680w. A tie already fails. Checking the other three positions and the difference of the two timing contrasts leaves the same requirement for B to win all the timing comparisons, 0 ≤ w < 0.0153164 (rounded). The earlier timing comparisons hold throughout. These are aggregate comparisons in squared units, separate from the omission and minimum savings criteria.

## Changing the two gap labels

Now keep the full history fit as the reference. Allow each raw first gap to differ by up to 2 ms before the 400 ms cap. This is a stress test of marking precision. The range is illustrative, equivalent in width to opposite 1 ms errors at two clicks. **Only the two gap features change.** Keep all times, mark screens, onset histories, outcomes, fit groups and schedules fixed. A physical retiming could also change those. No bound here covers that larger problem.

The 608 input rows are distinct and every raw first gap exceeds 2 ms. For each pair, the smallest sign X results from decreasing A's gap and increasing B's. Reversing those changes gives the largest sign. Apply the cap after the changes. No pair can take both signs, so the two endpoints include every possible choice. Twenty-five earlier and nine later pairs admit two choices.

For each choice use the same sign at every position. With the reference predictions fixed, compute the minimum and maximum of 2λXr − λ²X² for each row, then the original date average of each endpoint. For differences, take each difference before the extrema. These are separate attainable ranges. They need not have the same maximizing choices. Here λ = ln(1.10).

| Panel | Relative saving at B | Gain B − P | Gain B − P − R + S |
| --- | ---: | ---: | ---: |
| Earlier | −2.629% to +1.471% | −.000482 to +.021858 | −.006549 to +.024437 |
| Later | −.869% to +1.888% | −.005252 to +.002151 | −.011109 to −.000581 |

As an attainable example **with refitting**, select each sign for the greatest reference gain at B. Leave unchanged signs alone. Move each changed pair to the corresponding endpoints and recalculate A's capped feature, standardization and all fitted forecasts. Ten earlier and six later sign changes give relative B savings of 1.4675% and 1.8891%. The later timing contrast is still −.001768. This choice used the answers. It shows fragility of the 1% comparison.

## Why even a refit cannot pass the later timing contrast in this model

[Calculation](scheduled_copy.py) in `refit_check`. For one row define q = r(B) − r(P) − r(R) + r(S), where r is the residual against fitted history. The timing contrast averages 2λXq. Both the quadratic cue cost and any direct effect of the common A gap in all four fitted forecasts cancel. But changing the A gaps used for fitting can change other slopes too.

Work in one training fold. Center all columns and the real outcome with training weights, then multiply rows by square roots of those weights. Write Y for the resulting outcome, Z for the design excluding A's gap (standardize each column before weighting), and A for the weighted centered gap column **without** dividing by its standard deviation. Using an unscaled slope γ for this column makes its penalty .05 ‖A‖²γ². All training scales remain above the fallback threshold. The smallest gap scale before perturbation is .14628 s or greater. Centering is a projection in these coordinates, so a change of at most ε = .002 s in each gap changes A by a vector u of norm at most ε.

Define

- K = (ZᵀZ + .05I)⁻¹ Zᵀ, M = I − ZK, Q = M + .05I
- g = MY, D = AᵀQA, γ = Aᵀg / D.

Eliminating the other slopes in the ridge normal equations gives this γ and the remaining slopes K(Y − Aγ). M has eigenvalues in [0,1], so Q is positive definite with norm at most 1.05. Replacing A by A + u gives a new denominator at least D − 2ε‖QA‖, positive in all six fits (minimum .01184 or greater). The numerator changes by at most ε‖g‖ and the denominator by at most 2ε‖QA‖ + 1.05ε². Thus the absolute change of γ is at most

    G = (ε‖g‖ + |γ|(2ε‖QA‖ + 1.05ε²)) / (D − 2ε‖QA‖).

For test row i let Hᵢ be its B − P − R + S difference in standardized features excluding A's gap and let Lᵢ = HᵢK. The changing part of qᵢ is LᵢAγ. Thus its change is bounded by

    mᵢ = ε‖Lᵢ‖ (|γ| + G) + |LᵢA| G.

For each row maximize Xqᵢ + |X|mᵢ over its allowed signs and average first within date then across dates. This allows different training perturbations to favor different rows, making it conservative. Multiplying by 2 ln(1.10) gives an upper bound of **−.00022056** rounded, still below zero. For any positive step multiply by that step divided by ln(1.10). A separate standard-library implementation recovered the bound to nine decimal places. This is a deterministic check on these data and rules. It gives no interval for effects on other encounters, other timing models or other cues.
