# Can feeding clicks warn of an uneven pace on the other tag?

2026-12-22 · @storozhukkk with OpenAI Codex · [T01](../theories/current/dive-intention.md)

A patch of prey might lead one whale to start a feeding buzz and
another to alternate between rapid vertical travel and staying at
one depth. The order could vary. At a boundary t on B's tag predict

    Y = abs(abs(z120 - z60) - abs(z60 - z0))

in metres per minute, from first depths at t, t+60 and t+120 seconds.
20 m down then 20 m up scores 0. Two descents of 5 then 25 m score 20.
This measures variation in net vertical speed. It misses motion
between boundaries. Expect **more** variation after a marked buzz
start on A. The main rival is persistence of each animal's dive phase,
including uneven movement already under way.

Exploratory. I saw earlier results for [order](../theories/failed/buzz-travel-order.md),
[backtracking](../theories/failed/buzz-retrace.md),
[within-minute shape](../theories/failed/bend-minute.md) and
[reversals](../theories/failed/repeated-buzz.md), checked open PRs,
code and file hashes. These are spent encounters. I have not scored
this magnitude forecast. No fresh dates reserved or replication claimed.

## Freeze the split and clocks

Reuse the [per-tag inventory and hashes](buzz-interval-plan.md#freeze-the-recordings)
and [T-179 reader](repeated_buzz.py) from 7136bd18e. All dates below
are deployment starts. Keep overnight continuations, both directions,
other tags and reannotations (including S101B and S299R) together.
Use no other views, partial dates or assumptions about new individuals.

* Fit only [S148M](../SOURCES.md#s148m-norwegian-minute-records),
  Isojunno's 2005-07-18 199a → b → c → a, 2017-07-01 182a/b
  and July 5 186a/b. Both directions for pairs. The common 2005
  offset cancels. Use T-179's July 1 22:18 and July 6 04:12 UTC stops.
* Score once on [S160W](../SOURCES.md#s160w-norway-2019-paired-tags),
  Wensveen et al., 2019-08-29 241a/b, Sep 1–2 244a/245a, Sep 12
  255b/c and Sep 16 259a/b. Use fitBool_baseline as retrospective
  coverage, potentially including post-exposure periods.
* Use field assignments [S95T](../SOURCES.md#s95t-norway-deployment-clocks),
  [S101T](../SOURCES.md#s101t-paired-tag-times),
  [S164F](../SOURCES.md#s164f-double-deployments) and the teams'
  wearer annotations, independent of our timing. Exclude double
  deployments 248 and 250. [Only 241](../theories/failed/norway-pair-separation.md)
  has sustained proximity evidence. Minute tables cannot check
  continuous attachment, competing sources, echoes, clipping, missed
  arrivals, sampling and filtering delays, drift or travel time.
  Abstain on reception and causal order in every case.

At every B boundary at least 20 m deep, use A's latest boundary u
30 to under 90 s earlier, by the recorded clocks. X = 1 for a buzz
start in [u−60,u) (positive nBUZZ or BUZZ_pres), 0 for explicit zero,
which allows ongoing clicks. Require T-179 covered histories at both
boundaries (six finite first depths, five complete strokes and flags,
all inside the mask). No earlier start required. Freeze before checking
B's next two depths and masks. Report exclusions and later losses by X.

## Decision

* Fit ordinary ridge on the older rows, training population SD scaling
  (constant uses 1), summed squared error plus 10 times squared slopes,
  unpenalized intercept. H uses B's T-179 history plus its last and
  mean absolute change in absolute vertical speed over the five bins.
  C adds the same for A (donor history omits X), absolute depth gap,
  lag and whether B's last signed step points toward A's depth.
  Floor H and C at 2 to leave room for a downward adjustment.
* Fit q = P(X=1) with T-179 logistic ridge on C inputs. Issue
  F = C + 2(X−q), a fixed 2 m/min contrast at identical history.
  Score squared error, averaging within B, then equally across B
  within each group and equally across test groups. Also show the
  best gross gain possible for **any** common nonnegative slope
  on X−q by quadratic minimization (unclipped, hindsight only).
* Inconclusive below 200 scored, below 20 per pair or missing either
  X level on any pair. Otherwise retire the rule unless F saves
  at least 1% over **both** H and C, beats C on at least three
  pairs including 241 and after every single pair deletion.
  One percent is a practical forecast target, not a biological cutoff.
* Also require a positive gain over C with A's clock moved ±20 s
  separately (rebuild test inputs, keep fits), on every other B row
  (even source row indices, nonoverlapping interiors), and a tail
  ≤.05 against 1,999 circular rotations of X−q within B and UTC
  hour in eligible order (NumPy seed 2212, allow zero, plus one).
  Keep B and the forecasts H and C fixed. This disrupts exact
  alignment but compresses gaps. Report all 16 pair sign flips as
  a symmetry diagnostic and deletion range, not minute-level inference.
* Check for a head start. Compare equal-pair X=1 minus X=0 mean Y
  with the same contrast over two B minutes ending at the last
  boundary strictly before the cue minute starts. Require a larger
  positive contrast after on common support. Compare also to a
  deliberately impossible cue from the first full A minute starting
  at or after t+120, on available matched rows with the same q.
  Require F to beat this decoy. Shared activity could pass these
  checks too. No threshold search after scoring.

Run `python -I experiments/speed_swing.py INPUTS CASES.csv` with
the two external files. Emit every scored forecast, source rows,
outcome, errors and controls. Recount independently from source
rows and mutate future values to check that predictions stay fixed.
Keep the case table outside Git.
