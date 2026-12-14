# Archive and output checks

## Coverage

The [archived PGNs](https://github.com/michael1241/wcc_analysis/tree/f7532b3a0a6370fc4451a089e32b686a3b96238a/analysed_pgns) provide 1,079 records. The original scope excludes the ten disputed 1909 games, two unplayed forfeits (1972 game 2 and 2006 game 5) and 12 rapid games (four each in 2006, 2012 and 2023). The 1,055 remaining games cover 1886 through 2026. This follows the classical succession through the title split. Both the 1948 and 2007 title tournaments and the played games of the unfinished 1984 match count. The ledger uses event start year and one-based PGN sequence, which may differ from round number.

Every retained PGN main line was legally replayed. After normalizing player names, both colors, the result, round, year, complete move sequence and ply count matched the supplied ledger. All retained IDs matched. No two games shared an identical full UCI sequence. Each scored row matched its side to move, SAN, game, ply, baseline, clipped score and loss. This verifies consistency with the pinned archive and prior selection rules. It cannot rule out errors shared with the source or missing games outside it.

## Eligibility

| Test | Engine | Start ply | Games with moves | All decisions | Champion decisions |
| --- | --- | --- | --- | --- | --- |
| A | SF14 | 3 | 1055 | 88656 | 67178 |
| B | SF14 | 21 | 1053 | 69667 | 52671 |
| C | SF14 | 29 | 1045 | 61270 | 46265 |
| D | SF19 | 3 | 1055 | 88656 | 67178 |
| E | SF19 | 21 | 1053 | 69667 | 52671 |
| F | SF19 | 29 | 1045 | 61270 | 46265 |

Eight games run past ply 200. The last unsourced plies of 1929-08, 2024-07 and 2024-09 remain outside the original mask. A and D include 329 forced decisions across both colors. The one retained terminal position, stalemate at 2007-10 ply 130, is zero. A game can contribute for just one side. All-move counts include unranked opponents. Champion counts are the actual denominators pooled over individual player tables.

- No moves after Black's tenth move in 1963-21, 1963-22.
- No moves after Black's fourteenth move in 1948-44, 1957-21, 1957-22, 1963-21, 1963-22, 1984-29, 1995-18, 2000-07, 2000-13, 2007-41.

## Engine checks

The [official announcement](https://stockfishchess.org/blog/2026/stockfish-19/) and [release record](https://github.com/official-stockfish/Stockfish/releases/tag/sf_19) identify stable SF19. The universal Windows download passed its SHA-256 check. Both engines passed UCI identity and readiness checks. The new executable reported AVX512ICL with VNNI and nn-1a298aa575a0.nnue. SF14 reported AVX2 and nn-3475407dc199.nnue. See engine_configuration.json for executable hashes and UCI details.

The pilot included 1886-01, 1957-21, 1972-06, 2007-10, 2021-06, 2026-05. It measured 9.02 SF19 and 16.92 SF14 positions per second with 6 workers. Its forecast for the remaining work was 202.9 minutes. Pilot results were retained.

There are 79,143 unique SF19 histories including the stalemate. The 59,261 distinct SF14 histories needed for champion first-choice matching reproduced the stored clipped scores. Original scores remain the sole source of A–C losses. The export checked legality of all pre-move best choices and exact matching on forced replies where searched.

## Statistical checks

A reproduced each champion's original games, moves, loss sum, rank, ACPL and both bootstrap endpoints at published precision. A separate pass recomputed every player count, mean, median, population standard deviation, threshold percentage, match rate and game-weighted mean from the move export. All 114 summaries matched. Pearson correlations of the rank vectors reproduced all 15 Spearman results. Source hashes follow.

| File | SHA-256 |
| --- | --- |
| historical.zip | 415af319541549f8c67cc7c148487f2e7249b4e95a14ae7578af9fe84b366fe0 |
| games.csv | e809cf885d59f66923d0fbee30583ff2cbf18274dc403012ac6518e0833c0c8d |
| unified_stockfish_analysis.csv | fb8ae5d05b243ae4c8a40ba66fe1e42f1b46624a6377824fbbf5d97fd0d099f7 |
| champion_rankings_unified.csv | f949beb88ac07ab521343a1c257ba4357522cc31ec8794dc9295627634a94614 |
