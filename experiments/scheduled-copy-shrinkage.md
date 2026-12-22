# Shrinking the movement forecast after seeing the scores

[Original plan](scheduled-copy-plan.md) · [Clarifications](scheduled-copy-audit.md)

This additional check was chosen **after** the planned comparison. The signed update saved 0.850% and 0.166% with the history forecast, versus 0.083% and 3.180% with persistence. On later dates the scheduled first copy fell just short of the real gain under persistence and beat it under history. Could a less aggressive history forecast pass?

Without refitting, let w between zero and one multiply the history forecast for every case and time. Zero gives persistence. Find the largest possible relative saving at B over the entire interval, allowing a different nonnegative cue size for each w. The residual is y−wf for outcome y and history forecast f. Thus a(w) = mean[X(y−wf)] is linear, L(w) = mean[(y−wf)²] is quadratic and b = mean(X²) stays fixed. The best nonnegative cue saves max(a(w),0)² / (b L(w)) as a fraction of baseline loss. Check the endpoints and interior stationary points by differentiation. Find the subset where B beats each comparison and B−P beats R−S in absolute gain, since each difference is linear in w for every positive cue size.

Use the original panels and original scores. This checks only global shrinkage of these forecasts on these cases. No reassignment, different histories or new data. No positive result could replace the original test.
