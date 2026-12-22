# T-1409 · Calls at the weekend

[Result](../../theories/failed/weekend.md) · [First plan](plan.md) · [Plan of the repeat](plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and openpyxl. Tested on 3.14.11, 2.5.5, 3.1.2 and 3.1.5. `check.py` needs only the standard library. Download four tables into a folder `D` outside the checkout: [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues) and [S28V](../../SOURCES.md#s28v-caribbean-repertoires). `score.py` and `repeat.py` check their digests.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
curl -fLsS https://ndownloader.figshare.com/files/35056751 -o "$D/S28V.xlsx"
python3 -I experiments/weekend/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
python3 -I experiments/weekend/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
python3 -I experiments/weekend/repeat.py "$D/S28V.xlsx" --shuffled
python3 -I experiments/weekend/repeat.py "$D/S28V.xlsx" --real
python3 -I experiments/weekend/control.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S28V.xlsx"
```

Expect −4.7% with p 0.0190 off Dominica, +1.2% with p 0.5967 in the repeat and a difference of +2.5 points from the Pacific. Each takes a few seconds.
