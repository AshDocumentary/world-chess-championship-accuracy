# Sources and reuse

## Game records

The research used the [wcc_analysis archive by michael1241 and contributors](https://github.com/michael1241/wcc_analysis/tree/f7532b3a0a6370fc4451a089e32b686a3b96238a), based on [Lichess World Championship studies](https://lichess.org/page/world-championships). The [pinned PGN directory](https://github.com/michael1241/wcc_analysis/tree/f7532b3a0a6370fc4451a089e32b686a3b96238a/analysed_pgns) holds the historical inputs. The project recorded the source on 12 December 2026. The ledger includes additional broadcast links where available.

The original ZIP had SHA-256 415af319541549f8c67cc7c148487f2e7249b4e95a14ae7578af9fe84b366fe0. The original archive name and byte hash may differ from a newly downloaded copy. The input check expects the pinned commit in the ZIP comment.

The two PGNs were written from the project's move ledger. They contain game facts and main lines only. The original annotated files, upstream evaluation tags, variations, promotional text, artwork and upstream code are excluded. No explicit redistribution license was located in the pinned snapshot. This package does not claim blanket permission for the source collection. Review [Lichess terms](https://lichess.org/terms-of-service) and the source holder's terms before public redistribution. The separate [Lichess database exports](https://database.lichess.org/) have their own terms.

## Engine provenance

- [Stockfish 14 release](https://github.com/official-stockfish/Stockfish/releases/tag/sf_14), [NNUE network](https://github.com/official-stockfish/networks/blob/master/nn-3475407dc199.nnue) and [local run settings](stockfish14/config/engine.json).
- [Stockfish 19 release](https://github.com/official-stockfish/Stockfish/releases/tag/sf_19), [release metadata](stockfish19/config/latest.json) and [local run settings](stockfish19/config/engine.json).
- [Stockfish score interpretation](https://github.com/official-stockfish/Stockfish/wiki/Stockfish-FAQ#interpretation-of-the-stockfish-evaluation), [python-chess](https://github.com/niklasf/python-chess) and [NumPy](https://numpy.org/).

The research project's own searches produced the reported evaluations. Paths to local executables were omitted. No new license is assigned to third-party materials or the author's research by this packaging step.
