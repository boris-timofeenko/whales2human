# T01 · Do the eight reversals include a new joint descent?

@unomat20b with OpenAI Codex. Exploratory follow-up to aff39c262.
Before extracting individual cases or scoring continuous traces we knew
the published 82/49/41/8 counts, seven follow-ups on two dates, the
[earlier errors](../theories/failed/turns-motion.md), and other T01 results.
We replayed both original scripts. All dates are spent. No fit or test split.

* Keep the original 2 ms paired panel (also check 1 ms). Index the eight by
  later minimum speed >0 with minimum at fourth start <=0. Preserve overlaps,
  count unique future pairs, cluster intersecting [-20,+20] s plots by date.
  Audit every paired window, including misses, for the same fixed outcome.
  Use the three paired dates 2014-04-29 (119a/b), 2015-03-31 (090a/b) and
  2015-04-01 (091b/a). All annotations, views and S06 traces stay together.
* Anchor each tag on its own matched fourth end, floor to 10 Hz. Use S06
  v2 pressure after hash, finite, release and bounds checks. Trailing five
  samples' median as in the original context. Verify start and follow-up
  speeds directly. No interpolation. Show one-second depth, speed over the
  previous five seconds, click spacing, overlaps and local roles from A.
  Fourth-end alignment is approximate. Test B offsets ±0.1 s and report
  changes. No independent direct paths, sender, hearing or clock guarantee.
* A possible joint start requires BOTH wearers initially level (absolute
  depth change <=1 m during the five seconds ending at zero), then BOTH
  >=3 m deeper at +20 s, the displacement used in F05. Record first
  crossings of +3 m and whether within 2 s, conditional on both passing.
  Repeat backwards in the preceding 20 s for context (compare depth at
  zero to -20). Report depth changes and first sustained positive run
  (three successive one-second gains >0, start of the first interval,
  search from -20 s) to expose motion in progress and small reversals.
  A run is descriptive only. No surface or physiological dive claim.
* Zero qualifying cases rules out this particular reading of the eight.
  Even a pass is a candidate only. Contrast with the remaining paired
  windows by date and number of switches. Do not optimize the cutoffs,
  test significance on overlapping cases or learn a grammar from successes.
  Recount independently from the pinned files. If pressure is unavailable,
  report only actual annotation times and leave continuous endpoints unknown.
  Reproduce with python3 -I experiments/turns_onset.py "$D" (external S19A
  retagged.csv and six S06 MAT files). Keep row-level exports local.

## Selection diagnostic added after the row audit, before pressure scoring

We now know all eight have one switch and one already positive wearer.
The 33 opportunities with at least one nonpositive wearer give 8/14 vs
0/19 by one vs more switches. Tabulate this post-hoc contrast within 2+2
vs 3+1 mixes and among exactly one positive wearer. Do not select on it.
Requiring a future acoustic match can select for continued activity.
Removing BOTH future requirements gives 129 histories with a usable fourth
match (19,87,23), including the original 82. Compare the same fixed endpoint
in the extra 47 as a selection diagnostic, not validation. Also show the
same comparison one window earlier in time (both +3 m from -20 to zero,
both level from -25 to -20) on each pair of traces, preserving shared activity.
The match still uses offline catalogue uniqueness. No new recordings.
