# Comprehensive Final Audit Report: Stockfish 19 World Chess Championship Contender Analysis (1886–2026)

**Audit Date:** 2026-12-15  
**Audit Script:** [`final_audit.py`](final_audit.py) (standalone zero-shared-import verification against raw PGNs, SQLite database, CSVs, and live Stockfish 19 UCI replay)  
**Final Verdict:** **PASS WITH LIMITATIONS**

---

## 1. Analysis Completion, Configuration & Dataset Integrity

- **Search Completion:** **`79,420 / 79,420`** unique position prefixes across all `1,055` classical World Chess Championship games (`79,417` nonterminal Stockfish 19 searches + `3` exact game-theoretic terminal positions: `1929-08` ply 60 checkmate, `1978-05` ply 247 stalemate, `2007-10` ply 130 stalemate).
- **Database & Record Integrity:**
  - `PRAGMA integrity_check` = `ok`; `PRAGMA foreign_key_check` = `0` violations.
  - Missing evaluations: **`0`** | Orphan evaluations: **`0`** | NULL clipped scores: **`0`** | Invalid nonterminal rows: **`0`**.
  - Sub-100k-node searches: **`40`** total, of which **`0`** stopped below `depth 245` (`100%` terminated cleanly at Stockfish `MAX_PLY` forced-mate/draw cutoff).
  - Legal move audit: **`0` illegal moves** across all `79,417` `exact_best_uci` and `79,417` `final_best_uci` strings (`158,834` UCI recommendations verified against `chess.Board.legal_moves`).
  - Bit-exact legacy verification: **`79,143 / 79,143`** in-mask positions matched `../stockfish-champions/improved/state.db` with **`0` mismatches** on their final `100,000`-node termination output.
  - Independent live Stockfish 19 replay: **`60 / 60`** stratified positions (`20` random, `15` `>200`-ply, `15` `pv_changed_on_bound`, `10` mate positions) reproduced `exact_*` and `final_*` with **`0` mismatches**.
- **Exact Engine Configuration Verified:** Stockfish 19 (`stockfish-windows-x86-64-universal.exe`, `SHA-256: 45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0`), NNUE `nn-1a298aa575a0.nnue`, `Threads=1`, `Hash=8 MiB`, `MultiPV=1`, `Ponder=false`, no tablebases, `ucinewgame` + `isready` per unique prefix, `go nodes 100000`. All original files in `../stockfish-champions/` remain byte-identical (SHA-256 verified).
- **Exceptionally Long Games (`> 200` Plies) & Previously Omitted Terminal Plies:**
  - **In `challengers_state.db` and `move_evaluations.csv`:** All `8` marathon games (`274` plies beyond ply 200) and `3` previously omitted terminal plies (`277` total extra plies) are **100% evaluated and untruncated** (`88,933` full moves vs `88,656` under the legacy `200-ply` mask):

| Game ID | Full PGN Plies | Max Ply in `move_evaluations.csv` | Untruncated in DB & CSV |
| --- | --- | --- | --- |
| 1908-14 | 238 | 238 | YES |
| 1910-13 | 201 | 201 | YES |
| 1929-08 | 60 | 60 | YES |
| 1961-20 | 242 | 242 | YES |
| 1978-05 | 247 | 247 | YES |
| 1990-16 | 203 | 203 | YES |
| 2014-07 | 243 | 243 | YES |
| 2018-01 | 229 | 229 | YES |
| 2021-06 | 271 | 271 | YES |
| 2024-07 | 143 | 143 | YES |
| 2024-09 | 107 | 107 | YES |

  - **Minor Audit Finding (`AUD-C01` — Primary CSV Masking Scope):** Although `challengers_state.db`, `move_evaluations.csv`, and `sensitivity_analysis.csv` (`06_untruncated_full_games`) contain all `88,933` untruncated moves, the primary summary CSVs (`challenger_rankings.csv`, `move_weighted_rankings.csv`, `game_weighted_rankings.csv`, `match_performance.csv`) filtered on `in_200_mask == 1` to preserve exact 1-to-1 comparability with the prior 19-champion study's 200-ply cutoff. Removing the 200-ply cap produces **`0` rank changes** within the 23 contenders (`ρ = 1.0000`), **`0` rank changes** within the 17 head-to-head challengers, **`0` rank changes** within the 19 champions, and only **2 adjacent swaps** in the combined 42-player table (`Ding Liren #16 → #15` over `Ian Nepomniachtchi #15 → #16` [+0.6485 cp from 2021 Game 6 plies 201–271]; `Siegbert Tarrasch #37 → #36` [-0.6213 cp] over `Max Euwe #36 → #37`). Both untruncated companion CSVs (`untruncated_*_rankings.csv`) and `200-ply` comparable CSVs are now included in the package, and Section 5 below presents the **complete untruncated full-game rankings** (zero truncation).

---

## 2. Verification of Previous Issue Corrections

| Audit Category | Unresolved Issues | Verification Evidence |
| --- | --- | --- |
| 1. Positive CPL on engine-best moves | **0** | 0 of 88,933 moves have `best_match == 1` and `loss_cp > 0`; `exact_best_uci` legality verified 79,417/79,417 (`0` illegal). |
| 2. UCI `lowerbound` / `upperbound` handling | **0** | All 22,508 `lowerbound` and 26,529 `upperbound` terminations (`61.75%`) resolved to last completed exact iteration; `60/60` live SF19 replay verified. |
| 3. Mate-score & terminal conversions | **0** | 0 non-terminal `mate == 0` rows; explicit terminal checkmate (`1929-08` ply 60 → `-1000`) and stalemates (`2007-10` ply 130, `1978-05` ply 247 → `0`). |
| 4. White & Black evaluation perspectives | **0** | 0 sign or perspective mismatches across all 88,933 moves (`odd ply = White: before - after`; `even ply = Black: after - before`). |
| 5. Position alignment & ply indexing | **0** | 0 duplicate `(game_id, ply)`, 0 forced-move mismatches, 0 player-color attribution mismatches, exact `ply 29 = White move 15` and `ply 30 = Black move 15` across all 1,045 qualifying games. |
| 6. Negative centipawn loss handling | **0** | All 17,732 negative raw deltas (`ply >= 29`, exact horizon improvements) audited and clamped to `0 cp`; `0` negative final CPL values. |

---

## 3. Historical Eligibility Verification (1886–2026)

- **All 23 Unsuccessful Championship Contenders Verified:** Re-checked independently against all 51 classical WCC PGNs (`1,055` classical games, `24` verified exclusions). Exactly `42` players appear in classical/unified WCC events: `19` recognized classical World Champions (`excluded_players.csv`, `0` overlap with `eligible_challengers.csv`) and `23` unsuccessful contenders (`17` head-to-head title match challengers + `6` official `1948`/`2007` World Championship Title Tournament contenders).
- **17 Head-to-Head Challengers Verified:** `Zukertort (1886)`, `Chigorin (1889, 1892)`, `Gunsberg (1890)`, `Marshall (1907)`, `Tarrasch (1908)`, `Schlechter (1910a)`, `Janowski (1910b; 1909 exhibition excluded)`, `Bogoljubow (1929, 1934)`, `Bronstein (1951)`, `Korchnoi (1978, 1981)`, `Short (1993 PCA)`, `Leko (2004; also 2007 Tourn.)`, `Topalov (2006, 2010; 2005 FIDE split title excluded under classical lineage)`, `Gelfand (2012; also 2007 Tourn.)`, `Karjakin (2016)`, `Caruana (2018)`, and `Nepomniachtchi (2021, 2023)`.
- **Zero Future-Champion Contamination:** Verified that none of the 23 eligible contenders ever won a classical/unified World Championship title (players who lost a title bid before or after winning the crown—such as `Smyslov`, `Spassky`, `Anand`, `Karpov`, `Kramnik`, `Steinitz`, `Lasker`, `Capablanca`, `Euwe`, `Botvinnik`, `Tal`, `Petrosian`, `Kasparov`, `Ding`, `Gukesh`—are all excluded). `Mark Taimanov` (Candidates only) and `Reuben Fine` (withdrew prior to 1948) are confirmed excluded.

---

## 4. Independent Statistical Recalculation & Opening-Cutoff Sensitivity

Standalone recalculation from `move_evaluations.csv` reproduced every published metric in `challenger_rankings.csv` (move-weighted ACPL, game-weighted ACPL, median CPL [`0.0` for all 23], MSE, RMSE, blunder rate, best-move match rate, and game/move sample sizes) with **`0` discrepancies** across all 23 contenders (`published_csv_recalculation_errors = 0`).

### Opening-Cutoff Sensitivity (`ply 3`, `ply 21`, `ply 29` — Capped & Untruncated)

| Cutoff & Length Scope | Analyzed Moves (23 Contenders) | Spearman ρ vs Primary | Top 3 Contenders (ACPL) |
| --- | --- | --- | --- |
| ply3_cap200 | 21,478 | 0.9881 | #1 Sergey Karjakin (6.41), #2 Fabiano Caruana (6.62), #3 Peter Leko (8.15) |
| ply21_cap200 | 16,996 | 0.9970 | #1 Sergey Karjakin (7.39), #2 Fabiano Caruana (7.48), #3 Peter Leko (9.79) |
| ply29_cap200 | 15,005 | 1.0000 | #1 Sergey Karjakin (7.53), #2 Fabiano Caruana (7.91), #3 Peter Leko (10.39) |
| ply3_full | 21,571 | 0.9872 | #1 Sergey Karjakin (6.41), #2 Fabiano Caruana (6.47), #3 Peter Leko (8.15) |
| ply21_full | 17,089 | 0.9951 | #1 Fabiano Caruana (7.28), #2 Sergey Karjakin (7.39), #3 Peter Leko (9.79) |
| ply29_full | 15,098 | 1.0000 | #1 Sergey Karjakin (7.53), #2 Fabiano Caruana (7.66), #3 Peter Leko (10.39) |

*(Notable sensitivity nuance: at `ply >= 21` untruncated, `Fabiano Caruana` [`7.2754`, 512 moves] edges `Sergey Karjakin` [`7.3945`, 507 moves] by `0.12 cp`, whereas at `ply >= 3` and `ply >= 29`—both capped and untruncated—`Sergey Karjakin` ranks `#1`.)*

---

## 5. Complete Validated Rankings (Untruncated Full Games, `ply >= 29`, Corrected Stockfish 19)

Because every move across all 1,055 classical WCC games was evaluated under the exact same Stockfish 19 binary, node budget, UCI bound filter, and verified best-move zero-loss rule, all four cohorts below are 100% methodologically consistent and directly comparable.

### 5.1 All 23 Unsuccessful World Championship Contenders (Untruncated Full Games)

| Rank | Contender | Type | Move ACPL (Full) | Game ACPL (Rk) | RMSE | Games | Moves (Full) | Blunders / 100 | Best-Move % | 200-Ply Diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Sergey Karjakin** | match_challenger | `7.5316` | `5.9609` (#1) | `23.09` | 12 | 459 | `0.22%` (1) | `61.44%` | — |
| 2 | **Fabiano Caruana** | match_challenger | `7.6616` | `7.5284` (#2) | `22.32` | 12 | 464 | `0.00%` (0) | `59.05%` | *(200-cap: 7.9065 / 449m)* |
| 3 | **Peter Leko** | match_and_tournament_challenger | `10.3912` | `8.0699` (#3) | `32.08` | 28 | 680 | `0.59%` (4) | `62.21%` | — |
| 4 | **Boris Gelfand** | match_and_tournament_challenger | `11.1252` | `9.3134` (#4) | `37.16` | 26 | 527 | `0.57%` (3) | `65.28%` | — |
| 5 | **Veselin Topalov** | match_challenger | `11.5075` | `12.8398` (#7) | `41.19` | 23 | 871 | `0.69%` (6) | `62.00%` | — |
| 6 | **Carl Schlechter** | match_challenger | `12.1283` | `11.5042` (#5) | `33.63` | 10 | 382 | `0.52%` (2) | `52.88%` | — |
| 7 | **Ian Nepomniachtchi** | match_challenger | `13.1241` | `13.6420` (#8) | `46.02` | 25 | 878 | `1.25%` (11) | `59.34%` | *(200-cap: 12.4757 / 843m)* |
| 8 | **Peter Svidler** | tournament_contender | `13.8682` | `12.0782` (#6) | `37.90` | 14 | 258 | `1.16%` (3) | `63.95%` | — |
| 9 | **David Bronstein** | match_challenger | `14.1391` | `13.9143` (#9) | `38.92` | 24 | 834 | `0.72%` (6) | `54.68%` | — |
| 10 | **Viktor Korchnoi** | match_challenger | `15.6560` | `14.9852` (#10) | `55.31` | 50 | 1,599 | `1.06%` (17) | `56.79%` | *(200-cap: 15.7137 / 1575m)* |
| 11 | **Levon Aronian** | tournament_contender | `19.1056` | `17.3761` (#11) | `46.34` | 14 | 341 | `1.17%` (4) | `58.94%` | — |
| 12 | **Nigel Short** | match_challenger | `19.4237` | `17.5577` (#12) | `61.82` | 20 | 498 | `1.81%` (9) | `60.44%` | — |
| 13 | **Alexander Morozevich** | tournament_contender | `19.8421` | `24.3696` (#16) | `55.79` | 14 | 437 | `1.37%` (6) | `56.06%` | — |
| 14 | **Alexander Grischuk** | tournament_contender | `20.5025` | `19.9397` (#13) | `57.09` | 13 | 406 | `2.46%` (10) | `58.62%` | — |
| 15 | **Efim Bogoljubow** | match_challenger | `22.1341` | `23.2549` (#15) | `61.13` | 51 | 1,827 | `1.97%` (36) | `56.87%` | — |
| 16 | **Samuel Reshevsky** | tournament_contender | `22.7207` | `23.1574` (#14) | `63.84` | 20 | 555 | `2.88%` (16) | `54.95%` | — |
| 17 | **Paul Keres** | tournament_contender | `23.5996` | `27.4361` (#18) | `59.46` | 20 | 562 | `1.78%` (10) | `53.38%` | — |
| 18 | **David Janowski** | match_challenger | `23.9137` | `39.3025` (#23) | `74.08` | 11 | 394 | `2.54%` (10) | `48.73%` | — |
| 19 | **Siegbert Tarrasch** | match_challenger | `24.6219` | `32.6886` (#20) | `71.64` | 16 | 603 | `2.99%` (18) | `51.08%` | *(200-cap: 25.2432 / 584m)* |
| 20 | **Frank Marshall** | match_challenger | `26.9890` | `26.8528` (#17) | `79.51` | 15 | 455 | `2.42%` (11) | `49.23%` | — |
| 21 | **Isidor Gunsberg** | match_challenger | `29.4904` | `30.3551` (#19) | `71.35` | 19 | 469 | `2.56%` (12) | `49.68%` | — |
| 22 | **Johannes Zukertort** | match_challenger | `29.5581` | `34.7483` (#21) | `70.24` | 20 | 559 | `3.58%` (20) | `56.89%` | — |
| 23 | **Mikhail Chigorin** | match_challenger | `36.4125` | `37.9287` (#22) | `93.63` | 40 | 1,040 | `4.62%` (48) | `52.40%` | — |

### 5.2 All 17 Head-to-Head Match Challengers (Match Games Only, Excluding 1948 & 2007 Tournaments, Untruncated)

| Rank | Head-to-Head Challenger | Move ACPL (Full) | Game ACPL (Rk) | RMSE | Match Games | Moves (Full) | Blunders / 100 | Best-Move % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Boris Gelfand** | `6.6983` | `5.0683` (#1) | `20.60` | 12 | 179 | `0.00%` (0) | `65.36%` |
| 2 | **Sergey Karjakin** | `7.5316` | `5.9609` (#2) | `23.09` | 12 | 459 | `0.22%` (1) | `61.44%` |
| 3 | **Fabiano Caruana** | `7.6616` | `7.5284` (#4) | `22.32` | 12 | 464 | `0.00%` (0) | `59.05%` |
| 4 | **Peter Leko** | `10.1600` | `6.7552` (#3) | `29.93` | 14 | 300 | `0.33%` (1) | `61.33%` |
| 5 | **Veselin Topalov** | `11.5075` | `12.8398` (#6) | `41.19` | 23 | 871 | `0.69%` (6) | `62.00%` |
| 6 | **Carl Schlechter** | `12.1283` | `11.5042` (#5) | `33.63` | 10 | 382 | `0.52%` (2) | `52.88%` |
| 7 | **Ian Nepomniachtchi** | `13.1241` | `13.6420` (#7) | `46.02` | 25 | 878 | `1.25%` (11) | `59.34%` |
| 8 | **David Bronstein** | `14.1391` | `13.9143` (#8) | `38.92` | 24 | 834 | `0.72%` (6) | `54.68%` |
| 9 | **Viktor Korchnoi** | `15.6560` | `14.9852` (#9) | `55.31` | 50 | 1,599 | `1.06%` (17) | `56.79%` |
| 10 | **Nigel Short** | `19.4237` | `17.5577` (#10) | `61.82` | 20 | 498 | `1.81%` (9) | `60.44%` |
| 11 | **Efim Bogoljubow** | `22.1341` | `23.2549` (#11) | `61.13` | 51 | 1,827 | `1.97%` (36) | `56.87%` |
| 12 | **David Janowski** | `23.9137` | `39.3025` (#17) | `74.08` | 11 | 394 | `2.54%` (10) | `48.73%` |
| 13 | **Siegbert Tarrasch** | `24.6219` | `32.6886` (#14) | `71.64` | 16 | 603 | `2.99%` (18) | `51.08%` |
| 14 | **Frank Marshall** | `26.9890` | `26.8528` (#12) | `79.51` | 15 | 455 | `2.42%` (11) | `49.23%` |
| 15 | **Isidor Gunsberg** | `29.4904` | `30.3551` (#13) | `71.35` | 19 | 469 | `2.56%` (12) | `49.68%` |
| 16 | **Johannes Zukertort** | `29.5581` | `34.7483` (#15) | `70.24` | 20 | 559 | `3.58%` (20) | `56.89%` |
| 17 | **Mikhail Chigorin** | `36.4125` | `37.9287` (#16) | `93.63` | 40 | 1,040 | `4.62%` (48) | `52.40%` |

### 5.3 All 19 Classical World Champions (Corrected Stockfish 19, Untruncated Full Games)

| Rank | World Champion | Corrected ACPL (Full) | Game ACPL (Rk) | Games | Moves (Full) | Blunders / 100 | Best-Move % | Prior Pub. Exp F | Shift (Rank / ACPL) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Magnus Carlsen** | `6.8466` | `6.6696` (#1) | 56 | 1,975 | `0.35%` (7) | `61.67%` | #1 (`7.8844`) | `+0` (`-1.0378`) |
| 2 | **Javokhir Sindarov** | `8.4084` | `7.8379` (#2) | 13 | 382 | `0.26%` (1) | `64.14%` | #2 (`10.0393`) | `+0` (`-1.6309`) |
| 3 | **Viswanathan Anand** | `10.8493` | `11.3808` (#6) | 87 | 2,150 | `0.70%` (15) | `62.98%` | #3 (`12.5439`) | `+0` (`-1.6946`) |
| 4 | **Gukesh Dommaraju** | `11.2117` | `13.7730` (#9) | 27 | 822 | `0.73%` (6) | `56.93%` | #4 (`12.5939`) | `+0` (`-1.3822`) |
| 5 | **Bobby Fischer** | `11.4617` | `11.2951` (#4) | 20 | 626 | `0.32%` (2) | `61.66%` | #9 (`14.4169`) | `+4` (`-2.9553`) |
| 6 | **Vladimir Kramnik** | `11.8211` | `10.7888` (#3) | 62 | 1,599 | `0.69%` (11) | `62.54%` | #8 (`13.9468`) | `+2` (`-2.1257`) |
| 7 | **Garry Kasparov** | `12.2759` | `11.3759` (#5) | 193 | 4,643 | `0.78%` (36) | `60.76%` | #6 (`13.6794`) | `-1` (`-1.4035`) |
| 8 | **Anatoly Karpov** | `12.2909` | `11.7104` (#7) | 191 | 5,080 | `0.65%` (33) | `59.88%` | #7 (`13.8744`) | `-1` (`-1.5835`) |
| 9 | **Ding Liren** | `13.0556` | `15.3727` (#12) | 28 | 900 | `1.11%` (10) | `58.44%` | #5 (`13.5689`) | `-4` (`-0.5133`) |
| 10 | **José Raúl Capablanca** | `13.6093` | `11.8044` (#8) | 48 | 1,285 | `0.86%` (11) | `56.58%` | #11 (`15.4187`) | `+1` (`-1.8093`) |
| 11 | **Boris Spassky** | `13.9624` | `14.2540` (#10) | 67 | 2,019 | `0.54%` (11) | `55.42%` | #12 (`16.1877`) | `+1` (`-2.2254`) |
| 12 | **Tigran Petrosian** | `14.2833` | `14.5931` (#11) | 67 | 2,079 | `0.87%` (18) | `54.26%` | #10 (`15.0957`) | `-2` (`-0.8124`) |
| 13 | **Vasily Smyslov** | `16.5310` | `16.5975` (#13) | 87 | 2,614 | `0.92%` (24) | `56.89%` | #13 (`17.9904`) | `+0` (`-1.4594`) |
| 14 | **Mikhail Botvinnik** | `17.1017` | `18.1499` (#16) | 172 | 5,468 | `1.24%` (68) | `58.43%` | #14 (`18.7366`) | `+0` (`-1.6349`) |
| 15 | **Mikhail Tal** | `17.1176` | `17.7634` (#15) | 42 | 1,429 | `0.91%` (13) | `57.52%` | #15 (`20.0426`) | `+0` (`-2.9250`) |
| 16 | **Alexander Alekhine** | `17.8458` | `17.3858` (#14) | 140 | 4,371 | `1.14%` (50) | `58.34%` | #16 (`20.1249`) | `+0` (`-2.2791`) |
| 17 | **Emanuel Lasker** | `18.6003` | `18.4357` (#17) | 102 | 3,533 | `1.50%` (53) | `55.00%` | #17 (`20.4751`) | `+0` (`-1.8748`) |
| 18 | **Max Euwe** | `25.0936` | `26.1765` (#18) | 74 | 2,095 | `2.53%` (53) | `55.66%` | #18 (`27.6749`) | `+0` (`-2.5814`) |
| 19 | **Wilhelm Steinitz** | `30.5244` | `32.1067` (#19) | 115 | 3,379 | `3.97%` (134) | `53.89%` | #19 (`32.7831`) | `+0` (`-2.2587`) |

### 5.4 Combined Leaderboard: All 42 Classical World Championship Players (19 Champions + 23 Contenders, Untruncated)

| Rank | Player | Role | Corrected ACPL (Full) | Games | Moves (Full) | Blunders / 100 | Best-Move % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Magnus Carlsen** | World Champion | `6.8466` | 56 | 1,975 | `0.35%` (7) | `61.67%` |
| 2 | **Sergey Karjakin** | Match Challenger | `7.5316` | 12 | 459 | `0.22%` (1) | `61.44%` |
| 3 | **Fabiano Caruana** | Match Challenger | `7.6616` | 12 | 464 | `0.00%` (0) | `59.05%` |
| 4 | **Javokhir Sindarov** | World Champion | `8.4084` | 13 | 382 | `0.26%` (1) | `64.14%` |
| 5 | **Peter Leko** | Match Challenger | `10.3912` | 28 | 680 | `0.59%` (4) | `62.21%` |
| 6 | **Viswanathan Anand** | World Champion | `10.8493` | 87 | 2,150 | `0.70%` (15) | `62.98%` |
| 7 | **Boris Gelfand** | Match Challenger | `11.1252` | 26 | 527 | `0.57%` (3) | `65.28%` |
| 8 | **Gukesh Dommaraju** | World Champion | `11.2117` | 27 | 822 | `0.73%` (6) | `56.93%` |
| 9 | **Bobby Fischer** | World Champion | `11.4617` | 20 | 626 | `0.32%` (2) | `61.66%` |
| 10 | **Veselin Topalov** | Match Challenger | `11.5075` | 23 | 871 | `0.69%` (6) | `62.00%` |
| 11 | **Vladimir Kramnik** | World Champion | `11.8211` | 62 | 1,599 | `0.69%` (11) | `62.54%` |
| 12 | **Carl Schlechter** | Match Challenger | `12.1283` | 10 | 382 | `0.52%` (2) | `52.88%` |
| 13 | **Garry Kasparov** | World Champion | `12.2759` | 193 | 4,643 | `0.78%` (36) | `60.76%` |
| 14 | **Anatoly Karpov** | World Champion | `12.2909` | 191 | 5,080 | `0.65%` (33) | `59.88%` |
| 15 | **Ding Liren** | World Champion | `13.0556` | 28 | 900 | `1.11%` (10) | `58.44%` |
| 16 | **Ian Nepomniachtchi** | Match Challenger | `13.1241` | 25 | 878 | `1.25%` (11) | `59.34%` |
| 17 | **José Raúl Capablanca** | World Champion | `13.6093` | 48 | 1,285 | `0.86%` (11) | `56.58%` |
| 18 | **Peter Svidler** | WCC Tournament | `13.8682` | 14 | 258 | `1.16%` (3) | `63.95%` |
| 19 | **Boris Spassky** | World Champion | `13.9624` | 67 | 2,019 | `0.54%` (11) | `55.42%` |
| 20 | **David Bronstein** | Match Challenger | `14.1391` | 24 | 834 | `0.72%` (6) | `54.68%` |
| 21 | **Tigran Petrosian** | World Champion | `14.2833` | 67 | 2,079 | `0.87%` (18) | `54.26%` |
| 22 | **Viktor Korchnoi** | Match Challenger | `15.6560` | 50 | 1,599 | `1.06%` (17) | `56.79%` |
| 23 | **Vasily Smyslov** | World Champion | `16.5310` | 87 | 2,614 | `0.92%` (24) | `56.89%` |
| 24 | **Mikhail Botvinnik** | World Champion | `17.1017` | 172 | 5,468 | `1.24%` (68) | `58.43%` |
| 25 | **Mikhail Tal** | World Champion | `17.1176` | 42 | 1,429 | `0.91%` (13) | `57.52%` |
| 26 | **Alexander Alekhine** | World Champion | `17.8458` | 140 | 4,371 | `1.14%` (50) | `58.34%` |
| 27 | **Emanuel Lasker** | World Champion | `18.6003` | 102 | 3,533 | `1.50%` (53) | `55.00%` |
| 28 | **Levon Aronian** | WCC Tournament | `19.1056` | 14 | 341 | `1.17%` (4) | `58.94%` |
| 29 | **Nigel Short** | Match Challenger | `19.4237` | 20 | 498 | `1.81%` (9) | `60.44%` |
| 30 | **Alexander Morozevich** | WCC Tournament | `19.8421` | 14 | 437 | `1.37%` (6) | `56.06%` |
| 31 | **Alexander Grischuk** | WCC Tournament | `20.5025` | 13 | 406 | `2.46%` (10) | `58.62%` |
| 32 | **Efim Bogoljubow** | Match Challenger | `22.1341` | 51 | 1,827 | `1.97%` (36) | `56.87%` |
| 33 | **Samuel Reshevsky** | WCC Tournament | `22.7207` | 20 | 555 | `2.88%` (16) | `54.95%` |
| 34 | **Paul Keres** | WCC Tournament | `23.5996` | 20 | 562 | `1.78%` (10) | `53.38%` |
| 35 | **David Janowski** | Match Challenger | `23.9137` | 11 | 394 | `2.54%` (10) | `48.73%` |
| 36 | **Siegbert Tarrasch** | Match Challenger | `24.6219` | 16 | 603 | `2.99%` (18) | `51.08%` |
| 37 | **Max Euwe** | World Champion | `25.0936` | 74 | 2,095 | `2.53%` (53) | `55.66%` |
| 38 | **Frank Marshall** | Match Challenger | `26.9890` | 15 | 455 | `2.42%` (11) | `49.23%` |
| 39 | **Isidor Gunsberg** | Match Challenger | `29.4904` | 19 | 469 | `2.56%` (12) | `49.68%` |
| 40 | **Johannes Zukertort** | Match Challenger | `29.5581` | 20 | 559 | `3.58%` (20) | `56.89%` |
| 41 | **Wilhelm Steinitz** | World Champion | `30.5244` | 115 | 3,379 | `3.97%` (134) | `53.89%` |
| 42 | **Mikhail Chigorin** | Match Challenger | `36.4125` | 40 | 1,040 | `4.62%` (48) | `52.40%` |

---

## 6. Comparison with Previously Published 19-Champion Results (Experiment F)

Comparing our corrected untruncated Stockfish 19 19-champion rankings against the previously published Experiment F leaderboard (`../stockfish-champions/improved/rankings_new_stockfish_exclude14.csv`):

- **ACPL Magnitude Changes:** Every single champion's ACPL decreases by **`-0.51 cp`** (`Ding Liren`, `13.5689 → 13.0556`) to **`-2.96 cp`** (`Bobby Fischer`, `14.4169 → 11.4617`).
- **Ranking Changes (7 of 19 Champions Shift; Top 4 & Bottom 7 Unchanged):**
  - **Moderate Shift — `Bobby Fischer` (`#9 → #5`, `+4` places, `-2.9553 cp`):** Largest beneficiary of resolving both issues. Under the legacy pipeline, `25.40%` of Fischer's moves matched Stockfish 19's top choice yet received positive adjacent-search loss (`4,293 cp` of artificial best-move noise removed on `626` moves!), disproportionately penalizing his sharp tactical accuracy.
  - **Moderate Shift — `Ding Liren` (`#5 → #9`, `-4` places, `-0.5133 cp`):** Experienced the smallest net ACPL drop among champions because resolving UCI aspiration bounds (`80.33%` bounded moves) added `+4.79 cp` before best-move zeroing (`-5.30 cp`).
  - **Minor Shifts (`±1` to `±2` places):** `Vladimir Kramnik` (`#8 → #6`, `+2`), `Garry Kasparov` (`#6 → #7`, `-1`), `Anatoly Karpov` (`#7 → #8`, `-1`), `José Raúl Capablanca` (`#11 → #10`, `+1`), `Boris Spassky` (`#12 → #11`, `+1`), and `Tigran Petrosian` (`#10 → #12`, `-2`).
  - **Unchanged Anchors:** `#1 Magnus Carlsen` (`7.8844 → 6.8466`), `#2 Javokhir Sindarov` (`10.0393 → 8.4084`), `#3 Viswanathan Anand` (`12.5439 → 10.8493`), `#4 Gukesh Dommaraju` (`12.5939 → 11.2117`), and `#13–#19` (`Smyslov`, `Botvinnik`, `Tal`, `Alekhine`, `Lasker`, `Euwe`, `Steinitz`) remain in **identical order**.
- **Root Cause & Severity:** All shifts stem cleanly from two transparent methodological corrections (`61.75%` aspiration-bound filtering + `31.9%` verified best-move zero-loss correction) rather than any arithmetic error in the previously published study. The published 19-champion files remain preserved untouched; for cross-study storytelling, the corrected 42-player comparison is strictly apples-to-apples.

---

## 7. Research Package & External Dependencies (`stockfish_contenders_complete.zip`)

The clean archival bundle **`stockfish_contenders_complete.zip`** packages all datasets, SQLite cache (`challengers_state.db`, WAL-checkpointed cleanly with zero `-wal`/`-shm` sidecars), configs, scripts, tests, audit scripts, validation reports, and CSV/JSON/Markdown results while excluding `__pycache__/`, `process.lock`, temporary files, virtual environments, and duplicate large third-party archives.

**External Dependencies Required for Full End-to-End Engine Reproduction:**
1. **Python `3.13.0`** with `numpy==2.4.6` and `chess==1.11.2` (`pip install -r requirements.txt`).
2. **Official Stockfish 19 Windows binary** (`sf_19`, `stockfish-windows-x86-64-universal.exe`, `SHA-256: 45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0`, downloadable from https://github.com/official-stockfish/Stockfish/releases/tag/sf_19).
3. **Pinned Classical WCC PGN Archive** (`historical.zip`, `SHA-256: 415af319541549f8c67cc7c148487f2e7249b4e95a14ae7578af9fe84b366fe0`, commit `f7532b3a0a6370fc4451a089e32b686a3b96238a` of `michael1241/wcc_analysis`) — not duplicated inside the ZIP per non-duplication and licensing policy; all `88,933` replayed moves and `79,420` positions are already embedded in `move_evaluations.csv` and `challengers_state.db` for immediate statistical reproduction without external downloads.

---

## 8. Final Audit Verdict

### **PASS WITH LIMITATIONS**

- **Critical Issues:** **`0`** (zero missing, corrupted, illegal, misaligned, or miscalculated evaluations; `0` unresolved defects across all 6 methodological issue categories; `60/60` live Stockfish 19 UCI replays matched bit-for-bit; `0` modifications to prior published files).
- **Minor Issues (Disclosed & Resolved via Companion Exports):**
  1. **`AUD-C01` (Primary CSV 200-Ply Mask vs. Untruncated Full Games):** `challenger_rankings.csv` / `move_weighted_rankings.csv` / `game_weighted_rankings.csv` retained `in_200_mask == 1` for exact legacy comparability while `move_evaluations.csv` evaluated all `88,933` full plies. Mitigated by exporting dedicated `untruncated_*_rankings.csv` tables alongside the `200-ply` tables (`0` rank changes within 23 contenders, 17 H2H challengers, or 19 champions; 2 swaps in combined 42-player ordering).
  2. **`AUD-C02` (Mid-Iteration `diff_pv` Choice on 3.53% of Positions):** On `2,800 / 79,417` (`3.53%`) searches where a new move overtook the previous PV on an incomplete bounded iteration, pairing `exact_best_uci` with `exact_clipped_white_cp` keeps score and move from the exact same completed search tree; switching to `final_best_uci` yields Spearman `ρ = 0.9990` with identical Top 3 (`Karjakin`, `Caruana`, `Leko`).
- **Unavoidable Statistical Limitations:** Small single-match sample sizes (`10–14` games for 9 flagged contenders including `#1 Karjakin` [12] and `#2 Caruana` [12]), overlapping 95% bootstrap confidence intervals across adjacent ranks (Karjakin vs Caruana 95% gap CI `[-3.08, +4.08]` cp), cross-era opening/engine preparation extending past move 14, fixed `100/200 cp` thresholds without complexity weighting, and finite `100,000`-node search depth (~15–16 plies, no Syzygy tablebases).
