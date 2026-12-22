# A rival's closest day rejects two correct names

**The veto failed.** It kept all seven natural errors. At the same
15 decisions the closest #1204 matches had nine correct names, the
veto eight. In 32 runs omitting one entire date and rebuilding all
later histories, the veto lost to the matched count on 28 runs and
tied on four. Natural precision ranged from 6/13 to 8/13 (46–62%).
These are dependent sensitivity checks, not independent samples.

@alitsvin with Codex · [Frozen plan 7bad3a846](id-veto-plan.md) ·
[Scorer ae1c0eec7](id_veto.py). Exploratory reuse of
[#1200](../theories/failed/name-or-abstain.md) and
[#1204](https://github.com/DenisSergeevitch/whales2human/pull/1204).
Prior work compared a query with each ID's typical profile. We ask
whether one similar day from another ID warns against naming.

## Decision and evidence

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
DominicaCodas.csv at 7228c8e, with [#27](role_from_voice.py) labels from
Gero [S27G](../SOURCES.md#s27g-gero-thesis) and Konrad
[S27K](../SOURCES.md#s27k-konrad-thesis). The [#1200 selector](name_or_abstain.py)
takes 2,443 positive-gap five-click 1+1+3 or 5R1 rows in 2005–2010,
drops four same-date exact copies and 1,604 without usable matching
labels. The 835 retained calls on 32 dates form 81 date/unit/type/ID
bundles. Eleven lack three calls and 20 more lack two eligible earlier
names. Score the remaining 50 on 23 dates across F, J and U. Hold each
whole date out until all its predictions are made. Enroll known labels
afterward. No other archive enters. Unresolved copies across dates or
channels and repeated animals limit independence.

Use the [planned distance and vote](id-veto-plan.md). For each accepted
name compare its distance d with the minimum distance R from the query
to any earlier day median of a different catalogue ID in the same unit
and type, including under-enrolled IDs. Retain if d ≤ 2R/3. In forced
trials remove the query ID completely before either comparison. Natural
absence means missing from enrollment, possibly with earlier short
history. Forced trials reuse returns and never enter natural totals.

| Rule | Correct / issued on 50 | Precision | Return decisions / 44 | Natural false / 6 | Forced false / 37 | #1204 correct at same natural count |
|---|---:|---:|---:|---:|---:|---:|
| #1204 | 10/17 | 58.8% | 15 | 2 | 8 | 10 |
| Veto | 8/15 | 53.3% | 13 | 2 | 6 | 9 |
| d ≤ R | 9/16 | 56.3% | 14 | 2 | 7 | 10 |
| d ≤ R/2 | 8/13 | 61.5% | 11 | 2 | 4 | 8 |

Return coverage 29.5% passes 25%. Precision misses 90% and both
false rates exceed 10%. The matched comparison ranks accepted #1204
decisions by d retrospectively. It cannot provide an online cutoff.
Even the strictest planned sensitivity only ties at equal count.

On 2010-04-13, ID 5981's correct 1+1+3 match at d=.0612 lost to
5978's 2008-05-03 day at R=.0402. The other rejected correct match
was 5561 on 2005-02-02. Conversely all eight calls of missing 5987
on 2008-05-04 voted for 5979 (d=.0571, R=.1539). A confident
consensus can still name the wrong animal.

## Replay

Run from the repository root with Python 3.10+ and the ledger file.

```sh
python3 -IB experiments/id_veto.py "$D/S01/DominicaCodas.csv"
```

The loader verifies SHA-256. Expect 32 dates, 81 bundles, 835 calls.
The script prints the table counts, 87 trial records with rival dates,
votes and veto decisions, then four panels per omitted date. It checks
all chronological prefixes against full replay. Separately cross-checked
all 87 trial keys, baseline decisions and winning distances against the
original #1204 scorer. All agreed.

Catalogue labels supply single-source grouping, type and social unit.
No waveform, echo, tag attachment, clock or listening evidence verifies
the caller independently. A rival may share context or pace. Evaluate
new, independently localized callers including outsiders before using
any catalogue prediction to assign dialogue roles.
