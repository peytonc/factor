"""Tests for randomized and resumable T35 parameter benchmark helpers."""
from __future__ import annotations

from random import Random

from benchmarks.run_t35_parameter_grid import (
    is_probable_prime,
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
