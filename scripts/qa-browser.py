"""Optional local smoke test; requires Python Playwright and installed Chromium."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import tempfile
import threading
import json
import shutil
import os

from playwright.sync_api import sync_playwright, expect

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=ROOT / "public"))
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
errors, external = [], []
try:
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        chromium = os.environ.get("CHROMIUM") or shutil.which("chromium")
        browser = p.chromium.launch(**({"executable_path": chromium} if chromium else {}))
        context = browser.new_context(accept_downloads=True, color_scheme="dark")
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        context.on("request", lambda r: external.append(r.url) if not r.url.startswith((url, "file:", "blob:")) else None)
        page.goto(url)
        expect(page.locator("#total")).to_have_text("4")
        expect(page.locator("#fixture-import")).to_be_disabled()
        with page.expect_download() as downloaded:
            page.get_by_role("link", name="Download companion").click()
        companion = Path(tmp) / "companion.html"
        downloaded.value.save_as(companion)
        offline = context.new_page()
        offline.on("pageerror", lambda e: errors.append(str(e)))
        offline.goto(companion.as_uri())
        offline.select_option("#scenario", "service-activity")
        with offline.expect_download() as packet:
            offline.get_by_role("button", name="Generate fixture JSON").click()
        fixture = Path(tmp) / "fixture.json"
        packet.value.save_as(fixture)
        assert json.loads(fixture.read_text())["metadata"]["synthetic"] is True
        page.locator("#fixture-file").set_input_files(fixture)
        expect(page.locator("#fixture-import")).to_be_enabled()
        page.locator("#fixture-import").click()
        expect(page.locator("#total")).to_have_text("8")
        expect(page.locator("#fixture-status")).to_contain_text("imported")
        expect(page.locator("#events")).to_contain_text("fixture.imported")
        page.locator("#fixture-file").set_input_files(fixture)
        page.locator("#fixture-import").click()
        expect(page.locator("#fixture-status")).to_contain_text("already imported")
        expect(page.locator("#total")).to_have_text("8")
        page.locator("#fixture-file").set_input_files({"name":"untrusted.json","mimeType":"application/json","buffer":b'{"target":"private-data"}'})
        page.locator("#fixture-import").click()
        expect(page.locator("#fixture-status")).to_contain_text("Not a supported")
        expect(page.locator("#total")).to_have_text("8")
        page.get_by_role("button", name="ps", exact=True).click()
        expect(page.locator("#progress")).to_have_text("1 / 5")
        page.locator("#contain").click()
        expect(page.locator("#fixture-file")).to_be_disabled()
        expect(page.locator("#session")).to_have_text("Contained")
        for width in [320,390,768,1440]:
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),width
            offline.set_viewport_size({"width":width,"height":900})
            assert offline.evaluate("document.documentElement.scrollWidth <= innerWidth"),width
        with page.expect_download() as exported:
            page.locator("#json").click()
        payload = json.loads(Path(exported.value.path()).read_text())
        assert len(payload["payload"]["events"]) == 10
        assert payload["metadata"]["synthetic"]
        assert any(e["event"] == "shelllab.fixture.imported" for e in payload["payload"]["events"])
        assert "private-data" not in json.dumps(payload)
        with page.expect_download() as csv:
            page.locator("#csv").click()
        assert "shelllab.fixture.imported" in Path(csv.value.path()).read_text()
        page.emulate_media(media="print")
        assert not page.locator(".companion-panel").is_visible()
        page.emulate_media(media="screen")
        page.locator("#reset").click()
        expect(page.locator("#total")).to_have_text("4")
        expect(page.locator("#fixture-file")).to_be_enabled()
        assert not errors, errors
        assert not external, external
        browser.close()
    print("Browser smoke passed: companion download, offline generation, import/rejection/duplicate, simulated containment, JSON/CSV, responsive widths and print stylesheet; no page errors or external requests observed.")
finally:
    server.shutdown()
