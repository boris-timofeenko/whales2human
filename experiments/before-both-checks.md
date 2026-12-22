# T02 · Checks after scoring #1390

The [planned run](https://github.com/artkruglov/whales2human/commit/f08dfa44a10c8ac068a845ac993acaff73f0f1ff)
scored 1,107 later ticks and 121 switches. Two clocks lowered overall
error from .185778 to .171980. The common period gave .171999.
The latter misses the plan, even though its conditional time error
was slightly smaller. Keep this verdict.

Before attributing the first gain to periodicity, fit two additional
controls on the same seven development dates. Compare with the
unmodified two-clock model.

1. Add role-specific counts, ages and the last repeat to activity,
   without periods. Then add the raw last and median periods but no
   time-specific peaks. Report the two scores, date influence and
   alarm errors. The last comparison isolates the projected peaks.
2. Allow nonlinear recency, regardless of periods. Add indicators for
   each role's age in [0,1), [1,2), [2,3), [3,4), [4,6), [6,10)
   or [10,15] s, by proposed order and with linear bin interactions,
   to the raw-period model. Compare against that same fit with
   separate peaks, and then the extra common peak. Use the same
   penalty and keep the extra common slope nonnegative.

Also check the primary later results with no tag 061b in training,
with at least one full second since either role's last start, and
with only unambiguous single-mark series on the history and outcomes
(no shared click, disputed or missing focal assignment). Count
cross-view repeats of the first or second series and role-order
accuracy on all qualifying switches. Inspect forecast examples,
including errors. These are exploratory checks on used dates. No
new gates or threshold selection.

A separate calculation will use the input files, reconstruct the
clock with the future removed, then check every primary outcome,
probability and training cutoff, including the first-order conditions
of the penalized fits.

## Move issue time one second earlier

The separate peaks still helped after adding age bands. All 121
switches had at least one second since the preceding marked start.
The S04 comparison did not lower overall loss. Before scoring a
longer lead, keep the same rule but move the target and both candidate
grids one second later relative to the decision. Now the next start
must be 1.25 to under 2.25 s ahead with follow-up through 3.25 s.
Any intervening start counts against the forecast. Refit on the same
early dates and report later S19A and May separately. Compare the
two issue times again on identical target opportunities, matching
excerpt and target times and requiring the same two known roles.
That intersection uses later eligibility retrospectively.

Also compare the original alarms at the same budget as activity,
ranking all scored ticks by their probability of any switch without
using actual outcomes. This ranking is descriptive. Keep the original
thresholds and conclusions. These checks use previously scored dates.
