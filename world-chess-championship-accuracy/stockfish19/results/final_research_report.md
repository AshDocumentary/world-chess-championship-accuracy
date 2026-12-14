# Championship move accuracy after move 14

**Magnus Carlsen ranks first** at 7.884 average centipawn loss, followed by Javokhir Sindarov at 10.039. Their observed gap is 2.155 cp per move. Its paired 95% bootstrap interval is -2.428 to 7.165 cp. The estimate describes the decisions in this archive under a fixed search limit.

The primary result, F, uses Stockfish 19 at 100,000 nodes from White's 15th move. It counts 46,265 decisions by the 19 champions. All 1,055 games were audited. Ten ended before a qualifying decision. This is an independent study of championship accuracy.

**How much did the opening matter?** With Stockfish 19 fixed, removing the first 14 moves per side increased ACPL for 19 of 19 champions. The median increase was +2.698 cp. Just 8 champions changed places. Moving the cutoff from ten full moves to fourteen left the top three unchanged. The measured loss is sensitive to the cutoff even where the order holds.

**How much did the engine matter?** At the original cutoff the version switch moved 11 players, averaging 1.05 places in absolute terms. With both changes applied, 8 players moved and the rank correlation with the original was 0.953. Effects can offset each other. Ding went from fifth in A to eighth in D and back to fifth in F. Carlsen led all six tests, but the paired interval against Sindarov spans zero. Sindarov contributed only 13 games.

## Primary result

| F | Champion | ACPL | 95% interval | Rank interval | Games | Moves | Best move % | Gain vs A |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Magnus Carlsen | 7.884 | 6.51–9.36 | 1–2 | 56 | 1903 | 62.3 | +0 |
| 2 | Javokhir Sindarov | 10.039 | 5.72–14.81 | 1–9 | 13 | 382 | 62.6 | +1 |
| 3 | Viswanathan Anand | 12.544 | 10.25–15.13 | 2–10 | 87 | 2129 | 63.1 | +3 |
| 4 | Gukesh Dommaraju | 12.594 | 8.21–18.58 | 2–13 | 27 | 820 | 56.7 | +0 |
| 5 | Ding Liren | 13.569 | 10.21–17.78 | 2–13 | 28 | 900 | 58.2 | +0 |
| 6 | Garry Kasparov | 13.679 | 11.99–15.46 | 3–10 | 193 | 4641 | 60.5 | +1 |
| 7 | Anatoly Karpov | 13.874 | 12.22–15.56 | 3–11 | 191 | 5056 | 59.7 | +1 |
| 8 | Vladimir Kramnik | 13.947 | 10.82–17.40 | 3–12 | 62 | 1599 | 62.9 | -6 |
| 9 | Bobby Fischer | 14.417 | 9.47–19.69 | 2–15 | 20 | 626 | 60.9 | +1 |
| 10 | Tigran Petrosian | 15.096 | 12.68–17.69 | 4–13 | 67 | 2079 | 54.5 | +1 |
| 11 | José Raúl Capablanca | 15.419 | 11.00–20.34 | 3–15 | 48 | 1285 | 56.9 | -2 |
| 12 | Boris Spassky | 16.188 | 13.59–18.88 | 7–14 | 67 | 2019 | 55.4 | +0 |
| 13 | Vasily Smyslov | 17.990 | 15.34–21.00 | 10–17 | 87 | 2614 | 56.7 | +0 |
| 14 | Mikhail Botvinnik | 18.737 | 16.90–20.78 | 12–16 | 172 | 5447 | 58.3 | +0 |
| 15 | Mikhail Tal | 20.043 | 16.43–24.09 | 11–17 | 42 | 1408 | 56.8 | +0 |
| 16 | Alexander Alekhine | 20.125 | 18.29–22.04 | 13–17 | 140 | 4370 | 58.5 | +0 |
| 17 | Emanuel Lasker | 20.475 | 17.94–23.15 | 13–17 | 102 | 3513 | 55.1 | +0 |
| 18 | Max Euwe | 27.675 | 23.84–31.93 | 18–19 | 74 | 2095 | 55.4 | +0 |
| 19 | Wilhelm Steinitz | 32.783 | 29.11–36.76 | 18–19 | 115 | 3379 | 53.9 | +0 |

Lower ACPL ranks higher. Ranks use unrounded values. Intervals reflect resampling whole games. A positive gain means a move toward first place. The complete tables include dispersion, threshold rates and equal-game averages.

## Nine questions

1. **Does Carlsen remain first?** Yes. Carlsen goes from #1 in A to #1 in F (7.88 ACPL, 56 games). Carlsen takes first place in 78.8% of the resamples.
2. **What changes when the openings are removed?** A→C moves 9 of 19 champions, with a mean absolute shift of 0.74 places and Spearman ρ = 0.975. D→F moves 8 of 19 champions, with a mean absolute shift of 0.63 places and Spearman ρ = 0.981. See the within-engine table below for score changes.
3. **Do the earlier champions improve?** Fischer goes from #10 in A to #9 in F (14.42 ACPL, 20 games). Kasparov goes from #7 in A to #6 in F (13.68 ACPL, 193 games). Capablanca goes from #9 in A to #11 in F (15.42 ACPL, 48 games). The six-column table separates their cutoff and engine changes.
4. **Where do recent champions finish?** Gukesh goes from #4 in A to #4 in F (12.59 ACPL, 27 games). Ding goes from #5 in A to #5 in F (13.57 ACPL, 28 games). Sindarov goes from #3 in A to #2 in F (10.04 ACPL, 13 games). The size of each player's sample matters when interpreting those places.
5. **Who moves furthest?** The largest A→F changes are Anand (+3) and Kramnik (-6). With SF19 held fixed, the D→F extremes are Ding (+3) and Kramnik, Kasparov (-2).
6. **How much does the engine matter?** A→D moves 11 of 19 champions, with a mean absolute shift of 1.05 places and Spearman ρ = 0.956. B→E moves 12 of 19 champions, with a mean absolute shift of 0.95 places and Spearman ρ = 0.972. C→F moves 11 of 19 champions, with a mean absolute shift of 1.05 places and Spearman ρ = 0.961. These comparisons keep the moves fixed and use order because centipawn calibration differs.
7. **Which gaps are distinguishable?** The leader's paired interval against the runner-up includes zero. Across F, 17 of the 18 adjacent intervals include zero. Individual 95% intervals overlap in 100 of 171 pairs. These are exploratory, pointwise checks. Tiny differences deserve little weight even when a point estimate determines the order.
8. **Do 10 and 14 moves agree?** B→C moves 4 of 19 champions, with a mean absolute shift of 0.21 places and Spearman ρ = 0.996. E→F moves 6 of 19 champions, with a mean absolute shift of 0.32 places and Spearman ρ = 0.995. The largest E→F changes are Ding, Karpov, Tal (+1) and Kramnik, Kasparov, Alekhine (-1).
9. **What can we conclude?** The comparison describes how closely championship decisions agree with a specific finite search. Removing early moves reduces the direct contribution of prepared play. Theory can continue past move 14. Different opponents, difficulty, training and sample sizes prevent a causal era adjustment or a finding about all-time greatness.

## How to read the six tests

| Test | Engine | Start ply | Games with moves | All decisions | Champion decisions |
| --- | --- | --- | --- | --- | --- |
| A | SF14 | 3 | 1055 | 88656 | 67178 |
| B | SF14 | 21 | 1053 | 69667 | 52671 |
| C | SF14 | 29 | 1045 | 61270 | 46265 |
| D | SF19 | 3 | 1055 | 88656 | 67178 |
| E | SF19 | 21 | 1053 | 69667 | 52671 |
| F | SF19 | 29 | 1045 | 61270 | 46265 |

| Champion | A | B | C | D | E | F | A→F gain | 95% gain range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Magnus Carlsen | 1 | 1 | 1 | 1 | 1 | 1 | +0 | -1 to 1 |
| Vladimir Kramnik | 2 | 5 | 5 | 6 | 7 | 8 | -6 | -7 to 0 |
| Javokhir Sindarov | 3 | 2 | 2 | 2 | 2 | 2 | +1 | 0 to 8 |
| Gukesh Dommaraju | 4 | 3 | 3 | 5 | 4 | 4 | +0 | -3 to 4 |
| Ding Liren | 5 | 4 | 4 | 8 | 6 | 5 | +0 | -4 to 2 |
| Viswanathan Anand | 6 | 6 | 6 | 3 | 3 | 3 | +3 | -2 to 5 |
| Garry Kasparov | 7 | 7 | 8 | 4 | 5 | 6 | +1 | -4 to 2 |
| Anatoly Karpov | 8 | 9 | 10 | 7 | 8 | 7 | +1 | -2 to 3 |
| José Raúl Capablanca | 9 | 10 | 9 | 10 | 11 | 11 | -2 | -5 to 2 |
| Bobby Fischer | 10 | 8 | 7 | 9 | 9 | 9 | +1 | -4 to 4 |
| Tigran Petrosian | 11 | 11 | 11 | 11 | 10 | 10 | +1 | -3 to 3 |
| Boris Spassky | 12 | 12 | 12 | 12 | 12 | 12 | +0 | -2 to 3 |
| Vasily Smyslov | 13 | 13 | 13 | 13 | 13 | 13 | +0 | -2 to 3 |
| Mikhail Botvinnik | 14 | 14 | 14 | 14 | 14 | 14 | +0 | -2 to 1 |
| Mikhail Tal | 15 | 15 | 15 | 16 | 16 | 15 | +0 | -2 to 3 |
| Alexander Alekhine | 16 | 17 | 17 | 15 | 15 | 16 | +0 | -1 to 2 |
| Emanuel Lasker | 17 | 16 | 16 | 17 | 17 | 17 | +0 | -1 to 2 |
| Max Euwe | 18 | 18 | 18 | 18 | 18 | 18 | +0 | -1 to 0 |
| Wilhelm Steinitz | 19 | 19 | 19 | 19 | 19 | 19 | +0 | 0 to 1 |

## What happens to scores within each engine?

Each row summarizes 19 player-level changes, later minus earlier. The median gives each champion one vote. A higher ACPL means greater measured loss. The sample changes at each cutoff.

| Test | Higher ACPL | Median change (cp) | Range (cp) | Change CI includes 0 |
| --- | --- | --- | --- | --- |
| A→B | 19 | +2.328 | +0.461 to +4.536 | 1 |
| A→C | 19 | +3.051 | +0.440 to +5.516 | 2 |
| B→C | 18 | +0.715 | -0.021 to +1.270 | 8 |
| D→E | 19 | +1.973 | +0.683 to +3.962 | 0 |
| D→F | 19 | +2.698 | +0.925 to +5.550 | 1 |
| E→F | 18 | +0.700 | -0.016 to +1.588 | 4 |

## Weighting check

Giving every contributing game equal weight puts Magnus Carlsen first and changes 12 of 19 ranks in F. The largest absolute change in average loss is for Gukesh Dommaraju (+2.693 cp, game minus move). Move weighting remains primary.

For all 15 correlations, adjacent gaps and equal-game ranks, see [rank stability](rank_stability_report.md). See [methods](methodology.md), [validation](dataset_validation.md) and [limitations](research_limitations.md) for the scoring rules, archive scope and interpretation.
