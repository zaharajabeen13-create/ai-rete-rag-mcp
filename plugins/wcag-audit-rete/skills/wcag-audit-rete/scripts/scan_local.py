"""Run wcag_scan.js on local HTML files with headless Chromium (Playwright).

For pages the user attached as files, or builds they serve on localhost.
Writes <file>.scan.json next to each input. External requests are blocked,
so only the page's own markup and inline styles are measured.

usage: python scan_local.py page.html [other.html ...]   or   python scan_local.py http://localhost:3000/
"""
import sys, json, pathlib, shutil
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

JS = (pathlib.Path(__file__).resolve().parent / "wcag_scan.js").read_text(encoding="utf-8")
exe = next((p for p in (shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")) if p), None)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
    for target in sys.argv[1:]:
        local = not target.startswith(("http://", "https://"))
        url = pathlib.Path(target).resolve().as_uri() if local else target  # as_uri() gives file:///C:/... on Windows
        host = None if local else urlsplit(url).netloc
        # A fresh page per target, so route handlers don't stack across targets.
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        # Allow only the page itself (file:// or the same origin); stub everything else.
        pg.route("**/*", lambda r, h=host: r.continue_() if (r.request.url.startswith("file:") or (h and urlsplit(r.request.url).netloc == h)) else r.fulfill(status=204))
        pg.goto(url, wait_until="load")
        out = json.loads(pg.evaluate(JS))
        dest = (pathlib.Path(target).with_suffix(".scan.json") if local else pathlib.Path(host.replace(":", "_") + ".scan.json"))
        dest.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
        print(dest, json.dumps(out["facts"]))
        pg.close()
    b.close()
