# Stockfish 14 NNUE
Windows AVX2 build from sf_14 with embedded nn-3475407dc199.nnue. SHA-256 of executable de7a4940482f655b18e038297304df585122a21032698ef458390039dc47268f. Python 3.13 and chess 1.11.2. Six concurrent UCI processes, one thread and 8 MiB hash each, no external tablebases. Every uncached search uses a fresh game token to issue ucinewgame and reset search state. Standard start plus actual UCI sequence preserves repetition history. Cache key includes binary hash, node target and the entire prefix. SQLite commits after each completed response. Use this database only with this configuration.

Primary limit 100,000 nodes per position. Actual counts can vary with engine stopping behavior. Higher check 350,000 nodes. All pilot-only evaluations are separate. The retained pilot at the primary limit is reused. Matching 350k searches from the previous installation are reused only at 350k.


See the [repository instructions](../../README.md) for reproduction.
