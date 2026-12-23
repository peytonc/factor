"""Composite-modulus tests for FLINT's native multipoint evaluator."""
from math import gcd

import pytest

from benchmarks.t35_projective import (
    _flint_context,
    _flint_multipoint_eval,
    _flint_product_tree,
)


@pytest.mark.parametrize(
    "n,points",
    [
        (35, [0, 5, 7, 34, 11, 17, 5]),
        (77, [0, 7, 11, 22, 33, 76, 1]),
        (143, [0, 11, 13, 22, 39, 71, 142, 11]),
        (315, [0, 3, 5, 7, 15, 21, 35, 44, 314]),
    ],
)
def test_native_multipoint_matches_monic_remainder_tree(n, points):
    pytest.importorskip("flint")
    ctx = _flint_context(n)
    polynomial = ctx([3, 17, 29, 41, 53, 67, 71, 89, 101, 113])
    levels = _flint_product_tree(points, n)

    reference = _flint_multipoint_eval(polynomial, levels, n)
    native = [
        int(value) % n
        for value in polynomial.multipoint_evaluate(points)
    ]
    direct = [int(polynomial.evaluate(point)) % n for point in points]

    assert native == reference == direct
    assert any(gcd(point, n) > 1 for point in points)
