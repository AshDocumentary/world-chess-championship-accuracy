# Independent Technical & Statistical Validation Report

**Validation Verdict:** **PASS WITH LIMITATIONS** *(Zero calculation, alignment, bound-parsing, or reproducibility errors; inherent historical/observational limitations of cross-era ACPL disclosed in [LIMITATIONS.md](LIMITATIONS.md))*

**Validation Method:** Executed via standalone [`independent_validate.py`](independent_validate.py) with **zero shared module imports** from the production analysis pipeline. Source PGNs were re-parsed directly from [`historical.zip`](../stockfish-champions/research/evidence/historical.zip) via `python-chess 1.11.2`, and every player-level, game-level, and match-level statistic was independently recalculated from [`move_evaluations.csv`](move_evaluations.csv).

---

## 1. Automated Verification Checklist

| Verification Check | Status | Verified Detail |
|---|---|---|
| Source Preservation (historical.zip) | **PASS** | SHA-256 verified (415af319541549f8...) |
| Source Preservation (games.csv) | **PASS** | SHA-256 verified (e809cf885d59f669...) |
| Source Preservation (champion_rankings_unified.csv) | **PASS** | SHA-256 verified (f949beb88ac07ab5...) |
| Source Preservation (stockfish-windows-x86-64-universal.exe) | **PASS** | SHA-256 verified (45bc8e4969147db9...) |
| Challenger Eligibility & Champion Disjointness | **PASS** | 23 unique eligible challengers (17 H2H match + 6 WCC tournament); 0 overlap with all 19 classical champions and Mark Taimanov. |
| Source PGN Legal Replay & Game Counts | **PASS** | Replayed all 1055 classical games legally from source PGNs + 24 verified exclusions = 1,079 records. |
| Move-Level Math, Clipping, Signs & Best-Move Zero-Loss Rule | **PASS** | Verified all 88,933 moves (88,656 in-mask; 61,270 at ply>=29; 15,005 challenger moves at ply>=29) with 0 sign, clipping, best-move, or opening-leak discrepancies. |
| Move-Weighted & Game-Weighted CSV Identity | **PASS** | challenger_rankings.csv and move_weighted_rankings.csv match 1:1 (23 challengers); game_weighted_rankings.csv has all 23 challengers. |
| Independent Player Ranking & Metric Recalculation | **PASS** | Independently recalculated all 18 metrics across all 23 challengers from move_evaluations.csv with 0 discrepancies. |
| Game Summaries Reconciliation | **PASS** | Verified all 2088 player-game rows in game_summaries.csv. |
| Individual Championship Match Performance Reconciliation | **PASS** | Verified all 30 challenger-event rows (22 head-to-head title matches + 8 WCC tournament entries) in match_performance.csv. |
| UCI Bound Filtering Audit | **PASS** | Audited all 79,417 nonterminal searches: exact=30380, lowerbound=22508, upperbound=26529 (61.75% bounded positions corrected to exact iteration scores). |
| JSON Remotion Package Consistency | **PASS** | challenger_rankings.json matches CSV leaderboards and schema requirements. |

---

## 2. Manual & Deterministic Move-Level Trace Verification

The table below traces representative boundary, tactical, mate-transition, terminal, and bound-corrected moves directly from [`move_evaluations.csv`](move_evaluations.csv):

| Game | Ply (Move) | Color / Mover | SAN (`UCI`) | Exact Before → After | Exact Best (`Match`) | Unadj. Loss | Primary Loss | Legacy Bounds (`Bef`/`Aft`) | Legacy Loss | Primary Included |
|---|---:|---|---|---|---:|---:|---:|---|---:|---:|
| `1886-01` | 28 (14...) | Black / Wilhelm Steinitz | `Nh4` (`g6h4`) | `-104` → `-133` | `g6h4` (`1`) | `0` | **`0`** | `lowerbound` / `exact` | `0` | `0` |
| `1886-01` | 29 (15.) | White / Johannes Zukertort | `g3` (`g2g3`) | `-133` → `-106` | `g2g3` (`1`) | `0` | **`0`** | `exact` / `upperbound` | `0` | `1` |
| `1886-01` | 30 (15...) | Black / Wilhelm Steinitz | `Ng2+` (`h4g2`) | `-106` → `-91` | `h4g2` (`1`) | `15` | **`0`** | `upperbound` / `lowerbound` | `0` | `1` |
| `1890-04` | 109 (55.) | White / Isidor Gunsberg | `Kg2` (`g3g2`) | `+1000` → `+668` | `g3g2` (`1`) | `332` | **`0`** | `exact` / `upperbound` | `196` | `1` |
| `1929-08` | 60 (30...) | Black / Alexander Alekhine | `Rh2#` (`h3h2`) | `-1000` → `-1000` | `h3h2` (`1`) | `0` | **`0`** | `exact` / `terminal_checkmate_black_wins` | `0` | `0` |
| `1978-05` | 247 (124.) | White / Viktor Korchnoi | `Bg7` (`c3g7`) | `+23` → `+0` | `c3d2` (`0`) | `23` | **`23`** | `upperbound` / `terminal_stalemate` | `19` | `0` |
| `2007-10` | 130 (65...) | Black / Vladimir Kramnik | `Kxf5` (`e4f5`) | `+0` → `+0` | `e4f5` (`1`) | `0` | **`0`** | `exact` / `terminal_stalemate` | `0` | `1` |
| `2016-08` | 69 (35.) | White / Magnus Carlsen | `c5` (`c4c5`) | `+8` → `-287` | `d8d7` (`0`) | `295` | **`295`** | `upperbound` / `upperbound` | `223` | `1` |
| `2018-01` | 29 (15.) | White / Fabiano Caruana | `Raf1` (`a1f1`) | `+16` → `+16` | `a1f1` (`1`) | `0` | **`0`** | `exact` / `lowerbound` | `1` | `1` |
| `2018-06` | 135 (68.) | White / Magnus Carlsen | `Bc4` (`d5c4`) | `-166` → `-159` | `d5c4` (`1`) | `0` | **`0`** | `lowerbound` / `upperbound` | `0` | `1` |
| `2021-06` | 29 (15.) | White / Magnus Carlsen | `Nd3` (`e5d3`) | `-2` → `-23` | `c1g5` (`0`) | `21` | **`21`** | `exact` / `exact` | `21` | `1` |
| `2023-07` | 55 (28.) | White / Ian Nepomniachtchi | `Rh4` (`e4h4`) | `+14` → `-60` | `e1f1` (`0`) | `74` | **`74`** | `exact` / `upperbound` | `71` | `1` |

---

## 3. Resolution of Previous Methodological Issues

1. **UCI Aspiration-Window Bounds (`lowerbound` / `upperbound`):** Across all `79,417` nonterminal positions in the full 1,055-game classical WCC archive, `22,508` terminated on `lowerbound` and `26,529` terminated on `upperbound` (**`61.75%`** bounded terminations at `100,000` nodes; `2,800` with mid-iteration PV shifts). All `79,417` positions were resolved to their last completed exact (unbounded) iteration while verifying 100% bit-exact agreement of final `100,000`-node termination outputs against the preserved `stockfish-champions` cache (`79,142 / 79,142` nonterminal in-mask prefixes).
2. **Positive Centipawn Loss on Verified Engine-Best Moves:** Every move matching `exact_best_uci` from its exact pre-move search was verified legal via `python-chess` and assigned `0 cp` loss (`unadjusted_loss_cp` and `legacy_loss_cp` are preserved alongside `loss_cp`, and full factorial decomposition is tabulated in [`evaluation_corrections.csv`](evaluation_corrections.csv)).
3. **Mate-Score & Checkmate Terminal Handling:** Explicit separation of `stalemate` (`0 cp`, e.g., `2007-10` ply 130 and `1978-05` ply 247) and `checkmate` (`+1000 cp` White mate / `-1000 cp` Black mate, e.g., `1929-08` ply 60 `30...Rh2#`) resolved the latent `mate == 0` defect (`AUD-004`).
4. **Opening Move Exclusion:** Confirmed across all `1,045` qualifying WCC games (`462` qualifying challenger games) that plies `1–28` (first 14 full moves) contribute `0` observations to primary metrics; scoring begins strictly at `ply 29` (White's 15th move) and `ply 30` (Black's 15th move).
5. **Preservation of Prior Experiment:** Cryptographic SHA-256 verification confirmed zero byte modifications to any file in `films/stockfish-champions/`.
