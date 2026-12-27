"""Native Chrome comparison of the same SVG in document and image contexts."""
import argparse
import hashlib
import io
import json
import shutil
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image

BLUE = (30, 60, 210, 255)
RED = (210, 30, 60, 255)
GEOMETRY = '<rect id="tile" width="32" height="32" fill="#1e3cd2"/>'
RULE = '#tile { fill: #d21e3c; }'
HEADER = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32">'
SVGS = {
    "external": '<?xml-stylesheet type="text/css" href="/palette.css"?>' + HEADER + GEOMETRY + '</svg>',
    "inline": HEADER + '<style>' + RULE + '</style>' + GEOMETRY + '</svg>',
    "plain": HEADER + GEOMETRY + '</svg>',
}


def render_fixture(browser, driver=None, playwright=False):
    requests = []
    served = []
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            if self.path == "/palette.css":
                mime, body = "text/css", RULE
            elif self.path.strip("/").removesuffix(".svg") in SVGS and self.path.endswith(".svg"):
                mime, body = "image/svg+xml", SVGS[self.path.strip("/").removesuffix(".svg")]
            elif self.path.startswith("/view/"):
                _, _, mode, name = self.path.split("/")
                if name not in SVGS or mode not in ("document", "image"):
                    self.send_error(404)
                    return
                markup = ('<iframe id="asset" src="/' + name + '.svg" '
                          'width="32" height="32" style="border:0;display:block"></iframe>' if mode == "document"
                          else '<img id="asset" src="/' + name + '.svg" width="32" height="32">')
                mime, body = "text/html", '<!doctype html><style>body{margin:0}</style>' + markup
            else:
                self.send_error(404)
                return
            data = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            served.append((self.path, hashlib.sha256(data).hexdigest()))
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_port)
    results = {}
    def capture(go, screenshot):
        for name, svg in SVGS.items():
            for mode in ("document", "image"):
                start = len(requests)
                start_served = len(served)
                go(base + "/view/" + mode + "/" + name)
                png = screenshot()
                with Image.open(io.BytesIO(png)) as source:
                    im = source.convert("RGBA")
                    # Both locators screenshot the 32 by 32 element at DPR 1.
                    assert im.size == (32, 32), im.size
                    colours = im.getcolors(1024)
                    assert colours and len(colours) == 1, colours
                    colour = colours[0][1]
                observed_hashes = [sha for path, sha in served[start_served:] if path == "/" + name + ".svg"]
                assert observed_hashes == [hashlib.sha256(svg.encode()).hexdigest()], observed_hashes
                results[name + "_" + mode] = {
                    "svg_sha256": observed_hashes[0],
                    "rgba": list(colour),
                    "stylesheet_requested": "/palette.css" in requests[start:],
                }
    try:
        if playwright:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                with p.chromium.launch(executable_path=browser, headless=True, chromium_sandbox=True,
                                       args=["--disable-background-networking", "--no-first-run"]) as chrome:
                    page = chrome.new_page(device_scale_factor=1)
                    version = chrome.version
                    capture(lambda url: page.goto(url, wait_until="load"),
                            lambda: page.locator("#asset").screenshot())
        else:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            options = webdriver.ChromeOptions()
            options.binary_location = browser
            for arg in ("--headless", "--disable-background-networking", "--no-first-run",
                        "--force-device-scale-factor=1"):
                options.add_argument(arg)
            with webdriver.Chrome(service=Service(driver), options=options) as chrome:
                chrome.set_page_load_timeout(20)
                version = chrome.capabilities["browserVersion"]
                capture(chrome.get, lambda: chrome.find_element("id", "asset").screenshot_as_png)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    for name in SVGS:
        assert results[name+"_document"]["svg_sha256"] == results[name+"_image"]["svg_sha256"]
        assert results[name+"_document"]["rgba"] == list(RED if name in ("external", "inline") else BLUE)
        assert results[name+"_image"]["rgba"] == list(RED if name == "inline" else BLUE)
    assert results["external_document"]["stylesheet_requested"]
    assert not results["external_image"]["stylesheet_requested"]
    return {"chrome": version, "cases": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="google-chrome")
    parser.add_argument("--driver", default="chromedriver")
    parser.add_argument("--playwright", action="store_true")
    args = parser.parse_args()
    browser = shutil.which(args.browser)
    driver = None if args.playwright else shutil.which(args.driver)
    if not browser or (not args.playwright and not driver):
        parser.exit(2, "installed native browser required\n")
    print(json.dumps(render_fixture(browser, driver, args.playwright), indent=2, sort_keys=True))
