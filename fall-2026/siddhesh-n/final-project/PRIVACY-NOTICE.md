# CheckedSQL — Public Release Privacy Notice

## Purpose

This distribution contains privacy-sanitized copies
of selected historical test execution records.

The original experimental evidence is preserved
separately by the project owner.

## Redactions performed

Local filesystem prefixes were replaced with neutral
placeholders in selected evidence text files.

The replacements cover:

- Personal macOS home-directory prefixes.
- Machine-specific temporary-directory prefixes.

The replacement labels are:

- `<USER_HOME>`
- `<TEMP_DIRECTORY>`

## Evidence integrity

The redaction process preserves the original
evidence fingerprints and records separate
fingerprints for sanitized copies.

Historical fingerprints continue to identify
the original evidence bytes.

They may differ from the corresponding sanitized
files distributed in this public release.

The historical fingerprint records were retained
to preserve experimental provenance.

The redaction manifest identifies affected files,
original fingerprints, public fingerprints and
known historical fingerprint references.

## Scope

The redaction procedure targets filesystem prefixes
within historical text evidence.

The procedure does not intentionally modify:

- Python implementation files.
- Automated test assertions.
- Financial calculation logic.
- Synthetic transaction fixtures.
- Recorded financial amounts.
- Original evaluation decisions.
- Model prompts.
- Human release decisions.

## Verification limitations

The public release is a derived submission copy.

Original private evidence and original Git history
remain separate from this distribution.

Pattern-based privacy inspection cannot guarantee
that every possible sensitive value has been identified.

## Supporting record

[Privacy redaction manifest](evidence/privacy/redaction-manifest.json)

## AI assistance

ChatGPT assisted with the privacy inspection,
redaction procedure and preparation of this notice.

## Recorded redaction summary

Original files inspected: 169

Evidence files sanitized: 24

Files with historical fingerprint references: 3

Original implementation revision: `fd57326651652f25ffda48aba9ac56b34b87a62f`
