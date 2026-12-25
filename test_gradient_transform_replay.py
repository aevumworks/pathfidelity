from importlib.util import find_spec
import shutil
import unittest

from affine_path import flatten
from boundary_equivalence import compare
from gradient_transform_replay import PATH, ROTATE, fixture, render_all
from pathsyntax import parse


class GradientTransformReplayTests(unittest.TestCase):
    def test_exact_boundary_of_authored_square(self):
        result = flatten(PATH, [ROTATE])
        self.assertEqual(result['matrix'], ['0', '1', '-1', '0', '100', '0'])
        self.assertTrue(compare(parse(PATH), parse(result['path']))['same_exact_directed_boundary'])
        self.assertIn('gradientTransform="rotate(90 .5 .5)"', fixture()['paint_mapped'])

    @unittest.skipUnless(shutil.which('inkscape') and find_spec('PIL'),
                         'optional Inkscape and Pillow')
    def test_color_assignment_changes_despite_equal_alpha_mask(self):
        report = render_all()
        self.assertEqual({r['opaque'] for r in report.values()}, {3600})
        self.assertEqual({r['alpha_changed'] for r in report.values()}, {0})
        source, flat = report['original'], report['flat']
        self.assertGreater(flat['rgba_changed'], 3000)
        self.assertEqual(source['top_left'], source['top_right'])
        self.assertEqual(flat['top_left'], flat['bottom_left'])
        self.assertNotEqual(source['top_left'], source['bottom_left'])
        self.assertNotEqual(flat['top_left'], flat['top_right'])
        self.assertEqual(report['solid_flat'], report['solid_original'])
        self.assertEqual(report['paint_mapped'], source)
