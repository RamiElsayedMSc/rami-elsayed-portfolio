"""Run against the local public directory or a deployed portfolio URL."""

import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

PUBLIC = Path(__file__).resolve().parents[1] / "public"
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
        experience = page.get_by_role("table", name="Experience")
        assert experience.get_by_role("rowheader", name="Built", exact=True).count() == 1
        assert experience.locator('th[scope="rowgroup"]').count() >= 2
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        assert page.locator("main:focus").count() == 1

        for link in page.locator('nav a[href^="#"]').all():
            target = link.get_attribute("href")
            link.click()
            assert page.url.endswith(target) and page.locator(target).count() == 1

        for width in (320, 390, 720, 721, 768, 1440):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            identity = page.locator(".identity-card").bounding_box()
            bio = page.locator(".bio-card").bounding_box()
            table = experience.bounding_box()
            if width <= 720:
                assert bio["y"] >= identity["y"] + identity["height"], width
                assert abs(identity["x"] - bio["x"]) < 1, width
            else:
                assert bio["x"] >= identity["x"] + identity["width"], width
                assert abs(identity["y"] - bio["y"]) < 1, width
            assert table["y"] >= bio["y"] + bio["height"], width
            assert table["x"] >= 0 and table["x"] + table["width"] <= width, width
            print(f"Layout passed at {width}px")

        assert page.get_by_role("navigation").get_by_role("link", name="Contact", exact=True).get_attribute("href") == "mailto:rami@ramielsayed.com"
        assert page.get_by_role("link", name="GitHub", exact=True).get_attribute("href") == "https://github.com/RamiElsayedMSc"
        assert page.get_by_role("link", name="LinkedIn", exact=True).get_attribute("href") == "https://www.linkedin.com/in/ramielsayedtech/"

        cv_link = page.get_by_role("link", name="Download CV")
        cv_link.focus()
        with page.expect_download() as download:
            page.keyboard.press("Enter")
        assert download.value.path().read_bytes() == (PUBLIC / CV).read_bytes()
        assert not errors, errors
        browser.close()
        print("Navigation, keyboard controls and CV passed")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        handler = partial(SimpleHTTPRequestHandler, directory=str(PUBLIC))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                check(f"http://127.0.0.1:{server.server_port}/")
            finally:
                server.shutdown()
