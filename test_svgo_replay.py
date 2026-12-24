import unittest
from replay_simple_icons import normalize_icon_path
from replay_svgo import evaluate


class SVGOResultTests(unittest.TestCase):
    def test_exact_case_and_contact_are_distinct_from_budget(self):
        path = 'M0 0L10 0L10 10L0 10ZM.004 2L.004 8L8 8L8 2Z'
        source = normalize_icon_path(path)
        svg = lambda d: f'<svg xmlns="http://www.w3.org/2000/svg"><path d="{d}"/></svg>'
        self.assertEqual(evaluate(source, svg(path))["status"], "valid")
        collapsed = path.replace('.004', '0')
        result = evaluate(source, svg(collapsed))
        self.assertTrue(result["within_budget"])
        self.assertEqual(result["status"], "rings touch or cross")
        self.assertEqual(result["max_squared"], "1/62500")
        with self.assertRaises(ValueError):
            evaluate(source, svg('M0 0L10 0L10 10L0 10Z'))


if __name__ == '__main__':
    unittest.main()
