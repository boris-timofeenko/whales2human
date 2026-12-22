# T-1383 · What does a warning from the other role add?

[Report](../../theories/failed/shape-risk.md) · [Replay](README.md) ·
[First plan](plan.md) · [Additional comparisons](recency-plan.md)

## Contribution and overlap

This is a comparison of predictors on reused recordings. Its new
element is to project the previous **same-role** interval ratio onto
the current opening, turn the projection into a warning about an
existing timing forecast, then measure how many probabilities the
other role can still change. We also bound the weights that work
on every scored day and check whether the most recent history has
an advantage built into the definition of a miss.

[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) distinguished
relative timing from tempo, including a representation that divides
intervals by total duration. Here B's duration is unknown at issue time.
We need only its first interval and two earlier intervals in P.
We claim no priority for normalizing timing or using past behaviour.

| Prior contribution | Reused here | Distinct test in #1383 |
|---|---|---|
| [#88](../../theories/failed/third-click.md) by @GusevV1987 and [#156](../../theories/failed/timing-risk.md) by @TeaOwl | The cases, median of 15 neighbours, strict 30 ms event, fraction p and five units of smoothing | Add one projected miss indicator to five parts of a forecast. The neighbours still define the same event. |
| [#932](../../theories/failed/risk-bound.md) by @weals-theater | Fixed-pair reweighting bound, dates and later numerical checks | The new indicator changes the possible probability estimates. The old bound continues to apply to the old family. |
| [#1301](../../theories/failed/risk-availability.md) by @astandrik | Step, all 509 earlier cases and all 133 main and 74 alternate cases | The P control clears .005 on every main day, including 12 May. Compare A against P and against peer substitutions. |
| [#1305](../../theories/failed/mismatch-risk.md) by @mansurkadimov | The 1.25 opening mismatch and the [earlier history test](../../theories/failed/history-warning.md) | Use mismatch to withhold a reduction in risk. Their 1.20 change in B's pace and our error against a median are different events. |

[#152](../../theories/failed/dialogue-history.md) compared earlier
openings for counts after the first click. [#355](../../theories/current/dialogue-return.md)
and [#984](../../theories/failed/older-call.md) compared older and more
recent calls. [#393](../../theories/failed/bridge.md) and
[#399](../../theories/failed/return-shape.md) used previous shape to
predict a **third gap** conditional on a fourth mark. We predict risk
for the **second gap**, after B2. [#718](../../theories/failed/double-order.md)
and [#898](../../theories/failed/pair-ratio.md) already tested timing
ratios. [#247](https://github.com/DenisSergeevitch/whales2human/pull/247)
checks repetition before an interruption. [#269](../../theories/current/tempo-following.md)
illustrates the shared-tempo alternative. A bout, repertoire or group
can affect both roles. The contemporaneous [#1388](https://github.com/DenisSergeevitch/whales2human/pull/1388)
by @boris-timofeenko examines the final gap of a call and how endings
carry over. Our forecast is due at B2, before we know how many clicks
the call will have. No last-gap or completed-length feature enters.

### How much of #1305 is the same?

Across seven earlier S01 dates, #1305 used sw119b where #1301 used
sw119a. We verified #1301's [253 identical P, A, B row triples](../risk-availability/method.md#later-overlap-check-with-1305)
among their 261. Our extension includes their later 68 scored turns.
Of those **42** match our 133 main triples, and **67** match some
triple among the 177 distinct late row identifiers across views.
Matching across views here is an inventory check only.

| Common triples | Both events | Only a timing miss | Only a rhythm change | Neither |
|---|---:|---:|---:|---:|
| Earlier 253 | 21 | 50 | 9 | 173 |
| Main later 42 | 4 | 3 | 2 | 33 |

In [#1305's transfer](../mismatch-risk/transfer-plan.md) the 091a and
133a tags replace our 091b and 133b. They count false alarms and misses
of a rhythm change. We do not pool their 68 cases with ours.

## A fixed event and a new predictor

Use the exact [#88 case rules](../third-click-plan.md). In one REC
order marked starts by time and source row. A immediately precedes B
and has a different local role. P is the most recent earlier start with
B's role. P can be separated from A by other starts. Exclude tied starts.
Require P and A within 20 and 5 seconds of B, respectively, and P3 and
A3 at least 100 ms before A1 and B1. Each of the five known gaps must
be in 15–600 ms. Exclude openings within 2 ms of each other in duration
when A and B start at most one second apart. B3 must be marked 15–600 ms
after B2 for scoring.

For the timing forecast, round each start and gap separately to
microseconds. Use the weighted absolute distances in #88 for B's first
gap, P's two gaps, A's first gap, B-to-A and B-to-P start lags and
recent activity. Break distance ties by B row. Let $m$ be the median
second gap of the 15 other-date neighbours. Set
$Y=1$ if $|B_{23}-m|>30$ ms, else zero. The baseline $p$ is the
fraction of these 15 neighbours outside the same band. Computing the
band and the fraction on the same rows can understate risk.

Let $b$ and $a$ be B's and A's first gaps. Let $u,v$ be the two gaps
of P. Form
$$
C=\mathbf{1}\{|bv/u-m|>30\text{ ms}\},\qquad
M=\mathbf{1}\{4\max(a,b)\ge5\min(a,b)\}.
$$
Use the printed precision for both ratios. Neither needs B3.
For $x$, take the absolute deviation of A's second gap from its
neighbour median and subtract the median absolute deviation of the
neighbours. The 509 earlier rows give
$$
s=p-\min(p,740277/4162040)\,\mathbf{1}\{x\le-25.017\text{ ms}\}.
$$
The combined rule uses $s_M=p$ when $M=1$ and $s_M=s$ otherwise.
The final probability is $q=(5s_M+C)/6$. The P control uses
$(5p+C)/6$. Eligibility and $p$ already depend on A. This comparison
isolates the extra updates and cannot measure all information in A.

In #1305 a warning could have been issued on **88/133** of our main
rows. Of the other 45, 28 lacked the same consecutive predecessor,
nine failed the start-lag limit and eight had competing marks.
For row 2823 the predecessor differs. Reverting to the P control on
the 45 gives .019204 overall gain with .005572 minimum. Reverting
to the step with P regardless of mismatch on those rows gives
.021102 overall with .007545 minimum. Both checks score all 133.

### Controls and counterexamples

In each recording and ordered role pair shift A's two gaps together
by each nonzero offset, keep singletons and recompute the mismatch
and step at the target. Keep B, P and the neighbour features fixed.
The mean shifted loss exceeds actual loss by .000665. Using just
the preceding offset gives .000449. Alternatively rotate only the
binary decision to reduce risk. The gap rises to .001708. Across
all independent within-block offsets including identity, 17/70 of
the raw shifts and 2/35 of the binary shifts did at least as well
as observed. These are exact descriptive fractions, with no claim
that the offsets are exchangeable. Rotations can break local trends.
When rotating P, only the ratio used for C moves.

The combined rule beats the constant (loss .149670). Its gain after
removing one day ranges from .016002 to .022396. Omitting one row
leaves the mean at least .017849, yet deleting row 2824 leaves
1 April at .002755 and deleting 2889 leaves 7 April at .002377.
On 122 cases passing #88's retrospective screen the gain is .020278.
This screen uses later marks and never determines eligibility.

| Tags on 091, 100, 133 | Rows | Days scored | Gain | Days at .005 |
|---|---:|---:|---:|---:|
| bbb | 133 | 6 | .019921 | 6 |
| abb | 132 | 6 | .019626 | 6 |
| bab | 101 | 6 | .011447 | 5 |
| aab | 100 | 6 | .011152 | 5 |
| bba | 107 | 5 | .018662 | 5 |
| aba | 106 | 5 | .018307 | 5 |
| baa | 75 | 5 | .008492 | 4 |
| aaa | 74 | 5 | .008138 | 4 |

On both six-date alternatives that change 091, the raw A rotations
beat the rule by .000052. Keeping six dates does not guarantee the
direction of the control comparison.

## Does recency matter?

The [initial comparison](plan.md) takes the next older B opening O in
the same recording, without skipping past an ineligible one. Require a
unique start within 20 s of B1, both gaps in 15–600 ms and O3 at least
100 ms before A1. Of 133 cases, 17 lacked O, seven were too old and
one had a tied start. The 108 shared rows contain 14 misses. Substituting
O for P in C changes 14 probabilities.

| Same 108 rows | Recent gain | Older gain | Difference | Difference after dropping one day |
|---|---:|---:|---:|---:|
| Existing median and p | .018090 | .006108 | +.011982 | .008823 to .014378 |
| No P features in neighbour distance | .022882 | .016523 | +.006359 | .004297 to .007630 |

Both comparisons favour P on five dates and tie on 24 April. With
**both** controls reverting to p on the 25 without O, the first
comparison gives .013874 and .005295 on 133. That common fallback
differs from using P whenever P is available.

The [second comparison](recency-plan.md) keeps both candidates out
of the distance by dropping P's gaps and start lag. It changes 90
medians and five labels, leaving 13 misses. Compare columns within
a row of this table, never across the two different events.

**Why this matters.** In a [constructed example](selection.py), two
independent projections each take 3 or 5 with equal probability. For
every pair the next gap takes 3, 3, 7 with equal row weights. Use units
of 30 ms. Index a bank by the recent value $X$ with median $2X-3$,
eight neighbours at the median and seven two units above. The recent
projection gains **5/432** more than the older projection in Brier
units. Both have identical mean squared timing error. Moving the index
to the older value reverses the sign, and a fixed bank gives a tie.
The example establishes a possible mechanism. Its size in S01 is unknown.

As a [later diagnostic](recency-plan.md#direct-timing-as-a-diagnostic)
we compared $bv/u$ and the analogous projection from O against the
observed gap itself, without clipping. Equal-date absolute errors were
15.017 and 29.641 ms. The benefit ranged from 8.035 to 18.444 ms after
dropping one date. Only four days and 62 rows favoured P. The median
paired error difference was **1.388 ms**. A few large errors matter.
Neither projection was used to redefine the main event.

## Three other dates

Freeze the seven S01 training dates, step and weight. Use the
[non-birth transfer from #88](../third-click-transfer-plan.md), also
used in [#346](../../theories/failed/forecast-limits.md) and
[#804](../../theories/failed/cue-timing.md). These dates are distinct from the
six later S01 dates. All have been studied.
We do not add observations from the birth record, whose role labels
[can be reproduced from timing](../../theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test).

| Source and view | Date | Misses / decisions | Gain with P | Combined gain |
|---|---|---:|---:|---:|
| [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), 103a | 2016-04-12 | 10/22 | .058726 | .058726 |
| [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings), 140b | 2018-05-20 | 28/51 | .044505 | .044505 |
| S04, 143a | 2018-05-23 | 8/33 | .032652 | .032652 |
| **Equal dates** | | **46/106** | **.045295** | **.045295** |

Loss fell from .228748 to .183453. A did not change a single probability
relative to the P control. Substituting sw140a gives 75 decisions, 24
misses, and .039418 gain over three dates. On focal B only the two main
May dates give .084701 on 26 and .056001 on 18. Nonfocal calls can
belong to several individuals. The three-day result is a stress test,
below the four-date requirement for transfer.

## How the search changed

[search.py](search.py) reports 82 comparisons in order. Some repeat
the same predictions with different controls. They are neither
independent tests nor a set of individually preregistered claims.

1. **42 initial columns.** The direct update $.9s+.1M$ lost .006239.
   The proposed conditional update saved .001730. For each of the
   15 peers, label a rhythm break R as a factor of at least 1.20
   between its two gaps and a miss against the **query's** median.
   Within class $j$ estimate $u_j=(\#\text{misses}+5p)/(n_j+5)$.
   Estimate break probability $r=(1+\#\text{breaks})/27$ using
   25 neighbours by [#1305's log distance](../mismatch-risk/plan.md)
   on #1301's bank. Update $s$ by $.1(M-r)(u_1-u_0)$ and clip.
   Other columns try a full change in break probability, clean local
   histories, previous-shape distributions, calibration and pooling.
   The trained nine-way mixture saved .012824 but lost .006390 on
   7 April. Its only positive weights were .534256 on p and .465744
   on the historical ratio distribution with the step.
2. **19 checks of the explanation.** The P control first appeared
   here. Giving one vote to the previous raw second gap saved .010071
   in the subsequent comparison. Carrying P's ratio instead saved
   .018909. Repeating B's opening saved .003453. Substituting A's
   ratio for P's saved .000800.
3. **21 comparisons after P.** Use one vote against five, also check
   the .1 weight from #1305. Keep the adverse results. The direct
   mismatch update after blending P and the step saved .011115 on
   average but lost on one date. The conditional rule in the report
   tests when to suppress the step. The opposite choice saved .020533.
   This is further reason to withhold a claim about the direction of A.

In [features.py](features.py), the local reference is the history of
uncontested three-click openings in that recording and role completed
before A starts, with collision checks through A3. The history
warning H follows [#1305](../mismatch-risk/history-plan.md). It was
available on 56/133 main rows. [models.py](models.py) fits mixtures
and logistic calibrations on early predictions excluding each query's
date. The three calibrations use p, add B and P context, then add
the new A cues. For regularization choose among 1, .1, .01 and .001 by
inner held-date Brier loss. Repeat learning without the outer test date,
including rebuilding each training query's neighbours. Never train on
the six later outcomes. See [variants.py](variants.py) for the subsequent
comparisons.

## Two different mathematical questions

**Can the first 42 forecasts be rescued by pooling?** No common convex
mixture of these saved .005 on every date, even with the answers.
This statement is about the initial numerical columns only. P was added
afterwards. For day $d$ write $G_d$ for the mean gain of a mixture $q$.
Any weighted mean of days bounds the smallest $G_d$ from above. For
the corresponding row average $E$, fix a reference mixture $b$.
Expanding the square gives

$$
\min_d G_d(q) \le E[(Y-p)^2-(Y-q)^2]
=\sum_j w_j T_j-E[(q-b)^2]\le\max_j T_j,
$$

where $q=\sum_j w_j f_j$ and
$T_j=E[(Y-p)^2-(Y-b)^2+2(Y-b)(f_j-b)]$.
Both sets of weights are nonnegative and sum to one. Using 3/5 on
7 April and 2/5 on 12 May, with $b$ equal to .9 `peer_step` plus .1
`cal_B`, already gives an upper bound of .004520. A second pair of
weight vectors brackets the optimum between .00390165534 and
.00390165536 on the tested build. [search.py](search.py) checks
every column in fractions after formatting probabilities to 16
significant digits. Numerically fitted columns can vary slightly
between environments. The certificate checks the actual columns
reconstructed on that run.

**How much weight can P receive?** For $q=s_M+\lambda(C-s_M)$,
the gain on each day equals
$$
G_d(0)+2\lambda E_d[(Y-s_M)(C-s_M)]-\lambda^2 E_d[(C-s_M)^2].
$$
[SixDates.lean](SixDates.lean) checks that every rational weight from
.1069715 through .7763087 clears .005 on these six coefficient rows.
One ten-millionth beyond either edge fails on at least one day.
The chosen 1/6 is inside and .1 falls short on 7 April. The calculation
is conditional on the cases, calibration, rule and matching distance.
It gives no interval for new encounters.
