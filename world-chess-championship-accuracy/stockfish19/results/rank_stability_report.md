# How sensitive is the order?

| Change | Spearman ρ | Ranks changed | Mean absolute shift | Maximum | Largest gains and losses |
| --- | --- | --- | --- | --- | --- |
| A→B | 0.9825 | 9 | 0.63 | 3 | Fischer (+2) and Kramnik (-3) |
| A→C | 0.9754 | 9 | 0.74 | 3 | Fischer (+3) and Kramnik (-3) |
| B→C | 0.9965 | 4 | 0.21 | 1 | Capablanca, Fischer (+1) and Kasparov, Karpov (-1) |
| D→E | 0.9912 | 7 | 0.42 | 2 | Ding (+2) and Kramnik, Kasparov, Karpov, Capablanca (-1) |
| D→F | 0.9807 | 8 | 0.63 | 3 | Ding (+3) and Kramnik, Kasparov (-2) |
| E→F | 0.9947 | 6 | 0.32 | 1 | Ding, Karpov, Tal (+1) and Kramnik, Kasparov, Alekhine (-1) |
| A→D | 0.9561 | 11 | 1.05 | 4 | Anand, Kasparov (+3) and Kramnik (-4) |
| B→E | 0.9719 | 12 | 0.95 | 3 | Anand (+3) and Kramnik, Ding (-2) |
| C→F | 0.9614 | 11 | 1.05 | 3 | Anand, Karpov (+3) and Kramnik (-3) |
| A→F | 0.9526 | 8 | 0.84 | 6 | Anand (+3) and Kramnik (-6) |
| A→E | 0.9579 | 10 | 0.95 | 5 | Anand (+3) and Kramnik (-5) |
| B→D | 0.9561 | 10 | 1.05 | 4 | Anand, Kasparov (+3) and Ding (-4) |
| B→F | 0.9737 | 11 | 0.84 | 3 | Anand (+3) and Kramnik (-3) |
| C→D | 0.9421 | 11 | 1.26 | 4 | Kasparov (+4) and Ding (-4) |
| C→E | 0.9596 | 12 | 1.16 | 3 | Anand, Kasparov (+3) and Kramnik, Ding, Capablanca, Fischer (-2) |

A, B and C use Stockfish 14. D, E and F use Stockfish 19. Within each group the first scored plies are 3, 21 and 29. Positive gains move toward first. Mixed comparisons that change both factors cannot isolate either. Spearman measures ordering and can remain high even if two neighbors swap places.

## Primary adjacent pairs

The gap equals the second player's ACPL minus the first's. A positive gap favors the first. These are paired intervals across 10,000 resamples, preserving any games the players share. The following players have a gap interval against the leader that includes zero across all head-to-leader comparisons in F — Sindarov.

| First | Second | Gap (cp) | 95% gap interval | Contains 0 | Individual CIs overlap | First lower % |
| --- | --- | --- | --- | --- | --- | --- |
| Magnus Carlsen | Javokhir Sindarov | 2.155 | -2.428 to 7.165 | True | True | 80.3 |
| Javokhir Sindarov | Viswanathan Anand | 2.505 | -2.959 to 7.604 | True | True | 83.4 |
| Viswanathan Anand | Gukesh Dommaraju | 0.050 | -5.114 to 6.452 | True | True | 48.5 |
| Gukesh Dommaraju | Ding Liren | 0.975 | -4.697 to 6.465 | True | True | 65.5 |
| Ding Liren | Garry Kasparov | 0.110 | -4.439 to 3.941 | True | True | 52.3 |
| Garry Kasparov | Anatoly Karpov | 0.195 | -1.609 to 1.908 | True | True | 57.6 |
| Anatoly Karpov | Vladimir Kramnik | 0.072 | -3.525 to 3.951 | True | True | 50.6 |
| Vladimir Kramnik | Bobby Fischer | 0.470 | -5.561 to 6.748 | True | True | 55.5 |
| Bobby Fischer | Tigran Petrosian | 0.679 | -5.083 to 6.205 | True | True | 60.1 |
| Tigran Petrosian | José Raúl Capablanca | 0.323 | -4.745 to 5.894 | True | True | 53.9 |
| José Raúl Capablanca | Boris Spassky | 0.769 | -4.810 to 6.018 | True | True | 61.8 |
| Boris Spassky | Vasily Smyslov | 1.803 | -1.939 to 5.708 | True | True | 82.0 |
| Vasily Smyslov | Mikhail Botvinnik | 0.746 | -2.037 to 3.444 | True | True | 70.4 |
| Mikhail Botvinnik | Mikhail Tal | 1.306 | -2.120 to 5.093 | True | True | 76.9 |
| Mikhail Tal | Alexander Alekhine | 0.082 | -4.311 to 4.099 | True | True | 51.7 |
| Alexander Alekhine | Emanuel Lasker | 0.350 | -2.875 to 3.611 | True | True | 58.9 |
| Emanuel Lasker | Max Euwe | 7.200 | 2.628 to 12.109 | False | False | 99.9 |
| Max Euwe | Wilhelm Steinitz | 5.108 | -0.497 to 10.551 | True | True | 96.3 |

## Rank ranges and weighting in F

| Champion | Rank | 95% rank range | Same rank % | First % | Top 3 % | Equal-game ACPL | Equal-game rank |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Magnus Carlsen | 1 | 1–2 | 78.83 | 78.83 | 99.96 | 7.42 | 1 |
| Javokhir Sindarov | 2 | 1–9 | 46.49 | 19.32 | 80.83 | 9.70 | 2 |
| Viswanathan Anand | 3 | 2–10 | 20.88 | 0.03 | 28.08 | 12.94 | 5 |
| Gukesh Dommaraju | 4 | 2–13 | 13.53 | 1.23 | 39.59 | 15.29 | 10 |
| Ding Liren | 5 | 2–13 | 13.53 | 0.05 | 13.79 | 16.07 | 11 |
| Garry Kasparov | 6 | 3–10 | 19.13 | 0.00 | 3.97 | 12.65 | 3 |
| Anatoly Karpov | 7 | 3–11 | 20.15 | 0.00 | 2.55 | 13.03 | 6 |
| Vladimir Kramnik | 8 | 3–12 | 11.16 | 0.00 | 9.34 | 12.88 | 4 |
| Bobby Fischer | 9 | 2–15 | 8.92 | 0.52 | 15.36 | 14.46 | 8 |
| Tigran Petrosian | 10 | 4–13 | 20.26 | 0.00 | 0.95 | 15.16 | 9 |
| José Raúl Capablanca | 11 | 3–15 | 12.53 | 0.02 | 5.47 | 13.53 | 7 |
| Boris Spassky | 12 | 7–14 | 24.74 | 0.00 | 0.11 | 16.55 | 12 |
| Vasily Smyslov | 13 | 10–17 | 32.38 | 0.00 | 0.00 | 18.05 | 13 |
| Mikhail Botvinnik | 14 | 12–16 | 39.81 | 0.00 | 0.00 | 19.74 | 15 |
| Mikhail Tal | 15 | 11–17 | 20.01 | 0.00 | 0.00 | 20.42 | 16 |
| Alexander Alekhine | 16 | 13–17 | 36.01 | 0.00 | 0.00 | 19.39 | 14 |
| Emanuel Lasker | 17 | 13–17 | 39.00 | 0.00 | 0.00 | 20.65 | 17 |
| Max Euwe | 18 | 18–19 | 95.81 | 0.00 | 0.00 | 28.70 | 18 |
| Wilhelm Steinitz | 19 | 18–19 | 96.30 | 0.00 | 0.00 | 34.68 | 19 |

[All interval overlaps by name](confidence_intervals.csv) · [All 1,026 pair comparisons](paired_gaps.csv) · [All paired changes](effects.csv). These intervals describe game-selection uncertainty only. Repeated matches, correlated games and the number of comparisons limit statistical interpretation.
