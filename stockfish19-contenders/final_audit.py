import collections
import csv
import hashlib
import io
import json
import math
import os
import random
import sqlite3
import statistics
import subprocess as sp
import sys
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
PREV_ROOT = Path(os.environ.get("STOCKFISH_CHAMPIONS_DIR", str(PROJECT_DIR.parent / "stockfish-champions")))
SF14_SITE = PREV_ROOT / "sf14" / "venv" / "Lib" / "site-packages"
if SF14_SITE.exists() and str(SF14_SITE) not in sys.path:
    sys.path.append(str(SF14_SITE))

import chess
import chess.pgn

SF19_EXE = PREV_ROOT / "improved" / "sf19" / "stockfish" / "stockfish-windows-x86-64-universal.exe"
HIST_ZIP = PREV_ROOT / "research" / "evidence" / "historical.zip"
PREV_CHAMP_F = PREV_ROOT / "improved" / "rankings_new_stockfish_exclude14.csv"
PREV_STATE_DB = PREV_ROOT / "improved" / "state.db"


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def clip_val(raw, mate, term, cap=1000):
    if term == "stalemate":
        return 0
    if term == "checkmate_white_wins":
        return cap
    if term == "checkmate_black_wins":
        return -cap
    if mate is not None and mate != "":
        m = int(mate)
        if m == 0:
            raise ValueError("mate == 0 on nonterminal position")
        return cap if m > 0 else -cap
    return max(-cap, min(cap, int(raw)))


def comp_ranks(score_map):
    return {k: 1 + sum(1 for v in score_map.values() if v < score_map[k]) for k in score_map}


def live_replay_sample(db_con, sample_rows):
    proc = sp.Popen(
        [str(SF19_EXE)],
        stdin=sp.PIPE,
        stdout=sp.PIPE,
        stderr=sp.STDOUT,
        text=True,
        encoding="utf-8",
        creationflags=sp.CREATE_NO_WINDOW,
    )
    def send(cmd):
        proc.stdin.write(cmd + "\n")
        proc.stdin.flush()
    def until(pref):
        lines = []
        for l in proc.stdout:
            s = l.strip()
            lines.append(s)
            if s.startswith(pref):
                return lines
        raise RuntimeError("SF19 EOF")

    send("uci"); until("uciok")
    send("setoption name Threads value 1\nsetoption name Hash value 8\nisready"); until("readyok")

    mismatches = []
    for row in sample_rows:
        (
            pid, prefix, ex_raw, ex_mate, ex_clip, ex_depth, ex_nodes, ex_best,
            fn_raw, fn_mate, fn_clip, fn_depth, fn_nodes, fn_bound, fn_best, pv_chg
        ) = row
        side = 1 if len(prefix.split()) % 2 == 0 else -1
        send("ucinewgame\nisready"); until("readyok")
        send(f"position startpos moves {prefix}\ngo nodes 100000")
        lines = until("bestmove")
        bm = lines[-1].split()[1]
        pv_lines = [l for l in lines if " score " in l and " pv " in l]
        ex_lines = [l for l in pv_lines if "lowerbound" not in l.split() and "upperbound" not in l.split()]

        def parse_line(l):
            toks = l.split()
            j = toks.index("score")
            s = int(toks[j + 2]) * side
            r_cp, m_val = (s, None) if toks[j + 1] == "cp" else (None, s)
            b = "lowerbound" if "lowerbound" in toks else ("upperbound" if "upperbound" in toks else "exact")
            return r_cp, m_val, clip_val(r_cp, m_val, "none"), int(toks[toks.index("depth") + 1]), int(toks[toks.index("nodes") + 1]), b, toks[toks.index("pv") + 1]

        e_got = parse_line(ex_lines[-1])
        f_got = parse_line(pv_lines[-1])
        expected = (ex_raw, ex_mate, ex_clip, ex_depth, ex_nodes, "exact", ex_best, fn_raw, fn_mate, fn_clip, fn_depth, fn_nodes, fn_bound, fn_best, int(ex_best != fn_best))
        actual = (*e_got, *f_got[:6], bm, int(e_got[6] != bm))
        if actual != expected:
            mismatches.append((pid, expected, actual))

    send("quit")
    proc.wait(5)
    proc.stdin.close()
    proc.stdout.close()
    return len(sample_rows), mismatches


def main():
    out = {}

    # 1. Database & completeness checks
    db_uri = f"file:{(PROJECT_DIR / 'challengers_state.db').as_posix()}?mode=ro"
    con = sqlite3.connect(db_uri, uri=True)
    ic = con.execute("PRAGMA integrity_check").fetchall()
    fk = con.execute("PRAGMA foreign_key_check").fetchall()
    n_pos = con.execute("SELECT count(*) FROM positions").fetchone()[0]
    n_ev = con.execute("SELECT count(*) FROM evaluations").fetchone()[0]
    n_missing = con.execute("SELECT count(*) FROM positions p WHERE NOT EXISTS (SELECT 1 FROM evaluations e WHERE e.pos_id=p.id)").fetchone()[0]
    n_orphan = con.execute("SELECT count(*) FROM evaluations e WHERE NOT EXISTS (SELECT 1 FROM positions p WHERE p.id=e.pos_id)").fetchone()[0]
    n_null_scores = con.execute("SELECT count(*) FROM evaluations WHERE exact_clipped_white_cp IS NULL OR final_clipped_white_cp IS NULL").fetchone()[0]
    n_invalid_nt = con.execute(
        """
        SELECT count(*) FROM evaluations e JOIN positions p ON p.id=e.pos_id
        WHERE p.terminal_type='none' AND (
            e.exact_best_uci IS NULL OR e.final_best_uci IS NULL OR
            e.exact_depth <= 0 OR e.exact_nodes <= 0 OR
            e.final_depth <= 0 OR e.final_nodes <= 0 OR
            (e.exact_raw_white_cp IS NULL AND e.exact_white_mate IS NULL) OR
            (e.exact_raw_white_cp IS NOT NULL AND e.exact_white_mate IS NOT NULL) OR
            (e.exact_white_mate = 0) OR (e.final_white_mate = 0)
        )
        """
    ).fetchone()[0]
    low_node_nt = con.execute(
        "SELECT count(*) FROM evaluations e JOIN positions p ON p.id=e.pos_id WHERE p.terminal_type='none' AND e.final_nodes < 100000"
    ).fetchone()[0]
    low_node_not_d245 = con.execute(
        "SELECT count(*) FROM evaluations e JOIN positions p ON p.id=e.pos_id WHERE p.terminal_type='none' AND e.final_nodes < 100000 AND e.final_depth != 245"
    ).fetchone()[0]
    bound_dist = dict(con.execute("SELECT final_bound, count(*) FROM evaluations GROUP BY final_bound").fetchall())
    pv_shift_cnt = con.execute("SELECT sum(pv_changed_on_bound) FROM evaluations").fetchone()[0]

    # Check legacy SF19 bit-exact agreement across all 79,142 nonterminal in-mask positions
    prev_con = sqlite3.connect(f"file:{PREV_STATE_DB.as_posix()}?mode=ro", uri=True)
    prev_map = {r[0]: r[1:] for r in prev_con.execute("SELECT id, raw, mate, cp, depth, nodes, best FROM ev WHERE ver=19")}
    prev_con.close()

    legacy_mismatches = 0
    legacy_checked = 0
    for r in con.execute(
        """
        SELECT p.legacy_pos_id, e.final_raw_white_cp, e.final_white_mate, e.final_clipped_white_cp,
               e.final_depth, e.final_nodes, e.final_best_uci
        FROM positions p JOIN evaluations e ON e.pos_id=p.id
        WHERE p.legacy_pos_id IS NOT NULL
        """
    ):
        legacy_checked += 1
        if r[1:] != prev_map[r[0]]:
            legacy_mismatches += 1

    # Check legality of EVERY exact_best_uci and final_best_uci across all 79,417 nonterminal positions
    illegal_exact_best = 0
    illegal_final_best = 0
    for fen, term, eb, fb in con.execute(
        "SELECT p.fen, p.terminal_type, e.exact_best_uci, e.final_best_uci FROM positions p JOIN evaluations e ON e.pos_id=p.id"
    ):
        if term != "none":
            continue
        b = chess.Board(fen)
        if chess.Move.from_uci(eb) not in b.legal_moves:
            illegal_exact_best += 1
        if chess.Move.from_uci(fb) not in b.legal_moves:
            illegal_final_best += 1

    # Live Stockfish 19 stratified replay of 60 positions (20 random, 15 >200-ply, 15 pv_changed, 10 mate)
    all_eval_rows = con.execute(
        """
        SELECT p.id, p.prefix, e.exact_raw_white_cp, e.exact_white_mate, e.exact_clipped_white_cp,
               e.exact_depth, e.exact_nodes, e.exact_best_uci,
               e.final_raw_white_cp, e.final_white_mate, e.final_clipped_white_cp,
               e.final_depth, e.final_nodes, e.final_bound, e.final_best_uci, e.pv_changed_on_bound,
               p.in_200_mask
        FROM positions p JOIN evaluations e ON e.pos_id=p.id
        WHERE p.terminal_type='none'
        """
    ).fetchall()
    rng = random.Random(20261215)
    s_rand = rng.sample(all_eval_rows, 20)
    s_long = rng.sample([r for r in all_eval_rows if r[16] == 0], 15)
    s_pvch = rng.sample([r for r in all_eval_rows if r[15] == 1], 15)
    s_mate = rng.sample([r for r in all_eval_rows if r[3] is not None or r[9] is not None], 10)
    seen_s = set()
    sample_combined = []
    for r in s_rand + s_long + s_pvch + s_mate:
        if r[0] not in seen_s:
            seen_s.add(r[0])
            sample_combined.append(r[:16])
    replay_n, replay_mismatches = live_replay_sample(con, sample_combined)
    con.close()

    out["completion_and_integrity"] = {
        "sqlite_integrity": ic,
        "sqlite_fk_errors": len(fk),
        "positions": n_pos,
        "evaluations": n_ev,
        "missing_evaluations": n_missing,
        "orphan_evaluations": n_orphan,
        "null_clipped_scores": n_null_scores,
        "invalid_nonterminal_rows": n_invalid_nt,
        "below_100k_nodes_nonterminal": low_node_nt,
        "below_100k_nodes_not_depth245": low_node_not_d245,
        "bound_distribution": bound_dist,
        "pv_changed_on_bound": pv_shift_cnt,
        "legacy_in_mask_checked": legacy_checked,
        "legacy_bit_exact_mismatches": legacy_mismatches,
        "illegal_exact_best_uci_of_79417": illegal_exact_best,
        "illegal_final_best_uci_of_79417": illegal_final_best,
        "live_sf19_replay_tested": replay_n,
        "live_sf19_replay_mismatches": len(replay_mismatches),
    }

    # 2. Full scan of move_evaluations.csv (all 88,933 moves)
    moves = read_csv(PROJECT_DIR / "move_evaluations.csv")
    elig = read_csv(PROJECT_DIR / "eligible_challengers.csv")
    excl = read_csv(PROJECT_DIR / "excluded_players.csv")
    chal_keys = {r["ledger_key"]: r for r in elig}
    h2h_keys = {r["ledger_key"] for r in elig if int(r["is_head_to_head_challenger"]) == 1}
    champ_rows_excl = [r for r in excl if r["exclusion_category"] == "Recognized Classical World Champion"]
    champ_keys = {r["ledger_key"]: r["player_name"] for r in champ_rows_excl}

    # Issue counters across all 88,933 moves
    issues = {
        "best_move_positive_cpl_unresolved": 0,
        "uci_bound_in_exact_scores_unresolved": 0,
        "mate_conversion_or_mate0_unresolved": 0,
        "perspective_sign_errors_unresolved": 0,
        "alignment_or_ply_index_errors_unresolved": 0,
        "negative_final_cpl_unresolved": 0,
        "duplicate_game_ply_unresolved": 0,
        "forced_move_mismatch_unresolved": 0,
        "negative_raw_delta_count_ply29_full": 0,
        "negative_raw_delta_clamped_to_zero_ok": 0,
    }
    seen_gp = set()
    long_games_plies = collections.Counter()
    for r in moves:
        gid = r["game_id"]
        ply = int(r["ply"])
        if (gid, ply) in seen_gp:
            issues["duplicate_game_ply_unresolved"] += 1
        seen_gp.add((gid, ply))
        if ply > long_games_plies[gid]:
            long_games_plies[gid] = ply

        fm = int(r["fullmove_number"])
        if fm != (ply + 1) // 2:
            issues["alignment_or_ply_index_errors_unresolved"] += 1
        if (ply % 2 == 1 and r["color"] != "white") or (ply % 2 == 0 and r["color"] != "black"):
            issues["perspective_sign_errors_unresolved"] += 1
        if (ply % 2 == 1 and r["mover_key"] != r["white_key"]) or (ply % 2 == 0 and r["mover_key"] != r["black_key"]):
            issues["alignment_or_ply_index_errors_unresolved"] += 1

        try:
            bc = clip_val(r["before_raw_white_cp"], r["before_white_mate"], r["before_terminal_type"], 1000)
            ac = clip_val(r["after_raw_white_cp"], r["after_white_mate"], r["after_terminal_type"], 1000)
        except Exception:
            issues["mate_conversion_or_mate0_unresolved"] += 1
            continue

        if bc != int(r["before_clipped_white_cp"]) or ac != int(r["after_clipped_white_cp"]):
            issues["mate_conversion_or_mate0_unresolved"] += 1

        sign = 1 if ply % 2 == 1 else -1
        raw_d = (bc - ac) * sign
        unadj = max(0, raw_d)
        is_bm = 1 if (r["best_uci"] != "" and r["uci"] == r["best_uci"]) else 0
        exp_loss = 0 if is_bm else unadj

        if raw_d != int(r["raw_delta_cp"]) or unadj != int(r["unadjusted_loss_cp"]):
            issues["perspective_sign_errors_unresolved"] += 1
        if int(r["loss_cp"]) < 0:
            issues["negative_final_cpl_unresolved"] += 1
        if is_bm == 1 and int(r["loss_cp"]) > 0:
            issues["best_move_positive_cpl_unresolved"] += 1
        if exp_loss != int(r["loss_cp"]) or is_bm != int(r["best_match"]):
            issues["best_move_positive_cpl_unresolved"] += 1
        if int(r["forced"]) == 1 and is_bm != 1:
            issues["forced_move_mismatch_unresolved"] += 1
        if ply >= 29 and raw_d < 0:
            issues["negative_raw_delta_count_ply29_full"] += 1
            if int(r["loss_cp"]) == 0:
                issues["negative_raw_delta_clamped_to_zero_ok"] += 1

    # Verify max ply in move_evaluations.csv vs full PGN plies for all 8 long games (>200 plies) & 3 terminal games
    pgn_full_plies = {}
    with zipfile.ZipFile(HIST_ZIP, "r") as zf:
        for name in sorted(n for n in zf.namelist() if n.endswith(".pgn")):
            yr = int(name.split("study_")[1][:4])
            chunks = zf.read(name).decode("utf-8-sig").split('[Event "')[1:]
            for idx, ch in enumerate(chunks, 1):
                gid = f"{yr}-{idx:02d}"
                is_ex = (yr == 1909) or ((yr, idx) in ((1972, 2), (2006, 5))) or (idx > {2006: 12, 2012: 12, 2023: 14}.get(yr, 999))
                if is_ex:
                    continue
                g = chess.pgn.read_game(io.StringIO('[Event "' + ch))
                pgn_full_plies[gid] = sum(1 for _ in g.mainline_moves())

    trunc_check = []
    for gid, full_p in sorted(pgn_full_plies.items()):
        if full_p != long_games_plies[gid]:
            issues["alignment_or_ply_index_errors_unresolved"] += 1
        if full_p > 200 or gid in ("1929-08", "2024-07", "2024-09"):
            trunc_check.append({
                "game_id": gid,
                "pgn_full_plies": full_p,
                "move_evals_max_ply": long_games_plies[gid],
                "in_move_evaluations_untruncated": full_p == long_games_plies[gid],
            })

    out["issue_audit"] = issues
    out["long_games_and_terminal_coverage"] = trunc_check

    # 3. Compare capped (in_200_mask==1) vs UNTRUNCATED (all plies>=29) for 23 contenders, 17 H2H, 19 champions, and combined 42
    def aggregate_cohort(keys_map, move_filter, loss_col="loss_cp"):
        by_p = collections.defaultdict(list)
        for r in moves:
            pk = r["mover_key"]
            if pk in keys_map and move_filter(r):
                by_p[pk].append(r)
        mv_acpl = {}
        gw_acpl = {}
        rows = {}
        for pk in keys_map:
            ms = by_p[pk]
            ls = [int(x[loss_col]) for x in ms]
            n = len(ls)
            mv_acpl[pk] = sum(ls) / n
            by_g = collections.defaultdict(list)
            for x in ms:
                by_g[x["game_id"]].append(int(x[loss_col]))
            gw_acpl[pk] = sum(sum(v) / len(v) for v in by_g.values()) / len(by_g)
            mse = sum(l * l for l in ls) / n
            rows[pk] = {
                "key": pk,
                "name": keys_map[pk],
                "games": len(by_g),
                "moves": n,
                "total_loss": sum(ls),
                "acpl": mv_acpl[pk],
                "gw_acpl": gw_acpl[pk],
                "median": statistics.median(ls),
                "mse": mse,
                "rmse": math.sqrt(mse),
                "blunder_rate": 100.0 * sum(1 for l in ls if l >= 200) / n,
                "blunders": sum(1 for l in ls if l >= 200),
                "best_match_pct": 100.0 * sum(int(x["best_match"]) for x in ms) / n,
            }
        rk_mv = comp_ranks(mv_acpl)
        rk_gw = comp_ranks(gw_acpl)
        ordered = []
        for pk in sorted(keys_map, key=lambda k: (mv_acpl[k], k)):
            d = dict(rows[pk])
            d["rank"] = rk_mv[pk]
            d["gw_rank"] = rk_gw[pk]
            ordered.append(d)
        return ordered

    chal_name_map = {k: v["challenger_name"] for k, v in chal_keys.items()}
    h2h_name_map = {k: chal_name_map[k] for k in h2h_keys}
    all42_name_map = {**chal_name_map, **champ_keys}

    t23_cap = aggregate_cohort(chal_name_map, lambda r: int(r["ply"]) >= 29 and int(r["in_200_mask"]) == 1)
    t23_full = aggregate_cohort(chal_name_map, lambda r: int(r["ply"]) >= 29)

    t17_cap = aggregate_cohort(h2h_name_map, lambda r: int(r["ply"]) >= 29 and int(r["in_200_mask"]) == 1 and r["event_id"] not in ("1948", "2007"))
    t17_full = aggregate_cohort(h2h_name_map, lambda r: int(r["ply"]) >= 29 and r["event_id"] not in ("1948", "2007"))

    t19_cap = aggregate_cohort(champ_keys, lambda r: int(r["ply"]) >= 29 and int(r["in_200_mask"]) == 1)
    t19_full = aggregate_cohort(champ_keys, lambda r: int(r["ply"]) >= 29)

    t42_cap = aggregate_cohort(all42_name_map, lambda r: int(r["ply"]) >= 29 and int(r["in_200_mask"]) == 1)
    t42_full = aggregate_cohort(all42_name_map, lambda r: int(r["ply"]) >= 29)

    # Check exact differences between capped and untruncated across all 42 players!
    cap_map_42 = {r["key"]: r for r in t42_cap}
    trunc_diffs = []
    for r in t42_full:
        c = cap_map_42[r["key"]]
        if r["moves"] != c["moves"] or abs(r["acpl"] - c["acpl"]) > 1e-9 or r["rank"] != c["rank"]:
            trunc_diffs.append({
                "player": r["name"],
                "role": "challenger" if r["key"] in chal_name_map else "champion",
                "cap_moves": c["moves"],
                "full_moves": r["moves"],
                "added_moves": r["moves"] - c["moves"],
                "cap_acpl": round(c["acpl"], 6),
                "full_acpl": round(r["acpl"], 6),
                "acpl_diff": round(r["acpl"] - c["acpl"], 6),
                "cap_rank42": c["rank"],
                "full_rank42": r["rank"],
            })
    out["cap200_vs_untruncated_diffs"] = trunc_diffs

    # Check rank diffs inside 23, 17, 19 individually between capped and untruncated
    def rank_diffs(a_list, b_list):
        am = {r["key"]: r for r in a_list}
        bm = {r["key"]: r for r in b_list}
        return [
            (am[k]["name"], am[k]["rank"], bm[k]["rank"], round(am[k]["acpl"], 4), round(bm[k]["acpl"], 4))
            for k in am if am[k]["rank"] != bm[k]["rank"]
        ]
    out["cap_vs_full_rank_changes"] = {
        "23_contenders": rank_diffs(t23_cap, t23_full),
        "17_h2h_challengers": rank_diffs(t17_cap, t17_full),
        "19_champions": rank_diffs(t19_cap, t19_full),
        "42_combined": rank_diffs(t42_cap, t42_full),
    }

    # 4. Opening cutoff sensitivity at plies 3, 21, 29 (untruncated AND capped)
    cut_sens = {}
    for label, filt in [
        ("ply3_cap200", lambda r: int(r["ply"]) >= 3 and int(r["in_200_mask"]) == 1),
        ("ply21_cap200", lambda r: int(r["ply"]) >= 21 and int(r["in_200_mask"]) == 1),
        ("ply29_cap200", lambda r: int(r["ply"]) >= 29 and int(r["in_200_mask"]) == 1),
        ("ply3_full", lambda r: int(r["ply"]) >= 3),
        ("ply21_full", lambda r: int(r["ply"]) >= 21),
        ("ply29_full", lambda r: int(r["ply"]) >= 29),
    ]:
        res23 = aggregate_cohort(chal_name_map, filt)
        base_rk = {r["key"]: r["rank"] for r in t23_full}
        cur_rk = {r["key"]: r["rank"] for r in res23}
        keys_ord = sorted(chal_name_map)
        rho = statistics.correlation([base_rk[k] for k in keys_ord], [cur_rk[k] for k in keys_ord])
        cut_sens[label] = {
            "total_moves_23": sum(r["moves"] for r in res23),
            "spearman_vs_ply29_full": round(rho, 6),
            "top5": [(r["rank"], r["name"], round(r["acpl"], 4), r["moves"]) for r in res23[:5]],
        }
    out["opening_cutoff_sensitivity"] = cut_sens

    # 5. Compare 19 Champions vs Previously Published Experiment F (rankings_new_stockfish_exclude14.csv)
    prev_f = read_csv(PREV_CHAMP_F)
    prev_by_name = {r["champion"]: r for r in prev_f}
    champ_cmp = []
    for r in t19_full:
        pf = prev_by_name[r["name"]]
        c_row = next(x for x in t19_cap if x["key"] == r["key"])
        champ_cmp.append({
            "champion": r["name"],
            "pub_rank": int(pf["rank"]),
            "pub_acpl": round(float(pf["acpl"]), 6),
            "pub_moves": int(pf["moves"]),
            "corr_cap_rank": c_row["rank"],
            "corr_cap_acpl": round(c_row["acpl"], 6),
            "corr_full_rank": r["rank"],
            "corr_full_acpl": round(r["acpl"], 6),
            "corr_full_moves": r["moves"],
            "rank_gain_pub_to_full": int(pf["rank"]) - r["rank"],
            "acpl_delta_pub_to_full": round(r["acpl"] - float(pf["acpl"]), 6),
            "corr_full_blunder_rate": round(r["blunder_rate"], 4),
            "corr_full_games": r["games"],
        })
    out["champions_comparison"] = champ_cmp
    out["tables_full_untruncated"] = {
        "23_contenders": t23_full,
        "17_h2h_challengers": t17_full,
        "19_champions": t19_full,
        "42_combined": t42_full,
    }

    # Verify independent recalculation against published CSVs in stockfish-challengers
    pub_chal_csv = read_csv(PROJECT_DIR / "challenger_rankings.csv")
    csv_match_err = 0
    cap_by_k = {r["key"]: r for r in t23_cap}
    for row in pub_chal_csv:
        c = cap_by_k[row["ledger_key"]]
        checks = [
            int(row["rank"]) == c["rank"],
            int(row["game_weighted_rank"]) == c["gw_rank"],
            int(row["qualifying_games"]) == c["games"],
            int(row["analyzed_moves"]) == c["moves"],
            abs(float(row["move_weighted_acpl"]) - c["acpl"]) < 1e-6,
            abs(float(row["game_weighted_acpl"]) - c["gw_acpl"]) < 1e-6,
            abs(float(row["median_cpl"]) - c["median"]) < 1e-6,
            abs(float(row["mspl"]) - c["mse"]) < 1e-6,
            abs(float(row["rmspl"]) - c["rmse"]) < 1e-6,
            abs(float(row["blunders_per_100"]) - c["blunder_rate"]) < 1e-6,
            abs(float(row["best_move_match_pct"]) - c["best_match_pct"]) < 1e-6,
        ]
        if not all(checks):
            csv_match_err += 1
    out["published_csv_recalculation_errors"] = csv_match_err

    (PROJECT_DIR / "final_audit_results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("AUDIT SUMMARY:")
    print(json.dumps({
        "completion_and_integrity": out["completion_and_integrity"],
        "issue_audit": out["issue_audit"],
        "cap_vs_full_rank_changes": out["cap_vs_full_rank_changes"],
        "cap200_vs_untruncated_diffs": out["cap200_vs_untruncated_diffs"],
        "opening_cutoff_sensitivity": out["opening_cutoff_sensitivity"],
        "published_csv_recalculation_errors": out["published_csv_recalculation_errors"],
    }, indent=2))


if __name__ == "__main__":
    main()
