"""Synthetic records only. No Kivy dependency."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from itertools import permutations
from pathlib import Path
from collections import namedtuple

from scripts.stable_buildozer import stable_versions
from vitalregistro.chart_logic import METRICS, axes, filtered, toggle_metric, Timeline, simultaneous, ChartPoint
from vitalregistro.database import Repository, RepositoryError
from vitalregistro.export import csv_text, OLD_HEADER
from vitalregistro.import_csv import preview_csv
from vitalregistro.models import Measurement, ValidationError


class V4Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.sqlite3"
        t = datetime(2026, 12, 1)
        self.o = Measurement(t, "saturacao", spo2=98, pulse=75, note='ação, "teste"\nx')
        self.p = Measurement(t, "pressao", 121, 84, 70)
        self.g = Measurement(t, "glicemia", glucose=100, context="jejum")
        self.w = Measurement(t.replace(day=2), "peso", weight=Decimal("65.3"))
        self.rows = [self.p, self.o, self.g, self.w]

    def test_rollback(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript((Path(__file__).parent / "fixtures/v020.sql").read_text(encoding="utf8"))
            db.execute("UPDATE measurements SET measured_at='invalid'")
            db.commit()
            before = list(db.iterdump())
            with self.assertRaises(RepositoryError):
                Repository(self.path)
            self.assertEqual(list(db.iterdump()), before)
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 2)

    def test_crud(self):
        repo = Repository(self.path)
        key = repo.create(self.o)
        updated = replace(self.o, pulse=82, spo2=100)
        repo.update(updated)
        self.assertEqual(Repository(self.path).get(key), updated)
        repo.delete(key)
        self.assertEqual(repo.list(), [])

    def test_invalid(self):
        for args in [dict(spo2=v) for v in (-1, 101, True, None, 95.5)] + [dict(pulse=None), dict(glucose=1)]:
            with self.assertRaises(ValidationError):
                replace(self.o, **args)

    def test_csv(self):
        payload = csv_text(self.rows).encode()
        result = preview_csv(payload, [])
        self.assertTrue(result.can_import)
        self.assertEqual(list(result.records), self.rows)
        self.assertEqual(preview_csv(payload, self.rows).duplicates, 4)
        self.assertFalse(preview_csv(payload, [replace(self.o, spo2=96)]).can_import)
        self.assertFalse(preview_csv(payload.replace(b",98", b","), []).can_import)

    def test_legacy(self):
        payload = (",".join(OLD_HEADER) + f"\n2,{self.p.id},pressao,2026-12-01T00:00,121,84,70,,,,\n").encode()
        self.assertEqual(list(preview_csv(payload, []).records), [self.p])
        self.assertFalse(preview_csv(payload.replace(b"pressao", b"saturacao"), []).can_import)

    def test_pairs(self):
        for a,b in permutations(METRICS, 2):
            layout = axes(self.rows, [a,b])
            for side, name in zip(("left","right"), (a,b)):
                unit, bounds, series = layout[side]
                self.assertEqual((unit, tuple(series)), METRICS[name])
                self.assertLess(bounds[0], bounds[1])
                self.assertEqual(bounds, axes(self.rows, [name])["left"][1])
            self.assertEqual(toggle_metric([a,b], "third"), [a,b])
            self.assertEqual(toggle_metric([a,b], a), [b])

    def test_history(self):
        self.assertEqual(filtered(self.rows, ["Pulso", "Pressão"], set()), [self.p,self.o])
        self.assertEqual(filtered(self.rows, METRICS, set()), [self.p,self.o,self.w])
        self.assertEqual(filtered(self.rows, METRICS, {"jejum"}), self.rows)
        self.assertEqual(axes(self.rows, ["Pulso"])["left"][2]["pulse"], [self.p,self.o])
        self.assertEqual(filtered(self.rows, [], set()), [])

    def test_group(self):
        points = [ChartPoint(1, 2, r, "test") for r in self.rows]
        self.assertEqual(simultaneous(points, points[1]), points[:3])

    def test_timeline(self):
        t = Timeline()
        t.magnify(2,.25)
        self.assertEqual(t.at(0,100,.25),25)
        t.pan(-10)
        self.assertEqual(t.at(0,100,1),100)
        t.magnify(100,.5)
        self.assertEqual(t.zoom,12)
        t.pan(10)
        self.assertEqual(t.offset,0)
        t.reset()
        self.assertEqual(t.at(0,100,1),100)

    def test_build_tools(self):
        Version = namedtuple("Version", "major is_prerelease is_devrelease")
        stable = Version(36, False, False)
        rc = Version(38, True, False)
        self.assertEqual(stable_versions([stable,rc]), [stable])
        with self.assertRaises(RuntimeError):
            stable_versions([rc])
