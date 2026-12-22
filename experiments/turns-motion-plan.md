# Do alternating local roles predict subsequent downward motion?

T01 · @unomat20b with OpenAI Codex · exploratory · 2026-12-22

Prior access: S19A and the motion join for [#1294](https://github.com/DenisSergeevitch/whales2human/pull/1294),
the [quorum](https://github.com/DenisSergeevitch/whales2human/pull/128) comparison, [paired movement](../theories/failed/paired-swing.md)
and [#714](../theories/failed/role-permutation.md) correspondence counts.
All dates have been used. No new scores seen. This tests sequence order
conditional on the mix of roles and recent movement. It cannot infer a decision,
a message or who heard whom.

## One cue, two scopes

* Primary: among exchanges with two tag views, does adding the number
  of role changes over four marked starts on A lower prediction error
  for the smaller of the two wearers' later signed vertical speeds?
  Positive only when both descend. Compare against both wearers' histories.
* Prespecified diagnostic, even if pairs are scarce: on A alone predict
  A's signed speed. A gain here cannot establish joint behavior.
  The expected direction in both is lower error with order. Do not select
  a direction for the speed coefficient.
* Pick A once per deployment date by largest raw S19A mark count, ties
  alphabetical. Dates in deployments.csv (2014 Apr 16/24/29, 2015 Mar
  2/19/26/31 and Apr 1/7/10, 2016 Apr 12/24 and May 12/13). Keep all
  views of a day together. Local Whale codes only within one tag and REC.
  No identification of the second role with B.
* Order by onset, use four consecutive starts with exactly two local
  roles. Break on ties, unavailable role/credit, non-ok motion, possible
  dual credit, invalid active intervals or inconsistent duration as in #1294,
  changes of REC, or gaps >10 s. At fourth coda end t require all four
  complete by t. Overlap allowed. Retrospective availability of annotations
  and QC assumed. The first raw onset in the same REC 8–20 s after t
  supplies A's pre-onset vertical_ms if unique in time with valid motion,
  irrespective of role. Never skip a bad first observation to find a good
  one. This trailing measurement lies wholly after t. Missing marks censor
  the forecast. This conditions on another annotation and cannot estimate
  unconditional changes at a fixed time.
* For pairs reconstruct #714's reciprocal unique matches (same day,
  ≥4 clicks, identical count, each positive gap within 2 ms, another unique
  match up to 60 s earlier on both clocks with offset within 100 ms).
  Require a unique B for the fourth start, with valid motion. Link the
  same future A observation to B in the same B excerpt with valid motion,
  the same 8–20 s bound from B's matched end, and offset within 100 ms
  of the fourth link. Use B motion at onset, no B labels as predictors.
  Matching uses the full catalogue as offline QC. Report lost links.
  Recount with 1 ms matching.

## Decision rule

Ridge regression of speed (m/s) on training-standardized features
(population SD, constant columns zero, sum of squared residuals plus
10 times squared slopes, unpenalized intercept). Each training row has
one vote. Rival uses depth, vertical speed, pitch, absolute roll, heading
change and acceleration variability at the last start for each measured
wearer, A speed at first start, three inter-start gaps, total and last
click counts, total and last durations, number of wearer marks, last
wearer flag, number of marks of the last role. Add only the count of
adjacent switches (ABAB = 3, AABB = 1). Also compare persistence of
current signed speed (minimum for pairs) and zero. No future times as inputs.

Leave one date out. Average absolute error within date, then equally
across dates. Report per-date gains, exact day sign-flip tail on gains
as descriptive uncertainty, refit without the biggest date (earliest on
ties), and repeat on rows with current absolute speed ≤0.10 m/s for
each measured wearer. As controls rotate switch counts one place either
way within date, last wearer flag, total wearer marks and last-role
multiplicity in time order. Refit. These preserve role mix and pace
covariates, can leave the cue unchanged and are not independent trials.

Require ≥50 forecasts on ≥5 dates with within-date variation in switches
for an interpretable panel. Otherwise report insufficient coverage and
do not promote a score. On supported panels require ≥2% lower date MAE
than the full rival, beat persistence, zero and both rotations, positive
gain on a majority of dates and after removing the biggest date. Failure
retires this forecast here. Check the slow subset for pre-existing motion,
list individual misses, and independently recount support and main errors.
If the pair test lacks coverage, seek simultaneous continuous traces.
A pass would still require new encounters and better source assignment.
