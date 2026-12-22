# T-1388 · What sets the last gap of a call?

Two separate results, on different calls.

**Slow endings are loosely tied to the opening.** Many calls in the Mediterranean and the Pacific open with even clicks and end on one long gap. The length of that gap has little to do with the speed of the opening. This held on fresh calls in both seas, and careless marking does not explain it. What sets it we do not know.

**In other call types off Dominica, the last gap stays alike within one caller for some seconds.** Two calls by the same whale within 10 s end alike, a next call by another whale does not, and the likeness is nearly gone after half a minute to a minute and a half. These calls are mostly `1+1+3`. **None of the 2,414 calls behind this result ends on a slow gap**, so it does not say who or what sets a slow ending.

This describes how calls are built. It does not show that the ending carries a message, and tests of the ending as a cue for a reply have found no gain ([#1290](https://github.com/DenisSergeevitch/whales2human/pull/1290), [T-689](../failed/last-voice.md)).

2026-12-22 · exploratory · @boris-timofeenko · [#1388](https://github.com/DenisSergeevitch/whales2human/pull/1388) · follows [#1374](https://github.com/DenisSergeevitch/whales2human/pull/1374) · [Plan](../../experiments/last-gap/plan.md) frozen in [c1aaa82](https://github.com/boris-timofeenko/whales2human/commit/c1aaa82c434c45fa013d27822ecb81e9c94956c5) before any figure here · [Output](../../experiments/last-gap/results/)

## Five questions and their answers

**Opening** is the speed of all gaps but the last. **Ending** is the length of the last gap after removing what the opening predicts.

| Question | Result | Answer |
| --- | --- | --- |
| L1. Does the loose ending repeat on fresh 4-click calls? | Mediterranean, 60 dates, 2,294 calls: opening gaps alike at .60, last gap with them .28, p < .0001. Pacific, 17 dates, 307 calls: .56 and .27, p = .004 | **Yes, in both seas** |
| L2. Is it careless marking? | A last gap marked on two tags differs by 5 to 10 ms. That is 2 to 12% of the variance of Ending inside a date | **No.** The limit was 25% |
| L3. Does it belong to the group met that day? | Dates hold 37% of the variance in the Mediterranean and 5% in the Pacific | **Differs between seas** |
| L4. Does it carry over to the next call? | Pacific: excess correlation +.20, p = .002, 28 dates. Mediterranean: +.07, p = .15, 57 dates | **Pacific only.** The plan asked for both |
| L5. Is the last gap alike within one caller? Dominica, other call types, no slow endings | Next call within 10 s by the same caller +.31, by another caller −.09. Difference +.41 (+.12 to +.69), p = .008, 14 dates | **Yes** |

A second program with ranks and medians gives the same answers to L1, L3 and L4. A third reading gives +.32 and −.02 for L5. Leaving out the commonest call type in each sea changes no answer.

## A habit or a passing state?

We asked this after L5, on the same Dominica calls. If each whale had its own way to end them, two of its calls would be alike however far apart they are.

| Time between two calls in one recording | Same caller | Another caller | Dates above 0 | p against shuffled labels |
| --- | ---: | ---: | --- | ---: |
| Up to 10 s | +.32 | −.02 | 10 of 14 | .005 |
| 10 to 30 s | +.16 | −.06 | 9 of 14 | .005 |
| 30 to 100 s | +.03 | −.06 | 8 of 13 | .015 |
| 100 to 1,000 s | −.09 | −.04 | 4 of 6 | .12 |

So in these call types it is a passing state and not a signature. A whale keeps the length of its last gap for some seconds and then lets it go.

The opening behaves differently. Calls of *different* whales in one recording share opening speed to some degree at every distance (+.10 to +.30), as if the setting had a tempo. They do not share endings.

## Where the variation goes

| Share of the variance of Ending | Mediterranean | Pacific |
| --- | ---: | ---: |
| Between dates: the group, its whales or the place | 37% | 5% |
| Between calls of one date | 63% | 95% |

Inside a date the last gap varies by 11% in the Mediterranean and 7% in the Pacific beyond what the opening predicts. Marking accounts for at most an eighth of that. Most of the rest changes from call to call for reasons we have not found.

## What to do with it

- Do not forecast a **slow** last gap from the speed of the opening. We have no better source to offer: the caller was not tested, and Mediterranean calls showed no clear carry-over from the call before.
- For `1+1+3` and similar calls off Dominica, the same caller's last call is a source for the last gap if it is less than about 30 s old. Another whale's call is not.
- In those Dominica calls, a test of the ending as a signal should first remove the caller's previous ending. Otherwise a run of calls by one whale looks like many independent cues.
- Two whales with the same opening speed are weak evidence of copying, because whales in one recording share it anyway.

**Next decisive test.** Slow endings of identified callers. That needs a collection with this call type and known callers, which none of the three used here is. For the Dominica calls, [#1404](https://github.com/DenisSergeevitch/whales2human/pull/1404) asks whether the ending changes with events.

## Limits

- L5 uses the local caller labels of the source table. Wrong labels would weaken it. A labeller who relied on rhythm could strengthen it. 51 codas credited to two wearers are left out. **That exclusion was added after the plan and the programs were committed** and after the first L5 figure had been seen. It changes little: +.308 against −.090, p = .0081 before, +.314 against −.090, p = .0080 after.
- L1, L3 and L4 cover calls with one slow last gap in the Mediterranean and the Pacific. L5 and the table by time cover Dominica calls whose last gap is at most 1.13 times the median opening gap. The two results must not be joined. An earlier version of this page did that in its headline and advice, and the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/1388) found it.
- The marking error comes from Dominica and is applied to the other seas.
- Dates come from a few social units, and some whales recur. All catalogues have served other questions here.
