"""Settings files and the local SQLite database (data/leads.sqlite)."""
import csv
import datetime as dt
import json
import sqlite3
from pathlib import Path

import yaml

from . import score

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = {
    "job_id": "INTEGER PRIMARY KEY", "employer_id": "INTEGER", "company": "TEXT", "job_title": "TEXT",
    "locations": "TEXT", "keywords": "TEXT", "exp_min": "INTEGER", "exp_max": "INTEGER", "description": "TEXT",
    "accept_outstation": "INTEGER", "recruiter_name": "TEXT", "recruiter_designation": "TEXT",
    "recruiter_company": "TEXT", "job_url": "TEXT", "found_at": "TEXT",
    "status": "TEXT",       # found, applied, check (no confirmation seen), dismissed, skipped
    "flag": "TEXT",         # why this job may be the wrong field
    "fit": "INTEGER", "fit_detail": "TEXT", "my_title": "TEXT", "salary": "REAL", "salary_source": "TEXT",
    "age_days": "INTEGER", "li_job_url": "TEXT", "tier": "TEXT", "tier_reason": "TEXT", "recruiter_url": "TEXT", "recruiter_email": "TEXT",
    "cv_choice": "TEXT", "outreach": "TEXT",     # connected, connected-no-note, pending, check, messaged
    "email_status": "TEXT",  # drafted, sent
}
CSV_COLUMNS = ["job_id", "tier", "tier_reason", "status", "outreach", "email_status", "company", "job_title", "fit", "salary", "salary_source",
               "age_days", "recruiter_name", "recruiter_company", "recruiter_url", "recruiter_email", "job_url"]
LISTS = ("locations", "keywords")


class ToolError(Exception):
    """A problem the user can fix. Printed without a traceback."""


def load_yaml(name):
    p = ROOT / name
    if not p.exists():
        raise ToolError(f"{name} is missing. Run ./setup.sh first.")
    try:
        return yaml.safe_load(p.read_text()) or {}
    except yaml.YAMLError as e:
        raise ToolError(f"{name} is not valid YAML: {e}")


def load():
    cfg, profile = load_yaml("config.yaml"), load_yaml("profile.yaml")
    profile["skills_line"] = [str(s) for s in profile.get("skills") or []]  # as written, for the email
    for k in ("skills", "locations", "domain_keywords", "other_field_skills"):
        profile[k] = [str(s).lower() for s in profile.get(k) or []]
    return cfg, profile


def connect():
    (ROOT / "data").mkdir(exist_ok=True)
    con = sqlite3.connect(ROOT / "data" / "leads.sqlite")
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE IF NOT EXISTS jobs (" + ", ".join(f"{k} {v}" for k, v in COLUMNS.items()) + ")")
    have = {r[1] for r in con.execute("PRAGMA table_info(jobs)")}
    for k in COLUMNS.keys() - have:  # database made by an older version
        con.execute(f"ALTER TABLE jobs ADD COLUMN {k} {COLUMNS[k]}")
    con.execute("CREATE TABLE IF NOT EXISTS events (at TEXT, job_id INTEGER, kind TEXT, detail TEXT)")
    return con


def _row(r):
    d = dict(r)
    for k in LISTS:
        d[k] = json.loads(d[k] or "[]")
    return d


def get(con, job_id):
    r = con.execute("SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    if not r:
        raise ToolError(f"Job {job_id} is not in the list. Run scan first.")
    return _row(r)


def known_ids(con):
    return {r[0] for r in con.execute("SELECT job_id FROM jobs")}


def all_jobs(con):
    order = "CASE tier WHEN 'ultra' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END, fit DESC"
    return [_row(r) for r in con.execute(f"SELECT * FROM jobs ORDER BY {order}")]


def save(con, row):
    row = {k: (json.dumps(v) if k in LISTS else v) for k, v in row.items() if k in COLUMNS}
    keys = list(row)
    con.execute(f"INSERT INTO jobs ({','.join(keys)}) VALUES ({','.join('?' * len(keys))}) ON CONFLICT(job_id) DO UPDATE SET "
                + ",".join(f"{k}=excluded.{k}" for k in keys), [row[k] for k in keys])
    con.commit()


def rescore(con, job, cfg):
    job["tier"], job["tier_reason"] = score.tier(job, cfg)
    save(con, job)
    return job


def log(con, job_id, kind, detail=""):
    con.execute("INSERT INTO events VALUES (?,?,?,?)",
                (dt.datetime.now().isoformat(timespec="seconds"), job_id, kind, str(detail)[:1000]))
    con.commit()


def count_today(con, kind):
    return con.execute("SELECT COUNT(*) FROM events WHERE kind=? AND at LIKE ?",
                       (kind, dt.date.today().isoformat() + "%")).fetchone()[0]


def export_csv(con):
    out = ROOT / "data" / "leads.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(CSV_COLUMNS)
        for r in all_jobs(con):
            w.writerow([r[c] for c in CSV_COLUMNS])
    return out
