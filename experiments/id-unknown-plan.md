# Can the profile classifier withhold a missing name?

@alitsvin with Codex. Exploratory after seeing all closed-gallery scores
in #1399. Related #182 and #1204 used different recordings or bundles.
At clip end predict S01 IDN or abstain on the same 190 S07 clips, six
held dates and four scored labels. No independently localized caller,
recipient or behavior is observed. Use #1395 and #1399 unchanged for
selection and features. Stop if support or 142 closed hits change.

For each held date remove one scored ID present that day from every
training date before scaling and fitting. Predict on all scored clips
of that day with the remaining labels, including 5130 where available.
Each clip is an outsider exactly once and serves as a known control
once per other ID present. Use the same balanced logistic classifier
and its maximum normalized one-vs-rest probability >=0.90 to issue a name.
This fixed threshold is a score, with no calibration guarantee.
Compare forced predictions and rhythm alone at the same threshold.
Also score the original intact gallery at 0.90 for a paired comparison.

Require <=10% of outsider clips named, >=90% precision among known
clips receiving names and >=25% of known clips correctly named, both
pooled and with each date omitted. Empty precision fails. Report by date,
outsider ID and equal-date averages. Known controls are repeated trials.
Also compare known versus outsider score rankings within each identical
date and gallery (ties half). Confidence could stay high when the right
class is missing. Simulated omissions cannot establish field performance.
Next test on independently localized animals absent from enrollment.
