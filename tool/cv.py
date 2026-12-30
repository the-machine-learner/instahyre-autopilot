"""Picks the CV for a job, and builds a tweaked copy when the person has turned tweaks on.

A tweak can only change the title and summary, reorder or hide what is on the CV, and add skills the person listed
in extra_skills. config.yaml sets how much is allowed. A tweaked CV is used only after the person confirms it."""
import copy
import hashlib
import html
import re
import shutil
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright

from . import browser, score
from .store import ROOT, ToolError, load_yaml

LEVELS = {"none": set(), "light": {"title", "skills_first", "add_skills"}}
LEVELS["full"] = LEVELS["light"] | {"summary", "bullets_first", "hide_bullets"}
OFF = "CV tweaks are off. The person can turn them on with cv_tweaks in config.yaml."
CSS = """@page{size:A4;margin:14mm 15mm} body{font:10.5pt/1.38 Helvetica,Arial,sans-serif;color:#111;margin:0}
h1{font-size:20pt;margin:0} .t{font-size:12pt;font-weight:bold;margin:1mm 0} .c{color:#444;font-size:9.5pt}
h2{font-size:11pt;border-bottom:1px solid #999;margin:4.5mm 0 1.5mm;padding-bottom:.6mm} p{margin:1.5mm 0}
.e{display:flex;justify-content:space-between;gap:5mm;font-weight:bold;margin-top:2mm;break-after:avoid}
.e span:last-child{white-space:nowrap;font-weight:normal} ul{margin:1mm 0;padding-left:5mm} li{margin:.6mm 0;break-inside:avoid}"""


def rules(cfg):
    r = dict({"level": "none", "max_changes": 4, "max_added_skills": 2}, **(cfg.get("cv_tweaks") or {}))
    r["level"] = str(r["level"] or "none").lower()
    if r["level"] not in LEVELS:
        raise ToolError(f"cv_tweaks level must be one of: {', '.join(LEVELS)}")
    return r


def files(profile):
    """All uploaded CVs as {name: path}. Raises if one is missing or a role points to an unknown CV."""
    cvs = profile.get("cvs") or {}
    if "default" not in cvs:
        raise ToolError("profile.yaml needs a default CV under cvs.")
    out = {}
    for name, f in cvs.items():
        p = ROOT / str(f)
        if not p.is_file() or p.suffix.lower() != ".pdf":
            raise ToolError(f"CV '{name}' not found: {f}. Put the PDF in the cv folder and set it under cvs in profile.yaml.")
        out[str(name)] = p
    for r in profile.get("roles") or []:
        if r.get("cv") and r["cv"] not in out:
            raise ToolError(f"The role {r['title']} uses the CV '{r['cv']}', which is not listed under cvs.")
    return out


def folder(job_id):
    return ROOT / "data" / "cv" / str(job_id)


def attachment_name(profile):
    return (re.sub(r"\W+", "_", profile["name"]).strip("_") or "CV") + ".pdf"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pick(job, profile):
    """(path, description, confirmed). A tweaked CV wins, then a choice made for this job, then the role's CV, then default."""
    d = folder(job["job_id"])
    if (d / "cv.pdf").is_file():
        ok = (d / "approved").is_file() and (d / "approved").read_text() == digest(d / "cv.pdf")
        return d / "cv.pdf", "tweaked for this job" + ("" if ok else ", NOT confirmed yet"), ok
    cvs = files(profile)
    role = score.role_for(job["job_title"], profile) or {}
    name = job.get("cv_choice") or role.get("cv") or "default"
    if name not in cvs:
        raise ToolError(f"There is no CV called '{name}'. You have: {', '.join(cvs)}")
    return cvs[name], f"your '{name}' CV, unchanged", True


def base():
    if not (ROOT / "cv" / "base.yaml").is_file():
        raise ToolError("CV tweaks need an editable copy of the CV in cv/base.yaml. Make it from the PDF, following "
                        "templates/cv_base.example.yaml, and confirm it with the person.")
    b = load_yaml("cv/base.yaml")
    missing = [k for k in ("name", "title", "contact", "summary", "skills", "sections") if not b.get(k)]
    if missing:
        raise ToolError("cv/base.yaml is missing: " + ", ".join(missing))
    return b


def bullets(cv):
    return [b for s in cv["sections"] for e in s.get("entries") or [] for b in e.get("bullets") or []]


def _first(items, front):
    return [x for x in front if x in items] + [x for x in items if x not in front]


def tweak(cv, t, cfg):
    """Returns (new cv, list of changes in words). Refuses anything outside the person's limits."""
    r, t = rules(cfg), {k: v for k, v in (t or {}).items() if v}
    if r["level"] == "none":
        raise ToolError(OFF)
    known = LEVELS["full"]
    bad = set(t) - LEVELS[r["level"]]
    if bad:
        raise ToolError(f"Not allowed at level '{r['level']}': {', '.join(sorted(bad))}" if bad <= known
                        else f"Unknown tweak: {', '.join(sorted(bad - known))}. Known: {', '.join(sorted(known))}")
    for k in ("skills_first", "add_skills", "bullets_first", "hide_bullets"):
        t[k] = list(dict.fromkeys(t.get(k) or []))
    new, changes = copy.deepcopy(cv), []
    all_skills, all_bullets = [s for g in cv["skills"].values() for s in g], bullets(cv)
    extra = cv.get("extra_skills") or {}
    for items, allowed, what in ((t["add_skills"], extra, "extra_skills"), (t["skills_first"], all_skills, "the CV's skills"),
                                 (t["bullets_first"] + t["hide_bullets"], all_bullets, "the CV's bullets")):
        wrong = [x for x in items if x not in allowed]
        if wrong:
            raise ToolError(f"Not in {what}, so it cannot be used: {'; '.join(map(str, wrong))}")
    if len(t["add_skills"]) > r["max_added_skills"]:
        raise ToolError(f"At most {r['max_added_skills']} added skills are allowed per CV.")
    for k in ("title", "summary"):
        if t.get(k) and t[k] != cv[k]:
            new[k] = str(t[k])
            changes.append(f"{k}: \"{cv[k]}\" -> \"{t[k]}\"")
    if t["skills_first"]:
        new["skills"] = {g: _first(s, t["skills_first"]) for g, s in new["skills"].items()}
        changes.append("skills moved to the front: " + ", ".join(t["skills_first"]))
    for s in t["add_skills"]:
        if s not in all_skills:
            new["skills"].setdefault(extra[s], []).append(s)
            changes.append(f"skill added: {s}")
    for sec in new["sections"]:
        for e in sec.get("entries") or []:
            if e.get("bullets"):
                e["bullets"] = [b for b in _first(e["bullets"], t["bullets_first"]) if b not in t["hide_bullets"]]
    changes += [f"bullet moved up: {b}" for b in t["bullets_first"]] + [f"bullet hidden: {b}" for b in t["hide_bullets"]]
    if len(changes) > r["max_changes"]:
        raise ToolError(f"That is {len(changes)} changes; the limit is {r['max_changes']} per CV.")
    if not changes:
        raise ToolError("These tweaks change nothing.")
    return new, changes


def to_html(cv):
    h = lambda x: html.escape(str(x))  # noqa: E731
    out = [f"<h1>{h(cv['name'])}</h1><div class=t>{h(cv['title'])}</div><div class=c>{' | '.join(map(h, cv['contact']))}</div>",
           f"<p>{h(cv['summary'])}</p><h2>Skills</h2>"]
    out += [f"<p><b>{h(g)}:</b> {h(', '.join(map(str, s)))}</p>" for g, s in cv["skills"].items()]
    for sec in cv["sections"]:
        out.append(f"<h2>{h(sec['heading'])}</h2>")
        for e in sec.get("entries") or []:
            out.append(f"<div class=e><span>{h(e['title'])}</span><span>{h(e.get('dates', ''))}</span></div>")
            if e.get("bullets"):
                out.append("<ul>" + "".join(f"<li>{h(b)}</li>" for b in e["bullets"]) + "</ul>")
    return f"<!doctype html><meta charset=utf-8><title>{h(cv['name'])}</title><style>{CSS}</style>" + "".join(out)


def render(cv, out):
    """Writes the PDF with a hidden Chrome. Returns the number of pages."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, **browser.which())
        try:
            page = b.new_page()
            page.set_content(to_html(cv))
            page.pdf(path=str(out), prefer_css_page_size=True)
        finally:
            b.close()
    return len(re.findall(rb"/Type\s*/Page\b", out.read_bytes()))


def build(job_id, tweaks_file, cfg):
    if rules(cfg)["level"] == "none":
        raise ToolError(OFF)
    try:
        t = yaml.safe_load(Path(tweaks_file).read_text()) or {}
    except (OSError, yaml.YAMLError) as e:
        raise ToolError(f"Could not read the tweaks file: {e}")
    if not isinstance(t, dict):
        raise ToolError("The tweaks file must be a list of settings, such as title: Backend Engineer")
    new, changes = tweak(base(), t, cfg)
    reset(job_id)
    return folder(job_id) / "cv.pdf", render(new, folder(job_id) / "cv.pdf"), changes


def approve(job_id):
    p = folder(job_id) / "cv.pdf"
    if not p.is_file():
        raise ToolError("There is no tweaked CV for this job.")
    (p.parent / "approved").write_text(digest(p))


def reset(job_id):
    shutil.rmtree(folder(job_id), ignore_errors=True)
