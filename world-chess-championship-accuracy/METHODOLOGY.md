# Championship accuracy after the opening

This independent study uses the same game ledger and move eligibility as the original unified analysis. F was fixed before the pilot. The choices of engine and cutoff do not depend on who wins.

| Engine | White move 2 | White move 11 | White move 15 |
| --- | --- | --- | --- |
| Stockfish 14 | A, ply 3 | B, ply 21 | C, ply 29 |
| Stockfish 19 | D, ply 3 | E, ply 21 | **F, ply 29** |

## The observation

A ply is one player's move. The first two plies supply the starting position for A and D. For E and B use the position after Black's tenth move. For F and C use the position after Black's fourteenth move. Each loss compares adjacent positions, even on the first counted move. Excluding 28 plies never charges a player for the evaluation change across the opening. Keep both colors, wins, draws, losses and forced replies. A forced reply has exactly one legal move and counts as a match. As in the original, separate finite searches can still assign a forced or engine-matching move some loss.

Stop at the earlier of ply 200 and the ledger endpoint. Keep the original three terminal-ply omissions described in dataset_validation.md. There is no interpolation. A player contributes a game only with at least one eligible decision. Opponents are retained for position continuity, but only moves by the 19 listed champions enter their respective rankings. The CSV includes both sides from ply 3. To rescore, filter on champion = 1 and ply at least the desired threshold, then group the appropriate loss column by mover. The first two plies cannot be restored by this filter.

## Search and scoring

All searches target 100,000 nodes, one thread per engine, 8 MiB hash, default strength, MultiPV 1, no pondering or external tablebases. Each distinct full sequence of moves from the initial position receives a fresh ucinewgame and isready handshake. Keeping the history preserves repetition context. Prefixes shared by different games are searched once per engine and reused across thresholds. Each occurrence still counts. Depth and actual node counts can vary at the stopping boundary. The SQLite cache commits completed searches individually. Six below-normal priority workers were allowed on the eight logical processors, subject to a memory guard on start.

A–C use the original saved scores. The original export lacks best moves. For this extra metric only, replay unique pre-move prefixes for champion decisions with the original SF14 binary and compare clipped evaluations to the archive. D–F use one new SF19 pass. Save the final scored principal variation's evaluation and verify its first move matches UCI bestmove. A match requires the exact UCI move including promotion. Equal alternatives receive no credit. The SF14 best-move field can be blank for unranked opponents. Missing matches never count as misses for champions.

Orient scores to White by negating side-to-move scores when Black is on move. A signed mate for White is +1,000 cp, one for Black is −1,000 cp. Cap other scores at the same bounds. The retained terminal position is a stalemate scored zero with no search. No checkmate needs a numeric mate-zero convention in this sample. If B and A are the clipped scores before and after a move, White loses max(0, B − A) and Black loses max(0, A − B). Improvements earn zero loss. This adjacent-position estimate uses separate searches. It can differ from comparing two candidate moves at a common root.

## Aggregation

Divide total loss by eligible moves. Rank ascending on the unrounded ratio. The alternate game-weighted result averages each player's within-game means with one vote per contributing game. The difference column is game minus move. Median and population standard deviation describe individual losses. Threshold rates count losses at or above 50, 100 and 200 cp, including equality. Rates and bootstrap frequencies are percentages from 0 to 100. Files report up to six decimal places to preserve close comparisons. This precision is for replication.

Resample 1,055 game IDs with replacement 10,000 times using Python random.Random(190026).choices in original ledger order. Use each draw for all players, both colors, all thresholds and both engines. A game with no eligible moves has zero weight in the corresponding ratio. Recompute total loss divided by total moves, ranking, within-engine ACPL changes and paired gaps in each draw. Tied bootstrap scores share the better rank. Use the observed values at zero-based floor((10000 − 1) × q) for q = .025 and .975. All denominators must be positive. Bootstrap first, top-three and same-rank rates describe repeatability under this resampling model.

In paired_gaps.csv the gap is the second listed player's loss minus the first's. Positive favors the first. In effects.csv positive rank gain means moving up, computed as earlier rank minus later rank. Other changes run later minus earlier. Compare the intervals of paired differences directly. Overlap of individual intervals is a separate descriptive flag. All intervals are pointwise, without correction for the many pairs. See research_limitations.md.

## Comparing versions

The [official evaluation guide](https://github.com/official-stockfish/Stockfish/wiki/Stockfish-FAQ#interpretation-of-the-stockfish-evaluation) explains modern normalized scores in relation to engine win probabilities. SF14 and SF19 differ in calibration, network and search. There is no justified universal conversion of these losses. Compare ranks, normalized rank points (100 × (19 − rank) / 18), Spearman correlation and exact first-choice agreement rates across versions. Rank points are ordinal and specific to this field. No cross-engine ACPL subtraction is reported. Within an engine, compare ACPL directly across cutoffs while accounting for changing move sets. A→D, B→E and C→F hold moves fixed. A→C and D→F isolate the cutoff policy. A→F combines both.


See the [repository instructions](README.md) for reproduction.

The [original Stockfish 14 pilot](stockfish14/results/methodology.md) describes how the primary search budget was chosen. [Eligibility and exclusions](stockfish19/results/dataset_validation.md) document the 24 omitted records.
