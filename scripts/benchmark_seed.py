"""Measure indexed queries against the embedded seed on the current host."""
import sqlite3
import statistics
import sys
import time
from pathlib import Path

database = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("android/app/src/main/assets/databases/nc2-seed.db")
db = sqlite3.connect(f"file:{database.resolve().as_posix()}?mode=ro", uri=True)
cases = {
    "FTS query (ALEGRIA)": ("SELECT song_id FROM songs_fts WHERE songs_fts MATCH ? LIMIT 50", ("ALEGRIA",)),
    "open song pages (0131)": ("SELECT page_number,normalized_content FROM song_pages WHERE song_id=? ORDER BY page_number", ("0131",)),
    "load BOI-1 order": ("SELECT song_id FROM setlist_items WHERE setlist_id=? ORDER BY position", ("BOI-1",)),
}
for label, (sql, args) in cases.items():
    samples = []
    for _ in range(10):
        db.execute(sql, args).fetchall()
    for _ in range(200):
        start = time.perf_counter_ns()
        db.execute(sql, args).fetchall()
        samples.append((time.perf_counter_ns() - start) / 1_000_000)
    ordered = sorted(samples)
    p95 = ordered[int(len(ordered) * 0.95) - 1]
    print(f"{label}: median={statistics.median(samples):.3f} ms p95={p95:.3f} ms (200 host-side iterations)")
db.close()
