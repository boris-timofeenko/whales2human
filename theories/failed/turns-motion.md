# T01 · Does the number of switches anticipate downward movement?

@unomat20b with OpenAI Codex · exploratory · 2026-12-22 ·
[Plan](../../experiments/turns-motion-plan.md) · [Replay](../../experiments/README.md#turns-and-motion)
· [Parent](../current/dive-intention.md)

**Insufficient paired coverage. Retire the single-wearer forecast here.**
In 82 paired windows on three dates, keeping the current speed gave
0.11048 m/s error, against 0.26294 with the switch count. The planned
minimum was five dates. On the wider single-tag panel, adding switches
raised error 0.78%. Neither result tells us what a coda means.

## What was observed

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Assayag,
Gero, Paradise and Diamant annotations of Dominica Sperm Whale Project
recordings, with the repository's [motion join](../../experiments/galapagos-ocean/extensions/dominica.py)
from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) and
[Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers).
Use the most annotated tag A per date. Four consecutive marks with two
local labels can have one (AABB), two (ABBA) or three (ABAB) switches.
Here letters stand for role labels, independent of which tags were worn.
Unlike [#1294](https://github.com/DenisSergeevitch/whales2human/pull/1294),
this predicts a movement measurement after the exchange.

At the fourth coda's end, predict the signed vertical speed sampled
before the first further mark 8–20 seconds later in the same excerpt.
The summary uses two median pressures five seconds apart, approximately
6 and 1 s before that later mark. Positive is down. In paired cases
predict the smaller signed speed, positive only when both descend.
Use both wearers' prior movement in the paired comparison. The rival
already has pace, role counts and the last role's wearer flag and
frequency. The [plan, first commit 5650b226f](../../experiments/turns-motion-plan.md)
specifies the ridge fit, exclusions, thresholds and two within-day
rotations. Only a broken reference to [#128](https://github.com/DenisSergeevitch/whales2human/pull/128)
was corrected in the plan after scoring.

This is conditional on future annotation. We have no measurement at
a fixed horizon for all opportunities. The exchange may overlap,
missed calls may change the order, and retrospective tag selection,
role credits and matching use full-file information. Future intervals,
delays and roles are absent from model features. The wearer's velocity
at the fourth start may already reflect the first three marks.

## Coverage

Of 3,933 marks on 23 tags and 14 dates, 3,185 are on the selected tags.
Exclude 14 onset ties, 157 missing focal assignments, 59 invalid motion
windows, 57 uncertain or double credits and 10 invalid interval records.
Of 2,747 raw four-mark windows, 447 break quality or gap rules, 652 have
the wrong role mix and 65 still have an earlier coda running. Of the
remaining 1,583, 219 lack a later mark in range and four lack a usable
first measurement. No inference of silence. The 1,360 windows share
891 later marks. May 12, 2016 contributes no eligible window.

The [#714](role-permutation.md) rule recovers 308 unique links across
all tag pairs and retains 279 with earlier lag support. Of 1,360 windows,
1,259 lack one linked second tag at mark four, then 19 lack a usable
later link on that tag and excerpt. The remaining 82 windows share 65
later measurements. On 31 March, the largest date, #714 documented
inconsistent role partitions. We never transport role numbers between
tags. Even a matching click pattern can be a mistaken association or a
different propagation path.

**Descriptive check after scoring.** In 37/82 windows neither wearer
gets credit for the fourth coda. In 41 of the 49 windows with both
speeds positive later, both were already positive at the fourth start.
The other eight windows lead to just seven distinct pairs of later marks
on two dates. A change of sign near zero need not be a dive. The two
wearers need not be the two callers or even the intended recipients.

## Errors by held-out day

Every date is reused. Fit on all other dates, then average the daily mean
absolute errors equally. Units are m/s. Carry copies the current speed
(or the minimum for pairs). Repeated windows are dependent.

| Panel | Date | Windows | Rival | Add switches | Carry |
| --- | --- | ---: | ---: | ---: | ---: |
| Pair | 2014-04-29 | 14 | .142270 | .135006 | .091361 |
| Pair | 2015-03-31 | 57 | .385009 | .389379 | .096184 |
| Pair | 2015-04-01 | 11 | .266962 | .264424 | .143885 |
| **Pair** | **3 dates** | **82** | **.264747** | **.262936** | **.110476** |
| Single | 2014-04-16 | 24 | .147083 | .146282 | .150213 |
| Single | 2014-04-24 | 24 | .123100 | .126030 | .067371 |
| Single | 2014-04-29 | 23 | .103289 | .103800 | .126759 |
| Single | 2015-03-02 | 585 | .117031 | .117444 | .115521 |
| Single | 2015-03-19 | 75 | .073565 | .073197 | .067299 |
| Single | 2015-03-26 | 249 | .067511 | .067464 | .064483 |
| Single | 2015-03-31 | 144 | .097655 | .097578 | .105197 |
| Single | 2015-04-01 | 39 | .137987 | .138254 | .116312 |
| Single | 2015-04-07 | 16 | .159820 | .165695 | .139585 |
| Single | 2015-04-10 | 95 | .091636 | .091488 | .083643 |
| Single | 2016-04-12 | 38 | .102544 | .105100 | .093306 |
| Single | 2016-04-24 | 30 | .141334 | .140899 | .113184 |
| Single | 2016-05-13 | 18 | .066090 | .066492 | .045496 |
| **Single** | **13 dates** | **1,360** | **.109896** | **.110748** | **.099105** |

The pair gain of 0.68% is below 2%, with two winning days and a
one-sided sign-flip tail of 3/8. Tightening all gaps to 1 ms rebuilds
the matches, so some previously ambiguous links qualify. On 76 windows
from the same three days, error rises from .281345 to .281761. Without
March 31 the main paired errors are .753826 vs .739548 on two days.
Only one date has both initial absolute speeds ≤.10 m/s (11 windows).

Single-tag switches win 6/13 dates, with a sign-flip tail of 7,591/8,192.
Omitting March 2 and refitting gives .111333 vs .111777. On 465 slow
windows over seven dates the comparison is .091125 vs .091299, with
carry at .073864. These tails describe daily differences. Overlapping
training folds and repeated animals limit inference.

| Panel | Zero | Rotate back | Rotate forward | Changed cue |
| --- | ---: | ---: | ---: | ---: |
| Pair | .630078 | .266583 | .269888 | 24/82 |
| Single | .713057 | .110279 | .110618 | 470/1,360 |

Rotations often preserve the switch count. The single-tag model loses
to both. Adding order increases absolute error in 725/1,360 single and
53/82 paired windows. On S19A rows 2193–2196 with paired row 2483, the
later minimum at rows 2201 and 2488 is .26457. The prediction changes
from .22265 to .20079. Conversely on 3555–3558 with row 3652 it changes
from .45423 to .41779 against .00272 on 3560 and 3654. The full replay
prints every prediction. A [second implementation](../../experiments/turns_motion_check.py)
recovered both eligibility lists, both tolerances and every main
prediction within 1e-8 on the same inputs.

## Next observation

Use simultaneous continuous pressure and audio from new encounters.
Define a sustained joint descent from an initially level period, score
at fixed times even if calling stops, and check pre-existing acceleration
and independent caller assignments. Require improvement over carrying
both current speeds. These data cannot distinguish a shared external
change from coordination, let alone establish a signal's meaning.
