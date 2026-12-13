"""Run against the built site or a deployed portfolio URL."""

import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

DIST = Path(__file__).resolve().parents[1] / "dist"
CV = "assets/documents/Rami_Elsayed_CV.pdf"


def check(url):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page(reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        assert page.goto(url).ok
        assert page.locator("h1").inner_text() == "Rami Elsayed"
        assert page.locator("link[rel=stylesheet]").evaluate("el => !!el.sheet")
        assert page.locator(".intro > .card").count() == 2
        work = page.get_by_role("region", name="Selected work", exact=True)
        stories = work.get_by_role("article").all()
        assert len(stories) == 2
        assert stories[0].get_by_role("heading", name="Depot-level shipping counts").is_visible()
        assert stories[1].get_by_role("heading", name="Comparing two days of warehouse activity").is_visible()
        diagnostics = work.get_by_role("region", name="Tracing a failed message")
        assert diagnostics.get_by_text("Azure diagnostics", exact=True).is_visible()
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        assert page.locator("main:focus").count() == 1

        for link in page.locator('nav a[href^="#"]').all():
            target = link.get_attribute("href")
            link.click()
            assert page.url.endswith(target) and page.locator(target).count() == 1

        sample = work.get_by_text("Run sample report", exact=True)
        results = work.get_by_role("table", name="Sample counts for Depot A")
        assert not results.is_visible()
        sample.press("Enter")
        assert results.get_by_role("rowheader", name="International").is_visible()
        sample.press("Space")
        assert not results.is_visible()

        for width in (320, 390, 720, 721, 1088, 1089, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            identity = page.locator(".identity-card").bounding_box()
            bio = page.locator(".bio-card").bounding_box()
            bounds = [story.bounding_box() for story in stories]
            if width <= 720:
                assert bio["y"] >= identity["y"] + identity["height"], width
                assert abs(identity["x"] - bio["x"]) < 1, width
            else:
                assert bio["x"] >= identity["x"] + identity["width"], width
                assert abs(identity["y"] - bio["y"]) < 1, width
            assert bounds[0]["y"] >= bio["y"] + bio["height"], width
            assert bounds[1]["y"] >= bounds[0]["y"] + bounds[0]["height"], width
            assert all(box["x"] >= 0 and box["x"] + box["width"] <= width for box in bounds), width
            if width <= 1440:
                assert bounds[0]["x"] <= 25, width
            print(f"Layout passed at {width}px")

        assert page.get_by_role("navigation").get_by_role("link", name="Contact", exact=True).get_attribute("href") == "mailto:rami@ramielsayed.com"
        assert page.get_by_role("link", name="GitHub", exact=True).get_attribute("href") == "https://github.com/RamiElsayedMSc"
        assert page.get_by_role("link", name="LinkedIn", exact=True).get_attribute("href") == "https://www.linkedin.com/in/ramielsayedtech/"

        cv_link = page.get_by_role("link", name="Download CV")
        cv_link.focus()
        with page.expect_download() as download:
            page.keyboard.press("Enter")
        assert download.value.path().read_bytes() == (DIST / CV).read_bytes()
        assert not errors, errors
        browser.close()
        print("Navigation, sample report, keyboard controls and CV passed")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        handler = partial(SimpleHTTPRequestHandler, directory=str(DIST))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                check(f"http://127.0.0.1:{server.server_port}/")
            finally:
                server.shutdown()
