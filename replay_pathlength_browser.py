"""Measure original SVG fixtures in an installed Chrome browser, not a simulated renderer."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import tempfile


class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre" and ("id", "result") in attrs:
            self.active = True

    def handle_endtag(self, tag):
        if tag == "pre":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--browser", default="google-chrome")
    a = p.parse_args()
    fixture = Path(__file__).resolve().with_name("pathlength-browser-fixture.html")
    with tempfile.TemporaryDirectory() as profile:
        run = subprocess.run([a.browser, "--headless", "--dump-dom",
                              "--no-first-run", "--disable-background-networking",
                              "--virtual-time-budget=3000", "--user-data-dir="+profile,
                              fixture.as_uri()], check=True, text=True,
                             capture_output=True, timeout=60)
    parsed = Extract()
    parsed.feed(run.stdout)
    result = json.loads("".join(parsed.parts))
    if "error" in result:
        raise ValueError("browser image fixture failed")
    assert result["runs"]["omitted"] == [[10,20],[30,40],[50,60],[70,80],[90,100]]
    assert result["runs"]["explicit"] == [[10,30],[50,70],[90,110]]
    assert result["neutral_matches_omitted"]
    assert not result["omitted_matches_explicit"]
    # The calibrated comparison is an observation, not a predetermined result.
    assert result["runs"]["calibrated"]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
