# A high classifier score still names omitted callers

@alitsvin with Codex · exploratory · [Frozen plan](id-unknown-plan.md) d2fa308ce

**Retire the 0.90 rule.** With the actual catalogue ID removed from
every training date, the timing plus delay model named 39/190 outsiders
(20.53%). The target was at most 10%. Timing alone named 40/190.
The score is relative to the available names. A high score can occur
even when all available choices are wrong.

## Same gallery for known and missing labels

Reuse [T-1399](https://github.com/alitsvin/whales2human/blob/1d4b59bac759ffe3df9a3125f05b162c217c190d/experiments/id-pulse.md)
at clip end. Of 362 mono clips, 257 matched and 231 had catalogue IDs.
The 26 missing labels cannot establish absence from training. Retain
190 clips on six held dates with four test IDs. For each of 15 date
and omitted-ID combinations, refit scaling and balanced logistic
regression after removing the date and ID. Each clip plays outsider once
and known control once for each other tested ID on its date. The 393
control trials reuse clips. They are dependent and heavily weight Jan 23.

| Date in 2005 | Outsiders named | Known trials | Right names | Wrong names | Known abstentions |
|---|---:|---:|---:|---:|---:|
| Jan 23 |9/78|234|93|0|141|
| Jan 26 |4/9|9|1|0|8|
| Feb 3 |15/47|94|23|0|71|
| Feb 7 |2/12|12|0|2|10|
| Feb 17 |3/16|16|7|0|9|
| Feb 18 |6/28|28|0|0|28|

False names by omitted ID were 17/66 for 5560, 12/45 for 5561, 6/49
for 5703 and 4/30 for 5727. Dropping each date score left 16.78–26.79%
outsiders named and 19.50–33.97% known trials correctly named.
The known-only precision range was 93.94–100%. With equal date weights,
24.12% of outsiders were named and 19.85% of known trials were correct.
Known precision is undefined on Feb 18. Within each fold a known clip
outranked an outsider 52.09% of the time on average, counting ties
half and averaging folds within dates then dates equally (rhythm 46.34%).

| Model | Outsiders named | Known hits | Known errors | Known abstentions |
|---|---:|---:|---:|---:|
| Profile forced |190|331|62|0|
| Profile at 0.90 |39|124|2|267|
| Rhythm forced |190|194|199|0|
| Rhythm at 0.90 |40|27|7|359|

124/126 known-only decisions were correct. Including the simulated
outsiders gives 124/165 correct under this artificial mixture. With
the full gallery intact, the profile issued only 13 names on 190
clips, 11 right versus 142 forced hits. Rhythm issued six names,
three right versus 81 forced hits. Gallery composition matters.
Another Codex agent separately fit the classifiers on the same features
and reproduced the pooled counts. Pulse spacing influenced annotation.
No independently verified sender or recipient was tested.

## Replay

Follow the linked T-1399 input and Python setup. Use Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) and Paradise et al.
[S07](../SOURCES.md#s07-wham-clips), DSWP CC BY 4.0 mono clips 1–362
at a2e5d6dd. Inspect the pinned scripts before running. Keep output local.

```sh
rev=1d4b59bac759ffe3df9a3125f05b162c217c190d
git fetch https://github.com/alitsvin/whales2human.git "$rev" c9ee6374f7b2403bd139ad3f46ed9d5989c07e68
wave=$(mktemp experiments/wave.XXXXXX)
pulse=$(mktemp experiments/pulse.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$wave"
git show "$rev":experiments/id_pulse.py > "$pulse"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_unknown.py ../inputs "$wave" "$pulse"
```
