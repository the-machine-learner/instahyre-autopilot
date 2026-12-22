"""Fit score, wrong-field check, salary from the posting, and lead tier. Everything personal comes from profile.yaml."""
import html
import re

SENIOR = re.compile(r"\b(senior|sr|lead|tl|staff|principal|sde[\s-]?(2|3|ii|iii)|engineer (ii|iii))\b")
GENERIC = {"the", "and", "of", "at", "in", "for", "pvt", "ltd", "private", "limited", "inc", "india", "technologies",
           "technology", "solutions", "company", "group", "labs", "co", "corp", "corporation", "global", "services"}


def strip_html(s):
    s = re.sub(r"<(br|/p|/li|li)[^>]*>", "\n", s or "")
    return html.unescape(re.sub(r"<[^>]+>", " ", s)).strip()


def norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def tokens(s):
    return {t for t in re.findall(r"[a-z0-9+#.]+", (s or "").lower()) if len(t) > 1 and t not in GENERIC}


def role_for(job_title, profile):
    for r in profile.get("roles") or []:
        if re.search(r["match"], norm(job_title)):
            return r
    return None


def my_title(job_title, profile):
    role = role_for(job_title, profile) or (profile.get("roles") or [{"title": "Professional"}])[-1]
    senior = profile.get("add_senior") and SENIOR.search(norm(job_title)) and not role["title"].lower().startswith("senior")
    return ("Senior " if senior else "") + role["title"]


def wrong_field(job, profile):
    """Reason this job looks like a different field, or None."""
    for pat in profile.get("skip_titles") or []:
        if re.search(pat, norm(job["job_title"])):
            return f"title matches your skip rule {pat}"
    kws = [norm(k) for k in job["keywords"]]
    if kws and not any(k in profile["skills"] for k in kws):
        other = [k for k in kws if k in profile["other_field_skills"]]
        return "main skills are " + ", ".join(other) if other else "unclear: none of the listed skills match yours"
    return None


def fit(job, profile):
    """0-100: core skills 40, role 25, experience 20, domain words 10, location 5."""
    kws = [norm(k) for k in job["keywords"]]
    matched = [k for k in kws if k in profile["skills"]]
    core = 40 * min(1.0, len(matched) / max(1.0, 0.6 * len(kws))) if kws else 20
    role = 25 if role_for(job["job_title"], profile) else 0
    lo, hi, yrs = job.get("exp_min"), job.get("exp_max"), float(profile["years"])
    want_lo, want_hi = (profile.get("looking_for") or {}).get("experience_range") or (yrs - 1, yrs + 1)
    if lo is None:
        exp = 12
    elif lo <= want_hi and (hi is None or hi >= want_lo):
        exp = 20
    elif want_hi < lo <= want_hi + 1:
        exp = 12
    else:
        exp = 4
    desc = norm(job["description"])
    domain = min(10, 2.5 * sum(bool(re.search(rf"\b{re.escape(w)}", desc)) for w in profile["domain_keywords"]))
    locs = norm(" ".join(job["locations"]))
    loc = 5 if job.get("accept_outstation") or any(g in locs for g in profile["locations"]) else 0
    detail = (f"skills {round(core)}/40 ({len(matched)} of {len(kws)}), role {role}/25, experience {exp}/20, "
              f"domain {round(domain)}/10, location {loc}/5")
    return round(core + role + exp + domain + loc), detail


def salary_from_text(text):
    """Salary in lakhs, only when the posting states it."""
    n, unit = r"(\d{1,3}(?:\.\d+)?)", r"(?:lpa|lakhs?|lacs?)\b"
    m = re.search(rf"{n}\s*(?:lpa|lakhs?|lacs?)?\s*(?:-|to|–)\s*{n}\s*{unit}", text.lower())
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2
    m = re.search(rf"{n}\s*{unit}", text.lower())
    return float(m.group(1)) if m else None


def in_house(job):
    """True when the recruiter works at the hiring company itself, not an agency."""
    r, c = tokens(job.get("recruiter_company")), tokens(job["company"])
    return bool(r and c and (r <= c or c <= r))


def tier(job, cfg):
    """Returns (tier, reason). low / medium / high / ultra.

    The posting date comes from the same job on LinkedIn (Instahyre shows none). Without it a lead stops at medium,
    unless the recruiter works at the hiring company itself and was found on LinkedIn."""
    t, f, sal, age = cfg["tiers"], job.get("fit") or 0, job.get("salary"), job.get("age_days")
    if f < t["medium"]["fit"]:
        return "low", f"fit {f} is below {t['medium']['fit']}"
    if age is not None and age > t["medium"]["max_age"]:
        return "low", f"posted {age} days ago, older than {t['medium']['max_age']} days"
    if age is not None:
        when = f"posted {age} day{'' if age == 1 else 's'} ago"
    elif in_house(job) and job.get("recruiter_url"):
        age, when = 0, "no posting date, but the recruiter works at the company and is on LinkedIn"
    elif in_house(job):
        return "medium", "no posting date; can go up once the in-house recruiter is found on LinkedIn"
    else:
        return "medium", "no posting date and the recruiter is not in-house; can go up if the job is found on LinkedIn"
    if sal is None:
        return "medium", f"{when}; salary unknown"
    for name in ("ultra", "high"):
        if age <= t[name]["max_age"] and f >= t[name]["fit"] and sal >= t[name]["salary"]:
            return name, f"fit {f}, {sal:g}L, {when}"
    h, misses = t["high"], []
    if f < h["fit"]:
        misses.append(f"fit {f} is below {h['fit']}")
    if sal < h["salary"]:
        misses.append(f"{sal:g}L is below {h['salary']}L")
    if age > h["max_age"]:
        misses.append(f"posted {age} days ago, older than {h['max_age']} days")
    return "medium", "; ".join(misses)
