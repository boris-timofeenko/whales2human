# T-1409 · Do whales call differently at the weekend?

**It looked so, and it did not repeat.** Off Dominica calls had 4.7% fewer clicks on Saturdays and Sundays (p = .019). On 62 dates from other years and islands of the Caribbean the difference was +1.2%. The open Pacific, where weekends should not matter, showed −4.6% as well. We do not see a human weekly rhythm in these calls.

2026-12-22 · exploratory · @boris-timofeenko · [#1409](https://github.com/DenisSergeevitch/whales2human/pull/1409) · [First plan](../../experiments/weekend/plan.md) in [43f8b87](https://github.com/boris-timofeenko/whales2human/commit/43f8b87f13739b6a1b65fe44b0771d93b051cefe), [plan of the repeat](../../experiments/weekend/plan-2.md) in [f31038f](https://github.com/boris-timofeenko/whales2human/commit/f31038f2a4eabc09885512090cb5f69885cc8b27), each before its scores · [Output](../../experiments/weekend/results/)

## Why the day of the week

A whale does not know what day it is, but boats, ferries and cruise ships follow the week. A difference between weekends and working days could only come from people, whatever the route. That makes the weekday a free natural experiment, and nobody here had used it.

## What happened

Each expedition is compared with itself. The comparison turns the week of every expedition by a random 0 to 6 days.

| Dates | Weekend dates | Clicks at the weekend (95% interval) | p |
| --- | ---: | --- | ---: |
| **Dominica, first test** | 21 of 90 | −4.7% (−8.5 to −0.7) | **.019** |
| Pacific, where nothing was expected | 70 of 206 | −4.6% (−9.3 to +0.3) | .069 |
| Mediterranean | 19 of 87 | −1.5% (−5.0 to +2.1) | .42 |
| **Caribbean 1981–1995 and 2018–2020, repeat** | 17 of 62 | +1.2% (−6.6 to +9.5) | **.60**, one-sided for fewer |

By the letter of the first plan the human rhythm was *seen*: Dominica passed and the Pacific missed p < .05. We did not accept that, because the Pacific difference was the same size and a second program with medians gave p = .08 off Dominica. So we froze a repeat on other dates.

- **R1 failed.** No drop on the new dates.
- **R2 failed.** Dominica and the new dates together give −2.2%, less than the Pacific (one-sided p = .78 for a larger drop).

The length of calls did not differ at the weekend in any sea (p = .61, .79 and .66).

## What this excludes

The first test finds a 10% change in the number of clicks in 99% of shuffled sets. The interval off Dominica allows a drop of up to 8.5%. The repeat alone is weak: it finds a drop of 5% in 33% of sets and 10% in 79%. So a small weekly effect stays open, and nothing here speaks about noise itself.

## What to preserve

- **A control that only fails to reach p < .05 is not a passed control.** Our first rule compared p values. It should have compared the two effects.
- Weekday, date and place are free in every catalogue. A place without weekends is a control that costs nothing.
- One p of .02 among a dozen ideas is expected by chance. We have tried many on these catalogues today.

**Next decisive test.** A recorder that runs for months off one island, with ship positions for the same hours. It has a weekend every week and no field team that chooses its days.

**Corrected before review.** The first run of the repeat dropped five dates without a place name and had 57 dates (+1.2%, p = .59). They are kept now. The same slip was found in [#1421](https://github.com/DenisSergeevitch/whales2human/pull/1421).

## Limits

The field teams have a week too, and which days they went out could follow it. The number of clicks depends on which whales were met. Clan was removed where the catalogue gives it, and the individual group was not. The repeat has no clan labels in our reading.
