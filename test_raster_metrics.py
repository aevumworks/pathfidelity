import importlib.util
import unittest
from replay_raster import alpha_metrics


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('numpy', 'scipy')), 'optional raster dependencies')
class RasterMetricsTests(unittest.TestCase):
    def test_threshold_can_hide_alpha_difference_and_connectivity_depends_on_adjacency(self):
        import numpy as np
        a = np.array([[255, 0], [0, 255]], dtype=np.uint8)
        b = np.array([[254, 1], [0, 240]], dtype=np.uint8)
        result = alpha_metrics(a, b)
        self.assertEqual(result['alpha_difference_pixels'], 3)
        self.assertEqual(result['maximum_alpha_difference'], 15)
        self.assertEqual(result['threshold_mask_difference_pixels'], 0)
        self.assertEqual(result['components4'], [2, 2])
        self.assertEqual(result['components8'], [1, 1])
        with self.assertRaises(ValueError):
            alpha_metrics(a, b[:1])


if __name__ == '__main__':
    unittest.main()
