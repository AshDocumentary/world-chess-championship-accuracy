# Final integrity and reproducibility audit

**Pass for data integrity and statistical reproduction.** No missing, duplicated or inconsistent required evaluation was found. The published order, ACPL and intervals need no corrections. This is an independent implementation on the supplied archive, carried out on 13 December 2026. The calculations do not import the analysis pipeline.

## Power interruption and coverage

The Stockfish 19 log has a gap from 10:11:55 to 10:19:05. The completed count rises from 12,301 to 13,328. Progress logging alone cannot establish a shutdown, its cause or whether an in-flight attempt was discarded. The audit therefore constructed the expected set of histories from the PGNs and compared it to persisted results. Both databases passed SQLite integrity and foreign-key checks. Neither had a pending write-ahead log. All 37 entries in the prior checksum manifest matched both the working files and the old archive.

All 1,055 retained games had unique complete move sequences. Players, colors, results, rounds, legal moves, game lengths and the 24 exclusions matched the archive. The 88,656 observations each have exactly one matching game and ply. Every observation was compared with its original SF14 row and cached scores, both before and after, plus the SF19 cache. Raw cp or signed mate, clipped scores, search metadata, loss, move legality, flags and matches were checked. Repeated prefixes in different games are valid repeated observations. Each unique history has just one stored result per required engine and budget in its cache.

| Data source | Required nonterminal searches | Found | Below node target | Maximum nodes |
| --- | ---: | ---: | ---: | ---: |
| Original SF14 scores | 79,142 | 79,142 | 34 | 100,626 |
| SF14 first-choice recovery | 59,261 | 59,261 | 10 | 100,449 |
| SF19 scores | 79,142 | 79,142 | 40 | 100,244 |

The additional history, game 2007-10 at ply 130, is stalemate with zero score. It requires no search. Original SF14 first choices were absent. Recovery repeated only the necessary champion pre-move positions. All 59,261 recovered results matched the original raw scores, mate fields, clipped scores, depths and node counts. The ten below-target recoveries are a subset of the original 34. Blank SF14 first choices outside the champion set are intentional. No champion decision lacks a match flag.

The pilot contributed 615 SF19 histories including the stalemate and 465 SF14 recoveries. Completion records add 78,528 and 58,796 respectively. These reconcile exactly with the databases. Every required final response is accounted for. It is impossible to prove that no failed or repeated attempt occurred before a successful commit.

## Engine evidence

Checked executable SHA-256 values, SF19 archive digest and embedded executable, saved release metadata, engine identity, NNUE names and the UCI configuration against the implementation. The SHA-256 values and compiler and network details are in [engine_configuration.json](../../config/engine.json). The original SF14 database also keys its rows by executable digest, target and move history. Its 200k and 350k sensitivity results do not enter A–F.

The two engines used one thread, 8 MiB hash, fresh game state for each complete history, MultiPV 1 and a 100,000-node target. No configuration drift was detected. The follow-up database keys by engine version and history ID. It does not record a hash of the settings or a full UCI transcript for every invocation. Configurations are supported by the recorded settings, code, actual binaries, node distributions and replay checks. A historical per-process guarantee is unavailable.

The node setting is a search target. All 74 distinct nonterminal searches below target finished at depth 245. Independently replayed these and 64 additional positions per version sampled across the ordered history IDs, using python-chess in fresh games. All 202 reproduced raw scores or mate distances, depths and exact node counts. All 165 available first choices matched. No change to the node limit was required. No blanket rerun of all engine searches was made. See [replay evidence](uci_replay.csv). The original live ETA unit label was corrected during the previous publication. This affected timing display only.

## Reproduction of the results

The audit replayed source PGNs and rebuilt decision rows from the raw caches. It used the board's full-move counter to select moves 2, 11 and 15. Every first F observation was White's move 15. The endpoint remained the original mask with the 200-ply cap and three final-ply omissions. F retains 1,045 games with any eligible decision, 61,270 moves of both sides and 46,265 champion moves. Ten games end before eligibility.

The second implementation calculated means, medians, population deviations, loss rates, exact matches, game-weighted results and ranks from the reconstructed data. For 10,000 game-level draws using seed 190026, it selected whole games directly and summed the selected observations. The production code instead multiplies by game frequency weights. Both use empirical order statistics 250 and 9,750, counting from one. Bootstrap rank is one plus the number of strictly lower scores. This preserves paired comparisons and handles ties.

- All 114 summaries and 228 ACPL and rank intervals agree at published precision.
- All 19 A ranks, game and move counts, loss sums, ACPLs and bootstrap endpoints agree with the original unified SF14 release.
- All 1,026 paired score intervals, 285 rank-change intervals, 114 within-engine change intervals, 15 rank correlations and overlap lists agree. The CSV and JSON comparisons and the primary documentary figures agree.
- The primary result is Carlsen at 7.884393 followed by Sindarov at 10.039267. The paired 95% gap interval spans −2.427746 to 7.164982 cp. Seventeen of 18 neighboring intervals include zero. Lasker versus Euwe is the exception.

## Limits and interpretation

These tests establish completeness relative to the supplied archive. Shared upstream attribution errors or absent games outside that archive would require external source work. The six comparisons use different evaluation scales, so compare order across versions. The changes in effects.csv use differences of the published six-decimal means and rates. Rounding can affect the last decimal of a difference. Rankings use unrounded means.

The bootstrap describes game-selection variability with fixed engine outputs. It does not capture event-level dependence, evaluator bias or the uncertainty of trying many pairs. Time controls, opponent strength, position difficulty, training and opening knowledge differ. Removing 14 moves cannot eliminate preparation. The 13-game Sindarov sample is especially sensitive. Precision of moves in this sample cannot establish historical greatness. See [research limitations](../research_limitations.md).


## Repeating the statistical checks

See the [repository instructions](../../../README.md). This archived report describes the original private working directory. Its engine databases and annotated source archive are excluded from this edition.
