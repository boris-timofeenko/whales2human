# T02 · Should the next clicks follow the other role's timing?

[Shared rhythm](../current/shared-rhythm.md) · [Earlier duration test](rubato-pull.md) · [Plan](../../experiments/continuation-time-plan.md) · [Replay](../../experiments/README.md#three-waits-after-a-marked-opening) · @ZabelinK with OpenAI Codex

**Retire this forecast.** The first gap improved our guess that a marked sequence would repeat its previous catalogue type. We used that confidence to move our timing prediction a little toward another role's recent call. On 110 later starts the move increased squared error by 0.43%. Even choosing how much to move **after seeing the answers** could save nothing if the weight could only increase or stay level as confidence rose. That exact zero depends on the selected histories. After screening close marks in the two previous calls, a small improvement became possible in hindsight. The planned update still lost across all views.

## Test

This is exploratory. We reused Dominica Sperm Whale Project recordings from [#473](rubato-pull.md) and [#34](rubato-following.md). In a separate look at #473 we had seen favorable duration comparisons when B repeated its type. Could we anticipate that repeat and use A's rhythm **before** knowing B's ending?

We use Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment) marks, restoring recording sections from Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues (Project CETI and DSWP). B is a local role starting again within 15 s. Its last call and a call of the same type by a different role A must have finished at least half a second ago. Use the latest such A starting no earlier than the previous B. No later A is required. From 2,423 earlier and 723 later starts, 326 and 115 failed the previous-start rule, 1,606 and 497 lacked an eligible A and one per panel looked duplicated. These are annotated series. Clipping older series at the new start changed no selections. Replacing the hidden current type, count and suffix changed no forecast.

At click two or 600 ms, whichever comes first, predict the waits to marks three, four and five. There was one earlier timeout and none later. A wait beyond 1.5 s or an absent mark scores 1.5 s. This mixes pace and continuation. Repeat B's previous three waits, multiplying uncapped waits by the square root of the current to previous first-gap ratio, to obtain P. Keep the unscaled waits on a timeout. Use earlier dates excluding the score date to estimate repeat probability p from the previous type and that gap ratio. Move P by 7% times p toward A's three waits. Average loss equally over waits, within date and then across dates.

## Errors

| Dates | Starts | Repeat B, MSE | P, MSE | With A, MSE | With training donor, MSE | P, MAE | With A, MAE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier 7 | 490 | .008217 | .006710 | .006597 | .006576 | .03240 | .03226 |
| Later 7 | 110 | .049209 | .041638 | .041817 | .041595 | .06706 | .06723 |
| Alternate earlier 7 | 465 | .006111 | .005067 | .004973 | .004986 | .03053 | .02996 |
| Alternate later 6 | 67 | .056009 | .046215 | .046454 | .046243 | .06997 | .07018 |

Mean squared error (MSE) is in s² and mean absolute error (MAE) in s. Against P we required 1% savings in both. Earlier savings were 1.68% and 0.44%. Later both losses rose at each mark in both views. The confidence rule also lost on earlier MSE to a flat 7% pull and to weighting by previous type alone. Scaling A's own waits by the same pace rule gave small later savings against P (0.14% and 0.46%).

| Primary date | Starts | MSE saved vs P, millionths of s² | Primary date | Starts | MSE saved vs P, millionths of s² |
| --- | ---: | ---: | --- | ---: | ---: |
| 106a | 3 | +4 | 091b | 25 | +206 |
| 114b | 14 | +170 | 097a | 7 | +11 |
| 119b | 2 | −151 | 100b | 38 | −28 |
| 061b | 265 | +187 | 115b | 5 | +8 |
| 078a | 40 | +96 | 133b | 20 | −197 |
| 085a | 113 | +132 | 134a | 3 | −628 |
| 090b | 53 | +353 | 103a | 12 | −627 |

Dropping one later date with forecasts fixed leaves −244 to −105 in those units. Dropping one later start leaves −236 to −134. On S19A line 3114 we forecast about .32, .65 and .99 s but only the third mark was present. Line 672 lacked the fifth mark despite a forecast near .75 s. These cases hurt the adjustment most against P.

Each donor score averages losses over distinct eligible A lines of the same type from training. Without one, use P. Requiring two donor dates left 471 earlier and 96 later, still a squared loss against donors on both. Using the mean donor forecast also beat the actual cue on MSE on both full primary panels. Using an older local A beat it on **both** losses on 423 and 88 comparable starts. Matching donors by opening pace beat the real A on MAE in both panels. Testing B role 1 alone gave 1.46% MSE savings against P on 26 later starts, but only four dates and a 5.92% loss in the alternate view.

## Why the confidence score misled us

These are [follow-ups after the miss](../../experiments/continuation-time-check.md). B repeated its catalogue label on 425/490 earlier and 89/110 later starts. The opening lowered Brier loss from .10445 to .08500 and .21034 to .16858. Just six later changes across a .2 s gap boundary supplied 81% of that gain. On the separate question of whether the next gap would be short, simply copying the current opening's class missed three of 110. [Refitting the same predictors](../../experiments/continuation-class-plan.md#what-survived) largely reproduced what appeared to be an extra benefit from A's gap classes.

We enumerated 16 earlier and eight later choices of tag, one per date. These reuse nearly all observations. In every later combination, [all thresholds on p](../../experiments/continuation-time-bound.md) gave a negative contribution toward a common adjustment of the three waits. [Independent arithmetic](../../experiments/continuation-clearance.md) found favorable directions at mark three alone on all 128 and none at five. Even separate nondecreasing weights by mark could save less than 0.057% combined on the original split.

Nine of 110 later fifth marks and two fourth marks were absent. Ignoring the missing fifth terms permits a favorable direction at five in **all 128** comparisons. Letting missing waits vary in order can move the primary later MSE gain over single donors from −.000345 to +.000133 s² (earlier −.000021 to +.000020). The conclusion concerns the recorded waits and this scoring convention.

One hypothetical fifth mark on line 3901 within about 241 ms of the fourth could permit a positive combined gain **with hindsight**. No change to missing fifths alone could rescue the original 7% times p forecast against P. Allowing missing fourths to change too would require altering at least four primary cases for any gain. These checks freeze the histories even when an altered target later becomes a predictor. They provide no evidence that a click was overlooked.

Even granting the most favorable endings to all incomplete calls, the original forecast falls short of its 1% squared-error target in all 128 later comparisons ([calculation](../../experiments/continuation-time-bound.md#could-missing-endings-rescue-the-original-1-test)). A different rule chosen in hindsight can reach that target on the primary cases only if at least five marks on four records change. This still assumes fixed histories. Removing pairs of prior calls with marks within .1 to 5 ms leaves the best ordered gain below .263%. [History and missing-mark checks](../../experiments/continuation-history.md).

The roles and historical types are supplied retrospectively. Echoes, shared activity, tag attachment, caller identity, propagation and what B heard remain unresolved. No recipient assignment, imitation or meaning follows. On fresh synchronized recordings, verify endings directly and score the third wait separately from whether the fifth click occurs.
