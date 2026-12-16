import argparse
import concurrent.futures as cf
import ctypes
import msvcrt
import os
import signal
import subprocess as sp
import sys
import threading
import time

from common import (
    EXPECTED_SHA256,
    PROJECT_DIR,
    SF19_EXE,
    log_progress,
    open_state_db,
    parse_uci_search_output,
    sha256_file,
)


def system_ram_mib():
    buf = (ctypes.c_ulonglong * 8)()
    buf[0] = 64
    ctypes.windll.kernel32.GlobalMemoryStatusEx(buf)
    return int(buf[1] // 1048576), int(buf[2] // 1048576)


def start_sf19_worker():
    proc = sp.Popen(
        [str(SF19_EXE)],
        stdin=sp.PIPE,
        stdout=sp.PIPE,
        stderr=sp.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=sp.CREATE_NO_WINDOW | sp.BELOW_NORMAL_PRIORITY_CLASS,
    )
    send_uci(proc, "uci")
    uci_lines = read_until(proc, "uciok")
    if "id name Stockfish 19" not in uci_lines:
        stop_sf19_worker(proc)
        raise RuntimeError(f"Unexpected engine identity: {uci_lines[:4]}")
    send_uci(proc, "setoption name Threads value 1\nsetoption name Hash value 8\nisready")
    read_until(proc, "readyok")
    return proc


def stop_sf19_worker(proc):
    if proc is not None:
        if proc.poll() is None:
            try:
                send_uci(proc, "quit")
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
                proc.wait()
        for stream in (proc.stdin, proc.stdout):
            if stream is not None:
                try:
                    stream.close()
                except Exception:
                    pass


def send_uci(proc, text):
    proc.stdin.write(text + "\n")
    proc.stdin.flush()


def read_until(proc, prefix):
    lines = []
    for raw_line in proc.stdout:
        s = raw_line.strip()
        lines.append(s)
        if s.startswith(prefix):
            return lines
    raise RuntimeError(f"Stockfish 19 unexpected EOF (exit={proc.poll()}): {lines[-5:]}")


def evaluate_single_prefix(proc, row):
    (
        pos_id,
        prefix,
        leg_id,
        leg_raw,
        leg_mate,
        leg_clip,
        leg_depth,
        leg_nodes,
        leg_best,
    ) = row
    send_uci(proc, "ucinewgame\nisready")
    read_until(proc, "readyok")
    send_uci(proc, f"position startpos moves {prefix}\ngo nodes 100000")
    lines = read_until(proc, "bestmove")
    parsed = parse_uci_search_output(lines, prefix)

    if leg_id is not None:
        got_leg = (
            parsed["final_raw_white_cp"],
            parsed["final_white_mate"],
            parsed["final_clipped_white_cp"],
            parsed["final_depth"],
            parsed["final_nodes"],
            parsed["final_best_uci"],
        )
        exp_leg = (leg_raw, leg_mate, leg_clip, leg_depth, leg_nodes, leg_best)
        if got_leg != exp_leg:
            raise AssertionError(f"Legacy SF19 mismatch at pos_id={pos_id} (legacy={leg_id}): got {got_leg} != expected {exp_leg}")

    return (
        pos_id,
        parsed["exact_raw_white_cp"],
        parsed["exact_white_mate"],
        parsed["exact_clipped_white_cp"],
        parsed["exact_depth"],
        parsed["exact_nodes"],
        parsed["exact_best_uci"],
        parsed["final_raw_white_cp"],
        parsed["final_white_mate"],
        parsed["final_clipped_white_cp"],
        parsed["final_depth"],
        parsed["final_nodes"],
        parsed["final_bound"],
        parsed["final_best_uci"],
        parsed["pv_changed_on_bound"],
    )


def run_engine_pass(max_workers=4, limit=None, challenger_only=False):
    exe_hash = sha256_file(SF19_EXE)
    if exe_hash != EXPECTED_SHA256["sf19_exe"]:
        raise AssertionError(f"Stockfish 19 binary hash mismatch: {exe_hash}")

    lock_path = PROJECT_DIR / "process.lock"
    lock_file = open(lock_path, "a+b")
    try:
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        raise RuntimeError("Another Stockfish analysis process already holds process.lock") from exc

    stop_requested = threading.Event()
    def handle_sig(signum, frame):
        stop_requested.set()
    signal.signal(signal.SIGINT, handle_sig)
    signal.signal(signal.SIGTERM, handle_sig)

    conn = open_state_db(readonly=False)
    where_clause = (
        "WHERE p.terminal_type = 'none' "
        + ("AND p.in_challenger_game = 1 " if challenger_only else "")
        + "AND NOT EXISTS (SELECT 1 FROM evaluations e WHERE e.pos_id = p.id)"
    )
    total_target = conn.execute(
        "SELECT count(*) FROM positions p WHERE p.terminal_type = 'none'"
        + (" AND p.in_challenger_game = 1" if challenger_only else "")
    ).fetchone()[0]
    remaining = conn.execute(f"SELECT count(*) FROM positions p {where_clause}").fetchone()[0]
    already_done = total_target - remaining

    if remaining == 0:
        log_progress(f"Stockfish 19 pass already 100% complete ({total_target}/{total_target} non-terminal positions).")
        conn.close()
        lock_file.close()
        return

    run_budget = min(remaining, limit) if limit is not None else remaining
    tot_ram, avail_ram = system_ram_mib()
    safe_workers = min(max_workers, max(1, (avail_ram - 250) // 115), max(1, os.cpu_count() or 4))
    safe_workers = max(1, safe_workers)

    engines = []
    try:
        for idx in range(safe_workers):
            if idx >= 2 and system_ram_mib()[1] < 250:
                break
            engines.append(start_sf19_worker())

        worker_count = len(engines)
        log_progress(
            f"Launching Stockfish 19 pass: workers={worker_count}, already_done={already_done},",
            f"to_evaluate={run_budget} (remaining_total={remaining}), RAM_MiB={system_ram_mib()}",
        )

        engine_iter = iter(engines)
        tls = threading.local()
        init_lock = threading.Lock()
        def init_worker():
            with init_lock:
                tls.proc = next(engine_iter)

        def task_fn(row):
            return evaluate_single_prefix(tls.proc, row)

        t_start = time.monotonic()
        t_last_log = t_start
        done_this_run = 0
        bound_counts = {"exact": 0, "lowerbound": 0, "upperbound": 0}
        pv_changes = 0
        last_id = 0
        batch_size = 128

        with cf.ThreadPoolExecutor(max_workers=worker_count, initializer=init_worker) as pool:
            while done_this_run < run_budget and not stop_requested.is_set():
                take = min(batch_size, run_budget - done_this_run)
                batch = conn.execute(
                    f"""
                    SELECT p.id, p.prefix, p.legacy_pos_id, p.legacy_raw_white_cp, p.legacy_white_mate,
                           p.legacy_clipped_white_cp, p.legacy_depth, p.legacy_nodes, p.legacy_best_uci
                    FROM positions p
                    {where_clause} AND p.id > ?
                    ORDER BY p.id
                    LIMIT ?
                    """,
                    (last_id, take),
                ).fetchall()
                if not batch:
                    break
                last_id = batch[-1][0]

                futures = [pool.submit(task_fn, r) for r in batch]
                committed_batch = []
                for fut in cf.as_completed(futures):
                    res = fut.result()
                    committed_batch.append(res)
                    b_type = res[12]
                    bound_counts[b_type] = bound_counts.get(b_type, 0) + 1
                    pv_changes += res[14]

                with conn:
                    conn.executemany(
                        "INSERT OR REPLACE INTO evaluations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        committed_batch,
                    )
                done_this_run += len(committed_batch)

                now = time.monotonic()
                if (now - t_last_log >= 60.0) or (done_this_run == run_budget):
                    elapsed = max(0.001, now - t_start)
                    rate = done_this_run / elapsed
                    left = remaining - done_this_run
                    eta_sec = left / rate if rate > 0 else 0.0
                    eta_clock = time.strftime("%H:%M:%S", time.localtime(time.time() + eta_sec))
                    overall_done = already_done + done_this_run
                    pct = 100.0 * overall_done / total_target
                    log_progress(
                        f"Progress: {overall_done}/{total_target} ({pct:.2f}%)",
                        f"| session={done_this_run}/{run_budget}",
                        f"| speed={rate:.2f} pos/s",
                        f"| bounds={bound_counts} (pv_shift={pv_changes})",
                        f"| RAM_avail={system_ram_mib()[1]} MiB",
                        f"| ETA={eta_sec/60.0:.1f} min (~{eta_clock})",
                    )
                    t_last_log = now

        total_elapsed = max(0.001, time.monotonic() - t_start)
        if stop_requested.is_set():
            log_progress(f"Graceful pause/stop after committing {done_this_run} positions ({done_this_run/total_elapsed:.2f} pos/s).")
        else:
            log_progress(
                f"Completed engine batch: {done_this_run} positions in {total_elapsed:.1f}s",
                f"({done_this_run/total_elapsed:.2f} pos/s). Bounds={bound_counts}, pv_changed_on_bound={pv_changes}.",
            )
    finally:
        for proc in engines:
            stop_sf19_worker(proc)
        try:
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        except Exception:
            pass
        conn.close()
        try:
            lock_file.seek(0)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        except Exception:
            pass
        lock_file.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Resumable Stockfish 19 exact-score evaluation runner")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--challenger-only", action="store_true")
    args = parser.parse_args()
    run_engine_pass(max_workers=args.workers, limit=args.limit, challenger_only=args.challenger_only)
