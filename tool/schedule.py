"""Daily run on a Mac (launchd): the full autopilot when the person turned it on, otherwise a scan that only reads."""
import os
import plistlib
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

from .store import ROOT, ToolError

LABEL = "local.instahyre-autopilot"
BLOCKED = ("Documents", "Desktop", "Downloads")


def plist_path():
    return Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"


def _launchctl(*args):
    return subprocess.run(["launchctl", *args], capture_output=True, text=True)


def _domain():
    return f"gui/{os.getuid()}"


def content(at, limit, command):
    m = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", at)
    if not m:
        raise ToolError("Give the time as HH:MM in 24-hour form, for example 02:00.")
    log = str(ROOT / "logs" / "schedule.log")
    # caffeinate keeps the Mac awake until the run ends
    return {"Label": LABEL, "WorkingDirectory": str(ROOT),
            "ProgramArguments": ["/usr/bin/caffeinate", "-i", str(ROOT / ".venv" / "bin" / "python"), "-u", "-m", "tool",
                                 command, "--limit", str(limit), "--wait-online"],
            "StartCalendarInterval": {"Hour": int(m.group(1)), "Minute": int(m.group(2))},
            "StandardOutPath": log, "StandardErrorPath": log}


def on(at, limit, command):
    if sys.platform != "darwin":
        raise ToolError("The daily schedule works only on a Mac.")
    if any(Path.home() / d in ROOT.parents for d in BLOCKED):
        raise ToolError("macOS blocks scheduled jobs from Documents, Desktop and Downloads. Move this folder to your home folder, "
                        "run ./setup.sh again, then turn the schedule on.")
    data = content(at, limit, command)
    (ROOT / "logs").mkdir(exist_ok=True)
    plist_path().parent.mkdir(parents=True, exist_ok=True)
    _launchctl("bootout", f"{_domain()}/{LABEL}")
    plist_path().write_bytes(plistlib.dumps(data))
    r = _launchctl("bootstrap", _domain(), str(plist_path()))
    if r.returncode:
        plist_path().unlink()
        raise ToolError(f"macOS did not accept the schedule: {r.stderr.strip()}")


def off():
    _launchctl("bootout", f"{_domain()}/{LABEL}")
    plist_path().unlink(missing_ok=True)


def status():
    if not plist_path().is_file():
        return "off"
    data = plistlib.loads(plist_path().read_bytes())
    t = data["StartCalendarInterval"]
    what = "autopilot (applies, connects, drafts)" if "run" in data["ProgramArguments"] else "scan only (reads and scores)"
    running = _launchctl("print", f"{_domain()}/{LABEL}").returncode == 0
    return f"{what}, every day at {t['Hour']:02d}:{t['Minute']:02d}" + ("" if running else " (saved, but not active; turn it on again)")


def wait_online(minutes=10):
    """A Mac that has just woken up may need a moment to connect."""
    for _ in range(minutes * 6):
        try:
            socket.create_connection(("www.instahyre.com", 443), timeout=5).close()
            return
        except OSError:
            time.sleep(10)
    raise ToolError("No internet connection.")
