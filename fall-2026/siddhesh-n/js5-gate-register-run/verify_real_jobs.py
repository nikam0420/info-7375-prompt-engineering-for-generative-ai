import json
import re
import html
import hashlib
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

folder = Path("evidence")

report = json.loads(
    (folder / "refined-shortlist.json").read_text()
)

candidates = [
    job for job in report["results"]
    if job["refined_decision"] == "REVIEW"
]

if not candidates:
    raise SystemExit("No review candidates.")

if len(candidates) > 5:
    raise SystemExit("Attention budget exceeded.")

if any(job["company"] != "stripe" for job in candidates):
    raise SystemExit("Unexpected board. Review required.")

URL = (
    "https://boards-api.greenhouse.io/"
    "v1/boards/stripe/jobs?content=true"
)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

opener = urllib.request.build_opener(NoRedirect)

request = urllib.request.Request(
    URL,
    headers={
        "User-Agent": "INFO7375-JS5-StudentResearch/1.0",
        "Accept": "application/json"
    }
)

with opener.open(request, timeout=30) as response:
    raw = response.read()
    payload = json.loads(raw)

checked_at = datetime.now(timezone.utc).isoformat()

lookup = {
    str(job["id"]): job
    for job in payload["jobs"]
}

verification = []

for candidate in candidates:

    job_id = str(candidate["id"])
    current = lookup.get(job_id)

    print("\n========================================")
    print("ID:", job_id)
    print("TITLE:", candidate["title"])
    print("LOCATION:", candidate["location"])
    print("URL:", candidate["url"])

    record = {
        "id": job_id,
        "company": candidate["company"],
        "title": candidate["title"],
        "location": candidate["location"],
        "url": candidate["url"],
        "checked_at": checked_at
    }

    if current is None:
        record["status"] = "MISSING_FROM_BOARD"
        record["decision"] = "DEFER"

        print("STATUS: Missing from current board")

        verification.append(record)
        continue

    content = current.get("content") or ""

    current_hash = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    unchanged = (
        current_hash == candidate["description_sha256"]
        and current.get("title") == candidate["title"]
        and current.get("absolute_url") == candidate["url"]
        and (current.get("location") or {}).get("name")
        == candidate["location"]
    )

    record["status"] = (
        "PRESENT_UNCHANGED" if unchanged
        else "PRESENT_CHANGED"
    )

    record["description_sha256"] = current_hash
    record["decision"] = (
        "AWAITING_HUMAN_REVIEW" if unchanged
        else "DEFER"
    )

    print("STATUS:", record["status"])

    text = html.unescape(content)

    text = re.sub(
        r"</(?:li|p|div|h[1-6])>|<br\s*/?>",
        "\n",
        text,
        flags=re.I
    )

    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)

    lines = [
        " ".join(line.split())
        for line in text.splitlines()
        if line.strip()
    ]

    experience = [
        line for line in lines
        if re.search(
            r"\b\d+\+?\s*(?:-|to)?\s*\d*\+?\s*years?\b",
            line,
            re.I
        )
    ]

    eligibility = [
        line for line in lines
        if re.search(
            r"sponsorship|work authorization|"
            r"authorized to work|visa",
            line,
            re.I
        )
    ]

    technical = [
        line for line in lines
        if re.search(
            r"\bSQL\b|\bPython\b|ETL|"
            r"data pipelines|data modeling|"
            r"Tableau|dashboard",
            line,
            re.I
        )
    ]

    print("\nEXPERIENCE REQUIREMENTS:")

    if experience:
        for line in experience[:5]:
            print("-", line[:350])
    else:
        print("No explicit experience pattern detected.")

    print("\nAUTHORIZATION INFORMATION:")

    if eligibility:
        for line in eligibility[:3]:
            print("-", line[:350])
    else:
        print("No explicit authorization statement detected.")

    print("\nTECHNICAL REQUIREMENTS:")

    for line in technical[:5]:
        print("-", line[:350])

    record["experience_pattern_count"] = len(experience)
    record["eligibility_pattern_count"] = len(eligibility)
    record["technical_pattern_count"] = len(technical)

    verification.append(record)

output = {
    "mode": "Real public board verification",
    "checked_at": checked_at,
    "source": URL,
    "response_sha256": hashlib.sha256(raw).hexdigest(),
    "candidate_count": len(candidates),
    "results": verification,
    "limitation": (
        "Board presence does not guarantee hiring availability. "
        "Human review is required for eligibility and suitability."
    )
}

path = folder / "real-job-verification.json"

path.write_text(
    json.dumps(output, indent=2, ensure_ascii=False)
)

print("\n========================================")
print("Verification completed.")
print("Evidence saved:", path)
print("No applications or messages sent.")
