# Equal directed geometry does not determine the effective fill rule

SVG's [fill-rule property](https://www.w3.org/TR/SVG2/painting.html#FillRuleProperty)
is inherited and defaults to nonzero. Two files can contain identical
closed linear rings, yet one fills an area that the other leaves empty.

This **original synthetic example** uses the same directed square rings
in all three SVGs, with outer area 400 and nested same-winding area 64:

| Attribute arrangement | Effective rule | Exact local fill area |
| --- | --- | ---: |
| Root `fill-rule="evenodd"` | evenodd | 336 |
| Rule omitted everywhere | nonzero | 400 |
| Path `fill-rule="evenodd"` | evenodd | 336 |

Actual Inkscape 1.4 renders of the 24×24 page differed at exactly 64
alpha pixel positions for the first two files. The root-inherited and
path-explicit control renders had identical RGBA bytes. No browser
or external image was used. The analytic area result comes from the
existing validated ring area implementation, not from pixel counts.

```sh
python fill_rule_witness.py before.svg after.svg
python -m unittest test_fill_rule_witness -v
```

This checks only a single namespaced SVG root/group/path chain with
literal `nonzero` or `evenodd` presentation attributes and a bounded,
absolute M/L/Z path (simple, non-touching polygon rings). It reports
exact local-coordinate area and whether both the directed boundary and
effective rule agree. Exit 0 means that narrow contract agrees, 1 means
review a changed boundary or rule, 2 means unsupported/invalid input.
A changed rule is flagged even if the area happens to agree; the
command does not establish equality of rendered regions.

Stylesheets, classes, inline styles, other presentation attributes,
transforms, referenced shapes, masks, strokes, clipping, curves and
multiple paths are not supported. The helper is not a renderer and
ignores viewport mapping when reporting local area. It is not a general
SVG appearance or drawing-measurement guarantee. No input is changed.
