import re
from pathlib import Path

root = Path.cwd().resolve()
documents = list(Path("packet").glob("*.md"))
documents += list(Path(".").glob("*.md"))

checked = 0
broken = []

for document in documents:
    content = document.read_text(encoding="utf-8")

    links = re.findall(
        r'\[[^\]]+\]\(([^)]+)\)',
        content
    )

    for link in links:
        if link.startswith(("http://", "https://", "#")):
            continue

        target = (
            document.parent / link.split("#")[0]
        ).resolve()

        checked += 1

        if (
            not target.is_relative_to(root)
            or not target.is_file()
            or target.stat().st_size == 0
        ):
            broken.append(f"{document} -> {link}")
        else:
            target.read_bytes()

print("===== LINK VERIFICATION =====")
print("Documents inspected:", len(documents))
print("Internal links checked:", checked)
print("Broken links:", len(broken))

for item in broken:
    print("BROKEN:", item)

if broken:
    raise SystemExit(1)

print("PASS: All detected internal file targets exist and are nonempty.")
