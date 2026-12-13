import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

from gate import create_proposal, human_review

folder = Path("evidence/controlled-failure")
folder.mkdir(parents=True, exist_ok=True)

original_path = folder / "original.json"
approval_path = folder / "approval.json"

if original_path.exists() or approval_path.exists():
    raise SystemExit("Existing experiment found. Overwrite refused.")

now = datetime.now(timezone.utc)

description = "Data Engineer requiring 2 years of experience with SQL and ETL."

job = {
    "id": "TEST-101",
    "company": "stripe",
    "title": "Data Engineer",
    "location": "Boston, United States",
    "url": "https://example.org/jobs/101",
    "experience": "2 years",
    "evidence": description,
    "collected_at": now.isoformat(),
    "description_sha256": hashlib.sha256(
        description.encode()
    ).hexdigest(),
    "status": "open",
    "eligibility": "compatible",
    "simulation": True
}

proposal = create_proposal([job], now)

print("\nSYNTHETIC CONTROLLED EXPERIMENT")
print("No real employer action will occur.")

approval = human_review(proposal)

original_path.write_text(
    json.dumps(proposal, indent=2)
)

approval_path.write_text(
    json.dumps(approval, indent=2)
)

print("\nDecision:", approval["decision"])
print("Original proposal and decision saved.")
