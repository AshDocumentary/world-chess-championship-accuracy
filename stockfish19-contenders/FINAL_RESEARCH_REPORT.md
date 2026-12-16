# Final Research Report: Stockfish 19 Ranked Every World Chess Championship Challenger Who Never Won (1886–2026)

**Validation Verdict:** **PASS WITH LIMITATIONS**  
**Project Directory:** [`stockfish19-contenders/`](.)  
**Engine & Configuration:** Official Stockfish 19 (`nn-1a298aa575a0.nnue`, `SHA-256: 45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0`), `100,000` nodes/position, `Threads=1`, `Hash=8 MiB`, `MultiPV=1`, `ucinewgame` per unique move-history prefix, first 14 full moves (`plies 1–28`) excluded, `±1000 cp` clipping, exact unbounded UCI scoring (Issue 5.B resolved) + verified engine-best-move zero-loss rule (Issue 5.A resolved).

---

## 1. Complete List of Eligible Challengers (`N = 23`)

Under the exact 51-event classical World Chess Championship succession (`1886–2026`) used in the prior 19-champion study, **23 players** competed directly for the classical/unified World Chess Championship without ever winning the classical title (`17` head-to-head title match challengers + `6` official `1948` & `2007` World Championship Title Tournament contenders):

| # | Challenger | Category | Era | Eligible Event(s) | Classical Games | Qual. Games (`ply≥29`) | Analyzed Moves (`ply 29..200`) | Small Sample Flag |
|---:|---|---|---|---|---:|---:|---:|---:|
| 1 | **Johannes Zukertort** | Match Challenger | 1886–1910 Pre-WWI | 1886 vs Steinitz | 20 | 20 | 559 | 0 |
| 2 | **Mikhail Chigorin** | Match Challenger | 1886–1910 Pre-WWI | 1889, 1892 vs Steinitz | 40 | 40 | 1,040 | 0 |
| 3 | **Isidor Gunsberg** | Match Challenger | 1886–1910 Pre-WWI | 1890 vs Steinitz | 19 | 19 | 469 | 0 |
| 4 | **Frank Marshall** | Match Challenger | 1886–1910 Pre-WWI | 1907 vs Lasker | 15 | 15 | 455 | 0 |
| 5 | **Siegbert Tarrasch** | Match Challenger | 1886–1910 Pre-WWI | 1908 vs Lasker | 16 | 16 | 584 *(603 full)* | 0 |
| 6 | **Carl Schlechter** | Match Challenger | 1886–1910 Pre-WWI | 1910a vs Lasker (tied 5–5) | 10 | 10 | 382 | **1** |
| 7 | **David Janowski** | Match Challenger | 1886–1910 Pre-WWI | 1910b vs Lasker *(1909 excl.)* | 11 | 11 | 394 | **1** |
| 8 | **Efim Bogoljubow** | Match Challenger | 1921–1948 Interwar | 1929, 1934 vs Alekhine | 51 | 51 | 1,827 | 0 |
| 9 | **Paul Keres** | WCC Tournament | 1921–1948 Interwar | 1948 WCC Tournament | 20 | 20 | 562 | 0 |
| 10 | **Samuel Reshevsky** | WCC Tournament | 1921–1948 Interwar | 1948 WCC Tournament | 20 | 20 | 555 | 0 |
| 11 | **David Bronstein** | Match Challenger | 1951–1972 Postwar | 1951 vs Botvinnik (tied 12–12) | 24 | 24 | 834 | 0 |
| 12 | **Viktor Korchnoi** | Match Challenger | 1978–2004 Classical/Split | 1978, 1981 vs Karpov | 50 | 50 | 1,575 *(1,599 full)* | 0 |
| 13 | **Nigel Short** | Match Challenger | 1978–2004 Classical/Split | 1993 PCA vs Kasparov | 20 | 20 | 498 | 0 |
| 14 | **Peter Leko** | Match + WCC Tourn. | 1978–2004 Classical/Split | 2004 vs Kramnik (tied 7–7) + 2007 Tourn. | 28 | 28 | 680 *(300 H2H)* | 0 |
| 15 | **Veselin Topalov** | Match Challenger | 2006–2026 Unified | 2006 vs Kramnik + 2010 vs Anand | 23 | 23 | 871 | 0 |
| 16 | **Boris Gelfand** | Match + WCC Tourn. | 2006–2026 Unified | 2007 Tourn. + 2012 vs Anand (tied 6–6) | 26 | 26 | 527 *(179 H2H)* | 0 |
| 17 | **Peter Svidler** | WCC Tournament | 2006–2026 Unified | 2007 WCC Tournament | 14 | 14 | 258 | **1** |
| 18 | **Alexander Morozevich** | WCC Tournament | 2006–2026 Unified | 2007 WCC Tournament | 14 | 14 | 437 | **1** |
| 19 | **Levon Aronian** | WCC Tournament | 2006–2026 Unified | 2007 WCC Tournament | 14 | 14 | 341 | **1** |
| 20 | **Alexander Grischuk** | WCC Tournament | 2006–2026 Unified | 2007 WCC Tournament | 14 | 13 | 406 | **1** |
| 21 | **Sergey Karjakin** | Match Challenger | 2006–2026 Unified | 2016 vs Carlsen (tied 6–6) | 12 | 12 | 459 | **1** |
| 22 | **Fabiano Caruana** | Match Challenger | 2006–2026 Unified | 2018 vs Carlsen (tied 6–6) | 12 | 12 | 449 *(464 full)* | **1** |
| 23 | **Ian Nepomniachtchi** | Match Challenger | 2006–2026 Unified | 2021 vs Carlsen + 2023 vs Ding (tied 7–7) | 25 | 25 | 843 *(878 full)* | 0 |

*(Full normalized aliases and provenance in [`eligible_challengers.csv`](eligible_challengers.csv).)*

---

## 2. Complete List of Excluded Players & Reasons (`N = 39` Audited)

- **All 19 Classical / Unified World Chess Champions (Excluded):** `Wilhelm Steinitz`, `Emanuel Lasker`, `José Raúl Capablanca`, `Alexander Alekhine`, `Max Euwe`, `Mikhail Botvinnik`, `Vasily Smyslov` *(even though unsuccessful in 1948, 1954, 1958)*, `Mikhail Tal`, `Tigran Petrosian`, `Boris Spassky` *(unsuccessful in 1966)*, `Bobby Fischer`, `Anatoly Karpov`, `Garry Kasparov`, `Vladimir Kramnik`, `Viswanathan Anand` *(unsuccessful in 1995 PCA)*, `Magnus Carlsen`, `Ding Liren`, `Gukesh Dommaraju`, and `Javokhir Sindarov`.
- **Mark Taimanov (Excluded — Candidates Only):** Competed in 1953 Zurich Candidates and lost 1971 Candidates Quarterfinal 0–6 to Fischer; never competed in a World Championship match or title tournament.
- **Reuben Fine (Excluded — Withdrew):** Invited to 1948 WCC Tournament; withdrew before Round 1 (`0` WCC games).
- **FIDE Split-Era (1993–2005) Contenders Without Classical/Unified Appearances (Excluded):** `Jan Timman` (1993 FIDE), `Gata Kamsky` (1996 FIDE), `Alexei Shirov` (1998 unplayed qualifier / 2000 FIDE finalist), `Alexander Khalifman` (1999 FIDE), `Vladimir Akopian` (1999 FIDE), `Ruslan Ponomariov` (2002 FIDE), `Vassily Ivanchuk` (2002 FIDE), `Rustam Kasimdzhanov` (2004 FIDE / 2005 San Luis), `Michael Adams` (2004 FIDE / 2005 San Luis), `Judit Polgár` (2005 San Luis).
- **Pre-1886 Unofficial & Notable Candidates-Only Players (Excluded):** `Paul Morphy`, `Adolf Anderssen`, `Akiba Rubinstein` (1914 match cancelled by WWI), `Salo Flohr` (1938 unplayed), `Efim Geller`, `Bent Larsen`, `Lajos Portisch`, `Hikaru Nakamura`. *(Complete table in [`excluded_players.csv`](excluded_players.csv).)*

---

## 3. Total Games & Moves Analyzed

- **Full Classical WCC Archive Evaluated:** `51` events, `1,079` PGN records (`24` documented exclusions: `10` disputed 1909 exhibition, `2` forfeits, `12` rapid tiebreaks), **`1,055` retained classical games**, **`1,045` qualifying games** at `ply >= 29`, **`79,420` unique positions** (`79,417` nonterminal searches + `3` terminal board states), **`88,933` total moves (`88,656` in `200-ply` mask)**.
- **Challenger Dataset Totals:**
  - **`463` challenger classical games** (`374` head-to-head title match games + `89` games across the 1948 & 2007 tournaments).
  - **`462` qualifying challenger games** reaching `ply >= 29` (`2007-41` Grischuk–Kramnik ended at ply 25).
  - **`15,005` analyzed challenger moves** in the primary `ply 29..200` comparable scope (`11,718` in head-to-head matches only; **`15,098` untruncated** including all `93` late-endgame marathon moves beyond ply 200).

---

## 4. Move-Weighted ACPL Rankings (Primary Leaderboard, `ply >= 29`, `±1000 cp`)

| Rank | Challenger | Move ACPL | 95% Event-Strat. CI | Rank CI | Qual. Games | Moves | Best-Move % | Blunders / 100 | Major Mistakes / 100 (`100–199`) |
|---:|---|---:|---|---|---:|---:|---:|---:|---:|
| 1 | **Sergey Karjakin** *(small)* | **7.5316** | `4.87–9.57` | `1–4` | 12 | 459 | `61.44%` | `0.22` | `1.09` |
| 2 | **Fabiano Caruana** *(small)* | **7.9065** | `5.21–10.55` | `1–5` | 12 | 449 | `58.35%` | `0.00` | `1.56` |
| 3 | **Peter Leko** | **10.3912** | `7.33–13.80` | `1–8` | 28 | 680 | `62.21%` | `0.59` | `2.35` |
| 4 | **Boris Gelfand** | **11.1252** | `7.14–15.43` | `1–10` | 26 | 527 | `65.28%` | `0.57` | `2.28` |
| 5 | **Veselin Topalov** | **11.5075** | `7.50–16.35` | `2–11` | 23 | 871 | `62.00%` | `0.69` | `2.18` |
| 6 | **Carl Schlechter** *(small)* | **12.1283** | `8.35–16.13` | `2–10` | 10 | 382 | `52.88%` | `0.52` | `2.62` |
| 7 | **Ian Nepomniachtchi** | **12.4757** | `8.10–18.22` | `2–12` | 25 | 843 | `60.62%` | `1.19` | `1.54` |
| 8 | **Peter Svidler** *(small, T)* | **13.8682** | `7.24–20.78` | `2–14` | 14 | 258 | `63.95%` | `1.16` | `2.33` |
| 9 | **David Bronstein** | **14.1391** | `11.12–17.09` | `5–12` | 24 | 834 | `54.68%` | `0.72` | `2.40` |
| 10 | **Viktor Korchnoi** | **15.7137** | `12.14–19.54` | `6–13` | 50 | 1,575 | `57.33%` | `1.08` | `2.67` |
| 11 | **Levon Aronian** *(small, T)* | **19.1056** | `11.59–27.12` | `6–20` | 14 | 341 | `58.94%` | `1.17` | `4.99` |
| 12 | **Nigel Short** | **19.4237** | `12.63–26.43` | `7–19` | 20 | 498 | `60.44%` | `1.81` | `4.02` |
| 13 | **Alexander Morozevich** *(small, T)* | **19.8421** | `13.13–28.54` | `8–20` | 14 | 437 | `56.06%` | `1.37` | `4.12` |
| 14 | **Alexander Grischuk** *(small, T)* | **20.5025** | `14.26–27.54` | `9–20` | 13 | 406 | `58.62%` | `2.46` | `3.45` |
| 15 | **Efim Bogoljubow** | **22.1341** | `18.82–25.78` | `12–19` | 51 | 1,827 | `56.87%` | `1.97` | `4.98` |
| 16 | **Samuel Reshevsky** *(T)* | **22.7207** | `15.05–31.10` | `10–21` | 20 | 555 | `54.95%` | `2.88` | `3.24` |
| 17 | **Paul Keres** *(T)* | **23.5996** | `17.61–30.85` | `12–21` | 20 | 562 | `53.38%` | `1.78` | `4.80` |
| 18 | **David Janowski** *(small)* | **23.9137** | `15.26–40.01` | `10–23` | 11 | 394 | `48.73%` | `2.54` | `3.81` |
| 19 | **Siegbert Tarrasch** | **25.2432** | `18.18–35.95` | `12–23` | 16 | 584 | `51.88%` | `3.08` | `3.42` |
| 20 | **Frank Marshall** | **26.9890** | `17.88–36.42` | `12–23` | 15 | 455 | `49.23%` | `2.42` | `4.84` |
| 21 | **Isidor Gunsberg** | **29.4904** | `20.84–40.04` | `14–23` | 19 | 469 | `49.68%` | `2.56` | `7.04` |
| 22 | **Johannes Zukertort** | **29.5581** | `23.19–37.57` | `17–23` | 20 | 559 | `56.89%` | `3.58` | `6.80` |
| 23 | **Mikhail Chigorin** | **36.4125** | `29.88–44.25` | `21–23` | 40 | 1,040 | `52.40%` | `4.62` | `7.31` |

*(Head-to-Head Match-Only Sub-Ranking [`N = 17`, excluding 1948 & 2007 tournaments]: **#1 Boris Gelfand `6.6983` [179 moves]**, **#2 Sergey Karjakin `7.5316` [459]**, **#3 Fabiano Caruana `7.9065` [449]**, **#4 Peter Leko `10.1600` [300]**, **#5 Veselin Topalov `11.5075` [871]**, **#6 Carl Schlechter `12.1283` [382]**, **#7 Ian Nepomniachtchi `12.4757` [843]**, **#8 David Bronstein `14.1391` [834]**, **#9 Viktor Korchnoi `15.7137` [1,575]**, **#10 Nigel Short `19.4237` [498]**; full table in [`sensitivity_analysis.csv`](sensitivity_analysis.csv).)*

---

## 5. Game-Weighted ACPL Rankings (Secondary Leaderboard, Spearman $\rho = 0.9674$)

The **Top 4 are identical** under both move-weighted and game-weighted ACPL (`#1 Karjakin 5.9609`, `#2 Caruana 7.6795`, `#3 Leko 8.0699`, `#4 Gelfand 9.3134`). Notable rank shifts under equal game weighting (`game_weighted_rankings.csv`):
- **Biggest Risers:** `Frank Marshall` (`#20 → #17`, `+3`), `Peter Svidler` (`#8 → #6`, `+2`), `Samuel Reshevsky` (`#16 → #14`, `+2`), `Isidor Gunsberg` (`#21 → #19`, `+2`), `Carl Schlechter` (`#6 → #5`, `+1`).
- **Biggest Fallers:** `David Janowski` (`#18 → #23`, `-5`, game-weighted `39.30` vs move-weighted `23.91` due to catastrophic short losses), `Alexander Morozevich` (`#13 → #16`, `-3`), `Veselin Topalov` (`#5 → #7`, `-2`).

---

## 6. Additional Performance Metrics Highlights

Full player-level dispersion, quadratic loss, color split, and maximum single-move blunder metrics are tabulated in [`challenger_rankings.csv`](challenger_rankings.csv):
- **Median CPL:** `0.0 cp` for all 23 challengers (every contender matches Stockfish or loses `0 cp` on `> 50%` of post-opening moves once engine-best-move noise is removed).
- **Lowest RMSPL (Quadratic Error Control):** `Fabiano Caruana` (`22.69 cp`, `MSPL = 514.75`, **0 blunders** in 449 moves, max single-move loss `181 cp` on `2018-01` `37.Kd2`) narrowly leads `Sergey Karjakin` (`23.09 cp`, `MSPL = 533.15`, 1 blunder `256 cp` on `2016-08` `37...Qd3`).
- **Highest Exact Engine-Best-Move Rate:** `Boris Gelfand` (`65.28%` overall; `65.36%` in 2012 vs Anand), followed by `Peter Svidler` (`63.95%`), `Peter Leko` (`62.21%`), `Veselin Topalov` (`62.00%`), and `Sergey Karjakin` (`61.44%`).
- **White vs. Black Splits:** `Sergey Karjakin` leads with White (`5.88 ACPL` vs `9.00` Black), while `Fabiano Caruana` leads with Black (`5.23 ACPL` vs `10.64` White). `Ian Nepomniachtchi` exhibits a striking color split (`8.65 ACPL` with White — `#2` overall — vs `15.96 ACPL` with Black; `6.70` White vs `20.78` Black in 2023 vs Ding!).
- **Largest Single-Move Loss:** `Mikhail Chigorin` (`1,405 cp` on `1892-23` `32.Bb4??`, turning a completely winning position into mate-in-2 — famous "mate in two" blunder ending the 1892 match!), followed by `Viktor Korchnoi` (`1,000 cp` on `1978-17` `39.Ra1??`, walking into `39...Nf3+` mate!) and `Frank Marshall` (`985 cp` on `1907-03` `42.Rf1??`).

---

## 7. Most Surprising Results

1. **Sergey Karjakin Edged Fabiano Caruana (`7.53` vs `7.91 cp`) — AND Both Beat Prime Magnus Carlsen's Era Peers:** After resolving UCI bounds and best-move noise, Karjakin (`7.5316`, 2016) takes `#1` overall ahead of Caruana (`7.9065`, 2018) by `0.3749 cp` (though their 95% paired gap CI `[-3.08, +4.08]` spans zero, with Karjakin lower in `59.03%` of bootstrap draws). Caruana achieved **`0.00` blunders per 100 moves** across 449 post-opening moves against Carlsen.
2. **Eight of 22 Head-to-Head Challengers Out-Accuraced the World Champion Who Kept the Crown:** In [`match_performance.csv`](match_performance.csv), **8 unsuccessful challengers** posted lower classical ACPL than the defending/winning World Champion: `2012 Gelfand` (`6.70` vs `Anand 9.06`), `2016 Karjakin` (`7.53` vs `Carlsen 7.57`), `2004 Leko` (`10.16` vs `Kramnik 11.46`), `2006 Topalov` (`11.97` vs `Kramnik 12.93`), `1910a Schlechter` (`12.13` vs `Lasker 15.21`), `1951 Bronstein` (`14.14` vs `Botvinnik 16.53`), `1886 Zukertort` (`29.56` vs `Steinitz 30.59`), and `1889 Chigorin` (`32.86` vs `Steinitz 33.61`).
3. **Boris Gelfand's 2012 Match (`6.70 ACPL`, 0 Blunders) Is the #1 Single-Match Challenger Performance in History:** Excluding the 2007 tournament (`13.40 ACPL`), Gelfand's 2012 match against Anand (`6.6983 ACPL`, `65.36%` exact best moves, `5.07` game-weighted ACPL) ranks `#1` among all 17 match challengers in head-to-head play (albeit over a short `179`-move post-opening sample).
4. **1910's Carl Schlechter Ranks #6 All-Time (`12.13 ACPL`):** Playing 116 years ago without computers or opening databases, Schlechter finished ahead of `Ian Nepomniachtchi` (`#7`), `Peter Svidler` (`#8`), `David Bronstein` (`#9`), `Viktor Korchnoi` (`#10`), `Levon Aronian` (`#11`), `Nigel Short` (`#12`), `Alexander Morozevich` (`#13`), and `Alexander Grischuk` (`#14`), and outplayed Emanuel Lasker by `3.09 cp/move` (`12.13 vs 15.21`).
5. **Ian Nepomniachtchi Played Better in 2021 (Losing `3.5–7.5` to Carlsen) Than in 2023 (Tying `7–7` with Ding):** Nepomniachtchi averaged `10.77 ACPL` in 2021 (just 3 blunders in 380 moves, overwhelmed by Carlsen's extraordinary `6.22 ACPL`) vs `13.88 ACPL` in 2023 (7 blunders in 463 moves, `20.78 ACPL` with Black!).

---

## 8. Comparison with the 19 World Chess Champions (Apples-to-Apples Corrected Stockfish 19)

Because Option C re-evaluated **all 1,055 classical WCC games**, we placed all **19 World Champions** and **23 Challengers** onto the **exact same corrected Stockfish 19 scale** (`challenger_rankings.json -> combined_all_42_wcc_players`):

| Overall Rank (of 42) | Player | Role | Corrected SF19 ACPL | Legacy Bounded ACPL | Qual. Games | Analyzed Moves |
|---:|---|---|---:|---:|---:|---:|
| 1 | **Magnus Carlsen** | World Champion (#1) | **6.9695** | 7.8844 | 56 | 1,903 |
| 2 | **Sergey Karjakin** | Challenger (#1) | **7.5316** | 8.1242 | 12 | 459 |
| 3 | **Fabiano Caruana** | Challenger (#2) | **7.9065** | 7.9911 | 12 | 449 |
| 4 | **Javokhir Sindarov** | World Champion (#2) | **8.4084** | 10.0393 | 13 | 382 |
| 5 | **Peter Leko** | Challenger (#3) | **10.3912** | 12.2750 | 28 | 680 |
| 6 | **Viswanathan Anand** | World Champion (#3) | **10.9070** | 12.5439 | 87 | 2,129 |
| 7 | **Boris Gelfand** | Challenger (#4) | **11.1252** | 12.4687 | 26 | 527 |
| 8 | **Gukesh Dommaraju** | World Champion (#4) | **11.2390** | 12.5939 | 27 | 820 |
| 9 | **Bobby Fischer** | World Champion (#5) | **11.4617** | 14.4169 | 20 | 626 |
| 10 | **Veselin Topalov** | Challenger (#5) | **11.5075** | 14.4856 | 23 | 871 |
| 11 | **Vladimir Kramnik** | World Champion (#6) | **11.8211** | 13.9468 | 62 | 1,599 |
| 12 | **Carl Schlechter** | Challenger (#6) | **12.1283** | 13.0654 | 10 | 382 |
| 13 | **Garry Kasparov** | World Champion (#7) | **12.2805** | 13.6794 | 193 | 4,641 |
| 14 | **Anatoly Karpov** | World Champion (#8) | **12.3107** | 13.8744 | 191 | 5,056 |
| 15 | **Ian Nepomniachtchi** | Challenger (#7) | **12.4757** | 13.7782 | 25 | 843 |

- **Magnus Carlsen (`6.97 ACPL`) remains `#1` of all 42 WCC players**, but **Karjakin (`#2`) and Caruana (`#3`) outscore 18 of the 19 World Chess Champions** (every champion except Carlsen!).
- **Major Champion Bonus Finding:** Under the corrected pipeline, **Bobby Fischer jumps `+4` places among the 19 Champions (`#9 → #5`, `14.42 → 11.46 ACPL`)**, overtaking Kramnik (`#6`), Kasparov (`#7`), Karpov (`#8`), and Ding Liren (`#9`, `13.06 ACPL`).

---

## 9. Impact of Correcting Previous Evaluation Issues (`evaluation_corrections.csv`)

1. **UCI Aspiration Bounds (Issue 5.B):** Across all `79,417` nonterminal searches, **`61.75%`** (`22,508 lowerbound` + `26,529 upperbound`, with `2,800` mid-iteration PV shifts) terminated on aspiration bounds. Between `55.0%` (`Chigorin`) and `84.5%` (`Grischuk`) of every challenger's moves had a bounded `before` or `after` evaluation. Replacing incomplete aspiration bounds with exact completed iteration evaluations (before best-move zeroing) increased unadjusted ACPL by `+2.60 to +7.58 cp` because earlier exact iterations have slightly shallower depth (`D-1`), exposing wider horizon jitter when adjacent searches remain unadjusted.
2. **Verified Engine-Best-Move Zero-Loss Rule (Issue 5.A):** On exact unbounded searches, **`31.4%` of challenger moves (`4,712 / 15,005`)** matched `exact_best_uci` yet still carried positive adjacent-search horizon loss (`106,494 cp` total artificial noise removed!). Zeroing loss on verified engine-best moves eliminates this horizon artifact cleanly.
3. **Net Combined Impact (`Legacy Bounded → Corrected Primary`):**
   - Every challenger's ACPL drops (`-0.08 cp` for Caruana to `-9.33 cp` for Zukertort).
   - **Rank Shifts Among Challengers (9 of 23 players shift):** `Karjakin #2 → #1 (+1)`, `Caruana #1 → #2 (-1)`, `Topalov #7 → #5 (+2)`, `Schlechter #5 → #6 (-1)`, `Nepomniachtchi #6 → #7 (-1)`, `Svidler #9 → #8 (+1)`, `Bronstein #8 → #9 (-1)`, `Bogoljubow #17 → #15 (+2)`, `Keres #15 → #17 (-2)`. Spearman correlation between legacy bounded and corrected primary challenger rankings is **$\rho = 0.9911$**.

---

## 10. Statistical Limitations

- **High Pairwise Bootstrap Overlap:** All top-10 adjacent rank pairs have 95% bootstrap gap CIs spanning zero (e.g., `#1 Karjakin vs #2 Caruana`: gap `0.375 cp`, 95% CI `[-3.08, +4.08]`), reflecting small single-match sample sizes (`10–14` games for 9 flagged contenders).
- **Era & Preparation Confounding:** Removing 14 full moves cannot neutralize modern computer preparation, tablebase/endgame knowledge, or differences in time controls and opponent pressure across 140 years.
- **Fixed Thresholds & Finite Nodes:** Fixed `100/200 cp` thresholds do not adjust for positional complexity or already-decided evaluations; `100,000` nodes averages depth 15–16 without Syzygy tablebases. Full disclosure in [`LIMITATIONS.md`](LIMITATIONS.md).

---

## 11. Potential Documentary Storytelling Angles

1. **"The Challengers Who Played Better Than the Champion — And Still Lost":** Spotlight the **8** classical title matches where the challenger posted a lower ACPL than the World Champion (`2012 Gelfand vs Anand`, `2016 Karjakin vs Carlsen`, `2004 Leko vs Kramnik`, `1910a Schlechter vs Lasker`, `1951 Bronstein vs Botvinnik`) — how draw odds and rapid tiebreaks decided chess history!
2. **"Carlsen's Two Shadows — The Minister of Defense vs. Zero-Blunder Caruana":** Contrast `#1 Karjakin` (`7.53 ACPL`, `#1` with White `5.88`, famous defensive resilience in 2016) vs `#2 Caruana` (`7.91 ACPL`, **`0` blunders in 449 moves**, `#1` with Black `5.23` in 2018) — both more accurate than **18 of 19 World Champions**, both denied the title exclusively by Magnus Carlsen in rapid tiebreaks.
3. **"The 1910 Anomaly — Carl Schlechter's Century-Defying Precision":** How a quiet Viennese master in 1910 (`12.13 ACPL`, `#6` overall) out-accuraced Emanuel Lasker by `3.09 cp/move`, stood one draw away from the crown in Game 10, and ranks ahead of multiple 21st-century 2800-rated grandmasters.
4. **"The Single Blunder That Haunts a Career":** Contrast `Nepomniachtchi` in 2021 (`10.77 ACPL`, crushed by Carlsen's `6.22`) vs 2023 (`13.88 ACPL`, collapsed with Black `20.78`), `Korchnoi`'s `1,000 cp` `39.Ra1??` in 1978 Game 17, and `Chigorin`'s `1,405 cp` `32.Bb4??` mate-in-two blunder in 1892 Game 23.
5. **"What Fixing Stockfish's Hidden Bug Revealed":** Briefly explain how uncovering the `61.75%` aspiration-bound bug and best-move horizon noise flipped `#1` from Caruana to Karjakin — and catapulted **Bobby Fischer from `#9` to `#5`** among all 19 World Champions!

---

## 12. Final Validation Verdict

### **PASS WITH LIMITATIONS**

- **Technical & Statistical Verification:** **13 / 13** independent zero-import checks in [`independent_validate.py`](independent_validate.py) and **8 / 8** unit/integration tests in [`test_pipeline.py`](test_pipeline.py) **PASSED** with zero calculation, alignment, sign, clipping, UCI bound, or source-preservation errors.
- **Why "WITH LIMITATIONS":** As transparently documented in [`LIMITATIONS.md`](LIMITATIONS.md), cross-era ACPL rankings remain observational measures of agreement with a finite-node engine and are subject to small single-match sample sizes (`10–14` games), overlapping 95% confidence intervals, modern preparation past move 14, and varying opponent/complexity profiles.
