# Can one coda's duration help predict the next one?

T02 · Failed forecast and selection audit · @ZabelinK with OpenAI Codex

B makes a coda. A makes one of the same type. At B's next marked start, does knowing how long A took help forecast how long B will take?

Adding the other role's duration to a forecast based on the starter's history **cut mean squared error by 33% on the development dates and increased it by 5% on later dates**. One start on 106a, line 3232, supplied **97.4% of the development saving**. Removing that start from training and scoring reduces the saving from 33.0% to 9.1%. Both panels reuse dates already studied.

This started from a narrower problem. [#473](rubato-pull.md) used an overlapping call as a control. The outcome duration decides how much time that call has to start. Substituting the previous duration changes five cases and reverses the fitted comparison. That reversal fails its stability checks. Neither forecast rescues the original prediction.

[Initial plan](../../experiments/tempo-window-plan.md) · [replay](#replay) · [sensitivity calculations](../../experiments/tempo-window-checks.md)

## Two different questions

[Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8) describe local variation in duration and close matching during overlap. Similar lengths could reflect a shared pace, a shared type, regression toward a typical length, or one role changing pace after another. A descriptive match alone cannot separate them.

Follow [@fatalbazuka's #473](https://github.com/DenisSergeevitch/whales2human/pull/473). Work within one tag and recording section. B made b0 and now starts b1. A made a1 which started at or after b0's start and finished at least half a second before b1. The supplied types of b0 and a1 match. A and B label different local roles. They need not be verified individuals or each other's addressees.

* **Overlap comparison.** Retain a repeat of B's type and find a2, the next same-type A coda starting at or after b1 starts. Fit the change in B's duration on its own history and the differences of a1 and a2 from b0. Subtract the coefficient of a2 from that of a1. A positive contrast favors a1 in this descriptive fit. Both the repeat and a2 use future information.
* **At onset.** Keep all qualified b1 starts regardless of their eventual type, length, count or a2. Require all earlier B calls to have ended by half a second before b1. Compare repeating b0, a fit using B's history and that fit with the difference of a1 from b0 added. The target is the span from first to last marked click of b1. This assumes onset, role, grouping and the earlier annotations are available. The archive alone cannot establish that they were available to a real listener.

## A window that depends on the answer

Use d0 and d1 for durations of b0 and b1. Keep a2 if its start is strictly within the window from b1's start. Refit everything on each roster.

| Window | Development cases | Contrast | Later cases | Contrast |
|---|---:|---:|---:|---:|
| d1, original overlap | 164 | −.03858 | 28 | −1.47356 |
| d0, previous length | 167 | +.06990 | 28 | −1.47356 |
| Both windows | 163 | +.02961 | 28 | −1.47356 |

Only five of the seven development dates contribute here. The .10848 shift meets the planned .10 threshold with a sign change. Leave out 061b and both signs are positive. Leave out 085a and both are negative. The change also fails within each of the two role strata and on later dates. Four extra a2 calls begin after b1 has already ended, which makes the alternative window unsuitable as an overlap control. With one complete a2 gap required before b1 ends, both definitions give **the same 132 development cases**. Counting a single mark as overlap can change which cases enter the fit.

In held-out development scoring, adding a1 to history increased squared error by 3.65% under d1 and .51% under d0. On the later dates the resulting forecasts lost to repeating b0 by 60.34% and 16.50% respectively. The 28 later comparisons use identical calls but different training fits. A sign change in a coefficient does not imply useful prediction.

## What changes at onset?

Fit on the development dates, leaving out the scored date during development. Average errors within each date and then equally across dates. Both panels have seven dates. Each row gives the score on exactly the same starts for all three forecasts. Lower is better.

| Panel | Starts | Repeat b0 | Own history | History plus a1 |
|---|---:|---:|---:|---:|
| Development, squared error in s² | 490 | .193371 | .174297 | .116730 |
| Later, squared error in s² | 110 | .031702 | .030477 | .032007 |
| Development, absolute error in ms | 490 | 148.51 | 155.77 | 137.30 |
| Later, absolute error in ms | 110 | 87.84 | 88.22 | 91.53 |

We required at least 1% less squared error than both alternatives on both panels, improvement against history after each test date omission, no loss in absolute error and at least five dates. The later panel fails. Leaving out one date at a time with forecasts fixed, the change in later squared error against history ranges from a 10.08% loss to a .56% saving.

**One extreme start dominates the saving.** After scoring, we split the .057567 s² development saving by whether b0 and a1 have the same supplied click count. Five unequal cases contributed .056942 s² (98.9%). On 106a, two older calls labelled 10i had 23 and 10 reported clicks. B then made a five-click 5R1 at line 3232. Both models overpredicted its .3271 s duration, by 1.834 s for history and 1.478 s with a1. This was one of three starts on one of seven dates, giving it weight 1/21. Its reduction in squared error alone contributed .056083 s² (97.4%). The other four unequal cases together supplied 1.5%. There were no unequal cases among the primary later inputs. This one start cannot tell us whether count differences generally look like pace matching.

Refit on equal counts and the result barely beats repetition in development (.010744 vs .010746 s²), with worse absolute error. Once both past counts enter the regression, adding the duration difference increases both errors on both panels. A count field can disagree with the marked gaps. We retain questionable rows in the primary analysis and check exclusions separately.

## Why even a good match can lose a forecast

We explored a simpler rule after seeing the results. Move a fixed fraction of the way from b0's duration to a1's. If we first require that b1 also repeats the type, **7%** looks promising. Against repeating b0 the savings are 6.79% and 5.06% in squared error and 2.36% and 6.66% in absolute error on 425 and 89 cases. We chose the fraction after inspecting the scores. The subset requires knowing how b1 turned out.

Two challenges change the interpretation.

1. **Keep all starts.** Even picking the best fraction between zero and one after observing all 110 later outcomes, the most it can save in squared error over repetition is **.6443%**. The best fraction is .2044. This is a finite-sample bound on this family and roster. It can exceed 1% when changing one tag or omitting one influential case.
2. **Replace a1.** Compare with a same-type coda from a training opportunity on a different date, averaging loss over distinct source calls. Among the 84 later confirmed repeats with such a comparison available, the 7% update toward a1 loses on both scores. Requiring two training dates for that type leaves 83 and reverses both comparisons. The one excluded case was alone on its scoring date. Its actual a1 was within 5 ms of b1 and every replacement missed by over half a second. Yet 7% of the movement toward the much more distant replacements was closer to the needed change. This comparison tests a forecast at a particular weight. It cannot establish that the whales failed to match.

The [full checks](../../experiments/tempo-window-checks.md) cover every constant fraction, candidate windows, repeated calls, changes of tag and missing comparison dates. The strongest unresolved lead concerns **when** a repeat can be anticipated. Test this at a fixed early click, retaining short codas and switches. Compare with B's own opening, known counts and alternative recordings on the same starts. New encounters with independent timing and localization would matter more than another adjustment to this weight.

## Replay

From the repository root with Python 3.11+ and NumPy (tested with Python 3.13.5 and NumPy 2.5.5). Set `D` to an external directory containing [Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment) as `S19A/retagged.csv` and [Sharma et al.'s S01](../../SOURCES.md#s01-dominica-dialogues) as `S01/sperm-whale-dialogues.csv`. The latter checks section names only. Both draw on Dominica Sperm Whale Project recordings. Separate table redistribution terms are unclear. No recordings or tables included.

```sh
python -I -B experiments/tempo_window.py "$D"
python -I -B experiments/tempo_window_check.py "$D"
```

The [main calculation](../../experiments/tempo_window.py) checks both input hashes and reproduces #473's 84 closer a1 calls in 164 comparisons. The [second calculation](../../experiments/tempo_window_check.py) rebuilds the onset cases from S19A in chronological order with rational arithmetic and checks the ceiling and support changes. These are exploratory checks on repeatedly analyzed dates. No new population, causal effect, decoded message or discovery claimed.
