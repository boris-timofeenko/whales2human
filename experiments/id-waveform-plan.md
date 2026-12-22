# Does spectral shape add to timing for predicting a catalogue ID?

@alitsvin with Codex. Exploratory after #748, #914 and #1011. All S01
candidate ID counts and dates and published crop results already seen.
No new audio scores yet. This tests annotation agreement at clip end.
No independently verified sender, receiver or subsequent action is available.

Use S07 revision a2e5d6dd clips 1–362 only, S01 DominicaCodas.csv.
Ignoring file order and identity, rank all valid rows within one sample
of WAV length minus 1 s by #1011 anchored matched click count. Require
at least five clicks, at least 90% matched, lead of two clicks over
runner-up (zero if absent), and no more than 25% of 40 random off-date
same-count decoys matching 80%. Reject duplicate assignments, disagreement
with #1011 candidate or shared nonquiet PCM of at least 50 ms across dates.
Drop unknown IDs. Leave one entire date out across all 12 Jan–Mar 2005
candidate dates. Score only IDs represented on two other dates, only
on dates with at least two such IDs. Stop below 80 scored clips, four IDs
or six dates. These are exploratory minima to avoid a handful of comparisons.

Compare balanced logistic regression C=1 trained on all other dates,
training-standardized click count and zero-padded ICIs, with added
median log power fractions in six 3 kHz bands from 2–20 kHz in 2 ms
windows centered on detected matched peaks. No absolute level or explicit
IPI. Score forced top-one accuracy equally across dates. Require gain
above five percentage points, positive on every date deletion, and above
95th percentile of 199 within-date spectral shuffles. Report misses by date
and date deletion range. A gain may reflect channel or label construction.
Next seek independently localized calls on different recording systems.
Replay with python3 -I experiments/id_waveform.py ../inputs
