# Stockfish 14 and the 19 classical world champions

Magnus Carlsen recorded the lowest average centipawn loss in classical title games under a common 100,000-node search. The ranking describes these games. It cannot establish overall playing strength across eras.

| Rank | Champion | Games | Decisions | ACPL | Game resampling range (95%) |
|---:|---|---:|---:|---:|---:|
| 1 | Magnus Carlsen | 56 | 2631 | 12.561 | 11.09–14.20 |
| 2 | Vladimir Kramnik | 65 | 2437 | 16.032 | 13.96–18.31 |
| 3 | Javokhir Sindarov | 13 | 551 | 16.038 | 11.71–20.60 |
| 4 | Gukesh Dommaraju | 27 | 1171 | 16.652 | 12.66–21.57 |
| 5 | Ding Liren | 28 | 1264 | 16.664 | 13.36–20.41 |
| 6 | Viswanathan Anand | 88 | 3270 | 16.857 | 14.70–19.16 |
| 7 | Garry Kasparov | 197 | 7196 | 16.953 | 15.62–18.29 |
| 8 | Anatoly Karpov | 194 | 7577 | 17.496 | 16.09–18.92 |
| 9 | José Raúl Capablanca | 48 | 1909 | 18.045 | 14.64–21.95 |
| 10 | Bobby Fischer | 20 | 886 | 18.165 | 13.31–23.68 |
| 11 | Tigran Petrosian | 69 | 2968 | 18.413 | 16.26–20.66 |
| 12 | Boris Spassky | 67 | 2890 | 20.024 | 17.39–22.78 |
| 13 | Vasily Smyslov | 89 | 3767 | 21.941 | 19.74–24.31 |
| 14 | Mikhail Botvinnik | 177 | 7734 | 22.152 | 20.56–23.84 |
| 15 | Mikhail Tal | 42 | 1954 | 24.211 | 20.85–27.79 |
| 16 | Alexander Alekhine | 140 | 6190 | 24.418 | 22.58–26.30 |
| 17 | Emanuel Lasker | 102 | 4839 | 24.757 | 22.45–27.11 |
| 18 | Max Euwe | 75 | 3070 | 30.359 | 27.32–33.62 |
| 19 | Wilhelm Steinitz | 115 | 4874 | 36.733 | 33.61–40.00 |

## Search sensitivity
| Target nodes | Rank correlation vs 350k | Median score difference in cp | Mean player ACPL deviation | Positions/s |
|---:|---:|---:|---:|---:|
| 100000 | 0.970 | 13 | 2.472 | 24.6 |
| 200000 | 0.935 | 9 | 1.666 | 10.7 |
| 350000 | 1.000 | 0 | 0.000 | 8.5 |

The pilot covers 73 games. The 100,000 versus 350,000 node comparison reverses 3 of the 29 pairs separated by at most one ACPL in the full ranking. Compare only matched pilot scores when judging search sensitivity.

## Close results
Gap = second player minus first. A resampling range spanning zero suggests the observed order depends on which games are included.

| First | Second | Full gap | 95% range | Pilot gap at 100,000 | Pilot gap at 350,000 |
|---|---|---:|---:|---:|---:|
| Vladimir Kramnik | Javokhir Sindarov | 0.006 | -4.78 to 5.11 | -9.068 | -6.364 |
| Vladimir Kramnik | Gukesh Dommaraju | 0.620 | -3.98 to 5.94 | -9.809 | -6.502 |
| Vladimir Kramnik | Ding Liren | 0.632 | -3.39 to 4.88 | -11.418 | -8.809 |
| Vladimir Kramnik | Viswanathan Anand | 0.825 | -2.00 to 3.70 | -9.571 | -7.277 |
| Vladimir Kramnik | Garry Kasparov | 0.921 | -1.69 to 3.37 | -4.044 | -1.847 |
| Javokhir Sindarov | Gukesh Dommaraju | 0.614 | -4.20 to 6.08 | -0.741 | -0.138 |
| Javokhir Sindarov | Ding Liren | 0.626 | -5.05 to 6.26 | -2.350 | -2.446 |
| Javokhir Sindarov | Viswanathan Anand | 0.819 | -4.22 to 5.76 | -0.504 | -0.913 |
| Javokhir Sindarov | Garry Kasparov | 0.914 | -3.91 to 5.47 | 5.023 | 4.517 |
| Gukesh Dommaraju | Ding Liren | 0.012 | -4.91 to 4.73 | -1.609 | -2.307 |
| Gukesh Dommaraju | Viswanathan Anand | 0.205 | -5.26 to 4.82 | 0.237 | -0.775 |
| Gukesh Dommaraju | Garry Kasparov | 0.301 | -4.77 to 4.54 | 5.764 | 4.655 |
| Gukesh Dommaraju | Anatoly Karpov | 0.845 | -4.33 to 5.07 | 9.051 | 7.727 |
| Ding Liren | Viswanathan Anand | 0.193 | -4.18 to 4.27 | 1.846 | 1.533 |
| Ding Liren | Garry Kasparov | 0.289 | -3.73 to 3.87 | 7.373 | 6.963 |
| Ding Liren | Anatoly Karpov | 0.833 | -3.19 to 4.40 | 10.660 | 10.034 |
| Viswanathan Anand | Garry Kasparov | 0.096 | -2.51 to 2.64 | 5.527 | 5.430 |
| Viswanathan Anand | Anatoly Karpov | 0.640 | -2.07 to 3.28 | 8.814 | 8.502 |
| Garry Kasparov | Anatoly Karpov | 0.544 | -0.70 to 1.76 | 3.287 | 3.072 |
| Anatoly Karpov | José Raúl Capablanca | 0.549 | -3.15 to 4.73 | -13.134 | -11.693 |
| Anatoly Karpov | Bobby Fischer | 0.668 | -4.40 to 6.42 | -2.697 | -2.680 |
| Anatoly Karpov | Tigran Petrosian | 0.917 | -1.66 to 3.61 | -12.658 | -11.851 |
| José Raúl Capablanca | Bobby Fischer | 0.120 | -6.09 to 6.78 | 10.437 | 9.013 |
| José Raúl Capablanca | Tigran Petrosian | 0.368 | -4.05 to 4.46 | 0.476 | -0.159 |
| Bobby Fischer | Tigran Petrosian | 0.248 | -5.74 to 5.56 | -9.961 | -9.172 |
| Vasily Smyslov | Mikhail Botvinnik | 0.211 | -2.08 to 2.43 | -2.718 | -4.811 |
| Mikhail Tal | Alexander Alekhine | 0.207 | -3.79 to 4.06 | -4.817 | -4.599 |
| Mikhail Tal | Emanuel Lasker | 0.546 | -3.75 to 4.66 | -2.435 | 1.604 |
| Alexander Alekhine | Emanuel Lasker | 0.339 | -2.67 to 3.34 | 2.382 | 6.203 |

See [methodology](methodology.md), [all pairwise comparisons](pairwise_uncertainty.csv), [validation](data_validation.md) and [source register](../../SOURCES.md). For documentary use, identify classical World Championship games and ACPL in the opening explanation. Treat tightly clustered players as peers.
