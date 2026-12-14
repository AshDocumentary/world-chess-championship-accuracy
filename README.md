# World Chess Championship Accuracy

**Magnus Carlsen ranked first in all six experiments.** Across 56 games in the primary analysis, he averaged **7.88 centipawns lost per move**. Javokhir Sindarov placed second at **10.04** over 13 games.

How stable is that order? When we resampled whole games, **17 of 18 neighboring pairs** had a 95% interval for the difference that included zero. That includes the top two. Changing engine settings and changing the sample of games answer different questions.

[Download rankings](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_exclude14.csv) · [Compare six experiments](world-chess-championship-accuracy/stockfish19/results/ranking_comparison.csv) · [Methodology](world-chess-championship-accuracy/METHODOLOGY.md) · [Reproduce the results](#reproduce-the-results) · [Sources](world-chess-championship-accuracy/SOURCES.md)

## Primary ranking

We studied **19 champions** across **1,055 classical World Championship games** from 1886 to 2026, including appearances as challengers. The primary run used **Stockfish 19** and scored both colors from **move 15** to reduce the influence of opening preparation. That left 46,265 champion moves in 1,045 qualifying games.

**Lower ACPL is better.** Average centipawn loss measures how much the engine's evaluation worsened for the player making each move. Every eligible move has equal weight. We rank by unrounded scores.

**Change** compares this ranking with the original Stockfish 14 run from move 2. An up arrow means the player climbed. The last column shows the middle 95% of ranks across 10,000 whole-game bootstrap samples.

| Rank | Champion | ACPL | Change | Games | Moves | 95% rank interval |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Magnus Carlsen | 7.88 | — | 56 | 1,903 | 1–2 |
| 2 | Javokhir Sindarov | 10.04 | ↑ 1 | 13 | 382 | 1–9 |
| 3 | Viswanathan Anand | 12.54 | ↑ 3 | 87 | 2,129 | 2–10 |
| 4 | Gukesh Dommaraju | 12.59 | — | 27 | 820 | 2–13 |
| 5 | Ding Liren | 13.57 | — | 28 | 900 | 2–13 |
| 6 | Garry Kasparov | 13.68 | ↑ 1 | 193 | 4,641 | 3–10 |
| 7 | Anatoly Karpov | 13.87 | ↑ 1 | 191 | 5,056 | 3–11 |
| 8 | Vladimir Kramnik | 13.95 | ↓ 6 | 62 | 1,599 | 3–12 |
| 9 | Bobby Fischer | 14.42 | ↑ 1 | 20 | 626 | 2–15 |
| 10 | Tigran Petrosian | 15.10 | ↑ 1 | 67 | 2,079 | 4–13 |
| 11 | José Raúl Capablanca | 15.42 | ↓ 2 | 48 | 1,285 | 3–15 |
| 12 | Boris Spassky | 16.19 | — | 67 | 2,019 | 7–14 |
| 13 | Vasily Smyslov | 17.99 | — | 87 | 2,614 | 10–17 |
| 14 | Mikhail Botvinnik | 18.74 | — | 172 | 5,447 | 12–16 |
| 15 | Mikhail Tal | 20.04 | — | 42 | 1,408 | 11–17 |
| 16 | Alexander Alekhine | 20.12 | — | 140 | 4,370 | 13–17 |
| 17 | Emanuel Lasker | 20.48 | — | 102 | 3,513 | 13–17 |
| 18 | Max Euwe | 27.67 | — | 74 | 2,095 | 18–19 |
| 19 | Wilhelm Steinitz | 32.78 | — | 115 | 3,379 | 18–19 |

Two champions can appear in the same game, so the games column counts some games twice. Sindarov's rank interval spans first through ninth, illustrating how much uncertainty can accompany a small sample.

## What changed?

- **The engine mattered for Anand.** Viswanathan Anand placed sixth at every starting move with Stockfish 14 and third at every starting move with Stockfish 19.
- **The cutoff mattered for Fischer under one engine.** Bobby Fischer rose from tenth to seventh when Stockfish 14 began at move 15 instead of move 2. He placed ninth in all three Stockfish 19 runs.
- **The largest shift was Kramnik's.** Vladimir Kramnik moved from second in the original analysis to eighth in the primary analysis. Both the engine and the starting move changed between those runs.

[Compare every player's rank](world-chess-championship-accuracy/stockfish19/results/ranking_comparison.csv) · [Explore ranking stability](world-chess-championship-accuracy/stockfish19/results/rank_stability_report.md)

## How much confidence should we place in the order?

For **17 of the 18 adjacent pairs**, the 95% bootstrap interval for the ACPL difference included zero. Even the observed 2.15-centipawn gap between Carlsen and Sindarov had an interval from −2.43 to +7.16. Carlsen's consistent first place across settings and the uncertainty from game selection answer different questions.

Opening preparation can extend past move 14. Position difficulty, opponents, time controls and access to chess knowledge also vary across eras. These scores describe move accuracy in the sampled games. They cannot establish which player was the strongest in history.

[Paired differences](world-chess-championship-accuracy/stockfish19/results/paired_gaps.csv) · [Confidence intervals](world-chess-championship-accuracy/stockfish19/results/confidence_intervals.csv) · [Limitations](world-chess-championship-accuracy/stockfish19/results/research_limitations.md)

## Audit and limitations

The audit reproduced **114 player summaries** from **88,656 recorded moves**. It checked the saved evaluations, formulas and rankings without repeating the engine searches.

- **Weighting matters.** Giving each game equal weight changed 12 of 19 places. Carlsen and Sindarov remained first and second.
- **Separate searches can disagree.** About 25.1% of moves matching Stockfish 19's first choice still received a positive loss when the engine evaluated the next position independently. Assigning those moves zero loss in a sensitivity test moved Fischer from ninth to fifth and Kramnik from eighth to sixth. The top four stayed in order.
- **Samples differ.** The primary analysis includes 13 games for Sindarov and 193 for Kasparov. White accounts for 71.5% of Sindarov's scored moves. ACPL does not adjust for color balance or position difficulty.
- **Search logs have limits.** The original analysis did not explicitly filter UCI upper and lower bounds. It retained no complete per-position UCI transcripts.

[Audit report](world-chess-championship-accuracy/stockfish19/results/verification/audit_report.md) · [Research limitations](world-chess-championship-accuracy/stockfish19/results/research_limitations.md) · [Planned improvements](CHANGELOG.md)

## Experiment design

Each cell links to a complete ranking. Compare across a row to isolate the opening cutoff or down a column to hold the scored moves fixed. The engines use different evaluation scales, so compare ranks across versions and ACPL within a version.

| Engine | From move 2 | From move 11 | From move 15 |
|---|---|---|---|
| Stockfish 14 | [A · Original](world-chess-championship-accuracy/stockfish14/results/rankings_stockfish14_original.csv) | [B](world-chess-championship-accuracy/stockfish14/results/rankings_stockfish14_exclude10.csv) | [C](world-chess-championship-accuracy/stockfish14/results/rankings_stockfish14_exclude14.csv) |
| Stockfish 19 | [D](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_original.csv) | [E](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_exclude10.csv) | [**F · Primary**](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_exclude14.csv) |
| Qualifying games | 1,055 | 1,053 | 1,045 |

Both engines targeted 100,000 nodes per position with one search thread and an 8 MiB hash. We capped evaluations at ±1,000 centipawns and counted improvements as zero loss. For example, if White's evaluation rises from +0.31 to +1.29 after Black moves, Black loses 98 centipawns on that move.

[Scoring and bootstrap method](world-chess-championship-accuracy/METHODOLOGY.md) · [Stockfish 14 settings](world-chess-championship-accuracy/stockfish14/config/engine.json) · [Stockfish 19 settings](world-chess-championship-accuracy/stockfish19/config/engine.json)

## Reproduce the results

Start at the repository root with Python 3.13 in a fresh environment and assertions enabled. The first command enters the nested [research folder](world-chess-championship-accuracy). After installing the dependencies, you can run both checks offline using the saved engine output.

```bash
cd world-chess-championship-accuracy
python -m pip install -r requirements.txt
python stockfish19/scripts/check_games.py
python stockfish19/scripts/reproduce.py
```

The first script checks the complete PGN moves against the game ledger. The second works in a temporary directory, checks both engines' saved scores, runs the independent statistical audit and compares all six regenerated rankings with the published CSVs.

A successful run ends with

```text
PASS: 88,656 observations, six ranking files, 114 player summaries.
```

The 88,656 observations include both colors and all opponents from move 2. The smaller primary sample counts only eligible moves by the 19 champions from move 15.

## Repository guide

| To inspect | Open |
|---|---|
| Game records and selection | [PGN](world-chess-championship-accuracy/stockfish19/games/championships.pgn) · [Game ledger](world-chess-championship-accuracy/stockfish19/games/games.csv) · [24 exclusions](world-chess-championship-accuracy/stockfish19/games/excluded.csv) |
| Raw engine output | [Stockfish 14 positions](world-chess-championship-accuracy/stockfish14/results/unified_stockfish_analysis.csv) · [Paired move evaluations](world-chess-championship-accuracy/stockfish19/results/move_evaluations.csv) |
| Analysis code | [Stockfish 14 scripts](world-chess-championship-accuracy/stockfish14/scripts) · [Stockfish 19 and comparison scripts](world-chess-championship-accuracy/stockfish19/scripts) |
| Independent checks | [Audit report](world-chess-championship-accuracy/stockfish19/results/verification/audit_report.md) · [Execution log](world-chess-championship-accuracy/stockfish19/results/verification/analysis_progress.log) · [Verification results](world-chess-championship-accuracy/stockfish19/results/verification/statistics.json) · [SHA-256 checksums](world-chess-championship-accuracy/SHA256SUMS.txt) · [Changelog](CHANGELOG.md) |

Both engine folders contain the same complete game records. Match the PGN `GameID` to `game` in the evaluation CSV, then use `ply` to identify one player's move. To rebuild the clean PGNs from the ledger, stay in the research folder and run `python stockfish14/scripts/export_games.py`.

<details>
<summary>Optional Windows instructions for rerunning the engine searches</summary>

For a fresh engine run on Windows, stay in the research folder. Run `python stockfish19/scripts/reproduce.py --stage` once to create an ignored work directory containing the historical layout. Supply the pinned archive in work/research/evidence/historical.zip and the matching binaries separately. See [sources](world-chess-championship-accuracy/SOURCES.md) and the engine hashes. The work directory is for generated files. The bundled reports refer to the original run.

1. Place the original SF14 build at work/sf14/Stockfish-sf_14/src/stockfish.exe. From work/unified run python unify.py then python publish_unified.py. The optional early pilot cache may be absent.
2. Place the official SF19 release archive at work/improved/sf19.zip and the extracted executable under work/improved/sf19/stockfish/. From work/improved run python check.py, python run.py --full, python export.py, python metrics.py and python publish.py in sequence. Use fresh caches. The historical scripts check exact executable hashes. `publish.py` skips the private zip-packaging helper when `package_results.py` is absent.
3. To run the optional UCI replay script (`stockfish19/scripts/verification/replay.py`) against a staged work directory containing both engine binaries and databases, run `python verification/replay.py` from `work/improved`; it reads either `engine_configuration.json` (generated by `run.py`) or the published `stockfish19/config/engine.json`, `stockfish14/config/engine.json`, and `stockfish19/config/latest.json`.
4. The original private databases, third-party annotated PGNs, software binaries, weights, environments and media are excluded. The statistical reproduction and ledger checks were tested for this distribution. The engine searches were not repeated for packaging.

</details>

## Sources and reuse

The game ledger draws on the championship archive maintained by michael1241 and contributors from Lichess studies. The included PGNs contain the verified main lines without third-party annotations. See [SOURCES.md](world-chess-championship-accuracy/SOURCES.md) for the pinned archive, engine releases, attribution and redistribution notes.
