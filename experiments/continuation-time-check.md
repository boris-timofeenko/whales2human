# Does confidence predict more than a label?

[Initial plan](continuation-time-plan.md) · after seeing all planned results

The first gap improved the forecast that B's catalogue type would repeat. The continuation update missed its goals. On both later panels even the best single nonnegative pull toward A for squared error was zero. Keep that failure. No new recordings or confirmation. Here are two follow-up checks before calculating them.

## 1. Could a different confidence rule save the timing prediction?

Fix all original cases, p values, targets, own pace P and actual previous A continuations U. Write x = U − P and e = Y − P for each case. Allow any nondecreasing function w of the original forecast probability p, with values from zero to one. Equal confidence must get equal weight. Permit separate functions by panel and even choose them using all its answers. Find the largest possible reduction in squared loss against P, averaged as planned. Compare the 1% criterion. Also report unrestricted separate weights by distinct p for context.

Collect equal p values exactly as rational numbers. For each distinct p, sum the date-weighted mean of x·e and x·x over its cases. Each action w saves twice w times the first sum minus w² times the second sum. Pool adjacent groups whose maximizing ratios decrease until ordered, then clip to [0,1]. Check with the explicit weighted max-min formula. This is a finite-sample optimization, subject to numerical precision in pace scaling.

Recalculate after dropping each score date with the original forecasts fixed. Also show the upper bound allowing missing terminal waits to take their most favorable ordered values for x·e at every row using the original plan's relaxed vertices. Since w ≥ 0 this can be done before pooling. Give the maximum saving in absolute units. The baseline risk can change with completion, so this alone gives no percentage bound on completed data.

## 2. What is the label score picking up?

Decompose equal-date Brier savings by catalogue repeat and change, by T and by agreement of the opening gaps on which side of .2 s they lie (≤ versus >). This cutoff comes from the regular opening bound in [W03's deadline check](../theories/failed/regular-deadline.md). A short gap alone does not establish a regular type. A timeout lies on the long side. Report whether the score still improves within the unchanged opening class and when restricting to prior types represented on at least two training dates. These are selection diagnostics, not causal adjustments.

For a separate forecast define a fast continuation if the wait from issue to mark three is ≤.2 s, slow or missing otherwise. Ask whether this binary category agrees between b0 and b1. This class uses a future wait, excluding b1's first gap from the definition on calls reaching click two by issue. Keep timeouts under the same landmark convention. Re-estimate p0 and p on this target using the same prior T and opening bins and smoothing. Compare Brier scores as before. This tests early information about one later interval without needing a catalogue judgement on the target. It cannot establish the value of A's call.

Enumerate the 16 earlier and 128 training-by-later combinations in the main plan with each swappable date changed separately. These share nearly all their data. Report ranges, number of panels gaining and the effect of deleting each date from scoring. Check the effect of pooling individual cases instead of equal dates and excluding known shared wearers. Treat Brier results as descriptive. A predictive threshold here cannot rescue the original failure.
