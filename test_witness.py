import unittest
from witness import matched, shelter

class WitnessTests(unittest.TestCase):
    def test_exact_size_and_error_match(self):
        w=matched()
        self.assertEqual(w["source"]["bytes"],70)
        u,a=w["uniform_2"],w["local_manual"]
        self.assertEqual((u["bytes"],a["bytes"]),(46,46))
        self.assertEqual(u["max_squared"],a["max_squared"])
        self.assertEqual(u["mean_squared"],a["mean_squared"])
        self.assertFalse(u["passes"])
        self.assertTrue(a["passes"])
        self.assertEqual(u["reason"],"rings touch or cross")

    def test_real_icon_control(self):
        w=shelter()
        self.assertTrue(w["original"]["passes"])
        self.assertFalse(w["uniform_0"]["passes"])
        self.assertTrue(w["uniform_1"]["passes"])
        self.assertEqual(w["uniform_1"],w["adaptive"])
