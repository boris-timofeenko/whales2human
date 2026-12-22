# Does a delayed peak improve a forecast on the recipient's clock?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 2026-12-20.
[#138](https://github.com/DenisSergeevitch/whales2human/pull/138)
by @Linklow reports 107/74.70 starts at 2.5–3.5 s after a different
role ended and a 0.586 observed/expected ratio at .25–2 s.
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
also found a shortage. Will both ratios help if used **prospectively**
to reweight possible returns of the same B? A shared cycle, or B
simply repeating its period, could produce both patterns.

This is exploratory. The ratios come from those same three later
dates. No blind evaluation or fitted multiplier. I have seen the above
counts, turn examples, [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
on the age of an entry and [#108](../theories/failed/early-entry.md)
on early starts. Neither imposed this end-relative profile. No scores
of this comparison yet. Test timing, never reception or silence.

## One forecast at a fixed delay

Use the merged #108 reader and data boundaries. Seven S01 development
dates (106a 114b 119b 061b 078a 085a 090b), never the six spent
dates. Score each using the other six. Then train the baseline on
all seven for sw103a in S19A and the two S04 May dates. Use only
nonduplicate launch sheets with complete binary roles, excluding
140b_27 and 143a_8. Check both the S05 birth segmentation and #108's
synthetic first-free labels separately under the seven-date model.
That encounter is a stress test of role assignment.

Use one recording at a time, B wearer/focal/first role and A pooled
other labels. Reject any start within 2 ms of another row's click
and contested role-1 credit on both tags as in #108. Do not bridge
over contested B marks. Condition on an immediate marked B return
in (2,6] seconds after a B anchor. At exactly two seconds after that
anchor issue a distribution over the next 16 quarter seconds.
Require a preceding B start within eight seconds of the anchor.
Exclude a disputed B in that history, the anchor or the return.

Find the latest other-role start through issue. Use only its marks
through issue, with no later clicks consulted to label an ending.
Require at least two observed marks and an age of .25–3.5 s since
the last one. Exclude a disputed latest A. No replacement A.
The gap is a proxy for a finished call. Report later continuations,
exclude them in a retrospective sensitivity only. Annotation and
conflict screens can use later information. Check no A ending in
the last half second. Record all exclusions and distinct A rows.

## A frozen forecast for each history

Score time in seconds. Use a weighted distribution of the observed
return bins in the training groups with one half count per bin.
Use exp(−half squared Euclidean distance) on the following information
known by issue, divided by the fixed scales in parentheses.

- B's preceding start gap (1.5 s), B anchor's latest click time
  relative to its first (.5 s), B clicks so far (3 clicks).
- Counts of A and B starts over eight seconds before anchor (2 each)
  and A starts since anchor including both endpoints (1).
- Age of latest A start (1 s). Thus the onset is in the baseline.

For each bin multiply its probability by the average weight over
time in the bin. Weight .586 when time since A's last observed mark
is .25–2 s, 1.432 at 2.5–3.5 s, and one elsewhere. Renormalize.
This challenges the use of aggregate ratios as individual odds.
Compare also peak alone, shortage alone, the full profile after
B's own latest click and after A's onset plus one second. No new
adjustment after issue. No adjustment of thresholds from outcomes.

Use bits lost on the actual bin, averaged within date then equally
across dates. Rotate A's last-mark ages among eligible histories in
recording order within each file, through every nonzero displacement.
Singletons keep their own age. This breaks correspondence to the
current history and can use later ages, a diagnostic only. Report
examples, leave-date ranges, dominant file influence and missing dates.

Require ≥10 returns on at least four development and two later dates,
≥.02 bits saved in both panels with positive gain deleting any date,
a win over mean rotations and both alternative clocks, and positive
gain after excluding later A continuations. Fail a loss or missed
saving at adequate coverage. Otherwise label unresolved for sparse
support or failed controls. Recount independently. A positive result
still needs new date groups and assignment independent of timing.

## After the primary run

The full profile lost on all three later dates (3.813640 →
3.872988 bits). Only three development dates reached ten trials.
Keep that verdict. Dip alone was better on all three later dates
and averaged 3.786938. A simpler explanation is overprediction
of quick returns from an oversmoothed distribution. Before scoring
additional contrasts, test this secondary observation as follows.

- Replace A age in **dip only** by a constant one second, B's own
  latest age, A onset age minus one second, or a rotation among
  eligible cases. Keep the original weights and support. Also
  use the actual dip on top of the constant dip and on top of
  B's dip. Record active cases and signed losses by date.
- Separate a frequency excess from a forecast gain. Compare the
  actual number in each A-relative window against expected counts
  obtained by integrating the unadjusted forecast in that window,
  conditional on the eligible risk set. Use exact return times
  for the count, bins for the forecast.
- Replace .5 by .05 pseudo-count per bin to challenge smoothing.
  Repeat the original and dip-only comparisons. No refit on test
  dates or replacement of primary results. Treat the secondary
  idea as unresolved if any simple control beats it in either
  group, accounting for overall differences in calibration.

## Why check the two adjustments together

A-only dip lost narrowly to B-only in both date groups. But B plus A
improved over B by .0228 and .0178 bits. Both penalize fast returns.
Test whether a second **generic** penalty explains the combined gain
by using B twice, B plus fixed one-second age, B plus onset approximation,
and B plus a rotated A. Report all, including B plus A on the light
smoother. This is post hoc on the same data. The full rule is retired
on the three later dates regardless. Do not select a new winner.
