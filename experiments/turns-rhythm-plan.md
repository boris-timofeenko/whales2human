# T01 · Does episode 5 have a distinctive repeated rhythm?

@unomat20b with OpenAI Codex. Exploratory extension of [the pressure
audit](../theories/current/turns-onset.md), based on 3f229bc67. The eight
traces, role sequences, case intervals and 129 movement labels have been
seen. No held-out encounters or inferential p-values. Freeze comparisons
before ranking rhythms. Keep all views of each date together.

* Case 5 is S19A 2174–2177 on sw090a, 2015-03-31. Show all counts, durations,
  pauses and the four intervals for each five-click series. Do not truncate
  the 19 clicks into a five. For the last three 5s distinguish the change
  of local role (2175 to 2176) from the repeat (2176 to 2177). Check
  previous five of the incoming role in the same REC within 60 s, if any,
  completed before 2175. Look for an existing rhythm. Inspect reciprocal
  tag matches and alternatives. No caller, hearing or imitation inference.
* Distance between five-click marks = mean absolute difference of the four
  corresponding gaps in ms. Primary score = mean of change and repeat
  distances. Smaller means a closer repeat across three marks. Also compare
  the shape alone by dividing each gap by total duration (percentage
  points), duration and signed inter-series pauses. Give the direction
  of the first two versus last two intervals and the strict published W03
  split-five criterion separately. For a structural control replace the
  middle mark with the last one in the ordering (1,3,2) and rescore.
* Start with the same 129 fourth matches, near-level net change <=1 m
  each in the preceding 5 s. A non-descent requires NEITHER wearer to
  reach +3 m at ANY 10 Hz point in the next 20 s relative to its own
  fourth end. Show the stricter subset where both stay within ±1 m.
  Exclude the entire REC on A of case 5, including case 6 and later views.
  Also report other-date and shallow (both initially <=10 m) support.
  Show how many have AABB, 19/5/5/5, and the final ABB with three 5s.
  Compare final 5/5/5 across all orders as a looser diagnostic, reporting
  overlap and the same-order restriction. Repeat with 1 ms matching.
* To get more control recordings, independently enumerate three consecutive
  valid 5s in a single REC, starts <=10 s apart and no overlaps, with the
  last completed before any further start. Require ABB for like order.
  Keep one primary tag per date as in T01. For paired controls require the
  same unique supported last match on another tag, both near level and
  both below the excursion threshold. Separately tabulate single-wearer
  controls across the 14 original dates, only requiring the primary
  wearer's pressure. No second-wearer conclusions there. For 12.5 Hz
  sample the latest observation on the 10 Hz grid. Omit unavailable
  traces and report exclusions. Exclude case REC throughout.
* Count as a counterexample any equally or more similar ABB triplet
  under the same measurement scope. Report numbers by day and REC,
  separate overlapping examples, nearest examples and both distances.
  A closer single-wearer control challenges acoustic specificity only.
  No eligible ABB controls means the matched comparison is unresolved.
  One selected descent cannot validate a forecast even if it ranks first.
  Recheck from decimal times, another pressure reader and independent
  distances. Use the same S19A release, S06 v2 hashes and S82R join.
  Keep detailed traces outside Git. Replay with Python 3.11+ and
  experiments/turns_rhythm.py using the external data directory.

## Secondary distance added after inspecting the paired results

Within-triplet precision alone does not say whether another sequence
has the specific rhythm of 2175–2177. After seeing the paired panel
(including overlaps at 2146 and 2215) but before scoring expanded
single-wearer controls, add direct comparison of all 12 corresponding
intervals against the case, in ms and duration-normalized percentage
points. Report both, with no cutoff. Keep time between series separate.
Flag whether the next start interrupts the third series. Show nearest
controls in each panel and check the same-day counterexamples explicitly.
