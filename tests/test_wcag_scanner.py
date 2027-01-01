"""
Contrast check of the wcag-audit-rete page scanner.

A text's background can be painted by an element or by its ::before or ::after.
The scanner must read both, and say "not measured" when it can't be certain. It
exists twice, as a script and as text in the directory edition, so both copies
run against the same page here.

The browser tests need Playwright and Chromium. Without them they are skipped.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL = "skills/wcag-audit-rete"
FIXTURE = Path(__file__).parent / "fixtures" / "wcag_backgrounds.html"


def _script_edition() -> str:
    return (ROOT / "plugins/wcag-audit-rete" / SKILL / "scripts/wcag_scan.js").read_text("utf-8")


def _directory_edition() -> str:
    text = (ROOT / "directory/wcag-audit-rete" / SKILL / "references/scanner.md").read_text("utf-8")
    return re.search(r"```javascript\n(.*?)\n```", text, re.S).group(1)


EDITIONS = {"script": _script_edition, "directory": _directory_edition}
CASES = dict(re.findall(r'id="([\w-]+)" data-case data-expect="(\w+)"', FIXTURE.read_text("utf-8")))


def test_both_editions_share_the_same_contrast_code():
    def contrast(code: str) -> str:
        return code[code.index("// ---- Text contrast"):code.index("// ---- Media inventory")]

    assert contrast(_script_edition()) == contrast(_directory_edition())


@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as p:
        installed = shutil.which("google-chrome") or shutil.which("chromium")
        try:
            browser = p.chromium.launch(executable_path=installed, args=["--no-sandbox"])
        except sync_api.Error as e:
            pytest.skip(f"Chromium can't start: {e}")
        yield browser.new_page(viewport={"width": 900, "height": 1400})
        browser.close()


@pytest.mark.parametrize("edition", EDITIONS)
@pytest.mark.parametrize("case", CASES)
def test_scanner_reads_the_background_a_person_sees(page, edition, case):
    page.goto(FIXTURE.as_uri())
    page.evaluate(
        "id => document.querySelectorAll('[data-case]').forEach(e => { if (e.id !== id) e.hidden = true })", case
    )
    scan = json.loads(page.evaluate(EDITIONS[edition]()))
    failed, unread = scan["facts"]["text_contrast_failures"], scan["contrast_not_measured"]
    assert ("ask" if unread else "fail" if failed else "pass") == CASES[case]
