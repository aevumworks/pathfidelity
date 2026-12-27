"""Offline checks of the observed native browser acceptance record."""
import copy
import json
from pathlib import Path
import unittest
from replay_inline_ids_browser import verify


ROOT=Path(__file__).resolve().parent


class InlineIdBrowserTests(unittest.TestCase):
    def setUp(self):
        self.corrected=json.loads((ROOT/"inline-ids-observed.json").read_text(encoding="utf-8"))

    def test_corrected_actual_record_and_initial_failed_control(self):
        verify(self.corrected)
        first=json.loads((ROOT/"inline-ids-initial-observed.json").read_text(encoding="utf-8"))
        with self.assertRaises(AssertionError):verify(first)
        pos=self.corrected["source_position_changed_pixels"]
        original={r["variant"]:r for r in first["rows"] if r["inline"]}
        self.assertEqual(original["swapped_default"]["changed_pixels"][0],pos["blue_right_to_left"])
        self.assertEqual(original["repeated_explicit_identical"]["changed_pixels"][1],pos["red_left_to_right"])

    def test_visual_and_structural_failures_remain_independent(self):
        for kind in ("source","explicit_prefix","repeated_unique_identical"):
            bad=copy.deepcopy(self.corrected)
            row=next(r for r in bad["rows"] if r["variant"]==kind and r["inline"])
            row["changed_pixels"][1]=1
            with self.assertRaises(AssertionError):verify(bad)
        bad=copy.deepcopy(self.corrected)
        row=next(r for r in bad["rows"] if r["variant"]=="default_prefix" and r["inline"])
        row["id_counts"]={"a":1,"b":1}
        with self.assertRaises(AssertionError):verify(bad)
