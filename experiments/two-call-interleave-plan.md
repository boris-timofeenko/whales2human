# Can several assignments together recover two labels better than the best one?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

After recording two synthetic overlapping five-click codas, give a
decoder the paired start and end of each, plus the six interior times
without assignments. Forecast both original catalogue labels in the
given order. Several plausible assignments may support the same label
pair. Conversely summing their weights may favor ambiguous shapes.
Unlike [#587](https://github.com/DenisSergeevitch/whales2human/pull/587)
this uses no sound features. No real overlap, animal, hearing or
response can be inferred.

Reuse historical [S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv through key 4930 (Sharma et al., CETI and DSWP) and
[S02 v2](../SOURCES.md#s02-pacific-codas) Pacific (Hersh et al. and
the field teams), separately. These rows and types were studied
before, including [#1261](https://github.com/DenisSergeevitch/whales2human/pull/1261).
No mixture scores yet. Check hashes, require valid dates matching
year where given, known type and unit or clan, known Pacific area
and four positive intervals. Round gaps to nearest microsecond.
Within date drop any later vector strictly within 2 ms in all four
coordinates of an earlier retained one. Include only forms with at
least five examples on two dates before 2010 (Dominica) or 2000
(Pacific). Use their mean vectors rounded to nearest microsecond.
Print dates. On each later date pair admitted rows consecutively in
file order, dropping the unmatched last one. Start the second 50 ms
later, omitting non-overlaps. Repeat aligning both second clicks
exactly, keeping coincident marks with multiplicity.

Enumerate all 20 three-of-six assignments with positive intervals
in both tracks. For each assignment and ordered label pair use weight
exp(−D / (2 × 25²)) with D the total squared Euclidean distance to
the two templates in milliseconds squared. Predict by largest weight
sum over assignments. Compare with the label pair of the single best
joint fit and with the assignment closest to equal intervals on each
track followed by nearest templates. Break ties by ascending label
strings then ascending selected positions in sorted times, rounding
summed weights to 12 decimals after scaling the largest term to one.
Show nearest labels with true assignments and the narrower subset
of distinct true labels. Repeat at scales 10 and 50 ms.

Primary score is the proportion of exact ordered label pairs per
date averaged equally over dates. Require at least three labels,
five test dates and 30 mixtures per archive and condition. Predict
strict improvement over both alternatives in each archive for both
offset rules at 25 ms. A tie or loss in a supported comparison
retires the forecast. Report omitted-date ranges, disagreement
counts and examples. Rebuild cases and scores separately. Unknown
edges, merged detections and echo paths remain outside this test.
