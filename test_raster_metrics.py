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

    def test_tiles_match_whole_image_and_connect_across_boundary(self):
        import numpy as np
        from scipy.ndimage import label
        rng = np.random.default_rng(12)
        four = np.array([[0,1,0],[1,1,1],[0,1,0]])
        eight = np.ones((3,3))
        for shape in ((9, 13), (610, 510), (1, 262149), (262149, 1)):
            with self.subTest(shape=shape):
                a = rng.integers(0, 256, shape, dtype=np.uint8)
                b = a.copy()
                b[::5, ::5] = 255
                # Continuous line spanning tile boundaries; reversed view
                # also verifies non-contiguous inputs.
                a[:, 0] = b[:, 0] = 255
                for x, y in ((a,b), (a[::-1,::-1],b[::-1,::-1])):
                    d = np.abs(x.astype(np.int16)-y.astype(np.int16))
                    m,n = x>=128,y>=128
                    expected = {"alpha_difference_pixels": int(np.count_nonzero(d)),
                                "threshold_mask_difference_pixels": int(np.count_nonzero(m!=n)),
                                "maximum_alpha_difference": int(d.max()),
                                "components4": [label(z,four)[1] for z in (m,n)],
                                "components8": [label(z,eight)[1] for z in (m,n)]}
                    self.assertEqual(alpha_metrics(x,y),expected)
        with self.assertRaises(ValueError):
            alpha_metrics(np.zeros((0,3),dtype=np.uint8),np.zeros((0,3),dtype=np.uint8))


    def test_strip_components_exhaustive_and_rejoins(self):
        import numpy as np
        from scipy.ndimage import label
        from replay_raster import _strip_components
        for bits in range(512):
            image=np.array([255 if bits&(1<<i) else 0 for i in range(9)],dtype=np.uint8).reshape(3,3)
            for diagonal in (False,True):
                structure=np.ones((3,3),dtype=np.uint8) if diagonal else np.array([[0,1,0],[1,1,1],[0,1,0]])
                expected=label(image>=128,structure)[1]
                for budget in (2,3,6,9):
                    self.assertEqual(_strip_components(image,structure,diagonal,budget=budget),expected)
        # Many sparse and dense components, join, split and rejoin across strips.
        rng=np.random.default_rng(123)
        for shape in ((73,43),(100,2),(2,100),(60,90)):
            for density in (0.03,0.3,0.5,0.9):
                image=(rng.random(shape)<density).astype(np.uint8)*255
                image[::5,:]=255
                for view in (image,image[::-1,::-1],image.T):
                    for diagonal in (False,True):
                        structure=np.ones((3,3),dtype=np.uint8) if diagonal else np.array([[0,1,0],[1,1,1],[0,1,0]])
                        self.assertEqual(_strip_components(view,structure,diagonal,budget=2*view.shape[1]),
                                         label(view>=128,structure)[1])


if __name__ == '__main__':
    unittest.main()
