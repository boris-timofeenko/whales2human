# Does the longer of two codas predict which role calls longer next?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory after selection

## Seen before this plan

In question 37 of 50 we selected four successive local role marks
A B A B, all with the same click count, disjoint blocks of rows.
A tie is within 2 ms. This uses future roles and sizes. On the familiar
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue table there were
165 blocks, five with a tie and 145/160 keeping the same longer role.
With earlier same-size medians available this gave 117/127 vs 89/127.
[S04](../SOURCES.md#s04-may-recordings) gave 8/10 after one tied
exclusion, 4/6 vs 3/6 with medians. Swapping final pairs within
recordings without matching roles or size yielded 94.27% vs 51.53%
over 1,605 S01 combinations, 50% vs 66.67% on 12 S04 combinations.

After looking, require both early calls to end before or at the
third start. S01 gave 128/141, 104/112 vs 79/112 by earlier medians
and 93/112 by last examples. With other final pairs in the same
recording, same ordered roles and length, 92.78% vs expected 70.76%
on 97 eligible blocks. S04 gave 5/6, 3/4 vs 2/4 median and 3/4 last,
two thirds each on three exchangeable cases. With no overlapping
calls anywhere in the block, S01 22/29 and S04 2/2. Dropping sw061
left 100/112 on S01 under original selection. Preserve these screens.
They do not test a forecast made before the last two starts.

## New check before its scores

Reuse those sources and inputs, separately. Unlike [#697](https://github.com/DenisSergeevitch/whales2human/pull/697)
on one role's opening, we compare two whole durations. Earlier
duration rank may capture local style or simply the selection of a
future alternation with known length. Test whether rank persists
without requiring the next calls to alternate or have any given size.

Verify S01 dialogue and all 27 S04 launch worksheets by hash. In S01
take REC as the sequence, in May take first worksheet per file, local
role from column two. Use sums of intervals and onset order. Break
sequences at disputed copies on different recorders of the same
day and click count within 2 ms on each gap. Retrospective filters
and annotation boundaries make this a table test only. No evidence
of independent whales, direct arrivals, hearing or reaction.

Use the first two starts of each disjoint block of six rows. Require
distinct roles, equal click counts, positive intervals, lengths
differing by more than 2 ms. At completion of both require no further
start yet. Predict the same longer role among the next calls of each
role within four further starts, in any order, admitting changed click
counts and other roles. Count unavailable outcomes and incomplete tails
separately. Ties count half. Show changed lengths separately.
Compare on shared cases against the latest and median earlier durations
of each role of the initial size, ending by the first start. Award
half for an undecided baseline. Average accuracy within date and weight
dates equally. Require ten matched forecasts on two dates per source.
Retire a claim of transfer if it ties or loses to either control or
half on a supported source. If coverage fails and there is no supported
loss, leave it open. Show date omissions and individual failures.
Check rank counts with separate code. No setting changes after these scores.
