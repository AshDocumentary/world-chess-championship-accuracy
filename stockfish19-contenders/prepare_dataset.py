import collections
import io
import json
import os
import platform
import subprocess as sp
import zipfile

from common import (
    ADDITIONAL_EXCLUDED_PLAYERS,
    CHALLENGERS,
    CHAMPIONS,
    EXCLUDED_CSV,
    EXPECTED_SHA256,
    GAMES_CSV,
    HISTORICAL_ZIP,
    LATEST_RELEASE_JSON,
    PROJECT_DIR,
    SF19_EXE,
    SF19_ZIP,
    STATE_DB_PATH,
    UNIFIED_CHAMPIONS_CSV,
    canonical_player_name,
    clip_white_score,
    evaluate_terminal_board,
    event_descriptor,
    log_progress,
    normalize_pgn_player,
    open_prev_state_db_readonly,
    open_state_db,
    read_csv_rows,
    resolve_event_id,
    sha256_file,
    write_csv_rows,
    write_json,
)

import chess
import chess.pgn


def query_sf19_metadata():
    proc = sp.Popen(
        [str(SF19_EXE)],
        stdin=sp.PIPE,
        stdout=sp.PIPE,
        stderr=sp.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=sp.CREATE_NO_WINDOW,
    )
    def send(cmd):
        proc.stdin.write(cmd + "\n")
        proc.stdin.flush()
    def until(prefix):
        out = []
        for line in proc.stdout:
            s = line.strip()
            out.append(s)
            if s.startswith(prefix):
                return out
        raise RuntimeError("Unexpected EOF from Stockfish 19")
    try:
        send("uci")
        uci_lines = until("uciok")
        send("compiler\nisready")
        comp_lines = until("readyok")
        send("setoption name Threads value 1\nsetoption name Hash value 8\nisready")
        until("readyok")
        send("position startpos\ngo nodes 1000")
        net_lines = until("bestmove")
        send("quit")
        proc.wait(5)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    nnue_lines = [s for s in (uci_lines + net_lines) if "nnue" in s.lower() or "evalfile" in s.lower()]
    return {
        "uci_header": uci_lines[:3],
        "compiler": [s for s in comp_lines if s and s != "readyok"],
        "nnue": nnue_lines,
        "uci_options": [s for s in uci_lines if s.startswith("option ")],
    }


def prepare():
    log_progress("Starting dataset preparation and read-only source verification.")
    actual_hashes = {
        "historical_zip": sha256_file(HISTORICAL_ZIP),
        "games_csv": sha256_file(GAMES_CSV),
        "champion_rankings_unified_csv": sha256_file(UNIFIED_CHAMPIONS_CSV),
        "sf19_zip": sha256_file(SF19_ZIP),
        "sf19_exe": sha256_file(SF19_EXE),
    }
    for key, expected in EXPECTED_SHA256.items():
        if actual_hashes[key] != expected:
            raise AssertionError(f"SHA-256 mismatch for {key}: {actual_hashes[key]} != {expected}")

    games_ledger = {r["id"]: r for r in read_csv_rows(GAMES_CSV)}
    excluded_ledger = {(int(r["year"]), int(r["chapter"])): r["reason"] for r in read_csv_rows(EXCLUDED_CSV)}
    assert len(games_ledger) == 1055
    assert len(excluded_ledger) == 24

    prev_con = open_prev_state_db_readonly()
    prev_pos = {
        prefix: (pid, cp, term)
        for pid, prefix, cp, term in prev_con.execute("SELECT id, prefix, cp, terminal FROM pos")
    }
    prev_ev19 = {
        pid: (raw, mate, cp, depth, nodes, best)
        for pid, raw, mate, cp, depth, nodes, best in prev_con.execute(
            "SELECT id, raw, mate, cp, depth, nodes, best FROM ev WHERE ver=19"
        )
    }
    prev_con.close()
    assert len(prev_pos) == 79143 and len(prev_ev19) == 79143

    conn = open_state_db(readonly=False)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS positions (
            id INTEGER PRIMARY KEY,
            prefix TEXT NOT NULL UNIQUE,
            fen TEXT NOT NULL,
            ply_depth INTEGER NOT NULL,
            side_to_move TEXT NOT NULL,
            terminal_type TEXT NOT NULL,
            in_200_mask INTEGER NOT NULL,
            in_challenger_game INTEGER NOT NULL,
            legacy_pos_id INTEGER,
            legacy_raw_white_cp INTEGER,
            legacy_white_mate INTEGER,
            legacy_clipped_white_cp INTEGER,
            legacy_depth INTEGER,
            legacy_nodes INTEGER,
            legacy_best_uci TEXT
        );
        CREATE TABLE IF NOT EXISTS moves (
            game_id TEXT NOT NULL,
            event_id TEXT NOT NULL,
            year INTEGER NOT NULL,
            round_label TEXT NOT NULL,
            white_key TEXT NOT NULL,
            black_key TEXT NOT NULL,
            result TEXT NOT NULL,
            ply INTEGER NOT NULL,
            fullmove_number INTEGER NOT NULL,
            mover_key TEXT NOT NULL,
            mover_is_challenger INTEGER NOT NULL,
            mover_is_champion INTEGER NOT NULL,
            color TEXT NOT NULL,
            san TEXT NOT NULL,
            uci TEXT NOT NULL,
            forced INTEGER NOT NULL,
            in_200_mask INTEGER NOT NULL,
            before_id INTEGER NOT NULL REFERENCES positions(id),
            after_id INTEGER NOT NULL REFERENCES positions(id),
            PRIMARY KEY (game_id, ply)
        );
        CREATE TABLE IF NOT EXISTS evaluations (
            pos_id INTEGER PRIMARY KEY REFERENCES positions(id),
            exact_raw_white_cp INTEGER,
            exact_white_mate INTEGER,
            exact_clipped_white_cp INTEGER NOT NULL,
            exact_depth INTEGER NOT NULL,
            exact_nodes INTEGER NOT NULL,
            exact_best_uci TEXT,
            final_raw_white_cp INTEGER,
            final_white_mate INTEGER,
            final_clipped_white_cp INTEGER NOT NULL,
            final_depth INTEGER NOT NULL,
            final_nodes INTEGER NOT NULL,
            final_bound TEXT NOT NULL,
            final_best_uci TEXT,
            pv_changed_on_bound INTEGER NOT NULL
        );
        """
    )

    existing_pos_count = conn.execute("SELECT count(*) FROM positions").fetchone()[0]
    existing_moves_count = conn.execute("SELECT count(*) FROM moves").fetchone()[0]

    raw_pgn_aliases = collections.defaultdict(set)
    manifest_rows = []
    pos_index = {}
    pos_rows_to_insert = []
    pos_challenger_flag = {}
    move_rows_to_insert = []
    terminal_evals_to_insert = []

    seen_game_ids = set()
    seen_move_sequences = set()
    observed_excluded = {}

    player_stats = collections.defaultdict(lambda: {
        "events": set(),
        "games_all": set(),
        "games_ply29_cap200": set(),
        "games_ply29_full": set(),
        "moves_ply29_cap200": 0,
        "moves_ply29_full": 0,
    })

    def get_or_register_pos(prefix, board, ply_depth, in_mask, is_chal_game):
        pid = pos_index.get(prefix)
        if pid is not None:
            idx_zero = pid - 1
            if in_mask and pos_rows_to_insert[idx_zero][6] == 0:
                row = list(pos_rows_to_insert[idx_zero])
                row[6] = 1
                pos_rows_to_insert[idx_zero] = tuple(row)
            if is_chal_game and not pos_challenger_flag[pid]:
                pos_challenger_flag[pid] = 1
                row = list(pos_rows_to_insert[idx_zero])
                row[7] = 1
                pos_rows_to_insert[idx_zero] = tuple(row)
            return pid

        pid = len(pos_index) + 1
        pos_index[prefix] = pid
        pos_challenger_flag[pid] = int(is_chal_game)
        term_type, term_raw, term_mate, term_clip = evaluate_terminal_board(board)
        side_str = "white" if board.turn == chess.WHITE else "black"

        leg = prev_pos.get(prefix)
        if leg is not None:
            leg_id = leg[0]
            lev = prev_ev19[leg_id]
            leg_tuple = (leg_id, lev[0], lev[1], lev[2], lev[3], lev[4], lev[5])
        else:
            leg_tuple = (None, None, None, None, None, None, None)

        pos_rows_to_insert.append((
            pid,
            prefix,
            board.fen(),
            ply_depth,
            side_str,
            term_type,
            int(in_mask),
            int(is_chal_game),
            *leg_tuple,
        ))
        if term_type != "none":
            terminal_evals_to_insert.append((
                pid,
                term_raw,
                term_mate,
                term_clip,
                0,
                0,
                None,
                term_raw,
                term_mate,
                term_clip,
                0,
                0,
                f"terminal_{term_type}",
                None,
                0,
            ))
        return pid

    with zipfile.ZipFile(HISTORICAL_ZIP, "r") as zf:
        assert zf.comment.decode("utf-8") == "f7532b3a0a6370fc4451a089e32b686a3b96238a"
        for pgn_name in sorted(n for n in zf.namelist() if n.endswith(".pgn")):
            year = int(pgn_name.split("study_")[1][:4])
            chunks = zf.read(pgn_name).decode("utf-8-sig").split('[Event "')[1:]
            for chap_idx, chunk in enumerate(chunks, 1):
                gid = f"{year}-{chap_idx:02d}"
                pgn_game = chess.pgn.read_game(io.StringIO('[Event "' + chunk))
                assert pgn_game is not None and not pgn_game.errors, f"PGN error in {gid}"
                headers = pgn_game.headers
                w_raw = headers.get("White", "").strip()
                b_raw = headers.get("Black", "").strip()
                w_key = normalize_pgn_player(w_raw) if w_raw else ""
                b_key = normalize_pgn_player(b_raw) if b_raw else ""
                if w_key:
                    raw_pgn_aliases[w_key].add(w_raw)
                if b_key:
                    raw_pgn_aliases[b_key].add(b_raw)

                excl_reason = (
                    "disputed" if year == 1909
                    else "forfeit" if (year, chap_idx) in ((1972, 2), (2006, 5))
                    else "rapid" if chap_idx > {2006: 12, 2012: 12, 2023: 14}.get(year, 999)
                    else None
                )
                event_id = resolve_event_id(gid, year) if excl_reason != "disputed" else "1909"
                ev_name, ev_format = (
                    ("1909 Paris Exhibition Match: Lasker vs. Janowski (Excluded)", "exhibition")
                    if event_id == "1909"
                    else event_descriptor(event_id)
                )

                if excl_reason is not None:
                    observed_excluded[(year, chap_idx)] = excl_reason
                    raw_moves = list(pgn_game.mainline_moves())
                    manifest_rows.append({
                        "game_id": gid,
                        "event_id": event_id,
                        "event_name": ev_name,
                        "event_format": ev_format,
                        "year": year,
                        "pgn_chapter": chap_idx,
                        "round_header": headers.get("Round", ""),
                        "white_raw": w_raw,
                        "black_raw": b_raw,
                        "white_key": w_key,
                        "black_key": b_key,
                        "white_name": canonical_player_name(w_key) if w_key in CHALLENGERS or w_key in CHAMPIONS else w_raw,
                        "black_name": canonical_player_name(b_key) if b_key in CHALLENGERS or b_key in CHAMPIONS else b_raw,
                        "white_is_challenger": int(w_key in CHALLENGERS),
                        "black_is_challenger": int(b_key in CHALLENGERS),
                        "has_challenger": int(w_key in CHALLENGERS or b_key in CHALLENGERS),
                        "result": headers.get("Result", ""),
                        "status": f"excluded_{excl_reason}",
                        "total_plies": len(raw_moves),
                        "cap200_end_ply": 0,
                        "qualifying_moves_both_cap200": 0,
                        "qualifying_challenger_moves_cap200": 0,
                        "qualifying_challenger_moves_full": 0,
                        "source_url": "",
                    })
                    continue

                g_row = games_ledger[gid]
                assert gid not in seen_game_ids
                seen_game_ids.add(gid)
                assert (w_key, b_key, headers["Result"], headers["Round"]) == (
                    g_row["white"],
                    g_row["black"],
                    g_row["result"],
                    g_row["round"],
                ), f"Header mismatch on {gid}"
                assert (w_key in CHALLENGERS) != (w_key in CHAMPIONS), f"Unclassified White player {w_key}"
                assert (b_key in CHALLENGERS) != (b_key in CHAMPIONS), f"Unclassified Black player {b_key}"

                has_chal = int(w_key in CHALLENGERS or b_key in CHALLENGERS)
                board = chess.Board()
                san_tokens = g_row["san"].split()
                main_moves = list(pgn_game.mainline_moves())
                total_plies = len(main_moves)
                assert total_plies == len(san_tokens) == int(g_row["plies"]), f"Ply count mismatch on {gid}"

                mask_end = min(200, total_plies) - int(gid in ("1929-08", "2024-07", "2024-09"))
                assert mask_end == int(g_row["used"]) + 2, f"Mask end mismatch on {gid}"

                for pk in (w_key, b_key):
                    player_stats[pk]["events"].add(event_id)
                    player_stats[pk]["games_all"].add(gid)

                uci_seq = []
                prev_pos_id = None
                q_both_cap = 0
                q_chal_cap = 0
                q_chal_full = 0

                for ply, mv in enumerate(main_moves, 1):
                    expected_san = san_tokens[ply - 1]
                    assert board.parse_san(expected_san) == mv, f"Illegal/mismatched SAN at {gid} ply {ply}"
                    is_forced = int(ply >= 3 and board.legal_moves.count() == 1)
                    mover_key = w_key if (ply % 2 == 1) else b_key
                    color_str = "white" if (ply % 2 == 1) else "black"
                    fullmove_num = board.fullmove_number
                    assert fullmove_num == (ply + 1) // 2

                    board.push(mv)
                    uci_str = mv.uci()
                    uci_seq.append(uci_str)

                    if ply < 2:
                        continue

                    in_mask = int(ply <= mask_end)
                    prefix = " ".join(uci_seq)
                    cur_pos_id = get_or_register_pos(prefix, board, ply, in_mask, has_chal)

                    if ply >= 3:
                        assert prev_pos_id is not None
                        is_chal_mover = int(mover_key in CHALLENGERS)
                        is_champ_mover = int(mover_key in CHAMPIONS)
                        move_rows_to_insert.append((
                            gid,
                            event_id,
                            year,
                            g_row["round"],
                            w_key,
                            b_key,
                            g_row["result"],
                            ply,
                            fullmove_num,
                            mover_key,
                            is_chal_mover,
                            is_champ_mover,
                            color_str,
                            expected_san,
                            uci_str,
                            is_forced,
                            in_mask,
                            prev_pos_id,
                            cur_pos_id,
                        ))
                        if ply >= 29:
                            player_stats[mover_key]["games_ply29_full"].add(gid)
                            player_stats[mover_key]["moves_ply29_full"] += 1
                            if is_chal_mover:
                                q_chal_full += 1
                            if in_mask:
                                q_both_cap += 1
                                player_stats[mover_key]["games_ply29_cap200"].add(gid)
                                player_stats[mover_key]["moves_ply29_cap200"] += 1
                                if is_chal_mover:
                                    q_chal_cap += 1

                    prev_pos_id = cur_pos_id

                seq_tuple = tuple(uci_seq)
                assert seq_tuple not in seen_move_sequences, f"Duplicate move sequence {gid}"
                seen_move_sequences.add(seq_tuple)

                status = "included_qualifying_ply29" if total_plies >= 29 else "included_short_lt29"
                manifest_rows.append({
                    "game_id": gid,
                    "event_id": event_id,
                    "event_name": ev_name,
                    "event_format": ev_format,
                    "year": year,
                    "pgn_chapter": chap_idx,
                    "round_header": g_row["round"],
                    "white_raw": w_raw,
                    "black_raw": b_raw,
                    "white_key": w_key,
                    "black_key": b_key,
                    "white_name": canonical_player_name(w_key),
                    "black_name": canonical_player_name(b_key),
                    "white_is_challenger": int(w_key in CHALLENGERS),
                    "black_is_challenger": int(b_key in CHALLENGERS),
                    "has_challenger": has_chal,
                    "result": g_row["result"],
                    "status": status,
                    "total_plies": total_plies,
                    "cap200_end_ply": mask_end,
                    "qualifying_moves_both_cap200": q_both_cap,
                    "qualifying_challenger_moves_cap200": q_chal_cap,
                    "qualifying_challenger_moves_full": q_chal_full,
                    "source_url": g_row["source"],
                })

    assert seen_game_ids == set(games_ledger)
    assert observed_excluded == excluded_ledger

    in_mask_pos_count = sum(1 for r in pos_rows_to_insert if r[6] == 1)
    in_mask_move_count = sum(1 for r in move_rows_to_insert if r[16] == 1)
    assert in_mask_pos_count == 79143, f"Expected 79143 in-mask prefixes, got {in_mask_pos_count}"
    assert in_mask_move_count == 88656, f"Expected 88656 in-mask moves, got {in_mask_move_count}"

    if existing_pos_count == 0 and existing_moves_count == 0:
        with conn:
            conn.executemany(
                "INSERT INTO positions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                pos_rows_to_insert,
            )
            conn.executemany(
                "INSERT INTO moves VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                move_rows_to_insert,
            )
            conn.executemany(
                "INSERT OR IGNORE INTO evaluations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                terminal_evals_to_insert,
            )
    else:
        assert existing_pos_count == len(pos_rows_to_insert)
        assert existing_moves_count == len(move_rows_to_insert)

    eligible_rows = []
    for key, meta in CHALLENGERS.items():
        st = player_stats[key]
        assert sorted(st["events"]) == sorted(meta["events"]), f"Events mismatch for {key}: {st['events']} vs {meta['events']}"
        eligible_rows.append({
            "player_id": meta["player_id"],
            "challenger_name": meta["full_name"],
            "ledger_key": key,
            "raw_pgn_aliases": " | ".join(sorted(raw_pgn_aliases[key])),
            "challenger_type": meta["challenger_type"],
            "is_head_to_head_challenger": meta["is_match_challenger"],
            "era": meta["era"],
            "championship_events": ", ".join(meta["events"]),
            "total_events": len(meta["events"]),
            "total_classical_games": len(st["games_all"]),
            "qualifying_games_ply29": len(st["games_ply29_cap200"]),
            "analyzed_moves_ply29_cap200": st["moves_ply29_cap200"],
            "analyzed_moves_ply29_untruncated": st["moves_ply29_full"],
            "small_sample_flag": int(len(st["games_ply29_cap200"]) < 15 or st["moves_ply29_cap200"] < 400),
            "historical_notes": meta["notes"],
        })
    write_csv_rows(PROJECT_DIR / "eligible_challengers.csv", eligible_rows)

    excluded_rows = []
    for key, (full_name, champ_num, reign, note) in CHAMPIONS.items():
        st = player_stats[key]
        excluded_rows.append({
            "player_name": full_name,
            "ledger_key": key,
            "exclusion_category": "Recognized Classical World Champion",
            "relevant_years": reign,
            "classical_wcc_games_in_archive": len(st["games_all"]),
            "exclusion_reason": f"Classical World Champion #{champ_num} ({reign}). {note}",
        })
    for full_name, cat, yrs, reason in ADDITIONAL_EXCLUDED_PLAYERS:
        excluded_rows.append({
            "player_name": full_name,
            "ledger_key": "",
            "exclusion_category": cat,
            "relevant_years": yrs,
            "classical_wcc_games_in_archive": 0,
            "exclusion_reason": reason,
        })
    write_csv_rows(PROJECT_DIR / "excluded_players.csv", excluded_rows)
    write_csv_rows(PROJECT_DIR / "game_manifest.csv", manifest_rows)

    sf_meta = query_sf19_metadata()
    release_meta = json_load_path(LATEST_RELEASE_JSON)
    total_pos = len(pos_rows_to_insert)
    term_pos = len(terminal_evals_to_insert)
    nonterm_pos = total_pos - term_pos

    config_obj = {
        "project": "Stockfish Ranked Every World Chess Championship Challenger Who Never Won",
        "created_utc": "2026-12-15",
        "approved_scope": "Option C: Full 1,055-game classical WCC archive (Champions + Challengers, untruncated + 200-ply comparable mask)",
        "primary_cohort": "All 23 eligible non-champion classical WCC contenders (with dedicated 17 head-to-head match challenger sub-ranking)",
        "environment": {
            "os": platform.platform(),
            "python_version": platform.python_version(),
            "cpu_reported": platform.processor() or "x86_64",
            "logical_cpus": int(os.cpu_count() or 1),
        },
        "engine": {
            "name": "Stockfish 19",
            "official_release_tag": release_meta["tag_name"],
            "official_release_published_at": release_meta["published_at"],
            "executable_path": str(SF19_EXE),
            "executable_sha256": actual_hashes["sf19_exe"],
            "archive_sha256": actual_hashes["sf19_zip"],
            "nnue_network": "nn-1a298aa575a0.nnue",
            "uci_identity": sf_meta["uci_header"],
            "compiler_info": sf_meta["compiler"],
            "nnue_verification": sf_meta["nnue"],
            "search_parameters": {
                "target_nodes": 100000,
                "threads_per_worker": 1,
                "hash_mib": 8,
                "multipv": 1,
                "ponder": False,
                "tablebases": False,
                "uci_limit_strength": False,
                "skill_level": 20,
                "reset_per_position": "ucinewgame + isready before every unique move prefix",
                "position_command": "position startpos moves <full_uci_move_history>",
            },
        },
        "methodology": {
            "opening_exclusion_full_moves": 14,
            "opening_exclusion_plies": 28,
            "first_analyzed_white_ply": 29,
            "first_analyzed_black_ply": 30,
            "comparable_max_ply_cap": 200,
            "untruncated_sensitivity_included": True,
            "score_orientation": "White centipawns (side-to-move score negated when Black to move)",
            "clipping_bounds_cp": [-1000, 1000],
            "mate_mapping_cp": {"white_mate_positive": 1000, "black_mate_negative": -1000},
            "terminal_handling": {
                "stalemate": 0,
                "checkmate_white_wins": 1000,
                "checkmate_black_wins": -1000,
            },
            "uci_bound_handling": "Filter out UCI aspiration-window lowerbound/upperbound lines; extract last completed exact iteration (score, depth, nodes, pv[0]) while retaining final 100k-node line and bound flag for audit.",
            "best_move_zero_loss_rule": "When played UCI move is verified legal and matches exact_best_uci from the before-move search, centipawn loss is 0 cp; unadjusted adjacent-search CPL retained for sensitivity analysis.",
            "error_thresholds_cp": {
                "inaccuracy_ge_cp": 50,
                "major_mistake_range_cp": [100, 199],
                "major_mistake_or_worse_ge_cp": 100,
                "blunder_ge_cp": 200,
            },
            "bootstrap": {
                "replicates": 10000,
                "seed": 190026,
                "unit": "whole-game resampling across all 1,055 games + stratified/match-aware sensitivity checks",
                "confidence_level": 0.95,
            },
        },
        "dataset_summary": {
            "pgn_files": 51,
            "total_pgn_records": len(manifest_rows),
            "excluded_records": len(observed_excluded),
            "retained_classical_games": len(seen_game_ids),
            "challenger_classical_games": sum(1 for r in manifest_rows if r["status"].startswith("included") and r["has_challenger"] == 1),
            "eligible_challengers_total": len(CHALLENGERS),
            "head_to_head_match_challengers": sum(1 for m in CHALLENGERS.values() if m["is_match_challenger"] == 1),
            "tournament_only_contenders": sum(1 for m in CHALLENGERS.values() if m["is_match_challenger"] == 0),
            "excluded_champions": len(CHAMPIONS),
            "total_unique_prefixes_full": total_pos,
            "total_unique_prefixes_in_200_mask": in_mask_pos_count,
            "terminal_prefixes_no_search_needed": term_pos,
            "nonterminal_prefixes_requiring_sf19": nonterm_pos,
            "total_moves_ply3_full": len(move_rows_to_insert),
            "total_moves_ply3_in_200_mask": in_mask_move_count,
        },
        "source_sha256": actual_hashes,
    }
    write_json(PROJECT_DIR / "analysis_config.json", config_obj)
    conn.close()
    log_progress(
        "Dataset preparation complete:",
        f"games={len(seen_game_ids)}, challengers={len(CHALLENGERS)},",
        f"unique_positions={total_pos} (nonterminal={nonterm_pos}, terminal={term_pos}),",
        f"moves_full={len(move_rows_to_insert)}.",
    )


def json_load_path(path):
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    prepare()
