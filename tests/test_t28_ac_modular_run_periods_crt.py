"""Exhaustive checks of exact A/C pair periods and CRT run synchronization."""
from __future__ import annotations

from itertools import combinations
from math import gcd

from checker import Checker


def a_run_mod(p: int, q: int, k: int, modulus: int) -> tuple[int, int]:
    return p % modulus, (q + 2 * k * p) % modulus


def c_run_mod(p: int, q: int, k: int, modulus: int) -> tuple[int, int]:
    d = q - p
    return (p + k * d) % modulus, (q + k * d) % modulus


def a_step_mod(pair: tuple[int, int], modulus: int) -> tuple[int, int]:
    p, q = pair
    return p % modulus, (q + 2 * p) % modulus


def c_step_mod(pair: tuple[int, int], modulus: int) -> tuple[int, int]:
    p, q = pair
    return q % modulus, (2 * q - p) % modulus


def crt_two(r1: int, m1: int, r2: int, m2: int) -> int:
    """CRT for coprime positive moduli, including the modulus-one cases."""
    if m1 == 1:
        return r2 % m2
    if m2 == 1:
        return r1 % m1
    return (r1 + m1 * (((r2 - r1) * pow(m1, -1, m2)) % m2)) % (m1 * m2)


def first_in_interval(residue: int, period: int, lower: int) -> int:
    return lower + ((residue - lower) % period)


def test_t28():
    chk = Checker("T28")

    # Exhaust all ordered residue pairs on small rings, including even rings,
    # zero coordinates, and pairs that are not primitive modulo the modulus.
    for modulus in range(2, 25):
        for p in range(modulus):
            for q in range(modulus):
                start = (p, q)
                a_period = modulus // gcd(modulus, 2 * p)
                c_period = modulus // gcd(modulus, q - p)

                current_a = start
                for k in range(a_period):
                    chk.check(
                        current_a == a_run_mod(p, q, k, modulus),
                        f"A formula mismatch mod {modulus} at {(p, q)}, k={k}",
                    )
                    if k:
                        chk.check(current_a != start, f"A period too short mod {modulus}")
                    current_a = a_step_mod(current_a, modulus)
                chk.check(current_a == start, f"A formula period failed mod {modulus}")

                current_c = start
                for k in range(c_period):
                    chk.check(
                        current_c == c_run_mod(p, q, k, modulus),
                        f"C formula mismatch mod {modulus} at {(p, q)}, k={k}",
                    )
                    if k:
                        chk.check(current_c != start, f"C period too short mod {modulus}")
                    current_c = c_step_mod(current_c, modulus)
                chk.check(current_c == start, f"C formula period failed mod {modulus}")

    # Check CRT synchronization for every pair of local offsets on several
    # pairwise-coprime modulus pairs.
    components = (3, 5, 7, 9, 11, 13)
    starts = ((1, 3), (2, 5), (7, 12), (0, 1), (6, 4))
    for n1, n2 in combinations(components, 2):
        if gcd(n1, n2) != 1:
            continue
        modulus = n1 * n2
        for p, q in starts:
            for kind in ("A", "C"):
                if kind == "A":
                    p1 = n1 // gcd(n1, 2 * p)
                    p2 = n2 // gcd(n2, 2 * p)
                    p_global = modulus // gcd(modulus, 2 * p)
                    run = a_run_mod
                else:
                    p1 = n1 // gcd(n1, q - p)
                    p2 = n2 // gcd(n2, q - p)
                    p_global = modulus // gcd(modulus, q - p)
                    run = c_run_mod

                chk.check(p_global == p1 * p2, f"{kind} period product failed for {n1}*{n2}")
                for r1 in range(p1):
                    for r2 in range(p2):
                        k = crt_two(r1, p1, r2, p2)
                        chk.check(k % p1 == r1 and k % p2 == r2, "CRT offset mismatch")
                        global_pair = run(p, q, k, modulus)
                        local_1 = run(p, q, r1, n1)
                        local_2 = run(p, q, r2, n2)
                        chk.check(
                            (global_pair[0] % n1, global_pair[1] % n1) == local_1,
                            f"{kind} phase mismatch modulo {n1}",
                        )
                        chk.check(
                            (global_pair[0] % n2, global_pair[1] % n2) == local_2,
                            f"{kind} phase mismatch modulo {n2}",
                        )

    # Verify the interval first-hit formula against direct enumeration.
    for period in range(1, 50):
        for residue in range(period):
            for lower, upper in ((0, 0), (1, 8), (17, 39), (40, 80)):
                candidate = first_in_interval(residue, period, lower)
                brute = next(
                    (k for k in range(lower, upper + 1) if k % period == residue),
                    None,
                )
                chk.check(
                    (candidate if candidate <= upper else None) == brute,
                    f"interval membership formula failed for {residue} mod {period}",
                )
    chk.finalize()
