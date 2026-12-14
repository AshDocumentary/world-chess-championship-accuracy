# World Chess Championship accuracy

How much do chess accuracy rankings change when an engine skips the opening? These two studies score the same 1,055 classical championship games from 1886 through 2026. The [main ranking](stockfish19/results/rankings_new_stockfish_exclude14.csv) uses Stockfish 19 from White's 15th move onward. It covers 46,265 decisions by 19 champions in 1,045 qualifying games.

| Rank | Champion | Average centipawn loss | Games |
|---:|---|---:|---:|
| 1 | Magnus Carlsen | 7.88 | 56 |
| 2 | Javokhir Sindarov | 10.04 | 13 |
| 3 | Viswanathan Anand | 12.54 | 87 |

Lower values mean less evaluation loss per scored move. Seventeen of the 18 neighboring gaps have 95% bootstrap intervals containing zero. The observed order cannot settle overall playing strength across eras.

## Find the evidence

- [Six-way comparison](stockfish19/results/ranking_comparison.csv) and [research report](stockfish19/results/final_research_report.md)
- [Methodology](METHODOLOGY.md), [sources and permissions](SOURCES.md), [audit report](stockfish19/results/verification/audit_report.md), and [execution log](stockfish19/results/verification/analysis_progress.log)
- [Stockfish 14 raw positions](stockfish14/results/unified_stockfish_analysis.csv) and [paired move evaluations](stockfish19/results/move_evaluations.csv). The paired file retains both engines' columns so each row can be matched directly.
- Both games directories contain the same [complete games](stockfish19/games/championships.pgn), ledger and exclusions. The PGNs extend beyond the scoring cutoff where applicable. GameID joins to the game column. EventYear is the event start year. Unknown site and date fields use PGN placeholders.
- Each engine directory contains scripts, config and results. A–C are under stockfish14, D–F and shared comparisons under stockfish19. The original unified SF14 scores and pilot are kept separately from the later six-way comparison.

## Reproduce from the saved evaluations

Use Python 3.13 with assertions enabled. Run from the repository root in a fresh environment.

    python -m pip install -r requirements.txt
    python stockfish19/scripts/check_games.py
    python stockfish19/scripts/reproduce.py

The first script parses every game and compares its complete move list with the ledger. The second stages a temporary copy, checks 88,656 scored observations, runs the independent statistical audit and regenerates the six ranking files for comparison. It uses the archived search results. No chess engine or network connection is required after installing dependencies. To regenerate the clean PGNs from the ledger, run python stockfish14/scripts/export_games.py.

## Optional engine rerun

The original engine drivers target Windows. Run python stockfish19/scripts/reproduce.py --stage once to create an ignored work directory containing the historical layout. Supply the pinned archive in work/research/evidence/historical.zip and the matching binaries separately. See [sources](SOURCES.md) and the engine hashes. The work directory is for generated files. The bundled reports refer to the original run.

1. Place the original SF14 build at work/sf14/Stockfish-sf_14/src/stockfish.exe. From work/unified run python unify.py then python publish_unified.py. The optional early pilot cache may be absent.
2. Place the official SF19 release archive at work/improved/sf19.zip and the extracted executable under work/improved/sf19/stockfish/. From work/improved run python check.py, python run.py --full, python export.py, python metrics.py and python publish.py in sequence. Use fresh caches. The historical scripts check exact executable hashes.
3. The original private databases, third-party annotated PGNs, software binaries, weights, environments and media are excluded. The statistical reproduction and ledger checks were tested for this distribution. The engine searches were not repeated for packaging.
