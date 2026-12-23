# Plan · Does the beat of a sleeping whale rise before it wakes?

Frozen before any rate before a waking was read. Owner @boris-timofeenko.

Seals and porpoises speed up their heart on the way to the surface, before they breathe. In them the animal is awake and swims. A sperm whale that sleeps upright starts to move from full stillness. **If its beat rises while it still hangs motionless, the body gets ready before the whale stirs, and the waking could be told from the heart.** We found no study of this in any whale.

**Data:** 22 rests on six tags with a clear beat (114a, 078a, 078b, 085a, 090a, 100a), five whales, [S06](../../SOURCES.md#s06-depth-and-posture), the beat of [#1773](https://github.com/DenisSergeevitch/whales2human/pull/1773). All dates are spent for other questions, 10 April 2015 (100a) as an already scored one. *Seen so far:* the rate by thirds of a rest, and in [#1829](https://github.com/DenisSergeevitch/whales2human/pull/1829) minute by minute around the turn, where the last columns, 8 to 9 minutes after it, stand a little higher. Never set against the time of waking.

- **Waking:** the end of the last 20 s in which the whale keeps still: depth changes by less than 0.1 m/s, the body turns by less than 10 degrees in 10 s, no slow push above 3 times the usual (`wake.py`). It lies 14 to 48 s before the end of the rest as listed. No beat was read for it.
- **Rise:** ln of the rate from 75 to 5 s before waking over the rate from 225 to 75 s before it.
- **Chance:** the same at false wakings in the same rest, 15 s apart, after any turn head up and done 75 s before the true one. 19 rests have room for them. Score: rise minus the mean of the false ones, sign flips over rests.

- **Rises before waking:** one-sided p < .05, and the mean is above zero in at least four of five whales.
- **Does not:** the upper end of the 95% interval lies below +3%.
- Else undecided.

**Noted before the score.** The false wakings change by −0.8%. A rise of 3% in the last 70 s is found in 84% of made-up sets, of 5% in 99%, with none in 4%.

**Rivals if it passes:** a first stir too small for our rule. So the piece from 150 to 75 s before waking is reported too, and the size of the pushes in the last 75 s.

**Check:** a second program without filter or autocorrelation, on all 31 rests.
