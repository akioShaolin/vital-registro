import unittest
import tempfile
from datetime import date, datetime, time
from pathlib import Path
from vitalregistro.periods import custom_bounds, PeriodFilter, PRESETS, CUSTOM
from vitalregistro.database import Repository
from vitalregistro.models import Measurement


class CustomPeriodsTests(unittest.TestCase):
    def test_valid_interval(self):
        self.assertEqual(custom_bounds(date(2026,10,1), date(2026,10,15)),
                         (datetime(2026,10,1), datetime.combine(date(2026,10,15), time.max)))

    def test_same_day(self):
        start, end = custom_bounds(date(2026,10,1), date(2026,10,1))
        self.assertEqual(start.time(), time.min)
        self.assertEqual(end.time(), time.max)

    def test_reversed_rejected_without_changing_applied_filter(self):
        state = PeriodFilter()
        state.apply(date(2026,1,1), date(2026,1,2))
        with self.assertRaisesRegex(ValueError, "inicial"):
            state.apply(date(2026,2,1), date(2026,1,1))
        self.assertEqual(state.custom, (date(2026,1,1), date(2026,1,2)))

    def test_invalid_types(self):
        with self.assertRaises(ValueError):
            custom_bounds("01/10/2026", date.today())

    def test_month_year_and_leap_boundaries(self):
        for start, end in [(date(2025,12,31),date(2026,1,1)),
                           (date(2024,2,28),date(2024,3,1)),
                           (date(2024,2,29),date(2024,2,29))]:
            bounds = custom_bounds(start,end)
            self.assertEqual(bounds[0].date(),start)
            self.assertEqual(bounds[1].date(),end)

    def test_extreme_years_without_overflow(self):
        self.assertEqual(custom_bounds(date.min,date.max), (datetime.min,datetime.max))

    def test_cancel_draft_does_not_mutate_filter(self):
        state=PeriodFilter()
        state.preset("Todos os registros")
        draft=state.draft(date(2026,10,1))
        draft=(date(2026,1,1),draft[1])
        self.assertEqual(state.bounds(),(None,None))
        self.assertEqual(state.selected,"Todos os registros")
        self.assertIsNone(state.custom)

    def test_return_to_all_presets_and_remember_custom(self):
        state=PeriodFilter()
        state.apply(date(2024,2,29),date(2024,3,1))
        for name in PRESETS:
            state.preset(name)
            self.assertEqual(state.selected,name)
            self.assertEqual(state.draft(),(date(2024,2,29),date(2024,3,1)))
        self.assertEqual(state.bounds(),(None,None))

    def test_inclusive_repository_bounds_and_outside_exclusion(self):
        with tempfile.TemporaryDirectory() as folder:
            repo=Repository(Path(folder)/"test.sqlite3")
            moments=[datetime(2026,9,30,23,59),datetime(2026,10,1,0,0),
                     datetime(2026,10,15,23,59),datetime(2026,10,16,0,0)]
            for moment in moments:
                repo.create(Measurement(moment,"pressao",systolic=120,diastolic=80,pulse=70))
            rows=repo.list(*custom_bounds(date(2026,10,1),date(2026,10,15)),newest_first=False)
            self.assertEqual([r.measured_at for r in rows],moments[1:3])
            self.assertEqual(repo.list(*custom_bounds(date(2027,1,1),date(2027,1,2))),[])
            one=repo.list(*custom_bounds(date(2026,10,15),date(2026,10,15)))
            self.assertEqual(len(one),1)
            self.assertEqual(one[0].measured_at,moments[2])
