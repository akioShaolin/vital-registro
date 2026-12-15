import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from vitalregistro.database import Repository
from vitalregistro.export import csv_text
from vitalregistro.import_csv import preview_csv


class UpgradeTests(unittest.TestCase):
    def test_v020_snapshot_migrates_without_record_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "vitalregistro-v2.sqlite3"
            with closing(sqlite3.connect(path)) as db:
                db.executescript((Path(__file__).parent / "fixtures/v020.sql").read_text(encoding="utf-8"))
                schema = db.execute("SELECT type,name,sql FROM sqlite_master ORDER BY name").fetchall()
                rows = db.execute("SELECT * FROM measurements ORDER BY id").fetchall()
            repo = Repository(path)
            records = repo.list(newest_first=False)
            self.assertEqual(len(records), 3)
            with closing(sqlite3.connect(next(path.parent.glob("schema2-*.sqlite3")))) as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 2)
                self.assertEqual(db.execute("SELECT type,name,sql FROM sqlite_master ORDER BY name").fetchall(), schema)
                self.assertEqual(db.execute("SELECT * FROM measurements ORDER BY id").fetchall(), rows)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 3)
                self.assertEqual(db.execute("SELECT id,measured_at,kind,systolic,diastolic,pulse,weight,glucose,context,note FROM measurements ORDER BY id").fetchall(), rows)
            restored = Repository(Path(folder) / "restored.sqlite3")
            payload = csv_text(records).encode("utf-8")
            preview = preview_csv(payload, [])
            self.assertTrue(preview.can_import)
            restored.import_records(preview.records)
            self.assertEqual(restored.list(newest_first=False), records)
            self.assertEqual(preview_csv(payload, records).duplicates, 3)
            for record in records:
                self.assertIn('ação, "aspas"\nsegunda linha', record.note)
                self.assertEqual(repo.get(record.id), record)
