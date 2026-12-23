"""Tests for randomized, resumable, and memory-aware T35 benchmark helpers."""
from __future__ import annotations

from random import Random

from benchmarks.run_t35_parameter_grid import (
    bounded_test_sample_budget,
    is_probable_prime,
    memory_limited_worker_count,
    next_probable_prime,
    randomized_bit_pair,
)


def test_randomized_bit_pairs_cover_each_ordered_pair_once_per_cycle() -> None:
    minimum, maximum, seed = 8, 10, 314159
    expected = {
        (left, right)
        for left in range(minimum, maximum + 1)
        for right in range(minimum, maximum + 1)
    }

    first_cycle = [
        randomized_bit_pair(index, minimum, maximum, seed)
        for index in range(len(expected))
    ]
    second_cycle = [
        randomized_bit_pair(index + len(expected), minimum, maximum, seed)
        for index in range(len(expected))
    ]

    assert {(p, q) for p, q, cycle, _ in first_cycle} == expected
    assert {(p, q) for p, q, cycle, _ in second_cycle} == expected
    assert all(cycle == 0 for _, _, cycle, _ in first_cycle)
    assert all(cycle == 1 for _, _, cycle, _ in second_cycle)
    assert sorted(position for _, _, _, position in first_cycle) == list(range(9))
    assert first_cycle == [
        randomized_bit_pair(index, minimum, maximum, seed)
        for index in range(len(expected))
    ]


def test_probable_prime_generator_preserves_exact_requested_bit_length() -> None:
    for bits in (8, 9, 12, 20):
        prime = next_probable_prime(bits, Random(9000 + bits), rounds=20)
        assert prime.bit_length() == bits
        assert prime % 2 == 1
        assert is_probable_prime(prime, Random(10000 + bits), rounds=32)


def test_memory_limited_worker_count_respects_memory_reserve() -> None:
    gib = 1024 ** 3
    assert memory_limited_worker_count(24, 22 * gib, 4.0, 12.0) == 2
    assert memory_limited_worker_count(24, 5 * gib, 4.0, 12.0) == 1
    assert memory_limited_worker_count(4, None, 3.0, 6.0) == 4


def test_per_test_sample_budget_is_clipped_by_memory_ceiling() -> None:
    config = {
        "sampler": "iid_projective",
        "initial_batch": 16,
        "batch_growth": 2.0,
        "max_sample_multiplier": 4,
        "max_samples": None,
        "backend": "flint",
    }
    requested, effective, capped = bounded_test_sample_budget(
        101 * 103, config, memory_sample_cap=32
    )
    assert requested == 88
    assert effective == 32
    assert capped is True

    requested, effective, capped = bounded_test_sample_budget(
        101 * 103, config, memory_sample_cap=1000
    )
    assert requested == effective == 88
    assert capped is False
