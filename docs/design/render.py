"""Rebuilds docs/images/workflow.png from workflow.html. Run: .venv/bin/python docs/design/render.py"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
from tool import browser  # noqa: E402

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, **browser.which())
    page = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    page.goto((here / "workflow.html").as_uri())
    page.screenshot(path=str(here.parent / "images" / "workflow.png"))
    b.close()
