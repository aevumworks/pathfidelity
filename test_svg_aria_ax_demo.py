from html.parser import HTMLParser
import unittest
from build_svg_aria_ax_demo import build,ROOT,ORDER
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.rows=[]
    def handle_starttag(self,tag,attrs):
        if tag=="tr" and "data-case" in dict(attrs):self.rows.append(dict(attrs)["data-case"])
class DemoTest(unittest.TestCase):
    def test_regeneration(self):
        text=build();self.assertEqual(text,(ROOT/"svg-aria-ax-demo.html").read_text())
        p=Parser();p.feed(text);self.assertEqual(p.rows,list(ORDER))
        self.assertEqual(text.count('class="fail"'),4)
        self.assertIn("Delivery Receipt",text);self.assertIn("Captured experiment",text)
