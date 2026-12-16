"""Replay the Bootstrap type-h1 direction witness offline in two scales."""
from fractions import Fraction
import json

from calibrate import compress, report, uniform
from pathsyntax import parse

# Adapted from https://github.com/twbs/icons/blob/ce0e49dd063243118a115f17ad1fe1fe7576d552/icons/type-h1.svg
# Original SVG SHA-256: 88fd735cf9fd946bbb0f81a0d62605a6a4d9b330fd27a422187140db1a5ab8c4
# Absolute endpoints after expanding H/V/h/v/l in the original 16x16 viewBox.
#
# The MIT License (MIT)
#
# Copyright (c) 2019-2024 The Bootstrap Authors
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
NATIVE = parse(
    "M7.648 13 7.648 3 6.3 3 6.3 7.234 1.348 7.234 1.348 3 0 3 0 13 "
    "1.348 13 1.348 8.421 6.3 8.421 6.3 13Z"
    "M14 13 14 3 12.667 3 10.286 4.766 10.286 6.12 12.6 4.443 12.666 4.443 12.666 13Z"
)
STRESS = tuple(tuple((x / 16, y / 16) for x, y in ring) for ring in NATIVE)
BUDGET = Fraction(71, 10000)


def compare(source):
    default = compress(source, BUDGET)
    grouped = compress(source, BUDGET, keep_directions=True)
    return {
        "uniform_2": report(source, uniform(source, 2), BUDGET),
        "uniform_3": report(source, uniform(source, 3), BUDGET),
        "default": report(source, default, BUDGET),
        "default_rechecked": report(source, default, BUDGET, keep_directions=True),
        "grouped": report(source, grouped, BUDGET, keep_directions=True),
    }


if __name__ == "__main__":
    print(json.dumps({"native": compare(NATIVE), "divided_by_16": compare(STRESS)},
                     sort_keys=True, indent=2))
