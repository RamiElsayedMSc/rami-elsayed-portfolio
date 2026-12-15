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
        assert page.evaluate("typeof drawExperienceBackdrop === 'function'")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        assert page.locator("main:focus").count() == 1

        for link in page.locator('nav a[href^="#"]').all():
            target = link.get_attribute("href")
            link.click()
            assert page.url.endswith(target) and page.locator(target).count() == 1

        for width in (320, 390, 768, 930, 931, 1440):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            bio = page.locator("header > div").bounding_box()
            timeline = page.locator("#experience").bounding_box()
            if width <= 930:
                assert timeline["y"] >= bio["y"] + bio["height"]
            else:
                assert timeline["x"] >= bio["x"] + bio["width"]
            print(f"Layout passed at {width}px")

        summaries = page.locator("summary").all()
        assert len(summaries) == 8  # Two planned-project and six engineering disclosures
        assert page.locator("#projects summary").count() == 2
        assert page.locator("section").filter(has=page.get_by_role("heading", name="Engineering experience", exact=True)).locator("summary").count() == 6
        for summary in summaries:
            summary.press("Enter")
            assert summary.evaluate("el => el.parentElement.open")
            summary.press("Space")
            assert not summary.evaluate("el => el.parentElement.open")

        with page.expect_download() as download:
            page.locator("a[download]").click()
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
