# T-1388 · The last gap of a call

[Result](../../theories/current/last-gap.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. `check.py` and `habit.py` need only the standard library. Download three tables into a folder `D` outside the checkout: [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) and [S19A](../../SOURCES.md#s19a-retagged-deployment). `score.py` checks their digests.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
python3 -I experiments/last-gap/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S19A.csv" --shuffled
python3 -I experiments/last-gap/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S19A.csv" --real
python3 -I experiments/last-gap/check.py "$D/S02.csv" "$D/S782M.csv"
python3 -I experiments/last-gap/habit.py "$D/S19A.csv"
```

Expect .598 against .276 for 4-click Mediterranean calls, date shares of 37% and 5% for Ending, and +.314 against −.090 for the same and another caller, on Dominica calls without a slow ending. `habit.py` prints +.320, +.158, +.029 and −.085 for the same caller as calls move apart. Each takes under a minute.
