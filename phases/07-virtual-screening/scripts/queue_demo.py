"""Test a restartable batch scheduler on synthetic tasks, not actual docking."""
import hashlib
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

def worker(task):
    key, value = task
    if not isinstance(value, int) or value < 0:
        return key, "failed", None, "invalid input"
    return key, "done", value * value, None

def run(database, tasks, workers=2):
    if workers < 1:
        raise ValueError("workers must be positive")
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (key TEXT PRIMARY KEY, status TEXT, result INTEGER, error TEXT)")
        pending = []
        for item in tasks:
            key = hashlib.sha256(json.dumps(["demo-v1", item], sort_keys=True).encode()).hexdigest()
            row = db.execute("SELECT status FROM jobs WHERE key=?", (key,)).fetchone()
            if not row or row[0] != "done":
                pending.append((key, item))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for record in pool.map(worker, pending):
                db.execute("INSERT OR REPLACE INTO jobs VALUES (?,?,?,?)", record)
                db.commit()
        return db.execute("SELECT status, COUNT(*) FROM jobs GROUP BY status ORDER BY status").fetchall()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: queue_demo.py jobs.db")
    print(run(Path(sys.argv[1]), [2, 3, -1, 4]))
