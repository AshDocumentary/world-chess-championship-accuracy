# Data Sources & Provenance

## 1. Classical World Chess Championship PGN Archive (1886–2026)

- **Primary PGN Snapshot:** [`historical.zip`](../stockfish-champions/research/evidence/historical.zip) (read-only access, zero modifications).
  - **SHA-256:** `415af319541549f8c67cc7c148487f2e7249b4e95a14ae7578af9fe84b366fe0`
  - **Pinned Upstream Commit:** `f7532b3a0a6370fc4451a089e32b686a3b96238a` (`michael1241/wcc_analysis`, curated from Lichess World Championship Broadcasts & Historical Studies).
  - **Coverage:** 51 PGN study files spanning 50 start years (`1886` through `2026`), containing `1,079` PGN game chapters:
    - **`1,055` Retained Classical World Championship Games** across **51 Classical WCC Events** (`49` head-to-head title matches + `2` multi-player title tournaments in `1948` and `2007`; note that the `1910` file stores two separate title matches: Jan–Feb `1910a` Lasker–Schlechter [`1910-01..10`] and Nov–Dec `1910b` Lasker–Janowski [`1910-11..21`]).
    - **`463` Challenger Classical Games** involving at least one of the 23 eligible non-champion contenders (`462` qualifying games reaching `ply >= 29`; `2007-41` Grischuk–Kramnik ended at ply 25).
    - **`24` Excluded Non-Classical / Disputed / Unplayed Records** verified against [`excluded.csv`](../stockfish-champions/research/evidence/excluded.csv):
      - `1909-01..10` (`10` games): Disputed 1909 Paris Lasker–Janowski exhibition match sponsored by Leo Nardus while Carl Schlechter's official World Championship challenge was already contracted.
      - `1972-02` and `2006-05` (`2` games): Unplayed forfeits (Fischer Game 2 forfeit in Reykjavík; Kramnik Game 5 forfeit in Elista) supplying zero move-quality observations.
      - `2006-13..16`, `2012-13..16`, `2023-15..18` (`12` games): Rapid tiebreak playoff games (rapid playoffs in `2016` and `2018` were already omitted from the classical PGN files).

- **Verified Move Ledger:** [`games.csv`](../stockfish-champions/research/evidence/games.csv)
  - **SHA-256:** `e809cf885d59f66923d0fbee30583ff2cbf18274dc403012ac6518e0833c0c8d`
  - **Cross-Verification:** Every game ID, player header, color assignment, round string, result, full mainline SAN move sequence, and legal move transition was independently replayed and verified via `python-chess 1.11.2`.

- **Prior 19-Champion Baseline Files (Read-Only Comparator):**
  - [`champion_rankings_unified.csv`](../stockfish-champions/unified/champion_rankings_unified.csv) (`SHA-256: f949beb88ac07ab521343a1c257ba4357522cc31ec8794dc9295627634a94614`)
  - [`state.db`](../stockfish-champions/improved/state.db) and [`move_evaluations.csv`](../stockfish-champions/improved/move_evaluations.csv) — queried strictly in SQLite `?mode=ro` read-only mode solely to cross-check 100% bit-exact reproduction of Stockfish 19's final `100,000`-node termination output and quantify the empirical impact of resolving UCI aspiration-window bounds (`lowerbound`/`upperbound`) and verified engine-best-move artificial loss.

---

## 2. Chess Engine & Neural Network Provenance

- **Engine:** Official Stockfish 19 (`sf_19`, released `2026-09-05T08:33:17Z`, https://github.com/official-stockfish/Stockfish/releases/tag/sf_19)
- **Official Release Archive (`sf19.zip`):**
  - **Path:** [`sf19.zip`](../stockfish-champions/improved/sf19.zip)
  - **SHA-256:** `3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7`
- **Executable Binary:**
  - **Path:** [`stockfish-windows-x86-64-universal.exe`](../stockfish-champions/improved/sf19/stockfish/stockfish-windows-x86-64-universal.exe)
  - **SHA-256:** `45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0`
  - **Compiler & Architecture Dispatch:** `g++ (GNUC) 15.2.0 on MinGW64`, `x86-64-avx512icl` (`64bit AVX512ICL VNNI AVX512 BMI2 AVX2 SSE41 SSSE3 SSE2 POPCNT`)
- **Embedded NNUE Network:** `nn-1a298aa575a0.nnue` (`109 MiB`, architecture `(86896, 1024, 32, 32, 1)`)

---

## 3. Historical Lineage & Eligibility References

1. **Classical World Championship Lineage (1886–2026):**
   - FIDE historical championship records & modern match bulletins (`2006`–`2026`, including 2023 Astana, 2024 Singapore, and 2026 Geneva title matches).
   - Lichess World Chess Championships historical index (`https://lichess.org/page/world-championships`), establishing the classical succession across the 1993–2006 split (`1993 Kasparov–Short`, `1995 Kasparov–Anand`, `2000 Kasparov–Kramnik`, `2004 Kramnik–Leko`, `2006 Kramnik–Topalov` reunification) and both official multi-player World Championship Title Tournaments (`1948 The Hague/Moscow` and `2007 Mexico City`).
   - Chess.com historical register (*All the World Chess Champions*, updated Dec 2026), confirming all 19 recognized classical/unified champions and distinguishing classical/unified events from 1993–2005 FIDE split-era events and Candidates qualifiers.

---

## 4. Software Environment

- **Python:** `3.13.0` (`MSC v.1941 64 bit (AMD64)` on Windows)
- **Libraries:** `numpy==2.4.6`, `chess==1.11.2` (`python-chess`), Python standard library (`sqlite3`, `csv`, `json`, `statistics`, `hashlib`, `unittest`).
