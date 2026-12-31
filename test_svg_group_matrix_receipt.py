from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from svg_group_matrix_receipt import expected
from svg_group_matrix_native import svg


class GroupMatrixTests(unittest.TestCase):
    def test_outer_then_inner(self):
        r=svg('<g transform="matrix(2,0,0,3,1,2)"><g transform="matrix(1,0,0,1,3,4)">'
              '<path d="M0 0 L1 0 L0 1 Z"/></g></g><path d="M1 1 L2 1 L1 2 Z"/>')
        self.assertEqual(expected(r),(((F(7),F(14)),(F(9),F(14)),(F(7),F(17))),
                                      ((F(1),F(1)),(F(2),F(1)),(F(1),F(2)))))

    def test_refused_profiles(self):
        for body in ('<path d="M1 1 C2 2 3 3 4 4 Z"/>',
                      '<g transform="translate(1,2)"><path d="M0 0 L1 0 L0 1 Z"/></g>',
                      '<g transform="matrix(1,0,0,1,2,3) matrix(1,0,0,1,4,5)"><path d="M0 0 L1 0 L0 1 Z"/></g>',
                      '<path style="transform:scale(2)" d="M0 0 L1 0 L0 1 Z"/>',
                      '<svg><path d="M0 0 L1 0 L0 1 Z"/></svg>','<use href="#path"/>'):
            with self.subTest(body=body),self.assertRaises(ValueError):
                expected(svg(body))

    def test_capture(self):
        root=Path(__file__).parent
        for version in ("4611","4691"):
            records=json.loads((root/f"svg-group-matrix-{version}.json").read_text())["cases"]
            self.assertEqual(len(records),48)
            self.assertEqual(len({(c["path"],c["matrix"],c["form"]) for c in records}),48)
            for row in records:
                self.assertTrue(row["structure_matches"])
                self.assertEqual(row["matched"],row["form"] in ("direct","nested_baked"))
