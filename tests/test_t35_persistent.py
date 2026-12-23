"""Exact tests for the persistent FLINT product-tree experiment."""
from __future__ import annotations

from math import gcd

import pytest

from benchmarks.t35_projective import discriminant_mod
from benchmarks.t35_persistent import (
    _build_tree,
    _join,
    _leaf_sibling_path,
    factor_from_batch_persistent,
    persistent_discriminant_mod,
)
from benchmarks.t35_projective import _flint_context


def _leaves(node):
    if node.left is None:
        assert node.right is None
        assert node.root is not None
        return [node.root]
    assert node.right is not None
    assert node.root is None
    return _leaves(node.left) + _leaves(node.right)


def _check_avl(node):
    if node.left is None:
        assert node.right is None
        assert node.size == node.height == 1
        return 1, 1
    assert node.right is not None
    left_size, left_height = _check_avl(node.left)
    right_size, right_height = _check_avl(node.right)
    assert node.size == left_size + right_size
    assert node.height == 1 + max(left_height, right_height)
    assert abs(left_height - right_height) <= 1
    return node.size, node.height


@pytest.mark.parametrize(
    "n,roots",
    [
        (35, [1, 12, 27, 33, 12]),
        (77, [2, 5, 18, 41, 63, 76]),
        (143, [4, 11, 29, 50, 97, 121, 11]),
        (315, [1, 4, 9, 17, 23, 41, 88]),
    ],
)
def test_persistent_discriminant_matches_python_reference(n, roots):
    pytest.importorskip("flint")
    expected, expected_roots = discriminant_mod(roots, n)
    actual, actual_roots = persistent_discriminant_mod(roots, n)
    assert actual_roots == expected_roots
    assert actual == expected


def test_persistent_gcd_n_recovery_extracts_exact_factor():
    pytest.importorskip("flint")
    n = 35
    roots = [2, 3, 17, 23]
    delta, unique = persistent_discriminant_mod(roots, n)
    assert unique == roots
    assert gcd(delta, n) == n

    for root in roots:
        derivative = 1
        for other in roots:
            if other != root:
                derivative = derivative * (root - other) % n
        assert gcd(derivative, n) == n

    stats = {}
    factor = factor_from_batch_persistent(roots, n, stats)
    assert factor in (5, 7)
    assert 1 < factor < n
    assert n % factor == 0
    assert stats["persistent_recovery_factor_hits"] > 0
    assert stats["persistent_recovery_tree_evaluations"] > 0


def test_persistent_avl_join_preserves_products_order_and_balance():
    pytest.importorskip("flint")
    n = 1009 * 1013
    ctx = _flint_context(n)
    for left_size in range(1, 18):
        for right_size in range(1, 18):
            left_roots = [100 * i + 3 for i in range(left_size)]
            right_roots = [100 * i + 10001 for i in range(right_size)]
            left = _build_tree(left_roots, ctx, n, None)
            right = _build_tree(right_roots, ctx, n, None)
            joined = _join(left, right, None)
            assert _leaves(joined) == left_roots + right_roots
            assert _check_avl(joined)[0] == left_size + right_size
            for point in (0, 1, 7, 101, 10007):
                expected = 1
                for root in left_roots + right_roots:
                    expected = expected * (point - root) % n
                assert int(joined.poly.evaluate(point)) % n == expected


def test_leaf_sibling_path_partitions_every_other_leaf():
    pytest.importorskip("flint")
    n = 35
    roots = [2, 3, 17, 23, 29, 31, 34]
    tree = _build_tree(roots, _flint_context(n), n, None)
    for index, root in enumerate(roots):
        sibling_values = []
        for sibling in _leaf_sibling_path(tree, index):
            sibling_values.extend(_leaves(sibling))
        assert sorted(sibling_values) == sorted(roots[:index] + roots[index + 1:])
        product = int(tree.poly.evaluate(root)) % n
        assert product == 0
