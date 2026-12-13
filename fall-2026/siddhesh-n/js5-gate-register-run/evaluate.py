import json
import hashlib
import html
import re
import urllib.request
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from score import score

BOARDS = {
    "stripe": "https://boards-api.greenhouse.io/v1/boards/stripe/jobs?content=true",
    "airbnb": "https://boards-api.greenhouse.io/v1/boards/airbnb/jobs?content=true"
}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

opener = urllib.request.build_opener(NoRedirect)

reports = sorted(Path("evidence").glob("collection-*.json"))

if not reports:
    raise SystemExit("No collection report. Run collect.py first.")

report = json.loads(reports[-1].read_text())

if any(b["status"] != "success" for b in report["boards"]):
    raise SystemExit("Latest collection is incomplete.")

run_id = report["run_id"]
snapshot_dir = Path("data/raw") / run_id

results = []
counts = Counter()

for board in report["boards"]:
    company = board["company"]

    if company not in BOARDS:
        raise SystemExit("Unknown board refused.")

    source = snapshot_dir / f"{company}.json"
    snapshot = source.read_bytes()

    if hashlib.sha256(snapshot).hexdigest() != board["snapshot_sha256"]:
        raise SystemExit("Snapshot fingerprint mismatch.")

    original = json.loads(snapshot)

    print(f"\nEvaluating {company.upper()}...")

    request = urllib.request.Request(
        BOARDS[company],
        headers={
            "User-Agent": "INFO7375-JS5-StudentResearch/1.0",
            "Accept": "application/json"
        }
    )

    with opener.open(request, timeout=30) as response:
        current = json.load(response)["jobs"]

    lookup = {str(job["id"]): job for job in current}

    for old in original:
        job = lookup.get(str(old["id"]))

        record = {
            "company": company,
            "id": old["id"],
            "title": old["title"],
            "location": old["location"],
            "url": old["url"],
            "description_sha256": old["description_sha256"]
        }

        if job is None:
            decision = "defer"
            record["reason"] = "Missing from current board"

        else:
            content = job.get("content") or ""
            fingerprint = hashlib.sha256(
                content.encode("utf-8")
            ).hexdigest()

            location = (job.get("location") or {}).get("name", "")

            changed = (
                fingerprint != old["description_sha256"]
                or job.get("title", "") != old["title"]
                or location != old["location"]
                or job.get("absolute_url", "") != old["url"]
            )

            if changed:
                decision = "defer"
                record["reason"] = "Posting changed since collection"

            else:
                text = html.unescape(content)
                text = re.sub(r"<[^>]+>", " ", text)
                text = " ".join(text.split())

                outcome = score(old["title"], text)

                record["score"] = outcome["score"]
                record["mentions"] = outcome.get("mentions", {})
                record["title_match"] = outcome.get("title_match")

                if outcome["decision"] == "keep":
                    decision = "keep"
                elif outcome["decision"] == "reject":
                    decision = "skip"
                else:
                    decision = "defer"

                record["reason"] = outcome.get(
                    "reason", "JS4 baseline scoring"
                )

        record["decision"] = decision
        counts[decision] += 1
        results.append(record)

total = len(results)

if total == 0:
    raise SystemExit("No postings to evaluate.")

skip_rate = round(counts["skip"] / total * 100, 2)

evaluation_id = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

summary = {
    "evaluation_id": evaluation_id,
    "collection_id": run_id,
    "mode": "Real public postings - JS4 baseline",
    "total_evaluated": total,
    "kept": counts["keep"],
    "skipped": counts["skip"],
    "deferred": counts["defer"],
    "skip_rate_percent": skip_rate,
    "meets_skip_target": counts["skip"] * 2 >= total
}

output = Path("evidence") / f"baseline-{evaluation_id}.json"

output.write_text(
    json.dumps(
        {"summary": summary, "results": results},
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\n================================")
print("JS4 BASELINE EVALUATION")
print("================================")
print("Total evaluated:", total)
print("Kept:", counts["keep"])
print("Skipped:", counts["skip"])
print("Deferred:", counts["defer"])
print("Skip rate:", skip_rate, "%")
print("Meets 50% target:", summary["meets_skip_target"])
print("Evidence:", output)
