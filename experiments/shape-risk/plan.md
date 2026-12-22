# Can a new warning from A beat B's own previous timing?

First public plan · @astandrik with OpenAI Codex · 22 December 2026

**Exploratory.** We had already scored these data locally. This revision records
the search order and the known results before the public replay. No encounter
is reserved. This is a follow-up to [#1301](../../theories/failed/risk-availability.md)
and [#1305](../../theories/failed/mismatch-risk.md).

## Question and unit

A coda is a series of clicks. P is the last earlier coda of the returning
local role B. The immediately preceding coda A has another role. At B's
second mark predict the probability that the interval to B3 will miss
the [#88](../third-click-plan.md) forecast by **more than 30 ms**.
Score a marked B3 within 15–600 ms. B has already begun. The strongest
alternative to information from A is persistence of B's own interval ratio.

Keep the [#156](../risk-plan.md) event and the [#932](../risk-bound-plan.md)
baseline p. Use 15 neighbours from other dates for the median forecast
and their fraction outside its 30 ms band. Use the same exclusions,
roles, prior rhythm, start lags, activity and possible-copy screen.
Use no future marks to decide eligibility. Retain the baseline when
an extra cue cannot be issued. No inference of identity, propagation,
hearing, silence or movement.

## Inputs and decisions

- [S01](../../SOURCES.md#s01-dominica-dialogues) only for learning. Keep
  #1301's seven earlier dates, 509 cases. Omit the test date from both
  training stages and each training query's date from its neighbours.
  Freeze on all seven before evaluating later annotations.
- Primary S01 set, 133 decisions on 2015-04-01, 04-07, 04-10 and
  2016-04-24, 05-12, 05-13, on sw091b, sw097a, sw100b, sw115b,
  sw133b, sw134a. Report all eight single-view choices on 091, 100
  and 133. A lost day fails the six-day requirement. Never pool views.
- Separately apply the frozen rule to [S19A](../../SOURCES.md#s19a-retagged-deployment)
  sw103a on 2016-04-12 and [S04](../../SOURCES.md#s04-may-recordings)
  on 2018-05-20 and 05-23, as in #346 and #804. Repeat with the
  alternate May tag and with focal B only. Exclude S05. Three dates
  remain below the four-date transfer requirement.
- Average squared probability loss within day and equally over days.
  Keep #932's .005 gain, majority, constant, rotation and positive
  gain after any one day is removed. Also check ≥.005 **each day**.
  To credit the extra cue, compare with the same rule without it,
  with peer substitutions, and with rotations within REC and ordered
  roles. Check where the result reverses. Report failures and ties.

## What was known and what remains to check

1. Moving #1301's step 10% toward #1305's opening mismatch made loss
   worse. Passing a rhythm change through conditional miss risks saved
   .001730. No common convex mixture of the first 42 forecast columns
   could clear .005 every day, even with outcomes known.
2. A later control carried the second-to-first interval ratio of P to
   B's current opening. If this projected interval misses the median
   by more than 30 ms, set C to one, otherwise zero. Blending one C
   with five parts p saved .018909 and cleared .005 each day.
3. After seeing that result, combine the ratio with #1301's downward
   step, suppressing the step for a ≥1.25 opening mismatch in #1305.
   This saved .019921 but differed from the P control only three times.
   One view change or a hypothetical 552 µs adjustment to a B3 can
   break the daily result. On 106 other cases no probability changed
   relative to the P control.
4. For this submission, independently check the public replay against
   the prior row-level calculations. As an additional falsifier, with
   no refitting, substitute the next older B opening for P in C alone.
   Require its third mark before A1 with the same 100 ms lead, unique
   start and valid first two gaps in the same REC within 20 s of B1.
   Fall back to p for both P-only controls when that older opening is
   unavailable. Report the common rows and the full 133. If the older
   opening does as well, do not attribute a benefit to recency.

The goal is to test whether A adds a dependable warning once this
stronger comparison is available. A numerical crossing alone cannot
establish that. Confirmation needs new dates with independent source
localization and third-click decisions blind to the proposed cue.
