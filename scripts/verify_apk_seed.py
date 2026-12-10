"""Verify the shipped APK contains the current, populated SQLite seed."""
import hashlib
import sqlite3
import zipfile
from pathlib import Path

apk = Path("android/app/build/outputs/apk/debug/app-debug.apk")
seed = Path("android/app/src/main/assets/databases/nc2-seed.db")
with zipfile.ZipFile(apk) as package:
    embedded = package.read("assets/databases/nc2-seed.db")
    print("APK size bytes:", apk.stat().st_size)
    print("Embedded seed bytes:", len(embedded))
    print("Embedded SHA-256:", hashlib.sha256(embedded).hexdigest())
print("Current seed SHA-256:", hashlib.sha256(seed.read_bytes()).hexdigest())
with sqlite3.connect(f"file:{seed.resolve().as_posix()}?mode=ro", uri=True) as db:
    for table in ("songs", "setlists", "setlist_items", "song_pages", "songs_fts"):
        print(f"{table}: {db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]}")
