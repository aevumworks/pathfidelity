"""Reference interior alpha for a single grayscale mask patch over opaque paint."""
from fractions import Fraction

def expected_alpha(gray, opacity, mode):
    if type(gray) is not int or not 0 <= gray <= 255:
        raise ValueError("8-bit grayscale required")
    if type(opacity) is not str or opacity not in ("0", "1/2", "1"):
        raise ValueError("supported opacity: 0, 1/2, 1")
    if mode not in ("alpha", "luminance"):
        raise ValueError("resolved mask mode required")
    value = Fraction(gray if mode == "luminance" else 255) * Fraction(opacity)
    return int(value + Fraction(1, 2))

def review(gray, opacity, mode, observed):
    if type(observed) is not int or not 0 <= observed <= 255:
        raise ValueError("observed 8-bit alpha required")
    expected = expected_alpha(gray, opacity, mode)
    return {"expected": expected, "observed": observed,
            "matched": abs(expected - observed) <= 1}
