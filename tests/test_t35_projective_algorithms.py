"""Exact arithmetic tests for the T35 batch algorithms and dependence diagnostics."""
from __future__ import annotations

from fractions import Fraction
from math import gcd
from random import Random

import pytest

from benchmarks.t35_projective import (
    brent_pollard_rho, cross_resultant_mod, discriminant_mod,
    _flint_append_discriminant, _flint_scan_local_factors,
    affine_roots_from_pairs, batch_invert_units,
    cross_resultant_mod_flint, discriminant_mod_flint, _resolve_block_flint,
    _resolve_cross_flint, factor_berggren_adaptive,
    factor_berggren_walk,
    factor_from_batch, factor_iid_affine_adaptive, factor_iid_projective,
    factor_iid_projective_adaptive,
    multipoint_eval, poly_mul, product_tree, rem_monic, target_only_batch_size,
)
from benchmarks.t35_mixing_diagnostics import stationary_lag_return


def direct_discriminant(roots: list[int], n: int) -> int:
    xs = sorted({x % n for x in roots})
    out = 1
    for i, x in enumerate(xs):
        for y in xs[i + 1:]:
            out = out * (x - y) ** 2 % n
    return out


def test_product_and_remainder_tree_over_composite_rings() -> None:
    for n in (35, 77, 143, 315):
        roots = [1, 4, 9, 17, 23]
        levels = product_tree(roots, n)
        polynomial = levels[-1][0]
        expected = [1]
        for x in roots:
            expected = poly_mul(expected, [(-x) % n, 1], n)
        assert polynomial == expected
        derivative = [(i * polynomial[i]) % n for i in range(1, len(polynomial))]
        assert multipoint_eval(derivative, levels, n) == [
            sum(derivative[i] * pow(x, i, n) for i in range(len(derivative))) % n
            for x in roots
        ]
        assert rem_monic([8, 7, 6, 5], [3, 1], n) == [
            (8 - 7 * 3 + 6 * 9 - 5 * 27) % n
        ]


def test_discriminant_matches_exact_vandermonde_product() -> None:
    cases = (
        (35, [1, 12, 27, 33]),
        (77, [2, 5, 18, 41, 63]),
        (143, [1, 7, 19, 88]),
        (315, [3, 17, 44, 105, 211]),
    )
    for n, roots in cases:
        delta, unique = discriminant_mod(roots, n)
        assert unique == sorted(set(roots))
        assert delta == direct_discriminant(roots, n)


def test_cross_resultant_is_product_of_cross_differences() -> None:
    left, right, n = [2, 12, 21], [4, 17], 35
    expected = 1
    for x in left:
        for y in right:
            expected = expected * (y - x) % n
    assert cross_resultant_mod(left, right, n) == expected


def test_full_batch_gcd_is_resolved_by_subdivision() -> None:
    # Points from (1,3), A^5(1,3)=(1,13), A^7(1,3)=(1,17).
    # Their affine residues modulo 35 are 12, 27, 33. Pair GCDs include 5 and 7,
    # while the complete discriminant GCD is 35.
    roots = [12, 27, 33]
    delta, _ = discriminant_mod(roots, 35)
    assert gcd(delta, 35) == 35
    factor = factor_from_batch(roots, 35)
    assert factor in (5, 7)
    assert 1 < factor < 35 and 35 % factor == 0


def test_duplicates_and_nonselective_batches_do_not_claim_factors() -> None:
    assert factor_from_batch([12, 12, 12], 35) is None
    assert factor_from_batch([1, 2, 3, 4], 35) is None


def test_target_only_iid_and_rho_searches() -> None:
    n = 101 * 103
    assert target_only_batch_size(n) == 22
    iid = next((factor_iid_projective(n, Random(seed)) for seed in range(100)
                if factor_iid_projective(n, Random(seed)) is not None), None)
    assert iid in (101, 103)
    rho = brent_pollard_rho(n, Random(2026))
    assert rho in (101, 103)


def test_target_only_berggren_sampler() -> None:
    n = 101 * 103
    answers = [factor_berggren_walk(n, Random(seed)) for seed in range(100)]
    assert any(x in (101, 103) for x in answers)


def test_affine_denominators_and_determinants() -> None:
    n = 35
    left, right = (1, 3), (1, 17)
    assert gcd(left[0] * right[1] - left[1] * right[0], n) == 7
    assert gcd(3, n) == gcd(17, n) == 1


def test_stationary_walk_samples_are_not_iid() -> None:
    # Exact finite-state counts: stationary lag probabilities differ from IID.
    assert stationary_lag_return(5, 1) == Fraction(1, 9)
    assert stationary_lag_return(5, 1) != Fraction(1, 6)
    assert stationary_lag_return(11, 2) == Fraction(7, 54)
    assert stationary_lag_return(11, 2) != Fraction(1, 12)


def test_batch_inversion_matches_individual_inverses() -> None:
    rng = Random(20261223)
    for n in (35, 77, 143, 315, 10007 * 10009):
        values = []
        while len(values) < 20:
            value = rng.randrange(1, n)
            if gcd(value, n) == 1:
                values.append(value)
        stats: dict[str, int] = {}
        inverses = batch_invert_units(values, n, stats)
        assert inverses == [pow(value, -1, n) for value in values]
        assert stats["modular_inversions"] == 1


def test_homogeneous_batch_conversion_detects_denominator_factors() -> None:
    # Different denominators expose different prime factors; the combined
    # product GCD is N, so recursive subdivision must isolate one factor.
    roots, factor = affine_roots_from_pairs([(1, 5), (2, 7)], 35)
    assert roots is None
    assert factor in (5, 7)

    # The common point at infinity is omitted, while finite unit denominators
    # are converted with one modular inversion.
    stats: dict[str, int] = {}
    roots, factor = affine_roots_from_pairs(
        [(1, 3), (2, 4), (1, 0), (2, 0)], 35, stats
    )
    assert factor is None
    assert roots == [pow(3, -1, 35), 2 * pow(4, -1, 35) % 35]
    assert stats["infinity_samples"] == 2
    assert stats["modular_inversions"] == 1

    # An apparent point at infinity whose numerator is nonunit is not the
    # common infinity point: its coordinate GCD already exposes a factor.
    roots, factor = affine_roots_from_pairs([(5, 0)], 35)
    assert roots is None and factor == 5


def test_stationary_and_adaptive_berggren_searches() -> None:
    # Both modes are target-only. Geometric batches avoid assuming that
    # N^(1/4) is the right fixed budget for an unbalanced semiprime.
    stationary = factor_berggren_walk(
        101 * 103, Random(20261223), stationary_start=True
    )
    assert stationary is None or stationary in (101, 103)

    answers = [
        factor_berggren_adaptive(
            5 * 7, Random(seed), initial_batch=4, max_samples=128,
            stationary_start=stationary_mode,
        )
        for stationary_mode in (False, True)
        for seed in range(6)
    ]
    assert all(answer in (5, 7) for answer in answers)



def test_flint_backend_matches_reference_over_composite_rings() -> None:
    pytest.importorskip("flint")
    cases = (
        (35, [12, 27, 33]),
        (77, [2, 5, 18, 41, 63]),
        (143, [1, 7, 19, 88]),
        (315, [3, 17, 44, 105, 211]),
    )
    rng = Random(20261223)
    for n, roots in cases:
        assert discriminant_mod_flint(roots, n) == discriminant_mod(roots, n)
        assert factor_from_batch(roots, n, backend="flint") == factor_from_batch(
            roots, n, backend="python"
        )
        left, right = roots[::2], roots[1::2]
        assert cross_resultant_mod_flint(left, right, n) == cross_resultant_mod(
            left, right, n
        )

        # FLINT's direct resultant is deliberately not used: its current
        # implementation rejects composite coefficient moduli.
        from flint import fmpz_mod_poly_ctx

        context = fmpz_mod_poly_ctx(n)
        left_poly = context([(-root) % n for root in left] + [1])
        right_poly = context([(-root) % n for root in right] + [1])
        with pytest.raises(ValueError, match="composite moduli"):
            left_poly.resultant(right_poly)

    # Larger randomized split products exercise FLINT division by monic
    # product-tree nodes over composite (not field) coefficient rings.
    for n in (1009 * 1013, 10007 * 10009):
        for count in (8, 17, 32, 47):
            roots = [rng.randrange(n) for _ in range(count)]
            assert discriminant_mod_flint(roots, n) == discriminant_mod(
                roots, n
            )



def test_t35_accepts_modularly_primitive_nonprimitive_integer_lifts() -> None:
    # The stationary sampler works with residue-pair representatives, which
    # need only be primitive modulo N. Here gcd(2,6)=2, but gcd(2,6,35)=1.
    pairs = [(2, 6), (1, 17)]
    assert gcd(gcd(pairs[0][0], pairs[0][1]), 35) == 1
    roots, factor = affine_roots_from_pairs(pairs, 35)
    assert factor is None
    assert roots == [12, 33]
    assert factor_from_batch(roots, 35) == 7



def test_flint_adaptive_append_avoids_retaining_product_tree(monkeypatch) -> None:
    pytest.importorskip("flint")
    from benchmarks import t35_projective as engine

    n = 1009 * 1013
    old_roots = [3, 11, 29, 47]
    new_roots = [5, 19, 31, 53, 71]
    old_polynomial = engine._flint_product_polynomial(old_roots, n)
    expected_levels = engine._flint_product_tree(new_roots, n)
    expected_polynomial = expected_levels[-1][0]
    expected_discriminant, expected_derivatives = (
        engine._flint_discriminant_data_from_tree(expected_levels, n)
    )
    expected_cross = engine._flint_multipoint_eval(
        old_polynomial, expected_levels, n
    )
    expected_resultant = 1
    for value in expected_cross:
        expected_resultant = expected_resultant * value % n

    def unexpected_tree(*_args, **_kwargs):
        raise AssertionError("routine append must not retain a product tree")

    monkeypatch.setattr(engine, "_flint_product_tree", unexpected_tree)
    batch_polynomial, discriminant, derivatives, cross_values, resultant = (
        engine._flint_prepare_discriminant_append(
            old_polynomial, new_roots, n, retain_recovery_values=False
        )
    )
    assert batch_polynomial == expected_polynomial
    assert discriminant == expected_discriminant
    assert derivatives == []
    assert cross_values == []
    assert resultant == expected_resultant

    recovered_derivatives, recovered_cross = (
        engine._flint_append_recovery_values(
            batch_polynomial, old_polynomial, new_roots, n
        )
    )
    assert recovered_derivatives == expected_derivatives
    assert recovered_cross == expected_cross


def test_incremental_flint_discriminant_matches_full_recomputation() -> None:
    pytest.importorskip("flint")
    cases = (
        (35, [[12, 27], [33], [8, 19, 2]]),
        (77, [[2, 5, 18], [41, 63], [9, 31, 70]]),
        (143, [[1, 7], [19, 88, 42], [93, 101]]),
        (1009 * 1013, [[1, 3, 5], [9, 11], [17, 21, 33, 35]]),
    )
    for n, chunks in cases:
        polynomial = None
        discriminant = 1
        accumulated: list[int] = []
        for chunk in chunks:
            polynomial, discriminant, batch_derivatives, cross_values = (
                _flint_append_discriminant(
                    polynomial, discriminant, chunk, n
                )
            )
            factor = _flint_scan_local_factors(
                batch_derivatives, cross_values, n
            )
            assert factor is None or 1 < factor < n
            accumulated.extend(chunk)
            expected, _ = discriminant_mod_flint(accumulated, n)
            assert discriminant == expected


def test_adaptive_flint_uses_incremental_updates() -> None:
    pytest.importorskip("flint")
    stats: dict[str, int] = {}
    answer = factor_berggren_adaptive(
        101 * 103, Random(20261223), initial_batch=4,
        max_samples=1024, stationary_start=True, stats=stats,
        backend="flint",
    )
    assert answer is None or answer in (101, 103)
    assert stats.get("incremental_discriminant_batches", 0) > 0
    assert stats.get("batch_reprocessed_observations", 0) == 0
    assert (
        stats.get("incremental_polynomial_merges", 0)
        + stats.get("incremental_polynomial_merge_skips", 0)
        == max(0, stats["incremental_discriminant_batches"] - 1)
    )
    assert stats["walk_steps"] == stats["walk_observations"] - 1



def test_derivative_gcd_scan_resolves_mixed_batch_before_subdivision() -> None:
    pytest.importorskip("flint")
    n = 35
    # The root collides with one descendant modulo 5 and another modulo 7.
    # The whole batch discriminant therefore has GCD N, but the two
    # descendant derivative values individually expose the proper factors.
    roots = [
        1 * pow(3, -1, n) % n,
        1 * pow(13, -1, n) % n,
        1 * pow(17, -1, n) % n,
    ]
    stats: dict[str, int] = {}
    factor = factor_from_batch(roots, n, backend="flint", stats=stats)
    assert factor in (5, 7)
    assert stats["batch_recovery_discriminants"] == 1
    assert stats["batch_recovery_derivative_gcds"] > 0
    assert stats["batch_recovery_factor_hits"] > 0



def test_iid_projective_sampler_uses_target_only_full_state_draws() -> None:
    pytest.importorskip("flint")
    for seed in range(8):
        stats: dict[str, int] = {}
        answer = factor_iid_projective(
            5 * 7, Random(seed), multiplier=8, backend="flint", stats=stats
        )
        assert answer in (5, 7)
        assert stats["iid_samples"] > 0
        assert stats["initialization_gcd_calls"] == stats["iid_samples"]



def test_batched_coordinate_gcds_extract_factors_before_discriminants() -> None:
    # Each coordinate alone can certify a factor; a mixed product GCD of N
    # is recursively subdivided rather than mistaken for failure.
    for coordinate, expected in (((5, 1), 5), ((7, 1), 7)):
        roots, factor = affine_roots_from_pairs([coordinate], 35)
        assert roots is None and factor == expected

    roots, factor = affine_roots_from_pairs([(5, 1), (7, 1)], 35)
    assert roots is None and factor in (5, 7)

    # A numerator equal to zero modulo N is not itself a proper factor.
    roots, factor = affine_roots_from_pairs([(0, 1), (1, 1)], 35)
    assert factor is None and roots == [0, 1]
    assert factor_from_batch([0], 35, backend="flint") is None

    # The same root-value GCD path is available to affine-only samples.
    assert factor_from_batch([0, 5, 7], 35, backend="flint") in (5, 7)


def test_iid_projective_adaptive_default_start_is_64() -> None:
    from inspect import signature

    assert (
        signature(factor_iid_projective_adaptive)
        .parameters["initial_batch"].default
        == 64
    )




def test_t35_parameterized_api_respects_sample_cap_and_reproducibility() -> None:
    from benchmarks.t35_api import T35Parameters, factorize_t35

    n = 1009 * 1013
    params = T35Parameters(
        sampler="iid_projective",
        initial_batch=2,
        batch_growth=1.5,
        max_samples=7,
        backend="flint",
        seed=20261226,
    )
    first_stats: dict[str, int] = {}
    second_stats: dict[str, int] = {}
    first = factorize_t35(n, params, first_stats)
    second = factorize_t35(n, params, second_stats)
    assert first == second
    assert first is None or (1 < first < n and n % first == 0)
    assert first_stats["iid_samples"] <= 7
    assert first_stats["batch_checks"] > 0


@pytest.mark.parametrize(
    "sampler",
    (
        "iid_projective",
        "iid_affine",
        "berggren_root",
        "berggren_stationary",
    ),
)
def test_parameterized_t35_dispatches_each_sampler(sampler: str) -> None:
    from benchmarks import T35Parameters, factorize_t35

    n = 1009 * 1013
    stats: dict[str, int] = {}
    params = T35Parameters(
        sampler=sampler,
        initial_batch=2,
        batch_growth=1.5,
        max_samples=8,
        backend="python",
        seed=20261227,
    )
    answer = factorize_t35(n, params, stats)
    assert answer is None or (1 < answer < n and n % answer == 0)

    if sampler.startswith("berggren_"):
        assert stats.get("walk_observations", 0) <= 8
        assert stats.get("walk_steps", 0) == (
            stats.get("berggren_A_steps", 0)
            + stats.get("berggren_B_steps", 0)
            + stats.get("berggren_C_steps", 0)
        )
        if stats.get("walk_steps", 0):
            assert "berggren_path_digest" in stats
            assert stats["berggren_longest_generator_run"] >= 1
    else:
        assert stats.get("iid_samples", 0) <= 8
        assert stats.get("batch_checks", 0) > 0


def test_t35_public_api_defaults_to_standard_library_backend() -> None:
    from benchmarks import T35Parameters

    assert T35Parameters().backend == "python"


def test_t35_parameters_validate_search_grid_values() -> None:
    from benchmarks.t35_api import T35Parameters

    with pytest.raises(ValueError, match="batch_growth"):
        T35Parameters(batch_growth=1.0)
    with pytest.raises(ValueError, match="batch_growth"):
        T35Parameters(batch_growth=float("nan"))
    with pytest.raises(ValueError, match="initial_batch"):
        T35Parameters(initial_batch=1)
    with pytest.raises(ValueError, match="sampler"):
        T35Parameters(sampler="unknown")


def test_fractional_batch_growth_is_monotone_and_reaches_cap() -> None:
    from benchmarks.t35_projective import _next_batch_target

    target = 2
    targets = [target]
    for _ in range(5):
        target = _next_batch_target(target, 1.1)
        targets.append(target)
    assert targets == [2, 3, 4, 5, 6, 7]


def test_adaptive_iid_projective_uses_incremental_discriminants() -> None:
    pytest.importorskip("flint")
    stats: dict[str, int] = {}
    answer = factor_iid_projective_adaptive(
        101 * 103, Random(20261224), initial_batch=4,
        max_samples=512, backend="flint", stats=stats,
    )
    assert answer is None or answer in (101, 103)
    assert 0 < stats["iid_samples"] <= 512
    assert stats["batch_checks"] > 0
    assert stats.get("incremental_discriminant_batches", 0) > 0
    assert (
        stats.get("incremental_polynomial_merges", 0)
        + stats.get("incremental_polynomial_merge_skips", 0)
        == max(0, stats["incremental_discriminant_batches"] - 1)
    )
    assert stats["initialization_gcd_calls"] == stats["iid_samples"]



def test_incremental_update_scans_per_root_factor_witnesses() -> None:
    pytest.importorskip("flint")
    n = 35
    root_mod_3 = pow(3, -1, n)
    root_mod_13 = pow(13, -1, n)
    root_mod_17 = pow(17, -1, n)

    # A single new root's cross-product against the old polynomial can expose
    # a selective collision without waiting for a full-batch discriminant.
    polynomial, discriminant, batch_derivatives, cross_values = (
        _flint_append_discriminant(None, 1, [root_mod_3], n)
    )
    assert _flint_scan_local_factors(batch_derivatives, cross_values, n) is None
    polynomial, discriminant, batch_derivatives, cross_values = (
        _flint_append_discriminant(
            polynomial, discriminant, [root_mod_13], n
        )
    )
    assert _flint_scan_local_factors(
        batch_derivatives, cross_values, n
    ) == 5

    # Internal derivative products can likewise expose a factor even if the
    # aggregate batch discriminant includes both prime components.
    polynomial, discriminant, batch_derivatives, cross_values = (
        _flint_append_discriminant(
            None, 1, [root_mod_3, root_mod_13, root_mod_17], n
        )
    )
    assert _flint_scan_local_factors(
        batch_derivatives, cross_values, n
    ) in (5, 7)


def test_adaptive_affine_iid_uses_incremental_discriminants() -> None:
    pytest.importorskip("flint")
    stats: dict[str, int] = {}
    answer = factor_iid_affine_adaptive(
        1009 * 1013, Random(20261225), initial_batch=4,
        max_samples=256, backend="flint", stats=stats,
    )
    assert answer is None or answer in (1009, 1013)
    assert 0 < stats["iid_samples"] <= 256
    assert stats["batch_checks"] > 0
    assert stats.get("incremental_discriminant_batches", 0) > 0
    assert (
        stats.get("incremental_polynomial_merges", 0)
        + stats.get("incremental_polynomial_merge_skips", 0)
        == max(0, stats["incremental_discriminant_batches"] - 1)
    )


def test_tree_guided_gcd_n_isolation_reuses_product_trees() -> None:
    pytest.importorskip("flint")
    n = 35
    # CRT coordinates are (2,2), (3,3), (2,3), (3,2) in F_5 x F_7.
    # Every point has both a p-collision and a q-collision, so every full
    # derivative product has GCD N even though selective pairs exist.
    roots = [2, 3, 17, 23]
    delta, unique = discriminant_mod_flint(roots, n)
    assert unique == roots
    assert gcd(delta, n) == n
    for root in roots:
        derivative = 1
        for other in roots:
            if other != root:
                derivative = derivative * (root - other) % n
        assert gcd(derivative, n) == n

    stats: dict[str, int] = {}
    factor = _resolve_block_flint(roots, n, stats)
    assert factor in (5, 7)
    assert stats["batch_recovery_discriminants"] == 1
    assert stats["batch_recovery_tree_evaluations"] > 0
    assert stats["batch_recovery_factor_hits"] > 0

    # The same crossed collision pattern in one left point and a right block
    # forces GCD N at the block level. Descending the retained right tree
    # isolates a proper pairwise difference without recursive tree rebuilds.
    cross_stats: dict[str, int] = {}
    cross_factor = _resolve_cross_flint([2], [3, 17, 23], n, cross_stats)
    assert cross_factor in (5, 7)
    assert cross_stats["batch_recovery_tree_evaluations"] > 0
    assert cross_stats["batch_recovery_factor_hits"] > 0
