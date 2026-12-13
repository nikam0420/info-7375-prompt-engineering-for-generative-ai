import json
import csv
import random
from pathlib import Path
from datetime import datetime, timezone

reports = sorted(Path("evidence").glob("baseline-*.json"))

if not reports:
    raise SystemExit("Run evaluate.py successfully first.")

report = json.loads(reports[-1].read_text())
records = report["results"]

if len(records) < 20:
    raise SystemExit("Insufficient postings for a 20-row sample.")

output = Path("evidence/human_review.csv")
manifest = Path("evidence/sample_manifest.json")

if output.exists() or manifest.exists():
    raise SystemExit("Sample already exists. Resampling refused.")

seed = 7375
rng = random.Random(seed)

records = sorted(
    records,
    key=lambda r: (r["company"], str(r["id"]))
)

sample = rng.sample(records, 20)

with output.open("x", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    writer.writerow([
        "sample_id",
        "company",
        "posting_id",
        "title",
        "location",
        "url",
        "human_verdict",
        "human_reason"
    ])

    for i, job in enumerate(sample, 1):
        writer.writerow([
            i,
            job["company"],
            job["id"],
            job["title"],
            job["location"],
            job["url"],
            "",
            ""
        ])

metadata = {
    "created_at": datetime.now(timezone.utc).isoformat(),
    "seed": seed,
    "population": len(records),
    "sample_size": 20,
    "source": reports[-1].name,
    "selection": "Uniform random sample without replacement",
    "agent_decisions_hidden": True,
    "sampled_ids": [
        [r["company"], r["id"]] for r in sample
    ]
}

manifest.write_text(json.dumps(metadata, indent=2))

print("Blind evaluation sheet created successfully.")
print("Population:", len(records))
print("Sample size:", len(sample))
print("Random seed:", seed)
print("Agent decisions hidden.")
print("Output:", output)
