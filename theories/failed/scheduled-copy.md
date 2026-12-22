# Does the opening help most when it happens?

[T02](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · [Plan](../../experiments/scheduled-copy-plan.md) · [Replay](../../experiments/README.md#scheduled-copy)

**Retire this forecast.** When another marked voice shortened its first gap, we predicted more pitch movement by the tag wearer. For a longer gap we predicted less. The update saved **0.85%** and **0.17%** of squared error on seven earlier and six later dates. Even the best common step size chosen separately on each panel missed the planned 1%. On later dates copying the same update a few seconds later helped more. A change to a few gap labels can rescue the 1% score. It still cannot rescue one planned timing comparison under the [restricted error model](../../experiments/scheduled-copy-sensitivity.md).

## Why repeat the forecast?

[#18](acceleration.md) tested an opening tempo and [#874](rhythm-disruption.md) a four-gap disruption by click five. [#666](righting.md) tested whether a changed first gap predicts a roll toward upright on overlapping dates. It lost to a forecast of unchanged bank. Here the cue is a **signed change in the first gap**. We predict one second of pitch variation. [#1305](history-warning.md) asked about another role's returning rhythm. [#429](../current/stillness.md) found the wearer turned less both before and after a call. Shared activity could make the movement predictable for several seconds around a call. So we try the identical adjustment at other times on the same tag. We can make the schedule without knowing when the next call will come.

- A and B are consecutive openings 3–10 s apart in one excerpt from one local outside number. At B + 400 ms take each first gap, capped at 400 ms even if still waiting. Set X to +1 for shortening by at least 10 ms, −1 for lengthening by at least 10 ms, zero otherwise.
- At each position t predict the change in log(1 + pitch path in degrees) from [t−1.4, t−.4) to [t+.4, t+1.4) s. The history forecast uses earlier pitch, depth, vertical speed, recent starts, the A gap and A-to-B interval. Add ln(1.10) X. Persistence predicts zero before the same adjustment.
- **P₀** is one rounded A-to-B interval after B. For **P** try P₀ then every half-second through B+10 until the window from 1.5 s before to .4 s after contains no marked click. If all attempts are occupied, keep the last one. Every B stays in. P₀ is free in 107/304 and P in 260/304. An empty annotation window cannot establish silence.
- **R and S** precede A. They have the same separation as B and P, with S about 3 s before A. If the gain falls with time even before A, a fall from B to P is less persuasive. We required B − P to exceed R − S in gain. These earlier checks use a future cue and schedule. They diagnose background timing, without claiming a live forecast there.

## What counted

Dominica Sperm Whale Project recordings, one view per date. We reconstructed starts and clicks from Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment), restored the truncated 061b sections and checked numbering with Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues (Project CETI and DSWP), and used pitch and pressure from Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture). Same recordings across sources. All dates had been used before. Other views of those dates contributed only to the known wearer exclusions. For each test, fit on earlier dates excluding the tested date and all dates sharing any known wearer with it. Four to seven training dates remained. Repeated wearers, other callers and overlapping histories limit independence.

The 3,019 marked series contained 17,107 clicks. Of 1,867 outside starts, 1,373 qualified by recurrence, 1,350 by time coverage and 669 after excluding competing marks through issue. Spacing left 304, all scored. The cue changed 106 forecasts. Only three earlier and four later dates support changes in both directions. Another series had a mark by the end of B's target window in 88 cases after issue. These stayed in.

| Tag | Kept | X ≠ 0 | Gain at B | Gain at P |
| --- | ---: | ---: | ---: | ---: |
| 106a | 3 | 2 | +.02115 | +.00338 |
| 114b | 3 | 1 | +.00711 | −.07508 |
| 119a | 9 | 1 | +.00117 | +.00201 |
| 061b | 129 | 67 | −.00938 | −.01504 |
| 078a | 17 | 6 | +.01112 | −.01705 |
| 085a | 36 | 4 | −.00541 | +.01092 |
| 090a | 40 | 5 | −.00094 | −.01122 |
| 091a | 14 | 3 | +.00372 | −.00285 |
| 097a | 6 | 0 | 0 | 0 |
| 100b | 18 | 4 | −.01987 | −.01203 |
| 103a | 15 | 8 | +.01255 | +.01309 |
| 115b | 8 | 3 | +.00005 | −.00855 |
| 134a | 6 | 2 | +.00620 | +.02580 |

## Results

Gain is baseline minus updated squared error, averaged per date then across dates, including unchanged forecasts. Compare gains across times in squared units. B loss is before the update.

| Panel and baseline | B loss | B gain | P₀ | P | R | S | (B−P)−(R−S) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier history | .41702 | +.00354 | −.00048 | −.01458 | −.00805 | −.01154 | +.01463 |
| Later history | .26693 | +.00044 | +.00644 | +.00258 | +.00227 | −.00178 | −.00618 |
| Earlier persistence | .53257 | +.00044 | −.00274 | −.02366 | −.00676 | −.00719 | +.02367 |
| Later persistence | .26276 | +.00836 | +.00826 | −.00447 | −.00636 | −.00918 | +.01001 |

At B the date averages of X times baseline residual were .033706 and .015648 against history. The means of X² were .317078 and .279696. Thus the best nonnegative steps were .10630 and .05595, saving at most .8592% and .3280%. Against persistence the planned step saved .083% and 3.180%. Persistence actually had lower later baseline loss. **The timing result depends on the baseline.** The [post hoc checks](../../experiments/scheduled-copy-sensitivity.md) cover every fixed mixture of these two forecasts.

- History gains at B were positive on 4/7 and 4/5 informative dates. One-sided sign tails .500 and .188 are descriptive given dependence. Omitting one date from scoring with fits fixed gave +.00061 to +.00570 and −.00198 to +.00450. Omitting dominant 061b saved 1.368% earlier. Omitting 134a lost .236% later.
- Restricting to changed forecasts and reweighting within each informative date saved .803% earlier and lost 1.719% later. Of 86 and 20 changes, 67 and 20 had free P. How often did the update save more at B than P? With equal date weights, half for a tie, and every missing free comparison counted first as a loss then a win, **40.04–48.91%** earlier and **35%** later. This frequency and mean improvement can disagree when a few wins are large.
- Shifting sensor lookups by −.1 or +.1 s with fresh fits gave +1.131% or +.238% earlier and −.186% or −.450% later. The negative shift admits pre-issue readings in the target. Requiring [outside credit in both tables](../../experiments/scheduled-copy-audit.md) retained 237 and 52 cases with matching signs. Excluding 103a, absent from S01, changed later saving to −.778%.
- On S19A line 2966 the first gap lengthened. The forecast fell from .330 to .235 but pitch variation increased by 1.056 in log units. On line 3222 the forecast rose from .776 to .871 while the measured change was −.282.
- **After scoring**, allowing up to 2 ms error in each first gap while holding all clocks, observations and schedules fixed let selective recoding save 1.467% and 1.889% with refitting. Yet even after refitting, the later history gain at B minus P remains below R minus S for every such recoding and every positive cue step. [Derivation and scope](../../experiments/scheduled-copy-sensitivity.md).

## What remains open

A local number may combine callers or echoes. A retrospective mark and its role need not be recognizable in real time. We checked prefixes of the published marks and readings, not raw acoustics or the sensor filter. All windows precede the last recorded pressure above 5 m and respect the [W02](../../discoveries/dive.md) release flags. Neither guard independently verifies attachment. On 134a they end by 476 s, well before the reported pressure spikes. On 091a they start after the clock break and follow the [coda alignment](../current/coda-clock.md). A tag's time of recording does not establish arrival at a listener.

We know the recorded ordering, subject to the limitations above. A movement change could already be under way by the 400 ms decision. The history model trained at real openings can be less suitable elsewhere. The five-second history at P includes part of the actual B target in **146/304** cases (254 at P₀). An effect at B could enter the control's predictors. Waiting for an unoccupied slot can also depend on a response. These comparisons test the forecast's timing, without isolating a sound's causal effect.

A stronger test needs new encounters with continuous independent marks, verified attachment, localized arrivals and a second observer of the potential recipient's movement. Compare histories frozen before the sound as well as refreshed histories at later times. This result leaves hearing, intent and meaning open.
