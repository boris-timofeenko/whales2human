# Can earlier rival days veto false catalogue matches?

@alitsvin with Codex. Exploratory reuse of all inspected S01 dates from
[#1200](../theories/failed/name-or-abstain.md) and
[#1204](https://github.com/DenisSergeevitch/whales2human/pull/1204).
No new veto scores examined. Predict an anonymous bundle's supplied catalogue
ID after the bundle ends. No recipient, response horizon or source proof.
Unit, type and single-source grouping are supplied. Shared context or a
candidate's own variable pace could make the veto discard good names.

Freeze #1200 select (2005–2010, 1+1+3 and 5R1, four positive gaps,
exclude same-day exact repeats, staged #27 IDs in their own units).
For each whole date use only earlier dates. Require three calls per
date/unit/type/ID query and two same-unit/type IDs with three prior calls
each. Repeat returns having three or more candidates with the true ID
removed from all history. Score natural absences separately.

Rebuild #1204. Take coordinate medians of four gap fractions and log
duration within each bundle and then across days per ID. Require unique
nearest ID by shape L1 plus half absolute log duration difference,
distance d ≤ .10 and ≤ 2/3 runner distance, with ≥ 2/3 calls voting
individually for that ID. Additionally require d ≤ 2/3 distance to the
nearest other ID's earlier individual day median (same unit/type,
including short histories). Test parity and half-distance separately.
Averaging across dates can mask such collisions.

Require higher natural precision both overall and against #1204's
closest accepted bundles at identical decision count (retrospective
diagnostic), ≥90% natural precision, ≥25% return coverage and ≤10%
false acceptance on each absence panel. Require ≥10 returns, ≥5 forced,
≥3 natural absences, ≥3 target dates and ≥2 units or mark inconclusive.
Rebuild leaving each date out. Check prefix invariance. If veto fails,
seek independent source evidence before testing new thresholds.
