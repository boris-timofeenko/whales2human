# Can a pitch trace separate a pressure dropout from a calibration step?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory instrument test before scoring

An apparent change of vertical speed near a sound can be a recording defect.
At a supplied seam, distinguish two synthetic faults with **identical first pressure jumps**.
A pressure-only excision should leave pitch out of step. A calibration change
should preserve the time relationship. An actual maneuver, erratic swimming
speed or joint loss of both streams could fool the test.

[Jacobs et al., S06 v2](../SOURCES.md#s06-depth-and-posture), all 10 Hz
prh10 files in the input ledger except the entire 2015 day 091 with its
known anomaly. Group every tag on one day together. Dates by year and
day of year are 2014 106/114/119, 2015 061/078/085/090/097/100 and
2016 103/115/133. Ignore partial blocks. All are reused. We know the
issues in [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
and [#899](https://github.com/DenisSergeevitch/whales2human/pull/899).
An earlier local pilot tested whether motion disagreed with edited
pressure near a cut, with no step alternative. Neither the new paired
classification nor its controls have been scored. No assigned caller,
recipient, hearing or behavioral outcome.

- From sample zero make nonoverlapping 60 s blocks. Require finite
  pressure-derived depth and pitch throughout. Put the seam at 30 s.
  Remove 4 s of depth from that point, leaving pitch intact. For the
  matched step instead add depth at 34 s minus depth at 30 s from the seam
  onwards. Keep pairs with absolute added offset at least 0.5 m.
- At 15 s after the seam, compare one-second depth changes starting
  at whole seconds 0 through 10 after the seam against a multiple of
  sine pitch at each start. Fit the multiple in this block by least
  squares through zero on starts 0 through 28 **before** the seam
  measured from block start. Floor the denominator at 1e-8 and clip
  the slope to ±4 m/s. Score a cut by mean absolute residual at zero lag
  minus that with pitch read 4 s later. Positive favors a cut.
- Every decision is standalone. In each pair count one correct for a
  positive cut score and one for a nonpositive step score. Use half
  credit for scores within 1e-9 of zero. Jump-only accuracy is 50%.
  Average accuracy by date then weight dates equally. Require eight
  dates with at least 20 pairs, else inconclusive. Require at least
  55% overall and above 50% on every leave-one-date-out mean.
  No tuning on other dates. Also report paired ranking.
- On intact blocks with opposite signs of net depth change in the
  15 s before and after the seam, both magnitudes at least 1 m, count
  spurious positive scores above 1e-9. Retire a standalone cut alarm
  above 10% or leave unresolved below 20 such turns. The paired
  diagnostic remains a separate question conditional on a known fault.
- Show joint excision of pressure and pitch, a depth-only residual
  control using the pre-seam mean change instead of pitch, and repeat
  at 1 s and 12 s with the matching lag and all available whole seconds
  inside the same horizon. The depth-only residual control ranks a
  larger residual as more cut-like. No search over lags for the primary
  score. A real unknown seam or duration would require a separate test.

Check date totals in a second implementation and preserve disagreements.
For a field test seek independent logs with known faults, channel timing
and unedited pressure and orientation measurements.
