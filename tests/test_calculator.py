import sys, os, unittest
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from calculator import compute_windows, check_actual, parse_date

SCHEDULE = {
    "study": "test",
    "visits": [
        {"name": "Baseline", "anchor": "enrolment", "day": 0, "window": 0},
        {"name": "Week 2",   "anchor": "enrolment", "day": 14, "window": 2},
        {"name": "Week 4",   "anchor": "previous",  "day": 14, "window": 2},
    ]
}

class TestParseDate(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_date("2026-01-15"), date(2026, 1, 15))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            parse_date("not-a-date")

class TestComputeWindows(unittest.TestCase):
    def test_enrolment_anchor(self):
        w = compute_windows(SCHEDULE, "2026-01-01")
        base = next(x for x in w if x["name"] == "Baseline")
        self.assertEqual(base["target"], date(2026, 1, 1))
        self.assertEqual(base["start"], base["end"])
    def test_window_range(self):
        w = compute_windows(SCHEDULE, "2026-01-01")
        wk2 = next(x for x in w if x["name"] == "Week 2")
        self.assertEqual(wk2["target"], date(2026, 1, 15))
        self.assertEqual(wk2["start"], date(2026, 1, 13))
        self.assertEqual(wk2["end"], date(2026, 1, 17))
    def test_previous_anchor_chained(self):
        w = compute_windows(SCHEDULE, "2026-01-01")
        wk4 = next(x for x in w if x["name"] == "Week 4")
        # previous visit target (Week 2) = Jan 15, +14 = Jan 29
        self.assertEqual(wk4["target"], date(2026, 1, 29))

class TestCheckActual(unittest.TestCase):
    def setUp(self):
        self.windows = compute_windows(SCHEDULE, "2026-01-01")
    def test_within_window(self):
        rows = check_actual(self.windows, {"Week 2": "2026-01-16"})
        self.assertEqual(next(r for r in rows if r["visit"] == "Week 2")["status"], "OK")
    def test_out_of_window_late(self):
        rows = check_actual(self.windows, {"Week 2": "2026-01-20"})
        r = next(r for r in rows if r["visit"] == "Week 2")
        self.assertEqual(r["status"], "OUT OF WINDOW")
        self.assertEqual(r["deviation"], 3)
    def test_not_done(self):
        rows = check_actual(self.windows, {})
        self.assertEqual(next(r for r in rows if r["visit"] == "Week 4")["status"], "NOT DONE")

if __name__ == "__main__":
    unittest.main()
