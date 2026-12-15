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
        assert page.locator("nav .brand, nav svg").count() == 0
        assert page.locator("header h1").count() == 1
        assert page.locator("canvas").count() == 0
        assert "BIRMINGHAM, UK" not in page.locator("header").inner_text()
        assert page.locator("#experience .job").count() == 2
        assert page.locator("#experience .job").first.evaluate("el => getComputedStyle(el, '::before').content") == "none"
        assert page.locator("#experience .job").first.evaluate("el => getComputedStyle(el, '::after').content") == "none"
        for button in page.locator(".pill, .btn").all():
            assert button.evaluate("el => parseFloat(getComputedStyle(el).borderRadius)") <= 6
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        assert page.locator("main:focus").count() == 1

        for link in page.locator('nav a[href^="#"]').all():
            target = link.get_attribute("href")
            link.click()
            assert page.url.endswith(target) and page.locator(target).count() == 1

        for width in (320, 390, 768, 930, 931, 1280, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            identity = page.locator(".identity-card").bounding_box()
            bio = page.locator(".bio-card").bounding_box()
            experience = page.locator(".experience-card").bounding_box()
            if width <= 930:
                assert bio["y"] >= identity["y"] + identity["height"]
                assert abs(bio["x"] - identity["x"]) <= 1
                assert abs(bio["width"] - identity["width"]) <= 1
            else:
                assert bio["x"] >= identity["x"] + identity["width"]
                assert abs(bio["y"] - identity["y"]) <= 1
                assert abs(bio["height"] - identity["height"]) <= 1
                assert abs(bio["width"] - identity["width"]) <= 1
            assert experience["y"] >= bio["y"] + bio["height"]
            assert abs(experience["x"] - identity["x"]) <= 1
            assert abs(experience["x"] + experience["width"] - bio["x"] - bio["width"]) <= 1
            if width <= 1440:
                assert identity["x"] <= 25, (width, identity["x"])
            project = page.locator(".project-card").bounding_box()
            project_details = page.locator(".project-details")
            first = project_details.locator("details").first.bounding_box()
            last = project_details.locator("details").last.bounding_box()
            if width > 930:
                assert abs(first["y"] - project["y"]) <= 1
                assert abs(last["y"] + last["height"] - project["y"] - project["height"]) <= 1
                assert abs(first["x"] - bio["x"]) <= 1
                assert abs(first["width"] - bio["width"]) <= 1
            else:
                assert first["y"] >= project["y"] + project["height"]
                assert abs(first["x"] - project["x"]) <= 1
                assert abs(first["width"] - project["width"]) <= 1

            engineering = page.locator("#engineering-experience details").all()
            collapsed_heights = [card.bounding_box()["height"] for card in engineering]
            for index, card in enumerate(engineering):
                card.locator("summary").click()
                assert card.evaluate("el => el.open")
                assert card.bounding_box()["height"] > collapsed_heights[index]
                for other_index, other in enumerate(engineering):
                    if index != other_index:
                        assert not other.evaluate("el => el.open")
                        assert abs(other.bounding_box()["height"] - collapsed_heights[other_index]) <= 1
                card.locator("summary").click()
                assert not card.evaluate("el => el.open")
            print(f"Layout and independent expansion passed at {width}px")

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
