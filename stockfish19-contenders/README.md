# Stockfish 19 Ranked Every World Chess Championship Challenger Who Never Won (1886–2026)

Reproducible chess accuracy study and companion 7-chapter documentary analyzing the post-opening move accuracy (`ply >= 29`, after full move 14) of all **23** historically verified classical World Chess Championship contenders (`17` head-to-head title match challengers + `6` official `1948`/`2007` World Championship Title Tournament contenders) who never became a recognized classical/unified World Chess Champion — evaluated uniformly with **Stockfish 19 (`nn-1a298aa575a0.nnue`, `100,000` nodes/position, untruncated full games)**.

This project is the methodological follow-up to *"I Ranked All 19 World Chess Champions Again Using Stockfish 19"*. It resolves three audited evaluation inconsistencies from the previous study:
1. **Verified Engine-Best-Move Zero-Loss Rule** — eliminates artificial positive loss when a player plays Stockfish 19's exact `#1` recommended move from the completed pre-move search.
2. **UCI Aspiration-Bound Filtering (`lowerbound` / `upperbound`)** — selects the last completed exact (unbounded) iteration rather than treating incomplete aspiration bounds as exact scores (`61.75%` of searches).
3. **Removal of the 200-Ply Game-Length Cap** — evaluates all `277` previously omitted marathon/terminal plies (`88,933` full moves across `1,055` classical WCC games, `79,420 / 79,420` unique positions, `0` missing evaluations, `60 / 60` live Stockfish 19 replays matched bit-for-bit).

> **Important Framing:** Average Centipawn Loss (ACPL) measures move-level agreement with Stockfish 19 within analyzed championship games. It is **not** a measure of overall playing strength, Elo rating, or historical greatness. Veselin Topalov won the **2005 FIDE World Championship** during the split era; he is classified as a contender strictly within the classical and unified championship lineage used by this study.

---

## 1. All 23 Unsuccessful World Championship Contenders (Untruncated, `ply >= 29`)

Source: [`untruncated_challenger_rankings.csv`](untruncated_challenger_rankings.csv)

| Rank | Contender | Classification | Move ACPL | Game ACPL (Rk) | Qual. Games | Analyzed Moves | Best-Move % | Blunders / 100 (`≥200 cp`) |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | **Sergey Karjakin** | Match Challenger | `7.53` (`7.5316`) | `5.96` (#1) | 12 | 459 | `61.44%` | `0.22` (1) |
| 2 | **Fabiano Caruana** | Match Challenger | `7.66` (`7.6616`) | `7.53` (#2) | 12 | 464 | `59.05%` | `0.00` (0) |
| 3 | **Peter Leko** | Match & Tournament | `10.39` (`10.3912`) | `8.07` (#3) | 28 | 680 | `62.21%` | `0.59` (4) |
| 4 | **Boris Gelfand** | Match & Tournament | `11.13` (`11.1252`) | `9.31` (#4) | 26 | 527 | `65.28%` | `0.57` (3) |
| 5 | **Veselin Topalov*** | Match Challenger | `11.51` (`11.5075`) | `12.84` (#7) | 23 | 871 | `62.00%` | `0.69` (6) |
| 6 | **Carl Schlechter** | Match Challenger | `12.13` (`12.1283`) | `11.50` (#5) | 10 | 382 | `52.88%` | `0.52` (2) |
| 7 | **Ian Nepomniachtchi** | Match Challenger | `13.12` (`13.1241`) | `13.64` (#8) | 25 | 878 | `59.34%` | `1.25` (11) |
| 8 | **Peter Svidler** | Tournament Contender | `13.87` (`13.8682`) | `12.08` (#6) | 14 | 258 | `63.95%` | `1.16` (3) |
| 9 | **David Bronstein** | Match Challenger | `14.14` (`14.1391`) | `13.91` (#9) | 24 | 834 | `54.68%` | `0.72` (6) |
| 10 | **Viktor Korchnoi** | Match Challenger | `15.66` (`15.6560`) | `14.99` (#10) | 50 | 1,599 | `56.79%` | `1.06` (17) |
| 11 | **Levon Aronian** | Tournament Contender | `19.11` (`19.1056`) | `17.38` (#11) | 14 | 341 | `58.94%` | `1.17` (4) |
| 12 | **Nigel Short** | Match Challenger | `19.42` (`19.4237`) | `17.56` (#12) | 20 | 498 | `60.44%` | `1.81` (9) |
| 13 | **Alexander Morozevich** | Tournament Contender | `19.84` (`19.8421`) | `24.37` (#16) | 14 | 437 | `56.06%` | `1.37` (6) |
| 14 | **Alexander Grischuk** | Tournament Contender | `20.50` (`20.5025`) | `19.94` (#13) | 13 | 406 | `58.62%` | `2.46` (10) |
| 15 | **Efim Bogoljubow** | Match Challenger | `22.13` (`22.1341`) | `23.25` (#15) | 51 | 1,827 | `56.87%` | `1.97` (36) |
| 16 | **Samuel Reshevsky** | Tournament Contender | `22.72` (`22.7207`) | `23.16` (#14) | 20 | 555 | `54.95%` | `2.88` (16) |
| 17 | **Paul Keres** | Tournament Contender | `23.60` (`23.5996`) | `27.44` (#18) | 20 | 562 | `53.38%` | `1.78` (10) |
| 18 | **David Janowski** | Match Challenger | `23.91` (`23.9137`) | `39.30` (#23) | 11 | 394 | `48.73%` | `2.54` (10) |
| 19 | **Siegbert Tarrasch** | Match Challenger | `24.62` (`24.6219`) | `32.69` (#20) | 16 | 603 | `51.08%` | `2.99` (18) |
| 20 | **Frank Marshall** | Match Challenger | `26.99` (`26.9890`) | `26.85` (#17) | 15 | 455 | `49.23%` | `2.42` (11) |
| 21 | **Isidor Gunsberg** | Match Challenger | `29.49` (`29.4904`) | `30.36` (#19) | 19 | 469 | `49.68%` | `2.56` (12) |
| 22 | **Johannes Zukertort** | Match Challenger | `29.56` (`29.5581`) | `34.75` (#21) | 20 | 559 | `56.89%` | `3.58` (20) |
| 23 | **Mikhail Chigorin** | Match Challenger | `36.41` (`36.4125`) | `37.93` (#22) | 40 | 1,040 | `52.40%` | `4.62` (48) |

- **Narrow Top Margin:** Karjakin (`7.5316`) edges Caruana (`7.6616`) by `0.1300 cp`. Under an alternative untruncated opening cutoff (`ply >= 21`, excluding 10 full moves), **Fabiano Caruana (`7.28`, 512 moves)** reclaims `#1` ahead of **Sergey Karjakin (`7.39`, 507 moves)**. Their `95%` game-cluster bootstrap uncertainty intervals (`10,000` replicates, seed `190026`, untruncated) overlap substantially: Karjakin `[4.96, 9.51]` vs. Caruana `[5.11, 9.98]`.
- **Head-to-Head Match-Only Sub-Cohort (17 Challengers):** See [`untruncated_h2h_rankings.csv`](untruncated_h2h_rankings.csv).

---

## 2. All 19 Corrected Classical World Champions (Previous vs. Corrected)

Source: [`untruncated_champion_rankings.csv`](untruncated_champion_rankings.csv) compared against preserved Experiment F rankings (`../stockfish-champions/improved/rankings_new_stockfish_exclude14.csv`, untouched).

| Corrected Rank | Previous Rank | Shift | World Champion | Previous ACPL | Corrected ACPL | Qual. Games | Analyzed Moves |
|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | 1 | `0` | **Magnus Carlsen** | `7.88` | `6.85` | 56 | 1,975 |
| 2 | 2 | `0` | **Javokhir Sindarov** | `10.04` | `8.41` | 13 | 382 |
| 3 | 3 | `0` | **Viswanathan Anand** | `12.54` | `10.85` | 87 | 2,150 |
| 4 | 4 | `0` | **Gukesh Dommaraju** | `12.59` | `11.21` | 27 | 822 |
| 5 | 9 | `+4` | **Bobby Fischer** | `14.42` | `11.46` | 20 | 626 |
| 6 | 8 | `+2` | **Vladimir Kramnik** | `13.95` | `11.82` | 62 | 1,599 |
| 7 | 6 | `-1` | **Garry Kasparov** | `13.68` | `12.28` | 193 | 4,643 |
| 8 | 7 | `-1` | **Anatoly Karpov** | `13.87` | `12.29` | 191 | 5,080 |
| 9 | 5 | `-4` | **Ding Liren** | `13.57` | `13.06` | 28 | 900 |
| 10 | 11 | `+1` | **José Raúl Capablanca** | `15.42` | `13.61` | 48 | 1,285 |
| 11 | 12 | `+1` | **Boris Spassky** | `16.19` | `13.96` | 67 | 2,019 |
| 12 | 10 | `-2` | **Tigran Petrosian** | `15.10` | `14.28` | 67 | 2,079 |
| 13 | 13 | `0` | **Vasily Smyslov** | `17.99` | `16.53` | 87 | 2,614 |
| 14 | 14 | `0` | **Mikhail Botvinnik** | `18.74` | `17.10` | 172 | 5,468 |
| 15 | 15 | `0` | **Mikhail Tal** | `20.04` | `17.12` | 42 | 1,429 |
| 16 | 16 | `0` | **Alexander Alekhine** | `20.12` | `17.85` | 140 | 4,371 |
| 17 | 17 | `0` | **Emanuel Lasker** | `20.48` | `18.60` | 102 | 3,533 |
| 18 | 18 | `0` | **Max Euwe** | `27.67` | `25.09` | 74 | 2,095 |
| 19 | 19 | `0` | **Wilhelm Steinitz** | `32.78` | `30.52` | 115 | 3,379 |

---

## 3. Combined 42-Player Top Ten (19 Champions + 23 Contenders)

Full 42-player table: [`untruncated_combined_42_rankings.csv`](untruncated_combined_42_rankings.csv)

| Combined Rank | Player | Classification | Move ACPL | Qual. Games | Analyzed Moves |
|---:|---|---|---:|---:|---:|
| 1 | **Magnus Carlsen** | Classical World Champion | `6.85` | 56 | 1,975 |
| 2 | **Sergey Karjakin** | Contender (`#1` Challenger) | `7.53` | 12 | 459 |
| 3 | **Fabiano Caruana** | Contender (`#2` Challenger) | `7.66` | 12 | 464 |
| 4 | **Javokhir Sindarov** | Classical World Champion | `8.41` | 13 | 382 |
| 5 | **Peter Leko** | Contender (`#3` Challenger) | `10.39` | 28 | 680 |
| 6 | **Viswanathan Anand** | Classical World Champion | `10.85` | 87 | 2,150 |
| 7 | **Boris Gelfand** | Contender (`#4` Challenger) | `11.13` | 26 | 527 |
| 8 | **Gukesh Dommaraju** | Classical World Champion | `11.21` | 27 | 822 |
| 9 | **Bobby Fischer** | Classical World Champion | `11.46` | 20 | 626 |
| 10 | **Veselin Topalov*** | Contender (`#5` Challenger) | `11.51` | 23 | 871 |

*Five of the ten most accurate players in the combined 42-player dataset never captured the classical or unified crown (`*Topalov` won the 2005 FIDE World Championship during the split era).*

---

## 4. Documentary Production (`13m 42s`, 7 Chapters)

The complete 7-chapter documentary (`1920×1080`, `30 fps`, `BT.709`, `-16.00 LUFS`, `0.0 ms` per-chapter FFT sync lag, selectable English `mov_text` subtitles + embedded MP4 chapters) is assembled in `final/`:

- `00:00` — **Chapter 1:** The Kings Who Never Wore the Crown
- `00:53` — **Chapter 2:** How Stockfish Ranked the Contenders
- `02:52` — **Chapter 3:** The Pioneers of Championship Chess (`#23–#16`)
- `04:48` — **Chapter 4:** The Rise of the Modern Contenders (`#15–#8`)
- `06:55` — **Chapter 5:** The Elite Contenders (`#7–#3`)
- `08:56` — **Chapter 6:** Caruana vs. Karjakin: The Final Showdown (`#2 & #1`)
- `11:05` — **Chapter 7:** Beyond the Crown: What the Rankings Reveal

Consolidated image licensing and attribution for all 7 chapters: [`MASTER_ASSET_CREDITS.md`](MASTER_ASSET_CREDITS.md) and [`YOUTUBE_FULL_CREDITS.txt`](YOUTUBE_FULL_CREDITS.txt).

---

## 5. Key Research & Audit Files

| File | Description |
|---|---|
| [`untruncated_challenger_rankings.csv`](untruncated_challenger_rankings.csv) | Primary untruncated 23-contender leaderboard (`ply >= 29`, full games) |
| [`untruncated_h2h_rankings.csv`](untruncated_h2h_rankings.csv) | Untruncated 17 head-to-head match-only challengers |
| [`untruncated_champion_rankings.csv`](untruncated_champion_rankings.csv) | Corrected untruncated 19 classical World Champions |
| [`untruncated_combined_42_rankings.csv`](untruncated_combined_42_rankings.csv) | Corrected untruncated combined 42-player leaderboard |
| [`move_evaluations.csv`](move_evaluations.csv) | All `88,933` evaluated moves with exact unbounded & legacy scores |
| [`sensitivity_analysis.csv`](sensitivity_analysis.csv) | 16-scenario robustness matrix (`ply 3/21/29`, caps, H2H, color splits) |
| [`evaluation_corrections.csv`](evaluation_corrections.csv) | 2×2 decomposition of UCI bound filtering and best-move zero-loss rule |
| [`FINAL_AUDIT_REPORT.md`](FINAL_AUDIT_REPORT.md) | Standalone zero-shared-import audit (`PASS WITH LIMITATIONS`, `60/60` live SF19 replays) |
| [`METHODOLOGY.md`](METHODOLOGY.md) | Mathematical formulas, Stockfish 19 UCI config, and bootstrap resampling |
| [`LIMITATIONS.md`](LIMITATIONS.md) | Sample-size, era, opponent, and fixed-threshold disclosures |
| [`DATA_SOURCES.md`](DATA_SOURCES.md) | Source PGN archive, Stockfish 19 release, and historical provenance |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | Cryptographic checksums for reproducibility |

---

## 6. Reproducing the Experiment

Requires Python `3.13` (`pip install -r requirements.txt`: `numpy==2.4.6`, `chess==1.11.2`) and official **Stockfish 19** (`sf_19`):

```powershell
python prepare_dataset.py
python test_pipeline.py
python run_engine.py --workers 5
python export_and_metrics.py
python independent_validate.py
python final_audit.py
```
