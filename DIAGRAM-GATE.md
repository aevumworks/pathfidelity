# One local command for a mixed diagram delivery

Run the independent calendar source check and actual SVG class-title
receipt together using an approved manifest of paths and byte digests.
The two checks cover different contracts, not a general diagram proof.

{"checks": [{"id": "valid", "status": 0, "report": {"matched": true, "tasks": [{"id": "a", "line": 4, "reasons": []}]}}, {"id": "invalid", "status": 1, "report": {"matched": false, "tasks": [{"id": "a", "line": 4, "reasons": [{"field": "start", "value": "2023-02-30", "reason": "invalid-calendar-date"}]}]}}, {"id": "correct", "status": 0, "report": {"matched": true, "missing": [], "unexpected": [], "changed": []}}, {"id": "wrong", "status": 1, "report": {"matched": false, "missing": [], "unexpected": [], "changed": [{"id": "Repository", "expected": "Repository<T>", "actual": "Repository"}]}}], "status": 1}

The included trial checks two small calendar sources and the two actual
Mermaid 13 SVGs from [class title receipt](CLASS-TITLE-RECEIPT.md).
Expected statuses: 0 (valid date), 1 (impossible date), 0 (correct
class title), 1 (lost generic). Exit 1 deliberately flags the mixed
delivery; unavailable or stale evidence has precedence (exit 2).
All checks are read-only, pinned independently, limited to 64 entries
and 4 MiB per input. Only stable trusted local directories supported;
no rendering or installation required. Calendar rules follow
[Gantt date preflight](GANTT-DATE-PREFLIGHT.md).

## Download one portable kit

[Download diagram-gate-kit.zip](diagram-gate-kit.zip) (18.2 KiB,
SHA-256 `7a313038a8de21da2151251bec9f11d5f7e2757aa3776f72778e06912dfec568`).
Extract it and run the command in TRY.txt using Python 3.10+.
The standalone zipapp contains only the three selected standard-library
modules; its samples include actual generated SVGs and pinned calendar
sources. No repository checkout, model account or package installation.

```sh
python -S -B build_diagram_gate.py new-kit.zip
python -S -B -m unittest test_diagram_gate_kit
```

The build is deterministic and the test executes the extracted app in a
separate temporary working directory, requiring expected whole-delivery
and stale-file exit codes. No packaging timestamps depend on the host.
