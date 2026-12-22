# Which cases determine the duration forecast?

[Result and replay](../theories/failed/tempo-window.md) · [Initial plan](tempo-window-plan.md) · [Selection and count](tempo-window-count.md) · [Loss](tempo-window-loss.md) · [Comparison calls](tempo-window-center.md) · [Weights](tempo-window-weight.md) · [Support](tempo-window-support.md)

The first plan preceded these scores. All later checks respond to results we had seen. The appendix reports the sign, overlap and onset checks separately from the later exploration of small corrections. S19A line numbers include the header.

## Reconstructing the comparison

Use #473's development tags 106a, 114b, 119b, 061b, 078a, 085a and 090b. Later tags are 091b, 097a, 100b, 115b, 133b, 134a and 103a. Substitute 106b, 119a, 078c, 090a, 091a, 100a and 133a for their corresponding dates to form the alternative panel. Use a single tag per date. This yields 16 development choices and eight later choices, reusing many of the same observations. These counts describe sensitivity. They supply no replication-based confidence level.

Within tag and REC sort by TsTo then line. Use the supplied Whale role and guy_coda_type. Sum the first nClicks minus one intervals, up to 40. Times are integer multiples of 10⁻¹⁸ s in the first script and exact fractions in the second. B's immediately previous start must be strictly earlier by at most 15 s. For a1 require a different role and the same type as b0, a start at or after b0 starts and an end at least .5 s before b1. Prefer latest end, then highest line. Drop b0 and a1 if counts agree and all paired intervals differ by strictly less than 2 ms. For the overlap comparison require b1 to repeat the type and take the first subsequent same-type a2 of A from b1's start inclusive, breaking ties by lower line. Drop b1 and a2 under the same duplicate rule.

Fit d1−d0 by ordinary least squares, weighting each training case equally. History includes an intercept, d0 minus the mean of up to three prior same-type B durations starting up to 60 s before b0, and d0 minus its training mean by type. Missing differences are zero. Add duration of a1 minus d0 and, for the descriptive contrast, duration of a2 minus d0. Refit the means with the model. The contrast requires full rank and at least 15 cases. Development forecasts hold out the entire scored date. Later forecasts train on development only. Date omissions for prediction scores keep forecasts fixed. Omitting a date from the fitted contrast refits the regression.

The 3,933 series had no blank type and 14 problematic counts or intervals. None enter the primary overlap comparisons. Three appear among inputs or outcomes on five earlier starts, lines 465, 555 and 1802. A zero or truncated sequence can make supplied count a poor guide to valid gaps. Rebuilding 838 abbreviated section names on 061b from unique [S01](../SOURCES.md#s01-dominica-dialogues) REC values at the same onset gives 74, 724 and 40 calls in sections 002, 003 and 004. No change in used calls under any of the four main rules. The two tables come from the same recordings.

## How the sign moves

* Line 981 appears only under d1. Lines 348, 349, 965 and 1822 appear only under d0. Lines 348 and 349 share both A calls. The five discordant cases span only 061b and 085a. Allow their inclusion to vary separately, refitting on all 32 subsets, and the original and alternative contrasts are the minimum and maximum. Seventeen contrasts are positive.
* For width (1−p)d0 + p d1, increase p from zero to one. The fitted contrasts in order are +.06990, +.05832, +.05022, +.03335, −.03471 and −.03858. The sign shifts as 981 enters just above p = 2438717/4794024, about .509. Removing only 981 from the original roster also flips the sign. Deleting each outcome separately makes six of 164 contrasts positive. Deleting all comparisons containing a given line as b0, b1, a1 or a2 makes 24 of 499 positive. Such a line may still enter more distant history.
* For B role 1 the contrasts change from −.03679 to −.01098 (56 to 57). For all other B roles they change from +.02019 to +.17800 (108 to 110). Neither stratum switches sign. Eight of 16 development tag choices switch sign, six also shift by ≥.10. None of seven supported later choices switch. One later choice lacks support.
* The development contrasts for .5, .75, 1 and 1.25 times d0 are −.483, −.090, +.070 and +.026 on 96, 139, 167 and 181 cases. For .5, 1 and 1.5 s they are −.518, +.011 and +.065 on 83, 155 and 186 cases. The later contrasts remain negative on all seven primary settings.

On 102 of 164 original comparisons a full b1 gap ends before a2 starts. On 157 b1 ends before a2 ends. Split the outcome at the number of b1 gaps completed strictly before a2 starts, subtracting the corresponding early part of b0 and assigning the rest to a remainder. The original contrast decomposes into +.12020 and −.15878. At a2's second mark the parts give +.01921 and −.05779. A fixed split after one gap gives +.07412 and −.11270. Opposing contributions can cancel without establishing that either whale heard the other.

The second a2 mark falls at least 178.85 ms after b1 ends in every changing case. Requiring it before b1 ends makes the primary rosters agree at 132 and 25, contrasts −.04720 and −1.51403. Also require b1's second mark before a2 starts and the counts fall to 70 and 11. With more than 10 or 50 ms clearance on both comparisons there are 64 and 47 development cases. The development contrast moves from +.08345 at zero clearance to −.06929 and −.02614. Tag time is an imperfect proxy for acoustic arrival.

## Why a gain at onset may not measure pace

Only the onset roster uses the extra half-second guard on all previous B calls. The same-type subset with no a2 condition has 425 and 89 cases. The fitted cue reduces squared error against history by 10.44% and 10.17% there, but increases absolute error over repetition by 5.10% and 4.93%.

On all starts, the 57 development outcomes with a different supplied count from b0 account for .057385 s² of the .057567 s² improvement. Later there are 18 such outcomes and their contribution is −.001644 s². This split looks into the future. The count comparison of b0 and a1 in the main report uses the past only. At line 3232, the difference between the squared errors divided by 3 starts and 7 dates is .056082846 s², or 97.422% of the full .057566969 s² saving. The four other unequal input counts contribute .000858789 s² (1.492%). These shares use the original fits. Dropping 3232 only from scoring leaves a 10.47% gain after reweighting that date. Remove that outcome from training and scoring and the development gain over history drops from 33.03% to 9.08%. Omitting the open-ended type 10i leaves 8.16%. Both versions lose on later dates.

| Inputs added in order | Development MSE | Later MSE |
|---|---:|---:|
| History | .174297 | .030477 |
| Also b0 gap count | .061090 | .033622 |
| Also count difference of a1 from b0 | .014205 | .032294 |
| Also duration difference of a1 from b0 | .016806 | .032649 |

Removing questionable predictors leaves a 33.21% gain over history and a 5.30% loss. Removing questionable outcomes too gives a 33.38% gain and a 5.34% loss. Excluding training dates sharing a known tag wearer across views leaves gains of +.058512 and −.001480 s². Identity is incomplete. Restrict B to role 1 and both panels lose to history and repetition. Only four later dates qualify. On the full alternative tags the cue gains 15.87% against history in development and loses 6.58% later. No confidence test treats overlapping calls or co-recorded tags as independent.

## How close is close enough?

Write y = d1−d0 and D = duration of a1 minus d0. Move a fraction t of the way from d0 to a1. Against repetition, the squared saving is 2t mean(yD) − t² mean(D²). Take means within dates first. The best feasible t is mean(yD) / mean(D²) clipped to [0,1] if the denominator is positive. For absolute loss we check piecewise linear intervals with knots at y/D. The output also gives intervals toward the fitted forecasts. No fraction toward a1 on all starts yields 1% in both losses against repetition on both primary panels.

For the primary later dates the exact-arithmetic maximum of .644315% against repetition drops to zero without line 3901 and rises to 7.717% without 3906. Both are on 134a. Without line 2774 on 091b it reaches 2.274%. Among all eight later rosters the maxima are .255% to .644% with 091b and 1.832% to 2.958% with 091a. These checks deliberately use the answers. None justify excluding an inconvenient observation.

## Replacing the other call

The direct update shares d0 with the outcome difference. Even an unrelated target can help through regression toward a typical length. Compare at the same t against the median a1 duration of training opportunities of b0's type, and against drawing uniformly from the distinct a1 lines of that type. Average **errors** over those draws. Exclude the scored date. Use d0 if no such training call exists. The script also compares weighting by opportunity or by date, the mean, and B's older history. These controls have no claim to being biologically interchangeable.

At t = .07 the primary later result is sensitive to which types have comparison dates. Positive numbers favor the actual cue over drawing a substitute. The last two columns count training-by-test combinations with at least five scored dates where both losses improve, then where both also improve after every single test-date deletion with forecasts fixed.

| Cases | Training dates required | Primary n | Squared saving | Absolute saving | Both | With omissions |
|---|---:|---:|---:|---:|---:|---:|
| All starts | 0 | 110 | −1.36% | +.02% | 0/128 | 0/128 |
| All starts | 1 | 99 | −8.00% | −5.25% | 0/128 | 0/128 |
| All starts | 2 | 96 | +.42% | +2.60% | 58/96 | 0/96 |
| Repeat known after the fact | 0 | 89 | −4.59% | +6.38% | 68/128 | 0/128 |
| Repeat known after the fact | 1 | 84 | −64.29% | −23.05% | 0/128 | 0/128 |
| Repeat known after the fact | 2 | 83 | +10.46% | +16.50% | 96/96 | 96/96 |

Line 3172 on 103a is the only supported repeat on its date. Its seven comparison calls for 4R2 are all from 061b. Deleting only 3172 changes the one-date-minimum repeat result to 128/128 in both columns. The stricter requirement drops the same case on the primary repeat roster. Thus support and date composition cannot be separated by this example. Of 12 starts on 103a, the nine without donors get simple repetition for their substitute.

For this case let h = d0−d1, A = d0 minus the duration of a1, and B = d0 minus the substitute duration. Here B > A > h > 0. Substitute squared error minus actual-cue squared error equals t(B−A)[t(A+B)−2h]. All seven substitutes win for 0 < t < .14809, all lose above .21367. At .07 actual-cue error is 69.19 ms compared with at most 31.33 ms under substitution. The closer target is moved toward too little. This is a geometric property of a forecast, with no necessary biological interpretation.

The development result on all starts beats the distinct substitutes in both losses and through every date omission on all 16 rosters. Even with this advantage the five unequal-count starts have only four dates and there are no such starts later on the primary tags. The alternative later tags give two on one date. The frequent type 1+1+3 gives only four later dates on the primary roster, three for confirmed repeats. Neither the type nor B role 1 meets the five-date requirement there.

## Could any shared weight help?

For a substitute difference U from d0 the expected squared advantage of the real cue divided by t > 0 is 2 mean[y(D−U)] + t mean[U²−D²]. This is linear in t for either substitution, taking expectations over donors as appropriate. Intersect both positive intervals with the quadratic condition against repetition. Use one weight across dates within a roster, allowing different rosters different choices. In the omission check intersect with all single-date deletion intervals too.

On all primary later starts a fraction between approximately .3547 and .4088 can just improve on all three rivals. No fraction saves 1% against repetition there. Across all 128 later combinations, 64 can beat all three, 37 also meet 1%, and **none** survives all single-date omissions even for any strict improvement. All 16 earlier combinations can meet 1% through omissions. For later supported starts with equal prior counts, dropping only 103a leaves 64/128 capable of any gain over repetition and none reaching 1%. A hindsight type restriction changes this picture. The evidence limits this update on recorded starts, leaving other ways to predict pace open.
