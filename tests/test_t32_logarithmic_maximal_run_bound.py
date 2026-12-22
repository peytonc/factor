"""Exhaustively and randomly validates T32's maximal-run contraction bound."""

from __future__ import annotations

from math import gcd, isqrt
from random import Random

from checker import Checker


def inverse_maximal_runs(p: int, q: int):
    """Return maximal inverse runs and the pair after each completed run."""
    if not (1 < p < q and p % 2 == 1 and q % 2 == 1 and gcd(p, q) == 1):
        raise ValueError("expected a nontrivial coprime odd factor pair")

    runs: list[tuple[str, int]] = []
    states = [(p, q)]

    while (p, q) != (1, 3):
        if q > 3 * p:
            # Smallest positive k for which q - 2*k*p <= 3*p.
            k = (q - 3 * p + 2 * p - 1) // (2 * p)
            q -= 2 * k * p
            if not (p < q <= 3 * p):
                raise AssertionError("A inverse run ended outside its interval")
            runs.append(("A", k))

        elif q > 2 * p:
            # A B inverse run can contain more than one inverse B step.
            k = 0
            while 2 * p < q < 3 * p:
                p, q = q - 2 * p, p
                k += 1
            if k == 0:
                raise AssertionError("empty B inverse run")
            runs.append(("B", k))

        elif q > p:
            # C inverse preserves d=q-p and subtracts d from both entries.
            d = q - p
            k = (p - 1) // d
            p, q = p - k * d, p - k * d + d
            if not (0 < p < d and q == p + d):
                raise AssertionError("C inverse run ended outside its interval")
            runs.append(("C", k))

        else:
            raise AssertionError(f"invalid inverse state {(p, q)}")

        states.append((p, q))

    return runs, states


def apply_run(pair: tuple[int, int], generator: str, exponent: int):
    p, q = pair
    if generator == "A":
        return p, q + 2 * exponent * p
    if generator == "C":
        d = q - p
        return p + exponent * d, q + exponent * d
    if generator == "B":
        x0, x1 = p, q
        for _ in range(exponent):
            x0, x1 = x1, x0 + 2 * x1
        return x0, x1
    raise ValueError(generator)


def reconstruct_from_runs(runs: list[tuple[str, int]]) -> tuple[int, int]:
    pair = (1, 3)
    for generator, exponent in reversed(runs):
        pair = apply_run(pair, generator, exponent)
    return pair


def run_count_bound(q: int) -> int:
    # 2*floor(log_3(q/3))+1, computed without floating-point logarithms.
    power = 3
    t = 0
    while power * 3 <= q:
        power *= 3
        t += 1
    return 2 * t + 1


def test_t32() -> None:
    chk = Checker("T32")

    # Exhaust all coprime odd pairs in this finite region.
    checked = 0
    for p in range(3, 202, 2):
        for q in range(p + 2, 1002, 2):
            if gcd(p, q) != 1:
                continue
            runs, states = inverse_maximal_runs(p, q)
            checked += 1

            chk.check(states[-1] == (1, 3),
                      f"inverse path did not reach root for {(p, q)}")
            chk.check(reconstruct_from_runs(runs) == (p, q),
                      f"run reconstruction failed for {(p, q)}")
            chk.check(
                all(runs[i][0] != runs[i + 1][0] for i in range(len(runs) - 1)),
                f"runs were not maximal for {(p, q)}",
            )
            chk.check(
                len(runs) <= run_count_bound(q),
                f"logarithmic run-count bound failed for {(p, q)}",
            )

            for i in range(0, len(states) - 2, 2):
                chk.check(
                    3 * max(states[i + 2]) <= max(states[i]),
                    f"two-run contraction failed for {(p, q)} at run {i}",
                )

    chk.check(checked > 1000, "exhaustive test did not cover enough primitive pairs")

    # Deterministic large samples exercise large run lengths and mixed run types.
    rng = Random(20261222)
    for _ in range(500):
        p = rng.randrange(3, 10**12, 2)
        q = rng.randrange(p + 2, p + 10**12, 2)
        if gcd(p, q) != 1:
            continue
        runs, states = inverse_maximal_runs(p, q)
        chk.check(states[-1] == (1, 3),
                  f"large inverse path did not reach root for {(p, q)}")
        chk.check(reconstruct_from_runs(runs) == (p, q),
                  f"large run reconstruction failed for {(p, q)}")
        chk.check(
            len(runs) <= run_count_bound(q),
            f"large logarithmic run-count bound failed for {(p, q)}",
        )
        for i in range(0, len(states) - 2, 2):
            chk.check(
                3 * max(states[i + 2]) <= max(states[i]),
                f"large two-run contraction failed for {(p, q)}",
            )

    # A 50-step path is represented by one C run and recovered algebraically.
    pair = apply_run((1, 3), "C", 50)
    chk.check(pair == (101, 103), "C^50 did not produce (101,103)")
    target_product = pair[0] * pair[1]
    d = 2
    discriminant = d * d + 4 * target_product
    root = isqrt(discriminant)
    x = (root - d) // 2
    exponent = (x - 1) // d
    chk.check(root * root == discriminant and x == 101 and exponent == 50,
              "T27 C-run inverse did not recover the 50-step run")
    chk.check(
        inverse_maximal_runs(*pair)[0] == [("C", 50)],
        "the 50-step path was not compressed to one maximal run",
    )

    chk.finalize()
