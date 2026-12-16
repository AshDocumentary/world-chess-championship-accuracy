import random
import unittest

from common import (
    CHALLENGERS,
    CHAMPIONS,
    PROJECT_DIR,
    clip_white_score,
    compute_cpl,
    evaluate_terminal_board,
    open_state_db,
    parse_uci_search_output,
    read_csv_rows,
)
from run_engine import evaluate_single_prefix, run_engine_pass, start_sf19_worker, stop_sf19_worker
import chess


class TestUCIBoundAndScoreParsing(unittest.TestCase):
    def test_exact_white_and_black_perspective(self):
        lines_white = [
            "info depth 15 seldepth 22 multipv 1 score cp 34 nodes 62000 nps 600000 hashfull 30 tbhits 0 time 103 pv e2e4 e7e5",
            "info depth 16 seldepth 24 multipv 1 score cp 41 nodes 100012 nps 610000 hashfull 48 tbhits 0 time 164 pv e2e4 c7c5",
            "bestmove e2e4 ponder c7c5",
        ]
        res_w = parse_uci_search_output(lines_white, "d2d4 d7d5")
        self.assertEqual(res_w["exact_raw_white_cp"], 41)
        self.assertEqual(res_w["final_bound"], "exact")
        self.assertEqual(res_w["exact_best_uci"], "e2e4")
        self.assertEqual(res_w["pv_changed_on_bound"], 0)

        lines_black = [
            "info depth 15 seldepth 22 multipv 1 score cp 41 nodes 100012 nps 610000 hashfull 48 tbhits 0 time 164 pv c7c5 g1f3",
            "bestmove c7c5 ponder g1f3",
        ]
        res_b = parse_uci_search_output(lines_black, "e2e4")
        self.assertEqual(res_b["exact_raw_white_cp"], -41)
        self.assertEqual(res_b["exact_clipped_white_cp"], -41)

    def test_lowerbound_and_upperbound_filtered(self):
        lines_lb = [
            "info depth 15 seldepth 23 multipv 1 score cp -142 nodes 56842 nps 531233 hashfull 45 tbhits 0 time 107 pv f6e8 h2h3",
            "info depth 16 seldepth 25 multipv 1 score cp -110 lowerbound nodes 100055 nps 507893 hashfull 79 tbhits 0 time 197 pv a8a6 e3e4",
            "bestmove a8a6 ponder e3e4",
        ]
        res_lb = parse_uci_search_output(lines_lb, "e2e4 e7e5 g1f3")
        self.assertEqual(res_lb["final_bound"], "lowerbound")
        self.assertEqual(res_lb["final_raw_white_cp"], 110)
        self.assertEqual(res_lb["exact_raw_white_cp"], 142)
        self.assertEqual(res_lb["exact_depth"], 15)
        self.assertEqual(res_lb["exact_best_uci"], "f6e8")
        self.assertEqual(res_lb["final_best_uci"], "a8a6")
        self.assertEqual(res_lb["pv_changed_on_bound"], 1)

        lines_ub = [
            "info depth 16 seldepth 26 multipv 1 score cp 66 nodes 71200 nps 650000 hashfull 50 tbhits 0 time 110 pv g1f3 g8f6",
            "info depth 17 seldepth 28 multipv 1 score cp 52 upperbound nodes 100019 nps 655000 hashfull 72 tbhits 0 time 152 pv g1f3",
            "bestmove g1f3",
        ]
        res_ub = parse_uci_search_output(lines_ub, "d2d4 d7d5")
        self.assertEqual(res_ub["final_bound"], "upperbound")
        self.assertEqual(res_ub["exact_raw_white_cp"], 66)
        self.assertEqual(res_ub["final_raw_white_cp"], 52)
        self.assertEqual(res_ub["exact_best_uci"], "g1f3")
        self.assertEqual(res_ub["pv_changed_on_bound"], 0)

    def test_mate_scores_and_terminal_positions(self):
        lines_mate_b = [
            "info depth 24 seldepth 18 multipv 1 score mate 5 nodes 100010 nps 800000 hashfull 20 tbhits 0 time 125 pv d8h4 g2g3",
            "bestmove d8h4 ponder g2g3",
        ]
        res_mb = parse_uci_search_output(lines_mate_b, "f2f3 e7e5 g2g4")
        self.assertIsNone(res_mb["exact_raw_white_cp"])
        self.assertEqual(res_mb["exact_white_mate"], -5)
        self.assertEqual(res_mb["exact_clipped_white_cp"], -1000)

        b_stale = chess.Board("8/8/8/8/8/5k2/5p2/5K2 w - - 0 1")
        self.assertEqual(evaluate_terminal_board(b_stale), ("stalemate", 0, None, 0))

        b_w_mated = chess.Board("rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3")
        self.assertEqual(evaluate_terminal_board(b_w_mated), ("checkmate_black_wins", None, 0, -1000))
        self.assertEqual(clip_white_score(None, 0, "checkmate_black_wins", cap=500), -500)

        b_b_mated = chess.Board("r1bqkb1r/pppp1Qpp/2n2n2/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4")
        self.assertEqual(evaluate_terminal_board(b_b_mated), ("checkmate_white_wins", None, 0, 1000))
        self.assertEqual(clip_white_score(None, 0, "checkmate_white_wins", cap=1000), 1000)

        with self.assertRaises(ValueError):
            clip_white_score(None, 0, "none", cap=1000)


class TestCPLAndBestMoveCorrection(unittest.TestCase):
    def test_white_and_black_cpl_perspective(self):
        raw_d, unadj, adj, m = compute_cpl(29, 45, -15, "e2e4", "d2d4", zero_on_best_move=True)
        self.assertEqual((raw_d, unadj, adj, m), (60, 60, 60, 0))

        raw_d, unadj, adj, m = compute_cpl(29, 45, 70, "d2d4", "e2e4", zero_on_best_move=True)
        self.assertEqual((raw_d, unadj, adj, m), (-25, 0, 0, 0))

        raw_d, unadj, adj, m = compute_cpl(30, -45, 15, "e7e5", "c7c5", zero_on_best_move=True)
        self.assertEqual((raw_d, unadj, adj, m), (60, 60, 60, 0))

        raw_d, unadj, adj, m = compute_cpl(30, -45, -80, "e7e5", "c7c5", zero_on_best_move=True)
        self.assertEqual((raw_d, unadj, adj, m), (-35, 0, 0, 0))

    def test_verified_best_move_zero_loss(self):
        raw_d, unadj, adj, m = compute_cpl(109, 1000, 804, "g1g2", "g1g2", zero_on_best_move=True)
        self.assertEqual((raw_d, unadj, adj, m), (196, 196, 0, 1))

        raw_d2, unadj2, adj2, m2 = compute_cpl(109, 1000, 804, "g1h1", "g1g2", zero_on_best_move=True)
        self.assertEqual((raw_d2, unadj2, adj2, m2), (196, 196, 196, 0))


class TestDatasetAlignmentAndEligibility(unittest.TestCase):
    def test_eligibility_and_exclusions(self):
        elig = read_csv_rows(PROJECT_DIR / "eligible_challengers.csv")
        excl = read_csv_rows(PROJECT_DIR / "excluded_players.csv")
        self.assertEqual(len(elig), 23)
        elig_names = {r["challenger_name"] for r in elig}
        excl_names = {r["player_name"] for r in excl}
        self.assertTrue(elig_names.isdisjoint(excl_names))
        for must_include in ("Johannes Zukertort", "Sergey Karjakin", "Veselin Topalov", "Viktor Korchnoi", "Fabiano Caruana", "Ian Nepomniachtchi"):
            self.assertIn(must_include, elig_names)
        for must_exclude in ("Mark Taimanov", "Reuben Fine", "Magnus Carlsen", "Vasily Smyslov", "Boris Spassky", "Viswanathan Anand"):
            self.assertIn(must_exclude, excl_names)
            self.assertNotIn(must_exclude, elig_names)
        self.assertEqual(sum(int(r["is_head_to_head_challenger"]) for r in elig), 17)

    def test_database_integrity_and_ply29_alignment(self):
        conn = open_state_db(readonly=True)
        try:
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(conn.execute("SELECT count(DISTINCT game_id) FROM moves").fetchone()[0], 1055)
            self.assertEqual(conn.execute("SELECT count(*) FROM moves WHERE in_200_mask=1").fetchone()[0], 88656)
            self.assertEqual(conn.execute("SELECT count(*) FROM moves").fetchone()[0], 88933)
            self.assertEqual(conn.execute("SELECT count(*) FROM positions WHERE in_200_mask=1").fetchone()[0], 79143)
            self.assertEqual(conn.execute("SELECT count(*) FROM positions").fetchone()[0], 79420)

            bad_color = conn.execute(
                "SELECT count(*) FROM moves WHERE (ply % 2 = 1 AND (color != 'white' OR mover_key != white_key)) "
                "OR (ply % 2 = 0 AND (color != 'black' OR mover_key != black_key))"
            ).fetchone()[0]
            self.assertEqual(bad_color, 0)

            first_qual = conn.execute(
                "SELECT game_id, min(ply) FROM moves WHERE ply >= 29 AND in_200_mask = 1 GROUP BY game_id"
            ).fetchall()
            self.assertEqual(len(first_qual), 1045)
            self.assertTrue(all(min_p == 29 for _, min_p in first_qual))

            term_rows = dict(
                conn.execute(
                    "SELECT p.fen, e.exact_clipped_white_cp FROM evaluations e JOIN positions p ON p.id=e.pos_id WHERE p.terminal_type != 'none'"
                ).fetchall()
            )
            self.assertEqual(len(term_rows), 3)
            self.assertEqual(sorted(term_rows.values()), [-1000, 0, 0])

            sample_moves = conn.execute(
                """
                SELECT m.game_id, m.ply, m.uci, p1.fen, p2.fen, p1.prefix, p2.prefix
                FROM moves m
                JOIN positions p1 ON p1.id = m.before_id
                JOIN positions p2 ON p2.id = m.after_id
                WHERE m.ply >= 29
                ORDER BY m.game_id, m.ply
                """
            ).fetchall()
            rng = random.Random(20261215)
            for gid, ply, uci_str, fen1, fen2, pref1, pref2 in rng.sample(sample_moves, 250):
                self.assertEqual(pref2, pref1 + " " + uci_str)
                b = chess.Board(fen1)
                mv = chess.Move.from_uci(uci_str)
                self.assertIn(mv, b.legal_moves, f"Illegal move {uci_str} at {gid} ply {ply}")
                b.push(mv)
                self.assertEqual(b.fen(), fen2, f"FEN mismatch at {gid} ply {ply}")
        finally:
            conn.close()

    def test_live_sf19_pilot_and_gunsberg_mate_transition(self):
        run_engine_pass(max_workers=2, limit=16)
        conn = open_state_db(readonly=True)
        try:
            done_nonterm = conn.execute(
                "SELECT count(*) FROM evaluations e JOIN positions p ON p.id=e.pos_id WHERE p.terminal_type='none'"
            ).fetchone()[0]
            self.assertGreaterEqual(done_nonterm, 16)

            gunsberg_row = conn.execute(
                """
                SELECT p1.id, p1.prefix, p1.legacy_pos_id, p1.legacy_raw_white_cp, p1.legacy_white_mate,
                       p1.legacy_clipped_white_cp, p1.legacy_depth, p1.legacy_nodes, p1.legacy_best_uci,
                       m.uci
                FROM moves m
                JOIN positions p1 ON p1.id = m.before_id
                WHERE m.game_id = '1890-04' AND m.ply = 109
                """
            ).fetchone()
            self.assertIsNotNone(gunsberg_row)
            proc = start_sf19_worker()
            try:
                ev = evaluate_single_prefix(proc, gunsberg_row[:9])
            finally:
                stop_sf19_worker(proc)
            self.assertEqual(ev[6], "g3g2")
            self.assertEqual(gunsberg_row[9], "g3g2")
            self.assertEqual(ev[6], gunsberg_row[9])
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
