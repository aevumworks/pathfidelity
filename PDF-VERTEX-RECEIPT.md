# PDF annotation vertex delivery

[pypdf #4770](https://github.com/py-pdf/pypdf/issues/4770) reports decimal
vertices changing into integers. Native pypdf 6.21.4 and 7.4.2 each wrote
eight fictional Polygon/PolyLine annotations to real PDF files. Both
lost fractional vertices in all eight cases, despite matching decimal
rectangle bounds. Explicit FloatObject vertices preserved all eight
tested quarter-unit coordinate rosters per version.

Verify a produced PDF against an independently approved JSON plan:

```json
{"annotations":[{"page":0,"id":"mark","kind":"/Polygon","vertices":["10.5","10.25","30.5","40.25","50.5","20.75"],"rect":["10.5","10.25","50.5","40.25"]}]}
```

```sh
python -B pdf_vertex_receipt.py plan.json APPROVED_SHA256 delivered.pdf
```

The receipt checks exact parsed decimal numeric values and order, page
index, annotation subtype, named /NM identity, and /Rect independently.
It rejects missing, unexpected or duplicate polygon/polyline identities.
Other annotation classes are outside this roster; output is read only.
It does not check appearance streams, renderers, visual alignment,
physical measurements, surveying, approval, or signatures. It uses
the pypdf parser's numeric values, not lexical PDF token identity.

```sh
python -B pdf_vertex_native.py
python -S -B -m unittest test_pdf_vertex_receipt
```

The native replay writes synthetic PDFs in a temporary directory, then
invokes the actual CLI on each; it never touches a user's documents.
