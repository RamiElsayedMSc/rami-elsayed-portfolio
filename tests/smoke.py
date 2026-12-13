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
        experience = page.get_by_role("region", name="Experience", exact=True)
        cards = experience.get_by_role("article").all()
        assert len(cards) == 5
        assert cards[0].get_by_role("heading", name="Warehouse reporting dashboard").is_visible()
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        assert page.locator("main:focus").count() == 1

        for link in page.locator('nav a[href^="#"]').all():
            target = link.get_attribute("href")
            link.click()
            assert page.url.endswith(target) and page.locator(target).count() == 1

        for width, columns in ((320, 1), (390, 1), (720, 1), (721, 2), (1088, 2), (1089, 3), (1440, 3), (1920, 3)):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            identity = page.locator(".identity-card").bounding_box()
            bio = page.locator(".bio-card").bounding_box()
            bounds = [card.bounding_box() for card in cards]
            if width <= 720:
                assert bio["y"] >= identity["y"] + identity["height"], width
                assert abs(identity["x"] - bio["x"]) < 1, width
            else:
                assert bio["x"] >= identity["x"] + identity["width"], width
                assert abs(identity["y"] - bio["y"]) < 1, width
            assert bounds[0]["y"] >= bio["y"] + bio["height"], width
            assert sum(abs(box["y"] - bounds[0]["y"]) < 1 for box in bounds) == columns, width
            assert all(box["x"] >= 0 and box["x"] + box["width"] <= width for box in bounds), width
            if width <= 1440:
                assert bounds[0]["x"] <= 25, width
            print(f"Layout passed at {width}px ({columns} experience columns)")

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
        print("Navigation, keyboard controls and CV passed")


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
