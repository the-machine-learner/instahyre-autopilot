"""The tool's own Chrome window with its own profile. You log in once; sign-ins stay on this computer."""
import random
import time

from playwright.sync_api import sync_playwright

from .store import ROOT

PROFILE = ROOT / "chrome_profile"
HEADLESS = False


class Browser:
    def __enter__(self):
        self.pw = sync_playwright().start()
        try:
            self.ctx = self.pw.chromium.launch_persistent_context(
                user_data_dir=str(PROFILE), channel="chrome", headless=HEADLESS,
                viewport={"width": 1400, "height": 900})
        except Exception:
            self.pw.stop()
            raise
        self.page = self.ctx.pages[0] if self.ctx.pages else self.ctx.new_page()
        return self

    def __exit__(self, *a):
        try:
            self.ctx.close()
        finally:
            self.pw.stop()


def pause(lo=1.5, hi=4.0):
    time.sleep(random.uniform(lo, hi))


def shot(page, name):
    out = ROOT / "logs" / f"{int(time.time())}_{name}.png"
    out.parent.mkdir(exist_ok=True)
    try:
        page.screenshot(path=str(out))
    except Exception:  # noqa: BLE001 - a missing screenshot must not stop the job
        return None
    return out
