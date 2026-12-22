# T02 · Predict the second entry before either voice starts

**Separate rhythms helped on the later Dominica dates. A common
period did not improve the overall forecast.** On 1,107 decisions
including 121 rapid switches, separate clocks reduced probability
error by 7.43% against pooled activity. With both clocks already
available, adding a shared period made the error 0.011% higher.
On two May 2018 dates even the first gain did not carry over.

@artkruglov with OpenAI Codex · [#1390](https://github.com/DenisSergeevitch/whales2human/pull/1390)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan before fitting](https://github.com/artkruglov/whales2human/blob/6da8bb81a19ac912970deaf91a18274887c4d71e/experiments/before-both-plan.md)
· [Additional checks](../../experiments/before-both-checks.md)
· [Commands and methods](../../experiments/README.md#before-either-voice-starts)

## Can we predict an exchange without waiting for a cue?

A coda is a short series of clicks. [#737](../current/wearer-join.md)
asked about the second after another series began. [#1099](last-round.md)
found that the previous round did little to explain the joining
excess. [#413](return-history.md) allowed a peak near a role's own
period. [#1375](https://github.com/DenisSergeevitch/whales2human/pull/1375)
had only seven possible switches on two tags. Here we use timing
on one recorder and issue a forecast **before both series**, including
when no exchange follows.

Every whole second, look back 15 seconds. Require exactly two
local labels with at least two starts each. X is the last role to
start and Y the other. The next series must start 0.25 to under
1.25 seconds ahead, followed by the other role 0.05 to under one
second later. Predict X then Y or Y then X and the half-second
bin of the **second** start, measured from the forecast. Four bins
begin at +0.25 s. All other outcomes, including earlier starts and
repeated labels, get their own ninth class.

All models know the training frequencies of those outcomes.
Activity adds the recent rate and spacing of all starts. Separate
clocks also use each role's history to project its own next start.
The common model adds projections using the mean of both estimated
periods, retaining each role's own last start. The fixed control
instead averages each period with a typical training period, 4.399 s.
It checks whether simply smoothing a noisy estimate can help.

## What did a forecast look like?

On 7 April 2015 at 543.0 s in sw097a001_524 the last two starts
of local role 1 were 5.2991 s apart. Its latest start was already
4.3161 s ago. The separate model assigned 59.9% to any qualifying
switch. Its most likely switch class, with 16.2% probability, was
role 2 then role 1, the second starting 0.75 to under 1.25 s ahead.
The two starts came **0.7869 and 0.9125 s** after the forecast
([S19A](../../SOURCES.md#s19a-retagged-deployment), lines 2848–2849
including the header). The model had no access to the first start.

- **False alarm.** At 9658.0 s in sw100a002_9639 the model assigned
  63.4% to a switch. There was no marked start in the scoring window.
- **Right order, wrong time.** At 5967.0 s in sw133b001_5956 it
  predicted the same bin as in the successful example. The second
  start came 1.7751 s later (lines 3804–3805). These are local
  labels only. The focal field is missing here.

## How often was it useful?

Train on seven earlier dates and freeze the fit. Score the next seven
by averaging each date's mean squared probability error across dates.
Sum over all nine outcomes per forecast. Lower is better. The timing
column asks a narrower question on actual switches only, summing over
orders and normalizing the four time probabilities. It cannot penalize
a false alarm. Counts instead pool the individual scored ticks.

| Model | Overall | Timing given a switch | Alarms | False | Switch caught | Also right order | Also right time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Training frequencies | .202929 | .662372 | 0 | 0 | 0 | 0 | 0 |
| Activity | .185777 | .656882 | 124 | 78 | 46 | 32 | 13 |
| Separate | .171980 | .610420 | 134 | 71 | 63 | 48 | 26 |
| Fixed control | .171768 | .607685 | 134 | 71 | 63 | 48 | 25 |
| Common | .171999 | .606777 | 135 | 73 | 62 | 47 | 24 |

Each alarm requires the probability of any switch to exceed the
model's training 90th percentile. Then choose its highest probability
switch class. Of 134 separate-clock alarms only 26 got both order and
bin right (19.4%). The model missed 58 of 121 switches outright. At
the same budget of 124 top alarms, a post hoc comparison, activity
got 13 exactly right, separate 25, fixed 25 and common 22.

Even when told a switch will occur, the separate model's most likely
time bin alone was right on 59/121 vs 58 for activity and 57 for
training frequencies. Its most likely order alone was right on 91
vs 94 for activity. The probability gains do not imply reliable
identification of the next speaker.

| Later date | Ticks | Switches | Activity | Separate | Common | Separate alarms / caught / exact |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 276 | 40 | 0.242117 | 0.218519 | 0.217291 | 29 / 17 / 11 |
| 2015-04-07 | 46 | 7 | 0.238002 | 0.190790 | 0.190150 | 9 / 6 / 3 |
| 2015-04-10 | 276 | 28 | 0.175118 | 0.166297 | 0.166263 | 34 / 15 / 6 |
| 2016-04-12 | 130 | 11 | 0.145150 | 0.137877 | 0.136546 | 16 / 7 / 1 |
| 2016-04-24 | 61 | 5 | 0.153179 | 0.141834 | 0.143121 | 6 / 3 / 2 |
| 2016-05-12 | 259 | 24 | 0.160378 | 0.153565 | 0.154489 | 35 / 14 / 3 |
| 2016-05-13 | 59 | 6 | 0.186499 | 0.194977 | 0.196134 | 5 / 1 / 0 |

The separate model improved overall loss on six dates and timing
loss on five. Removing any one date left an overall gain of .008229
to .017510 and conditional gain of .021912 to .064150. The common
model slightly improved conditional timing, but won overall on only
four dates, missed the planned 1% improvement and lost to the fixed
control. Deleting a date gave a change from .000244 worse to .000192
better. In 63 of 999 cyclic shifts within excerpt and ordered prior
roles the common update did at least as well (required fewer than
50). Rotating an update on a fitted model is a timing check, with
no guarantee of exchangeability.

## How much depends on the sample?

Use all 3,933 [Assayag et al. and DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
marks in 235 sections. Among 16,852 ticks, 10,295 lacked exactly two
roles, 2,191 lacked past intervals and 105 had tied prior starts.
Issue 4,261 forecasts. For scoring, 160 lack follow-up and 67 fail
quality checks. This leaves 2,927 early ticks (288 switches) and
1,107 later ticks on ten tags in 44 sections. Only starts and
their local labels enter the forecast. The supplied labels themselves
can depend on later evidence.

| Earlier date held out | Ticks | Switches | Activity | Separate | Common |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 185 | 14 | 0.142105 | 0.130822 | 0.131124 |
| 2014-04-24 | 62 | 4 | 0.113895 | 0.101022 | 0.099779 |
| 2014-04-29 | 86 | 5 | 0.114563 | 0.105355 | 0.104673 |
| 2015-03-02 | 1213 | 123 | 0.180346 | 0.169808 | 0.169441 |
| 2015-03-19 | 173 | 8 | 0.087262 | 0.091320 | 0.091384 |
| 2015-03-26 | 562 | 71 | 0.220767 | 0.212613 | 0.213236 |
| 2015-03-31 | 646 | 63 | 0.166393 | 0.151010 | 0.150919 |

Date averages on those folds were .146476, .137421 and .137222.
All recordings have been studied before. Individuals recur across
dates. Each positive tick has a different second row in the later
table, yet 29 of 121 second rows have a possible cross-tag copy
(equal count and every gap within 2 ms on another same-day tag).
There are 26 such first rows. Some matches may be chance. No row
counts as an independent encounter.

| Same frozen fit | Ticks | Switches | Activity | Separate | Common |
| --- | ---: | ---: | ---: | ---: | ---: |
| Half-second grid shift | 1,105 | 119 | .182527 | .169808 | .169708 |
| Strict labels and click separation | 480 | 49 | .161361 | .135304 | .134835 |
| First eligible tag name per date | 526 | 62 | .204129 | .185575 | .185254 |
| [S01](../../SOURCES.md#s01-dominica-dialogues) later | 980 | 111 | .193412 | .178780 | .179043 |
| [S81A](../../SOURCES.md#s81a-april-annotations) later | 1,107 | 121 | .185777 | .171980 | .171999 |
| [S04](../../SOURCES.md#s04-may-recordings) May 2018 | 708 | 55 | .130206 | .132270 | .131901 |
| May without two disputed excerpts | 573 | 50 | .140638 | .142031 | .141976 |

S01 and S81A reuse encounters. In S04, a switch is between focal
and nonfocal marks. Several other whales can share that second
label. Of 30 clips, omit three repeated views (89 rows). Among
3,465 ticks on 27 clips, 856 had missing prior labels, 1,557 had
the wrong number of roles and 333 lacked repeat history. Of 719
issued, 11 lacked follow-up. On 20 May, 45 switches in 484 ticks,
activity scored .170220 vs .170323 for separate clocks. On 23 May,
10 in 224, .090193 vs .094217. This is a different annotation task
and a failed transfer of the overall gain.

## Could recent activity alone explain the improvement?

**Post hoc checks on the same recordings.** Give activity the two
roles' ages, counts and repeat flag (.186125), then add their raw
periods (.186093). Let the effect of age vary across seven bands
and by proposed time (.183834). Adding role-specific peaks still
lowered that error to .171409, with gains on all seven dates. The
common addition again raised it (.171499). Removing the largest
early date, 2 March, from training gave .186139, .172641 and
.172637 for activity, separate and common. Requiring at least a
second since the previous start left 777 ticks with all 121
switches and errors .265421, .245676 and .245672.

**One second earlier.** Refit with the first start required 1.25
to under 2.25 s ahead. On 1,075 later ticks including 121 switches,
activity scored .202672 vs .183519 for separate clocks (.183289
common). Separate clocks got 20 exact hits in 118 alarms, 66 false.
On the 1,040 target windows available at both issue times with
the same two prior roles, 120 switches remained. Separate clocks
got 20 exact hits in 117 alarms vs 26 in 133 issued later.
This subset requires future eligibility. In May the extra-lead
comparison had 53 switches in 702 ticks, .130685 vs .130063.

## Coverage outside the scored sets

The [Remote sheets, S62R](../../SOURCES.md#s62r-remote-codas) have
1,184 anonymous rows across 33 clips. The [WhAM archive, S07](../../SOURCES.md#s07-wham-clips)
has 1,501 short clips, the longest 5.481 s. Neither supplies two
persistent labels on a suitable clock. The launch tables
[Pacific, S02](../../SOURCES.md#s02-pacific-codas),
[Galápagos, S03](../../SOURCES.md#s03-galapagos-codas) and S01
DominicaCodas lack the required within-dialogue start times.
The [S05 segment-number correction](third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test)
also rules out reading those numbers as speakers. No assignment from
rhythm or loudness was used to fill missing identities.

## What can this establish?

Retire this specific common-period update on these recordings.
The timing of each role carried advance information on the later
Dominica dates. Local labels, overlapping series, missed starts,
echoes and uncertain sound paths prevent assigning a decision to
two identified animals. Missing marks cannot establish silence.
The test neither requires nor rules out other kinds of coordination.

Next, score the frozen models on new continuous paired recordings.
Locate callers independently of timing, verify tag attachment and
record both successes and empty windows. The most informative cases
are those where each animal's own period and a proposed shared period
place the second entry in different bins.
