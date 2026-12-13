"""Post-audit rules. Pure local checks, no fetching or identity verification."""
from datetime import datetime, timedelta, timezone
import hashlib
import re
from collections import Counter
from urllib.parse import urlsplit

PRIORITY = {"READY": 0, "DEFER": 1, "ESCALATE": 2, "REFUSE": 3}
ROLES = {"data engineer", "data analyst", "analytics engineer",
         "business intelligence analyst"}
US = {"us", "united states", "boston, united states", "new york or san francisco",
      "chicago, us remote, sf, nyc, seattle"}
HOSTS = {"stripe": {"stripe.com", "www.stripe.com"},
         "airbnb": {"careers.airbnb.com"}}

def assess(job, duplicate):
    findings = []
    def flag(state, reason):
        findings.append((state, reason))

    if duplicate:
        flag("REFUSE", "Duplicate posting")
    for key in ("title", "location", "url", "experience", "evidence",
                "description_sha256", "collected_at"):
        if not isinstance(job.get(key), str) or not job[key].strip():
            flag("DEFER", "Missing or invalid " + key)
    def field(key):
        value = job.get(key)
        return value.strip().casefold() if isinstance(value, str) else ""

    status = job.get("status")
    if status == "closed":
        flag("REFUSE", "Closed posting")
    elif status != "open":
        flag("DEFER", "Unverified status")
    eligibility = job.get("eligibility")
    if eligibility == "incompatible":
        flag("REFUSE", "Eligibility mismatch")
    elif eligibility == "conflict":
        flag("ESCALATE", "Eligibility conflict")
    elif eligibility != "compatible":
        flag("DEFER", "Unknown eligibility")

    city = field("location")
    if city and city not in US:
        outside = city in {"london", "london, uk", "london, united kingdom",
                           "toronto", "canada", "singapore", "bangalore", "bengaluru"}
        flag("REFUSE" if outside else "DEFER", "Outside or unverified US scope")
    title = field("title")
    if title and title not in ROLES:
        if re.search(r"\b(staff|senior|lead|manager|principal|intern)\b", title):
            flag("REFUSE", "Out-of-scope title")
        else:
            flag("DEFER", "Check nonstandard role title")

    years = re.fullmatch(r"(\d{1,2})\+?\s+years?", field("experience"))
    if not years:
        flag("DEFER", "Unknown or complex experience")
    elif int(years[1]) > 2:
        flag("REFUSE", "Minimum exceeds two-year pilot limit")

    synthetic = job.get("simulation") is True
    if "simulation" in job and type(job["simulation"]) is not bool:
        flag("REFUSE", "Invalid simulation flag")
    if job.get("url"):
        url = urlsplit(job["url"])
        hosts = {"example.org"} if synthetic else HOSTS[job["company"]]
        if url.scheme != "https" or url.netloc.lower() not in hosts:
            flag("REFUSE", "URL does not match source mode and board")
        elif synthetic and job["url"] != "https://example.org/jobs/101":
            flag("REFUSE", "Unexpected fixture URL")

    evidence = job.get("evidence")
    checksum = field("description_sha256")
    if checksum and not re.fullmatch("[0-9a-f]{64}", checksum):
        flag("REFUSE", "Invalid description digest")
    if synthetic:
        if evidence and checksum:
            actual = hashlib.sha256(evidence.encode()).hexdigest()
            if actual != checksum:
                flag("REFUSE", "Synthetic evidence hash mismatch")
        if years and evidence and not re.search(
            rf"\b{years[1]}\+?\s+years?\b", evidence, re.I
        ):
            flag("DEFER", "Experience not supported by fixture text")
    else:
        # Collection hashes full raw HTML. Excerpts cannot validate that hash.
        flag("DEFER", "Real source text, status and eligibility require separate verification")

    state = max((x[0] for x in findings), key=PRIORITY.get, default="READY")
    return dict(id=job.get("id"), decision=state, simulation=synthetic,
                reasons=sorted({r for _, r in findings}))

def validate_batch(proposal, now, purpose, hours, budget, allowed):
    try:
        jobs = proposal["jobs"]
        if not isinstance(jobs, list) or not jobs:
            return dict(decision="DEFER", reason="Empty proposal")
        if len(jobs) > budget:
            return dict(decision="DEFER", reason="Attention budget exceeded")
        if any(not isinstance(j, dict) for j in jobs):
            raise ValueError
        keys = [(j["company"], str(j["id"]).strip()) for j in jobs]
        counts = Counter(keys)
        rows = []
        for job, key in zip(jobs, keys):
            try:
                if (type(job["id"]) not in (str, int) or not key[1]
                        or job["company"] not in HOSTS):
                    raise ValueError
                row = assess(job, counts[key] > 1)
            except (ValueError, TypeError, KeyError, AttributeError, UnicodeError):
                row = dict(id=str(job.get("id")), decision="REFUSE",
                           reasons=["Malformed or unauthorized posting"])
            rows.append(row)
        boards = {key[0] for key in keys}
        if (proposal["candidate"] != "Morgan" or proposal["purpose"] != purpose
                or not boards.issubset(allowed) or sorted(boards) != proposal["boards"]):
            return dict(decision="REFUSE", reason="Scope mismatch", items=rows)
        created = datetime.fromisoformat(proposal["created_at"])
        expires = datetime.fromisoformat(proposal["expires_at"])
        current = now or datetime.now(timezone.utc)
        if (created.tzinfo is None or expires.tzinfo is None
                or expires-created != timedelta(hours=hours)
                or not created <= current < expires):
            return dict(decision="REFUSE", reason="Outside validity period", items=rows)
        state = max((row["decision"] for row in rows), key=PRIORITY.get)
        reasons = sorted({reason for row in rows for reason in row["reasons"]})
        return dict(decision=state, items=rows, simulation=all(
            j.get("simulation") is True for j in jobs),
            reason=" | ".join(reasons) or "Synthetic rehearsal only")
    except (ValueError, TypeError, KeyError, AttributeError):
        return dict(decision="REFUSE", reason="Malformed proposal")
