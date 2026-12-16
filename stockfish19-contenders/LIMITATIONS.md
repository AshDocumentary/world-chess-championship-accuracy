# Methodological & Statistical Limitations

1. **Move Accuracy Is Not Playing Strength or Historical Greatness:**
   Lower ACPL measures closer move-by-move agreement with Stockfish 19 (`100,000` nodes) on the specific positions that arose in a player's championship games. It does **not** establish higher absolute playing strength, deeper calculation talent, or greater historical stature across eras.
2. **Accumulated Theory & Engine-Assisted Preparation Past Move 14:**
   Excluding the first 14 full moves (`plies 1–28`) removes standard early opening book play, but modern World Championship preparation (e.g., 2004–2023 matches) routinely extends past move 20–25 and shapes downstream middlegame and endgame structures. No fixed move cutoff can equalize 140 years of accumulated chess theory and computer training.
3. **Position Complexity, Defensive Burden & Opponent Asymmetry:**
   Challengers faced vastly different incumbents and match dynamics. Steering into simplified, symmetric Berlin or Petroff endgames naturally produces lower centipawn variance than sharp double-edged tactical battles (such as Chigorin–Steinitz, Alekhine–Bogoljubow, or Botvinnik–Bronstein). Equal-move ACPL applies no complexity difficulty multiplier.
4. **Unequal Sample Sizes & Color-Share Variations:**
   Eligible samples span an almost `7x` range in move count — from `258` moves across `14` tournament games (`Peter Svidler`, 2007) and `382` moves across `10` match games (`Carl Schlechter`, 1910a) up to `1,575` moves (`Viktor Korchnoi`, 50 games) and `1,827` moves (`Efim Bogoljubow`, 51 games). Nine contenders with `< 15` qualifying games or `< 400` analyzed moves are explicitly flagged (`small_sample_flag = 1`), and their wide 95% bootstrap intervals overlap neighboring ranks substantially.
5. **Fixed Centipawn Thresholds & `±1000 cp` Censoring in Decided Positions:**
   In positions already beyond `+500 cp` or `-500 cp`, large centipawn swings often have negligible impact on expected match points, whereas `±1000 cp` clipping compresses errors once a position crosses `±10.00` pawns or forced mate. Both effects are explicitly tested in [`sensitivity_analysis.csv`](sensitivity_analysis.csv) via `±500 / ±1500 / ±2000 cp` clipping variants and the `|before_raw_cp| <= 300 cp` competitive-position filter.
6. **Finite Search Budget (`100,000` Nodes, Single Thread, No Tablebases):**
   `100,000` nodes averages depth `15–16` in Stockfish 19 — sufficient for consistent cross-archive evaluation, but shallower than multi-million-node correspondence analysis or 7-piece Syzygy tablebases in subtle late endgames. Furthermore, matching `exact_best_uci` credits only Stockfish's primary PV choice and does not grant partial match credit to tied 0-cp alternative moves unless their evaluated delta also yields `0 cp`.
7. **Match Format & Incentive Differences:**
   Draw odds (1910a, 1951, 2004), unlimited-game first-to-N-wins formats (1886, 1890, 1907, 1908, 1910b, 1978, 1981), fixed-length matches with rapid tiebreaks (2006–2023), and multi-player championship round-robins (1948, 2007) created very different practical risk incentives when trailing on the scoreboard.
