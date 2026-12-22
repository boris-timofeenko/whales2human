# Is one bit enough?

[Initial timing forecast](continuation-time-plan.md) · [First follow-up](continuation-time-check.md)

After seeing the timing loss, the confidence bound and Brier scores for the two follow-up targets, keep the same cases and splits. Six opening-class changes accounted for most of the later primary gain on catalogue repetition. Could a simple class match explain the forecasts? Does adding anything about the A call help? This check is exploratory and separate from the timing test.

For each of two binary outcomes, a repeat of B's previous catalogue label and agreement with B's previous mark-three wait class, retain the original type-only probability p0 and the ratio-bin probability p trained for that outcome. Compare to always predicting agreement and to predicting the following bit M.

- For the label, do the current and previous B opening gaps fall on the same side of .2 s?
- For the mark-three wait class, do the current opening gap and the **previous** B wait to mark three fall on the same side of .2 s?

Use ≤.2 s versus longer throughout, with timeout long and waits from each series' own issue. The bit uses no current mark past issue. It can be right by guessing a common class. The main rival C learns agreement frequencies given previous type T and M. Use the same rule (hits + 5 times parent forecast)/(cases + 5) within each cell, starting with p0. Then fit successively finer cells.

1. B adds the original four-level B opening ratio bin to (T,M), shrinking toward C.
2. A adds two bits to this last cell, whether a1's opening and its mark-three wait are each ≤.2 s. Shrink toward B.
3. For the wait outcome separately, test a fixed 7% pull from B toward the indicator that a1 and b0 have matching mark-three wait classes. Also maximize that pull's Brier gain in hindsight over a single weight from zero to one.

Compare Brier losses of p and B against C, A against B and the fixed pull against B. Show absolute scores for the designated views and fallback counts when cells are absent. Require a positive gain on each of the 16 earlier and 128 later view choices for a stable direction, then check every single score-date deletion with forecasts fixed, pooled case weights, and exclusions of known shared wearers. Treat ties within 1e−12 as zero. Report later examples where the opening failed. No alternative threshold search. This only tests two bits from A and a fixed class pull. Even a gain could reflect changing type mixtures or shared activity. None of these probabilities forecast a new call or establish an intended response.

## Additional controls after comparing these classes

The A extension gained on the label in all 128 later combinations, and on the wait category in 104. But adding a level can help even if every A has identical bits. The extra fit then counts B's own training cases twice and moves closer to their empirical average. Test this concern before crediting A. First compare B itself to an extra fit in exactly the same B cells, using B as parent. Then do the same for C, since B versus C has the same problem.

Replace the two actual bits from a1 at forecast time by those from each distinct same-T donor in the training library. Keep the original A fit. Compare the actual A loss to the expected donor loss and to the loss of the mean donor forecast. For unsupported types fall back to B as in the actual fit. Report counts of forecasts where any donor differs from actual. Repeat using an older local A instead of donors on the subset defined in the first plan. Require positive Brier savings across the same intact panels against both duplicate fits at the respective step and all three replacement controls at the A step, with at least five contributing dates per panel for the older local control. Keep the original checks even if these stricter comparisons fail.

## What survived?

The [script](continuation_class.py) prints individual missed bits, support, date gains, pooled scores, omissions and same-wearer exclusions. These are exploratory Brier losses, lower is better. A forecasts the binary outcome using two additional bits about the preceding other role.

| Target and panel | Always agree | Bit M | Type p0 | Ratio p | Coarse C | C + ratio B | B + other A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Label earlier | .11964 | .09159 | .10445 | .08500 | .08878 | .08539 | .08509 |
| Label later | .25298 | .18123 | .21034 | .16858 | .16048 | .15341 | .15231 |
| Wait earlier | .03075 | .00972 | .06684 | .06035 | .04443 | .04345 | .04325 |
| Wait later | .07694 | .01662 | .09897 | .05163 | .03498 | .02860 | .02751 |
| Label alternate later | .23889 | .17222 | .19520 | .15369 | .14885 | .14071 | .13975 |
| Wait alternate later | .06667 | .00000 | .08352 | .03042 | .01455 | .00804 | .00789 |

On the primary later dates, 11/110 had no training example for T. The A cell had no support for 12 on labels and 11 on waits. The simple bit for waits reduces to guessing that the next gap will be in the same class as the opening. It missed only S19A lines 2780, 2987 and 3859. Line 2780 looked like a switch from b0 but repeated. The other two looked like repeats but switched. Earlier only one target had a timeout, where the wait is measured from the deadline.

Six later changes in opening class account for .033887 of the .041764 label gain of p over p0, with .007878 on the other 104. Restricting to unchanged openings and reweighting dates still gives gains on all 128 later choices but on only 766 of 832 single-date deletions. The coarse C beat p in every later view on both outcomes. B beat C on both in every full comparison and every date deletion. Against fitting C twice with the same observations, B won 14/16 earlier and 128/128 later on labels but **none** on waits.

The A bits beat B on labels in all 128 later choices. Against fitting B twice they won 8/128 later and 0/16 earlier. They beat both donor versions on every later choice and lost to both on every earlier choice. On waits they beat B in 104/128 later comparisons, but lost to the double fit and both donors in every one. Switching to an older local A changed neither forecast on any later matched example (88 primary, 52 alternate). A fixed 7% pull toward A's wait class gained on 6/128 later choices. The best common pull in hindsight was zero on both designated later panels. We found no stable contribution specific to this A call.
