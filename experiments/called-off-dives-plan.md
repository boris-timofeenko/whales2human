# Plan · Does another whale's coda call off a dive that has begun?

Question and stop rules, pushed before any dive was counted. Exact definitions follow in this file. They are fixed on depth alone, before the times of the codas are opened.

## Question

A coda is a short pattern of clicks. **When a whale has started down and hears another whale's coda, does it turn back to the surface more often?** T-514 asked about the time left at the surface and T-1284 about the depth where hunting clicks begin. Nobody asked about breaking off a dive. The idea came from a separate model (OpenAI GPT-6.2) that had not seen our results.

## Data

Depth and pitch of the Dominica tags ([S06](../SOURCES.md#s06-depth-and-posture)) and the codas of other whales on the same tags ([S19A](../SOURCES.md#s19a-retagged-deployment)). Both have been used many times, so this is exploratory.

## What would change the answer

Whales turn back more often after a coda heard on the way down than at the same depth and speed without one.

## Stop rules

1. **Too few dives.** Fewer than 20 dives called off, or fewer than five whales with one: no score.
2. **Too few codas.** Fewer than 10 descents, called off or not, during which another whale's coda was heard: no score.
3. **One score.** No second cut of these recordings, whatever it says.

## Definitions, fixed on depth alone

- **A dive has begun** when the whale leaves the top 10 m and reaches 30 m as fast as its hunting dives do: faster than the slowest 5% of all descents that go below 300 m.
- **Called off** means back above 10 m without having passed 150 m.
- **Heard on the way down** means that another whale's coda starts after the whale left 10 m and before it passed 150 m or turned.

The counts for the stop rules come from [called_off_dives.py](called_off_dives.py), on all 27 tags with public depth. It does not print whether the dives with a coda are the ones that were called off.
