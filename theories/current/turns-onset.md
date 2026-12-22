# T01 · Two qualifying windows share one descent

@unomat20b with OpenAI Codex · exploratory · same recordings as
[the original forecast](../failed/turns-motion.md).
[Plan](../../experiments/turns-onset-plan.md) at be12d5a30, expanded at
2d5b29151 after inspecting the row labels and before reading pressure outcomes.
[Reproduction](../../experiments/README.md#turns-and-continuous-depth).

**Two of eight** apparent sign changes pass a fixed 20 s displacement
screen. They share three codas in a single March 31, 2015 sequence.
Neither pair of threshold crossings was within two seconds. That is a
comparison of displacement times, not an estimate of decision times.

## From timing marks to depth

The [earlier study](../failed/turns-motion.md) compares five-second speed
ending one second before the fourth onset with the same measure before
another mark 8–20 s after the fourth end. Both speeds were positive later
in 49/82 windows and both were already positive in 41 of the 49. In each
remaining window exactly one wearer was already moving down by this sign
test. These eight windows have seven distinct future pairs, five groups of
intersecting ±20 s plots and only two dates. Even separate groups can be
the same descent.

We kept the earlier paired labels, then removed both requirements for a
future mark to get a broader panel. Of 1,583 complete four-coda histories,
129 had a unique usable second view at the fourth start under the original
offline rule. Of these, 82 had the original follow-up and 47 did not.
No continuous window on these 129 was lost. All views are development data.
There is no training or reserved test set.

Use each tag's own matched fourth end as zero, floored to a tenth of a
second. Take trailing five-sample depth medians at 10 Hz. Check release
cutoffs, bounds and finite samples. The original depths and speeds at
the fourth and available follow-up marks agree to rounding. Require
absolute net depth change at most 1 m per wearer over the preceding five
seconds and at least 3 m gain per wearer from zero to +20 s. The former
allows movement within the interval. The latter follows the displacement
scale in [F05](../failed/fast-listener.md). Neither imposes a surface
start. Positive values are down. A/B in the code column are local roles
on the first tag, renamed by order of appearance. The two numbers in a
cell are in tag order, unrelated to the letter names.

| Group | S19A fourth / peer | Code | Future pair | −5 to 0 s, m | 0 to 20 s, m | First three rising steps, start s | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3555 / 3649 | AABB | 3557 / 3651 | −0.47, 0.91 | 1.02, 3.64 | −20, −20 | First short |
| 1 | 3556 / 3650 | ABBB | 3557 / 3651 | 0.04, 1.12 | 1.65, 2.41 | −20, −20 | Prior motion, both short |
| 2 | 2049 / 2334 | ABBB | 2053 / 2338 | 0.26, −0.09 | 2.88, 1.66 | −16, −7 | Both short |
| 3 | 2129 / 2414 | ABBB | 2131 / 2416 | 0.32, −0.74 | 0.89, −1.67 | −4, −18 | Second ends shallower |
| 4 | 2177 / 2464 | AABB | 2181 / 2468 | 0.21, 0.08 | 3.23, 5.47 | −7, −17 | Cross at 19.3, 13.1 s |
| 4 | 2178 / 2465 | ABBB | 2184 / 2471 | 0.36, 0.22 | 4.16, 6.94 | −12, −10 | Cross at 15.5, 9.1 s |
| 5 | 2195 / 2482 | ABBB | 2199 / 2486 | 1.90, 0.31 | 5.24, 5.24 | −20, −20 | Prior motion |
| 5 | 2196 / 2483 | AAAB | 2201 / 2488 | 1.71, 0.84 | 5.08, 4.73 | −20, −20 | Prior motion |

The run column starts the search at −20 s. Short rises in depth appear
before zero in every case. They need not be sustained. Row 2129 is a
counterexample to treating two positive short-term speeds as a departure.

## One sequence in detail

The fourth ends at 2177 and 2178 differ by 4.908 s on sw090a. The first
history has click counts 19, 5, 5, 5. Its gaps from final click to next
start are 1.786, 0.206 and 3.874 s. The second has four five-click marks,
with gaps 0.206, 3.874 and 3.931 s. Neither order nor click counts
uniquely describe the descent. In particular, row 2179 starts and ends
inside 2178. The original rule orders by starts and thus misses this
additional mark in the four positions. Absence of other annotations would
not prove silence.

**After looking at the traces**, we extended 2177 to 55 seconds. Both
depths increase on every one-second step from +3 to +44 s. By +3 s the
next annotated series on A (2178, start +3.931 s) has yet to start.
The later window therefore includes ongoing movement. Rows 2195 and
2196 end about 52 and 53 seconds after 2177, with the first wearer still
descending. No new encounter is implied. The timing cannot establish
a direct acoustic arrival, source identity or intent.

## Denominators and controls

| Date · tags in order | Original pairs | Selected | Additional | All near level | Pass | Prior 20 s pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119a/b | 14 | 2 | 5 | 13 | 0 | 0 |
| 2015-03-31 · 090a/b | 57 | 6 | 30 | 32 | 2 | 1 |
| 2015-04-01 · 091b/a | 11 | 0 | 12 | 0 | 0 | 0 |
| Total | 82 | 8 | 47 | 45 | 2 | 1 |

Of the selected eight, five met the prior condition, four met the later
condition and two met both. No other original window (0/74) or additional
window (0/47) met both. The time-shifted comparison checks −25 to −20 s
then −20 to zero. Its sole hit, 2187, is another view of the same descent.
Removing March 31 leaves no passes. Requiring 1 ms interval matches
instead of 2 ms rebuilds the panel (122 histories, 76 original-style
pairs, seven selected). Only 2177 still passes. Moving the second tag's
anchor by ±0.1 s changes no final decision. The earlier shift changes the
prior condition at 2207. This sensitivity range cannot bound clock errors.

**Post-hoc order comparison.** Among the 33 original windows with at least
one nonpositive prior speed, eight of 14 with one switch and zero of 19
with more switches reached two positive speeds. For balanced roles the
counts are 2/5 vs 0/12. For a 3+1 mix they are 6/9 vs 0/7.
With exactly one already positive they are 8/9 vs 0/3. Both nonpositive
gives zero successes in 21 windows. Many comparisons involve different
movement states. Using continuous depth among the 45 near-level histories
gives 2/15, 0/18 and 0/12 for one, two and three switches. Both hits
come from one overlapping pair. No independent replication or significance
test is warranted. The earlier single-wearer forecast still failed.

## Sources and next test

Dominica Sperm Whale Project recordings. Assayag, Gero, Paradise and
Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) for times,
intervals, credits and local roles, pinned by the original script. No
separate dataset terms identified. Link only. Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0, supplied
the six pressure records, reduced to medians, net changes and crossings.
The project context and date join also reuse Diamant et al.
[S82R](../../SOURCES.md#s82r-recording-identifiers). The scripts check
all nine files and use two different MAT readers and event selections.
This checks computation on the same recordings.

The match requires reciprocal uniqueness, a prior consistent lag, and
uses the whole catalogue. The two tags could hear the same source by
different paths. Caller labels disagree under some cross-tag assignments
on March 31 ([#714](../failed/role-permutation.md)). No independent
direct-path or wearer assignment was made here. A common activity change
or movement already underway can explain the observation.

On independent encounters with synchronized pressure and audio, fix
the cue before scoring and require independent caller and arrival checks.
Compare one versus multiple switches within prior movement, posture,
pace, depth and role mix. Count each descent once, keep whole dates
together, include non-departures and assess the same displacement before
and after the cue. A failure to improve over prior movement or an onset
before cue arrival weighs against a readiness interpretation.
