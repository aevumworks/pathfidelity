import importlib.util
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
NS={'s':'http://www.w3.org/2000/svg'}

@unittest.skipUnless(importlib.util.find_spec('PIL'),'optional PNG decoder')
class FigureTests(unittest.TestCase):
    def test_actual_pixel_sets_and_coordinates(self):
        from PIL import Image
        from text_ink_figure import build
        p=ROOT/'examples'/'text-ink';raw=(p/'crop-comparison.svg').read_bytes()
        self.assertEqual(build(),raw)
        root=ET.fromstring(raw)
        with Image.open(p/'monochrome.png') as im:
            expected={(x,y):im.getpixel((x,y)) for x in range(510,541) for y in range(80,92) if im.getpixel((x,y))}
        for i,origin in enumerate((24,355,686),1):
            panel=root.find(f'.//s:g[@id="panel-{i:02d}"]',NS)
            actual={}
            for rect in panel.findall('s:rect',NS):
                if 'data-x' not in rect.attrib:continue
                x,y,v=(int(rect.get(a)) for a in ('data-x','data-y','data-v'))
                self.assertNotIn((x,y),actual);actual[x,y]=v
                self.assertEqual([int(rect.get('x')),int(rect.get('y'))],[origin+(x-510)*10,121+(y-80)*10])
                self.assertEqual(rect.get('fill'),f'#{v:02x}{v:02x}{v:02x}')
                self.assertEqual([rect.get('width'),rect.get('height')],['10','10'])
            want=expected if i!=2 else {xy:v for xy,v in expected.items() if 512<=xy[0]<537 and 82<=xy[1]<90}
            self.assertEqual(actual,want);self.assertEqual(len(actual),62 if i==2 else 68)
        self.assertEqual(len(expected),68)

if __name__=='__main__': unittest.main()
