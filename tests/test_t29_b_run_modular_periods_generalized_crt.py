"""Exhaustive checks of B-run modular periods and generalized CRT phases."""
from __future__ import annotations

from itertools import combinations
from math import gcd, lcm

from checker import Checker


H = ((0, 1), (1, 2))
IDENTITY = ((1, 0), (0, 1))


def mat_mul(a, b, modulus):
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(2)) % modulus for j in range(2))
        for i in range(2)
    )


def mat_pow(exponent, modulus):
    result = IDENTITY
    base = tuple(tuple(x % modulus for x in row) for row in H)
    while exponent:
        if exponent & 1:
            result = mat_mul(result, base, modulus)
        base = mat_mul(base, base, modulus)
        exponent >>= 1
    return result


def mat_vec(matrix, vector, modulus):
    return tuple(
        sum(matrix[i][j] * vector[j] for j in range(2)) % modulus
        for i in range(2)
    )


def factorint(value):
    factors = {}
    divisor = 2
    while divisor * divisor <= value:
        while value % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            value //= divisor
        divisor += 1
    if value > 1:
        factors[value] = factors.get(value, 0) + 1
    return factors


def prime_power_factors(value):
    return [(prime, exponent) for prime, exponent in factorint(value).items()]


def matrix_exponent_bound(modulus):
    bound = 1
    for prime, exponent in prime_power_factors(modulus):
        if prime == 2:
            base_exponent = 2
        elif pow(2, (prime - 1) // 2, prime) == 1:
            base_exponent = prime - 1
        else:
            base_exponent = prime * prime - 1
        bound = lcm(bound, base_exponent * prime ** (exponent - 1))
    return bound


def pair_period(modulus, pair):
    period = matrix_exponent_bound(modulus)
    start = (pair[0] % modulus, pair[1] % modulus)
    for prime in factorint(period):
        while period % prime == 0:
            candidate = mat_vec(mat_pow(period // prime, modulus), start, modulus)
            if candidate != start:
                break
            period //= prime
    return period


def brute_pair_period(modulus, pair):
    start = (pair[0] % modulus, pair[1] % modulus)
    current = start
    bound = matrix_exponent_bound(modulus)
    for step in range(1, bound + 1):
        current = ((current[1]) % modulus, (current[0] + 2 * current[1]) % modulus)
        if current == start:
            return step
    raise AssertionError(f"no B return found within proven bound {bound} modulo {modulus}")


def crt_pair(a, m, b, n):
    common = gcd(m, n)
    if (b - a) % common:
        return None
    m_reduced = m // common
    n_reduced = n // common
    if n_reduced == 1:
        multiplier = 0
    else:
        multiplier = (((b - a) // common) * pow(m_reduced, -1, n_reduced)) % n_reduced
    modulus = m * n_reduced
    return (a + m * multiplier) % modulus, modulus


def generalized_crt(residues, moduli):
    solution, modulus = 0, 1
    for residue, next_modulus in zip(residues, moduli):
        merged = crt_pair(solution, modulus, residue, next_modulus)
        if merged is None:
            return None
        solution, modulus = merged
    return solution, modulus


def b_run_mod(pair, exponent, modulus):
    return mat_vec(mat_pow(exponent, modulus), pair, modulus)


def first_in_interval(residue, period, lower):
    return lower + ((residue - lower) % period)


def test_t29(cfg):
    chk = Checker("T29")

    # Exhaust every ordered pair residue on small rings. Compare divisor
    # reduction with a direct cycle walk and verify the universal matrix bound.
    for modulus in range(2, 36):
        bound = matrix_exponent_bound(modulus)
        chk.check(mat_pow(bound, modulus) == IDENTITY,
                  f"matrix exponent bound failed modulo {modulus}")
        for p in range(modulus):
            for q in range(modulus):
                exact = pair_period(modulus, (p, q))
                brute = brute_pair_period(modulus, (p, q))
                chk.check(exact == brute,
                          f"period mismatch modulo {modulus} for pair {(p, q)}")

    # For moduli 3 and 5 with start (1,3), the local periods are 8 and 12.
    # Their gcd is 4, so only compatible pairs of local offsets synchronize.
    start = (1, 3)
    n1, n2 = 3, 5
    p1 = pair_period(n1, start)
    p2 = pair_period(n2, start)
    chk.check((p1, p2, gcd(p1, p2)) == (8, 12, 4),
              "example should exhibit non-coprime local periods")
    chk.check(lcm(p1, p2) == pair_period(n1 * n2, start),
              "global B period should be the LCM of local periods")

    for r1 in range(p1):
        for r2 in range(p2):
            merged = generalized_crt((r1, r2), (p1, p2))
            compatible = (r1 - r2) % gcd(p1, p2) == 0
            chk.check((merged is not None) == compatible,
                      "generalized CRT compatibility decision failed")
            if merged is not None:
                exponent, global_period = merged
                chk.check(global_period == lcm(p1, p2),
                          "generalized CRT returned wrong combined period")
                global_pair = b_run_mod(start, exponent, n1 * n2)
                local_1 = b_run_mod(start, r1, n1)
                local_2 = b_run_mod(start, r2, n2)
                chk.check(
                    (global_pair[0] % n1, global_pair[1] % n1) == local_1,
                    "synchronized B phase disagrees modulo first component",
                )
                chk.check(
                    (global_pair[0] % n2, global_pair[1] % n2) == local_2,
                    "synchronized B phase disagrees modulo second component",
                )

    # Also check a compatible three-component offset tuple and an incompatible
    # two-component tuple.
    components = (3, 5, 7)
    local_periods = tuple(pair_period(n, start) for n in components)
    chosen_exponent = 29
    offsets = tuple(chosen_exponent % period for period in local_periods)
    merged = generalized_crt(offsets, local_periods)
    global_period = lcm(*local_periods)
    chk.check(merged == (chosen_exponent % global_period, global_period),
              "three-component generalized CRT synchronization failed")
    bad_offsets = (0, 1)
    chk.check(generalized_crt(bad_offsets, (p1, p2)) is None,
              "incompatible local offsets were incorrectly synchronized")

    # Verify interval first-hit logic against direct enumeration.
    for period in range(1, 30):
        for residue in range(period):
            for lower, upper in ((0, 0), (1, 8), (17, 39), (40, 80)):
                candidate = first_in_interval(residue, period, lower)
                brute = next(
                    (k for k in range(lower, upper + 1) if k % period == residue),
                    None,
                )
                chk.check(
                    (candidate if candidate <= upper else None) == brute,
                    f"interval test failed for residue {residue} mod {period}",
                )

    chk.finalize()
