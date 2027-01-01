# Add a missing Z without losing a measure ordinate

[Shapely #2596](https://github.com/shapely/shapely/issues/2596)
discusses `force_3d` behavior for measured coordinates.
Our independent **add-missing-Z** contract is explicitly different
from a generic dimension-forcing operation: retain XY, preserve any
existing Z and M, and insert a specified Z only where it is absent.

Two actual Shapely versions 2.1.2 (GEOS 3.13.1) and 2.2.0
(GEOS 3.14.1) ran 24 invented geometry comparisons each: POINT and
LINESTRING, XY/XYZ/XYM/XYZM, three fill values. The library's native
force_3d agrees with our separate contract for all XY and XYZ cases.
In both versions it leaves XYM as XYM and converts XYZM to XYZ,
losing M and replacing existing Z in these examples. This is 12/24
contract disagreements per version, not a claim every native result
violates Shapely's own specification.

The independent exact decimal WKT control adds only missing Z and
retains original coordinate token values and vertex order. Actual
native WKT parsing/readback matched the independent coordinate
oracle in all 48 cases.

```sh
python -S -B wkt_dimension_receipt.py source.wkt --z 5
python -S -B wkt_dimension_receipt.py source.wkt --z 5 --observed delivered.wkt
```

Only finite nonempty POINT and LINESTRING with explicit Z/M/ZM
markers, or unmarked XY, are supported. The read-only checker
does not perform projection, topology, units, surveying or geometric
measurement; arbitrary WKT and mixed/empty geometries are deliberately
out of scope. Input coordinates remain original exact Decimal
values, while the native experiment uses exactly representable
binary64 fixtures. It never rewrites the supplied files.

[Shapely 2.1.2 native captures](wkt-dimension-212-observed.json) ·
[Shapely 2.2.0 native captures](wkt-dimension-220-observed.json).
Replay with pinned Shapely, NumPy and
`python wkt_dimension_native.py`.
