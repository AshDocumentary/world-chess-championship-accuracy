# World Chess Championship Accuracy

**Stockfish 19 evaluated 1,055 classical World Chess Championship games (1886–2026)** across **19 classical World Champions** and **23 unsuccessful championship contenders** — **42 players** in total — scoring every post-opening move from **move 15** (`ply >= 29`) at **100,000 nodes per position** (`nn-1a298aa575a0.nnue`).

In the updated, untruncated analysis:
- **Sergey Karjakin (`7.53 ACPL`)** edges **Fabiano Caruana (`7.66 ACPL`, 0 blunders in 464 moves)** by **0.13 centipawns** among the 23 contenders — a margin well within statistical uncertainty, where Caruana reclaims `#1` under a move-11 opening cutoff (`ply >= 21`).
- **Magnus Carlsen (`6.85 ACPL`)** remains `#1` overall across all **42 players**, followed immediately by **Karjakin (`#2`)** and **Caruana (`#3`)**. **Five of the top ten** most accurate players in the combined dataset never captured the classical or unified crown.
- **Three audited methodological issues** from the original Experiment F champion study have been resolved without altering the preserved original published files: **Bobby Fischer** rises from `#9` to `#5` (`11.46 ACPL`), **Ding Liren** moves from `#5` to `#9` (`13.06 ACPL`), and **Carlsen, Sindarov, Anand, and Gukesh** retain the top four champion spots.

[23 Contenders CSV](stockfish19-contenders/untruncated_challenger_rankings.csv) · [17 Match Challengers CSV](stockfish19-contenders/untruncated_h2h_rankings.csv) · [Corrected 19 Champions CSV](stockfish19-contenders/untruncated_champion_rankings.csv) · [Combined 42-Player CSV](stockfish19-contenders/untruncated_combined_42_rankings.csv) · [Audit Report](stockfish19-contenders/FINAL_AUDIT_REPORT.md) · [Methodology](stockfish19-contenders/METHODOLOGY.md) · [Original Champion Study](#original-19-champion-baseline-preserved)

---

## What Changed in the Corrected Study

Following the independent audit of our original 19-champion release (`world-chess-championship-accuracy/`), the follow-up contender study (`stockfish19-contenders/`) re-evaluated all **79,420 unique positions** across all **1,055 classical championship games** under Stockfish 19 while fixing three documented methodological issues:

1. **Verified Engine-Best-Move Zero-Loss Rule** — When a player plays Stockfish 19's exact `#1` recommended move from the completed pre-move search, centipawn loss is assigned `0 cp`, eliminating artificial positive loss caused by independent post-move search disagreement.
2. **UCI Aspiration-Bound Filtering (`lowerbound` / `upperbound`)** — In `61.75%` of Stockfish 19 searches, the final 100,000-node info line was an incomplete aspiration bound. The corrected pipeline selects the last completed exact (unbounded) iteration while retaining the raw final line and bound flag for audit.
3. **Removal of the 200-Ply Game-Length Cap** — Evaluates all **277** previously omitted marathon and terminal plies (`88,933` full moves from move 2; `79,420 / 79,420` unique positions; `0` missing evaluations; `60 / 60` live Stockfish 19 replays matched bit-for-bit).

> **Important framing:** Average Centipawn Loss (ACPL) measures move-level agreement with Stockfish 19 inside the analyzed championship games. **Lower ACPL is better**, but ACPL is **not** a measure of overall playing strength, Elo rating, or historical greatness. Every eligible move has equal weight, and rankings use unrounded values.

---

## 1. All 23 Unsuccessful World Championship Contenders

The **23 eligible contenders** comprise **17 head-to-head classical match challengers** and **6 tournament-only contenders** who competed directly for the world title in the official **1948** or **2007** World Championship tournaments and never became recognized classical/unified World Champions. Candidates Tournament participants who never played directly for the championship are excluded.

Source: [`stockfish19-contenders/untruncated_challenger_rankings.csv`](stockfish19-contenders/untruncated_challenger_rankings.csv) · Head-to-head match-only sub-cohort (17 challengers): [`untruncated_h2h_rankings.csv`](stockfish19-contenders/untruncated_h2h_rankings.csv)

| Rank | Contender | Classification | Move ACPL | Game ACPL (Rk) | Qual. Games | Analyzed Moves | Best-Move % | Blunders / 100 (`≥200 cp`) |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | **Sergey Karjakin** | Match Challenger | `7.53` | `5.96` (#1) | 12 | 459 | 61.44% | 0.22 (1) |
| 2 | **Fabiano Caruana** | Match Challenger | `7.66` | `7.53` (#2) | 12 | 464 | 59.05% | 0.00 (0) |
| 3 | **Peter Leko** | Match & Tournament | `10.39` | `8.07` (#3) | 28 | 680 | 62.21% | 0.59 (4) |
| 4 | **Boris Gelfand** | Match & Tournament | `11.13` | `9.31` (#4) | 26 | 527 | 65.28% | 0.57 (3) |
| 5 | **Veselin Topalov*** | Match Challenger | `11.51` | `12.84` (#7) | 23 | 871 | 62.00% | 0.69 (6) |
| 6 | **Carl Schlechter** | Match Challenger | `12.13` | `11.50` (#5) | 10 | 382 | 52.88% | 0.52 (2) |
| 7 | **Ian Nepomniachtchi** | Match Challenger | `13.12` | `13.64` (#8) | 25 | 878 | 59.34% | 1.25 (11) |
| 8 | **Peter Svidler** | Tournament Contender | `13.87` | `12.08` (#6) | 14 | 258 | 63.95% | 1.16 (3) |
| 9 | **David Bronstein** | Match Challenger | `14.14` | `13.91` (#9) | 24 | 834 | 54.68% | 0.72 (6) |
| 10 | **Viktor Korchnoi** | Match Challenger | `15.66` | `14.99` (#10) | 50 | 1,599 | 56.79% | 1.06 (17) |
| 11 | **Levon Aronian** | Tournament Contender | `19.11` | `17.38` (#11) | 14 | 341 | 58.94% | 1.17 (4) |
| 12 | **Nigel Short** | Match Challenger | `19.42` | `17.56` (#12) | 20 | 498 | 60.44% | 1.81 (9) |
| 13 | **Alexander Morozevich** | Tournament Contender | `19.84` | `24.37` (#16) | 14 | 437 | 56.06% | 1.37 (6) |
| 14 | **Alexander Grischuk** | Tournament Contender | `20.50` | `19.94` (#13) | 13 | 406 | 58.62% | 2.46 (10) |
| 15 | **Efim Bogoljubow** | Match Challenger | `22.13` | `23.25` (#15) | 51 | 1,827 | 56.87% | 1.97 (36) |
| 16 | **Samuel Reshevsky** | Tournament Contender | `22.72` | `23.16` (#14) | 20 | 555 | 54.95% | 2.88 (16) |
| 17 | **Paul Keres** | Tournament Contender | `23.60` | `27.44` (#18) | 20 | 562 | 53.38% | 1.78 (10) |
| 18 | **David Janowski** | Match Challenger | `23.91` | `39.30` (#23) | 11 | 394 | 48.73% | 2.54 (10) |
| 19 | **Siegbert Tarrasch** | Match Challenger | `24.62` | `32.69` (#20) | 16 | 603 | 51.08% | 2.99 (18) |
| 20 | **Frank Marshall** | Match Challenger | `26.99` | `26.85` (#17) | 15 | 455 | 49.23% | 2.42 (11) |
| 21 | **Isidor Gunsberg** | Match Challenger | `29.49` | `30.36` (#19) | 19 | 469 | 49.68% | 2.56 (12) |
| 22 | **Johannes Zukertort** | Match Challenger | `29.56` | `34.75` (#21) | 20 | 559 | 56.89% | 3.58 (20) |
| 23 | **Mikhail Chigorin** | Match Challenger | `36.41` | `37.93` (#22) | 40 | 1,040 | 52.40% | 4.62 (48) |

*\*Veselin Topalov won the **2005 FIDE World Championship** during the split championship era. He is included here strictly under the classical and unified championship lineage used across both studies.*

### Karjakin vs. Caruana: Why First Place Is Effectively a Tie
- **0.13 cp separation:** Karjakin (`7.5316`) leads Caruana (`7.6616`) by `0.1300 cp`.
- **Opening-cutoff reversal:** Under an untruncated move-11 cutoff (`ply >= 21`), **Fabiano Caruana (`7.28 ACPL`, 512 moves)** takes `#1` ahead of **Sergey Karjakin (`7.39 ACPL`, 507 moves)**.
- **Overlapping 95% uncertainty intervals:** Across 10,000 whole-game bootstrap samples (seed `190026`), Karjakin's 95% ACPL interval `[4.96, 9.51]` overlaps substantially with Caruana's `[5.11, 9.98]`.
- **Zero recorded blunders:** Across 464 qualifying moves in his 12 classical draws against Magnus Carlsen in 2018, Caruana recorded **0 blunders** (`CPL ≥ 200`).

[16-scenario sensitivity matrix](stockfish19-contenders/sensitivity_analysis.csv) · [2×2 correction decomposition](stockfish19-contenders/evaluation_corrections.csv)

---

## 2. Corrected 19 Classical World Champions (Previous vs. Corrected)

Applying the same three audited fixes to all 19 classical World Champions shifts several mid-table positions while leaving the top four and bottom seven in order.

Source: [`stockfish19-contenders/untruncated_champion_rankings.csv`](stockfish19-contenders/untruncated_champion_rankings.csv) vs. preserved Experiment F baseline [`rankings_new_stockfish_exclude14.csv`](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_exclude14.csv)

| Corrected Rank | Previous Rank | Shift | World Champion | Previous ACPL | Corrected ACPL | Qual. Games | Analyzed Moves |
|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | 1 | — | **Magnus Carlsen** | 7.88 | **6.85** | 56 | 1,975 |
| 2 | 2 | — | **Javokhir Sindarov** | 10.04 | **8.41** | 13 | 382 |
| 3 | 3 | — | **Viswanathan Anand** | 12.54 | **10.85** | 87 | 2,150 |
| 4 | 4 | — | **Gukesh Dommaraju** | 12.59 | **11.21** | 27 | 822 |
| 5 | 9 | ↑ 4 | **Bobby Fischer** | 14.42 | **11.46** | 20 | 626 |
| 6 | 8 | ↑ 2 | **Vladimir Kramnik** | 13.95 | **11.82** | 62 | 1,599 |
| 7 | 6 | ↓ 1 | **Garry Kasparov** | 13.68 | **12.28** | 193 | 4,643 |
| 8 | 7 | ↓ 1 | **Anatoly Karpov** | 13.87 | **12.29** | 191 | 5,080 |
| 9 | 5 | ↓ 4 | **Ding Liren** | 13.57 | **13.06** | 28 | 900 |
| 10 | 11 | ↑ 1 | **José Raúl Capablanca** | 15.42 | **13.61** | 48 | 1,285 |
| 11 | 12 | ↑ 1 | **Boris Spassky** | 16.19 | **13.96** | 67 | 2,019 |
| 12 | 10 | ↓ 2 | **Tigran Petrosian** | 15.10 | **14.28** | 67 | 2,079 |
| 13 | 13 | — | **Vasily Smyslov** | 17.99 | **16.53** | 87 | 2,614 |
| 14 | 14 | — | **Mikhail Botvinnik** | 18.74 | **17.10** | 172 | 5,468 |
| 15 | 15 | — | **Mikhail Tal** | 20.04 | **17.12** | 42 | 1,429 |
| 16 | 16 | — | **Alexander Alekhine** | 20.12 | **17.85** | 140 | 4,371 |
| 17 | 17 | — | **Emanuel Lasker** | 20.48 | **18.60** | 102 | 3,533 |
| 18 | 18 | — | **Max Euwe** | 27.67 | **25.09** | 74 | 2,095 |
| 19 | 19 | — | **Wilhelm Steinitz** | 32.78 | **30.52** | 115 | 3,379 |

---

## 3. Combined 42-Player Top Ten (19 Champions + 23 Contenders)

With both cohorts evaluated under the exact same Stockfish 19 pipeline, **five of the top ten** most accurate championship players never captured the classical or unified crown.

Full 42-player ranking: [`stockfish19-contenders/untruncated_combined_42_rankings.csv`](stockfish19-contenders/untruncated_combined_42_rankings.csv)

| Combined Rank | Player | Classification | Move ACPL | Qual. Games | Analyzed Moves |
|---:|---|---|---:|---:|---:|
| 1 | **Magnus Carlsen** | Classical World Champion | **6.85** | 56 | 1,975 |
| 2 | **Sergey Karjakin** | Contender (`#1` Challenger) | **7.53** | 12 | 459 |
| 3 | **Fabiano Caruana** | Contender (`#2` Challenger) | **7.66** | 12 | 464 |
| 4 | **Javokhir Sindarov** | Classical World Champion | **8.41** | 13 | 382 |
| 5 | **Peter Leko** | Contender (`#3` Challenger) | **10.39** | 28 | 680 |
| 6 | **Viswanathan Anand** | Classical World Champion | **10.85** | 87 | 2,150 |
| 7 | **Boris Gelfand** | Contender (`#4` Challenger) | **11.13** | 26 | 527 |
| 8 | **Gukesh Dommaraju** | Classical World Champion | **11.21** | 27 | 822 |
| 9 | **Bobby Fischer** | Classical World Champion | **11.46** | 20 | 626 |
| 10 | **Veselin Topalov*** | Contender (`#5` Challenger) | **11.51** | 23 | 871 |

---

## Audit and Limitations

The standalone zero-shared-import audit (`stockfish19-contenders/final_audit.py`) returned **PASS WITH LIMITATIONS**:

- **Zero unresolved pipeline errors:** `79,420 / 79,420` unique positions complete, `88,933` full moves (`0` missing, `0` duplicates, `0` negative CPLs, `0` best-move positive-loss anomalies, `0` invalid bounds), and **`60 / 60` live Stockfish 19 replays** matched saved evaluations bit-for-bit.
- **Unavoidable statistical limitations:** Sample sizes range from `10` games (`Carl Schlechter`, `382` moves) to `51` (`Efim Bogoljubow`, `1,827` moves) and `193` (`Garry Kasparov`, `4,643` moves). Opening theory can extend well past move 14, and position complexity, opponents, time controls, and historical eras are not equal across 140 years of chess.

[Final Audit Report](stockfish19-contenders/FINAL_AUDIT_REPORT.md) · [Final Research Report](stockfish19-contenders/FINAL_RESEARCH_REPORT.md) · [Limitations](stockfish19-contenders/LIMITATIONS.md) · [Changelog](CHANGELOG.md)

---

## Original 19-Champion Baseline (Preserved)

All original datasets, scripts, six-experiment comparisons (Stockfish 14 vs. Stockfish 19 across move 2, move 11, and move 15 cutoffs), and audit artifacts from *"I Ranked All 19 World Chess Champions Again Using Stockfish 19"* remain **completely unmodified** inside [`world-chess-championship-accuracy/`](world-chess-championship-accuracy/):

| Engine | From move 2 | From move 11 | From move 15 |
|---|---|---|---|
| Stockfish 14 | [A · Original](world-chess-championship-accuracy/stockfish14/results/rankings_stockfish14_original.csv) | [B](world-chess-championship-accuracy/stockfish14/results/rankings_stockfish14_exclude10.csv) | [C](world-chess-championship-accuracy/stockfish14/results/rankings_stockfish14_exclude14.csv) |
| Stockfish 19 (Legacy) | [D](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_original.csv) | [E](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_exclude10.csv) | [F · Original Primary](world-chess-championship-accuracy/stockfish19/results/rankings_new_stockfish_exclude14.csv) |
| Qualifying games | 1,055 | 1,053 | 1,045 |

[Original Methodology](world-chess-championship-accuracy/METHODOLOGY.md) · [Six-Experiment Comparison](world-chess-championship-accuracy/stockfish19/results/ranking_comparison.csv) · [Original Audit Report](world-chess-championship-accuracy/stockfish19/results/verification/audit_report.md)

---

## Reproduce the Results

### A. Contenders & Corrected 42-Player Study (`stockfish19-contenders/`)

Requires Python 3.13 (`numpy==2.4.6`, `chess==1.11.2`). The saved `move_evaluations.csv` (`88,933` moves) allows offline statistical validation and metric checks without rerunning Stockfish 19:

```bash
cd stockfish19-contenders
python -m pip install -r requirements.txt
python test_pipeline.py
python independent_validate.py
```

To rerun the full Stockfish 19 engine evaluation from scratch (generates the local SQLite state cache `challengers_state.db`, excluded from git for size), supply official **Stockfish 19 (`sf_19`)** and run:

```bash
python prepare_dataset.py
python run_engine.py --workers 5
python export_and_metrics.py
python final_audit.py
```

### B. Original 19-Champion Baseline (`world-chess-championship-accuracy/`)

```bash
cd world-chess-championship-accuracy
python -m pip install -r requirements.txt
python stockfish19/scripts/check_games.py
python stockfish19/scripts/reproduce.py
```

A successful offline verification of the preserved baseline ends with:

```text
PASS: 88,656 observations, six ranking files, 114 player summaries.
```

---

## Repository Guide

| To inspect | Open |
|---|---|
| **Contenders & corrected 42-player rankings** | [23 Contenders](stockfish19-contenders/untruncated_challenger_rankings.csv) · [17 H2H Challengers](stockfish19-contenders/untruncated_h2h_rankings.csv) · [Corrected 19 Champions](stockfish19-contenders/untruncated_champion_rankings.csv) · [Combined 42](stockfish19-contenders/untruncated_combined_42_rankings.csv) |
| **Contenders raw output & sensitivity** | [88,933 Move Evaluations](stockfish19-contenders/move_evaluations.csv) · [Sensitivity Matrix](stockfish19-contenders/sensitivity_analysis.csv) · [Corrections 2×2](stockfish19-contenders/evaluation_corrections.csv) · [Match Performance](stockfish19-contenders/match_performance.csv) |
| **Contenders audit & documentation** | [Final Audit](stockfish19-contenders/FINAL_AUDIT_REPORT.md) · [Research Report](stockfish19-contenders/FINAL_RESEARCH_REPORT.md) · [Methodology](stockfish19-contenders/METHODOLOGY.md) · [Limitations](stockfish19-contenders/LIMITATIONS.md) · [Data Sources](stockfish19-contenders/DATA_SOURCES.md) · [SHA-256](stockfish19-contenders/SHA256SUMS.txt) |
| **Documentary image licensing & credits** | [Master Asset Credits](stockfish19-contenders/MASTER_ASSET_CREDITS.md) · [YouTube Credits Block](stockfish19-contenders/YOUTUBE_FULL_CREDITS.txt) |
| **Preserved original 19-champion study** | [PGN](world-chess-championship-accuracy/stockfish19/games/championships.pgn) · [Game Ledger](world-chess-championship-accuracy/stockfish19/games/games.csv) · [SF19 Legacy Evaluations](world-chess-championship-accuracy/stockfish19/results/move_evaluations.csv) · [SF14 Positions](world-chess-championship-accuracy/stockfish14/results/unified_stockfish_analysis.csv) · [SHA-256](world-chess-championship-accuracy/SHA256SUMS.txt) |

<details>
<summary>Optional Windows instructions for rerunning the preserved original champion engine searches</summary>

For a fresh engine run of the preserved original study on Windows, stay in `world-chess-championship-accuracy/`. Run `python stockfish19/scripts/reproduce.py --stage` once to create an ignored work directory containing the historical layout. Supply the pinned archive in `work/research/evidence/historical.zip` and the matching binaries separately. See [SOURCES.md](world-chess-championship-accuracy/SOURCES.md) and the engine hashes.

1. Place the original SF14 build at `work/sf14/Stockfish-sf_14/src/stockfish.exe`. From `work/unified` run `python unify.py` then `python publish_unified.py`.
2. Place the official SF19 release archive at `work/improved/sf19.zip` and the extracted executable under `work/improved/sf19/stockfish/`. From `work/improved` run `python check.py`, `python run.py --full`, `python export.py`, `python metrics.py` and `python publish.py` in sequence.
3. To run the optional UCI replay script (`stockfish19/scripts/verification/replay.py`) against a staged work directory containing both engine binaries and databases, run `python verification/replay.py` from `work/improved`.

</details>

## Sources and Reuse

The classical championship game archive draws on the World Chess Championship PGN collection maintained by michael1241 and contributors from Lichess studies, containing verified main lines without third-party annotations. See [`world-chess-championship-accuracy/SOURCES.md`](world-chess-championship-accuracy/SOURCES.md) and [`stockfish19-contenders/DATA_SOURCES.md`](stockfish19-contenders/DATA_SOURCES.md) for pinned archives, engine releases, attribution, and redistribution notes.
