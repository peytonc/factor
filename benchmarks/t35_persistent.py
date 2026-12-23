"""Persistent product/remainder trees for the T35 discriminant experiment.

The reference FLINT path rebuilds a product tree for each new batch and
re-evaluates the old cumulative polynomial at every new root.  This variant
retains the previous balanced tree and evaluates the new batch polynomial at
the old leaves.  The persistent tree is joined with AVL-style rotations, so
older product subtrees remain reusable across geometric checkpoints.

All polynomial divisors are monic.  No arbitrary coefficient is inverted in
Z/NZ.  The implementation is experimental and is not selected by default.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import gcd
from random import Random
from time import perf_counter_ns
from typing import Optional, Sequence

try:
    from . import t35_projective as reference
except ImportError:  # direct execution from the benchmarks directory
    import t35_projective as reference


@dataclass
class ProductNode:
    poly: object
    left: Optional["ProductNode"]
    right: Optional["ProductNode"]
    root: Optional[int]
    size: int
    height: int


def _bump(stats: Optional[dict[str, int]], key: str, amount: int = 1) -> None:
    if stats is not None:
        stats[key] = stats.get(key, 0) + amount


def _timed_gcd(a: int, b: int, stats: Optional[dict[str, int]]) -> int:
    if stats is None:
        return gcd(a, b)
    started = perf_counter_ns()
    result = gcd(a, b)
    _bump(stats, "persistent_gcd_calls")
    _bump(stats, "persistent_gcd_ns", perf_counter_ns() - started)
    return result


def _multiply(left, right, stats: Optional[dict[str, int]]):
    if stats is None:
        return left * right
    started = perf_counter_ns()
    result = left * right
    _bump(stats, "persistent_polynomial_multiplications")
    _bump(stats, "persistent_polynomial_multiply_ns",
          perf_counter_ns() - started)
    _bump(
        stats, "persistent_coefficient_products_estimate",
        (left.degree() + 1) * (right.degree() + 1),
    )
    return result


def _make_node(
    left: ProductNode, right: ProductNode,
    stats: Optional[dict[str, int]],
) -> ProductNode:
    return ProductNode(
        poly=_multiply(left.poly, right.poly, stats),
        left=left,
        right=right,
        root=None,
        size=left.size + right.size,
        height=1 + max(left.height, right.height),
    )


def _balance(
    left: ProductNode, right: ProductNode,
    stats: Optional[dict[str, int]],
) -> ProductNode:
    """Join two AVL subtrees whose heights differ by at most two."""
    if left.height > right.height + 1:
        assert left.left is not None and left.right is not None
        if left.left.height >= left.right.height:
            return _make_node(
                left.left, _make_node(left.right, right, stats), stats
            )
        pivot = left.right
        assert pivot.left is not None and pivot.right is not None
        return _make_node(
            _make_node(left.left, pivot.left, stats),
            _make_node(pivot.right, right, stats),
            stats,
        )
    if right.height > left.height + 1:
        assert right.left is not None and right.right is not None
        if right.right.height >= right.left.height:
            return _make_node(
                _make_node(left, right.left, stats), right.right, stats
            )
        pivot = right.left
        assert pivot.left is not None and pivot.right is not None
        return _make_node(
            _make_node(left, pivot.left, stats),
            _make_node(pivot.right, right.right, stats),
            stats,
        )
    return _make_node(left, right, stats)


def _join(
    left: ProductNode, right: ProductNode,
    stats: Optional[dict[str, int]],
) -> ProductNode:
    """Persistent AVL join preserving left-to-right root order."""
    if left.height > right.height + 1:
        assert left.left is not None and left.right is not None
        joined = _join(left.right, right, stats)
        return _balance(left.left, joined, stats)
    if right.height > left.height + 1:
        assert right.left is not None and right.right is not None
        joined = _join(left, right.left, stats)
        return _balance(joined, right.right, stats)
    return _make_node(left, right, stats)


def _build_tree(
    roots: Sequence[int], ctx, n: int,
    stats: Optional[dict[str, int]],
) -> ProductNode:
    if not roots:
        raise ValueError("at least one root is required")
    started = perf_counter_ns() if stats is not None else 0

    def build(lo: int, hi: int) -> ProductNode:
        if hi - lo == 1:
            root = int(roots[lo]) % n
            return ProductNode(
                poly=ctx([(-root) % n, 1]),
                left=None,
                right=None,
                root=root,
                size=1,
                height=1,
            )
        middle = (lo + hi) // 2
        return _make_node(build(lo, middle), build(middle, hi), stats)

    result = build(0, len(roots))
    if stats is not None:
        _bump(stats, "persistent_product_tree_builds")
        _bump(stats, "persistent_product_tree_build_ns",
              perf_counter_ns() - started)
    return result


def _remainder(
    dividend, divisor, stats: Optional[dict[str, int]],
):
    if dividend.degree() < divisor.degree():
        _bump(stats, "persistent_remainder_degree_skips")
        return dividend
    # Every divisor comes from a product of (T-root), hence is monic.
    # Division by a monic polynomial is exact over any commutative ring.
    if stats is None:
        return divmod(dividend, divisor)[1]
    started = perf_counter_ns()
    result = divmod(dividend, divisor)[1]
    _bump(stats, "persistent_remainder_calls")
    _bump(stats, "persistent_remainder_ns", perf_counter_ns() - started)
    return result


def _multipoint_eval(
    polynomial, tree: ProductNode, n: int,
    stats: Optional[dict[str, int]],
) -> list[int]:
    """Evaluate at the leaves of a retained monic product tree."""
    started = perf_counter_ns() if stats is not None else 0
    values: list[int] = []

    def descend(remainder, node: ProductNode) -> None:
        if node.left is None:
            values.append(int(remainder.constant_coefficient()) % n)
            return
        assert node.right is not None
        descend(_remainder(remainder, node.left.poly, stats), node.left)
        descend(_remainder(remainder, node.right.poly, stats), node.right)

    initial = _remainder(polynomial, tree.poly, stats)
    descend(initial, tree)
    if stats is not None:
        _bump(stats, "persistent_multipoint_evaluations")
        _bump(stats, "persistent_multipoint_points", tree.size)
        _bump(stats, "persistent_multipoint_ns", perf_counter_ns() - started)
    return values


def _discriminant(
    tree: ProductNode, n: int, stats: Optional[dict[str, int]],
) -> tuple[int, list[int]]:
    started = perf_counter_ns() if stats is not None else 0
    if tree.size < 2:
        return 1, []
    derivatives = _multipoint_eval(tree.poly.derivative(), tree, n, stats)
    value = 1
    for item in derivatives:
        value = value * item % n
    if (tree.size * (tree.size - 1) // 2) & 1:
        value = -value
    if stats is not None:
        _bump(stats, "persistent_discriminant_evaluations")
        _bump(stats, "persistent_discriminant_ns",
              perf_counter_ns() - started)
    return value % n, derivatives


def _product(values: Sequence[int], n: int) -> int:
    result = 1
    for item in values:
        result = result * (item % n) % n
    return result


def _descend_ambiguous(
    value: int, node: ProductNode, n: int,
    stats: Optional[dict[str, int]],
) -> Optional[int]:
    if node.left is None or node.right is None:
        raise ArithmeticError(
            "distinct residues collided modulo every prime component"
        )
    for child in (node.left, node.right):
        evaluated = int(child.poly.evaluate(value)) % n
        local_gcd = _timed_gcd(evaluated, n, stats)
        _bump(stats, "persistent_recovery_tree_evaluations")
        if 1 < local_gcd < n:
            _bump(stats, "persistent_recovery_factor_hits")
            return local_gcd
        if local_gcd == n:
            factor = _descend_ambiguous(value, child, n, stats)
            if factor is not None:
                return factor
    return None


def _leaf_sibling_path(
    tree: ProductNode, index: int,
) -> list[ProductNode]:
    if index < 0 or index >= tree.size:
        raise IndexError("leaf index out of range")
    node = tree
    path: list[ProductNode] = []
    offset = index
    while node.left is not None:
        assert node.right is not None
        if offset < node.left.size:
            path.append(node.right)
            node = node.left
        else:
            path.append(node.left)
            offset -= node.left.size
            node = node.right
    path.reverse()
    return path


def _recover_from_derivatives(
    tree: ProductNode, derivatives: Sequence[int], n: int,
    stats: Optional[dict[str, int]],
) -> Optional[int]:
    ambiguous: list[int] = []
    for index, value in enumerate(derivatives):
        local_gcd = _timed_gcd(value, n, stats)
        _bump(stats, "persistent_recovery_derivative_gcds")
        if 1 < local_gcd < n:
            _bump(stats, "persistent_recovery_factor_hits")
            return local_gcd
        if local_gcd == n:
            ambiguous.append(index)

    for index in ambiguous:
        leaf = tree
        offset = index
        while leaf.left is not None:
            assert leaf.right is not None
            if offset < leaf.left.size:
                leaf = leaf.left
            else:
                offset -= leaf.left.size
                leaf = leaf.right
        assert leaf.root is not None
        for sibling in _leaf_sibling_path(tree, index):
            evaluated = int(sibling.poly.evaluate(leaf.root)) % n
            local_gcd = _timed_gcd(evaluated, n, stats)
            _bump(stats, "persistent_recovery_tree_evaluations")
            if 1 < local_gcd < n:
                _bump(stats, "persistent_recovery_factor_hits")
                return local_gcd
            if local_gcd == n:
                factor = _descend_ambiguous(
                    leaf.root, sibling, n, stats
                )
                if factor is not None:
                    return factor
    return None


def factor_from_batch_persistent(
    roots: Sequence[int], n: int,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Correctness/recovery entry point using a single retained tree."""
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    xs = sorted({int(root) % n for root in roots})
    direct = reference._factor_from_product(
        xs, n, stats, "persistent_root_value_product"
    )
    if direct is not None or len(xs) < 2:
        return direct
    ctx = reference._flint_context(n)
    tree = _build_tree(xs, ctx, n, stats)
    delta, derivatives = _discriminant(tree, n, stats)
    batch_gcd = _timed_gcd(delta, n, stats)
    if 1 < batch_gcd < n:
        return batch_gcd
    if batch_gcd == 1:
        return None
    _bump(stats, "persistent_recovery_calls")
    started = perf_counter_ns()
    factor = _recover_from_derivatives(tree, derivatives, n, stats)
    _bump(stats, "persistent_recovery_ns", perf_counter_ns() - started)
    if factor is None:
        raise ArithmeticError(
            "discriminant GCD is N but no selective collision was isolated"
        )
    return factor


def persistent_discriminant_mod(
    roots: Sequence[int], n: int,
) -> tuple[int, list[int]]:
    """Return the split-root discriminant, matching the Python oracle."""
    xs = sorted({int(root) % n for root in roots})
    if len(xs) < 2:
        return 1, xs
    ctx = reference._flint_context(n)
    tree = _build_tree(xs, ctx, n, None)
    delta, _derivatives = _discriminant(tree, n, None)
    return delta, xs


def factor_iid_affine_adaptive_persistent(
    n: int, rng: Random, initial_batch: int = 16,
    max_samples: Optional[int] = None,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Adaptive target-only affine sampler using a persistent balanced tree.

    The input to the search is only N and its PRNG.  Checkpoints match the
    reference adaptive schedule.  For each append, the new batch polynomial
    is evaluated at the leaves of the retained old tree.  This performs
    min(old_count, new_count) point evaluations when the geometric schedule
    doubles the batch size, while retaining all old product subtrees for
    fallback recovery.
    """
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    if initial_batch < 2:
        raise ValueError("initial_batch must be at least two")
    if max_samples is not None and max_samples < 1:
        raise ValueError("max_samples must be positive")

    ctx = reference._flint_context(n)
    persistent_tree: Optional[ProductNode] = None
    cumulative_discriminant = 1
    seen_roots: set[int] = set()
    target = initial_batch
    samples_taken = 0

    while max_samples is None or samples_taken < max_samples:
        next_target = target if max_samples is None else min(target, max_samples)
        new_roots = [
            rng.randrange(n) for _ in range(next_target - samples_taken)
        ]
        samples_taken += len(new_roots)
        _bump(stats, "iid_samples", len(new_roots))
        _bump(stats, "batch_checks")

        direct = reference._factor_from_product(
            new_roots, n, stats, "persistent_iid_root_value_product"
        )
        if direct is not None:
            return direct

        fresh_roots = [root for root in new_roots if root not in seen_roots]
        seen_roots.update(fresh_roots)
        if fresh_roots:
            batch_tree = _build_tree(fresh_roots, ctx, n, stats)
            batch_discriminant, batch_derivatives = _discriminant(
                batch_tree, n, stats
            )
            if persistent_tree is None:
                updated_discriminant = batch_discriminant
                cross_values: list[int] = []
            else:
                cross_started = (
                    perf_counter_ns() if stats is not None else 0
                )
                # Res(P_old, P_new) = product_{r in old} P_new(r).
                # The old tree is retained from the previous checkpoint.
                cross_values = _multipoint_eval(
                    batch_tree.poly, persistent_tree, n, stats
                )
                cross_resultant = _product(cross_values, n)
                if stats is not None:
                    _bump(stats, "persistent_cross_resultants")
                    _bump(stats, "persistent_cross_resultant_ns",
                          perf_counter_ns() - cross_started)
                update_started = (
                    perf_counter_ns() if stats is not None else 0
                )
                updated_discriminant = (
                    cumulative_discriminant * batch_discriminant
                    * cross_resultant * cross_resultant
                ) % n
                if stats is not None:
                    _bump(stats, "persistent_discriminant_update_ns",
                          perf_counter_ns() - update_started)

            checkpoint_gcd = _timed_gcd(updated_discriminant, n, stats)
            if 1 < checkpoint_gcd < n:
                _bump(stats, "persistent_factor_hits")
                if persistent_tree is not None:
                    _bump(stats, "persistent_tree_merge_skips")
                return checkpoint_gcd

            if checkpoint_gcd == n:
                for value in batch_derivatives:
                    local_gcd = _timed_gcd(value, n, stats)
                    _bump(stats, "persistent_batch_derivative_gcds")
                    if 1 < local_gcd < n:
                        _bump(stats, "persistent_factor_hits")
                        _bump(stats, "persistent_tree_merge_skips")
                        return local_gcd
                for value in cross_values:
                    local_gcd = _timed_gcd(value, n, stats)
                    _bump(stats, "persistent_cross_point_gcds")
                    if 1 < local_gcd < n:
                        _bump(stats, "persistent_factor_hits")
                        _bump(stats, "persistent_tree_merge_skips")
                        return local_gcd

                recovery_tree = (
                    batch_tree if persistent_tree is None
                    else _join(persistent_tree, batch_tree, stats)
                )
                _bump(stats, "persistent_recovery_calls")
                recovery_started = perf_counter_ns()
                if persistent_tree is None:
                    derivatives = batch_derivatives
                else:
                    derivatives = _multipoint_eval(
                        recovery_tree.poly.derivative(), recovery_tree, n, stats
                    )
                factor = _recover_from_derivatives(
                    recovery_tree, derivatives, n, stats
                )
                _bump(stats, "persistent_recovery_ns",
                      perf_counter_ns() - recovery_started)
                if factor is None:
                    raise ArithmeticError(
                        "discriminant GCD is N but no selective collision "
                        "was isolated"
                    )
                return factor

            if persistent_tree is None:
                persistent_tree = batch_tree
            else:
                merge_started = (
                    perf_counter_ns() if stats is not None else 0
                )
                persistent_tree = _join(
                    persistent_tree, batch_tree, stats
                )
                if stats is not None:
                    _bump(stats, "persistent_tree_merges")
                    _bump(stats, "persistent_tree_merge_ns",
                          perf_counter_ns() - merge_started)
            cumulative_discriminant = updated_discriminant

        if max_samples is not None and samples_taken >= max_samples:
            return None
        target *= 2

    return None
