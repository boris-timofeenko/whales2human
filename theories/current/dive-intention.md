# T01 · Does a whale signal an upcoming dive?

**Question.** When two animals are at similar stages of a surface interval, does one whale's fast five-click opening help predict the other one's departure?

[W02](../../discoveries/dive.md) tested the caller after it was already submerged. [F02](../failed/descent-command.md) shows why even a listener whose depth is nearly constant might already be turning. A useful next test needs observations before departure.

[F05](../failed/fast-listener.md) asked whether the listener would be at least 3 m deeper 20 seconds after click five. That happened in 0/9 fast and 2/28 slower cases. Both movements came from one date. The fast opening added no forecast benefit.

The [five-second pitch check](../failed/recipient-pitch.md) used the same development archive. One second after the first arrival it predicted the signed change in body angle over the next five seconds. Its 0.239° gain over history was below the planned 0.25° minimum. Holding the current angle constant did better. None of the lower endpoints began at or above horizontal and finished below it. A sustained departure test on independent paired tags remains open.

## What two tags showed

In the [paired descent check](paired-descent.md), all 28 windows with later
downward movement came from four excursions on one date. The potential
listener was already descending ten seconds before click one in each case.
Only six openings qualified for the onset test. No date had both speeds,
so there were **zero matched pairs**. The test still needs new encounters.

A [20-minute stay check](calf-stay.md) found the potential recipients
already 589 and 890 m deep in both cases where tempo beat their speed.
The 12 outcomes also matched a forecast from prior depth and speed.

## Can motion on other dates explain both speed errors?

[@aumkara's #1364](https://github.com/DenisSergeevitch/whales2human/pull/1364)
used [#211's rule](../failed/long-return.md) on the same
[12 recipient trips](../failed/paired-stay.md). Five trips from
other dates voted, chosen by the recipient's speed, depth, pitch
and time since its last shallow visit. The vote got 12/12, as did
the opening, against 10/12 for speed. Six recipient trips also
occur in #211. Every comparison excluded the recipient's whole date.

Both speed errors were deeper than the deepest example at 330 m.
At [line 2061](../../experiments/stay-witness.md#what-changed-when-we-removed-one-day)
the recipient was already rising. Removing March 2 changed four
votes for staying down to two. At line 1532 all five votes held
across the [possible clock shifts](../../experiments/stay-witness.md#missing-time-on-078c).
Neither opening has a matching mark on the second tag. On new dates
with verified arrivals, compare both tempos at similar depths and
stages of a dive. Check whether each training date can be left out
without changing the forecast.

## What the one-minute test added

In the [one-minute forecast](one-minute-departure.md), six shallow windows ended in just two 30 m crossings on one date. The wearer had already tilted down before the first click in all six. The forecast missed its target. All six eligible openings on the later primary tags were slow, and the one fast opening on the alternate tags had no departure.

The two studies share [one fast opening on 19 March 2015](one-minute-departure.md#a-fast-opening-on-two-tags), S01 rows 1350 and 1501. The [paired test](paired-descent.md) found no new descent in 30 s. The same wearer reached only 1.44 m in 60 s. These are two measurements of one encounter.

The [review index](dive-windows.md) compares 10 m and 30 m crossings on the same dives. The [available clips](annotation-coverage.md) cover none of the 70 ascents without a marked fifth click. Checking for missed calls requires continuous audio for the [blind review](../../experiments/recipient/README.md#blind-audit).

[T01 pitch cycles](../failed/pitch-cycles.md) tested ongoing movement. A fast opening failed to predict more regular pitch in a ten-second window. The separate date had no eligible fast opening.

[Switches over four codas](../failed/turns-motion.md) raised single-wearer
speed error. Three paired dates left joint motion unresolved. In 41 of
49 windows with both wearers moving down later, both already had positive
downward speed at the fourth start.

In the [five-click order test](../failed/depth-order.md), knowing which half of the opening was quicker worsened five-second depth forecasts relative to movement and the same sorted gaps. Both models gave the same up or down prediction in all 371 cases. Most movement was already underway. Seek comparable openings before a new tilt on independently identified pairs.

## Proposed test

- Find independently identifiable callers and listeners with synchronized clocks and movement records. Document the uncertainty in role and propagation time. Use an existing observational recording.
- At click five, compare openings under 500 ms with slower openings. Use a listener near the surface. Choose a measurable endpoint in advance, for example the onset of a sustained descent within 60 seconds that ultimately crosses 30 m. Fix the depth, duration, recovery and coverage rules before viewing the outcome.
- Make the first prediction from the listener's prior speed, pitch, depth, time near the surface and recent activity. Include the sender's motion and shared context where observable. Make a second prediction adding just the sound. Keep all dates and simultaneous recordings of one encounter together.
- Compare on unseen encounters using a specified score such as mean squared error of the predicted probabilities. Shift the cue within comparable behavior periods. Check for the same change *before* the cue and exclude movements already underway.

**What would change our minds?** If the acoustic model fails to improve on movement or the listener has started turning first, retain the simpler explanation. If it helps on independent encounters, show the unsuccessful cases and the strongest remaining common cause. A useful forecast would still leave intentional signaling open.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)

[Paired recording inventory and proposed endpoint](paired-data.md). The proposal is untested.
