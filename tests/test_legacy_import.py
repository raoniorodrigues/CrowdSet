import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.import_legacy import build_seed, validate_archive
import zipfile


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "legacy" / "nc2.zip"


class LegacyImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.temp.name) / "seed.db"
        cls.summary = build_seed(ARCHIVE, cls.db_path, None, None)
        cls.db = sqlite3.connect(cls.db_path)
        cls.db.execute("PRAGMA foreign_keys=ON")

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.temp.cleanup()

    def test_full_census_and_reference_integrity(self):
        self.assertEqual((377, 25, 582, 462), (
            self.db.execute("SELECT COUNT(*) FROM songs").fetchone()[0],
            self.db.execute("SELECT COUNT(*) FROM setlists").fetchone()[0],
            self.db.execute("SELECT COUNT(*) FROM setlist_items").fetchone()[0],
            self.db.execute("SELECT COUNT(*) FROM song_pages").fetchone()[0],
        ))
        self.assertEqual([], self.db.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual(0, self.db.execute("SELECT COUNT(*) FROM songs WHERE length(trim(original_content))=0").fetchone()[0])

    def test_ids_duplicates_order_search_and_pagination(self):
        self.assertIsNotNone(self.db.execute("SELECT 1 FROM songs WHERE id='0001'").fetchone())
        repeated = [r[0] for r in self.db.execute("SELECT position FROM setlist_items WHERE setlist_id='AXE' AND song_id='0003' ORDER BY position")]
        self.assertEqual(2, len(repeated))
        self.assertEqual(sorted(repeated), repeated)
        self.assertEqual('0131', self.db.execute("SELECT song_id FROM setlist_items WHERE setlist_id='BOI-1' AND position=1").fetchone()[0])
        self.assertEqual(3, self.db.execute("SELECT COUNT(*) FROM song_pages WHERE song_id='0244'").fetchone()[0])
        self.assertTrue(self.db.execute("SELECT song_id FROM songs_fts WHERE songs_fts MATCH 'ALEGRIA'").fetchone())
        self.assertEqual(25, self.db.execute("SELECT COUNT(*) FROM setlists s WHERE (SELECT COUNT(*) FROM setlist_items i WHERE i.setlist_id=s.id)>0").fetchone()[0])
        for setlist_id, count, minimum, maximum, distinct_positions in self.db.execute(
            "SELECT setlist_id,COUNT(*),MIN(position),MAX(position),COUNT(DISTINCT position) FROM setlist_items GROUP BY setlist_id"
        ):
            self.assertEqual((1, count, count), (minimum, maximum, distinct_positions), setlist_id)
        expected_items = {
            "AXE": 20, "BAR": 40, "BEATLES": 5, "BM": 81, "BOI-1": 75,
            "BOI-2": 9, "BREGAS": 18, "CARNA-DANCE": 26, "CARNA-FORRO": 6,
            "CARNA-ROCK": 9, "CARNA-SAMBA": 4, "CONVERSA": 11, "ESP": 8,
            "FORRO": 21, "FUNK": 4, "JGUARDA": 57, "LENTAS": 6, "MARCHN": 21,
            "MPB": 6, "POP": 54, "RAUL": 26, "RITALEE": 9, "SAMBA": 50,
            "SERESTA": 7, "SERT": 9,
        }
        actual_items = dict(self.db.execute("SELECT setlist_id,COUNT(*) FROM setlist_items GROUP BY setlist_id"))
        self.assertEqual(expected_items, actual_items)

    def test_raw_content_hash_and_schema_version(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            root = validate_archive(archive)
            raw = archive.read(root + "_biblioteca/0001.txt").decode("utf-8")
        saved = self.db.execute("SELECT original_content FROM songs WHERE id='0001'").fetchone()[0]
        self.assertEqual(raw, saved)
        self.assertEqual(3, self.db.execute("PRAGMA user_version").fetchone()[0])
        self.assertEqual(0, self.db.execute("SELECT COUNT(*) FROM songs WHERE default_tone_offset<>0").fetchone()[0])
        self.assertEqual(0, self.db.execute("SELECT COUNT(*) FROM setlist_song_tones").fetchone()[0])
        self.assertEqual([], self.db.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual('complete', self.db.execute("SELECT status FROM seed_imports").fetchone()[0])


if __name__ == "__main__":
    unittest.main()
