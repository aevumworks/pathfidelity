# Verify generic class titles after Mermaid creates the SVG

[Mermaid #9595](https://github.com/mermaid-js/mermaid/issues/9595)
reports that a generic type can disappear when a reference precedes
its declaration. A diagram may still have its nodes, relationships
and members, making loss of the displayed type easy to miss.

A read-only independent receipt compares actual SVG class-node titles
against an approved map of identifiers and exact visible title strings.
It admits Mermaid 13's SVG profile: node groups with `data-id` and
one direct title text element, including nested tspan strings.
Unexpected or missing node IDs and changed titles are distinguished.
It is not a general UML schema, source parser, CSS/visibility evaluator,
relationship/member checker or general SVG accessibility verifier.

## Try the actual rendered files (no npm installation)

```sh
python -S -B class_title_receipt.py class-title-demo/wrong.svg class-title-demo/approved.json --plan-sha256 70cee4185568af7157c7138c4e426c1bc19d12321c7d459371d6d1a4ea2b0006
python -S -B class_title_receipt.py class-title-demo/correct.svg class-title-demo/approved.json --plan-sha256 70cee4185568af7157c7138c4e426c1bc19d12321c7d459371d6d1a4ea2b0006
```

The first exits 1 (Repository instead of Repository&lt;T&gt;), the
second exits 0. Both are actual Mermaid 13.0.0 Node SVG renders from
the adjacent .mmd files. The plan declares exact independent titles.
Use exit 2 for unsupported or unavailable evidence. Inputs are never
modified; 4 MiB file limit, at most 512 approved class identifiers.

## Actual native order experiment

Using Mermaid 13.0.0's public Node prepare/render API, three generic
names and four first-reference mechanisms (relationship, member,
bare class, namespace) were tested in both orders: 24 real SVG outputs.
All 12 reference-first outputs lost the generic type at parsing and
rendering. All 12 declaration-first comparison outputs preserved the
title. Preparation and rendering reported no warnings in the selected
fixtures. The independent XML receipt caught every mismatch and
accepted every control. See [actual records](class-title-observed.json).

Put explicit generic declarations before their other references in the
tested profile, then verify the rendered output. Arbitrary diagram
rewriting is not attempted: order may carry other semantics.
The experiment does not test browser layout or other Mermaid versions.

```sh
python -S -B -m unittest test_class_title_receipt
npm install --prefix /tmp/mermaid-fixture mermaid@13.0.0
node class_title_native.mjs /tmp/mermaid-fixture
```
