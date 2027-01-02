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
