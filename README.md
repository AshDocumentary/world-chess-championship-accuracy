# World Chess Championship Accuracy

**Does the leaderboard change when Stockfish skips the opening?** We compared 19 world champions across 1,055 classical World Chess Championship games from 1886 to 2026. We ran the comparison six ways, using two versions of Stockfish and three starting moves.

**Magnus Carlsen finished first in all six rankings.** In the primary analysis, Stockfish 19 scored his 1,903 moves at an average loss of **7.88 centipawns per move**. The results are much less conclusive about the exact order of the field.

[Rankings CSV](stockfish19/results/rankings_new_stockfish_exclude14.csv) · [All six experiments](stockfish19/results/ranking_comparison.csv) · [Methodology](METHODOLOGY.md) · [Research report](stockfish19/results/final_research_report.md) · [Sources](SOURCES.md)

## Primary ranking

We excluded the first 14 full moves for both players to reduce the influence of opening preparation. Starting with White's 15th move left **46,265 moves by the 19 champions across 1,045 qualifying games**. The study includes championship appearances as challengers as well as title defenses.

**Average centipawn loss (ACPL)** measures how much the engine's evaluation worsened for the player making each move. Lower is more accurate under this measure. Each eligible move counts equally. We ranked players using unrounded scores and display two decimal places below.

| Rank | Champion | ACPL | Games | Moves | 95% rank interval |
|---:|---|---:|---:|---:|---:|
| 1 | Magnus Carlsen | 7.88 | 56 | 1,903 | 1–2 |
| 2 | Javokhir Sindarov | 10.04 | 13 | 382 | 1–9 |
| 3 | Viswanathan Anand | 12.54 | 87 | 2,129 | 2–10 |
| 4 | Gukesh Dommaraju | 12.59 | 27 | 820 | 2–13 |
| 5 | Ding Liren | 13.57 | 28 | 900 | 2–13 |
| 6 | Garry Kasparov | 13.68 | 193 | 4,641 | 3–10 |
| 7 | Anatoly Karpov | 13.87 | 191 | 5,056 | 3–11 |
| 8 | Vladimir Kramnik | 13.95 | 62 | 1,599 | 3–12 |
| 9 | Bobby Fischer | 14.42 | 20 | 626 | 2–15 |
| 10 | Tigran Petrosian | 15.10 | 67 | 2,079 | 4–13 |
| 11 | José Raúl Capablanca | 15.42 | 48 | 1,285 | 3–15 |
| 12 | Boris Spassky | 16.19 | 67 | 2,019 | 7–14 |
| 13 | Vasily Smyslov | 17.99 | 87 | 2,614 | 10–17 |
| 14 | Mikhail Botvinnik | 18.74 | 172 | 5,447 | 12–16 |
| 15 | Mikhail Tal | 20.04 | 42 | 1,408 | 11–17 |
| 16 | Alexander Alekhine | 20.12 | 140 | 4,370 | 13–17 |
| 17 | Emanuel Lasker | 20.48 | 102 | 3,513 | 13–17 |
| 18 | Max Euwe | 27.67 | 74 | 2,095 | 18–19 |
| 19 | Wilhelm Steinitz | 32.78 | 115 | 3,379 | 18–19 |

The final column shows how a player's rank varied when we resampled whole games 10,000 times. For example, **Javokhir Sindarov placed second based on just 13 games**. His interval extends from first to ninth. Players can appear on both sides of a game, so the game counts overlap.

## What changed?

- **The engine mattered for Anand.** Viswanathan Anand placed sixth at every starting move with Stockfish 14 and third at every starting move with Stockfish 19.
- **The cutoff mattered for Fischer under one engine.** Bobby Fischer rose from tenth to seventh when Stockfish 14 began at move 15 instead of move 2. He placed ninth in all three Stockfish 19 runs.
- **The largest shift was Kramnik's.** Vladimir Kramnik moved from second in the original analysis to eighth in the primary analysis. Both the engine and the starting move changed between those runs.

[Compare every player's rank](stockfish19/results/ranking_comparison.csv) · [Explore ranking stability](stockfish19/results/rank_stability_report.md)

## How much confidence should we place in the order?

For **17 of the 18 adjacent pairs**, the 95% bootstrap interval for the ACPL difference included zero. Even the observed 2.15-centipawn gap between Carlsen and Sindarov had an interval from −2.43 to +7.16. Carlsen's consistent first place across settings and the uncertainty from game selection answer different questions.

Opening preparation can extend past move 14. Position difficulty, opponents, time controls and access to chess knowledge also vary across eras. These scores describe move accuracy in the sampled games. They cannot establish which player was the strongest in history.

[Paired differences](stockfish19/results/paired_gaps.csv) · [Confidence intervals](stockfish19/results/confidence_intervals.csv) · [Limitations](stockfish19/results/research_limitations.md)

## Research limitations

These rankings are descriptive results produced under a specified experimental methodology (fixed 100,000-node Stockfish searches on classical World Championship games from 1886 to 2026) and should not be interpreted as definitive measures of historical greatness or overall chess strength.

A post-publication independent audit confirmed internal mathematical consistency across all **88,656** recorded move evaluations and **114** champion summaries across Experiments A–F, while documenting the following material limitations:

- **Verification scope:** The original Stockfish 14 and Stockfish 19 evaluations were not independently rerun during the audit; verification confirmed consistency of the published datasets, formulas, and aggregations from the recorded outputs.
- **Adjacent-search evaluation variability:** Evaluating positions before and after each move in separate 100,000-node, fresh-hash searches introduces evaluation noise between adjacent plies. Under the rectified loss rule (`max(0, delta)`), approximately **25.1%** of exact Stockfish 19 best-move matches received positive centipawn loss.
- **Sensitivity to best-move noise:** Assigning zero centipawn loss to exact Stockfish 19 best-move matches leaves ranks 1–4 and 10–19 unchanged in Experiment F, but materially shifts mid-table positions—including **Bobby Fischer moving from 9th to 5th** and **Vladimir Kramnik moving from 8th to 6th**.
- **Statistical uncertainty:** In Experiment F, **17 of the 18 adjacent ranking comparisons** have 95% bootstrap confidence intervals that span zero, meaning small point-estimate gaps cannot reliably separate nearby players.
- **Aggregation sensitivity:** Move-weighted and equal-game-weighted ACPL produce different ranking orders (changing 12 of 19 ranks in Experiment F, though Magnus Carlsen and Javokhir Sindarov remain first and second under both).
- **UCI bound-score filtering:** UCI `upperbound` and `lowerbound` aspiration-window scores were not explicitly filtered during the original engine pass, and raw per-position UCI transcripts were not retained.
- **Sample size, color balance, and complexity:** Sample sizes vary widely across champions (from 13 games for Sindarov and 20 for Fischer to 193 for Kasparov), color distributions are not uniform (71.5% of Sindarov's eligible moves in Experiment F are with White), and equal-weight ACPL does not adjust for positional complexity, opponent strength, time controls, or opening theory extending past move 14.

**Planned improvements for future experiments** (including the upcoming Candidates Tournament analysis): explicitly filtering UCI `upperbound`/`lowerbound` lines, handling checkmate/`mate 0` terminal positions explicitly, evaluating common-root or zero-loss-on-best-move sensitivity alongside adjacent-position ACPL, and logging per-position UCI metadata. See [CHANGELOG.md](CHANGELOG.md) and [research_limitations.md](world-chess-championship-accuracy/stockfish19/results/research_limitations.md) for details.

## Experiment design

Each cell links to a complete ranking. Compare across a row to isolate the opening cutoff or down a column to hold the scored moves fixed. The engines use different evaluation scales, so compare ranks across versions and ACPL within a version.

| Engine | From move 2 | From move 11 | From move 15 |
|---|---|---|---|
| Stockfish 14 | [A · Original](stockfish14/results/rankings_stockfish14_original.csv) | [B](stockfish14/results/rankings_stockfish14_exclude10.csv) | [C](stockfish14/results/rankings_stockfish14_exclude14.csv) |
| Stockfish 19 | [D](stockfish19/results/rankings_new_stockfish_original.csv) | [E](stockfish19/results/rankings_new_stockfish_exclude10.csv) | [**F · Primary**](stockfish19/results/rankings_new_stockfish_exclude14.csv) |
| Qualifying games | 1,055 | 1,053 | 1,045 |

Both engines targeted 100,000 nodes per position with one search thread and an 8 MiB hash. We capped evaluations at ±1,000 centipawns and counted improvements as zero loss. For example, if White's evaluation rises from +0.31 to +1.29 after Black moves, Black loses 98 centipawns on that move.

[Scoring and bootstrap method](METHODOLOGY.md) · [Stockfish 14 settings](stockfish14/config/engine.json) · [Stockfish 19 settings](stockfish19/config/engine.json)

## Reproduce the results

Use Python 3.13 in a fresh environment with assertions enabled. Run these commands from the repository root. After installing the dependencies, you can reproduce the statistics offline without installing Stockfish.

```bash
python -m pip install -r requirements.txt
python stockfish19/scripts/check_games.py
python stockfish19/scripts/reproduce.py
```

The first script checks the complete PGN moves against the game ledger. The second works in a temporary directory, checks both engines' saved scores, runs the independent statistical audit and compares all six regenerated rankings with the published CSVs.

Expected final line

```text
PASS: 88,656 observations, six ranking files, 114 player summaries.
```

The 88,656 observations include both colors and all opponents from move 2. The smaller primary sample counts only eligible moves by the 19 champions from move 15.

## Repository guide

| To inspect | Open |
|---|---|
| Game records and selection | [PGN](stockfish19/games/championships.pgn) · [Game ledger](stockfish19/games/games.csv) · [24 exclusions](stockfish19/games/excluded.csv) |
| Raw engine output | [Stockfish 14 positions](stockfish14/results/unified_stockfish_analysis.csv) · [Paired move evaluations](stockfish19/results/move_evaluations.csv) |
| Analysis code | [Stockfish 14 scripts](stockfish14/scripts) · [Stockfish 19 and comparison scripts](stockfish19/scripts) |
| Independent checks | [Audit report](world-chess-championship-accuracy/stockfish19/results/verification/audit_report.md) · [Execution log](world-chess-championship-accuracy/stockfish19/results/verification/analysis_progress.log) · [Verification results](world-chess-championship-accuracy/stockfish19/results/verification/statistics.json) · [SHA-256 checksums](world-chess-championship-accuracy/SHA256SUMS.txt) · [Changelog](CHANGELOG.md) |

Both engine folders contain the same complete game records. Match the PGN `GameID` to `game` in the evaluation CSV, then use `ply` to identify one player's move. To rebuild the clean PGNs from the ledger, run `python stockfish14/scripts/export_games.py`.

<details>
<summary>Optional Windows instructions for rerunning the engine searches</summary>

The original engine drivers target Windows. Run python stockfish19/scripts/reproduce.py --stage once to create an ignored work directory containing the historical layout. Supply the pinned archive in work/research/evidence/historical.zip and the matching binaries separately. See [sources](SOURCES.md) and the engine hashes. The work directory is for generated files. The bundled reports refer to the original run.

1. Place the original SF14 build at work/sf14/Stockfish-sf_14/src/stockfish.exe. From work/unified run python unify.py then python publish_unified.py. The optional early pilot cache may be absent.
2. Place the official SF19 release archive at work/improved/sf19.zip and the extracted executable under work/improved/sf19/stockfish/. From work/improved run python check.py, python run.py --full, python export.py, python metrics.py and python publish.py in sequence. Use fresh caches. The historical scripts check exact executable hashes. `publish.py` skips the private zip-packaging helper when `package_results.py` is absent.
3. To run the optional UCI replay script (`stockfish19/scripts/verification/replay.py`) against a staged work directory containing both engine binaries and databases, run `python verification/replay.py` from `work/improved`; it reads either `engine_configuration.json` (generated by `run.py`) or the published `stockfish19/config/engine.json`, `stockfish14/config/engine.json`, and `stockfish19/config/latest.json`.
4. The original private databases, third-party annotated PGNs, software binaries, weights, environments and media are excluded. The statistical reproduction and ledger checks were tested for this distribution. The engine searches were not repeated for packaging.

</details>

## Sources and reuse

The game ledger draws on the championship archive maintained by michael1241 and contributors from Lichess studies. The included PGNs contain the verified main lines without third-party annotations. See [SOURCES.md](SOURCES.md) for the pinned archive, engine releases, attribution and redistribution notes.
