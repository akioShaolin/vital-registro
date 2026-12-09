import unittest
from dataclasses import replace
from datetime import datetime, timedelta
from uuid import uuid4
from vitalregistro.chart_logic import (ChartPoint, axis_scales, record_hits,
    selected_points, record_text, project_x, scale_bounds)
from vitalregistro.models import Measurement
from vitalregistro.navigation import Navigation


class ChartV3Tests(unittest.TestCase):
    def setUp(self):
        self.r = Measurement(datetime(2026, 9, 15, 20, 27), "pressao",
                             systolic=144, diastolic=89, pulse=82)
        self.points = [ChartPoint(20, y, self.r, f) for y, f in
                       [(100, "systolic"), (50, "diastolic"), (70, "pulse")]]

    def test_independent_scales(self):
        fields = ["systolic", "diastolic", "pulse"]
        scales = axis_scales([self.r], fields)
        changed = axis_scales([replace(self.r, pulse=300)], fields)
        self.assertEqual(scales["left"], changed["left"])
        self.assertNotEqual(scales["right"], changed["right"])
        self.assertLess(scales["left"][0], 89)
        self.assertGreater(scales["left"][1], 144)

    def test_standalone_pulse(self):
        self.assertEqual(axis_scales([self.r], ["pulse"]), {"left": (81., 83.)})

    def test_empty_and_single(self):
        self.assertEqual(scale_bounds([]), (0., 1.))
        self.assertEqual(scale_bounds([82]), (81., 83.))
        self.assertEqual(record_hits([], 0, 0, 24), [])

    def test_select_all_three_from_any_marker(self):
        for p in self.points:
            hit = record_hits(self.points, p.x, p.y, 24)[0]
            self.assertEqual(selected_points(self.points, hit.record.id), self.points)

    def test_uuid_not_timestamp(self):
        other = replace(self.r, id=str(uuid4()))
        points = self.points + [ChartPoint(20, 100, other, "systolic")]
        self.assertEqual(len(record_hits(points, 20, 100, 24)), 2)
        self.assertEqual(selected_points(points, self.r.id), self.points)

    def test_same_record_overlapping_series_is_one_choice(self):
        points = [ChartPoint(10, 10, self.r, f) for f in ("systolic", "pulse")]
        self.assertEqual(len(record_hits(points, 10, 10, 24)), 1)

    def test_nearest_marker_and_boundary(self):
        self.assertEqual(record_hits(self.points, 20, 69, 24)[0].field, "pulse")
        self.assertEqual(record_hits(self.points, 44, 100, 24), [self.points[0]])
        self.assertEqual(record_hits(self.points, 45, 100, 24), [])

    def test_temporal_projection_not_index(self):
        first = self.r.measured_at
        last = first + timedelta(hours=10)
        self.assertEqual(project_x(first + timedelta(hours=1), first, last, 0, 100), 10)

    def test_full_pressure_panel(self):
        text = record_text(self.r)
        for expected in ("15/09/2026 20:27", "Sistólica: 144 mmHg",
                         "Diastólica: 89 mmHg", "Pulso: 82 bpm"):
            self.assertIn(expected, text)
        self.assertNotIn("Observação", text)

    def test_glucose_context(self):
        r = Measurement(self.r.measured_at, "glicemia", glucose=96, context="jejum")
        self.assertIn("Glicemia: 96 mg/dL", record_text(r))
        self.assertIn("Contexto: Jejum", record_text(r))


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.nav = Navigation()

    def test_new_form_back_to_type(self):
        self.nav.visit("type"); self.nav.visit("form")
        self.assertEqual(self.nav.back(), "type")
        self.assertEqual(self.nav.back(), "home")

    def test_edit_back_to_history(self):
        self.nav.visit("history"); self.nav.visit("form")
        self.assertEqual(self.nav.back(), "history")

    def test_prior_screen(self):
        self.nav.visit("charts"); self.nav.visit("history")
        self.assertEqual(self.nav.back(), "charts")

    def test_repeated_navigation_no_cycles(self):
        for _ in range(100):
            self.nav.visit("history"); self.nav.visit("type"); self.nav.visit("history")
        self.assertEqual(self.nav.stack, ["home", "history"])

    def test_save_discards_completed_form_flow(self):
        self.nav.visit("type"); self.nav.visit("form")
        self.assertEqual(self.nav.saved(), "history")
        self.assertEqual(self.nav.stack, ["home", "history"])

    def test_save_edit_keeps_no_duplicate_history(self):
        self.nav.visit("history"); self.nav.visit("type"); self.nav.visit("form")
        self.nav.saved()
        self.assertEqual(self.nav.back(), "home")

    def test_root_back_never_empty(self):
        for _ in range(3):
            self.assertEqual(self.nav.back(), "home")
