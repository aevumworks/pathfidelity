# Detect invalid calendar dates before rendering a Mermaid Gantt diagram

[Mermaid #9609](https://github.com/mermaid-js/mermaid/issues/9609)
reports that an invalid date is silently normalized and its placement
depends on the viewer's timezone. This matters for an agent-generated
plan because a visually plausible schedule can contain an impossible day.

An independent, read-only, dependency-free preflight checks an explicit
subset of Mermaid Gantt: `dateFormat YYYY-MM-DD`, section/title,
`todayMarker off`, one uniquely named explicit task per line with
calendar start and either positive whole-day duration or explicit
later end. Calendar dates use the Gregorian date type rather than
a permissive time parser. Relative dependencies, alternate formats,
excludes, inline statements, directives and other grammar are
unavailable rather than assumed safe.

```mermaid
gantt
dateFormat YYYY-MM-DD
section Work
Prepare :a, 2023-02-27, 2d
Paint :paint, 2023-02-30, 3d
```

```sh
python -S -B gantt_date_preflight.py plan.mmd --source-sha256 APPROVED_DIGEST
```

Exit 0 = dates in the selected profile valid; 1 = invalid calendar date
or end not later than start; 2 = unavailable/unsupported source.
This is not a general Mermaid syntax checker or a guarantee that
dependency calculations or actual rendering match an approved schedule.
The source is never changed; no silent date correction.

## Actual native SVG rendering experiment

Mermaid 13.0.0's public Node prepare/render API rendered six
synthetic diagrams with three valid and three impossible dates, in
UTC, Asia/Kolkata and America/New_York. All 18 parsed and rendered
without warnings; the independent preflight accepted all nine valid
controls and rejected all nine invalid dates. Rectangles were read from
the actual SVG. Relative target position (normalized by the two-day
anchor's width, approximately in days) for February 30 was 3.000,
3.228 and 2.788 respectively. Normal valid controls stayed invariant
across these tested timezones at the recorded precision. This is Node
native SVG evidence, not a browser screenshot or an exact date extraction
from the SVG. Pixel rounding explains small departures from integer
days for valid controls.

- [UTC](gantt-date-utc-observed.json)
- [Asia/Kolkata](gantt-date-kolkata-observed.json)
- [America/New_York](gantt-date-new-york-observed.json)

```sh
python -S -B -m unittest test_gantt_date_preflight
npm install --prefix /tmp/mermaid-fixture mermaid@13.0.0
TZ=UTC node gantt_date_native.mjs /tmp/mermaid-fixture
```
