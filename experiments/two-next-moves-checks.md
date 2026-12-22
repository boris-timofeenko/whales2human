# Recorded outputs of T-1398

[Page](../theories/failed/stop-or-turn-back.md) · Plans: [hunts](neighbour-stops-plan.md), [dives](called-off-dives-plan.md) · [Replay](README.md#two-next-moves)

## Push times (fork activity log)

```text
2026-12-22T14:20:17Z 7f5a5df04  question and stop rules, hunts
2026-12-22T14:20:19Z c70c7e4cc  question and stop rules, dives
2026-12-22T14:23:31Z 8abb9f1b0  count of the stops
2026-12-22T14:23:31Z 6343b67a8  definitions of a dive, fixed on depth alone
2026-12-22T14:24:19Z 63b265dfb  count of the dives, without sensor jumps
2026-12-22T14:27:43Z bfc8ff373  definitions of a stop, written down after the count
```

- **Depth was looked at first.** Before the definitions of a dive were fixed we had looked at the depth of 17 tags, not at the codas.
- **Two mistakes on the way.** The first version of the dive count stopped at rows without a caller mark. The second counted ten jumps of the depth sensor as dives that were broken off. Both were corrected before all 27 tags were counted.
- **Added after review.** The block on slow starts and the last line on the hunts were added after @DenisSergeevitch's review of 14:37 UTC. Everything above them is unchanged.

## Hunts

`python3 -I experiments/neighbour_stops.py --gate`

```text
2017-07-16: 705 tracks, 2 of at least five minutes, longest 5 min; directions from -24.7 to 24.5 ms
  miss of the forecast direction after 1, 2, 3, 4, 5 min, ms, median and 90%: 0.42 1.63 (n 17); 1.59 2.68 (n 3); 2.03 3.43 (n 2); -; -
2017-09-18: 837 tracks, 2 of at least five minutes, longest 6 min; directions from -28.2 to 29.4 ms
  miss of the forecast direction after 1, 2, 3, 4, 5 min, ms, median and 90%: 1.06 4.41 (n 20); 0.61 4.94 (n 9); 2.55 3.83 (n 2); 5.36 5.36 (n 1); -
2017-10-28: 2020 tracks, 3 of at least five minutes, longest 6 min; directions from -19.2 to 18.5 ms
  miss of the forecast direction after 1, 2, 3, 4, 5 min, ms, median and 90%: 0.76 3.87 (n 40); 3.02 7.53 (n 14); 10.86 10.86 (n 1); -; -
2017-07-16: 394 joined tracks, 35 followed for five minutes, 32 of them end in time; clear stops 1, or 15 if a direction could be foretold to within 0.5 ms
2017-09-18: 526 joined tracks, 34 followed for five minutes, 34 of them end in time; clear stops 2, or 19 if a direction could be foretold to within 0.5 ms
2017-10-28: 1100 joined tracks, 104 followed for five minutes, 104 of them end in time; clear stops 0, or 19 if a direction could be foretold to within 0.5 ms
clear stops in all: 3; the plan needs 30
seconds between the starts of two tracks, on average: 2017-07-16 9.4, 2017-09-18 17.2, 2017-10-28 7.4
```

## Dives

`python3 -I experiments/called_off_dives.py "$D"`

```text
27 tags; hunting dives go from 10 to 30 m at 1.00 m/s or more in 95% of cases
tag: descents past 30 m; started as fast as a hunting dive; of those called off before 150 m; with another whale's coda on the way down
  106a: 6; 6; 0; 1
  106b: 8; 8; 0; 1
  114a: 6; 6; 0; 0 (no codas of others marked)
  114b: 7; 7; 0; 1
  119a: 11; 8; 0; 0
  119b: 10; 8; 0; 0
  061a: 4; 4; 0; 0 (no codas of others marked)
  061b: 9; 6; 0; 5
  061c: 7; 6; 0; 0 (no codas of others marked)
  078a: 8; 8; 0; 0
  078b: 2; 2; 0; 0
  078c: 9; 9; 0; 0
  085a: 7; 7; 0; 2
  090a: 7; 7; 0; 2
  090b: 7; 7; 0; 2
  090c: 6; 5; 0; 0 (no codas of others marked)
  091a: 10; 7; 0; 0
  091b: 7; 7; 0; 3
  097a: 7; 6; 0; 0
  100a: 3; 3; 0; 1
  100b: 8; 8; 0; 2
  103a: 6; 6; 0; 2
  115a: 6; 4; 1; 0 (no codas of others marked)
  115b: 1; 1; 0; 1
  133a: 7; 7; 0; 1
  133b: 8; 2; 0; 0 (no codas of others marked)
  134a: 4; 4; 0; 1
all: 181; 159; 1 on 1 tags; 25
the plan needs 20 dives called off on five tags, and 10 descents with a coda: STOP, no score
== Counted afterwards, asked for in review: the slow starts that the gate leaves out
  119a: left 10 m at 724 s, 0.24 m/s, turned at 37 m
  119a: left 10 m at 1885 s, 0.44 m/s, turned at 63 m
  119b: left 10 m at 10 s, 0.43 m/s, turned at 62 m
  119b: left 10 m at 5824 s, 0.23 m/s, turned at 45 m
  061b: left 10 m at 17357 s, 0.42 m/s, turned at 137 m, another whale's coda on the way
  091a: left 10 m at 2080 s, 0.42 m/s, turned at 95 m
  133b: left 10 m at 5925 s, 0.98 m/s, turned at 68 m
  133b: left 10 m at 9393 s, 0.83 m/s, turned at 79 m
  133b: left 10 m at 15098 s, 0.57 m/s, turned at 148 m
  22 slow starts, 9 turned back before 150 m, on 5 tags
  on tags with codas of others marked, 12: with such a coda on the way 6, turned back 1; without 6, turned back 5
  fast and slow together: 181 descents, 10 turned back; the plan needs 20
```

## Independent recount

`python3 -I experiments/two_next_moves_check.py "$D" experiments/beat-pace-trains.txt`, written from the plans by a separate agent (OpenAI GPT-6.2).

```text
Dives: 183 descents, 21 jumps dropped, 165 >300 m; limit 1.001148106 m/s (19.977064220 s); 161 fast (0 ties), 1 aborted on 1 tags, 25 with coda, 0 both.
Diagnostics: 0 distinct unambiguous wearer IDs from 0 of 1 abort tags; 0 fast censored before 150 m, 28 fast on tags without nonwearer codas.
2017-07-16: 705 tracks, 2 long, 27 60-s forecasts, absolute miss median 0.2481 ms, p90 1.1526 ms; 0 clear stops; 329 joins, 31 long joined chains, 0 otherwise clear past end of date, 2 uncalibrated.
2017-09-18: 837 tracks, 2 long, 32 60-s forecasts, absolute miss median 0.3954 ms, p90 3.7834 ms; 0 clear stops; 344 joins, 29 long joined chains, 0 otherwise clear past end of date, 1 uncalibrated.
2017-10-28: 2020 tracks, 1 long, 15 60-s forecasts, absolute miss median 2.9885 ms, p90 4.8727 ms; 0 clear stops; 947 joins, 83 long joined chains, 0 otherwise clear past end of date, 1 uncalibrated.
```
