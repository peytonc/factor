"""Exact T35 projective-collision algorithms.

The Python reference backend uses only the standard library. An optional
python-flint backend accelerates batch polynomial discriminants/resultants
over Z/NZ. All search routines receive N and an RNG only; the outer benchmark
harness may retain known factors to verify outputs, but never passes them in.
"""
from __future__ import annotations

from math import gcd, isfinite, isqrt
from random import Random
from typing import Optional, Sequence


def _trim(a: Sequence[int]) -> list[int]:
    out = list(a)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out or [0]


def poly_mul(a: Sequence[int], b: Sequence[int], n: int) -> list[int]:
    """Exact schoolbook polynomial product in Z/NZ."""
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % n
    return _trim(out)


def rem_monic(a: Sequence[int], b: Sequence[int], n: int) -> list[int]:
    """Remainder by a monic polynomial; no nonunit inversion is needed."""
    divisor = _trim([x % n for x in b])
    if divisor[-1] != 1:
        raise ValueError("divisor must be monic")
    out = _trim([x % n for x in a])
    while len(out) >= len(divisor) and out != [0]:
        shift = len(out) - len(divisor)
        lead = out[-1]
        for j, value in enumerate(divisor):
            out[shift + j] = (out[shift + j] - lead * value) % n
        out = _trim(out)
    return out


def product_tree(roots: Sequence[int], n: int) -> list[list[list[int]]]:
    """Balanced product tree for factors (T-root), represented low-first."""
    if not roots:
        raise ValueError("at least one root is required")
    levels = [[ [(-x) % n, 1] for x in roots ]]
    while len(levels[-1]) > 1:
        old = levels[-1]
        nxt = []
        for i in range(0, len(old), 2):
            nxt.append(old[i] if i + 1 == len(old)
                       else poly_mul(old[i], old[i + 1], n))
        levels.append(nxt)
    return levels


def multipoint_eval(poly: Sequence[int], levels: list[list[list[int]]],
                    n: int) -> list[int]:
    """Evaluate at all roots using the product/remainder tree."""
    values = [0] * len(levels[0])

    def descend(rem: list[int], level: int, index: int) -> None:
        if level == 0:
            values[index] = rem[0] % n if rem else 0
            return
        children = levels[level - 1]
        left = 2 * index
        descend(rem_monic(rem, children[left], n), level - 1, left)
        right = left + 1
        if right < len(children):
            descend(rem_monic(rem, children[right], n), level - 1, right)

    root_poly = levels[-1][0]
    initial = _trim([x % n for x in poly])
    descend(initial if len(initial) < len(root_poly)
            else rem_monic(initial, root_poly, n), len(levels) - 1, 0)
    return values


def discriminant_mod(roots: Sequence[int], n: int) -> tuple[int, list[int]]:
    """Monic-root discriminant modulo n, after removing duplicate residues."""
    xs = sorted({int(x) % n for x in roots})
    if len(xs) < 2:
        return 1, xs
    levels = product_tree(xs, n)
    p = levels[-1][0]
    derivative = [(i * p[i]) % n for i in range(1, len(p))]
    values = multipoint_eval(derivative, levels, n)
    product = 1
    for value in values:
        product = product * value % n
    if (len(xs) * (len(xs) - 1) // 2) & 1:
        product = -product
    return product % n, xs


def cross_resultant_mod(left: Sequence[int], right: Sequence[int],
                        n: int) -> int:
    """Product of (right_root-left_root) over all cross pairs, modulo n."""
    if not left or not right:
        return 1
    tree = product_tree(right, n)
    q = tree[-1][0]
    vals = multipoint_eval(q, product_tree(left, n), n)
    result = 1
    for value in vals:
        result = result * value % n
    return result


def _resolve_cross(left: list[int], right: list[int], n: int) -> Optional[int]:
    if not left or not right:
        return None
    g = gcd(cross_resultant_mod(left, right, n), n)
    if 1 < g < n:
        return g
    if g == 1:
        return None
    if len(left) == len(right) == 1:
        raise ArithmeticError("distinct residues collided modulo both factors")
    if len(left) >= len(right) and len(left) > 1:
        mid = len(left) // 2
        return (_resolve_cross(left[:mid], right, n)
                or _resolve_cross(left[mid:], right, n))
    mid = len(right) // 2
    return (_resolve_cross(left, right[:mid], n)
            or _resolve_cross(left, right[mid:], n))


def _resolve_block(roots: list[int], n: int) -> Optional[int]:
    if len(roots) < 2:
        return None
    delta, xs = discriminant_mod(roots, n)
    g = gcd(delta, n)
    if 1 < g < n:
        return g
    if g == 1:
        return None
    mid = len(xs) // 2
    left, right = xs[:mid], xs[mid:]
    return (_resolve_block(left, n)
            or _resolve_block(right, n)
            or _resolve_cross(left, right, n))


def _flint_context(n: int):
    """Return an FLINT polynomial context over Z/nZ, or explain the extra."""
    try:
        from flint import fmpz_mod_poly_ctx
    except ImportError as exc:
        raise RuntimeError(
            "backend='flint' requires the optional dependency python-flint"
        ) from exc
    return fmpz_mod_poly_ctx(n)


def _flint_product_tree(roots: Sequence[int], n: int):
    """Balanced product tree using FLINT multiplication over Z/nZ."""
    if not roots:
        raise ValueError("at least one root is required")
    ctx = _flint_context(n)
    level = [ctx([(-int(x)) % n, 1]) for x in roots]
    levels = [level]
    while len(level) > 1:
        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(
                level[i] if i + 1 == len(level) else level[i] * level[i + 1]
            )
        levels.append(next_level)
        level = next_level
    return levels


def _flint_product_polynomial(roots: Sequence[int], n: int):
    """Build product(T-root) retaining only the current product-tree level.

    The full tree remains available for exact GCD-N recovery. Routine
    discriminant checks use O(m) live coefficient storage instead of retaining
    all O(log m) levels.
    """
    if not roots:
        raise ValueError("at least one root is required")
    ctx = _flint_context(n)
    level = [ctx([(-int(root)) % n, 1]) for root in roots]
    while len(level) > 1:
        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(
                level[i] if i + 1 == len(level) else level[i] * level[i + 1]
            )
        level = next_level
    return level[0]


def _flint_multipoint_eval_points(
    poly, points: Sequence[int], n: int,
) -> list[int]:
    """Evaluate at explicit points using FLINT's composite-ring-safe engine."""
    return [
        int(value) % n
        for value in poly.multipoint_evaluate(
            [int(point) % n for point in points]
        )
    ]


def _flint_multipoint_eval(poly, levels, n: int) -> list[int]:
    """Compatibility wrapper for callers that already retain a product tree."""
    points = [int(-node[0]) % n for node in levels[0]]
    return _flint_multipoint_eval_points(poly, points, n)


def _flint_discriminant_data_from_roots(
    roots: Sequence[int], n: int,
) -> tuple[object, int]:
    """Return the batch polynomial and discriminant without retaining a tree."""
    polynomial = _flint_product_polynomial(roots, n)
    if len(roots) < 2:
        return polynomial, 1
    values = _flint_multipoint_eval_points(polynomial.derivative(), roots, n)
    product = 1
    for value in values:
        product = product * value % n
    if (len(roots) * (len(roots) - 1) // 2) & 1:
        product = -product
    return polynomial, product % n


def _flint_discriminant_data_from_tree(levels, n: int) -> tuple[int, list[int]]:
    """Return the split-root discriminant and the individual P'(root) values."""
    if len(levels[0]) < 2:
        return 1, []
    polynomial = levels[-1][0]
    values = _flint_multipoint_eval(polynomial.derivative(), levels, n)
    product = 1
    for value in values:
        product = product * value % n
    if (len(levels[0]) * (len(levels[0]) - 1) // 2) & 1:
        product = -product
    return product % n, values


def _flint_discriminant_from_tree(levels, n: int) -> int:
    """Compute the split-root discriminant from an existing product tree."""
    value, _ = _flint_discriminant_data_from_tree(levels, n)
    return value


def _flint_cross_resultant_data(
    left: Sequence[int], right: Sequence[int], n: int
) -> tuple[int, list[int]]:
    """Return the cross-difference product and per-left-point products."""
    if not left or not right:
        return 1, []
    right_polynomial = _flint_product_polynomial(right, n)
    values = _flint_multipoint_eval_points(right_polynomial, left, n)
    result = 1
    for value in values:
        result = result * value % n
    return result, values


def _flint_prepare_discriminant_append(
    polynomial, roots: Sequence[int], n: int,
    retain_recovery_values: bool = True,
) -> tuple[Optional[object], int, list[int], list[int], int]:
    """Prepare an append using bounded tree memory.

    Normal checkpoints discard per-root recovery vectors. They are recomputed
    only if the aggregate discriminant GCD is N and local witnesses are needed.
    """
    xs = sorted({int(root) % n for root in roots})
    if not xs:
        return None, 1, [], [], 1
    batch_polynomial, batch_discriminant = (
        _flint_discriminant_data_from_roots(xs, n)
    )
    batch_derivatives = (
        _flint_multipoint_eval_points(batch_polynomial.derivative(), xs, n)
        if retain_recovery_values and len(xs) > 1 else []
    )
    if polynomial is None:
        return batch_polynomial, batch_discriminant, batch_derivatives, [], 1

    evaluated = _flint_multipoint_eval_points(polynomial, xs, n)
    cross_resultant = 1
    for value in evaluated:
        cross_resultant = cross_resultant * value % n
    cross_values = evaluated if retain_recovery_values else []
    return (
        batch_polynomial, batch_discriminant, batch_derivatives,
        cross_values, cross_resultant,
    )


def _flint_append_recovery_values(
    batch_polynomial, polynomial, roots: Sequence[int], n: int,
) -> tuple[list[int], list[int]]:
    """Recompute per-root witnesses only after an aggregate GCD of N."""
    derivatives = (
        _flint_multipoint_eval_points(batch_polynomial.derivative(), roots, n)
        if len(roots) > 1 else []
    )
    cross_values = (
        _flint_multipoint_eval_points(polynomial, roots, n)
        if polynomial is not None else []
    )
    return derivatives, cross_values


def _flint_finish_discriminant_append(
    polynomial, discriminant: int, batch_polynomial,
    batch_discriminant: int, cross_resultant: int, n: int,
    stats: Optional[dict[str, int]] = None,
) -> tuple[object, int]:
    """Commit a prepared append after the checkpoint has not found a factor."""
    if batch_polynomial is None:
        return polynomial, discriminant
    updated_discriminant = (
        discriminant * batch_discriminant * cross_resultant * cross_resultant
    ) % n
    if polynomial is None:
        return batch_polynomial, updated_discriminant
    _bump(stats, "incremental_polynomial_merges")
    return polynomial * batch_polynomial, updated_discriminant


def _flint_append_discriminant(
    polynomial, discriminant: int, roots: Sequence[int], n: int,
) -> tuple[object, int, list[int], list[int]]:
    """Compatibility wrapper that prepares and immediately commits a batch."""
    (batch_polynomial, batch_discriminant, batch_derivatives,
     cross_values, cross_resultant) = _flint_prepare_discriminant_append(
        polynomial, roots, n
    )
    updated_polynomial, updated_discriminant = (
        _flint_finish_discriminant_append(
            polynomial, discriminant, batch_polynomial, batch_discriminant,
            cross_resultant, n,
        )
    )
    return (updated_polynomial, updated_discriminant,
            batch_derivatives, cross_values)


def _flint_scan_local_factors(
    batch_derivatives: Sequence[int], cross_values: Sequence[int], n: int,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Resolve an aggregate GCD of N by scanning per-root products."""
    for value in batch_derivatives:
        local_gcd = gcd(value, n)
        _bump(stats, "incremental_batch_derivative_gcds")
        if 1 < local_gcd < n:
            _bump(stats, "incremental_factor_hits")
            return local_gcd
    for value in cross_values:
        local_gcd = gcd(value, n)
        _bump(stats, "incremental_cross_point_gcds")
        if 1 < local_gcd < n:
            _bump(stats, "incremental_factor_hits")
            return local_gcd
    return None


def discriminant_mod_flint(roots: Sequence[int], n: int) -> tuple[int, list[int]]:
    """Compute the split-polynomial discriminant with FLINT over Z/nZ.

    This deliberately uses derivative evaluation through monic remainder
    trees. FLINT's native discriminant routine currently assumes a field and
    is therefore unsuitable when n is the composite semiprime being factored.
    """
    xs = sorted({int(x) % n for x in roots})
    if len(xs) < 2:
        return 1, xs
    _polynomial, discriminant = _flint_discriminant_data_from_roots(xs, n)
    return discriminant, xs


def cross_resultant_mod_flint(
    left: Sequence[int], right: Sequence[int], n: int
) -> int:
    """Compute the cross-difference product using FLINT monic remainder trees."""
    value, _ = _flint_cross_resultant_data(left, right, n)
    return value


def _flint_descend_ambiguous_node(
    value: int, levels, level: int, index: int, n: int,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Resolve a subtree evaluation whose GCD is already N.

    Every node polynomial is monic and is the product of (T-root) over its
    leaves. If its value at value has GCD N, descend into its children.
    A proper child GCD is a factor; a leaf with GCD N would mean a duplicate
    residue modulo N, which callers remove before building the tree.
    """
    if level == 0:
        raise ArithmeticError(
            "distinct residues collided modulo every prime component"
        )

    children = levels[level - 1]
    for child_index in (2 * index, 2 * index + 1):
        if child_index >= len(children):
            continue
        child_value = int(children[child_index].evaluate(value)) % n
        child_gcd = gcd(child_value, n)
        _bump(stats, "batch_recovery_tree_evaluations")
        _bump(stats, "batch_recovery_tree_gcds")
        if 1 < child_gcd < n:
            _bump(stats, "batch_recovery_factor_hits")
            return child_gcd
        if child_gcd == n:
            factor = _flint_descend_ambiguous_node(
                value, levels, level - 1, child_index, n, stats
            )
            if factor is not None:
                return factor
    return None


def _flint_find_factor_for_leaf(
    value: int, leaf_index: int, levels, n: int,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Find a selective collision against the other leaves of one product tree.

    The sibling nodes on a leaf-to-root path partition all other leaves.
    Their polynomial evaluations therefore test all possible partners without
    rebuilding sub-batch product trees. Ambiguous GCD-N blocks are descended
    in-place through the existing tree.
    """
    node_index = leaf_index
    # At iteration level, node_index names a node in levels[level]; its
    # sibling is in that same level, not in its parent level.
    for level in range(len(levels) - 1):
        sibling_index = node_index ^ 1
        siblings = levels[level]
        if sibling_index < len(siblings):
            sibling_value = int(siblings[sibling_index].evaluate(value)) % n
            sibling_gcd = gcd(sibling_value, n)
            _bump(stats, "batch_recovery_tree_evaluations")
            _bump(stats, "batch_recovery_tree_gcds")
            if 1 < sibling_gcd < n:
                _bump(stats, "batch_recovery_factor_hits")
                return sibling_gcd
            if sibling_gcd == n:
                factor = _flint_descend_ambiguous_node(
                    value, levels, level, sibling_index, n, stats
                )
                if factor is not None:
                    return factor
        node_index //= 2
    return None


def _resolve_cross_flint(
    left: list[int], right: list[int], n: int,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Resolve cross-block collisions using one reusable product tree.

    The old implementation recursively rebuilt left/right product trees after
    an aggregate GCD of N. Here we evaluate the right product at all left
    roots once. If one point's cross-product has GCD N, its right-tree path
    isolates a single selective partner in logarithmic tree depth.
    """
    if not left or not right:
        return None
    right_levels = _flint_product_tree(right, n)
    right_polynomial = right_levels[-1][0]
    values = _flint_multipoint_eval_points(right_polynomial, left, n)
    _bump(stats, "batch_recovery_cross_resultants")
    for value, cross_value in zip(left, values):
        local_gcd = gcd(cross_value, n)
        _bump(stats, "batch_recovery_cross_point_gcds")
        if 1 < local_gcd < n:
            _bump(stats, "batch_recovery_factor_hits")
            return local_gcd
        if local_gcd == n:
            factor = _flint_descend_ambiguous_node(
                value, right_levels, len(right_levels) - 1, 0, n, stats
            )
            if factor is not None:
                return factor
    return None


def _resolve_block_flint(
    roots: list[int], n: int,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Resolve a batch discriminant, reusing its product tree on GCD N."""
    if len(roots) < 2:
        return None
    xs = sorted({int(root) % n for root in roots})
    if len(xs) < 2:
        return None
    levels = _flint_product_tree(xs, n)
    delta, derivative_values = _flint_discriminant_data_from_tree(levels, n)
    _bump(stats, "batch_recovery_discriminants")
    batch_gcd = gcd(delta, n)
    _bump(stats, "batch_recovery_discriminant_gcds")
    if 1 < batch_gcd < n:
        _bump(stats, "batch_recovery_factor_hits")
        return batch_gcd
    if batch_gcd == 1:
        return None

    # Scan leaf derivatives first. If none yields a proper factor, at least
    # one derivative must have GCD N: every prime divisor of N occurs in some
    # pairwise difference, and a GCD-N batch cannot consist of duplicate
    # residues because xs is deduplicated modulo N.
    ambiguous_leaves: list[int] = []
    for index, value in enumerate(derivative_values):
        local_gcd = gcd(value, n)
        _bump(stats, "batch_recovery_derivative_gcds")
        if 1 < local_gcd < n:
            _bump(stats, "batch_recovery_factor_hits")
            return local_gcd
        if local_gcd == n:
            ambiguous_leaves.append(index)

    # For each ambiguous leaf, its sibling product-tree nodes partition all
    # other observations. The first nonunit block either exposes a factor or
    # can be descended without reconstructing any smaller polynomial.
    for index in ambiguous_leaves:
        factor = _flint_find_factor_for_leaf(
            xs[index], index, levels, n, stats
        )
        if factor is not None:
            return factor

    raise ArithmeticError(
        "discriminant GCD is N but no selective collision was isolated"
    )


def factor_from_batch(
    roots: Sequence[int], n: int, backend: str = "python",
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Return a proper factor exposed by an affine projective batch.

    backend='python' retains the standard-library reference arithmetic.
    backend='flint' uses fast FLINT polynomial products and monic remainders.
    """
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    xs = sorted({int(x) % n for x in roots})
    factor = _factor_from_product(
        xs, n, stats, "root_value_product"
    )
    if factor is not None:
        return factor
    if len(xs) < 2:
        return None
    if backend == "python":
        return _resolve_block(xs, n)
    if backend == "flint":
        return _resolve_block_flint(xs, n, stats)
    raise ValueError("backend must be 'python' or 'flint'")

def ceil_fourth_root(n: int) -> int:
    r = isqrt(isqrt(n))
    return r if r ** 4 == n else r + 1


def target_only_batch_size(n: int, multiplier: int = 2) -> int:
    """A deliberately simple N-only sample budget, not an optimal claim."""
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    return max(2, multiplier * ceil_fourth_root(n))



def _validate_batch_growth(batch_growth: float) -> None:
    """Require a finite growth factor strictly greater than one."""
    if (
        not isinstance(batch_growth, (int, float))
        or not isfinite(float(batch_growth))
        or batch_growth <= 1
    ):
        raise ValueError("batch_growth must be a finite number greater than 1")


def _next_batch_target(current: int, batch_growth: float) -> int:
    """Grow a checkpoint without getting stuck on small fractional factors."""
    return max(current + 1, int(current * batch_growth))


def _record_batch_stats(
    stats: Optional[dict[str, int]], batch_size: int,
) -> None:
    """Record checkpoint sizes without changing the algorithm's decisions."""
    if stats is None:
        return
    _bump(stats, "batch_checks")
    _bump(stats, "batch_size_count")
    _bump(stats, "batch_size_total", batch_size)
    _bump(stats, "batch_size_square_total", batch_size * batch_size)
    if "batch_size_min" not in stats:
        stats["batch_size_min"] = batch_size
    else:
        stats["batch_size_min"] = min(stats["batch_size_min"], batch_size)
    stats["batch_size_max"] = max(stats.get("batch_size_max", 0), batch_size)


def _record_unique_observations(
    stats: Optional[dict[str, int]], total: int, fresh: int,
) -> None:
    if stats is not None:
        _bump(stats, "unique_observations", fresh)
        _bump(stats, "duplicate_observations", total - fresh)


def _record_berggren_choice(
    stats: Optional[dict[str, int]], choice: int,
    path_state: dict[str, int],
) -> None:
    """Summarize the walk path by generator frequencies, runs, and a digest."""
    if stats is None:
        return
    letter = ("A", "B", "C")[choice]
    _bump(stats, f"berggren_{letter}_steps")
    if path_state["last_choice"] == choice:
        path_state["current_run"] += 1
    else:
        _bump(stats, "berggren_generator_runs")
        path_state["last_choice"] = choice
        path_state["current_run"] = 1
    stats["berggren_longest_generator_run"] = max(
        stats.get("berggren_longest_generator_run", 0),
        path_state["current_run"],
    )
    path_state["digest"] = (
        path_state["digest"] * 3 + choice + 1
    ) & ((1 << 64) - 1)
    stats["berggren_path_digest"] = path_state["digest"]


def factor_iid_affine(n: int, rng: Random,
                      multiplier: int = 2,
                      backend: str = "python") -> Optional[int]:
    """Independent uniform sampling restricted to the affine chart."""
    count = target_only_batch_size(n, multiplier)
    roots = [rng.randrange(n) for _ in range(count)]
    return factor_from_batch(roots, n, backend=backend)


def factor_iid_affine_adaptive(
    n: int, rng: Random, initial_batch: int = 16,
    max_samples: Optional[int] = None,
    backend: str = "python",
    stats: Optional[dict[str, int]] = None,
    batch_growth: float = 2.0,
) -> Optional[int]:
    """Geometrically sample independent affine residues modulo N.

    The local samples are independent uniform points in F_p and F_q under
    CRT, using only N. This is the simplest T35 birthday-collision control.
    FLINT maintains the cumulative discriminant incrementally; the Python
    backend is retained as a slower reference oracle.
    """
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    if initial_batch < 2:
        raise ValueError("initial_batch must be at least two")
    if max_samples is not None and max_samples < 1:
        raise ValueError("max_samples must be positive")
    if backend not in ("python", "flint"):
        raise ValueError("backend must be 'python' or 'flint'")
    _validate_batch_growth(batch_growth)

    seen_roots: set[int] = set()
    cumulative_polynomial = None
    cumulative_discriminant = 1
    target = initial_batch
    samples_taken = 0

    while max_samples is None or samples_taken < max_samples:
        next_target = target if max_samples is None else min(target, max_samples)
        new_roots = [
            rng.randrange(n) for _ in range(next_target - samples_taken)
        ]
        samples_taken += len(new_roots)
        _bump(stats, "iid_samples", len(new_roots))
        _record_batch_stats(stats, len(new_roots))

        direct_factor = _factor_from_product(
            new_roots, n, stats, "iid_root_value_product"
        )
        if direct_factor is not None:
            return direct_factor

        fresh_roots = [root for root in new_roots if root not in seen_roots]
        _record_unique_observations(stats, len(new_roots), len(fresh_roots))
        seen_roots.update(fresh_roots)

        if backend == "flint":
            if fresh_roots:
                had_previous = cumulative_polynomial is not None
                (batch_polynomial, batch_discriminant, batch_derivatives,
                 cross_values, cross_resultant) = (
                    _flint_prepare_discriminant_append(
                        cumulative_polynomial, fresh_roots, n,
                        retain_recovery_values=False,
                    )
                )
                _bump(stats, "incremental_discriminant_batches")
                if had_previous:
                    _bump(stats, "incremental_cross_resultants")
                updated_discriminant = (
                    cumulative_discriminant * batch_discriminant
                    * cross_resultant * cross_resultant
                ) % n
                g = gcd(updated_discriminant, n)
                _bump(stats, "discriminant_gcd_calls")
                if 1 < g < n:
                    if had_previous:
                        _bump(stats, "incremental_polynomial_merge_skips")
                    return g
                if g == n:
                    batch_derivatives, cross_values = (
                        _flint_append_recovery_values(
                            batch_polynomial, cumulative_polynomial,
                            fresh_roots, n,
                        )
                    )
                    local_factor = _flint_scan_local_factors(
                        batch_derivatives, cross_values, n, stats
                    )
                    if local_factor is not None:
                        if had_previous:
                            _bump(stats, "incremental_polynomial_merge_skips")
                        return local_factor
                    factor = factor_from_batch(
                        seen_roots, n, backend="flint", stats=stats
                    )
                    if factor is not None:
                        if had_previous:
                            _bump(stats, "incremental_polynomial_merge_skips")
                        return factor
                cumulative_polynomial, cumulative_discriminant = (
                    _flint_finish_discriminant_append(
                        cumulative_polynomial, cumulative_discriminant,
                        batch_polynomial, batch_discriminant,
                        cross_resultant, n, stats,
                    )
                )
        else:
            factor = factor_from_batch(
                seen_roots, n, backend="python", stats=stats
            )
            if factor is not None:
                return factor

        if max_samples is not None and samples_taken >= max_samples:
            return None
        target = _next_batch_target(target, batch_growth)
    return None


def factor_iid_projective(
    n: int, rng: Random, multiplier: int = 2,
    backend: str = "python",
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Sample independent uniform projective states on both prime components.

    Each sample is a uniform residue pair conditioned to be N-primitive.
    CRT makes its projective reductions independent and uniform on
    P^1(F_p) and P^1(F_q), including the infinity points. Nonunit affine
    denominators are checked by GCD and can themselves reveal a factor.
    """
    count = target_only_batch_size(n, multiplier)
    pairs: list[tuple[int, int]] = []
    for _ in range(count):
        _bump(stats, "iid_samples")
        pair, factor = _initial_pair(n, rng, True, stats)
        if factor is not None:
            return factor
        assert pair is not None
        pairs.append(pair)

    roots, factor = affine_roots_from_pairs(pairs, n, stats)
    if factor is not None:
        return factor
    assert roots is not None
    return factor_from_batch(roots, n, backend=backend, stats=stats)


def factor_iid_projective_adaptive(
    n: int, rng: Random, initial_batch: int = 64,
    max_samples: Optional[int] = None,
    backend: str = "python",
    stats: Optional[dict[str, int]] = None,
    batch_growth: float = 2.0,
) -> Optional[int]:
    """Geometrically sample independent full-projective states until success.

    Starts with 64 observations by default, then doubles the checkpoint.
    This factor-size-blind start avoids an N^(1/4)-scaled first batch when the
    smaller prime factor is far below sqrt(N). Callers may override it.
    The FLINT path updates the discriminant incrementally; the Python reference
    path recomputes the accumulated batch at each checkpoint.
    """
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    if initial_batch < 2:
        raise ValueError("initial_batch must be at least two")
    if max_samples is not None and max_samples < 1:
        raise ValueError("max_samples must be positive")
    if backend not in ("python", "flint"):
        raise ValueError("backend must be 'python' or 'flint'")
    _validate_batch_growth(batch_growth)

    seen_roots: set[int] = set()
    cumulative_polynomial = None
    cumulative_discriminant = 1
    target = initial_batch
    samples_taken = 0

    while max_samples is None or samples_taken < max_samples:
        next_target = target if max_samples is None else min(target, max_samples)
        new_pairs: list[tuple[int, int]] = []
        while samples_taken + len(new_pairs) < next_target:
            _bump(stats, "iid_samples")
            pair, factor = _initial_pair(n, rng, True, stats)
            if factor is not None:
                return factor
            assert pair is not None
            new_pairs.append(pair)

        roots, factor = affine_roots_from_pairs(new_pairs, n, stats)
        _record_batch_stats(stats, len(new_pairs))
        if factor is not None:
            return factor
        assert roots is not None

        fresh_roots = [root for root in roots if root not in seen_roots]
        _record_unique_observations(stats, len(roots), len(fresh_roots))
        seen_roots.update(fresh_roots)
        if backend == "flint":
            if fresh_roots:
                had_previous = cumulative_polynomial is not None
                (batch_polynomial, batch_discriminant, batch_derivatives,
                 cross_values, cross_resultant) = (
                    _flint_prepare_discriminant_append(
                        cumulative_polynomial, fresh_roots, n,
                        retain_recovery_values=False,
                    )
                )
                _bump(stats, "incremental_discriminant_batches")
                if had_previous:
                    _bump(stats, "incremental_cross_resultants")
                updated_discriminant = (
                    cumulative_discriminant * batch_discriminant
                    * cross_resultant * cross_resultant
                ) % n
                g = gcd(updated_discriminant, n)
                _bump(stats, "discriminant_gcd_calls")
                if 1 < g < n:
                    if had_previous:
                        _bump(stats, "incremental_polynomial_merge_skips")
                    return g
                if g == n:
                    batch_derivatives, cross_values = (
                        _flint_append_recovery_values(
                            batch_polynomial, cumulative_polynomial,
                            fresh_roots, n,
                        )
                    )
                    local_factor = _flint_scan_local_factors(
                        batch_derivatives, cross_values, n, stats
                    )
                    if local_factor is not None:
                        if had_previous:
                            _bump(stats, "incremental_polynomial_merge_skips")
                        return local_factor
                    _bump(stats, "batch_reprocessed_observations", len(seen_roots))
                    factor = factor_from_batch(
                        seen_roots, n, backend="flint", stats=stats
                    )
                    if factor is not None:
                        if had_previous:
                            _bump(stats, "incremental_polynomial_merge_skips")
                        return factor
                cumulative_polynomial, cumulative_discriminant = (
                    _flint_finish_discriminant_append(
                        cumulative_polynomial, cumulative_discriminant,
                        batch_polynomial, batch_discriminant,
                        cross_resultant, n, stats,
                    )
                )
        else:
            _bump(stats, "batch_reprocessed_observations", len(seen_roots))
            factor = factor_from_batch(
                seen_roots, n, backend="python", stats=stats
            )
            if factor is not None:
                return factor

        samples_taken += len(new_pairs)
        if max_samples is not None and samples_taken >= max_samples:
            return None
        target = _next_batch_target(target, batch_growth)
    return None


def _bump(stats: Optional[dict[str, int]], key: str, amount: int = 1) -> None:
    if stats is not None:
        stats[key] = stats.get(key, 0) + amount


def _factor_from_product(
    values: Sequence[int], n: int,
    stats: Optional[dict[str, int]] = None,
    label: str = "denominator_product",
) -> Optional[int]:
    """Find a proper factor among values using a batched product GCD.

    A product GCD of N can combine values carrying different prime factors;
    recursive subdivision isolates a proper GCD. A single value divisible by
    both prime factors (including zero modulo N) is non-informative.
    """
    if not values:
        return None
    product = 1
    for value in values:
        product = product * (value % n) % n
        _bump(stats, f"{label}_multiplications")
    g = gcd(product, n)
    _bump(stats, f"{label}_gcd_calls")
    if 1 < g < n:
        return g
    if g == 1 or len(values) == 1:
        return None
    midpoint = len(values) // 2
    return (
        _factor_from_product(values[:midpoint], n, stats, label)
        or _factor_from_product(values[midpoint:], n, stats, label)
    )


def batch_invert_units(values: Sequence[int], n: int,
                       stats: Optional[dict[str, int]] = None) -> list[int]:
    """Invert a list of units modulo n using one modular inverse.

    The caller must first establish that every value is coprime to n.
    """
    if not values:
        return []
    prefix = [1]
    for value in values:
        prefix.append(prefix[-1] * (value % n) % n)
        _bump(stats, "batch_inverse_multiplications")
    _bump(stats, "batch_inverse_validation_gcd_calls")
    if gcd(prefix[-1], n) != 1:
        raise ValueError("all values must be units modulo n")
    inverse_product = pow(prefix[-1], -1, n)
    _bump(stats, "modular_inversions")
    inverses = [0] * len(values)
    for i in range(len(values) - 1, -1, -1):
        inverses[i] = inverse_product * prefix[i] % n
        inverse_product = inverse_product * values[i] % n
        _bump(stats, "batch_inverse_multiplications", 2)
    return inverses


def affine_roots_from_pairs(
    pairs: Sequence[tuple[int, int]], n: int,
    stats: Optional[dict[str, int]] = None,
) -> tuple[Optional[list[int]], Optional[int]]:
    """Convert homogeneous projective states to affine roots.

    Both coordinates are checked for direct factors. All remaining
    denominators are units and are inverted with one modular inverse.
    """
    numerators: list[int] = []
    denominators: list[int] = []
    for a, b in pairs:
        a, b = a % n, b % n
        if a == 0 and b == 0:
            raise ValueError("zero vector is not a projective state")
        if b == 0:
            # At infinity, the numerator must be a unit in every component.
            # Otherwise its GCD with N already exposes a factor.
            g = gcd(a, n)
            _bump(stats, "infinity_numerator_gcd_calls")
            if 1 < g < n:
                return None, g
            if g == n:
                raise ValueError("zero vector is not a projective state")
            _bump(stats, "infinity_samples")
            continue
        numerators.append(a)
        denominators.append(b)

    _bump(stats, "projective_samples", len(pairs))
    _bump(stats, "affine_samples", len(denominators))

    # If either coordinate is divisible by exactly one prime component,
    # it is itself a factor certificate. Batch both coordinate checks.
    factor = _factor_from_product(
        numerators, n, stats, "numerator_product"
    )
    if factor is not None:
        return None, factor
    factor = _factor_from_product(
        denominators, n, stats, "denominator_product"
    )
    if factor is not None:
        return None, factor

    inverses = batch_invert_units(denominators, n, stats)
    roots = [(a * inverse) % n
             for a, inverse in zip(numerators, inverses)]
    return roots, None


def _initial_pair(n: int, rng: Random, stationary_start: bool,
                  stats: Optional[dict[str, int]] = None
                  ) -> tuple[Optional[tuple[int, int]], Optional[int]]:
    if not stationary_start:
        return (1 % n, 3 % n), None
    while True:
        a, b = rng.randrange(n), rng.randrange(n)
        g = gcd(gcd(a, b), n)
        _bump(stats, "initialization_gcd_calls")
        if 1 < g < n:
            return None, g
        if g == n:
            _bump(stats, "zero_vector_rejections")
            continue
        # Conditional on gcd(a,b,N)=1, CRT makes the two projective
        # coordinates independent and exactly uniform. This is a stationary
        # start for the coupled projective walk.
        return (a, b), None


def _step_pair(p: int, q: int, n: int, choice: int) -> tuple[int, int]:
    if choice == 0:
        return p, (2 * p + q) % n
    if choice == 1:
        return q, (p + 2 * q) % n
    return q, (2 * q - p) % n


def factor_berggren_walk(
    n: int, rng: Random, multiplier: int = 2,
    stationary_start: bool = False,
    stats: Optional[dict[str, int]] = None,
    backend: str = "python",
) -> Optional[int]:
    """Factor with a fixed-size Berggren walk and batched affine conversion.

    The search receives N and its RNG only. The optional stationary start
    samples from the exact uniform primitive-pair distribution modulo N; the
    default retains the historical root start. Statistics are optional and
    count initialization, walk, and denominator-conversion work.
    """
    count = target_only_batch_size(n, multiplier)
    pair, factor = _initial_pair(n, rng, stationary_start, stats)
    if factor is not None:
        return factor
    assert pair is not None
    p, q = pair
    states: list[tuple[int, int]] = []
    for index in range(count):
        states.append((p, q))
        _bump(stats, "walk_observations")
        if index + 1 < count:
            p, q = _step_pair(p, q, n, rng.randrange(3))
            _bump(stats, "walk_steps")
    roots, factor = affine_roots_from_pairs(states, n, stats)
    if factor is not None:
        return factor
    assert roots is not None
    return factor_from_batch(roots, n, backend=backend, stats=stats)


def factor_berggren_adaptive(
    n: int, rng: Random, initial_batch: int = 16,
    max_samples: Optional[int] = None,
    stationary_start: bool = False,
    stats: Optional[dict[str, int]] = None,
    backend: str = "python",
    batch_growth: float = 2.0,
) -> Optional[int]:
    """Use geometrically growing, N-only batches until a factor is found.

    The FLINT mode updates the cumulative discriminant incrementally using
    Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2. The Python reference mode retains full
    batch recomputation so it remains an independent oracle.
    """
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    if initial_batch < 2:
        raise ValueError("initial_batch must be at least two")
    if max_samples is not None and max_samples < 1:
        raise ValueError("max_samples must be positive")
    if backend not in ("python", "flint"):
        raise ValueError("backend must be 'python' or 'flint'")
    _validate_batch_growth(batch_growth)

    pair, factor = _initial_pair(n, rng, stationary_start, stats)
    if factor is not None:
        return factor
    assert pair is not None
    p, q = pair
    observation_count = 0
    seen_roots: set[int] = set()
    cumulative_polynomial = None
    cumulative_discriminant = 1
    target = initial_batch
    path_state = {"last_choice": -1, "current_run": 0, "digest": 0}

    while max_samples is None or observation_count < max_samples:
        next_target = target if max_samples is None else min(target, max_samples)
        new_states: list[tuple[int, int]] = []
        while observation_count + len(new_states) < next_target:
            if observation_count or new_states:
                choice = rng.randrange(3)
                p, q = _step_pair(p, q, n, choice)
                _bump(stats, "walk_steps")
                _record_berggren_choice(stats, choice, path_state)
            new_states.append((p, q))
        observation_count += len(new_states)
        _bump(stats, "walk_observations", len(new_states))

        roots, factor = affine_roots_from_pairs(new_states, n, stats)
        _record_batch_stats(stats, len(new_states))
        if factor is not None:
            return factor
        assert roots is not None

        if backend == "flint":
            fresh_roots = [root for root in roots if root not in seen_roots]
            _record_unique_observations(stats, len(roots), len(fresh_roots))
            seen_roots.update(fresh_roots)
                if fresh_roots:
                had_previous = cumulative_polynomial is not None
                (batch_polynomial, batch_discriminant, batch_derivatives,
                 cross_values, cross_resultant) = (
                    _flint_prepare_discriminant_append(
                        cumulative_polynomial, fresh_roots, n,
                        retain_recovery_values=False,
                    )
                )
                _bump(stats, "incremental_discriminant_batches")
                if had_previous:
                    _bump(stats, "incremental_cross_resultants")
                updated_discriminant = (
                    cumulative_discriminant * batch_discriminant
                    * cross_resultant * cross_resultant
                ) % n
                g = gcd(updated_discriminant, n)
                _bump(stats, "discriminant_gcd_calls")
                if 1 < g < n:
                    if had_previous:
                        _bump(stats, "incremental_polynomial_merge_skips")
                    return g
                if g == n:
                    # Recompute local witnesses only for this rare ambiguous
                    # case, avoiding their retention on every normal checkpoint.
                    batch_derivatives, cross_values = (
                        _flint_append_recovery_values(
                            batch_polynomial, cumulative_polynomial,
                            fresh_roots, n,
                        )
                    )
                    local_factor = _flint_scan_local_factors(
                        batch_derivatives, cross_values, n, stats
                    )
                    if local_factor is not None:
                        if had_previous:
                            _bump(stats, "incremental_polynomial_merge_skips")
                        return local_factor
                    _bump(stats, "batch_reprocessed_observations", len(seen_roots))
                    factor = factor_from_batch(
                        seen_roots, n, backend="flint", stats=stats
                    )
                    if factor is not None:
                        if had_previous:
                            _bump(stats, "incremental_polynomial_merge_skips")
                        return factor
                cumulative_polynomial, cumulative_discriminant = (
                    _flint_finish_discriminant_append(
                        cumulative_polynomial, cumulative_discriminant,
                        batch_polynomial, batch_discriminant,
                        cross_resultant, n, stats,
                    )
                )
        else:
            fresh_roots = [root for root in roots if root not in seen_roots]
            seen_roots.update(fresh_roots)
                _bump(stats, "batch_reprocessed_observations", len(seen_roots))
            factor = factor_from_batch(
                seen_roots, n, backend="python", stats=stats
            )
            if factor is not None:
                return factor

        if max_samples is not None and observation_count >= max_samples:
            return None
        target = _next_batch_target(target, batch_growth)
    return None


def brent_pollard_rho(
    n: int,
    rng: Random,
    max_iterations: Optional[int] = None,
    batch_size: int = 128,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Brent's batched Pollard rho; limits and choices depend only on N/RNG."""
    if n % 2 == 0:
        _bump(stats, "rho_even_input_shortcuts")
        return 2
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    limit = max_iterations or 20 * ceil_fourth_root(n)
    for _ in range(12):
        _bump(stats, "rho_restarts")
        y, c = rng.randrange(1, n), rng.randrange(1, n)
        g, r, q, steps = 1, 1, 1, 0

        def f(x: int) -> int:
            _bump(stats, "rho_function_evaluations")
            _bump(stats, "rho_modular_multiplications")
            return (x * x + c) % n

        while g == 1 and steps < limit:
            x = y
            for _ in range(r):
                if steps >= limit:
                    break
                y = f(y)
                steps += 1
                _bump(stats, "rho_iterations")
            k = 0
            while k < r and g == 1 and steps < limit:
                ys = y
                block = min(batch_size, r - k, limit - steps)
                q = 1
                for _ in range(block):
                    y = f(y)
                    q = q * abs(x - y) % n
                    _bump(stats, "rho_modular_multiplications")
                    steps += 1
                    _bump(stats, "rho_iterations")
                g = gcd(q, n)
                _bump(stats, "rho_gcd_calls")
                _bump(stats, "rho_batch_gcds")
                _bump(stats, "rho_batches")
                k += block
            r *= 2
        if g == n:
            while steps < limit:
                ys = f(ys)
                steps += 1
                _bump(stats, "rho_iterations")
                _bump(stats, "rho_fallback_steps")
                g = gcd(abs(x - ys), n)
                _bump(stats, "rho_gcd_calls")
                _bump(stats, "rho_fallback_gcds")
                if g > 1:
                    break
        if 1 < g < n:
            return g
    return None
