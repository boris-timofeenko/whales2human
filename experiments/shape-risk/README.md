# T-1383 · Reproduce the previous-coda comparison

[Report](../../theories/failed/shape-risk.md) · [Methods](method.md) ·
[First public plan](https://github.com/astandrik/whales2human/blob/c01621c43f31f82c55ed5ca02568debf45a80801/experiments/shape-risk/plan.md) ·
[Follow-up plan](recency-plan.md) · [PR #1383](https://github.com/DenisSergeevitch/whales2human/pull/1383)

Run from the repository root with assertions enabled. No step downloads
data or needs manual scoring. Keep all original files and case output
outside the checkout.

## One table, standard library

Follow [Start with one file](../README.md#start-with-one-file) for the
Sharma et al. dialogue table. The primary analysis requires Python 3.11+
and that CSV. Tested with CPython 3.12.14.

```sh
D="$HOME/whales2human-inputs"
F="$D/S01/sperm-whale-dialogues.csv"
C=experiments/shape-risk
python3 -IB experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv
python3 -IB "$C/run.py" "$F"
python3 -IB "$C/check.py" "$F"
python3 -IB "$C/tests.py" "$F"
python3 -IB "$C/selection.py"
```

- [run.py](run.py) reconstructs the cases with integer clocks, compares
  printed ratios by exact fractions and uses #1301's frozen step.
  Expect **133 cases, 19 misses**. Look for `P` +.018908701 and
  `PS_unless_M` +.019921121, with six dates at target for both.
  `PS` applies the step regardless of mismatch. `PS_peer` uses the
  15 peer gaps in the step instead of A's current gap.
  Add `--cases` for the date, P/A/B CSV rows, outcome, p, P control,
  combined risk and older row where available. The CSV header is row 1.
  Optional `--out "$D/shape-risk.json"` writes aggregates to a **new** file.
- [check.py](check.py) verifies the [upstream file hashes](pins.py).
  It uses #88 and #1301 for selection, masking B3 and later starts,
  neighbour search and fitting, #1305 for prefix availability and
  overlap, and SQL window functions for the two preceding rows.
  It refits the step eight times, compares source locators, reconstructs
  the direct gap errors and verifies the Lean coefficients. Expect
  `PASS`, including 108 rows with both previous openings.
- [tests.py](tests.py) checks both thresholds, rejects a bad digest
  and same-day neighbours, flips the held answer for each query
  with its prefix fixed, and moves row 3822 in memory. Omitting
  B row 2824 or 2889 breaks the corresponding day's gain floor.
- [selection.py](selection.py) needs no data. It checks the selection
  example with four and 15 neighbours. Expect 1/72 and 5/432.

## Which records count

The [source register](../../SOURCES.md#which-recordings-overlap)
and [date rules](../README.md#which-recordings-count) apply. Each tag
uses its own clock. The split stays fixed across all views of a date.
The same animal may recur across dates. We use the original tables,
not summary scores. No original data are included.

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
Project CETI and the Dominica Sperm Whale Project. The source record
credits collection, labelling and curation. We read
[sperm-whale-dialogues.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv),
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
We use sw119b only in checking #1305's earlier cases.

| Purpose | Dates | Tags in date order | Marked starts | Scored per tag |
|---|---|---|---:|---|
| Earlier | 2014-04-16, 04-24, 04-29 | 106a, 114b, 119a | 107, 50, 95 | 22, 12, 5 |
| Earlier | 2015-03-02, 03-19, 03-26, 03-31 | 061b, 078a, 085a, 090a | 1284, 185, 436, 334 | 324, 50, 57, 39 |
| Main | 2015-04-01, 04-07, 04-10 | 091b, 097a, 100b | 130, 44, 173 | 37, 9, 40 |
| Main | 2016-04-24, 05-12, 05-13 | 115b, 133b, 134a | 45, 158, 42 | 10, 26, 11 |
| Substitutes | 2015-04-01, 04-10, 2016-05-12 | 091a, 100a, 133a | 119, 47, 52 | 36, 8, 0 |

The 509 earlier triples use 917 codas in 50 REC groups. The 133 main
triples use 236 codas in 23 REC groups out of 592 starts in 40.
The main and all-alternate panels share 30 rows. For the unchanged
exclusions see [#88](../../theories/failed/third-click.md#coverage-and-limits)
and [#932](../../theories/failed/risk-bound.md#forecasts-and-controls).
Every eligible S01 decision has a scored B3. sw133a has 52 starts
and no eligible decision. Observation outside the marks is unknown.

No waveform sample rate, propagation correction or cross-recorder
alignment enters. A role is local to the recording. Echoes, masking,
crowding, annotation error and shared tempo remain possible.
[#1315](../../theories/current/hidden-beat.md) investigates attribution
separately. We never infer silence or verify a caller from these labels.

## Optional transfer and search

```sh
python3.12 -m venv "$D/shape-risk-env"
P="$D/shape-risk-env/bin/python"
"$P" -m pip install xlrd==2.0.2 numpy==2.4.6 scipy==1.15.3
"$P" -IB "$C/other.py" "$F" "$D"
"$P" -IB "$C/search.py" "$F"
```

[other.py](other.py) requires only xlrd beyond the standard library.
Read the [Assayag et al. retagging, S19A](../../SOURCES.md#s19a-retagged-deployment)
of the Dominica project, CSV release aab40e2, sw103a only (134 starts).
Use S19A or the old S88A directory. [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
provided the [May worksheets](../README.md#other-recordings).
Verify the [manifest](../inputs.sha256) hashes for the CSV and all
27 sheets. As in #88 exclude sw140b/27 and sw143a/8 and eight sheets
without complete binary labels. The 17 retained sheets supply 171
starts on 140b, 140 on 143a and 88 on the alternate 140a.
Keep the May 20 views separate. The [source entries](../../SOURCES.md)
identify the original teams and terms. Separate reuse terms for the
tables are unclear. Cite and link to the originals.

Expect 22 + 51 + 33 cases and zero changed probabilities from the
extra A cues. [search.py](search.py) uses NumPy and SciPy and needs
only S01. It prints the exploratory CSV to standard output and
the certificate and mixture weights to standard error. Columns
`early`, `gain`, ISO dates and three alternative views give Brier
gains. `loss` is main loss. `rotations` and `one_shift` are rotated
loss minus actual loss. `clear` applies the retrospective #88 screen
only after issuance. The final columns change 091, 100 or both.
See [the search order](method.md#how-the-search-changed).

## Optional formal replay

With Lean 4.33.1 on PATH, use an empty directory.

```sh
T=$(mktemp -d)
cp "$C/SixDates.lean" "$T/"
(cd "$T" && lean -j 1 -o SixDates.olean SixDates.lean && LEAN_PATH=. leanchecker -v SixDates)
```

Expect seven axiom reports and `replaying SixDates`. The formal check
concerns the six coefficient rows and the algebra. Python checks
the link to observations.

**Contributions.** @astandrik proposed combining #1305 and #1301 and
owns this submission. OpenAI Codex designed the tests, wrote the
code and report and ran the independent implementations. OpenResearch
checked the mathematical reasoning on synthetic examples, including
a counterexample to a recency interpretation. It received no source
observations. These checks are computational, with no independent
biological replication.
