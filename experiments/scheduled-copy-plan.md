# Does a change of opening predict movement at the right moment?

[T02](../theories/current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · before these movement scores

Suppose shortening an opening relative to the preceding one from the same local role predicts a quick rise in the tag wearer's pitch variation. Lengthening should predict a fall. A common rhythm of calls and motion, earlier movement, changed source or marking errors could do this too. Issue the **same forecast update twice**, first at a recorded opening and later on a schedule chosen without waiting to see another call. Does it help more at the recorded opening?

[#18](../theories/failed/acceleration.md) motivates the direction. [#874](../theories/failed/rhythm-disruption.md) tested a four-gap pattern by click five. [#429](../theories/current/stillness.md) and [#408](../theories/failed/pitch-phase.md) used retrospective comparisons with calls or earlier moments. [#1112](../theories/current/joint-quiet.md) moved paired windows in time. A related exploratory design we considered reflects a middle onset using the next one. Here there is no such requirement. I know earlier movement, timing, power and role results, including the [caller motion association](translator/README.md), as well as the annotation counts below. All dates are reused. No new encounter is claimed.

## Data

Use Assayag, Gero, Paradise and Diamant's [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project (DSWP), revision aab40e2. Restore the 838 truncated sw061b00 labels by exact tag and decimal TsTo in Sharma et al.'s [S01](../SOURCES.md#s01-dominica-dialogues) dialogues, Project CETI and DSWP revision 7228c8e, following [#366](../theories/failed/local-turn.md) and [#1028](../theories/current/half-second.md). This gives sections of 74, 724 and 40. Same recordings. Use Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) v2 pressure and pitch. Check all digests.

Primary tags in order, number giving day of year, one view per date:

- Earlier 106a, 114b, 119a in 2014 and 061b, 078a, 085a, 090a in 2015.
- Later 091a, 097a, 100b in 2015 and 103a, 115b, 134a in 2016. Omit 133 for uncertain clock and roles. Follow [#488](../theories/current/coda-clock.md) for unshifted coda time on 091a.

Hold other views off the score. For each tested date train only on earlier-panel dates excluding the test date and any date sharing a known wearer on any tag that day. Identify known wearers by Focal 1 and IDN other than 9999. The unknown wearer on 103a and unknown outside callers limit separation. Earlier scores are date hindcasts. No fitted parameters use later dates.

## Issue and control

1. On a primary tag, use consecutive starts A,B of the same outside number (Whale >1, Focal 0) in one REC. No tied starts at A or B, on the whole tag. Require 3 ≤ B−A ≤ 10 s. Let d be this period rounded to 0.1 s, ties up, keeping the 10 Hz grid phase. Take consecutive positive ICIs beginning in slot one through at most 40, stopping at the first missing or nonpositive value. The roles and grouping are retrospective annotations.
2. At B+.4 s require no click of any series except B on that tag in [B−1.5,B+.4]. Require prehistory from B−d−10−3−5.5 within the recording and support through B+11.4 before the end of the pressure trace or 30 s before any earlier [W02](../discoveries/dive.md) release flag. For this guard round available duration down to whole tenths. In start order reserve [B−1.4,B+11.4], skipping any candidate whose interval overlaps a previous reservation. Touching endpoints allowed. There is no requirement on B's later length, next call, wearer activity after issue or observed movement.
3. At each of A and B cap the first gap at .4 s. Set it to .4 while still waiting for a second mark. Let X=+1 if B's capped gap is at least 10 ms shorter than A's, −1 if at least 10 ms longer, else zero. This uses the 10 ms width from #874 for a different question. A nonzero sign is determined even if one second mark is pending, assuming complete marks. Pending on both gives zero.
4. Schedule a copy at P₀ = B+d. At P₀+.4 accept if there is no click of any role on the tag in [P₀−1.5,P₀+.4]. Otherwise retry every .5 s through B+10. Stop at the first free slot or use the last attempted slot even if occupied. Call this P and set h=P−B. Always score B, P₀ and P, carrying the original X, d and capped A gap. This keeps unavailable controls from selecting the real sample. The fixed slot challenges waiting until a gap in marked activity. No missing annotation can show silence.
5. For a timing challenge subtract d+h+3 s from B and P, yielding two positions before A at the same separation. These use the future schedule and cue. Their histories and outcomes may overlap other anchors. They are diagnostics only.

## Annotation support before scoring

Of 1,867 outside starts, 1,373 meet the cycle rule, 1,350 have time coverage, 669 pass the real mark screen and 304 remain after spacing. Fixed first slots are free in 107. Delaying according to the rule gives 260 free controls. Real counts by tag in the order above are 3, 3, 9, 129, 17, 36, 40 and 14, 6, 18, 15, 8, 6. Check this roster before reading movement. A category change at the caller rule's 230 ms boundary occurs just 17 and 3 times on the two panels. The signed change above has more support.

| Panel | Real | X positive | X negative | X nonzero with free P | With free P₀ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 237 | 38 | 48 | 67 | 28 |
| Later | 67 | 11 | 9 | 20 | 5 |

Only three earlier and four later dates include both signs. The score asks about the fixed directional rule. Shared dates, calls, movement and roles can induce dependence.

## Movement and forecast

At t+.4 s forecast log(1+pitch path in degrees) in [t+.4,t+1.4) minus the same measure in [t−1.4,t−.4). Sum nine absolute successive pitch changes across ten samples, using the first native sample at or after each nominal point spaced by .1 s. The first target tick is at or after issue. On 134a the 12.5 Hz sample steps can alternate. This measures a processed trace. The filter, arrival order, hearing, attachment and pitch alignment are unverified.

Fit ridge on the real B outcomes only. Equal training weight per date then per case. Standardize by weighted training mean and standard deviation (use 1 below 10⁻¹⁰), free intercept and .05 sum of squared slopes added to **mean** squared loss. Do not clip. Apply the same model at all five positions with local history:

- Pre-window log path. Also log(1+path) over 50 samples in [t−5.4,t−.4) using the same sample rule. Signed pitch change in degrees, depth and downward speed from the latest native readings at or before t−.4 and t−5.4. Use the recent depth and divide its change by five for speed.
- Counts of wearer and outside starts strictly before t on this tag over 5 and 30 s, and age since each class's last start capped at 10 s (10 if absent). Include d and the capped A gap. The real B onset itself cannot be counted at B. No B gap or subsequent marks in these baseline features at B. At later positions histories update normally.
- Also compare persistence predicting zero change, with no learned coefficients.

The fixed cue adds λX with λ=ln(1.10) to the baseline. Gain is the drop in mean squared loss, equal weight per test date then per case, including unchanged forecasts. For residual r=observed−baseline it equals 2λ mean(Xr) − λ² mean(X²). Thus the sign of real gain minus copy gain is the sign of mean[X(r_real−r_copy)] for **every** λ>0. Report slopes, best gain for λ≥0 and the interval saving at least 1% on both panels, as hindsight limits on fixed histories. Neither control requires independent cases for this identity.

## Failure and checks

Require at least four dates with X nonzero in each panel and three usable training dates for each fit. If support fails or any required movement score is missing, report and abstain on that comparison. Require at least 1% relative improvement over the fitted history at B on **both** panels, positive gain after every single-date score omission with fits fixed, larger gain in squared units than at each projected and earlier position, and a larger real-minus-P advantage than between the two pre-A positions. Require positive B gains and the same directional advantages under persistence. A miss retires this forecast. A pass would justify testing on independent encounters with localized callers and continuous coverage. Time direction is confounded with being a delayed control.

Report informative rows separately, date signs and a one-sided whole-date sign tail, ties omitted. For the free-control check on X nonzero, give one point if X(r_real−r_P)>0 and half for a tie. Give **every** missing free control zero for the lower bound and one for the upper. Keep its real attempt in the denominator, equal weight per informative date. This is a worst-case score range. It cannot remove selection on subsequent behavior. Report timing sensitivity moving sensor lookups by ±.1 s with fresh fits, omitting 134a and omitting 061b with fits held fixed for omissions. Earlier target lookups are diagnostic. Check prefix invariance by hiding later marks and readings, independently reconstruct the schedule and a principal score, report missed examples and the effect of excluding unresolved or competing credits. No caller identity, intent, word or reaction follows.
