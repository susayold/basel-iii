"""End-to-end smoke and functional checks for the public static lab."""

import os
import threading
import sys
import csv
import io
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright


class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        os.chdir(Path(__file__).resolve().parents[1] / "out/site")
        server = ThreadingHTTPServer(("127.0.0.1", 0), Local)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as w:
        b = w.chromium.launch(
            channel="msedge" if sys.platform == "win32" else None, headless=True
        )
        p = b.new_page()
        p.set_default_timeout(8000)
        errs = []
        p.on("pageerror", lambda e: errs.append(str(e)))
        p.on("response", lambda r: errs.append(r.url) if r.status >= 400 else None)
        p.goto(url, timeout=30000)
        for width in [1366, 375]:
            p.set_viewport_size(dict(width=width, height=910))
            for lang in ["vi", "en"]:
                if p.locator("html").get_attribute("lang") != lang:
                    p.click("#lang")
                for k in [
                    "home",
                    "banks",
                    "loans",
                    "bridge",
                    "plan",
                    "stress",
                    "proof",
                ]:
                    p.click('nav a[href="#' + k + '"]')
                    p.wait_for_selector('nav [aria-current][href="#' + k + '"]')
                    assert not errs, errs
                    assert (
                        p.locator("nav [aria-current]").get_attribute("href") == "#" + k
                    )
                    assert (
                        p.evaluate("document.documentElement.scrollWidth") <= width
                    ), (k, width)
                    if os.getenv("SHOTS") and lang == "vi":
                        p.screenshot(
                            path=f"{os.environ['SHOTS']}/{k}-{width}.png",
                            full_page=True,
                        )
                    if k == "banks":
                        p.select_option("#scope", "consolidated")
                        p.select_option("#scope", "separate")
                        assert "488" in p.inner_text("main")
                    if k == "loans":
                        p.fill("#query", "S001")
                        assert "S001" in p.inner_text("#loan-detail")
                        p.locator("#loan-detail summary").click()
                        p.fill("#provision", "18000000")
                        assert "2975" in "".join(
                            x for x in p.inner_text("#result") if x.isdigit()
                        )
                        with p.expect_download() as dl:
                            p.click("[data-action=csv]")
                        rec = list(
                            csv.DictReader(
                                io.StringIO(
                                    dl.value.path().read_text(encoding="utf-8-sig")
                                )
                            )
                        )
                        assert len(rec) == 1 and rec[0]["customer_rwa"] == "2983500000"
                        p.click("[data-action=clear]")
                    if k == "plan":
                        p.select_option("#growth", "11")
                        assert p.locator("#growth").input_value() == "11"
                        p.select_option("#growth", "15")
                        assert "11.12%" in p.inner_text("main").replace(",", ".")
                        p.select_option("#scenario", "severe")
                        p.select_option("#scenario", "adverse")
                    if k == "stress":
                        p.locator('[data-cell="15-5"]').focus()
                        p.keyboard.press("Enter")
                        assert (
                            p.locator('[data-cell="15-5"]').get_attribute(
                                "aria-pressed"
                            )
                            == "true"
                        )
                        p.click('[data-cell="15-6"]')
                        p.select_option("#haircut", "20")
                        assert "12.72" in p.inner_text("main").replace(",", ".")
                        p.select_option("#haircut", "0")
        for href in p.locator("main a").evaluate_all(
            "els=>els.map(e=>e.getAttribute('href'))"
        ):
            if not href.startswith(("https:", "#")):
                assert p.request.get(url + href).ok, href
        p.click('nav a[href="#bridge"]')
        p.click("[data-driver=weight_effect]")
        assert p.locator("#effect").input_value() == "weight_effect"
        btn = p.locator("[data-loan]").first
        fid = btn.inner_text()
        btn.click()
        assert fid in p.inner_text("#loan-detail")
        p.goto(url + "research.html")
        assert p.locator("#plan-growth option").count() == 31
        assert not errs, errs
        print(
            "PASS: 7 modules, 2 languages, 2 widths, keyboard, CSV, documents, bridge and research"
        )
        b.close()


if __name__ == "__main__":
    main()
