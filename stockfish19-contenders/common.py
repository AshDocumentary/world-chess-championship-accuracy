from pathlib import Path
import csv
import hashlib
import json
import os
import re
import sqlite3
import sys
import time

PROJECT_DIR = Path(__file__).resolve().parent
PREV_ROOT = Path(os.environ.get("STOCKFISH_CHAMPIONS_DIR", str(PROJECT_DIR.parent / "stockfish-champions")))
SF14_SITE_PACKAGES = PREV_ROOT / "sf14" / "venv" / "Lib" / "site-packages"
if SF14_SITE_PACKAGES.exists() and str(SF14_SITE_PACKAGES) not in sys.path:
    sys.path.append(str(SF14_SITE_PACKAGES))

EVIDENCE_DIR = PREV_ROOT / "research" / "evidence"
UNIFIED_DIR = PREV_ROOT / "unified"
IMPROVED_DIR = PREV_ROOT / "improved"

HISTORICAL_ZIP = EVIDENCE_DIR / "historical.zip"
GAMES_CSV = EVIDENCE_DIR / "games.csv"
EXCLUDED_CSV = EVIDENCE_DIR / "excluded.csv"
UNIFIED_CHAMPIONS_CSV = UNIFIED_DIR / "champion_rankings_unified.csv"
PREV_STATE_DB = IMPROVED_DIR / "state.db"
PREV_MOVE_EVALS_CSV = IMPROVED_DIR / "move_evaluations.csv"
PREV_CHAMPION_F_CSV = IMPROVED_DIR / "rankings_new_stockfish_exclude14.csv"
PREV_ENGINE_CONF_JSON = IMPROVED_DIR / "engine_configuration.json"
LATEST_RELEASE_JSON = IMPROVED_DIR / "latest.json"
SF19_ZIP = IMPROVED_DIR / "sf19.zip"
SF19_EXE = IMPROVED_DIR / "sf19" / "stockfish" / "stockfish-windows-x86-64-universal.exe"

STATE_DB_PATH = PROJECT_DIR / "challengers_state.db"
PROGRESS_LOG_PATH = PROJECT_DIR / "analysis_progress.log"

EXPECTED_SHA256 = {
    "historical_zip": "415af319541549f8c67cc7c148487f2e7249b4e95a14ae7578af9fe84b366fe0",
    "games_csv": "e809cf885d59f66923d0fbee30583ff2cbf18274dc403012ac6518e0833c0c8d",
    "champion_rankings_unified_csv": "f949beb88ac07ab521343a1c257ba4357522cc31ec8794dc9295627634a94614",
    "sf19_zip": "3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7",
    "sf19_exe": "45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0",
}

UCI_MOVE_RE = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")

CHALLENGERS = {
    "Zukertort": {
        "player_id": "johannes-zukertort",
        "full_name": "Johannes Zukertort",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1886"],
        "notes": "Co-contender in the inaugural 1886 World Chess Championship match vs. Wilhelm Steinitz (lost 7.5-12.5).",
    },
    "Chigorin": {
        "player_id": "mikhail-chigorin",
        "full_name": "Mikhail Chigorin",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1889", "1892"],
        "notes": "Two-time challenger vs. Wilhelm Steinitz in Havana (1889: 6.5-10.5; 1892: 10.5-12.5).",
    },
    "Gunsberg": {
        "player_id": "isidor-gunsberg",
        "full_name": "Isidor Gunsberg",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1890"],
        "notes": "Challenger in the 1890-1891 New York World Championship match vs. Wilhelm Steinitz (lost 8.5-10.5).",
    },
    "Marshall": {
        "player_id": "frank-marshall",
        "full_name": "Frank Marshall",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1907"],
        "notes": "Challenger in the 1907 World Championship match vs. Emanuel Lasker (lost 3.5-11.5).",
    },
    "Tarrasch": {
        "player_id": "siegbert-tarrasch",
        "full_name": "Siegbert Tarrasch",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1908"],
        "notes": "Challenger in the 1908 World Championship match vs. Emanuel Lasker (lost 5.5-10.5).",
    },
    "Schlechter": {
        "player_id": "carl-schlechter",
        "full_name": "Carl Schlechter",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1910a"],
        "notes": "Challenger in the Jan-Feb 1910 Vienna/Berlin match vs. Emanuel Lasker (tied 5-5; Lasker retained title).",
    },
    "Janowsky": {
        "player_id": "david-janowski",
        "full_name": "David Janowski",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1886-1910 Pre-WWI Classical",
        "events": ["1910b"],
        "notes": "Challenger in the Nov-Dec 1910 Berlin World Championship match vs. Emanuel Lasker (lost 1.5-9.5). Disputed 1909 Paris exhibition match excluded.",
    },
    "Bogoljubow": {
        "player_id": "efim-bogoljubow",
        "full_name": "Efim Bogoljubow",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1921-1948 Interwar & Title Vacancy",
        "events": ["1929", "1934"],
        "notes": "Two-time challenger vs. Alexander Alekhine (1929: 9.5-15.5; 1934: 10.5-15.5).",
    },
    "Keres": {
        "player_id": "paul-keres",
        "full_name": "Paul Keres",
        "challenger_type": "tournament_contender",
        "is_match_challenger": 0,
        "era": "1921-1948 Interwar & Title Vacancy",
        "events": ["1948"],
        "notes": "Contender in the official 5-player 1948 FIDE World Championship Tournament for the vacant title (tied 3rd-4th, 10.5/20).",
    },
    "Reshevsky": {
        "player_id": "samuel-reshevsky",
        "full_name": "Samuel Reshevsky",
        "challenger_type": "tournament_contender",
        "is_match_challenger": 0,
        "era": "1921-1948 Interwar & Title Vacancy",
        "events": ["1948"],
        "notes": "Contender in the official 5-player 1948 FIDE World Championship Tournament for the vacant title (tied 3rd-4th, 10.5/20).",
    },
    "Bronstein": {
        "player_id": "david-bronstein",
        "full_name": "David Bronstein",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1951-1972 Postwar FIDE Match Era",
        "events": ["1951"],
        "notes": "Challenger in the 1951 Moscow World Championship match vs. Mikhail Botvinnik (tied 12-12; Botvinnik retained title).",
    },
    "Kortschnoj": {
        "player_id": "viktor-korchnoi",
        "full_name": "Viktor Korchnoi",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1978-2004 Classical & Split Era",
        "events": ["1978", "1981"],
        "notes": "Two-time challenger vs. Anatoly Karpov (1978 Baguio: 5-6 in decisive games over 32 games; 1981 Merano: 2-6 over 18 games).",
    },
    "Short": {
        "player_id": "nigel-short",
        "full_name": "Nigel Short",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "1978-2004 Classical & Split Era",
        "events": ["1993"],
        "notes": "Challenger in the 1993 London Classical (PCA) World Championship match vs. Garry Kasparov (lost 7.5-12.5).",
    },
    "Leko": {
        "player_id": "peter-leko",
        "full_name": "Peter Leko",
        "challenger_type": "match_and_tournament_challenger",
        "is_match_challenger": 1,
        "era": "1978-2004 Classical & Split Era",
        "events": ["2004", "2007"],
        "notes": "Challenger in the 2004 Brissago Classical World Championship match vs. Vladimir Kramnik (tied 7-7; Kramnik retained title) and contender in the 2007 Mexico City World Championship Tournament (4th, 7/14).",
    },
    "Topalov": {
        "player_id": "veselin-topalov",
        "full_name": "Veselin Topalov",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2006", "2010"],
        "notes": "Contested the 2006 Elista Reunification match vs. Vladimir Kramnik (6-6 classical across 11 played games; Game 5 forfeit and rapid tiebreak excluded) and the 2010 Sofia World Championship match vs. Viswanathan Anand (lost 5.5-6.5). Held 2005 FIDE split-era title, excluded under the 19-champion classical lineage.",
    },
    "Gelfand": {
        "player_id": "boris-gelfand",
        "full_name": "Boris Gelfand",
        "challenger_type": "match_and_tournament_challenger",
        "is_match_challenger": 1,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2007", "2012"],
        "notes": "Contender in the 2007 Mexico City World Championship Tournament (3rd, 8/14) and challenger in the 2012 Moscow World Championship match vs. Viswanathan Anand (tied 6-6 classical; rapid tiebreak excluded).",
    },
    "Svidler": {
        "player_id": "peter-svidler",
        "full_name": "Peter Svidler",
        "challenger_type": "tournament_contender",
        "is_match_challenger": 0,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2007"],
        "notes": "Contender in the official 8-player 2007 Mexico City World Championship Tournament (5th, 6.5/14).",
    },
    "Morozevich": {
        "player_id": "alexander-morozevich",
        "full_name": "Alexander Morozevich",
        "challenger_type": "tournament_contender",
        "is_match_challenger": 0,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2007"],
        "notes": "Contender in the official 8-player 2007 Mexico City World Championship Tournament (6th, 6/14).",
    },
    "Aronian": {
        "player_id": "levon-aronian",
        "full_name": "Levon Aronian",
        "challenger_type": "tournament_contender",
        "is_match_challenger": 0,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2007"],
        "notes": "Contender in the official 8-player 2007 Mexico City World Championship Tournament (7th, 6/14).",
    },
    "Grischuk": {
        "player_id": "alexander-grischuk",
        "full_name": "Alexander Grischuk",
        "challenger_type": "tournament_contender",
        "is_match_challenger": 0,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2007"],
        "notes": "Contender in the official 8-player 2007 Mexico City World Championship Tournament (8th, 5.5/14; 13 games reach ply>=29).",
    },
    "Karjakin": {
        "player_id": "sergey-karjakin",
        "full_name": "Sergey Karjakin",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2016"],
        "notes": "Challenger in the 2016 New York World Championship match vs. Magnus Carlsen (tied 6-6 classical; rapid tiebreak excluded).",
    },
    "Caruana": {
        "player_id": "fabiano-caruana",
        "full_name": "Fabiano Caruana",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2018"],
        "notes": "Challenger in the 2018 London World Championship match vs. Magnus Carlsen (tied 6-6 across 12 classical draws; rapid tiebreak excluded).",
    },
    "Nepomniachtchi": {
        "player_id": "ian-nepomniachtchi",
        "full_name": "Ian Nepomniachtchi",
        "challenger_type": "match_challenger",
        "is_match_challenger": 1,
        "era": "2006-2026 Unified Modern Era",
        "events": ["2021", "2023"],
        "notes": "Two-time challenger: 2021 Dubai vs. Magnus Carlsen (lost 3.5-7.5) and 2023 Astana vs. Ding Liren (tied 7-7 classical; rapid tiebreak excluded).",
    },
}

CHAMPIONS = {
    "Steinitz": ("Wilhelm Steinitz", 1, "1886-1894", "Became 1st classical World Champion (1886); lost title 1894 and rematch 1896."),
    "Lasker": ("Emanuel Lasker", 2, "1894-1921", "Became 2nd classical World Champion (1894); lost title 1921."),
    "Capablanca": ("José Raúl Capablanca", 3, "1921-1927", "Became 3rd classical World Champion (1921); lost title 1927."),
    "Alekhine": ("Alexander Alekhine", 4, "1927-1935, 1937-1946", "Became 4th classical World Champion (1927, 1937); lost 1935."),
    "Euwe": ("Max Euwe", 5, "1935-1937", "Became 5th classical World Champion (1935); also lost 1937 rematch and competed in 1948 tournament."),
    "Botvinnik": ("Mikhail Botvinnik", 6, "1948-1957, 1958-1960, 1961-1963", "Became 6th classical World Champion (1948, 1958, 1961); lost 1957, 1960, 1963."),
    "Smyslov": ("Vasily Smyslov", 7, "1957-1958", "Eventually became 7th classical World Champion (1957), despite unsuccessful 1948, 1954 (tied), and 1958 bids."),
    "Tal": ("Mikhail Tal", 8, "1960-1961", "Became 8th classical World Champion (1960); lost 1961 return match."),
    "Petrosian": ("Tigran Petrosian", 9, "1963-1969", "Became 9th classical World Champion (1963); lost 1969."),
    "Spassky": ("Boris Spassky", 10, "1969-1972", "Eventually became 10th classical World Champion (1969), despite losing 1966 challenge to Petrosian and 1972 defense to Fischer."),
    "Fischer": ("Bobby Fischer", 11, "1972-1975", "Became 11th classical World Champion (1972); forfeited title in 1975 with 0 games played."),
    "Karpov": ("Anatoly Karpov", 12, "1975-1985", "Became 12th classical World Champion (1975); later unsuccessful as challenger vs. Kasparov in 1986, 1987 (tied), and 1990."),
    "Kasparov": ("Garry Kasparov", 13, "1985-2000", "Became 13th classical World Champion (1985); trailed in unfinished 1984-85 match and lost title in 2000."),
    "Kramnik": ("Vladimir Kramnik", 14, "2000-2007", "Became 14th classical/reunified World Champion (2000, 2006); unsuccessful in 2007 tournament and 2008 rematch."),
    "Anand": ("Viswanathan Anand", 15, "2007-2013", "Eventually became 15th unified classical World Champion (2007), despite losing 1995 PCA challenge to Kasparov and 2013/2014 matches to Carlsen."),
    "Carlsen": ("Magnus Carlsen", 16, "2013-2023", "Became 16th classical World Champion (2013); undefeated in 5 title matches before declining 2023 defense."),
    "Ding": ("Ding Liren", 17, "2023-2024", "Became 17th classical World Champion (2023); lost 2024 defense."),
    "Gukesh": ("Gukesh Dommaraju", 18, "2024-2026", "Became 18th classical World Champion (2024); lost 2026 defense."),
    "Sindarov": ("Javokhir Sindarov", 19, "2026-present", "Became 19th classical World Champion (2026)."),
}

ADDITIONAL_EXCLUDED_PLAYERS = [
    ("Mark Taimanov", "Candidates participant only", "1953, 1971", "Competed in 1953 Zurich Candidates Tournament and lost 1971 Candidates Quarterfinal 0-6 to Bobby Fischer; never competed in a World Championship match or title tournament."),
    ("Reuben Fine", "Withdrew before championship event", "1948", "Invited as 6th participant to the 1948 World Championship Tournament but declined/withdrew prior to Round 1 (0 WCC games played)."),
    ("Jan Timman", "FIDE split-era match only", "1993", "Lost 1993 FIDE split-era title match vs. Anatoly Karpov after losing 1993 Candidates Final to Nigel Short; excluded under classical lineage policy."),
    ("Gata Kamsky", "FIDE split-era match only", "1996", "Lost 1996 Elista FIDE split-era match vs. Anatoly Karpov; lost 1995 PCA Candidates Final to Viswanathan Anand; never played a classical/unified WCC event."),
    ("Alexei Shirov", "Unplayed classical match / FIDE split finalist", "1998, 2000", "Defeated Vladimir Kramnik in 1998 WCC qualifier in Cazorla, but proposed classical match vs. Kasparov collapsed unplayed; lost 2000 FIDE split knockout final to Anand."),
    ("Alexander Khalifman", "FIDE split-era knockout only", "1999", "Won 1999 Las Vegas FIDE split-era knockout championship; excluded under classical lineage policy."),
    ("Vladimir Akopian", "FIDE split-era knockout finalist only", "1999", "Runner-up in 1999 FIDE split-era knockout championship; excluded under classical lineage policy."),
    ("Ruslan Ponomariov", "FIDE split-era knockout only", "2002", "Won 2002 Moscow FIDE split-era knockout championship; planned unification match vs. Kasparov never occurred."),
    ("Vassily Ivanchuk", "FIDE split-era knockout finalist only", "2002", "Runner-up in 2002 FIDE split-era knockout championship; never played a classical/unified WCC event."),
    ("Rustam Kasimdzhanov", "FIDE split-era knockout & San Luis only", "2004, 2005", "Won 2004 Tripoli FIDE split-era knockout and competed in 2005 FIDE San Luis; planned match vs. Kasparov collapsed unplayed."),
    ("Michael Adams", "FIDE split-era finalist & San Luis only", "2004, 2005", "Runner-up in 2004 FIDE split-era knockout and participant in 2005 FIDE San Luis; excluded under classical lineage policy."),
    ("Judit Polgár", "FIDE split-era San Luis only", "2005", "Competed in 2005 FIDE San Luis split-era tournament; did not compete in the unified 2007 WCC Tournament or a classical title match."),
    ("Akiba Rubinstein", "Unplayed pre-WWI challenge / non-participant", "1914", "Negotiations for a 1914 World Championship match vs. Emanuel Lasker were halted by WWI; never played a title match."),
    ("Paul Morphy", "Pre-1886 unofficial era", "1858", "Dominant mid-19th-century player prior to the inaugural 1886 official World Chess Championship."),
    ("Adolf Anderssen", "Pre-1886 unofficial era", "1851-1866", "Lost unofficial 1858 match to Morphy and 1866 match to Steinitz prior to the 1886 official World Championship lineage."),
    ("Salo Flohr", "Designated pre-WWII challenger (unplayed)", "1938", "Designated AVRO/FIDE challenger to Alekhine before WWII cancelled match arrangements; never played a WCC match."),
    ("Efim Geller", "Candidates participant only", "1953-1971", "Six-time Candidates participant who never reached a classical World Championship title match."),
    ("Bent Larsen", "Candidates participant only", "1965-1977", "Four-time Candidates semifinalist/quarterfinalist who never competed in a World Championship title match."),
    ("Lajos Portisch", "Candidates participant only", "1965-1989", "Multiple-time Candidates match contender who never reached a World Championship title match."),
    ("Hikaru Nakamura", "Candidates participant only", "2016, 2022, 2024", "Competed in multiple modern FIDE Candidates Tournaments without advancing to a World Championship match."),
]


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def normalize_pgn_player(raw_name):
    overrides = {
        "Gukesh D": "Gukesh",
        "Magnus Carlsen": "Carlsen",
        "Ian Nepomniachtchi": "Nepomniachtchi",
    }
    if raw_name in overrides:
        return overrides[raw_name]
    return raw_name.split(",")[0].strip()


def canonical_player_name(ledger_key):
    if ledger_key in CHALLENGERS:
        return CHALLENGERS[ledger_key]["full_name"]
    if ledger_key in CHAMPIONS:
        return CHAMPIONS[ledger_key][0]
    raise KeyError(f"Unknown player ledger key: {ledger_key}")


def resolve_event_id(game_id, year_int):
    if year_int == 1910:
        seq = int(game_id.split("-")[1])
        return "1910a" if seq <= 10 else "1910b"
    return str(year_int)


def event_descriptor(event_id):
    if event_id == "1910a":
        return ("1910 (Jan-Feb) World Championship Match: Lasker vs. Schlechter", "match")
    if event_id == "1910b":
        return ("1910 (Nov-Dec) World Championship Match: Lasker vs. Janowski", "match")
    if event_id == "1948":
        return ("1948 FIDE World Championship Tournament (The Hague / Moscow)", "tournament")
    if event_id == "2007":
        return ("2007 FIDE World Championship Tournament (Mexico City)", "tournament")
    return (f"{event_id} Classical World Chess Championship Match", "match")


def evaluate_terminal_board(board):
    if board.is_stalemate():
        return ("stalemate", 0, None, 0)
    if board.is_checkmate():
        if not board.turn:
            return ("checkmate_white_wins", None, 0, 1000)
        return ("checkmate_black_wins", None, 0, -1000)
    return ("none", None, None, None)


def clip_white_score(raw_white_cp, white_mate, terminal_type="none", cap=1000):
    if terminal_type == "stalemate":
        return 0
    if terminal_type == "checkmate_white_wins":
        return cap
    if terminal_type == "checkmate_black_wins":
        return -cap
    if white_mate is not None:
        m = int(white_mate)
        if m == 0:
            raise ValueError("Non-terminal white_mate cannot be 0 without explicit checkmate terminal_type")
        return cap if m > 0 else -cap
    if raw_white_cp is None:
        raise ValueError("Both raw_white_cp and white_mate are None on non-terminal position")
    return max(-cap, min(cap, int(raw_white_cp)))


def parse_info_score_line(line, side_sign):
    tokens = line.split()
    j = tokens.index("score")
    kind = tokens[j + 1]
    val = int(tokens[j + 2]) * side_sign
    if kind == "cp":
        raw_cp, mate = val, None
    elif kind == "mate":
        if val == 0:
            raise ValueError(f"Unexpected mate 0 on non-terminal UCI info line: {line}")
        raw_cp, mate = None, val
    else:
        raise ValueError(f"Unknown UCI score kind '{kind}' in line: {line}")

    bound = "exact"
    if j + 3 < len(tokens) and tokens[j + 3] in ("lowerbound", "upperbound"):
        bound = tokens[j + 3]
    elif "lowerbound" in tokens:
        bound = "lowerbound"
    elif "upperbound" in tokens:
        bound = "upperbound"

    depth = int(tokens[tokens.index("depth") + 1])
    nodes = int(tokens[tokens.index("nodes") + 1])
    pv_move = tokens[tokens.index("pv") + 1]
    if not UCI_MOVE_RE.fullmatch(pv_move):
        raise ValueError(f"Invalid PV move '{pv_move}' in line: {line}")
    return {
        "raw_white_cp": raw_cp,
        "white_mate": mate,
        "depth": depth,
        "nodes": nodes,
        "bound": bound,
        "pv_best_uci": pv_move,
    }


def parse_uci_search_output(lines, move_prefix):
    if not lines or not lines[-1].startswith("bestmove "):
        raise ValueError(f"Missing UCI bestmove termination: {lines[-3:] if lines else lines}")
    uci_bestmove = lines[-1].split()[1]
    if not UCI_MOVE_RE.fullmatch(uci_bestmove):
        raise ValueError(f"Invalid UCI bestmove '{uci_bestmove}'")

    move_count = len(move_prefix.split()) if move_prefix.strip() else 0
    side_sign = 1 if (move_count % 2 == 0) else -1

    pv_lines = [l for l in lines if " score " in l and " pv " in l]
    if not pv_lines:
        raise ValueError("No scored PV info lines in UCI output")

    final_parsed = parse_info_score_line(pv_lines[-1], side_sign)
    if final_parsed["pv_best_uci"] != uci_bestmove:
        raise ValueError(f"Final PV move {final_parsed['pv_best_uci']} != bestmove {uci_bestmove}")

    exact_lines = [
        l for l in pv_lines
        if "lowerbound" not in l.split() and "upperbound" not in l.split()
    ]
    if not exact_lines:
        raise ValueError("No completed exact (unbounded) info line found in UCI output")
    exact_parsed = parse_info_score_line(exact_lines[-1], side_sign)
    if exact_parsed["bound"] != "exact":
        raise ValueError("Exact line parser returned non-exact bound")

    return {
        "exact_raw_white_cp": exact_parsed["raw_white_cp"],
        "exact_white_mate": exact_parsed["white_mate"],
        "exact_clipped_white_cp": clip_white_score(exact_parsed["raw_white_cp"], exact_parsed["white_mate"]),
        "exact_depth": exact_parsed["depth"],
        "exact_nodes": exact_parsed["nodes"],
        "exact_best_uci": exact_parsed["pv_best_uci"],
        "final_raw_white_cp": final_parsed["raw_white_cp"],
        "final_white_mate": final_parsed["white_mate"],
        "final_clipped_white_cp": clip_white_score(final_parsed["raw_white_cp"], final_parsed["white_mate"]),
        "final_depth": final_parsed["depth"],
        "final_nodes": final_parsed["nodes"],
        "final_bound": final_parsed["bound"],
        "final_best_uci": uci_bestmove,
        "pv_changed_on_bound": int(exact_parsed["pv_best_uci"] != uci_bestmove),
    }


def compute_cpl(ply, before_clipped_white_cp, after_clipped_white_cp, played_uci=None, verified_best_uci=None, zero_on_best_move=True):
    mover_sign = 1 if (ply % 2 == 1) else -1
    raw_delta = (int(before_clipped_white_cp) - int(after_clipped_white_cp)) * mover_sign
    unadjusted_loss = max(0, raw_delta)
    is_match = int(verified_best_uci is not None and played_uci == verified_best_uci)
    if zero_on_best_move and is_match:
        adjusted_loss = 0
    else:
        adjusted_loss = unadjusted_loss
    return raw_delta, unadjusted_loss, adjusted_loss, is_match


def open_state_db(readonly=False):
    if readonly:
        uri = f"file:{STATE_DB_PATH.as_posix()}?mode=ro"
        return sqlite3.connect(uri, uri=True, timeout=60)
    conn = sqlite3.connect(STATE_DB_PATH, timeout=60)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def open_prev_state_db_readonly():
    uri = f"file:{PREV_STATE_DB.as_posix()}?mode=ro"
    return sqlite3.connect(uri, uri=True, timeout=60)


def log_progress(*parts):
    msg = time.strftime("%Y-%m-%d %H:%M:%S") + " " + " ".join(str(p) for p in parts)
    print(msg, flush=True)
    with open(PROGRESS_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def read_csv_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv_rows(path, rows, fieldnames=None):
    rows = list(rows)
    if fieldnames is None:
        if not rows:
            raise ValueError(f"Cannot infer headers for empty CSV: {path}")
        fieldnames = list(rows[0].keys())
    tmp = Path(str(path) + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def write_json(path, obj):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)
