# Which prior calls can we separate?

[Timing study](../theories/failed/continuation-time.md) · [Plan for these extra checks](continuation-history-plan.md) · [Timing and terminal sensitivities](continuation-clearance.md) · [Independent replay](continuation_clearance.py)

The joint result on all later cases permits no positive step toward A as confidence increases. **That exact zero depends on retaining cases with nearly simultaneous marks in the two previous calls.** The planned forecast still loses when we exclude them.

## Two points of ambiguity on 134a

The earlier two calls used to forecast S19A line 3901 have a mark on 3899 only 36 microseconds from the start on 3900. This difference is smaller than the .1 ms grid for the recorded starts. It could reflect two genuine marks, rounding or ambiguous assignment.

The next annotated start after 3901 is 149.928 ms after its fourth mark, as [#1325](../theories/failed/before-final.md) reports. That start happens to fall inside the [240.54 ms interval](continuation-clearance.md) in which adding a fifth mark could permit a positive step in hindsight. The tables attribute it to another role. We have no basis for treating it as part of 3901. A real change to the ending and catalogue type could change eligibility on later starts. All missing-mark calculations hold the history and roster fixed.

## Screen the history before fitting

Exclude a case from both training and scoring if the two preceding calls b0 and a1 have any pair of marks within the stated distance, including equality. Use the same supplied gap-count convention as the history rule. Keep the existing choice of b0 and a1, without falling back to an older call. Refit the repeat probabilities and recalculate the date weights. Also omit just the influential start as a separate outcome-informed check.

| Exclusion | Primary later starts | Planned squared saving | Best ordered saving with hindsight |
|---|---:|---:|---:|
| None | 110 | −.43% | 0 |
| Only 3901 | 109 | −.5811% | .04204% |
| .10, .50, 1 or 2 ms | 98 | −.6093% | .00759% |
| 5 ms | 97 | −.6166% | .00486% |

All 128 combinations retain six or seven dates, and the planned update loses throughout. A positive ordered gain becomes possible on **all** combinations at every screen but never exceeds .263%. The answer to whether *any* gain is possible differs from the answer to whether the update reaches the 1% criterion. These post hoc exclusions do not diagnose duplicate calls or correct the archive.

## What if we choose both endings and weights?

The [fixed-weight check](continuation-time-bound.md) already allows missing fourth and fifth waits to change. Now allow a common nonnegative nondecreasing function of the planned repeat probability to determine the weight. This is a feasibility question with the answers available. It cannot supply an evaluated forecast.

**Missing fifths only.** Keep fourth waits fixed. The best ordered rule still cannot save 1% on any of the 128 full later rosters, even changing all missing fifths together. Here is a sufficient inequality, developed after seeing which records mattered.

For each coordinate let e be the observed wait minus P and x the difference between A's wait and P. Relative to the target of 1% of the *changed* baseline error, the margin is

    2 w x e − w² x² − .01 e².

For a missing fifth with room to move, maximize x e over its interval and omit its risk penalty. For line 2980 alone, when present and variable, use 2 w x e − .01 e² ≤ 100 w² x² by completing the square. For fixed coordinates retain all terms. Aggregate with the same case and date weights at each probability. The resulting coefficients of −w² remain nonnegative. Maximize the upper quadratic by pooling decreasing adjacent ratios, as in the main calculation. Compare its maximum with .01 times the risk from fixed coordinates alone. The maximum divided by this fixed risk is at most .009839 over all views, below .01. This ratio is part of an inequality testing the 1% target. It is not the optimum fractional improvement on altered waits.

**Free fourths too.** On the primary later roster a gain of 1% now requires at least four records and five altered marks. For each subset of up to three of the nine affected records, maximize its cross terms over ordered suffixes and drop their variable squared residuals from the baseline. This upper-bounds fractional gain. The largest bounds for one, two and three records are .03994%, .08616% and .51806% respectively. With four changes of a single mark per record the bound is .25673%. Where the fourth and fifth are missing, the fourth is the only one that can move alone while keeping order.

Two explicit constructions show the limit. They use arbitrary hypothetical continuations and rules chosen with hindsight.

- Add each missing mark to 3478, 3901, 3114 and 3217 at a gap of 20 ms from the preceding mark. Five altered marks. Use w = 1/3 for p ≥ 27/32 and zero below. Primary squared saving is 1.0395%.
- Include 3101 too and use 100 ms gaps. Seven altered marks. Use w = .35 for p ≥ 25/33 and zero below. Primary saving is 1.3319%.

These are mathematical examples. The intervals and changes have no independent support. Verify missing endings on new localized recordings before making a claim about a listener's use of the other call.

The [same independent program](continuation_clearance.py) prints the prior exclusions in microseconds, the fifth-only inequality, the upper bounds by subset and both constructions. It uses integer or fractional bounds throughout and needs only the two input tables in the [replay](README.md#three-waits-after-a-marked-opening).
