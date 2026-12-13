import json
import hashlib
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BOARDS = {
    "stripe": "https://boards-api.greenhouse.io/v1/boards/stripe/jobs?content=true",
    "airbnb": "https://boards-api.greenhouse.io/v1/boards/airbnb/jobs?content=true"
}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

opener = urllib.request.build_opener(NoRedirect)

timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

raw_dir = Path("data/raw") / timestamp
raw_dir.mkdir(parents=True, exist_ok=False)

evidence_dir = Path("evidence")
evidence_dir.mkdir(exist_ok=True)

summary = []
total = 0

for company, url in BOARDS.items():

    print(f"\nCollecting jobs from {company.upper()}...")

    try:
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "INFO7375-JS5-StudentResearch/1.0",
                "Accept": "application/json"
            }
        )

        with opener.open(request, timeout=30) as response:
            raw = response.read()
            status = response.status

        collected_at = datetime.now(timezone.utc).isoformat()

        payload = json.loads(raw)
        jobs = payload.get("jobs")

        if not isinstance(jobs, list):
            raise ValueError("Invalid jobs response")

        if not jobs:
            raise ValueError("Empty job board response")

        if not all(isinstance(job, dict) and job.get("id")
                   for job in jobs):
            raise ValueError("Missing posting ID")

        # Save a limited local snapshot without full descriptions.
        records = []

        for job in jobs:
            records.append({
                "id": job["id"],
                "company": company,
                "title": job.get("title", ""),
                "location": (job.get("location") or {}).get("name", ""),
                "url": job.get("absolute_url", ""),
                "updated_at": job.get("updated_at", ""),
                "collected_at": collected_at,
                "description_sha256": hashlib.sha256(
                    (job.get("content") or "").encode("utf-8")
                ).hexdigest()
            })

        snapshot = json.dumps(
            records, indent=2, ensure_ascii=False
        ).encode("utf-8")

        output = raw_dir / f"{company}.json"
        output.write_bytes(snapshot)

        summary.append({
            "company": company,
            "source": url,
            "collected_at": collected_at,
            "http_status": status,
            "job_count": len(records),
            "response_sha256": hashlib.sha256(raw).hexdigest(),
            "snapshot_sha256": hashlib.sha256(snapshot).hexdigest(),
            "status": "success"
        })

        total += len(records)

        print("HTTP status:", status)
        print("Jobs collected:", len(records))
        print("Saved:", output)

    except Exception as error:
        print("Collection failed:", error)

        summary.append({
            "company": company,
            "source": url,
            "attempted_at": datetime.now(timezone.utc).isoformat(),
            "status": "failed",
            "error": str(error)
        })

report = {
    "run_id": timestamp,
    "mode": "real public board collection",
    "total_jobs": total,
    "boards": summary
}

report_path = evidence_dir / f"collection-{timestamp}.json"

report_path.write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("\n--------------------------------")
print("COLLECTION SUMMARY")
print("--------------------------------")
print("Total jobs collected:", total)
print("Evidence saved:", report_path)
print("Snapshot folder:", raw_dir)

if any(board["status"] != "success" for board in summary):
    raise SystemExit("Incomplete collection. Review failures.")
