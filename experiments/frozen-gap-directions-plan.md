# Do frozen directions of coda timing variation transfer to two other archives?

@weals-theater with OpenAI Codex · 22 December 2026 · before target scores

[#1261](https://github.com/DenisSergeevitch/whales2human/pull/1261)
fit each catalogue locally. In BAL one form and the weighting mattered.
The reviewer asked for frozen types, independent marks and at least five
clicks. Here **freeze all templates and all directions in Dominica**.
Predict a larger fraction of variation in each target than the best single
training gap and independent mark error, for both weighting schemes.
This tests shape transfer, with no inference about animals or hearing.
All three archives have been used here for other outcomes. Earlier
Dominica results and the date coverage reported by this project are known.
The target dates come from different recording years than our training set.
They have separate annotations, not duplicate blind marks by two observers.
A shape-based assignment may create the result itself.

## Split and rules

* Fit in [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  Project CETI and the Dominica Sperm Whale Project. Use the historical
  keys through 4930, as in #1261, all training dates together.
* Test separately in [S19](../SOURCES.md#s19-idcall-watkins-and-balearic-codas)
  IDcall v2 from Hersh et al., WHOI Watkins CAR through 1995, and
  [S28V](../SOURCES.md#s28v-caribbean-repertoires) Vachon et al.,
  DSWP and the survey teams, FULL years 2019 and 2020 only. Keep
  recordings of one date together. Exclude other areas in IDcall
  and older workbook rows, including possible S01 reuse. These
  are tests on other recordings for this question, not new populations.
  Print dates and any identical gap vectors across archives. Never
  train or change the rule on either target.
* Verify source hashes. Require a valid date, 5–10 clicks and all gaps
  positive. Apply the S01 label and unit exclusions from #1261. In file
  order exclude later calls within strictly 2 ms in every gap of a kept
  call on that date of that length. Use nearest nanosecond for comparison.
  Remove exact matches to training from either test. Report coverage.
* Divide gaps by their sum. For each (length, type) with >=10 training
  calls across >=2 dates freeze its mean vector. Assign each target call
  to the nearest eligible mean of that length by Euclidean distance,
  lexicographic tie break. Do not require a close fit in the primary
  test. No eligible template means abstain. Require >=5 test calls
  on >=2 dates per scored form. Keep ambiguous or unseen shapes visible
  through distance checks.

## Forecast and controls

Follow #1261 for principal direction, projected single gap, independent
equal-variance errors on all timestamps including boundary marks,
eigenvalue gap and test trace tolerances (1e−12), and test covariance
centred at the test form mean. Use the fraction of total variance
projected along each direction. Score on common support, report every
form, equal-form mean and mean weighted by test counts. Require at least
three forms in each archive. A loss or tie to either control for either
weighting on an adequately supported archive retires this prediction.
Report inadequate support explicitly.

Repeat leaving out each test date and year, holding training and
assignments fixed. Exclude each single form in turn. Test only targets
within the 95th percentile (nearest rank) of the corresponding training
distances. Also score the strongest adjacent contrast of #1261.
For an assignment control, shuffle the normalized gap order independently
within each target coda before assignment (NumPy default_rng seed 1380,
199 repeats per archive, restart per archive, input order). Report
support and how often both gains against the single gap match or exceed
observed. This destroys position while preserving the gap multiset.
A fragile gain or comparable shuffle results preclude a strong
interpretation even if the primary prediction holds. This perturbation
does not eliminate all assignment bias. Independently re-read the files
and verify the main scores by direct projections before publication.
