"""Replay captured synthetic SVG optimizer outputs in an installed Chrome."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from replay_pathlength_browser import Extract

ROOT=Path(__file__).resolve().parent
SHAPES=["path","line","rect","circle","ellipse","polyline","polygon"]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--browser", default="google-chrome")
    a=p.parse_args()
    fixtures=json.loads((ROOT/"svgo-pathlength-captured.json").read_text())
    assert [row["shape"] for row in fixtures] == SHAPES
    template=(ROOT/"svgo-pathlength-browser.html").read_text()
    assert template.count("__CAPTURED_FIXTURES__")==1
    # Only original checked-in test fixtures, no caller-selected SVG or network content.
    html=template.replace("__CAPTURED_FIXTURES__",json.dumps(fixtures).replace("<","\\u003c"))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"fixture.html"
        path.write_text(html,encoding="utf-8")
        run=subprocess.run([a.browser,"--headless","--dump-dom","--no-first-run",
                             "--disable-background-networking","--virtual-time-budget=3000",
                             "--user-data-dir="+str(Path(tmp)/"profile"),path.as_uri()],
                           check=True,capture_output=True,text=True,timeout=60)
    parser=Extract()
    parser.feed(run.stdout)
    result=json.loads("".join(parser.parts))
    assert isinstance(result,list) and [row["shape"] for row in result]==SHAPES
    assert all(type(row[k]) is int and 0<=row[k]<=4800 for row in result for k in
               ("default_changed","attribute_only_changed","keep_changed","default_vs_attribute_only"))
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
