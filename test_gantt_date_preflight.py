import hashlib
from pathlib import Path
import tempfile
import unittest
from gantt_date_preflight import review,main

def source(lines):
    return ("gantt\ndateFormat YYYY-MM-DD\nsection Work\n"+lines+"\n").encode()

class GanttDateTest(unittest.TestCase):
    def test_calendar(self):
        for start,valid in (("2024-02-29",True),("2023-02-29",False),("1900-02-29",False),("2000-02-29",True),("2024-04-31",False),("2024-00-01",False),("2024-12-31",True)):
            self.assertEqual(review(source(f"Task :a, {start}, 2d"))["matched"],valid)
    def test_end_dates_and_identity(self):
        raw=source("First :a, 2024-02-29, 2024-03-01\nSecond :b, 2023-02-28, 2023-02-30")
        report=review(raw)
        self.assertTrue(report["tasks"][0]["reasons"]==[])
        self.assertEqual(report["tasks"][1]["reasons"][0]["field"],"end")
        self.assertFalse(review(source("T :a, 2024-02-29, 2024-02-29"))["matched"])
    def test_unsupported(self):
        for text in ("Task :a, after b, 1d","Task :a, 2024-01-01, 0d","Task :a, 2024-01-01, 2d\nAnother :a, 2024-01-01, 1d","%%{init: {} }%%","title ok;Task :a, 2023-02-30, 1d"):
            with self.assertRaises(ValueError):
                review(source(text))
    def test_cli_pin(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"a.mmd"
            raw=source("Task :a, 2023-02-30, 2d")
            path.write_bytes(raw)
            self.assertEqual(main([str(path),"--source-sha256",hashlib.sha256(raw).hexdigest()]),1)
            self.assertEqual(main([str(path),"--source-sha256","0"*64]),2)
            self.assertEqual(path.read_bytes(),raw)
