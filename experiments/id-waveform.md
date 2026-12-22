# Held-date catalogue agreement on 2005 mono clips

@alitsvin with Codex · exploratory · [Frozen plan](id-waveform-plan.md) at 4f214695c

**Coverage.** From [S07](../SOURCES.md#s07-wham-clips) (Paradise et al.,
DSWP audio, CC BY 4.0), all 362 WAVs at 44.1 kHz mono in files 1–362
passed the pinned release's individual SHA-256 checks. The code checks
their combined digest. Following [#1011](s07-join-audit/README.md),
I compared the anchored detections with all valid [S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas rows (Sharma et al.) compatible with the sample count.
This reuses the known crop convention. It does not infer a row from file
order. Sequential exclusions were 27 short winners, 47 weak fits, 30
small margins and one decoy failure. All 257 survivors agreed with the
prior candidate map. No duplicate assignments or exact cross-date
PCM matches triggered rejection. Shared audio within dates stays grouped.

The [earlier detector tuning](s07-join-audit/tune.py) used odd-numbered
mono clips for row matching. The date holdout applies to the ID models
only. The shuffle comparison is descriptive because it also breaks
associations between timing and spectrum.

26 lacked IDN, leaving 231 for fold construction. Only 190 qualified for
scoring on six dates with four test IDs. Feb 1, Feb 2 and Mar 2 each had
one eligible ID. Feb 11, 15 and 27 had no retained known labels.

**Prediction failed.** Each date gets equal weight after averaging its
clip hits. Adding spectral shape lowered accuracy from 38.84% to 36.58%
(−2.26 percentage points). Pooled hits fell from 81 to 73 of 190.
163 of 199 within-date spectral permutations equalled or beat this gain
(mean +1.30 points, 95th percentile +8.22). Shuffling preserves date
effects but can disrupt timing associations and shared audio.

| Held date | Clips | Timing misses | Added spectrum misses | Gain in points omitting this fold |
|---|---:|---:|---:|---:|
| 2005-01-23 |78|42|46|−1.69|
| 2005-01-26 |9|8|8|−2.72|
| 2005-02-03 |47|36|32|−4.42|
| 2005-02-07 |12|7|4|−7.72|
| 2005-02-17 |16|12|13|−1.47|
| 2005-02-18 |28|4|14|+4.43|

The deletion calculation drops one score without retraining. On Feb 18,
5703 was classified as 5560 on 13 clips with spectrum versus three with
timing alone. Only two dates improved. The study barely met the six-date
minimum and cannot rule out different effects on other recordings.

Each training fold uses every known retained label outside the held date,
including 5130, which can be predicted despite insufficient dates to score
its own clips. Only 5560, 5561, 5703 and 5727 qualified as test targets.
A balanced one-vs-rest logistic model receives annotated click counts and
intervals. The second model adds median log spectral fractions from
88-sample Hann windows on matched detections. No source separation
is assumed. Channel, echoes and coincident callers can affect those windows.
[S01](../SOURCES.md#s01-dominica-dialogues) attribution involved acoustic
features including centroid frequency and pulse intervals. These results
concern agreement with retrospective labels only. Next seek independent
localization across multiple receivers before testing caller identity.

**Replay.** Place numbered WAVs from [the release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
in ../inputs/S07 and DominicaCodas.csv in ../inputs/S01.
Tested under Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and scikit-learn
0.22.2.post1. Keep prediction rows local. They contain feature count
(10 timing, 16 combined), date, clip, actual and predicted IDN.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/id_waveform.py ../inputs
```
