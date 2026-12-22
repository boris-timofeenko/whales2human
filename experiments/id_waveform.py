"""Exploratory S07 mono to S01 catalogue agreement. See id-waveform-plan.md."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "s07-join-audit"))
from common import load_dc, load_map, clip_detections, pattern, read_pcm, match_counts
from score import anchored, SCALES, TOL

root = Path(sys.argv[1])
table = root / "S01/DominicaCodas.csv"
files = {i: root / f"S07/{i}.wav" for i in range(1, 363)}
sha = hashlib.sha256
assert sha(table.read_bytes()).hexdigest() == "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
digest = sha(b''.join(sha(p.read_bytes()).digest() for p in files.values()))
assert digest.hexdigest() == "3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3"

dc = load_dc(table)
proposed = load_map()
with table.open(encoding="utf-8-sig") as f:
    ids = {i: r["IDN"] for i, r in enumerate(csv.DictReader(f), 2)}

by_count = defaultdict(list)
for r in dc.values():
    if r["ok"]:
        by_count[r["n"]].append(r)

fails = Counter()
links = {}
for i, p in files.items():
    fs, dur, ts, _, _ = clip_detections(str(p))
    assert fs == 44100 and len(ts) == 1
    t = np.sort(ts[0])
    ranks = sorted(((anchored([t], pattern(r["ici"])), j)
                    for j, r in dc.items() if r["ok"]
                    and abs(r["dur"] + 1 - dur) * fs <= 1.00001), reverse=True)
    if not ranks:
        fails["no duration"] += 1
        continue
    hits, line = ranks[0]
    row = dc[line]
    if row["n"] < 5:
        fails["short"] += 1
    elif hits / row["n"] < .9:
        fails["weak"] += 1
    elif hits - (ranks[1][0] if len(ranks) > 1 else 0) < 2:
        fails["margin"] += 1
    else:
        pool = [r for r in by_count[row["n"]] if r["date"] != row["date"]]
        decoys = random.Random(1600+i).sample(pool, 40)
        if sum(anchored([t], pattern(r["ici"])) >= .8*r["n"] for r in decoys) > 10:
            fails["decoys"] += 1
        else:
            links[i] = line, t

print("blind links", len(links), fails)
counts = Counter(line for line, _ in links.values())
for i, (line, _) in list(links.items()):
    if counts[line] > 1 or proposed[i] != line:
        fails["duplicate" if counts[line] > 1 else "disagree"] += 1
        del links[i]

# Any shared 2205 samples include an aligned 1102-sample block.
# Screen by energy and confirm exact samples, conservatively rejecting
# even shorter nonconstant matches.
audio = {i: read_pcm(str(files[i]))[0][:, 0].astype(np.int64) for i in links}
day = {i: dc[line]["date"] for i, (line, _) in links.items()}
blocks = defaultdict(list)
w = 1102
for i, x in audio.items():
    for k in range(0, len(x)-w+1, w):
        b = x[k:k+w]
        if np.ptp(b):
            blocks[b @ b].append((i, k))
keys = np.array(sorted(blocks))
bad = set()
for i, x in audio.items():
    s = np.r_[0, np.cumsum(x*x)]
    e = s[w:] - s[:-w]
    idx = np.searchsorted(keys, e)
    for k in np.flatnonzero(np.r_[keys, -1][idx] == e):
        for j, h in blocks[e[k]]:
            if day[i] != day[j] and np.array_equal(x[k:k+w], audio[j][h:h+w]):
                bad.update((i, j))

labels = {}
for i, (line, _) in links.items():
    if i in bad:
        fails["pcm"] += 1
    elif ids[line] in ("", "0"):
        fails["unknown"] += 1
    else:
        labels[i] = ids[line]
print("known", len(labels), fails)
assert len(labels) + sum(fails.values()) == 362
dates = sorted({dc[proposed[i]]["date"] for i in files})
eligible = []
for d in dates:
    train_count = Counter(y for date, y in {(day[i], y) for i,y in labels.items()} if date != d)
    test = [i for i,y in labels.items() if day[i] == d and train_count[y] >= 2]
    print(d, sum(day[i] == d for i in labels), Counter(labels[i] for i in test))
    if len(set(labels[i] for i in test)) >= 2:
        eligible.extend(test)
support = len(eligible), len(set(labels[i] for i in eligible)), len(set(day[i] for i in eligible))
print("clips, IDs, dates", support)
if any(a < b for a,b in zip(support, (80,4,6))):
    print("Insufficient coverage. No model fitted.")
    sys.exit(0)

from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def spectrum(i):
    line, t = links[i]
    pred = pattern(dc[line]["ici"])
    offsets = np.arange(.495, .505125, .00025)
    _, scale, offset = max((int(n), scale, o)
                           for scale in SCALES
                           for n, o in zip(match_counts(t, pred*scale, offsets, TOL), offsets))
    powers = []
    for q in pred*scale + offset:
        a = t[np.argmin(abs(t-q))]
        if abs(a-q) <= TOL:
            k = int(round(a*44100))
            wave = audio[i][k-44:k+44] * np.hanning(88)
            power = abs(np.fft.rfft(wave))**2
            bands = np.histogram(np.fft.rfftfreq(88, 1/44100),
                                 bins=np.arange(2000, 20001, 3000), weights=power)[0]
            powers.append(np.log(bands / bands.sum() + 1e-12))
    assert len(powers) >= .9 * len(pred)
    return np.median(powers, axis=0)


idx = sorted(labels)
y = np.array([labels[i] for i in idx])
days = np.array([day[i] for i in idx])
score_days = sorted(set(day[i] for i in eligible))
rhythm = np.zeros((len(idx), 10))
for j, i in enumerate(idx):
    r = dc[links[i][0]]
    rhythm[j, :r["n"]] = [r["n"]] + r["ici"]
spec = np.array([spectrum(i) for i in idx])
keep = np.isin(idx, eligible)


def evaluate(x, verbose=False):
    acc = []
    for d in score_days:
        train = days != d
        test = ~train & keep
        scaler = StandardScaler().fit(x[train])
        model = LogisticRegression(solver="liblinear", multi_class="ovr", class_weight="balanced",
                                   C=1, random_state=1, max_iter=500)
        model.fit(scaler.transform(x[train]), y[train])
        guesses = model.predict(scaler.transform(x[test]))
        if verbose:
            for clip, actual, guess in zip(np.array(idx)[test], y[test], guesses):
                print("prediction", x.shape[1], d, clip, actual, guess)
            print(d, int(sum(guesses != y[test])), len(guesses),
                  Counter((a,b) for a,b in zip(y[test], guesses) if a != b))
        acc.append(np.mean(guesses == y[test]))
    return np.array(acc)


base = evaluate(rhythm, True)
added = evaluate(np.c_[rhythm, spec], True)
delta = added - base
print("means", base.mean(), added.mean(), delta.mean())
print("omit date", (delta.sum()-delta)/(len(delta)-1))
rng = np.random.RandomState(105)
null = []
for _ in range(199):
    shuffled = spec.copy()
    for d in dates:
        shuffled[days == d] = rng.permutation(spec[days == d])
    null.append((evaluate(np.c_[rhythm, shuffled])-base).mean())
print("shuffle mean, p95, >= observed", np.mean(null), np.percentile(null,95), sum(null >= delta.mean()))
