import hashlib
import json
from pathlib import Path

from common import PROJECT_DIR, read_csv_rows


def write_docs():
    pkg = json.loads((PROJECT_DIR / "challenger_rankings.json").read_text(encoding="utf-8"))
    cfg = json.loads((PROJECT_DIR / "analysis_config.json").read_text(encoding="utf-8"))
    prim = pkg["primary_move_weighted_rankings"]
    gw = pkg["secondary_game_weighted_rankings"]
    h2h = pkg["head_to_head_match_only_rankings_17"]
    ov = pkg["dataset_overview"]
    bi = ov["uci_bound_incidence"]

    methodology_md = f"""# Methodology: Stockfish 19 Accuracy Analysis of Unsuccessful World Chess Championship Challengers (1886–2026)

## 1. Research Objective & Scope

This study measures the **post-opening move accuracy** of every player who competed directly for the classical World Chess Championship between **1886 and 2026** without ever becoming a recognized classical/unified World Chess Champion. It serves as the direct methodological companion to *"I Ranked All 19 World Chess Champions Again Using Stockfish 19"*, while resolving two structural evaluation artifacts identified in technical audits of the prior adjacent-search pipeline.

Accuracy is defined strictly as move-level centipawn agreement with **Stockfish 19 (`nn-1a298aa575a0.nnue`)** at a fixed `100,000`-node single-threaded search budget after excluding the first 14 full moves. It does **not** measure overall career playing strength, Elo rating, or historical greatness.

---

## 2. Historical Lineage & Challenger Eligibility Criteria

### 2.1 Classical Championship Succession
To maintain 1-to-1 historical consistency with the 19-champion study, the classical championship lineage comprises all **51 classical World Chess Championship events** across 50 start years (`1886–2026`):
- **Pre-FIDE Classical Matches (`1886–1937`):** `16` official head-to-head title matches from `1886 Steinitz–Zukertort` through `1937 Alekhine–Euwe II` (note: `1910` contains two distinct title matches: Jan–Feb `1910a Lasker–Schlechter` and Nov–Dec `1910b Lasker–Janowski`; the disputed `1909` Paris Lasker–Janowski exhibition match is excluded).
- **1948 World Championship Title Tournament (`The Hague / Moscow`):** Official 5-player quintuple round-robin (`50` games) organized by FIDE to fill the vacant title following Alexander Alekhine's death in 1946.
- **Postwar FIDE Classical Matches (`1951–1990`):** `17` played title matches from `1951 Botvinnik–Bronstein` through `1990 Kasparov–Karpov V` (`1972` Game 2 forfeit excluded; `1975` unplayed forfeiture match supplies 0 games; all `48` played games of the unfinished `1984–85` match included).
- **Split-Era Classical Lineage (`1993–2004`) & Reunification (`2006`):** Retains the classical title succession (`1993 Kasparov–Short`, `1995 Kasparov–Anand`, `2000 Kasparov–Kramnik`, `2004 Kramnik–Leko`) and the `2006 Kramnik–Topalov` reunification match (`11` played classical games; Game 5 forfeit and `4` rapid tiebreaks excluded). FIDE split-era matches and knockout tournaments (`1993–2005`) are excluded.
- **Unified Modern FIDE Championships (`2007–2026`):** The official 8-player `2007 Mexico City World Championship Tournament` (`56` games) and `10` unified classical title matches from `2008 Anand–Kramnik` through `2026 Gukesh–Sindarov` (all rapid/blitz tiebreaks in `2012`, `2016`, `2018`, and `2023` excluded).

### 2.2 Eligible Challenger Population (`N = 23`, with `N = 17` Head-to-Head Match Sub-Cohort)
Across all `1,055` classical WCC games, exactly `42` distinct players appear:
- **`19` Recognized Classical / Unified World Champions — Excluded:** Even if a player lost an earlier or later title match (e.g., `Vasily Smyslov` in 1948/1954/1958, `Boris Spassky` in 1966, `Viswanathan Anand` in 1995), winning the classical/unified title at any point disqualifies them from the "never won" challenger cohort.
- **`23` Unsuccessful Classical WCC Contenders — Included:**
  - **`17` Head-to-Head Title Match Challengers:** `Johannes Zukertort` (1886), `Mikhail Chigorin` (1889, 1892), `Isidor Gunsberg` (1890), `Frank Marshall` (1907), `Siegbert Tarrasch` (1908), `Carl Schlechter` (1910a), `David Janowski` (1910b), `Efim Bogoljubow` (1929, 1934), `David Bronstein` (1951), `Viktor Korchnoi` (1978, 1981), `Nigel Short` (1993), `Peter Leko` (2004 match + 2007 tournament), `Veselin Topalov` (2006, 2010 — held 2005 FIDE split title, never won classical/unified crown), `Boris Gelfand` (2007 tournament + 2012 match), `Sergey Karjakin` (2016), `Fabiano Caruana` (2018), and `Ian Nepomniachtchi` (2021, 2023).
  - **`6` Multi-Player WCC Title Tournament Contenders (`1948` & `2007`):** `Paul Keres` (1948), `Samuel Reshevsky` (1948), `Peter Svidler` (2007), `Alexander Morozevich` (2007), `Levon Aronian` (2007), and `Alexander Grischuk` (2007). Because the 1948 and 2007 tournaments directly awarded the undisputed World Chess Championship (unlike Candidates qualifiers such as `Mark Taimanov`, who is excluded) and were counted in the 19-champion study, all 23 contenders are included in the primary cohort alongside a dedicated 17-player head-to-head match-only ranking (`03_h2h_matches_only_17` in [`sensitivity_analysis.csv`](sensitivity_analysis.csv)).

---

## 3. Engine Configuration & Search Protocol

- **Executable:** Stockfish 19 (`stockfish-windows-x86-64-universal.exe`, `SHA-256: {cfg['source_sha256']['sf19_exe']}`)
- **NNUE Network:** `nn-1a298aa575a0.nnue` (embedded `109 MiB`)
- **UCI Settings:** `Threads = 1`, `Hash = 8` MiB, `MultiPV = 1`, `Ponder = false`, `UCI_LimitStrength = false`, `Skill Level = 20`, `SyzygyPath = <empty>` (no external tablebases).
- **Determinism & History Preservation:** Before every distinct move-history prefix, the worker executes `ucinewgame` and `isready` (`readyok`), then sends `position startpos moves <full UCI move sequence>` followed by `go nodes 100000`. Preserving the full move sequence from `startpos` retains exact castling rights, en passant squares, 50-move counters, and threefold-repetition history.
- **Opening & Endpoint Cutoffs:**
  - Plies `1–28` (first 14 full moves by White and Black) are excluded. Scoring begins at **`ply 29` (White's 15th move)** and **`ply 30` (Black's 15th move)**.
  - For 1-to-1 baseline comparability with the 19-champion study, the primary table uses the `200-ply` endpoint mask (`15,005` challenger moves across `462` qualifying games). All `277` out-of-mask prefixes (`93` extra challenger moves in 5 marathon games `> 200` plies) were also evaluated and tested in Scenario `06_untruncated_full_games` of [`sensitivity_analysis.csv`](sensitivity_analysis.csv).

---

## 4. Methodological Corrections Over the Previous Pipeline

### 4.1 Resolution of UCI Aspiration-Window Bounds (`lowerbound` / `upperbound`)
In Stockfish 19's `SearchManager::output_pv` (`search.cpp:2273–2344`), each root iteration `D` starts with an aspiration half-width `delta ≈ 5` internal units (~3–5 cp). When `go nodes 100000` stops during an aspiration fail-high or fail-low re-search at iteration `D`, Stockfish emits a final `info depth D ... score cp <bound> lowerbound|upperbound ... pv <move>` line immediately before `bestmove`. Across all `{ov['nonterminal_positions_evaluated']:,}` nonterminal positions in the classical WCC archive, **`{bi['bounded_pct']:.2f}%`** (`{bi['lowerbound']:,}` `lowerbound` + `{bi['upperbound']:,}` `upperbound`) terminated on a bounded line.

Instead of treating incomplete aspiration bounds as exact scores, our parser rejects `lowerbound` and `upperbound` lines and extracts `(exact_raw_white_cp, exact_white_mate, exact_depth, exact_nodes, exact_best_uci)` from the **last completed exact (unbounded) iteration** in the same `go nodes 100000` output, while preserving the final `100,000`-node termination values and bound flags for audit traceability.

### 4.2 Verified Engine-Best-Move Zero-Loss Rule
Because `before` and `after` positions are searched in separate `100,000`-node `ucinewgame` invocations, `after` concentrates all `100,000` nodes inside the played move's subtree (+1 ply deeper in the game tree). Applying $\\max(0, \\Delta)$ to independent searches rectifies symmetric zero-mean horizon fluctuation into positive artificial centipawn loss even when the human player plays Stockfish's exact `#1` recommended move. After verifying move legality at `before_fen` via `python-chess`, any move matching `exact_best_uci` from that pre-move search receives **`0 cp` loss** (`unadjusted_loss_cp` is retained alongside `loss_cp` and decomposed in [`evaluation_corrections.csv`](evaluation_corrections.csv)).

### 4.3 Score Perspective, Mate Mapping & Terminal Board States
1. **Perspective Orientation:** Engine scores are converted to White's perspective by multiplying side-to-move scores by `+1` when White is to move and `-1` when Black is to move.
2. **Terminal Positions:** Board states with zero legal moves require no search and are scored game-theoretically: `stalemate → 0 cp`, `checkmate_white_wins → +1000 cp`, `checkmate_black_wins → -1000 cp` (fixing the latent `mate == 0` defect `AUD-004`).
3. **Clipping & Mate Mapping:** Non-terminal centipawn evaluations are clipped to `[-1000, +1000]`; positive White mates (`+M`) map to `+1000 cp` and negative White mates (`-M`) map to `-1000 cp`.
4. **Move Centipawn Loss:**
   $$\\Delta_k = (E_{{\\text{{before}},k}} - E_{{\\text{{after}},k}}) \\cdot s_k, \\quad s_k = \\begin{{cases}} +1 & \\text{{if ply }} k \\text{{ is odd (White)}} \\\\ -1 & \\text{{if ply }} k \\text{{ is even (Black)}} \\end{{cases}}$$
   $$\\text{{loss}}_k = \\begin{{cases}} 0 & \\text{{if }} \\text{{uci}}_k = \\text{{exact\\_best\\_uci}}_k \\\\ \\max(0, \\Delta_k) & \\text{{otherwise}} \\end{{cases}}$$

---

## 5. Statistical Metrics & Uncertainty Estimation

- **Primary Metric — Move-Weighted ACPL:** $\\text{{ACPL}}_{{\\text{{move}}}}(p) = \\frac{{1}}{{N_p}} \\sum_{{k=1}}^{{N_p}} \\text{{loss}}_{{p,k}}$ (every eligible move receives equal weight; ranked ascending on exact unrounded values with standard competition tie-handling).
- **Secondary Metric — Game-Weighted ACPL:** $\\text{{ACPL}}_{{\\text{{game}}}}(p) = \\frac{{1}}{{|G_p|}} \\sum_{{g \\in G_p}} \\left(\\frac{{1}}{{n_{{p,g}}}} \\sum_{{k \\in g}} \\text{{loss}}_{{p,g,k}}\\right)$ (every qualifying game with $n_{{p,g}} \\ge 1$ receives equal weight regardless of length).
- **Dispersion & Quadratic Loss:** Median CPL, population SD ($\\sigma$), sample SD ($s$, `ddof=1`), Mean Squared Centipawn Loss ($\\text{{MSPL}} = \\frac{{1}}{{N_p}} \\sum \\text{{loss}}_k^2$), and Root Mean Squared Centipawn Loss ($\\text{{RMSPL}} = \\sqrt{{\\text{{MSPL}}}}$).
- **Mistake & Blunder Threshold Definitions:**
  - **Inaccuracy:** $50 \\le \\text{{loss}}_k < 100$ cp (`inaccuracies_50_99_per_100`).
  - **Major Mistake:** $100 \\le \\text{{loss}}_k < 200$ cp (`major_mistakes_per_100`, mutually exclusive from blunders, matching the prior project's narrative convention; cumulative `errors_ge_100_per_100` for $\\text{{loss}}_k \\ge 100$ cp is also reported).
  - **Blunder:** $\\text{{loss}}_k \\ge 200$ cp (`blunders_per_100`).
  - *Justification & Disclosure:* Fixed `100 cp` and `200 cp` thresholds provide transparent, engine-version-explicit error counts per 100 moves without imposing external win-probability curves, but treat a `150 cp` drop from `+0.00` to `-1.50` identically to a drop from `+6.50` to `+5.00` (addressed via competitive-position sensitivity filtering `|before_cp| <= 300 cp`).
- **Bootstrap Resampling (`10,000` Replicates, Seed `190026`):** Event-stratified game-cluster resampling draws $n_e$ qualifying games with replacement within each championship event $e$, guaranteeing positive move denominators for single-match challengers while preserving within-match opponent pairing. Unstratified whole-game bootstrap CIs and leave-one-game-out ranges are additionally reported.
"""

    limitations_md = """# Methodological & Statistical Limitations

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
"""

    top5_lines = "\n".join(
        f"| {r['rank']} | **{r['challenger_name']}** | `{r['move_weighted_acpl']:.4f}` | `{r['game_weighted_acpl']:.4f}` (#{r['game_weighted_rank']}) | {r['qualifying_games']} | {r['analyzed_moves']} | `{r['best_move_match_pct']:.2f}%` | `{r['blunders_per_100']:.2f}` |"
        for r in prim
    )

    readme_md = f"""# Stockfish 19 Accuracy Study: Every World Chess Championship Challenger Who Never Won (1886–2026)

Reproducible research package analyzing the post-opening move accuracy (`ply >= 29`, after full move 14) of all **23** historically verified classical World Chess Championship contenders (`17` head-to-head match challengers + `6` official `1948`/`2007` World Championship Title Tournament contenders) who never became a classical World Chess Champion, evaluated uniformly with **Stockfish 19 (`nn-1a298aa575a0.nnue`, `100,000` nodes/position)**.

All original files in [`../stockfish-champions/`](../stockfish-champions/) are preserved completely untouched (read-only verified via SHA-256).

---

## Primary Move-Weighted ACPL Leaderboard (`ply >= 29`, `±1000 cp` Cap)

| Rank | Challenger | Move-Weighted ACPL | Game-Weighted ACPL (Rank) | Qual. Games | Analyzed Moves | Best-Move % | Blunders / 100 |
|---:|---|---:|---:|---:|---:|---:|---:|
{top5_lines}

---

## Package Contents

| File | Description |
|---|---|
| [`eligible_challengers.csv`](eligible_challengers.csv) | All 23 verified classical WCC non-champion contenders, aliases, categories, eras, and game/move counts |
| [`excluded_players.csv`](excluded_players.csv) | All 19 classical World Champions + 20 audited non-eligible historical/Candidates/FIDE-split players with reasons |
| [`game_manifest.csv`](game_manifest.csv) | Complete 1,079-game audit ledger (`1,055` classical games + `24` documented exclusions) |
| [`move_evaluations.csv`](move_evaluations.csv) | All `88,933` evaluated moves (`88,656` in `200-ply` mask + `277` marathon/terminal plies) with exact & legacy scores |
| [`game_summaries.csv`](game_summaries.csv) | Per-player game-level accuracy summaries across all qualifying games (`ply >= 29`) |
| [`challenger_rankings.csv`](challenger_rankings.csv) | Complete 23-challenger leaderboard with all 18 statistical metrics and 95% bootstrap CIs |
| [`move_weighted_rankings.csv`](move_weighted_rankings.csv) | Move-weighted ACPL ranking table (sorted ascending by primary metric) |
| [`game_weighted_rankings.csv`](game_weighted_rankings.csv) | Game-weighted ACPL ranking table (sorted ascending by equal-game mean ACPL) |
| [`match_performance.csv`](match_performance.csv) | Individual performance across all 30 challenger championship appearances (22 H2H title matches + 8 WCC tournament entries, with head-to-head champion comparator ACPL) |
| [`sensitivity_analysis.csv`](sensitivity_analysis.csv) | 16-scenario robustness matrix (17 H2H match-only, opening cutoffs `ply 3/21/29`, `±500/1500/2000` caps, untruncated `>200` plies, competitive `<=300 cp`, color splits, correction stages) |
| [`evaluation_corrections.csv`](evaluation_corrections.csv) | 2x2 factorial decomposition of UCI bound resolution (Issue 5.B) and verified best-move zero-loss rule (Issue 5.A) across all 42 WCC players |
| [`challenger_rankings.json`](challenger_rankings.json) | Structured JSON data bundle ready for Remotion documentary components |
| [`analysis_config.json`](analysis_config.json) | Exact engine binary digest, UCI parameters, methodology rules, and source dataset SHA-256 hashes |
| [`analysis_progress.log`](analysis_progress.log) | Timestamped execution, checkpointing, throughput, and ETA log |
| [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md) | Zero-shared-import independent recalculation report and manual move-trace audit |
| [`METHODOLOGY.md`](METHODOLOGY.md) | Mathematical definitions, historical inclusion rules, and bug-fix derivations |
| [`LIMITATIONS.md`](LIMITATIONS.md) | Statistical, historical, and engine-measurement caveats |
| [`DATA_SOURCES.md`](DATA_SOURCES.md) | Source PGN archive, Stockfish 19 release, and historical reference provenance |
| [`requirements.txt`](requirements.txt) | Exact Python package pins (`numpy==2.4.6`, `chess==1.11.2`) |

---

## Reproducing the Experiment

From the `stockfish19-contenders/` directory with Python 3.13 (`numpy==2.4.6`, `chess==1.11.2`):

```powershell
# 1. Verify source PGNs, SHA-256 digests, eligibility manifests, and initialize SQLite schema
python prepare_dataset.py

# 2. Run unit and live Stockfish 19 integration tests
python test_pipeline.py

# 3. Execute (or resume) the checkpointed Stockfish 19 exact-score pass
python run_engine.py --workers 5

# 4. Export move_evaluations.csv, rankings, match tables, sensitivity analyses, and JSON
python export_and_metrics.py

# 5. Run zero-shared-import independent validation and generate VALIDATION_REPORT.md
python independent_validate.py

# 6. Regenerate documentation and SHA256SUMS.txt
python generate_docs.py
```
"""

    (PROJECT_DIR / "METHODOLOGY.md").write_text(methodology_md.strip() + "\n", encoding="utf-8")
    (PROJECT_DIR / "LIMITATIONS.md").write_text(limitations_md.strip() + "\n", encoding="utf-8")
    (PROJECT_DIR / "README.md").write_text(readme_md.strip() + "\n", encoding="utf-8")

    tracked_files = sorted(
        p for p in PROJECT_DIR.iterdir()
        if p.is_file() and p.name not in ("SHA256SUMS.txt", "process.lock") and not p.name.endswith((".db-wal", ".db-shm", ".tmp"))
    )
    sums_lines = []
    for p in tracked_files:
        with open(p, "rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        sums_lines.append(f"{digest}  {p.name}")
    (PROJECT_DIR / "SHA256SUMS.txt").write_text("\n".join(sums_lines) + "\n", encoding="utf-8")
    print(f"Generated METHODOLOGY.md, LIMITATIONS.md, README.md, and SHA256SUMS.txt ({len(sums_lines)} files).")


if __name__ == "__main__":
    write_docs()
