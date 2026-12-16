import collections
import itertools
import json
import math
import os
import random
import statistics

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

from common import (
    CHALLENGERS,
    CHAMPIONS,
    PROJECT_DIR,
    canonical_player_name,
    clip_white_score,
    compute_cpl,
    event_descriptor,
    log_progress,
    open_state_db,
    write_csv_rows,
    write_json,
)


def r6(val):
    return round(float(val), 6)


def competition_ranks(score_dict):
    return {
        k: 1 + sum(1 for v in score_dict.values() if v < score_dict[k])
        for k in score_dict
    }


def spearman_corr(rank_map_a, rank_map_b, keys):
    if len(keys) < 2:
        return 1.0
    xa = [rank_map_a[k] for k in keys]
    xb = [rank_map_b[k] for k in keys]
    return r6(statistics.correlation(xa, xb))


def empirical_ci95(arr):
    sorted_v = np.sort(np.asarray(arr, dtype=float))
    n = len(sorted_v)
    lo_idx = int(math.floor((n - 1) * 0.025))
    hi_idx = int(math.floor((n - 1) * 0.975))
    return r6(sorted_v[lo_idx]), r6(sorted_v[hi_idx])


def load_evaluated_moves():
    conn = open_state_db(readonly=True)
    try:
        missing = conn.execute(
            "SELECT count(*) FROM positions p WHERE NOT EXISTS (SELECT 1 FROM evaluations e WHERE e.pos_id = p.id)"
        ).fetchone()[0]
        if missing != 0:
            raise RuntimeError(f"Cannot compute final metrics: {missing} positions still lack evaluations.")

        pos_map = {}
        for row in conn.execute(
            """
            SELECT p.id, p.terminal_type, p.in_200_mask,
                   e.exact_raw_white_cp, e.exact_white_mate, e.exact_clipped_white_cp,
                   e.exact_depth, e.exact_nodes, e.exact_best_uci,
                   e.final_raw_white_cp, e.final_white_mate, e.final_clipped_white_cp,
                   e.final_depth, e.final_nodes, e.final_bound, e.final_best_uci,
                   e.pv_changed_on_bound
            FROM positions p
            JOIN evaluations e ON e.pos_id = p.id
            """
        ):
            pos_map[row[0]] = row

        raw_moves = conn.execute(
            """
            SELECT game_id, event_id, year, round_label, white_key, black_key, result,
                   ply, fullmove_number, mover_key, mover_is_challenger, mover_is_champion,
                   color, san, uci, forced, in_200_mask, before_id, after_id
            FROM moves
            ORDER BY game_id, ply
            """
        ).fetchall()
    finally:
        conn.close()

    enriched = []
    export_rows = []
    for m in raw_moves:
        (
            gid, event_id, year, rnd, wk, bk, res,
            ply, fullmove, mover_key, is_chal, is_champ,
            color, san, uci_str, forced, in_mask, bef_id, aft_id,
        ) = m
        b = pos_map[bef_id]
        a = pos_map[aft_id]

        bef_clip = b[5]
        aft_clip = a[5]
        exact_best = b[8]
        if forced and exact_best is not None and exact_best != uci_str:
            raise AssertionError(f"Forced move mismatch at {gid} ply {ply}: played {uci_str} vs best {exact_best}")

        raw_delta, unadj_loss, primary_loss, exact_match = compute_cpl(
            ply, bef_clip, aft_clip, uci_str, exact_best, zero_on_best_move=True
        )

        leg_bef_clip = b[11]
        leg_aft_clip = a[11]
        leg_best = b[15]
        leg_raw_delta, leg_unadj_loss, leg_zeroed_loss, leg_match = compute_cpl(
            ply, leg_bef_clip, leg_aft_clip, uci_str, leg_best, zero_on_best_move=True
        )

        is_h2h_chal = int(is_chal and CHALLENGERS[mover_key]["is_match_challenger"] == 1)
        w_name = canonical_player_name(wk)
        b_name = canonical_player_name(bk)
        mover_name = canonical_player_name(mover_key)

        rec = {
            "game_id": gid,
            "event_id": event_id,
            "year": year,
            "round": rnd,
            "white_key": wk,
            "black_key": bk,
            "white_name": w_name,
            "black_name": b_name,
            "result": res,
            "ply": ply,
            "fullmove_number": fullmove,
            "color": color,
            "mover_key": mover_key,
            "mover_name": mover_name,
            "is_challenger": is_chal,
            "is_head_to_head_challenger": is_h2h_chal,
            "is_champion": is_champ,
            "san": san,
            "uci": uci_str,
            "forced": forced,
            "in_200_mask": in_mask,
            "before_id": bef_id,
            "after_id": aft_id,
            "target_nodes": 100000,
            "before_terminal_type": b[1],
            "before_raw_white_cp": b[3],
            "before_white_mate": b[4],
            "before_clipped_white_cp": bef_clip,
            "before_depth": b[6],
            "before_nodes": b[7],
            "after_terminal_type": a[1],
            "after_raw_white_cp": a[3],
            "after_white_mate": a[4],
            "after_clipped_white_cp": aft_clip,
            "after_depth": a[6],
            "after_nodes": a[7],
            "best_uci": exact_best,
            "best_match": exact_match,
            "raw_delta_cp": raw_delta,
            "unadjusted_loss_cp": unadj_loss,
            "loss_cp": primary_loss,
            "final_before_bound": b[14],
            "final_after_bound": a[14],
            "final_before_clipped_white_cp": leg_bef_clip,
            "final_after_clipped_white_cp": leg_aft_clip,
            "final_best_uci": leg_best,
            "final_best_match": leg_match,
            "legacy_loss_cp": leg_unadj_loss,
            "legacy_bestmove_zeroed_loss_cp": leg_zeroed_loss,
            "pv_changed_on_bound": b[16],
        }
        enriched.append(rec)

        csv_rec = dict(rec)
        for nullable_k in (
            "before_raw_white_cp", "before_white_mate",
            "after_raw_white_cp", "after_white_mate",
            "best_uci", "final_best_uci",
        ):
            if csv_rec[nullable_k] is None:
                csv_rec[nullable_k] = ""
        export_rows.append(csv_rec)

    return enriched, export_rows, pos_map


def event_stratified_bootstrap(player_keys, move_records, loss_field="loss_cp", n_boot=10000, seed=190026):
    events_games = collections.defaultdict(set)
    all_games_set = set()
    for r in move_records:
        events_games[r["event_id"]].add(r["game_id"])
        all_games_set.add(r["game_id"])

    event_list = sorted(events_games)
    games_ordered = []
    event_slices = []
    for ev in event_list:
        g_sorted = sorted(events_games[ev])
        start = len(games_ordered)
        games_ordered.extend(g_sorted)
        event_slices.append((start, len(g_sorted)))

    game_idx = {g: i for i, g in enumerate(games_ordered)}
    n_games = len(games_ordered)
    n_players = len(player_keys)
    p_idx = {p: j for j, p in enumerate(player_keys)}

    totals = np.zeros((n_games, n_players), dtype=np.float64)
    counts = np.zeros((n_games, n_players), dtype=np.float64)
    for r in move_records:
        pk = r["mover_key"]
        if pk not in p_idx:
            continue
        gi = game_idx[r["game_id"]]
        pj = p_idx[pk]
        totals[gi, pj] += r[loss_field]
        counts[gi, pj] += 1.0

    rng = random.Random(seed)
    weights = np.zeros((n_boot, n_games), dtype=np.float64)
    for b_i in range(n_boot):
        for start, length in event_slices:
            picks = rng.choices(range(start, start + length), k=length)
            for idx_picked in picks:
                weights[b_i, idx_picked] += 1.0

    denom = weights @ counts
    if not np.all(denom > 0):
        raise AssertionError("Zero denominator encountered in event-stratified bootstrap")
    boot_acpl = (weights @ totals) / denom

    boot_ranks = np.empty((n_boot, n_players), dtype=np.int32)
    for j in range(n_players):
        boot_ranks[:, j] = 1 + np.sum(boot_acpl < boot_acpl[:, [j]], axis=1)

    summary = {}
    for j, pk in enumerate(player_keys):
        acpl_lo, acpl_hi = empirical_ci95(boot_acpl[:, j])
        rk_lo, rk_hi = empirical_ci95(boot_ranks[:, j])
        summary[pk] = {
            "acpl_ci95_low": acpl_lo,
            "acpl_ci95_high": acpl_hi,
            "rank_ci95_low": int(round(rk_lo)),
            "rank_ci95_high": int(round(rk_hi)),
            "bootstrap_first_pct": r6(100.0 * np.mean(boot_ranks[:, j] == 1)),
            "bootstrap_top3_pct": r6(100.0 * np.mean(boot_ranks[:, j] <= 3)),
            "boot_acpl_vec": boot_acpl[:, j],
        }
    return summary


def whole_game_bootstrap_ci(player_keys, all_game_ids, move_records, loss_field="loss_cp", n_boot=10000, seed=190026):
    games_sorted = sorted(all_game_ids)
    game_idx = {g: i for i, g in enumerate(games_sorted)}
    n_games = len(games_sorted)
    n_players = len(player_keys)
    p_idx = {p: j for j, p in enumerate(player_keys)}

    totals = np.zeros((n_games, n_players), dtype=np.float64)
    counts = np.zeros((n_games, n_players), dtype=np.float64)
    for r in move_records:
        pk = r["mover_key"]
        if pk in p_idx:
            gi = game_idx[r["game_id"]]
            pj = p_idx[pk]
            totals[gi, pj] += r[loss_field]
            counts[gi, pj] += 1.0

    rng = random.Random(seed)
    weights = np.zeros((n_boot, n_games), dtype=np.float64)
    filled = 0
    skipped = 0
    while filled < n_boot:
        picks = rng.choices(range(n_games), k=n_games)
        w = np.bincount(picks, minlength=n_games).astype(np.float64)
        if np.all((w @ counts) > 0):
            weights[filled] = w
            filled += 1
        else:
            skipped += 1

    boot_acpl = (weights @ totals) / (weights @ counts)
    out = {}
    for j, pk in enumerate(player_keys):
        lo, hi = empirical_ci95(boot_acpl[:, j])
        out[pk] = (lo, hi, skipped)
    return out


def compute_player_metrics(player_keys, meta_lookup, all_games_by_player, move_records, loss_field="loss_cp", boot_info=None):
    by_player = collections.defaultdict(list)
    for r in move_records:
        if r["mover_key"] in meta_lookup:
            by_player[r["mover_key"]].append(r)

    raw_move_acpl = {}
    raw_game_acpl = {}
    stats_by_key = {}

    for pk in player_keys:
        ms = by_player[pk]
        if not ms:
            raise ValueError(f"No qualifying moves for player {pk}")
        losses = [r[loss_field] for r in ms]
        n_m = len(losses)
        tot_loss = sum(losses)
        mv_acpl = tot_loss / n_m

        by_g = collections.defaultdict(list)
        for r in ms:
            by_g[r["game_id"]].append(r[loss_field])
        game_means = [sum(v) / len(v) for v in by_g.values()]
        gw_acpl = sum(game_means) / len(game_means)

        raw_move_acpl[pk] = mv_acpl
        raw_game_acpl[pk] = gw_acpl

        sq_losses = [l * l for l in losses]
        mspl = sum(sq_losses) / n_m
        rmspl = math.sqrt(mspl)

        w_losses = [r[loss_field] for r in ms if r["color"] == "white"]
        b_losses = [r[loss_field] for r in ms if r["color"] == "black"]
        w_acpl = (sum(w_losses) / len(w_losses)) if w_losses else 0.0
        b_acpl = (sum(b_losses) / len(b_losses)) if b_losses else 0.0

        inacc_50_99 = sum(1 for l in losses if 50 <= l < 100)
        mistakes_100_199 = sum(1 for l in losses if 100 <= l < 200)
        errors_ge_100 = sum(1 for l in losses if l >= 100)
        blunders_ge_200 = sum(1 for l in losses if l >= 200)
        matches_cnt = sum(r["best_match"] for r in ms)

        worst_rec = max(ms, key=lambda r: (r[loss_field], -r["ply"]))
        events_set = sorted({r["event_id"] for r in ms})
        h2h_events = [ev for ev in events_set if ev not in ("1948", "2007")]

        loo_means = []
        if len(by_g) > 1:
            for drop_gid, g_vals in by_g.items():
                rem_sum = tot_loss - sum(g_vals)
                rem_n = n_m - len(g_vals)
                if rem_n > 0:
                    loo_means.append(rem_sum / rem_n)
        else:
            loo_means = [mv_acpl]

        stats_by_key[pk] = {
            "ledger_key": pk,
            "ms": ms,
            "events_list": events_set,
            "h2h_matches_count": len(h2h_events),
            "total_events": len(events_set),
            "total_classical_games": len(all_games_by_player[pk]),
            "qualifying_games": len(by_g),
            "analyzed_moves": n_m,
            "total_loss_cp": int(tot_loss),
            "move_weighted_acpl_raw": mv_acpl,
            "game_weighted_acpl_raw": gw_acpl,
            "move_weighted_acpl": r6(mv_acpl),
            "game_weighted_acpl": r6(gw_acpl),
            "game_minus_move_acpl": r6(gw_acpl - mv_acpl),
            "median_cpl": r6(statistics.median(losses)),
            "sd_cpl": r6(statistics.pstdev(losses)),
            "sd_sample_cpl": r6(statistics.stdev(losses)) if n_m > 1 else 0.0,
            "mspl": r6(mspl),
            "rmspl": r6(rmspl),
            "inaccuracies_50_99_per_100": r6(100.0 * inacc_50_99 / n_m),
            "major_mistakes_per_100": r6(100.0 * mistakes_100_199 / n_m),
            "errors_ge_100_per_100": r6(100.0 * errors_ge_100 / n_m),
            "blunders_per_100": r6(100.0 * blunders_ge_200 / n_m),
            "inaccuracies_count": inacc_50_99,
            "major_mistakes_count": mistakes_100_199,
            "errors_ge_100_count": errors_ge_100,
            "blunders_count": blunders_ge_200,
            "best_move_matches": matches_cnt,
            "best_move_match_pct": r6(100.0 * matches_cnt / n_m),
            "white_moves": len(w_losses),
            "white_acpl": r6(w_acpl),
            "black_moves": len(b_losses),
            "black_acpl": r6(b_acpl),
            "white_minus_black_acpl": r6(w_acpl - b_acpl),
            "white_move_share_pct": r6(100.0 * len(w_losses) / n_m),
            "max_cpl": int(worst_rec[loss_field]),
            "max_cpl_move": f"{worst_rec['game_id']} ply {worst_rec['ply']} ({worst_rec['fullmove_number']}{'.' if worst_rec['color']=='white' else '...'}{worst_rec['san']})",
            "loo_min_acpl": r6(min(loo_means)),
            "loo_max_acpl": r6(max(loo_means)),
        }

    mv_ranks = competition_ranks(raw_move_acpl)
    gw_ranks = competition_ranks(raw_game_acpl)

    ordered_keys = sorted(player_keys, key=lambda k: (raw_move_acpl[k], k))
    rows = []
    for pk in ordered_keys:
        st = stats_by_key[pk]
        meta = meta_lookup[pk]
        b = boot_info[pk] if boot_info and pk in boot_info else {}
        row = {
            "rank": mv_ranks[pk],
            "game_weighted_rank": gw_ranks[pk],
            "move_minus_game_rank_shift": mv_ranks[pk] - gw_ranks[pk],
            "player_id": meta["player_id"],
            "challenger_name": meta["full_name"],
            "ledger_key": pk,
            "challenger_type": meta["challenger_type"],
            "is_head_to_head_challenger": meta["is_match_challenger"],
            "era": meta["era"],
            "championship_events": ", ".join(st["events_list"]),
            "total_championship_events": st["total_events"],
            "head_to_head_matches": st["h2h_matches_count"],
            "total_classical_games": st["total_classical_games"],
            "qualifying_games": st["qualifying_games"],
            "analyzed_moves": st["analyzed_moves"],
            "small_sample_flag": int(st["qualifying_games"] < 15 or st["analyzed_moves"] < 400),
            "total_loss_cp": st["total_loss_cp"],
            "move_weighted_acpl": st["move_weighted_acpl"],
            "game_weighted_acpl": st["game_weighted_acpl"],
            "game_minus_move_acpl": st["game_minus_move_acpl"],
            "median_cpl": st["median_cpl"],
            "sd_cpl": st["sd_cpl"],
            "sd_sample_cpl": st["sd_sample_cpl"],
            "mspl": st["mspl"],
            "rmspl": st["rmspl"],
            "inaccuracies_50_99_per_100": st["inaccuracies_50_99_per_100"],
            "major_mistakes_per_100": st["major_mistakes_per_100"],
            "errors_ge_100_per_100": st["errors_ge_100_per_100"],
            "blunders_per_100": st["blunders_per_100"],
            "inaccuracies_count": st["inaccuracies_count"],
            "major_mistakes_count": st["major_mistakes_count"],
            "errors_ge_100_count": st["errors_ge_100_count"],
            "blunders_count": st["blunders_count"],
            "best_move_matches": st["best_move_matches"],
            "best_move_match_pct": st["best_move_match_pct"],
            "white_moves": st["white_moves"],
            "white_acpl": st["white_acpl"],
            "black_moves": st["black_moves"],
            "black_acpl": st["black_acpl"],
            "white_minus_black_acpl": st["white_minus_black_acpl"],
            "white_move_share_pct": st["white_move_share_pct"],
            "max_cpl": st["max_cpl"],
            "max_cpl_move": st["max_cpl_move"],
            "loo_min_acpl": st["loo_min_acpl"],
            "loo_max_acpl": st["loo_max_acpl"],
            "acpl_ci95_low": b.get("acpl_ci95_low", ""),
            "acpl_ci95_high": b.get("acpl_ci95_high", ""),
            "rank_ci95_low": b.get("rank_ci95_low", ""),
            "rank_ci95_high": b.get("rank_ci95_high", ""),
            "bootstrap_first_pct": b.get("bootstrap_first_pct", ""),
            "bootstrap_top3_pct": b.get("bootstrap_top3_pct", ""),
        }
        rows.append(row)
    return rows, raw_move_acpl, raw_game_acpl, mv_ranks, gw_ranks


def run_all_metrics():
    log_progress("Starting move export, correction decomposition, rankings, and sensitivity analyses.")
    enriched, export_rows, pos_map = load_evaluated_moves()
    write_csv_rows(PROJECT_DIR / "move_evaluations.csv", export_rows)

    all_games_by_player = collections.defaultdict(set)
    game_info_map = {}
    conn = open_state_db(readonly=True)
    for gid, ev_id, yr, rnd, wk, bk, res in conn.execute(
        "SELECT DISTINCT game_id, event_id, year, round_label, white_key, black_key, result FROM moves"
    ):
        all_games_by_player[wk].add(gid)
        all_games_by_player[bk].add(gid)
        game_info_map[gid] = (ev_id, yr, rnd, wk, bk, res)
    conn.close()

    primary_moves = [r for r in enriched if r["ply"] >= 29 and r["in_200_mask"] == 1]
    chal_keys = list(CHALLENGERS.keys())
    champ_keys = list(CHAMPIONS.keys())
    champ_meta = {
        k: {
            "player_id": v[0].lower().replace(" ", "-").replace("é", "e").replace("ú", "u"),
            "full_name": v[0],
            "challenger_type": "world_champion_comparator",
            "is_match_challenger": 1,
            "era": v[2],
        }
        for k, v in CHAMPIONS.items()
    }

    boot_chal = event_stratified_bootstrap(chal_keys, primary_moves, loss_field="loss_cp", n_boot=10000, seed=190026)
    wg_boot_chal = whole_game_bootstrap_ci(chal_keys, set(game_info_map.keys()), primary_moves, loss_field="loss_cp", n_boot=10000, seed=190026)

    chal_rows, chal_mv_raw, chal_gw_raw, chal_mv_ranks, chal_gw_ranks = compute_player_metrics(
        chal_keys, CHALLENGERS, all_games_by_player, primary_moves, loss_field="loss_cp", boot_info=boot_chal
    )
    for r in chal_rows:
        pk = r["ledger_key"]
        wlo, whi, _ = wg_boot_chal[pk]
        r["whole_game_ci95_low"] = wlo
        r["whole_game_ci95_high"] = whi

    write_csv_rows(PROJECT_DIR / "challenger_rankings.csv", chal_rows)
    write_csv_rows(PROJECT_DIR / "move_weighted_rankings.csv", chal_rows)
    gw_sorted_rows = sorted(chal_rows, key=lambda r: (chal_gw_raw[r["ledger_key"]], r["ledger_key"]))
    write_csv_rows(PROJECT_DIR / "game_weighted_rankings.csv", gw_sorted_rows)

    # Game summaries (one row per player-game across all qualifying games with ply >= 29, in_200_mask == 1)
    by_game_player = collections.defaultdict(list)
    for r in primary_moves:
        by_game_player[(r["game_id"], r["mover_key"])].append(r)

    max_ply_by_game = collections.Counter()
    for r in enriched:
        if r["ply"] > max_ply_by_game[r["game_id"]]:
            max_ply_by_game[r["game_id"]] = r["ply"]

    game_summary_rows = []
    for (gid, pk), ms in sorted(by_game_player.items()):
        ev_id, yr, rnd, wk, bk, res = game_info_map[gid]
        _, ev_fmt = event_descriptor(ev_id)
        color = "white" if pk == wk else "black"
        opp_key = bk if pk == wk else wk
        if res == "1/2-1/2":
            p_score = 0.5
        elif (res == "1-0" and color == "white") or (res == "0-1" and color == "black"):
            p_score = 1.0
        else:
            p_score = 0.0
        losses = [x["loss_cp"] for x in ms]
        leg_losses = [x["legacy_loss_cp"] for x in ms]
        unadj_losses = [x["unadjusted_loss_cp"] for x in ms]
        matches = sum(x["best_match"] for x in ms)
        game_summary_rows.append({
            "game_id": gid,
            "event_id": ev_id,
            "year": yr,
            "event_format": ev_fmt,
            "round": rnd,
            "player_key": pk,
            "player_name": canonical_player_name(pk),
            "is_challenger": int(pk in CHALLENGERS),
            "opponent_key": opp_key,
            "opponent_name": canonical_player_name(opp_key),
            "color": color,
            "result": res,
            "player_points": p_score,
            "total_game_plies": max_ply_by_game[gid],
            "analyzed_moves": len(losses),
            "total_loss_cp": sum(losses),
            "game_acpl": r6(sum(losses) / len(losses)),
            "unadjusted_exact_game_acpl": r6(sum(unadj_losses) / len(unadj_losses)),
            "legacy_bounded_game_acpl": r6(sum(leg_losses) / len(leg_losses)),
            "median_cpl": r6(statistics.median(losses)),
            "max_cpl": max(losses),
            "best_move_matches": matches,
            "best_move_match_pct": r6(100.0 * matches / len(losses)),
            "inaccuracies_50_99": sum(1 for l in losses if 50 <= l < 100),
            "major_mistakes_100_199": sum(1 for l in losses if 100 <= l < 200),
            "blunders_ge_200": sum(1 for l in losses if l >= 200),
        })
    write_csv_rows(PROJECT_DIR / "game_summaries.csv", game_summary_rows)

    # Match / Championship Event Performance (each challenger appearance in each WCC event)
    moves_by_event_player = collections.defaultdict(list)
    for r in primary_moves:
        moves_by_event_player[(r["event_id"], r["mover_key"])].append(r)

    games_by_event = collections.defaultdict(list)
    for gid, info in sorted(game_info_map.items()):
        games_by_event[info[0]].append((gid, *info[1:]))

    match_perf_raw = []
    for pk, meta in CHALLENGERS.items():
        for ev_id in meta["events"]:
            ev_name, ev_fmt = event_descriptor(ev_id)
            ev_games = [g for g in games_by_event[ev_id] if pk in (g[3], g[4])]
            wins = draws = losses_g = 0
            opp_keys = set()
            for gid, yr, rnd, wk, bk, res in ev_games:
                opp_keys.add(bk if pk == wk else wk)
                if res == "1/2-1/2":
                    draws += 1
                elif (res == "1-0" and pk == wk) or (res == "0-1" and pk == bk):
                    wins += 1
                else:
                    losses_g += 1

            ms = moves_by_event_player[(ev_id, pk)]
            l_vals = [x["loss_cp"] for x in ms]
            leg_vals = [x["legacy_loss_cp"] for x in ms]
            n_m = len(l_vals)
            mv_acpl = sum(l_vals) / n_m

            by_g = collections.defaultdict(list)
            for x in ms:
                by_g[x["game_id"]].append(x["loss_cp"])
            gw_acpl = sum(sum(v) / len(v) for v in by_g.values()) / len(by_g)

            w_l = [x["loss_cp"] for x in ms if x["color"] == "white"]
            b_l = [x["loss_cp"] for x in ms if x["color"] == "black"]
            rmspl = math.sqrt(sum(l * l for l in l_vals) / n_m)

            if ev_fmt == "match" and len(opp_keys) == 1:
                opp_k = next(iter(opp_keys))
                opp_name = canonical_player_name(opp_k)
                opp_ms = moves_by_event_player[(ev_id, opp_k)]
                opp_acpl_val = sum(x["loss_cp"] for x in opp_ms) / len(opp_ms)
                opp_acpl = r6(opp_acpl_val)
                diff_vs_champ = r6(mv_acpl - opp_acpl_val)
                outperformed_champ = int(mv_acpl < opp_acpl_val)
            else:
                opp_name = "Multi-player Championship Tournament Field"
                opp_acpl = ""
                diff_vs_champ = ""
                outperformed_champ = ""

            match_perf_raw.append({
                "event_id": ev_id,
                "year": int(ev_id[:4]),
                "event_name": ev_name,
                "event_format": ev_fmt,
                "challenger_name": meta["full_name"],
                "ledger_key": pk,
                "opponent_name": opp_name,
                "classical_games": len(ev_games),
                "qualifying_games": len(by_g),
                "wins": wins,
                "draws": draws,
                "losses": losses_g,
                "points": wins + 0.5 * draws,
                "analyzed_moves": n_m,
                "total_loss_cp": sum(l_vals),
                "move_weighted_acpl_raw": mv_acpl,
                "move_weighted_acpl": r6(mv_acpl),
                "game_weighted_acpl": r6(gw_acpl),
                "legacy_bounded_acpl": r6(sum(leg_vals) / n_m),
                "median_cpl": r6(statistics.median(l_vals)),
                "sd_cpl": r6(statistics.pstdev(l_vals)),
                "rmspl": r6(rmspl),
                "major_mistakes_per_100": r6(100.0 * sum(1 for l in l_vals if 100 <= l < 200) / n_m),
                "blunders_per_100": r6(100.0 * sum(1 for l in l_vals if l >= 200) / n_m),
                "best_move_match_pct": r6(100.0 * sum(x["best_match"] for x in ms) / n_m),
                "white_acpl": r6(sum(w_l) / len(w_l)) if w_l else "",
                "black_acpl": r6(sum(b_l) / len(b_l)) if b_l else "",
                "max_cpl": max(l_vals),
                "champion_opponent_acpl": opp_acpl,
                "challenger_minus_champion_acpl": diff_vs_champ,
                "challenger_more_accurate_than_champion": outperformed_champ,
            })

    match_perf_sorted = sorted(match_perf_raw, key=lambda r: (r["move_weighted_acpl_raw"], r["event_id"], r["ledger_key"]))
    match_perf_rows = []
    for idx, r in enumerate(match_perf_sorted, 1):
        out_r = {"performance_rank": idx}
        for k, v in r.items():
            if k != "move_weighted_acpl_raw":
                out_r[k] = v
        match_perf_rows.append(out_r)
    write_csv_rows(PROJECT_DIR / "match_performance.csv", match_perf_rows)

    # Evaluation Corrections Decomposition (Section 5.A & 5.B impact across all 23 Challengers & 19 Champions)
    def build_correction_rows(keys_list, cohort_label):
        sub_moves = [r for r in primary_moves if r["mover_key"] in set(keys_list)]
        by_p = collections.defaultdict(list)
        for r in sub_moves:
            by_p[r["mover_key"]].append(r)

        leg_acpl = {k: sum(x["legacy_loss_cp"] for x in by_p[k]) / len(by_p[k]) for k in keys_list}
        leg_bm0_acpl = {k: sum(x["legacy_bestmove_zeroed_loss_cp"] for x in by_p[k]) / len(by_p[k]) for k in keys_list}
        ex_unadj_acpl = {k: sum(x["unadjusted_loss_cp"] for x in by_p[k]) / len(by_p[k]) for k in keys_list}
        prim_acpl = {k: sum(x["loss_cp"] for x in by_p[k]) / len(by_p[k]) for k in keys_list}

        rk_leg = competition_ranks(leg_acpl)
        rk_leg_bm0 = competition_ranks(leg_bm0_acpl)
        rk_ex_unadj = competition_ranks(ex_unadj_acpl)
        rk_prim = competition_ranks(prim_acpl)

        c_rows = []
        for k in sorted(keys_list, key=lambda x: (prim_acpl[x], x)):
            ms = by_p[k]
            n_m = len(ms)
            bounded_bef = sum(1 for x in ms if x["final_before_bound"] != "exact")
            bounded_aft = sum(1 for x in ms if x["final_after_bound"] != "exact")
            bounded_either = sum(
                1 for x in ms if x["final_before_bound"] != "exact" or x["final_after_bound"] != "exact"
            )
            pv_shifts = sum(x["pv_changed_on_bound"] for x in ms)
            ex_matches = sum(x["best_match"] for x in ms)
            ex_bm_pos_loss = [x["unadjusted_loss_cp"] for x in ms if x["best_match"] == 1 and x["unadjusted_loss_cp"] > 0]
            leg_bm_pos_loss = [x["legacy_loss_cp"] for x in ms if x["final_best_match"] == 1 and x["legacy_loss_cp"] > 0]

            c_rows.append({
                "cohort": cohort_label,
                "player_name": canonical_player_name(k),
                "ledger_key": k,
                "analyzed_moves": n_m,
                "legacy_bounded_rank": rk_leg[k],
                "legacy_bounded_acpl": r6(leg_acpl[k]),
                "issue5a_only_rank": rk_leg_bm0[k],
                "issue5a_only_acpl": r6(leg_bm0_acpl[k]),
                "issue5b_only_exact_unadjusted_rank": rk_ex_unadj[k],
                "issue5b_only_exact_unadjusted_acpl": r6(ex_unadj_acpl[k]),
                "corrected_primary_rank": rk_prim[k],
                "corrected_primary_acpl": r6(prim_acpl[k]),
                "acpl_change_bound_fix_only": r6(ex_unadj_acpl[k] - leg_acpl[k]),
                "acpl_change_bestmove_fix_after_bound": r6(prim_acpl[k] - ex_unadj_acpl[k]),
                "total_acpl_change_vs_legacy": r6(prim_acpl[k] - leg_acpl[k]),
                "rank_gain_bound_fix_only": rk_leg[k] - rk_ex_unadj[k],
                "rank_gain_bestmove_fix_after_bound": rk_ex_unadj[k] - rk_prim[k],
                "total_rank_gain_vs_legacy": rk_leg[k] - rk_prim[k],
                "bounded_before_moves": bounded_bef,
                "bounded_after_moves": bounded_aft,
                "bounded_before_or_after_moves": bounded_either,
                "bounded_before_or_after_pct": r6(100.0 * bounded_either / n_m),
                "pv_changed_on_bound_moves": pv_shifts,
                "legacy_bestmove_positive_loss_moves": len(leg_bm_pos_loss),
                "legacy_bestmove_positive_loss_pct": r6(100.0 * len(leg_bm_pos_loss) / n_m),
                "exact_best_matches": ex_matches,
                "exact_bestmove_positive_loss_moves": len(ex_bm_pos_loss),
                "exact_bestmove_positive_loss_pct_of_moves": r6(100.0 * len(ex_bm_pos_loss) / n_m),
                "exact_bestmove_positive_loss_pct_of_matches": r6(100.0 * len(ex_bm_pos_loss) / max(1, ex_matches)),
                "artificial_bestmove_loss_removed_cp": sum(ex_bm_pos_loss),
            })
        return c_rows, prim_acpl, rk_prim, leg_acpl, rk_leg

    corr_chal_rows, _, _, _, _ = build_correction_rows(chal_keys, "challenger")
    corr_champ_rows, _, _, _, _ = build_correction_rows(champ_keys, "champion")
    write_csv_rows(PROJECT_DIR / "evaluation_corrections.csv", corr_chal_rows + corr_champ_rows)

    # Corrected 19-Champion comparator table for apples-to-apples Section 12.8 analysis
    boot_champ = event_stratified_bootstrap(champ_keys, primary_moves, loss_field="loss_cp", n_boot=10000, seed=190026)
    champ_rows, champ_mv_raw, _, champ_mv_ranks, _ = compute_player_metrics(
        champ_keys, champ_meta, all_games_by_player, primary_moves, loss_field="loss_cp", boot_info=boot_champ
    )

    # Sensitivity Analyses across 15 methodological variants (Section 9)
    def eval_variant(variant_id, description, subset_keys, rec_filter, custom_loss_fn):
        by_p = collections.defaultdict(list)
        by_p_games = collections.defaultdict(set)
        for r in enriched:
            pk = r["mover_key"]
            if pk not in subset_keys:
                continue
            if not rec_filter(r):
                continue
            val = custom_loss_fn(r)
            by_p[pk].append(val)
            by_p_games[pk].add(r["game_id"])

        valid_keys = [k for k in subset_keys if len(by_p[k]) > 0]
        means = {k: sum(by_p[k]) / len(by_p[k]) for k in valid_keys}
        ranks = competition_ranks(means)
        base_sub_means = {k: chal_mv_raw[k] for k in valid_keys}
        base_sub_ranks = competition_ranks(base_sub_means)
        rho = spearman_corr(base_sub_ranks, ranks, valid_keys)

        out = []
        for k in sorted(valid_keys, key=lambda x: (means[x], x)):
            out.append({
                "scenario_id": variant_id,
                "scenario_description": description,
                "cohort_size": len(valid_keys),
                "spearman_vs_primary_on_cohort": rho,
                "player_name": canonical_player_name(k),
                "ledger_key": k,
                "primary_rank_on_cohort": base_sub_ranks[k],
                "scenario_rank": ranks[k],
                "rank_shift_vs_primary": base_sub_ranks[k] - ranks[k],
                "primary_acpl": r6(chal_mv_raw[k]),
                "scenario_acpl": r6(means[k]),
                "acpl_delta_vs_primary": r6(means[k] - chal_mv_raw[k]),
                "qualifying_games": len(by_p_games[k]),
                "analyzed_moves": len(by_p[k]),
            })
        return out

    def loss_with_cap(r, cap_val):
        bc = clip_white_score(r["before_raw_white_cp"], r["before_white_mate"], r["before_terminal_type"], cap=cap_val)
        ac = clip_white_score(r["after_raw_white_cp"], r["after_white_mate"], r["after_terminal_type"], cap=cap_val)
        _, _, adj, _ = compute_cpl(r["ply"], bc, ac, r["uci"], r["best_uci"], zero_on_best_move=True)
        return adj

    h2h_keys = {k for k, m in CHALLENGERS.items() if m["is_match_challenger"] == 1}
    all_chal_set = set(chal_keys)

    sens_rows = []
    sens_rows.extend(eval_variant(
        "01_primary_baseline",
        "Primary: All 23 WCC contenders, ply>=29, cap<=200, +-1000 cp clip, exact unbounded SF19 + best-move 0 loss",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: r["loss_cp"],
    ))

    # Game-weighted variant
    gw_rho = spearman_corr(chal_mv_ranks, chal_gw_ranks, chal_keys)
    for r in gw_sorted_rows:
        pk = r["ledger_key"]
        sens_rows.append({
            "scenario_id": "02_game_weighted_acpl",
            "scenario_description": "Equal game-weighted ACPL across qualifying games (ply>=29, cap<=200)",
            "cohort_size": len(chal_keys),
            "spearman_vs_primary_on_cohort": gw_rho,
            "player_name": r["challenger_name"],
            "ledger_key": pk,
            "primary_rank_on_cohort": chal_mv_ranks[pk],
            "scenario_rank": chal_gw_ranks[pk],
            "rank_shift_vs_primary": chal_mv_ranks[pk] - chal_gw_ranks[pk],
            "primary_acpl": r["move_weighted_acpl"],
            "scenario_acpl": r["game_weighted_acpl"],
            "acpl_delta_vs_primary": r["game_minus_move_acpl"],
            "qualifying_games": r["qualifying_games"],
            "analyzed_moves": r["analyzed_moves"],
        })

    sens_rows.extend(eval_variant(
        "03_h2h_matches_only_17",
        "Head-to-head title matches only (17 match challengers, excluding 1948 and 2007 tournaments)",
        h2h_keys,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1 and r["event_id"] not in ("1948", "2007"),
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "04_opening_cutoff_ply3",
        "Exclude first 1 full move only (ply>=3, White move 2+, cap<=200)",
        all_chal_set,
        lambda r: r["ply"] >= 3 and r["in_200_mask"] == 1,
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "05_opening_cutoff_ply21",
        "Exclude first 10 full moves (ply>=21, White move 11+, cap<=200)",
        all_chal_set,
        lambda r: r["ply"] >= 21 and r["in_200_mask"] == 1,
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "06_untruncated_full_games",
        "No 200-ply truncation (includes all 93 challenger moves beyond ply 200 in marathon games)",
        all_chal_set,
        lambda r: r["ply"] >= 29,
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "07_clip_500cp",
        "Alternative +-500 cp evaluation and mate clipping threshold",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: loss_with_cap(r, 500),
    ))
    sens_rows.extend(eval_variant(
        "08_clip_1500cp",
        "Alternative +-1500 cp evaluation and mate clipping threshold",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: loss_with_cap(r, 1500),
    ))
    sens_rows.extend(eval_variant(
        "09_clip_2000cp",
        "Alternative +-2000 cp evaluation and mate clipping threshold",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: loss_with_cap(r, 2000),
    ))
    sens_rows.extend(eval_variant(
        "10_competitive_positions_le300cp",
        "Undecided / competitive positions only (|before_raw_cp| <= 300 cp, non-mate)",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1 and r["before_white_mate"] is None and r["before_raw_white_cp"] is not None and abs(r["before_raw_white_cp"]) <= 300,
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "11_exclude_forced_moves",
        "Exclude forced single-legal-move replies (forced == 0)",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1 and r["forced"] == 0,
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "12_white_pieces_only",
        "White pieces only (ply>=29, odd plies)",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1 and r["color"] == "white",
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "13_black_pieces_only",
        "Black pieces only (ply>=30, even plies)",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1 and r["color"] == "black",
        lambda r: r["loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "14_issue5b_only_unadjusted_exact",
        "Exact unbounded SF19 evaluations WITHOUT best-move zero-loss adjustment",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: r["unadjusted_loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "15_uncorrected_legacy_bounded",
        "Original uncorrected bounded SF19 evaluations (exact 19-champion Experiment F method)",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: r["legacy_loss_cp"],
    ))
    sens_rows.extend(eval_variant(
        "16_final_100k_bestmove_matching",
        "Exact unbounded SF19 scores paired with final 100k-node UCI bestmove for zero-loss check",
        all_chal_set,
        lambda r: r["ply"] >= 29 and r["in_200_mask"] == 1,
        lambda r: 0 if r["final_best_match"] == 1 else r["unadjusted_loss_cp"],
    ))
    write_csv_rows(PROJECT_DIR / "sensitivity_analysis.csv", sens_rows)

    # Pairwise adjacent gaps for top rankings & Remotion JSON package
    ordered_chal_keys = [r["ledger_key"] for r in chal_rows]
    adjacent_gaps = []
    for idx in range(len(ordered_chal_keys) - 1):
        p1, p2 = ordered_chal_keys[idx], ordered_chal_keys[idx + 1]
        diff_vec = boot_chal[p2]["boot_acpl_vec"] - boot_chal[p1]["boot_acpl_vec"]
        d_lo, d_hi = empirical_ci95(diff_vec)
        adjacent_gaps.append({
            "higher_rank": idx + 1,
            "first_challenger": canonical_player_name(p1),
            "second_challenger": canonical_player_name(p2),
            "gap_cp": r6(chal_mv_raw[p2] - chal_mv_raw[p1]),
            "ci95_low": d_lo,
            "ci95_high": d_hi,
            "ci95_includes_zero": bool(d_lo <= 0.0 <= d_hi),
            "first_lower_bootstrap_pct": r6(100.0 * float(np.mean(diff_vec > 0))),
        })

    # Combined 42-player WCC leaderboard (19 Champions + 23 Challengers under identical corrected SF19 method)
    combined_pool = []
    for r in chal_rows:
        combined_pool.append({
            "player_name": r["challenger_name"],
            "role": "challenger",
            "category": r["challenger_type"],
            "qualifying_games": r["qualifying_games"],
            "analyzed_moves": r["analyzed_moves"],
            "move_weighted_acpl": r["move_weighted_acpl"],
            "acpl_raw": chal_mv_raw[r["ledger_key"]],
            "best_move_match_pct": r["best_move_match_pct"],
            "blunders_per_100": r["blunders_per_100"],
        })
    for r in champ_rows:
        combined_pool.append({
            "player_name": r["challenger_name"],
            "role": "world_champion",
            "category": "classical_world_champion",
            "qualifying_games": r["qualifying_games"],
            "analyzed_moves": r["analyzed_moves"],
            "move_weighted_acpl": r["move_weighted_acpl"],
            "acpl_raw": champ_mv_raw[r["ledger_key"]],
            "best_move_match_pct": r["best_move_match_pct"],
            "blunders_per_100": r["blunders_per_100"],
        })
    combined_pool.sort(key=lambda x: (x["acpl_raw"], x["player_name"]))
    for idx, item in enumerate(combined_pool, 1):
        item["overall_wcc_rank_of_42"] = idx
        del item["acpl_raw"]

    # Global UCI bound statistics across all 79,417 nonterminal positions
    nonterm_pos = [v for v in pos_map.values() if v[1] == "none"]
    bound_tally = collections.Counter(v[14] for v in nonterm_pos)
    pv_shift_total = sum(v[16] for v in nonterm_pos)

    h2h_sub_rankings = [r for r in sens_rows if r["scenario_id"] == "03_h2h_matches_only_17"]

    json_payload = {
        "project_title": "Stockfish Ranked Every World Chess Championship Challenger Who Never Won",
        "generated_utc": "2026-12-15",
        "engine": {
            "name": "Stockfish 19",
            "nnue": "nn-1a298aa575a0.nnue",
            "nodes_per_position": 100000,
            "threads": 1,
            "hash_mib": 8,
            "opening_moves_excluded": 14,
            "first_scored_ply": 29,
            "comparable_max_ply": 200,
            "clipping_cp": 1000,
            "uci_bounds_filtered": True,
            "verified_best_move_zero_loss": True,
        },
        "dataset_overview": {
            "classical_wcc_events": 51,
            "total_classical_games": 1055,
            "challenger_classical_games": 463,
            "challenger_qualifying_games_ply29": 462,
            "eligible_challengers": 23,
            "head_to_head_match_challengers": 17,
            "tournament_only_contenders": 6,
            "excluded_world_champions": 19,
            "challenger_analyzed_moves_ply29_cap200": len([r for r in primary_moves if r["is_challenger"] == 1]),
            "challenger_analyzed_moves_ply29_untruncated": len([r for r in enriched if r["ply"] >= 29 and r["is_challenger"] == 1]),
            "nonterminal_positions_evaluated": len(nonterm_pos),
            "uci_bound_incidence": {
                "exact": bound_tally["exact"],
                "lowerbound": bound_tally["lowerbound"],
                "upperbound": bound_tally["upperbound"],
                "bounded_pct": r6(100.0 * (bound_tally["lowerbound"] + bound_tally["upperbound"]) / len(nonterm_pos)),
                "pv_changed_on_bound": pv_shift_total,
            },
        },
        "primary_move_weighted_rankings": chal_rows,
        "secondary_game_weighted_rankings": gw_sorted_rows,
        "head_to_head_match_only_rankings_17": h2h_sub_rankings,
        "adjacent_rank_gaps": adjacent_gaps,
        "individual_match_performances": match_perf_rows,
        "corrected_world_champions_comparator_19": champ_rows,
        "combined_all_42_wcc_players": combined_pool,
        "evaluation_corrections_challengers": corr_chal_rows,
        "cautions_and_disclosures": [
            "Measures move-level agreement with Stockfish 19 (100,000 nodes) after move 14, not absolute playing strength or historical greatness.",
            "Modern players benefit from decades of accumulated opening, middlegame, and engine-assisted preparation extending past move 14.",
            "Sample sizes span from 10 games (Carl Schlechter, 382 moves) and 14 tournament games (Peter Svidler, 258 moves) to 51 games (Efim Bogoljubow, 1,827 moves).",
            "Fixed centipawn-loss thresholds (100 cp mistake, 200 cp blunder) treat equal-cp drops in dead-drawn, tactical, and already-decided positions identically.",
        ],
    }
    write_json(PROJECT_DIR / "challenger_rankings.json", json_payload)
    log_progress("All move evaluations, rankings, match tables, sensitivity analyses, and Remotion JSON exported.")


if __name__ == "__main__":
    run_all_metrics()
